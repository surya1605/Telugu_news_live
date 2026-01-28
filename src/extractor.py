from bs4 import BeautifulSoup
from typing import Optional, List
import re
from config import Config
from logger import logger

class ContentExtractor:
    def __init__(self):
        self.unwanted_selectors = [
            'nav', 'header', 'footer', '.navigation', '.menu', '.sidebar',
            '.related-articles', '.recommended', '.ads', '.advertisement',
            '.social-share', '.share-buttons', '.comments', '.comment-section',
            '.promoted', '.sponsored', '.widget', '.popup', '.modal'
        ]
        self.unwanted_patterns = [
            re.compile(r'advertisement', re.I),
            re.compile(r'sponsored content', re.I),
            re.compile(r'you might also like', re.I),
            re.compile(r'related articles', re.I),
            re.compile(r'share this', re.I)
        ]

    def extract_clean_content(self, html: str) -> Optional[str]:
        """Extract clean editorial content from HTML."""
        try:
            soup = BeautifulSoup(html, 'html.parser')

            # Remove unwanted elements
            self._remove_unwanted_elements(soup)

            # Find main content area
            main_content = self._find_main_content(soup)
            if not main_content:
                logger.warning("Could not find main content area")
                return None

            # Extract text with heuristics
            clean_text = self._extract_text_with_heuristics(main_content)

            # Clean and filter text
            clean_text = self._clean_text(clean_text)

            if len(clean_text.strip()) < 100:  # Minimum content length
                logger.warning("Extracted content too short")
                return None

            logger.info(f"Extracted clean content: {len(clean_text)} characters")
            return clean_text

        except Exception as e:
            logger.error(f"Error extracting content: {str(e)}")
            return None

    def _remove_unwanted_elements(self, soup: BeautifulSoup):
        """Remove navigation, ads, related content, etc."""
        for selector in self.unwanted_selectors:
            for element in soup.select(selector):
                element.decompose()

        # Remove elements with unwanted text patterns
        for element in soup.find_all(text=True):
            if any(pattern.search(element) for pattern in self.unwanted_patterns):
                element.parent.decompose()

    def _find_main_content(self, soup: BeautifulSoup) -> Optional[BeautifulSoup]:
        """Find the main article content using various heuristics."""
        # Try common selectors for article content
        selectors = [
            'article', '.article', '.content', '.post', '.entry',
            '[role="main"]', '.main-content', '#main-content'
        ]

        for selector in selectors:
            content = soup.select_one(selector)
            if content:
                return content

        # Fallback: find div with most paragraphs
        divs = soup.find_all('div')
        if divs:
            best_div = max(divs, key=lambda d: len(d.find_all('p')))
            if len(best_div.find_all('p')) > 2:
                return best_div

        # Last resort: body
        return soup.body or soup

    def _extract_text_with_heuristics(self, content: BeautifulSoup) -> str:
        """Extract text using text density and structure heuristics."""
        paragraphs = content.find_all('p')
        text_blocks = []

        for p in paragraphs:
            text = p.get_text().strip()
            if self._is_editorial_content(text):
                text_blocks.append(text)

        return '\n\n'.join(text_blocks)

    def _is_editorial_content(self, text: str) -> bool:
        """Check if text is likely editorial content."""
        if len(text) < 20:
            return False

        # Exclude short promotional text
        if len(text.split()) < 5:
            return False

        # Exclude text with too many links or special chars
        link_density = text.count('http') + text.count('www.')
        if link_density > 2:
            return False

        # Exclude text that looks like menus or ads
        menu_words = ['menu', 'navigation', 'advertisement', 'sponsored', 'click here']
        if any(word in text.lower() for word in menu_words):
            return False

        return True

    def _clean_text(self, text: str) -> str:
        """Clean extracted text."""
        # Remove extra whitespace
        text = re.sub(r'\n\s*\n', '\n\n', text)
        text = re.sub(r' +', ' ', text)

        # Remove non-breaking spaces and other unicode spaces
        text = re.sub(r'\u00a0', ' ', text)
        text = re.sub(r'\u200b', '', text)

        return text.strip()