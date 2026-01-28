from typing import List, Dict
from config import Config
from logger import logger
from poller import RSSPoller
from fetcher import ArticleFetcher
from extractor import ContentExtractor
from generator import ContentGenerator
from validator import ContentValidator
from enricher import ContentEnricher
from ranker import ArticleRanker
from publisher import ContentPublisher
import time

class NewsPipeline:
    def __init__(self):
        self.poller = RSSPoller()
        self.fetcher = ArticleFetcher()
        self.extractor = ContentExtractor()
        self.generator = ContentGenerator()
        self.validator = ContentValidator()
        self.enricher = ContentEnricher()
        self.ranker = ArticleRanker()
        self.publisher = ContentPublisher()

    def run_pipeline(self):
        """Run the complete news pipeline."""
        logger.info("Starting news pipeline")

        # Step 1: Poll RSS feeds
        new_articles = self.poller.poll_feeds()
        if not new_articles:
            logger.info("No new articles found")
            return

        # Deduplicate
        new_articles = self.poller.deduplicate_urls(new_articles)

        processed_articles = []

        for article_data in new_articles:
            try:
                # Step 2: Fetch article HTML
                html = self.fetcher.fetch_article(article_data['url'])
                if not html:
                    continue

                # Step 3: Extract clean content
                clean_content = self.extractor.extract_clean_content(html)
                if not clean_content:
                    continue

                # Step 4: Generate Telugu versions
                telugu_versions = self.generator.generate_versions(clean_content)

                # Step 5: Validate content
                valid_versions = {}
                for version, content in telugu_versions.items():
                    if self.validator.validate_content(content):
                        valid_versions[version] = content

                if not valid_versions:
                    continue

                # Step 6: Enrich with images, tags, category
                images = self.enricher.extract_images(html)
                metadata = self.enricher.assign_tags_and_category(
                    article_data['title'], clean_content
                )

                # Step 7: Prepare article dict
                article = {
                    'title': article_data['title'],
                    'url': article_data['url'],
                    'original_content': clean_content,
                    'telugu_versions': valid_versions,
                    'images': images,
                    'category': metadata['category'],
                    'tags': metadata['tags'],
                    'published_date': article_data['published']
                }

                processed_articles.append(article)

            except Exception as e:
                logger.error(f"Error processing article {article_data['url']}: {str(e)}")

        # Step 8: Rank articles
        ranked_articles = self.ranker.rank_articles(processed_articles)

        # Step 9: Publish articles
        for article in ranked_articles[:Config.MAX_ARTICLES_PER_DAY]:
            self.publisher.publish_article(article)

        logger.info(f"Pipeline completed. Processed {len(processed_articles)} articles")

if __name__ == "__main__":
    pipeline = NewsPipeline()
    pipeline.run_pipeline()