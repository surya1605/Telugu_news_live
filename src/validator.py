from typing import Dict, Optional
from config import Config
from logger import logger

class ContentValidator:
    def __init__(self):
        self.min_length = 200  # Minimum content length
        self.max_length = 10000  # Maximum content length

    def validate_content(self, content: str) -> bool:
        """Validate generated content."""
        try:
            if not content or len(content.strip()) < self.min_length:
                logger.warning("Content too short")
                return False

            if len(content) > self.max_length:
                logger.warning("Content too long")
                return False

            # Check for Telugu characters (basic check)
            telugu_chars = any('\u0c00' <= char <= '\u0c7f' for char in content)
            if not telugu_chars:
                logger.warning("Content does not contain Telugu characters")
                return False

            logger.info("Content validation passed")
            return True

        except Exception as e:
            logger.error(f"Error validating content: {str(e)}")
            return False