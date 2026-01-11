"""
ImageReward HTTP 服务
提供 HTTP API 接口，支持跨进程调用
"""
import os
import sys
import json
import time
import logging
from flask import Flask, request, jsonify
from model_service import get_service

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)

app = Flask(__name__)
service = None

def ensure_model_loaded():
    """确保模型已加载"""
    global service
    if service is None:
        service = get_service()
    if not service.is_loaded():
        logger.info("正在加载模型...")
        start_time = time.time()
        service.load_model()
        load_time = time.time() - start_time
        logger.info(f"模型加载完成，耗时: {load_time:.2f} 秒")

@app.before_request
def before_request():
    """在每个请求前确保模型已加载"""
    ensure_model_loaded()


@app.route('/health', methods=['GET'])
def health():
    """健康检查"""
    ensure_model_loaded()
    return jsonify({
        'status': 'ok',
        'model_loaded': service.is_loaded() if service else False
    })


@app.route('/score', methods=['POST'])
def score():
    """计算图片分数
    
    请求格式:
    {
        "prompt": "a pair of sunglasses",
        "image_path": "image.png"  # 或 ["image1.png", "image2.png"]
    }
    
    返回格式:
    {
        "score": 1.23  # 或 [1.23, 4.56]
    }
    """
    try:
        data = request.json
        prompt = data.get('prompt')
        image_path = data.get('image_path')
        
        # 记录请求信息
        logger.info(f"[SCORE] 收到评分请求 - prompt: {prompt}, image_path: {image_path}")
        
        if not prompt or not image_path:
            logger.warning(f"[SCORE] 请求参数缺失 - prompt: {prompt}, image_path: {image_path}")
            return jsonify({'error': 'Missing prompt or image_path'}), 400
        
        ensure_model_loaded()
        if not service.is_loaded():
            logger.error("[SCORE] 模型未加载")
            return jsonify({'error': 'Model not loaded'}), 503
        
        start_time = time.time()
        score_result = service.score(prompt, image_path)
        elapsed = time.time() - start_time
        
        # 记录评分结果
        if isinstance(image_path, list):
            # 多张图片的情况
            for idx, img_path in enumerate(image_path):
                score_val = score_result[idx] if isinstance(score_result, list) else score_result
                logger.info(f"[SCORE] 图片路径: {img_path}, 评分: {score_val:.4f}")
            logger.info(f"[SCORE] 完成评分 - 图片数量: {len(image_path)}, 总耗时: {elapsed:.4f}秒")
        else:
            # 单张图片的情况
            score_val = score_result[0] if isinstance(score_result, list) else score_result
            logger.info(f"[SCORE] 图片路径: {image_path}, 评分: {score_val:.4f}, 耗时: {elapsed:.4f}秒")
        
        return jsonify({
            'score': score_result,
            'inference_time': elapsed
        })
    except Exception as e:
        logger.error(f"[SCORE] 处理请求时发生错误: {str(e)}", exc_info=True)
        return jsonify({'error': str(e)}), 500


@app.route('/rank', methods=['POST'])
def rank():
    """对多张图片进行排序
    
    请求格式:
    {
        "prompt": "a pair of sunglasses",
        "image_list": ["image1.png", "image2.png", "image3.png"]
    }
    
    返回格式:
    {
        "ranking": [2, 0, 1],
        "rewards": [1.23, 4.56, 2.34],
        "inference_time": 0.65
    }
    """
    try:
        data = request.json
        prompt = data.get('prompt')
        image_list = data.get('image_list')
        
        # 记录请求信息
        logger.info(f"[RANK] 收到排序请求 - prompt: {prompt}, 图片数量: {len(image_list) if image_list else 0}")
        if image_list:
            for idx, img_path in enumerate(image_list):
                logger.info(f"[RANK] 图片 {idx}: {img_path}")
        
        if not prompt or not image_list:
            logger.warning(f"[RANK] 请求参数缺失 - prompt: {prompt}, image_list: {image_list}")
            return jsonify({'error': 'Missing prompt or image_list'}), 400
        
        ensure_model_loaded()
        if not service.is_loaded():
            logger.error("[RANK] 模型未加载")
            return jsonify({'error': 'Model not loaded'}), 503
        
        start_time = time.time()
        ranking, rewards = service.inference_rank(prompt, image_list)
        elapsed = time.time() - start_time
        
        # 确保 ranking 和 rewards 是列表（处理单张图片的情况）
        if not isinstance(ranking, list):
            ranking = [ranking]
        if not isinstance(rewards, list):
            rewards = [rewards]
        
        # 确保长度匹配
        if len(ranking) != len(image_list) or len(rewards) != len(image_list):
            raise ValueError(f"数据长度不匹配: ranking={len(ranking)}, rewards={len(rewards)}, image_list={len(image_list)}")
        
        # 记录排序结果和每张图片的评分
        logger.info(f"[RANK] 排序完成 - 耗时: {elapsed:.4f}秒")
        logger.info(f"[RANK] 排序结果 (ranking): {ranking}")
        logger.info(f"[RANK] 奖励分数 (rewards): {rewards}")
        
        # ranking[i] 表示原始索引为 i 的图片的排名（从1开始）
        # 按排名顺序记录每张图片的路径和评分
        # 创建一个从排名到原始索引的映射
        rank_to_index = {rank: idx for idx, rank in enumerate(ranking)}
        
        # 按排名从高到低（1, 2, 3...）显示
        for rank_value in sorted(rank_to_index.keys()):
            original_idx = rank_to_index[rank_value]
            if original_idx >= len(image_list) or original_idx >= len(rewards):
                logger.warning(f"[RANK] 索引越界: original_idx={original_idx}, image_list长度={len(image_list)}, rewards长度={len(rewards)}")
                continue
            img_path = image_list[original_idx]
            reward = rewards[original_idx]
            logger.info(f"[RANK] 排名 {rank_value}: 图片路径={img_path}, 评分={reward:.4f}, 原始索引={original_idx}")
        
        return jsonify({
            'ranking': ranking,
            'rewards': rewards,
            'inference_time': elapsed
        })
    except Exception as e:
        logger.error(f"[RANK] 处理请求时发生错误: {str(e)}", exc_info=True)
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    # 预先加载模型
    service = get_service()
    if not service.is_loaded():
        logger.info("正在加载模型...")
        start_time = time.time()
        service.load_model()
        load_time = time.time() - start_time
        logger.info(f"模型加载完成，耗时: {load_time:.2f} 秒")
    
    # 启动 HTTP 服务
    port = int(os.environ.get('PORT', 5000))
    logger.info(f"\n启动 HTTP 服务，端口: {port}")
    logger.info(f"API 文档:")
    logger.info(f"  GET  /health - 健康检查")
    logger.info(f"  POST /score - 计算图片分数")
    logger.info(f"  POST /rank  - 对多张图片排序\n")
    
    app.run(host='0.0.0.0', port=port, debug=False)

