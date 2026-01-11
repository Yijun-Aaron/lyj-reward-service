# ImageReward 模型服务使用指南

## 快速开始

### 方式1: 直接运行测试（推荐）

这是最简单的方式，模型会自动加载并运行测试：

```bash
cd /home/infer/liuyijun/test_reward_model
conda run -n lyj-reward-model python TestRewardModel/test.py
```

或者使用脚本：
```bash
cd /home/infer/liuyijun/test_reward_model/TestRewardModel
bash run_test.sh
```

### 方式2: 启动 HTTP 服务

启动 HTTP 服务后，可以通过 API 调用：

```bash
cd /home/infer/liuyijun/test_reward_model/TestRewardModel
bash start_service.sh
```

服务启动后，会监听 `http://0.0.0.0:5000`

## API 接口

### 健康检查
```bash
curl http://localhost:5000/health
```

### 计算图片分数
```bash
curl -X POST http://localhost:5000/score \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "a pair of sunglasses",
    "image_path": "image.png"
  }'
```

### 多张图片排序
```bash
curl -X POST http://localhost:5000/rank \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "a pair of sunglasses",
    "image_list": ["image1.png", "image2.png"]
  }'
```

## 性能说明

- **模型加载时间**: 约 11-13 秒（首次加载）
- **推理时间**: 约 0.6-2 秒/张（模型已加载后）

## 文件说明

- `model_service.py` - 模型服务类（单例模式）
- `test.py` - 测试脚本
- `http_service.py` - HTTP 服务
- `example_usage.py` - 使用示例
- `start_service.sh` - 启动 HTTP 服务脚本
- `run_test.sh` - 运行测试脚本

## 注意事项

1. 确保在 `lyj-reward-model` conda 环境中运行
2. 确保图片文件 `image.png` 在 `TestRewardModel` 目录下
3. HTTP 服务启动后会在后台运行，可以通过 `ps aux | grep http_service` 查看进程
