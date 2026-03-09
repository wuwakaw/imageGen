import base64
import os
from typing import Optional
import time

import requests
from dotenv import load_dotenv
from PIL import Image
from image_gen import DeerAPIClient

load_dotenv()

DEERAPI_KEY = os.getenv("DEERAPI_KEY", os.getenv("GEMINI_API_KEY"))
BASE_URL = "https://api.deerapi.com"


def test_generate_butterfly_image(prompt: str):
    """Test generating the Monarch butterfly anatomical sketch as per the curl command."""
    client = DeerAPIClient()

    random_number = int(time.time())
    image = Image.open("sourceimg/yjy.jpg")
    image2 = Image.open("sourceimg/1.jpg")

    # 获取多张图片的格式和base64编码
    import io
    images = [image, image2]
    image_formats = []
    base64_data_list = []

    for img in images:
        img_format = img.format or "JPEG"
        image_formats.append(img_format.lower())
        buffer = io.BytesIO()
        img.save(buffer, format=img_format)
        base64_data = base64.b64encode(buffer.getvalue()).decode('utf-8')
        base64_data_list.append(base64_data)

    print(f"Image formats: {image_formats}")
    print(f"Base64 lengths: {[len(d) for d in base64_data_list]}")


    try:
        client.generate_image_to_file(
            prompt=prompt,
            model="gemini-3.1-flash-image-preview",
            aspect_ratio="1:1",
            image_size="4K",
            image=base64_data_list,
            image_format=image_formats,
        )

    finally:
        print("[OK] Image generated successfully")
        # Clean up
        # if os.path.exists(output_path):
        #     os.remove(output_path)

if __name__ == "__main__":
    prompt1 = (
        "保留图 1 人物的面部、发型、姿势与原有背景，仅把服装换成图 2 的样式，衣服贴合身形、自然无违和"
    )
    prompt2 = (
        "给这个人物衣服"
    )
    prompt3 = (
        "作为一个商家，生成一个小男孩穿着这个衣服的图片，要求这个小男孩站在卧室中，牵着妈妈的手，作为商品展示图"
    )
    prompt4 = (
        "作为一个商家，生成一个小女孩穿着这个衣服的图片，这个小女孩坐在桌边读书，作为商品展示图"
    )
    prompt5 = (
        "作为一个商家，生成三个小孩子穿着这个衣服的图片，聚在一起玩耍，他们分别穿着蓝色，红色，绿色的衣服，作为商品展示图"
    )

    try:
        test_generate_butterfly_image(prompt1)
    except Exception as e:
        print(f"[FAIL] test_generate_butterfly_image failed: {e}")
