#!/usr/bin/env python3
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

# Test the generator directly with an RSS article
from poller import RSSPoller
from fetcher import ArticleFetcher
from extractor import ContentExtractor
from generator import ContentGenerator
from validator import ContentValidator
from logger import logger

logger.info("="*70)
logger.info("Testing complete pipeline with real RSS feed")
logger.info("="*70)

try:
    # Initialize components
    poller = RSSPoller()
    fetcher = ArticleFetcher()
    extractor = ContentExtractor()
    generator = ContentGenerator()
    validator = ContentValidator()
    
    # Poll RSS feeds
    logger.info("Polling RSS feeds...")
    articles = poller.poll_feeds()
    logger.info(f"Found {len(articles)} articles")
    
    if articles:
        # Get first article
        article_data = articles[0]
        logger.info(f"Processing: {article_data['title'][:80]}")
        
        # Fetch HTML
        logger.info("Fetching article HTML...")
        html = fetcher.fetch_article(article_data['url'])
        logger.info(f"HTML fetched: {len(html)} characters")
        
        # Extract content
        logger.info("Extracting clean content...")
        clean_content = extractor.extract_clean_content(html)
        logger.info(f"Content extracted: {len(clean_content)} characters")
        logger.info(f"Content preview: {clean_content[:200]}")
        
        # Generate Telugu
        logger.info("Generating Telugu aggressive version...")
        aggressive = generator.generate_telugu_content(clean_content, 'aggressive')
        logger.info(f"Aggressive: {aggressive[:200] if aggressive else 'FAILED'}")
        
        if aggressive:
            logger.info("Validating aggressive version...")
            is_valid = validator.validate_content(aggressive)
            logger.info(f"Aggressive valid: {is_valid}")
        
        logger.info("Generating Telugu general version...")
        general = generator.generate_telugu_content(clean_content, 'general')
        logger.info(f"General: {general[:200] if general else 'FAILED'}")
        
        if general:
            logger.info("Validating general version...")
            is_valid = validator.validate_content(general)
            logger.info(f"General valid: {is_valid}")
        
        logger.info("=" * 70)
        logger.info("Pipeline test COMPLETED successfully")
        logger.info("=" * 70)
    else:
        logger.error("No articles found from RSS feeds")
        
except Exception as e:
    logger.error(f"Error in pipeline test: {str(e)}")
    import traceback
    traceback.print_exc()
