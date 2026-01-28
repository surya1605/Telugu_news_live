import requests
import time
from typing import Optional, Dict, Any
from config import Config
from logger import logger

class ArticleFetcher:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })

    def fetch_article(self, url: str, retries: int = Config.RETRY_ATTEMPTS) -> Optional[str]:
        """Fetch the HTML content of an article URL with retries."""
        for attempt in range(retries):
            try:
                logger.info(f"Fetching article: {url} (attempt {attempt + 1})")
                response = self.session.get(url, timeout=Config.TIMEOUT_SECONDS)
                response.raise_for_status()
                logger.info(f"Successfully fetched article: {url}")
                return response.text
            except requests.RequestException as e:
                logger.warning(f"Failed to fetch {url} on attempt {attempt + 1}: {str(e)}")
                if attempt < retries - 1:
                    time.sleep(2 ** attempt)  # Exponential backoff
        logger.error(f"Failed to fetch article after {retries} attempts: {url}")
        return None