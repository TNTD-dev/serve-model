#!/usr/bin/env python3
"""
Main entry point để chạy FastAPI server
Có thể chạy trực tiếp: python main.py
"""

import uvicorn
from server import app

if __name__ == "__main__":
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info"
    )

