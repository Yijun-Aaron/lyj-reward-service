#!/bin/bash
# curl 调用示例脚本

BASE_URL="http://127.0.0.1:5000"

echo "=========================================="
echo "ImageReward API curl 调用示例"
echo "=========================================="
echo ""

# 1. 健康检查
echo "1. 健康检查接口"
echo "命令:"
echo "curl --noproxy \"*\" -X GET $BASE_URL/health"
echo ""
echo "执行结果:"
curl --noproxy "*" -X GET $BASE_URL/health 2>/dev/null | python3 -m json.tool
echo ""
echo "----------------------------------------"
echo ""

# 2. 单张图片评分（使用相对路径）
echo "2. 单张图片评分（相对路径）"
echo "命令:"
echo "curl --noproxy \"*\" -X POST $BASE_URL/score \\"
echo "  -H \"Content-Type: application/json\" \\"
echo "  -d '{\"prompt\": \"a pair of sunglasses\", \"image_path\": \"image.png\"}'"
echo ""
echo "执行结果:"
curl --noproxy "*" -X POST $BASE_URL/score \
  -H "Content-Type: application/json" \
  -d '{"prompt": "a pair of sunglasses", "image_path": "image.png"}' 2>/dev/null | python3 -m json.tool
echo ""
echo "----------------------------------------"
echo ""

# 3. 单张图片评分（使用绝对路径）
echo "3. 单张图片评分（绝对路径）"
echo "命令:"
echo "curl --noproxy \"*\" -X POST $BASE_URL/score \\"
echo "  -H \"Content-Type: application/json\" \\"
echo "  -d '{\"prompt\": \"a pair of sunglasses\", \"image_path\": \"/home/infer/liuyijun/test_reward_model/TestRewardModel/image.png\"}'"
echo ""
echo "执行结果:"
curl --noproxy "*" -X POST $BASE_URL/score \
  -H "Content-Type: application/json" \
  -d '{"prompt": "a pair of sunglasses", "image_path": "/home/infer/liuyijun/test_reward_model/TestRewardModel/image.png"}' 2>/dev/null | python3 -m json.tool
echo ""
echo "----------------------------------------"
echo ""

# 4. 多张图片排序
echo "4. 多张图片排序"
echo "命令:"
echo "curl --noproxy \"*\" -X POST $BASE_URL/rank \\"
echo "  -H \"Content-Type: application/json\" \\"
echo "  -d '{\"prompt\": \"a pair of sunglasses\", \"image_list\": [\"image.png\"]}'"
echo ""
echo "执行结果:"
curl --noproxy "*" -X POST $BASE_URL/rank \
  -H "Content-Type: application/json" \
  -d '{"prompt": "a pair of sunglasses", "image_list": ["image.png"]}' 2>/dev/null | python3 -m json.tool
echo ""
echo "=========================================="













