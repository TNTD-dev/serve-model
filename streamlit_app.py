"""
Streamlit Chat UI để test Qwen Model
Gọi API từ FastAPI server
"""

import streamlit as st
import requests
import time
from typing import List, Dict

# Page config
st.set_page_config(
    page_title="Qwen Chat",
    page_icon="🤖",
    layout="wide"
)

# API Configuration
API_URL = st.sidebar.text_input(
    "API URL",
    value="http://localhost:8000",
    help="URL của FastAPI server (localhost hoặc ngrok URL)"
)

# Settings
st.sidebar.header("⚙️ Settings")
temperature = st.sidebar.slider("Temperature", 0.0, 2.0, 0.7, 0.1)
max_tokens = st.sidebar.slider("Max Tokens", 50, 2048, 256, 50)
do_sample = st.sidebar.checkbox("Use Sampling", value=True)

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Title
st.title("🤖 Qwen Chat Interface")
st.markdown("Chat với Qwen2.5-1.5B-Instruct model")

# Display chat history
chat_container = st.container()
with chat_container:
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

# Chat input
if prompt := st.chat_input("Nhập message của bạn..."):
    # Add user message to chat history
    st.session_state.messages.append({"role": "user", "content": prompt})
    
    # Display user message
    with st.chat_message("user"):
        st.markdown(prompt)
    
    # Display assistant response
    with st.chat_message("assistant"):
        with st.spinner("Đang generate..."):
            try:
                # Call API
                response = requests.post(
                    f"{API_URL}/generate",
                    json={
                        "prompt": prompt,
                        "max_tokens": max_tokens,
                        "temperature": temperature,
                        "do_sample": do_sample
                    },
                    timeout=120  # 2 minutes timeout
                )
                
                if response.status_code == 200:
                    result = response.json()
                    assistant_response = result["response"]
                    st.markdown(assistant_response)
                    st.session_state.messages.append({"role": "assistant", "content": assistant_response})
                else:
                    error_msg = f"Lỗi {response.status_code}: {response.text}"
                    st.error(error_msg)
                    st.session_state.messages.append({"role": "assistant", "content": error_msg})
                    
            except requests.exceptions.ConnectionError:
                error_msg = "❌ Không thể kết nối đến API server. Kiểm tra lại API URL và đảm bảo server đang chạy."
                st.error(error_msg)
                st.session_state.messages.append({"role": "assistant", "content": error_msg})
            except requests.exceptions.Timeout:
                error_msg = "⏱️ Request timeout. Thử lại với max_tokens nhỏ hơn."
                st.error(error_msg)
                st.session_state.messages.append({"role": "assistant", "content": error_msg})
            except Exception as e:
                error_msg = f"❌ Lỗi: {str(e)}"
                st.error(error_msg)
                st.session_state.messages.append({"role": "assistant", "content": error_msg})

# Clear chat button
if st.sidebar.button("🗑️ Clear Chat", type="secondary"):
    st.session_state.messages = []
    st.rerun()

# Health check
st.sidebar.markdown("---")
if st.sidebar.button("🔍 Check API Health"):
    try:
        response = requests.get(f"{API_URL}/health", timeout=5)
        if response.status_code == 200:
            health = response.json()
            if health.get("model_loaded"):
                st.sidebar.success("✅ API đang hoạt động")
                st.sidebar.info(f"Model: {health.get('model_name', 'Unknown')}")
            else:
                st.sidebar.warning("⚠️ Model chưa load xong")
        else:
            st.sidebar.error(f"❌ API lỗi: {response.status_code}")
    except Exception as e:
        st.sidebar.error(f"❌ Không thể kết nối: {str(e)}")

# Footer
st.sidebar.markdown("---")
st.sidebar.markdown("### 📝 Hướng dẫn")
st.sidebar.markdown("""
1. Đảm bảo FastAPI server đang chạy
2. Nhập API URL (localhost hoặc ngrok)
3. Nhập message và chat!
""")

