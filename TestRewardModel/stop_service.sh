#!/bin/bash
# 停止模型服务的脚本

echo "停止 ImageReward 模型服务..."
echo "================================"

# 查找并停止 http_service.py 进程
PIDS=$(ps aux | grep "http_service.py" | grep -v grep | awk '{print $2}')

if [ -z "$PIDS" ]; then
    echo "服务未运行"
    exit 0
fi

echo "找到服务进程: $PIDS"

# 停止进程
for PID in $PIDS; do
    echo "正在停止进程 $PID..."
    kill $PID 2>/dev/null
    
    # 等待进程结束
    sleep 2
    
    # 如果进程仍在运行，强制终止
    if ps -p $PID > /dev/null 2>&1; then
        echo "进程 $PID 仍在运行，强制终止..."
        kill -9 $PID 2>/dev/null
    fi
done

# 再次检查是否还有进程
REMAINING=$(ps aux | grep "http_service.py" | grep -v grep | awk '{print $2}')
if [ -z "$REMAINING" ]; then
    echo "服务已成功停止"
else
    echo "警告: 仍有进程在运行: $REMAINING"
fi

# 检查端口是否还在使用
PORT_IN_USE=$(netstat -tlnp 2>/dev/null | grep ":5000 " || ss -tlnp 2>/dev/null | grep ":5000 ")
if [ -z "$PORT_IN_USE" ]; then
    echo "端口 5000 已释放"
else
    echo "警告: 端口 5000 仍在使用中"
fi













