#!/usr/bin/env python3
"""
Test OpenAI API Key and Generate Telugu Content
Run this script to verify your OpenAI API key works and see Telugu content generation.
"""

import os
import sys

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from poller import RSSPoller
from fetcher import ArticleFetcher
from extractor import ContentExtractor
from generator import ContentGenerator
from validator import ContentValidator

def test_api_key():
    """Test if Ollama is running and model is available."""
    try:
        import ollama
        # Check if Ollama service is running
        models = ollama.list()
        available_models = [model['name'] for model in models['models']]

        if not available_models:
            print("❌ No models found in Ollama!")
            print("\nTo install models:")
            print("1. Install Ollama: https://ollama.ai/download")
            print("2. Pull a model: ollama pull llama2:7b")
            print("3. For Telugu: ollama pull llama2:13b (better multilingual)")
            return False

        current_model = os.getenv('OLLAMA_MODEL', 'llama2:7b')
        if current_model not in available_models:
            print(f"⚠️  Model '{current_model}' not found.")
            print(f"📚 Available models: {available_models}")
            print("\n💡 Good models for Telugu content:")
            print("   • llama2:7b or llama2:13b (excellent multilingual)")
            print("   • mistral:7b (great multilingual support)")
            print("   • phi3:latest (good general model)")
            print(f"\n💡 Pull a model: ollama pull llama2:7b")
            print(f"💡 Or set available model: $env:OLLAMA_MODEL='{available_models[0]}'")
            return False

        print(f"✅ Ollama running with model: {current_model}")
        print(f"📚 Available models: {available_models}")
        return True

    except ImportError:
        print("❌ Ollama package not installed!")
        print("Run: pip install ollama==0.3.3")
        return False
    except Exception as e:
        print(f"❌ Ollama connection failed: {str(e)}")
        print("\nMake sure Ollama is running:")
        print("1. Start Ollama: ollama serve")
        print("2. Or check: http://localhost:11434")
        return False

def generate_sample_telugu():
    """Generate Telugu content for one sample article."""
    print("\n🔄 Testing Telugu Content Generation...")
    print("=" * 50)

    # Initialize components
    poller = RSSPoller()
    fetcher = ArticleFetcher()
    extractor = ContentExtractor()
    generator = ContentGenerator()
    validator = ContentValidator()

    # Get articles
    articles = poller.poll_feeds()
    if not articles:
        print("❌ No articles found from RSS feeds")
        return

    # Process first article
    article = articles[0]
    print(f"📄 Processing Article: {article['title']}")
    print(f"🔗 URL: {article['url']}")

    # Fetch and extract
    html = fetcher.fetch_article(article['url'])
    if not html:
        print("❌ Failed to fetch article")
        return

    clean_content = extractor.extract_clean_content(html)
    if not clean_content:
        print("❌ Failed to extract clean content")
        return

    print(f"✅ Extracted {len(clean_content)} characters of clean content")
    print(f"📝 Original Content Preview: {clean_content[:150]}...")

    # Generate Telugu versions
    print("\n🤖 Generating Telugu Content...")
    telugu_versions = generator.generate_versions(clean_content)

    # Display results
    print("\n" + "="*60)
    print("🎉 TELUGU CONTENT GENERATED!")
    print("="*60)

    for version, content in telugu_versions.items():
        print(f"\n🔥 {version.upper()} VERSION:")
        print("-" * 30)

        # Check if it's real Telugu or placeholder
        if content.startswith(f"[Telugu {version} version]"):
            print("⚠️  PLACEHOLDER CONTENT (API key not working)")
            print("💡 Make sure your OpenAI API key is valid and has credits")
        else:
            print("✅ REAL TELUGU CONTENT GENERATED!")

        print(content[:500] + "..." if len(content) > 500 else content)

        # Validate
        is_valid = validator.validate_content(content)
        print(f"✅ Validation: {'PASSED' if is_valid else 'FAILED'}")

    print("\n" + "="*60)
    print("🎯 Pipeline completed successfully!")
    print("💡 To process more articles, run: python src/pipeline.py")

if __name__ == "__main__":
    print("📰 Telugu News AI Generator - API Key Test")
    print("=" * 50)

    if test_api_key():
        generate_sample_telugu()
    else:
        print("\n💡 Once you set the API key, run this script again!")