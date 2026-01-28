#!/usr/bin/env python3
"""
Generate sample Telugu content and save to a reference file
This creates an example showing input and both output versions
"""

import sys
import os
import json
from datetime import datetime

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from poller import RSSPoller
from fetcher import ArticleFetcher
from extractor import ContentExtractor
from generator import ContentGenerator
from validator import ContentValidator
from logger import logger

def generate_sample():
    """Generate a sample article with both Telugu versions"""
    
    try:
        logger.info("="*80)
        logger.info("GENERATING SAMPLE ARTICLE WITH TELUGU TRANSLATIONS")
        logger.info("="*80)
        
        # Initialize components
        poller = RSSPoller()
        fetcher = ArticleFetcher()
        extractor = ContentExtractor()
        generator = ContentGenerator()
        validator = ContentValidator()
        
        # Poll RSS feeds
        logger.info("Polling RSS feeds...")
        articles = poller.poll_feeds()
        
        if not articles:
            logger.error("No articles found")
            return None
        
        # Get first article
        article_data = articles[0]
        logger.info(f"Selected article: {article_data['title']}")
        
        # Fetch and process
        logger.info("Fetching article HTML...")
        html = fetcher.fetch_article(article_data['url'])
        
        logger.info("Extracting clean content...")
        clean_content = extractor.extract_clean_content(html)
        
        # Generate Telugu versions
        logger.info("Generating aggressive Telugu version...")
        aggressive = generator.generate_telugu_content(clean_content, 'aggressive')
        
        logger.info("Generating general Telugu version...")
        general = generator.generate_telugu_content(clean_content, 'general')
        
        # Create sample output
        sample = {
            "generated_at": datetime.now().isoformat(),
            "article": {
                "title": article_data['title'],
                "source_url": article_data['url'],
                "published": article_data['published'],
                "source_feed": article_data['feed_url']
            },
            "original_english_content": clean_content,
            "telugu_translations": {
                "aggressive": {
                    "version": "aggressive",
                    "description": "Bold, critical, and forceful tone. Direct and attention-grabbing language.",
                    "content": aggressive,
                    "character_count": len(aggressive) if aggressive else 0,
                    "is_valid": validator.validate_content(aggressive) if aggressive else False
                },
                "general": {
                    "version": "general",
                    "description": "Balanced, neutral, and professional journalistic tone. Factual and objective.",
                    "content": general,
                    "character_count": len(general) if general else 0,
                    "is_valid": validator.validate_content(general) if general else False
                }
            }
        }
        
        return sample
        
    except Exception as e:
        logger.error(f"Error generating sample: {str(e)}")
        import traceback
        traceback.print_exc()
        return None

def save_sample(sample):
    """Save sample to file"""
    
    if not sample:
        logger.error("No sample to save")
        return
    
    # Create text report
    output_file = "sample_telugu_output.txt"
    
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("="*80 + "\n")
        f.write("TELUGU NEWS AI GENERATOR - SAMPLE OUTPUT\n")
        f.write("="*80 + "\n\n")
        
        f.write(f"Generated: {sample['generated_at']}\n\n")
        
        # Article info
        f.write("-"*80 + "\n")
        f.write("ARTICLE INFORMATION\n")
        f.write("-"*80 + "\n")
        f.write(f"Title: {sample['article']['title']}\n")
        f.write(f"Source URL: {sample['article']['source_url']}\n")
        f.write(f"Published: {sample['article']['published']}\n")
        f.write(f"Feed: {sample['article']['source_feed']}\n\n")
        
        # Original content
        f.write("="*80 + "\n")
        f.write("1. ORIGINAL ENGLISH CONTENT\n")
        f.write("="*80 + "\n\n")
        f.write(sample['original_english_content'])
        f.write("\n\n")
        
        # Aggressive version
        agg = sample['telugu_translations']['aggressive']
        f.write("="*80 + "\n")
        f.write("2. AGGRESSIVE TELUGU VERSION (రాజీవ సంస్కరణ)\n")
        f.write("="*80 + "\n")
        f.write(f"Description: {agg['description']}\n")
        f.write(f"Character Count: {agg['character_count']}\n")
        f.write(f"Validation: {'✓ PASSED' if agg['is_valid'] else '✗ FAILED'}\n\n")
        f.write(agg['content'])
        f.write("\n\n")
        
        # General version
        gen = sample['telugu_translations']['general']
        f.write("="*80 + "\n")
        f.write("3. GENERAL TELUGU VERSION (సాధారణ సంస్కరణ)\n")
        f.write("="*80 + "\n")
        f.write(f"Description: {gen['description']}\n")
        f.write(f"Character Count: {gen['character_count']}\n")
        f.write(f"Validation: {'✓ PASSED' if gen['is_valid'] else '✗ FAILED'}\n\n")
        f.write(gen['content'])
        f.write("\n\n")
        
        # Summary
        f.write("="*80 + "\n")
        f.write("SUMMARY\n")
        f.write("="*80 + "\n")
        f.write(f"Original Content Length: {len(sample['original_english_content'])} characters\n")
        f.write(f"Aggressive Version Length: {agg['character_count']} characters\n")
        f.write(f"General Version Length: {gen['character_count']} characters\n")
        f.write(f"Both versions validated: {agg['is_valid'] and gen['is_valid']}\n\n")
    
    logger.info(f"✅ Sample output saved to: {output_file}")
    
    # Also save as JSON for programmatic use
    json_file = "sample_telugu_output.json"
    with open(json_file, 'w', encoding='utf-8') as f:
        json.dump(sample, f, ensure_ascii=False, indent=2)
    
    logger.info(f"✅ Sample output saved to: {json_file}")
    
    # Print summary to console
    print("\n" + "="*80)
    print("SAMPLE GENERATION COMPLETE")
    print("="*80)
    print(f"\n📄 Output Files Created:")
    print(f"   1. sample_telugu_output.txt (Human readable)")
    print(f"   2. sample_telugu_output.json (Machine readable)")
    print(f"\n📊 Statistics:")
    print(f"   - Original English: {len(sample['original_english_content'])} characters")
    print(f"   - Aggressive Telugu: {agg['character_count']} characters ({'✓' if agg['is_valid'] else '✗'})")
    print(f"   - General Telugu: {gen['character_count']} characters ({'✓' if gen['is_valid'] else '✗'})")
    print(f"\n📰 Article: {sample['article']['title'][:70]}...")
    print("\n" + "="*80 + "\n")

if __name__ == "__main__":
    sample = generate_sample()
    if sample:
        save_sample(sample)
