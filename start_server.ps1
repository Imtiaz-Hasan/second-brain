Write-Host "Starting Second Brain Server..." -ForegroundColor Cyan
Write-Host ""
Write-Host "Make sure Ollama is running and you have pulled the required models:" -ForegroundColor Yellow
Write-Host "  ollama pull mistral" -ForegroundColor Yellow
Write-Host "  ollama pull nomic-embed-text" -ForegroundColor Yellow
Write-Host ""
Write-Host "Activating virtual environment..." -ForegroundColor Green
& .\.venv\Scripts\Activate.ps1
Write-Host ""
Write-Host "Starting FastAPI server..." -ForegroundColor Green
Write-Host "Open http://localhost:8000 in your browser" -ForegroundColor Cyan
Write-Host ""
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000

