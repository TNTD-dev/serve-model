#!/usr/bin/env python3
"""
Script để chạy Streamlit app
Có thể chạy: python run_streamlit.py
"""

import subprocess
import sys

if __name__ == "__main__":
    # Chạy streamlit với các options
    subprocess.run([
        sys.executable, "-m", "streamlit", "run",
        "streamlit_app.py",
        "--server.port", "8501",
        "--server.address", "0.0.0.0"
    ])

