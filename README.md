# AI-Run Daily Telugu News Website

## System Architecture

### End-to-End Pipeline
1. **RSS Ingestion** → Poll RSS feeds for new articles
2. **Content Extraction** → Extract clean editorial content
3. **AI Generation** → Generate Telugu news content using Ollama LLM (aggressive and general versions)
4. **Validation** → Validate generated content quality
5. **Enrichment** → Handle images, tags, and categories
6. **Ranking** → Rank articles for publishing
7. **Publishing** → Publish with guardrails and human-in-loop

### Components and Responsibilities

- **Poller (poller.py)**: RSS feed polling, URL deduplication
- **Fetcher (fetcher.py)**: Article HTML fetching with retries
- **Extractor (extractor.py)**: Clean content extraction, remove ads/menus
- **Generator (generator.py)**: AI-powered Telugu content generation
- **Validator (validator.py)**: Content validation and quality checks
- **Enricher (enricher.py)**: Image extraction, tagging, categorization
- **Ranker (ranker.py)**: Article ranking algorithm
- **Publisher (publisher.py)**: Publishing with guardrails and human oversight
- **Pipeline (pipeline.py)**: Orchestrates the entire workflow

### Failure Handling and Retries
- Exponential backoff for network failures
- Configurable retry attempts (default: 3)
- Logging for all failures
- Graceful degradation (skip failed articles)

### Scale Considerations
- Designed for 100-500 articles/day
- Modular architecture allows horizontal scaling
- Asynchronous processing can be added for high volume

### Environment Separation
- Dev/Stage/Prod configurations in Config class
- Environment variables for sensitive data
- Separate logging and storage per environment

## Ollama Models for Telugu Content

### Recommended Models:
- **llama2:7b** - Fast, good multilingual support (default)
- **llama2:13b** - Better quality, slower but excellent Telugu
- **mistral:7b** - Excellent multilingual capabilities
- **codellama:7b** - Good for structured text generation

### Installation:
```bash
# Install Ollama
# Download from: https://ollama.ai/download

# Pull recommended model
ollama pull llama2:7b

# For better Telugu quality
ollama pull llama2:13b
```

### Switching Models:
```bash
# Set environment variable
export OLLAMA_MODEL=llama2:13b

# Or use setup script
./setup_api_key.ps1
```

## Installation & Setup
1. Install dependencies: `pip install -r requirements.txt`
2. **Install Ollama**: Download from https://ollama.ai/download
3. **Pull a model**: `ollama pull llama2:7b` (or `llama2:13b` for better Telugu)
4. Configure RSS feeds in `src/config.py`
5. **Set up model**: Run `.\setup_api_key.ps1` (PowerShell) or `setup_api_key.bat` (CMD)
6. Test setup: `python test_telugu_generation.py`
7. Run pipeline: `python src/pipeline.py`

## Architecture Diagram
```
[RSS Feeds] → Poller → Fetcher → Extractor → Generator → Validator → Enricher → Ranker → Publisher → [Website]
     ↓           ↓        ↓         ↓          ↓          ↓         ↓         ↓         ↓
  Dedup      Retry    Clean     AI Gen    Quality    Images/   Ranking   Guardrails
                        Content               Check    Tags/Cat
```