# FastAPI Qwen Model Server

Server FastAPI để host model Qwen/Qwen2.5-1.5B-Instruct, có thể chạy trên local machine hoặc Google Colab.

## Mô tả

Server này cung cấp REST API để generate text sử dụng model Qwen2.5-1.5B-Instruct từ Hugging Face. Server được xây dựng với FastAPI và tự động load model khi khởi động.

## Cài đặt

### Local Machine

1. Clone repository:
```bash
git clone <your-repo-url>
cd host-model
```

2. Cài đặt dependencies:
```bash
pip install -r requirements.txt
```

Hoặc nếu dùng uv:
```bash
uv pip install -r requirements.txt
```

3. Chạy server:
```bash
uvicorn server:app --host 0.0.0.0 --port 8000
```

Server sẽ tự động download và load model khi khởi động (lần đầu có thể mất vài phút).

### Google Colab

Xem file `run_colab.ipynb` để có hướng dẫn chi tiết. Hoặc làm theo các bước sau:

1. Upload repository lên Colab
2. Chạy các cell trong notebook `run_colab.ipynb`
3. Server sẽ chạy trên Colab và có thể access qua ngrok (nếu cần)

## API Endpoints

### GET `/`
Thông tin về API

**Response:**
```json
{
  "message": "LLM Server API",
  "version": "1.0.0",
  "endpoints": {
    "health": "/health",
    "generate": "/generate (POST)"
  }
}
```

### GET `/health`
Kiểm tra trạng thái server và model

**Response:**
```json
{
  "status": "healthy",
  "model_loaded": true,
  "model_name": "Qwen/Qwen2.5-1.5B-Instruct"
}
```

### POST `/generate`
Generate text từ prompt

**Request Body:**
```json
{
  "prompt": "Xin chào, bạn là ai?",
  "max_tokens": 256,
  "temperature": 0.7,
  "do_sample": true
}
```

**Parameters:**
- `prompt` (required): Input prompt, độ dài 1-4096 ký tự
- `max_tokens` (optional, default: 256): Số token tối đa để generate, 1-2048
- `temperature` (optional, default: 0.7): Sampling temperature, 0.0-2.0
- `do_sample` (optional, default: true): Có sử dụng sampling hay không

**Response:**
```json
{
  "response": "Xin chào! Tôi là một trợ lý AI...",
  "prompt": "Xin chào, bạn là ai?",
  "max_tokens": 256
}
```

## Ví dụ sử dụng

### Python

```python
import requests

# Health check
response = requests.get("http://localhost:8000/health")
print(response.json())

# Generate text
data = {
    "prompt": "Giải thích về machine learning",
    "max_tokens": 200,
    "temperature": 0.7
}
response = requests.post("http://localhost:8000/generate", json=data)
print(response.json()["response"])
```

### cURL

```bash
# Health check
curl http://localhost:8000/health

# Generate text
curl -X POST http://localhost:8000/generate \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Xin chào, bạn là ai?",
    "max_tokens": 256,
    "temperature": 0.7
  }'
```

## Yêu cầu hệ thống

- Python >= 3.12
- RAM: Tối thiểu 4GB (khuyến nghị 8GB+)
- GPU: Không bắt buộc nhưng khuyến nghị để tăng tốc độ inference
- Disk: ~3GB để lưu model cache

## Lưu ý

- Lần đầu chạy sẽ download model từ Hugging Face (~3GB), có thể mất vài phút
- Model sẽ được cache tại `~/.cache/huggingface/`
- Server tự động detect GPU/CPU và load model phù hợp
- Nếu gặp lỗi CUDA Out of Memory, server sẽ fallback về CPU

## Troubleshooting

### Model không load được
- Kiểm tra kết nối internet (để download model)
- Kiểm tra dung lượng disk còn đủ
- Xem logs để biết lỗi cụ thể

### CUDA Out of Memory
- Model sẽ tự động fallback về CPU
- Hoặc giảm `max_tokens` trong request

### Server không start
- Kiểm tra port 8000 có đang được sử dụng không
- Thử đổi port: `uvicorn server:app --port 8001`

## License

MIT

