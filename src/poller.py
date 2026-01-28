import feedparser
import time
from typing import List, Dict, Set
from datetime import datetime, timedelta
from config import Config
from logger import logger

class RSSPoller:
    def __init__(self):
        self.seen_urls: Set[str] = set()
        self.last_poll_time = datetime.now() - timedelta(hours=1)

    def poll_feeds(self) -> List[Dict[str, str]]:
        """Poll RSS feeds and return new article URLs with metadata."""
        new_articles = []
        current_time = datetime.now()

        if (current_time - self.last_poll_time).total_seconds() < Config.POLL_INTERVAL_MINUTES * 60:
            logger.info("Polling interval not reached yet.")
            return new_articles

        for feed_url in Config.RSS_FEEDS:
            try:
                logger.info(f"Polling RSS feed: {feed_url}")
                feed = feedparser.parse(feed_url)

                for entry in feed.entries:
                    url = entry.link
                    if url not in self.seen_urls:
                        article_data = {
                            'url': url,
                            'title': entry.title,
                            'published': entry.published if hasattr(entry, 'published') else str(current_time),
                            'feed_url': feed_url
                        }
                        new_articles.append(article_data)
                        self.seen_urls.add(url)
                        logger.info(f"New article found: {url}")

            except Exception as e:
                logger.error(f"Error polling feed {feed_url}: {str(e)}")

        self.last_poll_time = current_time
        logger.info(f"Polled feeds, found {len(new_articles)} new articles.")
        return new_articles

    def deduplicate_urls(self, articles: List[Dict[str, str]]) -> List[Dict[str, str]]:
        """Remove duplicate URLs (additional deduplication if needed)."""
        seen = set()
        unique_articles = []    
        for article in articles:
            if article['url'] not in seen:
                unique_articles.append(article)
                seen.add(article['url'])
        return unique_articles