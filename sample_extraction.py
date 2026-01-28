#!/usr/bin/env python3
"""
Sample Python script for RSS Ingestion & Content Cleaning
Demonstrates:
- Reading URLs from RSS feed
- Fetching article HTML
- Extracting clean editorial text
- Excluding ads, menus, related/promoted content
"""

import feedparser
import requests
from bs4 import BeautifulSoup
import re
import time

# Sample RSS feed (replace with actual Telugu news feed)
RSS_FEED_URL = "https://feeds.bbci.co.uk/news/rss.xml"  # BBC News for testing

def read_rss_feed(feed_url):
    """Read URLs from RSS feed."""
    print("Reading RSS feed...")
    feed = feedparser.parse(feed_url)
    articles = []
    for entry in feed.entries[:5]:  # Limit to 5 for demo
        articles.append({
            'url': entry.link,
            'title': entry.title
        })
    print(f"Found {len(articles)} articles")
    return articles

def fetch_article_html(url):
    """Fetch article HTML."""
    print(f"Fetching: {url}")
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }
    response = requests.get(url, headers=headers, timeout=10)
    response.raise_for_status()
    return response.text

def extract_clean_content(html):
    """Extract clean editorial text, excluding ads, menus, etc."""
    soup = BeautifulSoup(html, 'html.parser')

    # Explicitly remove unwanted elements
    unwanted_selectors = [
        'nav', 'header', 'footer', '.navigation', '.menu', '.sidebar',
        '.related-articles', '.recommended', '.ads', '.advertisement',
        '.social-share', '.share-buttons', '.comments', '.promoted',
        '.sponsored', '.widget'
    ]

    for selector in unwanted_selectors:
        for element in soup.select(selector):
            element.decompose()

    # Remove elements with unwanted text
    unwanted_patterns = [
        re.compile(r'advertisement', re.I),
        re.compile(r'sponsored content', re.I),
        re.compile(r'you might also like', re.I),
        re.compile(r'related articles', re.I),
        re.compile(r'share this', re.I)
    ]

    for element in soup.find_all(text=True):
        if any(pattern.search(element) for pattern in unwanted_patterns):
            element.parent.decompose()

    # Find main content
    main_content = soup.find('article') or soup.find('.content') or soup.body

    if not main_content:
        return None

    # Extract paragraphs with heuristics
    paragraphs = main_content.find_all('p')
    clean_text = []

    for p in paragraphs:
        text = p.get_text().strip()
        # Filter editorial content
        if len(text) > 20 and not text.lower().startswith(('menu', 'advertisement', 'share')):
            clean_text.append(text)

    return '\n\n'.join(clean_text) if clean_text else None

def main():
    """Main demo function."""
    print("=== RSS Ingestion & Content Extraction Demo ===\n")

    # Step 1: Read RSS feed
    articles = read_rss_feed(RSS_FEED_URL)

    for article in articles:
        try:
            # Step 2: Fetch HTML
            html = fetch_article_html(article['url'])

            # Step 3: Extract clean content
            clean_content = extract_clean_content(html)

            if clean_content:
                print(f"\n--- Article: {article['title']} ---")
                print(f"URL: {article['url']}")
                print(f"Clean Content (first 500 chars): {clean_content[:500]}...")
                print("-" * 50)
            else:
                print(f"Failed to extract content from: {article['url']}")

            time.sleep(1)  # Be polite to servers

        except Exception as e:
            print(f"Error processing {article['url']}: {e}")

if __name__ == "__main__":
    main()