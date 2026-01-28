#!/usr/bin/env python3
"""
FastAPI Service for Telugu News AI Generator
Run with: python run_api.py
"""

import os
import sys

# Set Ollama model
os.environ['OLLAMA_MODEL'] = 'phi3:latest'

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from api import app
import uvicorn
from logger import logger

if __name__ == "__main__":
    logger.info("🚀 Starting Telugu News AI Generator API")
    logger.info(f"📚 Using Ollama model: {os.environ['OLLAMA_MODEL']}")
    logger.info("📍 API available at: http://localhost:8000")
    logger.info("📖 API docs at: http://localhost:8000/docs")
    logger.info("")
    
    uvicorn.run(
        "api:app",
        host="0.0.0.0",
        port=8000,
        reload=False,
        log_level="info"
    )
