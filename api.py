from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import List, Dict, Optional
import sys
import os

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from poller import RSSPoller
from fetcher import ArticleFetcher
from extractor import ContentExtractor
from generator import ContentGenerator
from validator import ContentValidator
from enricher import ContentEnricher
from ranker import ArticleRanker
from publisher import ContentPublisher
from logger import logger

# Initialize FastAPI app
app = FastAPI(
    title="Telugu News AI Generator API",
    description="AI-powered Telugu news generation from RSS feeds",
    version="1.0.0"
)

# Request/Response Models
class TeluguContent(BaseModel):
    aggressive: str
    general: str

class Article(BaseModel):
    title: str
    url: str
    original_content: str
    telugu_versions: TeluguContent
    category: str
    tags: List[str]
    images: List[str]
    published_date: str

class GenerateRequest(BaseModel):
    url: Optional[str] = None
    count: int = 1

class GenerateResponse(BaseModel):
    success: bool
    articles: List[Article]
    message: str

# Initialize components
poller = RSSPoller()
fetcher = ArticleFetcher()
extractor = ContentExtractor()
generator = ContentGenerator()
validator = ContentValidator()
enricher = ContentEnricher()
ranker = ArticleRanker()
publisher = ContentPublisher()

# In-memory storage for published articles
published_articles = []

@app.get("/", tags=["Health"])
async def root():
    """Health check endpoint."""
    return {
        "status": "running",
        "service": "Telugu News AI Generator API",
        "version": "1.0.0"
    }

@app.get("/health", tags=["Health"])
async def health():
    """Detailed health check."""
    return {
        "status": "healthy",
        "ollama_available": generator.available,
        "model": os.getenv('OLLAMA_MODEL', 'phi3:latest'),
        "published_articles": len(published_articles)
    }

@app.get("/articles", tags=["Articles"])
async def get_articles(limit: int = 10):
    """Get published Telugu articles."""
    return {
        "total": len(published_articles),
        "articles": published_articles[-limit:]
    }

@app.get("/articles/{article_id}", tags=["Articles"])
async def get_article(article_id: int):
    """Get a specific article by ID."""
    if article_id < 0 or article_id >= len(published_articles):
        raise HTTPException(status_code=404, detail="Article not found")
    return published_articles[article_id]

@app.post("/generate", tags=["Generate"], response_model=GenerateResponse)
def generate_telugu_content(request: GenerateRequest, background_tasks: BackgroundTasks):
    """
    Generate Telugu content from RSS feeds.
    
    Args:
        request: GenerateRequest with optional URL and count
    
    Returns:
        GenerateResponse with generated articles
    """
    try:
        logger.info(f"Generate request received: count={request.count}")
        
        # Poll RSS feeds
        new_articles = poller.poll_feeds()
        if not new_articles:
            raise HTTPException(status_code=400, detail="No new articles found from RSS feeds")
        
        # Deduplicate
        new_articles = poller.deduplicate_urls(new_articles)
        
        # Limit to requested count
        new_articles = new_articles[:request.count]
        
        processed_articles = []

        for article_data in new_articles:
            try:
                # Fetch article HTML
                html = fetcher.fetch_article(article_data['url'])
                if not html:
                    continue

                # Extract clean content
                clean_content = extractor.extract_clean_content(html)
                if not clean_content:
                    continue

                # Generate Telugu versions
                telugu_versions = generator.generate_versions(clean_content)

                # Validate content
                valid_versions = {}
                for version, content in telugu_versions.items():
                    if validator.validate_content(content):
                        valid_versions[version] = content

                if not valid_versions:
                    continue

                # Enrich with images, tags, category
                images = enricher.extract_images(html)
                metadata = enricher.assign_tags_and_category(
                    article_data['title'], clean_content
                )

                # Create article object
                article = Article(
                    title=article_data['title'],
                    url=article_data['url'],
                    original_content=clean_content,
                    telugu_versions=TeluguContent(
                        aggressive=valid_versions.get('aggressive', ''),
                        general=valid_versions.get('general', '')
                    ),
                    category=metadata['category'],
                    tags=metadata['tags'],
                    images=images,
                    published_date=article_data['published']
                )

                processed_articles.append(article)
                published_articles.append(article.dict())

                logger.info(f"Processed article: {article.title}")

            except Exception as e:
                logger.error(f"Error processing article {article_data['url']}: {str(e)}")
                continue

        if not processed_articles:
            raise HTTPException(status_code=400, detail="Failed to process any articles")

        # Rank articles
        ranked_data = ranker.rank_articles([a.dict() for a in processed_articles])

        return GenerateResponse(
            success=True,
            articles=processed_articles,
            message=f"Successfully generated Telugu content for {len(processed_articles)} articles"
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in generate endpoint: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/generate/single", tags=["Generate"])
async def generate_single_article(url: str):
    """
    Generate Telugu content for a single article URL.
    
    Args:
        url: URL of the article to process
    
    Returns:
        Generated Article object
    """
    try:
        logger.info(f"Single article generation: {url}")
        
        # Fetch article HTML
        html = fetcher.fetch_article(url)
        if not html:
            raise HTTPException(status_code=400, detail="Failed to fetch article")

        # Extract clean content
        clean_content = extractor.extract_clean_content(html)
        if not clean_content:
            raise HTTPException(status_code=400, detail="Failed to extract content")

        # Generate Telugu versions
        telugu_versions = generator.generate_versions(clean_content)

        # Validate content
        valid_versions = {}
        for version, content in telugu_versions.items():
            if validator.validate_content(content):
                valid_versions[version] = content

        if not valid_versions:
            raise HTTPException(status_code=400, detail="Generated content failed validation")

        # Create article object
        article = Article(
            title="Article from URL",
            url=url,
            original_content=clean_content,
            telugu_versions=TeluguContent(
                aggressive=valid_versions.get('aggressive', ''),
                general=valid_versions.get('general', '')
            ),
            category='general',
            tags=[],
            images=[],
            published_date=str(__import__('datetime').datetime.now())
        )

        published_articles.append(article.dict())

        return article

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in single generation: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/articles/clear", tags=["Articles"])
async def clear_articles():
    """Clear all published articles."""
    global published_articles
    count = len(published_articles)
    published_articles = []
    return {
        "message": f"Cleared {count} articles",
        "remaining": len(published_articles)
    }

@app.get("/stats", tags=["Stats"])
async def get_stats():
    """Get pipeline statistics."""
    return {
        "total_published": len(published_articles),
        "ollama_model": os.getenv('OLLAMA_MODEL', 'phi3:latest'),
        "ollama_available": generator.available,
        "articles": [
            {
                "title": a.get('title', 'Unknown'),
                "category": a.get('category', 'general'),
                "has_telugu": bool(a.get('telugu_versions', {}).get('aggressive'))
            }
            for a in published_articles[-5:]  # Last 5 articles
        ]
    }

if __name__ == "__main__":
    import uvicorn
    
    # Set default Ollama model
    if not os.getenv('OLLAMA_MODEL'):
        os.environ['OLLAMA_MODEL'] = 'phi3:latest'
    
    logger.info("Starting FastAPI server on http://localhost:8000")
    logger.info(f"Using Ollama model: {os.getenv('OLLAMA_MODEL')}")
    
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info"
    )
