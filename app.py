"""
Flask主应用 - AI图像生成服务
提供文生图、图生图、批量生成接口
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import logging
import sys
import os

# 添加backend目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from image_gen import DeerAPIClient

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# 创建Flask应用
app = Flask(__name__)
CORS(app)  # 启用CORS跨域支持

# 初始化DeerAPI客户端
deer_client = DeerAPIClient()


@app.route('/', methods=['GET'])
def index():
    """根路径 - 健康检查"""
    return jsonify({
        "status": "ok",
        "message": "AI图像生成服务运行中",
        "endpoints": [
            "POST /api/text-to-image - 文生图",
            "POST /api/image-to-image - 图生图",
            "POST /api/batch-generate - 批量生成"
        ]
    })


@app.route('/api/text-to-image', methods=['POST'])
def text_to_image():
    """
    文生图接口

    请求体:
        {
            "prompt": "生成要求",
            "model": "gemini-2.5-flash-image",  # 可选，默认gemini-2.5-flash-image
            "aspect_ratio": "1:1"  # 可选，默认1:1
        }

    返回:
        {
            "success": true/false,
            "image_url": "...",
            "base64": "...",
            "error": "..."  # 失败时
        }
    """
    try:
        # 获取请求参数
        data = request.get_json()

        if not data or 'prompt' not in data:
            return jsonify({
                "success": False,
                "error": "缺少必需参数: prompt"
            }), 400

        prompt = data.get('prompt', '').strip()
        model = data.get('model', 'gemini-2.5-flash-image')
        aspect_ratio = data.get('aspect_ratio', '1:1')

        # 验证参数
        if not prompt:
            return jsonify({
                "success": False,
                "error": "提示词不能为空"
            }), 400

        # valid_models = ['gemini-2.5-flash-image', 'gemini-3-pro-image']
        # if model not in valid_models:
        #     return jsonify({
        #         "success": False,
        #         "error": f"无效的模型，支持的值: {', '.join(valid_models)}"
        #     }), 400

        valid_ratios = ['1:1', '4:3', '3:4', '16:9', '9:16']
        if aspect_ratio not in valid_ratios:
            return jsonify({
                "success": False,
                "error": f"无效的图片比例，支持的值: {', '.join(valid_ratios)}"
            }), 400

        logger.info(f"文生图请求: prompt='{prompt}', model={model}, aspect_ratio={aspect_ratio}")

        # 调用DeerAPI
        result = deer_client.text_to_image(prompt=prompt, model=model, aspect_ratio=aspect_ratio)

        logger.info(f"文生图成功: image_url={result.get('image_url')}")

        return jsonify({
            "success": True,
            "image_url": result.get('image_url'),
            "base64": result.get('base64')
        })

    except Exception as e:
        logger.error(f"文生图接口错误: {str(e)}", exc_info=True)
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route('/api/image-to-image', methods=['POST'])
def image_to_image():
    """
    图生图接口

    请求体:
        {
            "prompt": "生成要求",
            "model": "gemini-2.5-flash-image",  # 可选，默认gemini-2.5-flash-image
            "aspect_ratio": "1:1",
            "image_base64": ["...", "..."] | "...",  # 支持多张图片
            "image_format": ["png", "jpg"] | "png"  # 支持多个格式，对应图片数量
        }

    返回:
        {
            "success": true/false,
            "image_url": "...",
            "base64": "...",
            "error": "..."
        }
    """
    try:
        # 获取请求参数
        data = request.get_json()

        if not data:
            return jsonify({
                "success": False,
                "error": "请求体不能为空"
            }), 400

        # 验证必需参数
        required_fields = ['prompt', 'image_base64', 'image_format']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    "success": False,
                    "error": f"缺少必需参数: {field}"
                }), 400

        prompt = data.get('prompt', '').strip()
        model = data.get('model', 'gemini-2.5-flash-image')
        aspect_ratio = data.get('aspect_ratio', '1:1')
        image_base64 = data.get('image_base64')
        image_format = data.get('image_format')

        # 支持单张图片和多张图片
        if isinstance(image_format, str):
            image_format = image_format.strip()

        # 验证参数
        if not prompt:
            return jsonify({
                "success": False,
                "error": "提示词不能为空"
            }), 400

        if not image_base64:
            return jsonify({
                "success": False,
                "error": "参考图片不能为空"
            }), 400

        # 验证图片和格式数量匹配
        if isinstance(image_base64, list) and isinstance(image_format, list):
            if len(image_base64) != len(image_format):
                return jsonify({
                    "success": False,
                    "error": f"图片数量({len(image_base64)})与格式数量({len(image_format)})不匹配"
                }), 400

        # valid_models = ['gemini-2.5-flash-image', 'gemini-3-pro-image']
        # if model not in valid_models:
        #     return jsonify({
        #         "success": False,
        #         "error": f"无效的模型，支持的值: {', '.join(valid_models)}"
        #     }), 400

        valid_ratios = ['1:1', '4:3', '3:4', '16:9', '9:16']
        if aspect_ratio not in valid_ratios:
            return jsonify({
                "success": False,
                "error": f"无效的图片比例，支持的值: {', '.join(valid_ratios)}"
            }), 400

        image_count = len(image_base64) if isinstance(image_base64, list) else 1
        logger.info(f"图生图请求: prompt='{prompt}', model={model}, aspect_ratio={aspect_ratio}, image_count={image_count}")

        # 调用DeerAPI
        result = deer_client.image_to_image(
            prompt=prompt,
            model=model,
            aspect_ratio=aspect_ratio,
            reference_image_base64=image_base64,
            image_format=image_format
        )

        logger.info(f"图生图成功: image_url={result.get('image_url')}")

        return jsonify({
            "success": True,
            "image_url": result.get('image_url'),
            "base64": result.get('base64')
        })

    except Exception as e:
        logger.error(f"图生图接口错误: {str(e)}", exc_info=True)
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route('/api/batch-generate', methods=['POST'])
def batch_generate():
    """
    批量生成接口

    请求体:
        {
            "reference_image_base64": ["...", "..."] | "...",  # 支持多张参考图片
            "reference_image_format": ["png", "jpg"] | "png",  # 支持多个格式，对应图片数量
            "items": [
                {"prompt": "生成要求1"},
                {"prompt": "生成要求2"}
            ],
            "model": "gemini-2.5-flash-image",  # 可选，默认gemini-2.5-flash-image
            "aspect_ratio": "1:1"
        }

    返回:
        [
            {
                "success": true/false,
                "image_url": "...",
                "base64": "...",
                "error": "...",
                "prompt": "..."
            }
        ]
    """
    try:
        # 获取请求参数
        data = request.get_json()

        if not data:
            return jsonify([
                {
                    "success": False,
                    "error": "请求体不能为空"
                }
            ]), 400

        # 验证必需参数
        required_fields = ['reference_image_base64', 'reference_image_format', 'items']
        for field in required_fields:
            if field not in data:
                return jsonify([
                    {
                        "success": False,
                        "error": f"缺少必需参数: {field}"
                    }
                ]), 400

        reference_image_base64 = data.get('reference_image_base64')
        reference_image_format = data.get('reference_image_format')
        items = data.get('items', [])
        model = data.get('model', 'gemini-2.5-flash-image')
        aspect_ratio = data.get('aspect_ratio', '1:1')

        # 支持单张图片和多张图片
        if isinstance(reference_image_format, str):
            reference_image_format = reference_image_format.strip()

        # 验证参数
        if not reference_image_base64:
            return jsonify([
                {
                    "success": False,
                    "error": "参考图片不能为空"
                }
            ]), 400

        # 验证图片和格式数量匹配
        if isinstance(reference_image_base64, list) and isinstance(reference_image_format, list):
            if len(reference_image_base64) != len(reference_image_format):
                return jsonify([
                    {
                        "success": False,
                        "error": f"图片数量({len(reference_image_base64)})与格式数量({len(reference_image_format)})不匹配"
                    }
                ]), 400

        if not isinstance(items, list) or len(items) == 0:
            return jsonify([
                {
                    "success": False,
                    "error": "items必须是非空数组"
                }
            ]), 400

        if len(items) > 10:
            return jsonify([
                {
                    "success": False,
                    "error": "批量生成最多支持10张图片"
                }
            ]), 400

        # valid_models = ['gemini-2.5-flash-image', 'gemini-3-pro-image']
        # if model not in valid_models:
        #     return jsonify([
        #         {
        #             "success": False,
        #             "error": f"无效的模型，支持的值: {', '.join(valid_models)}"
        #         }
        #     ]), 400

        # 验证每个item
        prompts = []
        for item in items:
            if not isinstance(item, dict) or 'prompt' not in item:
                return jsonify([
                    {
                        "success": False,
                        "error": "每个item必须包含prompt字段"
                    }
                ]), 400
            prompt = item.get('prompt', '').strip()
            if not prompt:
                return jsonify([
                    {
                        "success": False,
                        "error": "提示词不能为空"
                    }
                ]), 400
            prompts.append(prompt)

        valid_ratios = ['1:1', '4:3', '3:4', '16:9', '9:16']
        if aspect_ratio not in valid_ratios:
            return jsonify([
                {
                    "success": False,
                    "error": f"无效的图片比例，支持的值: {', '.join(valid_ratios)}"
                }
            ]), 400

        image_count = len(reference_image_base64) if isinstance(reference_image_base64, list) else 1
        logger.info(f"批量生成请求: {len(prompts)}张图片, model={model}, aspect_ratio={aspect_ratio}, ref_image_count={image_count}")

        # 调用DeerAPI
        results = deer_client.batch_generate(
            reference_image_base64=reference_image_base64,
            image_format=reference_image_format,
            prompts=prompts,
            model=model,
            aspect_ratio=aspect_ratio
        )

        # 构建响应
        response_results = []
        for i, (prompt, result) in enumerate(zip(prompts, results)):
            response_results.append({
                "success": True,
                "prompt": prompt,
                "image_url": result.get('image_url'),
                "base64": result.get('base64')
            })

        logger.info(f"批量生成成功: {len(response_results)}张图片")

        return jsonify(response_results)

    except Exception as e:
        logger.error(f"批量生成接口错误: {str(e)}", exc_info=True)
        return jsonify([
            {
                "success": False,
                "error": str(e)
            }
        ]), 500


@app.errorhandler(404)
def not_found(error):
    """404错误处理"""
    return jsonify({
        "success": False,
        "error": "接口不存在"
    }), 404


@app.errorhandler(500)
def internal_error(error):
    """500错误处理"""
    return jsonify({
        "success": False,
        "error": "服务器内部错误"
    }), 500


if __name__ == '__main__':
    logger.info("启动AI图像生成服务...")
    app.run(host='0.0.0.0', port=5000, debug=True)
