@echo off
echo Starting Second Brain Server...
echo.
echo Make sure Ollama is running and you have pulled the required models:
echo   ollama pull mistral
echo   ollama pull nomic-embed-text
echo.
echo Activating virtual environment...
call .venv\Scripts\activate.bat
echo.
echo Starting FastAPI server...
echo Open http://localhost:8000 in your browser
echo.
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
pause

