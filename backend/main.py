"""
FastAPI server for Second Brain application.
Provides endpoints for document upload and question answering.
"""
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import List
import shutil
from pathlib import Path
import uvicorn

from .ingest import ingest_new_files
from .qa import answer_question


# Initialize FastAPI app
app = FastAPI(
    title="Second Brain API",
    description="RAG-based question answering system",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files (frontend)
frontend_path = Path(__file__).parent.parent / "frontend"
if frontend_path.exists():
    app.mount("/static", StaticFiles(directory=str(frontend_path)), name="static")


# Request/Response models
class QuestionRequest(BaseModel):
    question: str


class QuestionResponse(BaseModel):
    answer: str
    sources: List[dict]


class UploadResponse(BaseModel):
    status: str
    message: str
    chunks_created: int = 0


# Endpoints
@app.get("/")
async def root():
    """Root endpoint - serve the frontend."""
    index_path = frontend_path / "index.html"
    if index_path.exists():
        return FileResponse(str(index_path))
    return {"message": "Second Brain API is running. Visit /static/index.html for the UI."}


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "healthy"}


@app.post("/upload", response_model=UploadResponse)
async def upload_file(file: UploadFile = File(...)):
    """
    Upload a document file for ingestion.
    
    Supported formats: PDF, TXT, MD, MARKDOWN
    """
    # Validate file type
    allowed_extensions = {".pdf", ".txt", ".md", ".markdown"}
    file_ext = Path(file.filename).suffix.lower()
    
    if file_ext not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail=f"File type {file_ext} not supported. Allowed: {', '.join(allowed_extensions)}"
        )
    
    # Create docs directory if it doesn't exist
    docs_dir = Path(__file__).parent.parent / "data" / "docs"
    docs_dir.mkdir(parents=True, exist_ok=True)
    
    # Save file
    dest = docs_dir / file.filename
    
    # Handle duplicate filenames
    counter = 1
    original_dest = dest
    while dest.exists():
        stem = original_dest.stem
        suffix = original_dest.suffix
        dest = docs_dir / f"{stem}_{counter}{suffix}"
        counter += 1
    
    try:
        with dest.open("wb") as f:
            shutil.copyfileobj(file.file, f)
        
        # Ingest the file
        result = ingest_new_files([dest])
        
        return UploadResponse(
            status="ok",
            message=f"File '{dest.name}' uploaded and processed successfully",
            chunks_created=result.get("chunks", 0)
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error processing file: {str(e)}"
        )


@app.post("/ask", response_model=QuestionResponse)
async def ask(req: QuestionRequest):
    """
    Ask a question and get an answer based on ingested documents.
    """
    try:
        answer, sources = answer_question(req.question)
        return QuestionResponse(answer=answer, sources=sources)
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error processing question: {str(e)}"
        )


@app.get("/stats")
async def get_stats():
    """Get statistics about ingested documents."""
    try:
        from .ingest import collection
        count = collection.count()
        return {
            "total_chunks": count,
            "status": "ok"
        }
    except Exception as e:
        return {
            "total_chunks": 0,
            "status": "error",
            "error": str(e)
        }


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )

