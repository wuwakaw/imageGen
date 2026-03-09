# AI图像生成项目

基于 DeerAPI 的 AI 图像生成工具，支持文生图、图生图和批量生成功能。

## 功能特性

- **文生图**: 根据文字提示生成图片
- **图生图**: 根据文字提示和参考图片生成图片
- **批量生成**: 基于同一张参考图片，批量生成多张不同要求的图片

## 项目结构

```
imageGen/
├── backend/
│   ├── app.py              # Flask主应用
│   ├── deer_api_client.py  # DeerAPI调用封装
│   └── requirements.txt    # Python依赖
├── frontend/
│   ├── index.html         # 主页面
│   └── style.css          # 样式文件
└── README.md             # 项目说明
```

## 快速开始

### 1. 后端设置

```bash
# 进入后端目录
cd backend

# 安装依赖
pip install -r requirements.txt

# 启动Flask服务
python app.py
```

后端服务将在 `http://localhost:5000` 启动

### 2. 前端使用

直接在浏览器中打开 `frontend/index.html` 文件即可使用。

## API 接口

### 文生图

**接口**: `POST /api/text-to-image`

**请求体**:
```json
{
  "prompt": "生成要求",
  "aspect_ratio": "1:1"
}
```

**返回**:
```json
{
  "success": true,
  "image_url": "...",
  "base64": "..."
}
```

### 图生图

**接口**: `POST /api/image-to-image`

**请求体**:
```json
{
  "prompt": "生成要求",
  "aspect_ratio": "1:1",
  "image_base64": "...",
  "image_format": "png"
}
```

**返回**:
```json
{
  "success": true,
  "image_url": "...",
  "base64": "..."
}
```

### 批量生成

**接口**: `POST /api/batch-generate`

**请求体**:
```json
{
  "reference_image_base64": "...",
  "reference_image_format": "png",
  "items": [
    {"prompt": "生成要求1"},
    {"prompt": "生成要求2"}
  ],
  "aspect_ratio": "1:1"
}
```

**返回**:
```json
[
  {
    "success": true,
    "prompt": "生成要求1",
    "image_url": "...",
    "base64": "..."
  }
]
```

## 配置 DeerAPI

如需使用真实的 DeerAPI 服务，请编辑 `backend/deer_api_client.py` 文件：

```python
deer_client = DeerAPIClient(
    api_key="your_api_key_here",
    base_url="https://api.deer.ai"
)
```

然后将 `_real_api_call` 方法集成到各个生成方法中。

## 依赖项

- Flask 3.0.0
- Flask-CORS 4.0.0

## 开发说明

目前项目使用模拟数据进行演示，如需对接真实的 DeerAPI，请：

1. 在 `deer_api_client.py` 中配置 API 密钥
2. 根据实际 API 文档修改请求和响应格式
3. 调整 `_real_api_call` 方法的实现

## 许可证

MIT
