import base64
import os
from typing import Optional, Union, List
import time
import io


import requests

from dotenv import load_dotenv
from PIL import Image

load_dotenv()

DEERAPI_KEY = os.getenv("DEERAPI_KEY")
BASE_URL = "https://api.deerapi.com"


class DeerAPIClient:
    """DeerAPI client for Gemini image generation."""

    def __init__(self, api_key: Optional[str] = None, proxies: dict = None):
        self.api_key = api_key or DEERAPI_KEY
        if not self.api_key:
            raise ValueError("API key not found in environment variables")

    def generate_image(
        self,
        prompt: str,
        model: str = "gemini-3-pro-image-preview",
        aspect_ratio: str = "1:1",
        image_size: str = "4K",
        image: Union[str, List[str]] = None,
        image_format: Union[str, List[str]] = "jpeg",
    ) -> bytes:
        """
        Generate an image using the DeerAPI Gemini endpoint.

        Args:
            prompt: Text prompt for image generation
            model: Model name (default: gemini-3-pro-image-preview)
            aspect_ratio: Image aspect ratio (e.g., "1:1", "16:9")
            image_size: Image size (e.g., "4K", "2K")
            image: Reference image base64 data, or a list of multiple reference images
            image_format: Reference image format (jpeg, png, etc.), or a list of formats matching the images

        Returns:
            Image bytes data
        """
        url = f"{BASE_URL}/v1beta/models/{model}:generateContent"

        headers = {
            "Authorization": self.api_key,
            "Content-Type": "application/json",
        }
        parts = [{"text": prompt}]
        if image:
            # Support both single image and multiple images
            if isinstance(image, list):
                # If image_format is a string, use it for all images
                if isinstance(image_format, str):
                    image_formats = [image_format] * len(image)
                else:
                    image_formats = image_format

                # Ensure the number of formats matches the number of images
                if len(image_formats) != len(image):
                    raise ValueError(f"Number of image formats ({len(image_formats)}) must match number of images ({len(image)})")

                for img_data, fmt in zip(image, image_formats):
                    parts.append({"inline_data": {"mime_type": f"image/{fmt}", "data": img_data}})
            else:
                parts.append({"inline_data": {"mime_type": f"image/{image_format}", "data": image}})

        payload = {
            "contents": [{
                "role": "user",
                "parts": parts
            }],
            "generationConfig": {
                "responseModalities": ["IMAGE"],
                "imageConfig": {
                    "aspectRatio": aspect_ratio,
                    "imageSize": image_size,
                },
            },
        }

        # Generate curl command
#         import json
#         curl_cmd = f"""curl --location --request POST '{url}' \\
# --header 'Authorization: {self.api_key}' \\
# --header 'Content-Type: application/json' \\
# --data-raw '{json.dumps(payload, ensure_ascii=False).replace("'", "\\'")}'
# """
#         print("CURL command:")
#         print(curl_cmd)

        response = requests.post(url, headers=headers, json=payload)
        response.raise_for_status()

        data = response.json()

        # Extract base64 image data from response
        candidates = data.get("candidates", [])
        if not candidates:
            raise ValueError("No candidates in response")

        content = candidates[0].get("content", {})
        parts = content.get("parts", [])

        for part in parts:
            inline_data = part.get("inlineData", {})
            if "data" in inline_data:
                return base64.b64decode(inline_data["data"])

        raise ValueError("No image data found in response")

    def generate_image_to_file(
        self,
        prompt: str,
        **kwargs,
    ) -> bytes:
        """
        Generate an image and save it to a file.

        Args:
            prompt: Text prompt for image generation
            output_path: Path to save the generated image
            **kwargs: Additional arguments passed to generate_image
        """
        random_number = int(time.time())
        output_path = f"test__{random_number}.png"

        image_data = self.generate_image(prompt, **kwargs)
        with open(output_path, "wb") as f:
            f.write(image_data)
        return image_data

    def text_to_image(self, prompt: str, model: str = "gemini-2.5-flash-image", aspect_ratio: str = "1:1") -> dict:
        """
        文生图 - 根据文字提示生成图片

        Args:
            prompt: 文字提示
            model: 模型名称 (gemini-2.5-flash-image, gemini-3-pro-image)
            aspect_ratio: 图片比例 (1:1, 4:3, 3:4, 16:9, 9:16)

        Returns:
            包含image_url和base64的字典
        """
        try:
            image_bytes = self.generate_image_to_file(
                prompt=prompt,
                model=model,
                aspect_ratio=aspect_ratio,
                image_size="4K"
            )
            base64_data = base64.b64encode(image_bytes).decode('utf-8')

            return {
                "image_url": "",
                "base64": base64_data
            }
        except Exception as e:
            raise Exception(f"文生图API调用失败: {str(e)}")

    def image_to_image(self, prompt: str, aspect_ratio: str = "1:1",
                      reference_image_base64: Union[str, List[str]] = None, image_format: Union[str, List[str]] = "png",
                      model: str = "gemini-2.5-flash-image") -> dict:
        """
        图生图 - 根据文字提示和参考图片生成图片

        Args:
            prompt: 文字提示
            model: 模型名称 (gemini-2.5-flash-image, gemini-3-pro-image)
            aspect_ratio: 图片比例
            reference_image_base64: 参考图片的base64编码，或多个参考图片的base64列表
            image_format: 图片格式 (png, jpg, etc.)，或多个图片格式的列表

        Returns:
            包含image_url和base64的字典
        """
        try:
            image_bytes = self.generate_image_to_file(
                prompt=prompt,
                model=model,
                aspect_ratio=aspect_ratio,
                image_size="4K",
                image=reference_image_base64,
                image_format=image_format
            )
            base64_data = base64.b64encode(image_bytes).decode('utf-8')

            return {
                "image_url": "",
                "base64": base64_data
            }
        except Exception as e:
            raise Exception(f"图生图API调用失败: {str(e)}")

    def batch_generate(self, reference_image_base64: Union[str, List[str]] = None, image_format: Union[str, List[str]] = "png",
                       prompts: list = None, aspect_ratio: str = "1:1",
                       model: str = "gemini-2.5-flash-image") -> list:
        """
        批量生成 - 基于参考图片（支持多张），批量生成多张图片

        Args:
            reference_image_base64: 参考图片的base64编码，或多个参考图片的base64列表
            image_format: 图片格式，或多个图片格式的列表
            model: 模型名称 (gemini-2.5-flash-image, gemini-3-pro-image)
            prompts: 提示词列表
            aspect_ratio: 图片比例

        Returns:
            包含所有生成图片的列表
        """
        try:
            results = []
            for prompt in prompts:
                image_bytes = self.generate_image_to_file(
                    prompt=prompt,
                    model=model,
                    aspect_ratio=aspect_ratio,
                    image_size="4K",
                    image=reference_image_base64,
                    image_format=image_format
                )
                base64_data = base64.b64encode(image_bytes).decode('utf-8')

                results.append({
                    "image_url": "",
                    "base64": base64_data
                })
            return results
        except Exception as e:
            raise Exception(f"批量生成API调用失败: {str(e)}")

    def process_image_for_api(self, image_path: str) -> str:
        """
        处理图片用于API调用，转换为JPEG格式并获取base64编码

        Args:
            image_path: 图片文件路径

        Returns:
            base64编码的图片数据
        """
        try:
            # 打开图片
            image = Image.open(image_path)

            # 转换为RGB模式（如果是RGBA）
            if image.mode in ('RGBA', 'P'):
                image = image.convert('RGB')

            # 转换为JPEG格式并获取base64
            buffer = io.BytesIO()
            image.save(buffer, format='JPEG')
            base64_data = base64.b64encode(buffer.getvalue()).decode('utf-8')

            return base64_data
        except Exception as e:
            raise Exception(f"图片处理失败: {str(e)}")