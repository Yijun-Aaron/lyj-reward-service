"""
ImageReward 模型服务使用示例
展示如何在不同场景下使用模型服务
"""
import os
import time
from model_service import get_service

# 获取脚本所在目录，用于查找图片文件
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

def find_image(image_name="image.png"):
    """查找图片文件"""
    # 首先尝试脚本所在目录
    img_path = os.path.join(SCRIPT_DIR, image_name)
    if os.path.exists(img_path):
        return img_path
    
    # 尝试项目根目录
    root_dir = os.path.dirname(SCRIPT_DIR)
    img_path = os.path.join(root_dir, image_name)
    if os.path.exists(img_path):
        return img_path
    
    # 尝试当前工作目录
    if os.path.exists(image_name):
        return image_name
    
    return None


def example_single_image():
    """示例1: 单张图片评分"""
    print("=" * 50)
    print("示例1: 单张图片评分")
    print("=" * 50)
    
    service = get_service()
    
    # 首次使用需要加载模型
    if not service.is_loaded():
        print("首次使用，正在加载模型...")
        start = time.time()
        service.load_model()
        print(f"模型加载耗时: {time.time() - start:.2f} 秒\n")
    
    # 快速评分
    prompt = "a pair of sunglasses"
    image_path = find_image("image.png")
    
    if image_path and os.path.exists(image_path):
        start = time.time()
        score = service.score(prompt, image_path)
        elapsed = time.time() - start
        
        print(f"Prompt: {prompt}")
        print(f"Image: {image_path}")
        print(f"Score: {score:.4f}")
        print(f"推理耗时: {elapsed:.4f} 秒\n")
    else:
        print(f"图片文件不存在: {image_path}\n")


def example_multiple_images():
    """示例2: 多张图片排序"""
    print("=" * 50)
    print("示例2: 多张图片排序")
    print("=" * 50)
    
    service = get_service()
    
    # 如果模型未加载，先加载
    if not service.is_loaded():
        service.load_model()
    
    prompt = "a beautiful landscape"
    # 查找图片文件
    img_path = find_image("image.png")
    image_list = [img_path] if img_path else []
    
    # 过滤存在的图片
    image_list = [img for img in image_list if img and os.path.exists(img)]
    
    if image_list:
        start = time.time()
        ranking, rewards = service.inference_rank(prompt, image_list)
        elapsed = time.time() - start
        
        print(f"Prompt: {prompt}")
        print(f"排序结果:")
        for idx, img_idx in enumerate(ranking):
            img_path = image_list[img_idx]
            score = rewards[img_idx] if isinstance(rewards, list) else rewards
            print(f"  {idx+1}. {os.path.basename(img_path)}: {score:.4f}")
        print(f"推理耗时: {elapsed:.4f} 秒\n")
    else:
        print("没有找到可用的图片文件\n")


def example_batch_scoring():
    """示例3: 批量评分"""
    print("=" * 50)
    print("示例3: 批量评分")
    print("=" * 50)
    
    service = get_service()
    
    if not service.is_loaded():
        service.load_model()
    
    prompt = "a pair of sunglasses"
    # 查找图片文件
    img_path = find_image("image.png")
    image_list = [img_path] if img_path else []
    
    # 过滤存在的图片
    image_list = [img for img in image_list if img and os.path.exists(img)]
    
    if image_list:
        start = time.time()
        scores = service.score(prompt, image_list)
        elapsed = time.time() - start
        
        print(f"Prompt: {prompt}")
        print(f"批量评分结果:")
        if isinstance(scores, list):
            for img_path, score in zip(image_list, scores):
                print(f"  {os.path.basename(img_path)}: {score:.4f}")
        else:
            print(f"  {os.path.basename(image_list[0])}: {scores:.4f}")
        print(f"推理耗时: {elapsed:.4f} 秒\n")
    else:
        print("没有找到可用的图片文件\n")


def example_reuse_service():
    """示例4: 复用服务（模型只加载一次）"""
    print("=" * 50)
    print("示例4: 复用服务（模型只加载一次）")
    print("=" * 50)
    
    # 第一次获取服务并加载模型
    service1 = get_service()
    if not service1.is_loaded():
        print("第一次加载模型...")
        start = time.time()
        service1.load_model()
        print(f"加载耗时: {time.time() - start:.2f} 秒\n")
    
    # 第二次获取服务（同一个实例，模型已加载）
    service2 = get_service()
    print(f"service1 和 service2 是同一个实例: {service1 is service2}")
    print(f"模型已加载: {service2.is_loaded()}\n")
    
    # 快速推理
    img_path = find_image("image.png")
    if img_path and os.path.exists(img_path):
        start = time.time()
        score = service2.score("a pair of sunglasses", img_path)
        elapsed = time.time() - start
        print(f"快速推理耗时: {elapsed:.4f} 秒")
        print(f"Score: {score:.4f}\n")


if __name__ == "__main__":
    # 运行所有示例
    example_single_image()
    example_multiple_images()
    example_batch_scoring()
    example_reuse_service()
    
    print("=" * 50)
    print("所有示例运行完成！")
    print("=" * 50)

