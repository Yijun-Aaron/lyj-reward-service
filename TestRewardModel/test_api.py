"""
直接测试 HTTP API（不使用 curl，避免代理问题）
"""
import requests
import json
import os

BASE_URL = "http://127.0.0.1:5000"

# 禁用代理
os.environ['NO_PROXY'] = '127.0.0.1,localhost'
os.environ['no_proxy'] = '127.0.0.1,localhost'

# 创建 session 并禁用代理
session = requests.Session()
session.proxies = {
    'http': None,
    'https': None
}

def test_health():
    """测试健康检查"""
    print("=" * 50)
    print("测试健康检查")
    print("=" * 50)
    try:
        response = session.get(f"{BASE_URL}/health", timeout=5)
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            print(f"Response: {json.dumps(response.json(), indent=2)}\n")
        else:
            print(f"Response text: {response.text}\n")
        return response.status_code == 200
    except Exception as e:
        print(f"错误: {e}\n")
        return False

def test_score():
    """测试单张图片评分"""
    print("=" * 50)
    print("测试单张图片评分")
    print("=" * 50)
    
    # 获取图片路径
    script_dir = os.path.dirname(os.path.abspath(__file__))
    image_path = os.path.join(script_dir, "image.png")
    
    if not os.path.exists(image_path):
        print(f"错误: 找不到图片文件 {image_path}\n")
        return False
    
    data = {
        "prompt": "a pair of sunglasses",
        "image_path": image_path  # 使用绝对路径
    }
    
    try:
        print(f"请求数据: {json.dumps(data, indent=2)}")
        response = session.post(f"{BASE_URL}/score", json=data, timeout=30)
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}\n")
        return True
    except Exception as e:
        print(f"错误: {e}\n")
        return False

if __name__ == "__main__":
    if test_health():
        test_score()
    else:
        print("服务未启动或无法连接，请先启动服务：")
        print("  bash start_service.sh")

