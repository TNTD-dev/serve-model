#!/usr/bin/env python3
"""
Script để setup ngrok cho cả FastAPI và Streamlit
Chạy: python setup_ngrok.py
"""

import subprocess
import sys

# Cài đặt pyngrok nếu chưa có
try:
    import pyngrok
except ImportError:
    print("Đang cài đặt pyngrok...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", "pyngrok"])

from pyngrok import ngrok

print("=" * 60)
print("🚀 Setting up ngrok tunnels...")
print("=" * 60)

# Expose FastAPI (port 8000)
print("\n1. Exposing FastAPI server (port 8000)...")
api_url = ngrok.connect(8000)
print(f"   ✓ FastAPI URL: {api_url}")

# Expose Streamlit (port 8501)
print("\n2. Exposing Streamlit UI (port 8501)...")
ui_url = ngrok.connect(8501)
print(f"   ✓ Streamlit UI URL: {ui_url}")

print("\n" + "=" * 60)
print("✅ Setup hoàn tất!")
print("=" * 60)
print(f"\n📡 API Endpoints:")
print(f"   - Health: {api_url}/health")
print(f"   - Generate: {api_url}/generate")
print(f"\n🌐 UI Chat:")
print(f"   - Streamlit: {ui_url}")
print(f"\n💡 Share URL này cho team:")
print(f"   👉 {ui_url}")
print(f"\n⚠ Lưu ý:")
print(f"   - URLs chỉ hoạt động khi server đang chạy")
print(f"   - Để dừng ngrok: nhấn Ctrl+C hoặc đóng terminal")
print("=" * 60)

# Giữ script chạy để ngrok không đóng
try:
    input("\nNhấn Enter để dừng ngrok...")
except KeyboardInterrupt:
    print("\n\nĐang đóng ngrok tunnels...")
    ngrok.kill()
    print("✓ Đã đóng")

