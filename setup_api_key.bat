@echo off
echo 📰 Telugu News AI Generator - Ollama Setup
echo ======================================
echo.
echo Checking Ollama installation...
ollama --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Ollama is not installed!
    echo.
    echo Installation steps:
    echo 1. Download from: https://ollama.ai/download
    echo 2. Install and restart Command Prompt
    echo 3. Run: ollama pull llama2:7b
    echo.
    pause
    exit /b 1
)
echo ✅ Ollama is installed
echo.
echo Checking available models...
ollama list
echo.
echo Recommended models for Telugu content:
echo • llama2:7b (fast, good multilingual)
echo • llama2:13b (better quality, slower)
echo • mistral:7b (excellent multilingual)
echo.
set /p MODEL="Enter model name to use (default: llama2:7b): "
if "%MODEL%"=="" set MODEL=llama2:7b
echo.
echo 🔄 Setting model to: %MODEL%
set OLLAMA_MODEL=%MODEL%
echo.
echo 🔄 Checking if model exists...
ollama show %MODEL% >nul 2>&1
if %errorlevel% neq 0 (
    echo 📥 Model '%MODEL%' not found. Pulling it now...
    ollama pull %MODEL%
    if %errorlevel% neq 0 (
        echo ❌ Failed to pull model!
        pause
        exit /b 1
    )
    echo ✅ Model pulled successfully!
) else (
    echo ✅ Model '%MODEL%' is available!
)
echo.
echo 🔄 Testing the setup...
python test_telugu_generation.py
echo.
echo 🎉 Setup complete!
echo.
echo Note: Ollama model is set for the current session.
echo To change model permanently, set OLLAMA_MODEL environment variable.
echo.
pause