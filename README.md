# FastAPI Qwen Model Server

Server FastAPI để host model Qwen/Qwen2.5-1.5B-Instruct, có thể chạy trên local machine hoặc Google Colab.

## Mô tả

Server này cung cấp REST API và Streamlit UI để generate text sử dụng model Qwen2.5-1.5B-Instruct từ Hugging Face. Server được xây dựng với FastAPI và tự động load model khi khởi động.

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

3. Chạy FastAPI server:
```bash
python main.py
```
Hoặc:
```bash
uvicorn server:app --host 0.0.0.0 --port 8000
```

4. (Tùy chọn) Chạy Streamlit UI:
```bash
streamlit run streamlit_app.py
```
Hoặc:
```bash
python run_streamlit.py
```

Sau đó mở browser tại `http://localhost:8501` để sử dụng UI chat.

Server sẽ tự động download và load model khi khởi động (lần đầu có thể mất vài phút).

### Google Colab

Xem file `run_colab.ipynb` để có hướng dẫn chi tiết. Hoặc làm theo các bước sau:

1. Upload repository lên Colab
2. Chạy các cell trong notebook `run_colab.ipynb`:
   - Cell 1: Cài đặt dependencies
   - Cell 2: Chạy FastAPI server
   - Cell 3: Chạy Streamlit UI
   - Cell 4: Setup ngrok để public cho team
3. Copy ngrok URL và share cho team để test

## Streamlit Chat UI

### Sử dụng UI

1. **Local**: Sau khi chạy Streamlit, mở browser tại `http://localhost:8501`
2. **Colab**: Sau khi setup ngrok, share ngrok URL cho team

### Tính năng UI

- 💬 Chat interface đơn giản, đẹp mắt
- ⚙️ Settings sidebar để điều chỉnh temperature, max_tokens
- 📜 Chat history tự động lưu trong session
- 🔍 Health check button để kiểm tra API
- 🗑️ Clear chat button
- 🔄 Auto-detect API URL (localhost hoặc ngrok)

### Cấu hình API URL

Trong Streamlit UI, bạn có thể thay đổi API URL ở sidebar:
- Local: `http://localhost:8000`
- Ngrok: `https://xxxx-xxxx.ngrok.io` (khi chạy trên Colab)

## Public UI cho team

### Cách public trên Colab

1. Chạy FastAPI server (cell trong notebook)
2. Chạy Streamlit UI (cell trong notebook)
3. Setup ngrok để expose cả 2 ports:
   - Port 8000: FastAPI API
   - Port 8501: Streamlit UI
4. Copy Streamlit ngrok URL và share cho team
5. Team chỉ cần mở URL trong browser để chat

### Cách public local (nếu cần)

1. Chạy FastAPI: `python main.py`
2. Chạy Streamlit: `streamlit run streamlit_app.py`
3. Chạy ngrok script:
```bash
python setup_ngrok.py
```
4. Share Streamlit URL cho team

**Lưu ý**: URLs ngrok chỉ hoạt động khi server đang chạy. Nếu Colab timeout, cần chạy lại và lấy URL mới.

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

### Postman

#### 1. Test Health Check Endpoint

1. Mở Postman và tạo request mới
2. **Quan trọng:** Chọn method: **GET** (không phải POST!)
3. Nhập URL: `http://localhost:8000/health`
4. Click **Send**
5. Kết quả mong đợi:
```json
{
  "status": "healthy",
  "model_loaded": true,
  "model_name": "Qwen/Qwen2.5-1.5B-Instruct"
}
```

**⚠ Lưu ý:** Nếu bạn thấy lỗi `405 Method Not Allowed`, kiểm tra lại method phải là **GET**, không phải POST!

#### 2. Test Generate Endpoint

1. Tạo request mới trong Postman
2. **Quan trọng:** Chọn method: **POST** (không phải GET!)
3. Nhập URL: `http://localhost:8000/generate`
4. Vào tab **Headers**, thêm:
   - Key: `Content-Type`
   - Value: `application/json`
5. Vào tab **Body**, chọn **raw** và **JSON** (không phải form-data hay x-www-form-urlencoded!)
6. Nhập JSON body:
```json
{
  "prompt": "Xin chào, bạn là ai? Hãy giới thiệu về bản thân.",
  "max_tokens": 256,
  "temperature": 0.7,
  "do_sample": true
}
```
7. Click **Send**
8. Kết quả mong đợi:
```json
{
  "response": "Xin chào! Tôi là một trợ lý AI...",
  "prompt": "Xin chào, bạn là ai? Hãy giới thiệu về bản thân.",
  "max_tokens": 256
}
```

**⚠ Lưu ý:** 
- Nếu thấy lỗi `405 Method Not Allowed`, kiểm tra method phải là **POST**, không phải GET!
- Đảm bảo Body đang ở chế độ **raw** và **JSON**, không phải form-data

#### 3. Test với các tham số khác

Bạn có thể thử các prompt và tham số khác:

**Ví dụ 1: Creative writing**
```json
{
  "prompt": "Viết một câu chuyện ngắn về một robot học cách yêu",
  "max_tokens": 512,
  "temperature": 0.9,
  "do_sample": true
}
```

**Ví dụ 2: Technical explanation**
```json
{
  "prompt": "Giải thích về transformer architecture trong NLP",
  "max_tokens": 300,
  "temperature": 0.5,
  "do_sample": true
}
```

**Ví dụ 3: Minimal request (dùng defaults)**
```json
{
  "prompt": "Hello, how are you?"
}
```

#### 4. Lưu Collection trong Postman (Tùy chọn)

1. Tạo Collection mới: Click **New** → **Collection**
2. Đặt tên: "Qwen API"
3. Kéo các request vào collection
4. Lưu để dùng lại sau

#### Test API khi server chạy trên Google Colab

Khi server chạy trên Colab, server chỉ accessible từ bên trong Colab (localhost). Để test với Postman từ máy local của bạn, bạn cần expose server ra ngoài bằng **ngrok**.

**Cách 1: Dùng ngrok trong Colab Terminal (Khuyến nghị khi cell server đang block)**

Nếu cell server đang chạy và block, dùng terminal:

1. Trong Colab, click **"Code"** → **"New terminal"** (hoặc dùng icon terminal)
2. Chạy script:
```bash
python setup_ngrok.py
```

Hoặc chạy trực tiếp:
```bash
pip install -q pyngrok
python -c "from pyngrok import ngrok; url = ngrok.connect(8000); print(f'URL: {url}')"
```

3. Copy URL ngrok được hiển thị (ví dụ: `https://abc123.ngrok.io`)

4. Trong Postman, thay `http://localhost:8000` bằng ngrok URL:
   - Health check: `https://abc123.ngrok.io/health`
   - Generate: `https://abc123.ngrok.io/generate`

**Cách 2: Dùng ngrok trong notebook cell (nếu server chạy background)**

Nếu đã cập nhật cell server để chạy background, bạn có thể chạy cell ngrok bình thường:
```python
%pip install -q pyngrok
from pyngrok import ngrok
url = ngrok.connect(8000)
print(f"URL: {url}")
```

**Cách 2: Dùng Colab's built-in port forwarding (Nếu có)**

Một số phiên bản Colab có thể có port forwarding. Kiểm tra trong Colab UI xem có option "Change runtime type" → "Port forwarding" không.

**Lưu ý quan trọng:**
- URL ngrok sẽ thay đổi mỗi lần chạy lại (trừ khi dùng ngrok account có tên miền cố định)
- Server phải đang chạy trong Colab thì URL mới hoạt động
- Nếu Colab timeout, bạn cần chạy lại và lấy URL ngrok mới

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

### Lỗi 405 Method Not Allowed
Lỗi này xảy ra khi dùng sai HTTP method:
- **`/health`** endpoint: Phải dùng **GET**, không phải POST
- **`/generate`** endpoint: Phải dùng **POST**, không phải GET
- Kiểm tra trong Postman:
  1. Method dropdown phải đúng (GET cho health, POST cho generate)
  2. Body tab phải chọn **raw** và **JSON** (cho POST request)
  3. Headers phải có `Content-Type: application/json` (cho POST request)

**Ví dụ đúng:**
- ✅ `GET http://localhost:8000/health`
- ✅ `POST http://localhost:8000/generate` (với JSON body)
- ❌ `GET http://localhost:8000/generate` → 405 Error
- ❌ `POST http://localhost:8000/health` → 405 Error

## License

MIT

