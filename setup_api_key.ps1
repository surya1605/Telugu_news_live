# Telugu News AI Generator - Ollama Setup
Write-Host "📰 Telugu News AI Generator - Ollama Setup" -ForegroundColor Cyan
Write-Host "=" * 50 -ForegroundColor Cyan
Write-Host ""

# Check if Ollama is installed
try {
    $ollamaVersion = ollama --version 2>$null
    Write-Host "✅ Ollama is installed: $ollamaVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ Ollama is not installed!" -ForegroundColor Red
    Write-Host ""
    Write-Host "Installation steps:" -ForegroundColor Yellow
    Write-Host "1. Download from: https://ollama.ai/download" -ForegroundColor White
    Write-Host "2. Install and restart PowerShell" -ForegroundColor White
    Write-Host "3. Run: ollama pull llama2:7b" -ForegroundColor White
    Write-Host ""
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Host ""
Write-Host "Checking available models..." -ForegroundColor Yellow
try {
    $models = ollama list 2>$null
    if ($models) {
        Write-Host "📚 Available models:" -ForegroundColor Green
        Write-Host $models -ForegroundColor White
    } else {
        Write-Host "⚠️  No models installed yet" -ForegroundColor Yellow
    }
} catch {
    Write-Host "❌ Could not check models. Make sure Ollama is running." -ForegroundColor Red
}

Write-Host ""
Write-Host "Recommended models for Telugu content:" -ForegroundColor Cyan
Write-Host "• llama2:7b (fast, good multilingual)" -ForegroundColor White
Write-Host "• llama2:13b (better quality, slower)" -ForegroundColor White
Write-Host "• mistral:7b (excellent multilingual)" -ForegroundColor White
Write-Host ""

$model = Read-Host "Enter model name to use (default: llama2:7b)"
if ([string]::IsNullOrEmpty($model)) {
    $model = "llama2:7b"
}

# Set environment variable
$env:OLLAMA_MODEL = $model
Write-Host ""
Write-Host "✅ Model set to: $model" -ForegroundColor Green

# Test if model exists, if not pull it
Write-Host ""
Write-Host "🔄 Checking if model exists..." -ForegroundColor Yellow
try {
    ollama show $model 2>$null | Out-Null
    Write-Host "✅ Model '$model' is available!" -ForegroundColor Green
} catch {
    Write-Host "📥 Model '$model' not found. Pulling it now..." -ForegroundColor Yellow
    ollama pull $model
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✅ Model pulled successfully!" -ForegroundColor Green
    } else {
        Write-Host "❌ Failed to pull model!" -ForegroundColor Red
        Read-Host "Press Enter to exit"
        exit 1
    }
}

Write-Host ""
Write-Host "🔄 Testing the setup..." -ForegroundColor Yellow
python test_telugu_generation.py

Write-Host ""
Write-Host "🎉 Setup complete!" -ForegroundColor Green
Write-Host ""
Write-Host "Note: Ollama model is set for the current session." -ForegroundColor Yellow
Write-Host "To change model permanently, set OLLAMA_MODEL environment variable." -ForegroundColor Yellow
Write-Host ""
Read-Host "Press Enter to exit"