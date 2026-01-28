# Create GitHub repository using REST API
$token = Read-Host "Enter your GitHub Personal Access Token"
$headers = @{
    "Authorization" = "token $token"
    "Accept" = "application/vnd.github.v3+json"
}

$body = @{
    "name" = "Telugu_news_live"
    "description" = "AI-powered Telugu news generator using Ollama LLM"
    "private" = $false
} | ConvertTo-Json

Write-Host "Creating repository..."
try {
    $response = Invoke-RestMethod -Uri "https://api.github.com/user/repos" `
        -Method POST `
        -Headers $headers `
        -Body $body
    
    Write-Host "✅ Repository created successfully!" -ForegroundColor Green
    Write-Host "Repository URL: $($response.html_url)"
} catch {
    Write-Host "❌ Error: $($_.Exception.Message)" -ForegroundColor Red
}
