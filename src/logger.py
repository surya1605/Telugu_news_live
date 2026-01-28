import logging
import os
from config import Config

def setup_logger():
    logger = logging.getLogger("news_pipeline")
    logger.setLevel(getattr(logging, Config.LOG_LEVEL))

    # Create logs directory if not exists
    os.makedirs(os.path.dirname(Config.LOG_FILE), exist_ok=True)

    # File handler
    file_handler = logging.FileHandler(Config.LOG_FILE)
    file_handler.setLevel(getattr(logging, Config.LOG_LEVEL))

    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(getattr(logging, Config.LOG_LEVEL))

    # Formatter
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)

    # Add handlers
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    return logger

logger = setup_logger()