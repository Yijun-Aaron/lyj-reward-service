#!/bin/bash
# 启动模型服务的脚本

echo "启动 ImageReward 模型服务..."
echo "================================"

# 初始化 conda
source ~/anaconda/anaconda3/etc/profile.d/conda.sh 2>/dev/null || \
source /opt/conda/etc/profile.d/conda.sh 2>/dev/null || \
eval "$(conda shell.bash hook)" 2>/dev/null

# 激活conda环境
conda activate lyj-reward-model

# 检查环境是否激活成功
if [ $? -ne 0 ]; then
    echo "错误: 无法激活 conda 环境 lyj-reward-model"
    echo "请确保环境已创建: conda create -n lyj-reward-model python=3.8"
    exit 1
fi

echo "Conda 环境已激活: lyj-reward-model"
echo "启动 HTTP 服务..."
echo ""

# 获取 conda 环境中的 Python 路径
PYTHON_PATH=$(which python)
if [ -z "$PYTHON_PATH" ]; then
    PYTHON_PATH=$(which python3)
fi

echo "使用 Python: $PYTHON_PATH"
echo ""

# 启动服务
nohup $PYTHON_PATH ./http_service.py > ./http_service.log 2>&1 &

echo "服务已在后台启动，PID: $!"
echo "日志文件: ./http_service.log"

