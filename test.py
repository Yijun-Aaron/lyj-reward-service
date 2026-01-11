import ImageReward as RM
import os
import sys

# 设置 HuggingFace 镜像
os.environ["HF_ENDPOINT"] = "https://hf-mirror.com"
os.environ["HF_HUB_DOWNLOAD_TIMEOUT"] = "600"

# 修改下载函数以支持镜像和本地文件检查
from huggingface_hub import hf_hub_download

original_download = RM.utils.ImageReward_download

def patched_download(url: str, root: str):
    os.makedirs(root, exist_ok=True)
    filename = os.path.basename(url)
    download_target = os.path.join(root, filename)
    
    # 如果本地文件已存在，直接返回
    if os.path.exists(download_target) and os.path.isfile(download_target):
        print(f"使用本地文件: {download_target}")
        return download_target
    
    # 使用镜像下载
    print(f"正在从镜像下载 {filename}...")
    hf_hub_download(
        repo_id="THUDM/ImageReward", 
        filename=filename, 
        local_dir=root,
        endpoint='https://hf-mirror.com'
    )
    return download_target

RM.utils.ImageReward_download = patched_download

# 加载模型
print("正在加载 ImageReward 模型...")
try:
    model = RM.load("ImageReward-v1.0")
    print("模型加载成功！")
except Exception as e:
    print(f"加载模型时出错: {e}")
    print("\n如果网络连接有问题，可以手动下载模型文件到 ~/.cache/ImageReward/")
    sys.exit(1)

# 检查图片文件
if not os.path.exists("image.png"):
    print("错误: 找不到 image.png 文件")
    sys.exit(1)

# 计算奖励分数
print("正在计算奖励分数...")
rewards = model.score("一个墨镜", ["image.png"])
print(f"Rewards: {rewards}")