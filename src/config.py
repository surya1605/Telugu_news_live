import os
from typing import List, Dict, Any

class Config:
    # RSS Feed URLs - Test feeds
    RSS_FEEDS: List[str] = [
        "https://feeds.bbci.co.uk/news/rss.xml",  # BBC News
        "https://rss.cnn.com/rss/edition.rss",    # CNN
        "https://feeds.reuters.com/Reuters/worldNews",  # Reuters World News
        # Add Telugu news feeds when available
    ]

    # Polling intervals
    POLL_INTERVAL_MINUTES: int = 60  # Poll every hour

    # Database or storage settings (placeholder)
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///news.db")

    # AI Model settings (Ollama)
    AI_MODEL_ENDPOINT: str = os.getenv("OLLAMA_HOST", "http://localhost:11434")
    AI_MODEL_API_KEY: str = ""  # Ollama doesn't need API keys
    AI_MODEL_NAME: str = os.getenv("OLLAMA_MODEL", "phi3:latest")  # Good multilingual model

    # Output settings
    OUTPUT_LANGUAGES: List[str] = ["te"]  # Telugu
    OUTPUT_VERSIONS: List[str] = ["aggressive", "general"]

    # Hardware requirements (for documentation)
    HARDWARE_REQUIREMENTS: Dict[str, Any] = {
        "cpu": "4 cores",
        "ram": "8GB",
        "storage": "100GB SSD",
        "network": "Stable internet for RSS polling and AI API calls"
    }

    # Scale settings
    MAX_ARTICLES_PER_DAY: int = 500
    RETRY_ATTEMPTS: int = 3
    TIMEOUT_SECONDS: int = 30

    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "logs/news_pipeline.log"

    # Publishing settings
    PUBLISH_TIME_IST: str = "06:00"  # 6 AM IST
    SELF_PUBLISH_GUARDRAILS: bool = True
    HUMAN_IN_LOOP: bool = True