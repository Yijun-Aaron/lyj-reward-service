"""
ImageReward 模型服务
提供模型加载和快速推理接口
"""
import os
import sys
import torch
from typing import List, Union, Tuple

# 必须在导入任何库之前设置 HuggingFace 镜像
os.environ["HF_ENDPOINT"] = "https://hf-mirror.com"
os.environ["HF_HUB_DOWNLOAD_TIMEOUT"] = "600"

from huggingface_hub import hf_hub_download

# 修改 huggingface_hub 的默认 endpoint
try:
    import huggingface_hub.constants
    huggingface_hub.constants.ENDPOINT = "https://hf-mirror.com"
except:
    pass

# Patch huggingface_hub 的 HTTP 请求函数以使用镜像
try:
    import huggingface_hub.utils._http as hf_http
    _original_http_backoff = hf_http.http_backoff
    
    def _patched_http_backoff(method, url, **kwargs):
        # 将 huggingface.co 替换为镜像地址
        if 'huggingface.co' in url:
            url = url.replace('https://huggingface.co', 'https://hf-mirror.com')
            url = url.replace('http://huggingface.co', 'https://hf-mirror.com')
        # 增加超时时间
        if 'timeout' not in kwargs:
            kwargs['timeout'] = 600
        return _original_http_backoff(method, url, **kwargs)
    
    hf_http.http_backoff = _patched_http_backoff
except Exception as e:
    print(f"Warning: Could not patch huggingface_hub HTTP: {e}")

# Patch huggingface_hub 的 hf_hub_download 函数以默认使用镜像
_original_hf_hub_download = hf_hub_download

def _patched_hf_hub_download(*args, **kwargs):
    if 'endpoint' not in kwargs:
        kwargs['endpoint'] = 'https://hf-mirror.com'
    kwargs.pop('timeout', None)
    return _original_hf_hub_download(*args, **kwargs)

# 替换 huggingface_hub 模块中的函数
import huggingface_hub.file_download
huggingface_hub.file_download.hf_hub_download = _patched_hf_hub_download
huggingface_hub.hf_hub_download = _patched_hf_hub_download

import ImageReward as RM

# 修改下载函数以支持镜像和本地文件检查
original_download = RM.utils.ImageReward_download

def patched_download(url: str, root: str):
    os.makedirs(root, exist_ok=True)
    filename = os.path.basename(url)
    download_target = os.path.join(root, filename)
    
    # 如果本地文件已存在，直接返回
    if os.path.exists(download_target) and os.path.isfile(download_target):
        return download_target
    
    # 使用镜像下载
    hf_hub_download(
        repo_id="THUDM/ImageReward", 
        filename=filename, 
        local_dir=root,
        endpoint='https://hf-mirror.com'
    )
    return download_target

RM.utils.ImageReward_download = patched_download


class ImageRewardService:
    """ImageReward 模型服务类（单例模式）"""
    
    _instance = None
    _model = None
    _is_loaded = False
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(ImageRewardService, cls).__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not self._is_loaded:
            self._device = "cuda" if torch.cuda.is_available() else "cpu"
    
    def load_model(self, model_path: str = None, med_config_path: str = None, 
                   checkpoint_dir: str = None):
        """
        加载模型（只加载一次）
        
        Args:
            model_path: 模型文件路径，如果为None则自动查找
            med_config_path: 配置文件路径，如果为None则自动查找
            checkpoint_dir: checkpoint目录，如果提供则在此目录下查找模型文件
        """
        if self._is_loaded:
            print("模型已经加载，跳过重复加载")
            return
        
        print("正在加载 ImageReward 模型...")
        
        # 自动查找模型文件
        if model_path is None or med_config_path is None:
            if checkpoint_dir is None:
                # 尝试从当前文件所在目录查找
                current_dir = os.path.dirname(os.path.abspath(__file__))
                checkpoint_dir = os.path.join(current_dir, "ImageReward", "checkpoint")
            
            if model_path is None:
                model_path = os.path.join(checkpoint_dir, "ImageReward.pt")
            if med_config_path is None:
                med_config_path = os.path.join(checkpoint_dir, "med_config.json")
        
        # 检查本地模型文件是否存在
        if os.path.exists(model_path) and os.path.exists(med_config_path):
            print(f"使用本地模型文件: {model_path}")
            print(f"使用本地配置文件: {med_config_path}")
            self._model = RM.load(model_path, med_config=med_config_path, device=self._device)
        else:
            print("本地模型文件不存在，尝试下载...")
            self._model = RM.load("ImageReward-v1.0", device=self._device)
        
        self._is_loaded = True
        print("模型加载完成！")
    
    def is_loaded(self) -> bool:
        """检查模型是否已加载"""
        return self._is_loaded
    
    def score(self, prompt: str, image_path: Union[str, List[str]]) -> Union[float, List[float]]:
        """
        计算单张或多张图片的奖励分数
        
        Args:
            prompt: 文本提示
            image_path: 图片路径（字符串）或图片路径列表
        
        Returns:
            单个分数（float）或分数列表（List[float]）
        """
        if not self._is_loaded:
            raise RuntimeError("模型尚未加载，请先调用 load_model()")
        
        if isinstance(image_path, str):
            image_path = [image_path]
        
        with torch.no_grad():
            scores = self._model.score(prompt, image_path)
        
        # 如果只有一张图片，返回单个分数
        if len(image_path) == 1:
            return scores[0] if isinstance(scores, list) else scores
        return scores
    
    def inference_rank(self, prompt: str, image_list: List[str]) -> Tuple[List[int], List[float]]:
        """
        对多张图片进行排序和评分
        
        Args:
            prompt: 文本提示
            image_list: 图片路径列表
        
        Returns:
            (ranking, rewards): ranking是排序后的索引列表，rewards是对应的分数列表
        """
        if not self._is_loaded:
            raise RuntimeError("模型尚未加载，请先调用 load_model()")
        
        with torch.no_grad():
            ranking, rewards = self._model.inference_rank(prompt, image_list)
        
        # 确保返回的是列表（处理单张图片的情况）
        if not isinstance(ranking, list):
            ranking = [ranking]
        if not isinstance(rewards, list):
            rewards = [rewards]
        
        return ranking, rewards
    
    def get_device(self) -> str:
        """获取当前使用的设备"""
        return self._device


# 全局单例实例
_service_instance = None

def get_service() -> ImageRewardService:
    """获取服务实例（单例）"""
    global _service_instance
    if _service_instance is None:
        _service_instance = ImageRewardService()
    return _service_instance
