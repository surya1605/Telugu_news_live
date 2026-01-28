#!/usr/bin/env python3
"""
Test script for Telugu News AI Generator API
"""

import requests
import json
import time
from typing import Dict

BASE_URL = "http://localhost:8000"

def print_response(title: str, response: Dict):
    """Pretty print API response."""
    print(f"\n{'='*60}")
    print(f"📝 {title}")
    print('='*60)
    print(json.dumps(response, indent=2, ensure_ascii=False))

def test_health():
    """Test health endpoint."""
    try:
        response = requests.get(f"{BASE_URL}/health")
        print_response("Health Check", response.json())
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Health check failed: {e}")
        return False

def test_generate():
    """Test content generation endpoint."""
    try:
        print("\n🔄 Generating Telugu content (this may take a few minutes)...")
        response = requests.post(
            f"{BASE_URL}/generate",
            json={"count": 1},
            timeout=600  # 10 minute timeout
        )
        if response.status_code == 200:
            data = response.json()
            articles = data.get('articles', [])
            if articles:
                article = articles[0]
                print(f"\n{'='*60}")
                print("📄 Generated Article")
                print('='*60)
                print(f"Title: {article['title']}")
                print(f"URL: {article['url']}")
                print(f"Category: {article['category']}")
                print(f"Tags: {', '.join(article['tags'])}")
                
                print(f"\n🔥 AGGRESSIVE VERSION (First 300 chars):")
                print("-" * 60)
                aggressive = article['telugu_versions']['aggressive']
                print(aggressive[:300] + "..." if len(aggressive) > 300 else aggressive)
                
                print(f"\n📝 GENERAL VERSION (First 300 chars):")
                print("-" * 60)
                general = article['telugu_versions']['general']
                print(general[:300] + "..." if len(general) > 300 else general)
                
                return True
        print(f"❌ Generation failed: {response.text}")
        return False
    except requests.exceptions.Timeout:
        print("⏱️  Request timed out - Ollama is still processing")
        return False
    except Exception as e:
        print(f"❌ Generation test failed: {e}")
        return False

def test_get_articles():
    """Test retrieve articles endpoint."""
    try:
        response = requests.get(f"{BASE_URL}/articles?limit=5")
        if response.status_code == 200:
            data = response.json()
            print_response("Published Articles", data)
            return True
        return False
    except Exception as e:
        print(f"❌ Get articles failed: {e}")
        return False

def test_stats():
    """Test statistics endpoint."""
    try:
        response = requests.get(f"{BASE_URL}/stats")
        if response.status_code == 200:
            print_response("Pipeline Statistics", response.json())
            return True
        return False
    except Exception as e:
        print(f"❌ Stats test failed: {e}")
        return False

if __name__ == "__main__":
    print("📰 Telugu News AI Generator API - Test Suite")
    print("=" * 60)
    
    # Check if API is running
    try:
        requests.get(f"{BASE_URL}/health", timeout=5)
    except:
        print("❌ API is not running!")
        print("\nStart the API with: python run_api.py")
        exit(1)
    
    print("✅ API is running!\n")
    
    # Run tests
    tests = [
        ("Health Check", test_health),
        ("Generate Content", test_generate),
        ("Get Articles", test_get_articles),
        ("Statistics", test_stats),
    ]
    
    results = []
    for name, test_func in tests:
        print(f"\n🧪 Running: {name}...")
        result = test_func()
        results.append((name, result))
    
    # Summary
    print(f"\n{'='*60}")
    print("📊 Test Summary")
    print('='*60)
    for name, result in results:
        status = "✅ PASSED" if result else "❌ FAILED"
        print(f"{status}: {name}")
    
    passed = sum(1 for _, r in results if r)
    total = len(results)
    print(f"\nTotal: {passed}/{total} tests passed")
