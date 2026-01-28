from typing import Dict, List, Optional
from bs4 import BeautifulSoup
from config import Config
from logger import logger

class ContentEnricher:
    def __init__(self):
        self.categories = ['politics', 'sports', 'technology', 'health', 'entertainment', 'business']

    def extract_images(self, html: str) -> List[str]:
        """Extract image URLs from HTML."""
        try:
            soup = BeautifulSoup(html, 'html.parser')
            images = []
            for img in soup.find_all('img'):
                src = img.get('src')
                if src and src.startswith('http'):
                    images.append(src)
            logger.info(f"Extracted {len(images)} images")
            return images
        except Exception as e:
            logger.error(f"Error extracting images: {str(e)}")
            return []

    def assign_tags_and_category(self, title: str, content: str) -> Dict[str, any]:
        """Assign tags and category based on content."""
        # Simple keyword-based categorization (placeholder)
        text = (title + ' ' + content).lower()

        category = 'general'
        for cat in self.categories:
            if cat in text:
                category = cat
                break

        # Extract tags (placeholder: simple word frequency)
        words = text.split()
        tags = [word for word in words if len(word) > 4][:5]  # Top 5 long words as tags

        return {
            'category': category,
            'tags': tags
        }