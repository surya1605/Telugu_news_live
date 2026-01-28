#!/usr/bin/env python3
"""
Fast API Client for Telugu News Generator
Test the API endpoints
"""

import requests
import json
import time
from typing import Dict, List

class TeluguNewsClient:
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.session = requests.Session()

    def health(self) -> Dict:
        """Check API health."""
        try:
            response = self.session.get(f"{self.base_url}/health")
            return response.json()
        except Exception as e:
            return {"error": str(e)}

    def generate(self, count: int = 1, timeout: int = 600) -> Dict:
        """Generate Telugu content from RSS feeds."""
        try:
            print(f"\nGenerating Telugu content for {count} article(s)...")
            print("Note: This may take several minutes per article using local Ollama")
            
            response = self.session.post(
                f"{self.base_url}/generate",
                json={"count": count},
                timeout=timeout
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                return {"error": f"Status {response.status_code}: {response.text}"}
        except requests.exceptions.Timeout:
            return {"error": "Request timeout - Ollama is still processing"}
        except Exception as e:
            return {"error": str(e)}

    def generate_single(self, url: str) -> Dict:
        """Generate Telugu content for a single article."""
        try:
            response = self.session.post(
                f"{self.base_url}/generate/single",
                params={"url": url},
                timeout=600
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                return {"error": f"Status {response.status_code}"}
        except Exception as e:
            return {"error": str(e)}

    def get_articles(self, limit: int = 10) -> Dict:
        """Get published articles."""
        try:
            response = self.session.get(
                f"{self.base_url}/articles",
                params={"limit": limit}
            )
            return response.json()
        except Exception as e:
            return {"error": str(e)}

    def get_article(self, article_id: int) -> Dict:
        """Get specific article."""
        try:
            response = self.session.get(f"{self.base_url}/articles/{article_id}")
            return response.json()
        except Exception as e:
            return {"error": str(e)}

    def get_stats(self) -> Dict:
        """Get pipeline statistics."""
        try:
            response = self.session.get(f"{self.base_url}/stats")
            return response.json()
        except Exception as e:
            return {"error": str(e)}

    def clear_articles(self) -> Dict:
        """Clear all published articles."""
        try:
            response = self.session.delete(f"{self.base_url}/articles/clear")
            return response.json()
        except Exception as e:
            return {"error": str(e)}

    def print_article(self, article: Dict, show_full: bool = False):
        """Pretty print an article."""
        print("\n" + "="*70)
        print(f"TITLE: {article['title']}")
        print("="*70)
        print(f"URL: {article['url']}")
        print(f"Category: {article['category']}")
        print(f"Tags: {', '.join(article['tags'])}")
        print(f"Images: {len(article['images'])} found")
        
        if show_full:
            print(f"\nORIGINAL CONTENT:")
            print("-"*70)
            print(article['original_content'][:500] + "..." if len(article['original_content']) > 500 else article['original_content'])
        
        print(f"\nAGGRESSIVE VERSION (తెలుగు):")
        print("-"*70)
        agg = article['telugu_versions']['aggressive']
        print(agg[:400] + "..." if len(agg) > 400 else agg)
        
        print(f"\nGENERAL VERSION (తెలుగు):")
        print("-"*70)
        gen = article['telugu_versions']['general']
        print(gen[:400] + "..." if len(gen) > 400 else gen)
        print()

if __name__ == "__main__":
    print("Telugu News AI Generator - FastAPI Client")
    print("="*70)
    
    client = TeluguNewsClient()
    
    # Check health
    print("\n1. Checking API Health...")
    health = client.health()
    if "error" in health:
        print(f"ERROR: {health['error']}")
        print("Make sure the API is running: python run_api.py")
        exit(1)
    
    print(f"Status: {health.get('status')}")
    print(f"Model: {health.get('model')}")
    print(f"Published articles: {health.get('published_articles')}")
    
    # Generate content
    print("\n2. Generating Telugu Content (1 article)...")
    result = client.generate(count=1)
    
    if "error" in result:
        print(f"ERROR: {result['error']}")
    else:
        print(f"Success: {result.get('message')}")
        articles = result.get('articles', [])
        
        if articles:
            for i, article in enumerate(articles):
                print(f"\nArticle {i+1}/{len(articles)}:")
                client.print_article(article, show_full=False)
    
    # Get stats
    print("\n3. Pipeline Statistics...")
    stats = client.get_stats()
    print(json.dumps(stats, indent=2, ensure_ascii=False))
    
    # Get all articles
    print("\n4. All Published Articles...")
    articles_data = client.get_articles(limit=10)
    print(f"Total: {articles_data.get('total')}")
    if articles_data.get('articles'):
        print(f"Showing: {len(articles_data['articles'])} latest")
        for i, article in enumerate(articles_data['articles'][-3:], 1):
            print(f"{i}. {article['title'][:60]}")
    
    print("\n" + "="*70)
    print("API Client Test Complete!")
    print("\nAPI Endpoints:")
    print("- Health: GET http://localhost:8000/health")
    print("- Generate: POST http://localhost:8000/generate")
    print("- Articles: GET http://localhost:8000/articles")
    print("- Docs: http://localhost:8000/docs")
