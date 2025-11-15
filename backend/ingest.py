"""
Document ingestion module for Second Brain.
Processes documents, splits them into chunks, and stores them with embeddings.
"""
import os
import requests
from pathlib import Path
from typing import List, Optional
import chromadb
from chromadb.config import Settings
import hashlib
import pypdf


# Configuration
OLLAMA_API_URL = "http://localhost:11434"
EMBEDDING_MODEL = "nomic-embed-text"
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200

# Initialize ChromaDB
chroma_client = chromadb.Client(Settings(
    persist_directory=str(Path(__file__).parent.parent / "data" / "db"),
    anonymized_telemetry=False
))

collection = chroma_client.get_or_create_collection(
    name="notes",
    metadata={"hnsw:space": "cosine"}
)


def embed_text(text: str) -> List[float]:
    """
    Get embedding vector for text using Ollama.
    
    Args:
        text: Text to embed
        
    Returns:
        List of floats representing the embedding vector
    """
    try:
        resp = requests.post(
            f"{OLLAMA_API_URL}/api/embeddings",
            json={
                "model": EMBEDDING_MODEL,
                "prompt": text
            },
            timeout=60
        )
        resp.raise_for_status()
        return resp.json()["embedding"]
    except Exception as e:
        print(f"Error embedding text: {e}")
        raise


def extract_text_from_pdf(file_path: Path) -> str:
    """Extract text from a PDF file."""
    try:
        with open(file_path, "rb") as f:
            pdf_reader = pypdf.PdfReader(f)
            text = ""
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
        return text
    except Exception as e:
        print(f"Error reading PDF {file_path}: {e}")
        raise


def extract_text_from_file(file_path: Path) -> str:
    """Extract text from various file types."""
    suffix = file_path.suffix.lower()
    
    if suffix == ".pdf":
        return extract_text_from_pdf(file_path)
    elif suffix in [".txt", ".md", ".markdown"]:
        with open(file_path, "r", encoding="utf-8") as f:
            return f.read()
    else:
        # Try to read as text
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                return f.read()
        except:
            raise ValueError(f"Unsupported file type: {suffix}")


def split_text_into_chunks(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> List[str]:
    """
    Split text into overlapping chunks.
    
    Args:
        text: Text to split
        chunk_size: Maximum size of each chunk
        overlap: Number of characters to overlap between chunks
        
    Returns:
        List of text chunks
    """
    if len(text) <= chunk_size:
        return [text]
    
    chunks = []
    start = 0
    
    while start < len(text):
        end = start + chunk_size
        
        # Try to break at sentence boundary
        if end < len(text):
            # Look for sentence endings
            for punct in [". ", ".\n", "! ", "!\n", "? ", "?\n"]:
                last_punct = text.rfind(punct, start, end)
                if last_punct != -1:
                    end = last_punct + len(punct)
                    break
        
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        
        start = end - overlap
        if start >= len(text):
            break
    
    return chunks


def generate_chunk_id(file_path: Path, chunk_index: int, chunk_text: str) -> str:
    """Generate a unique ID for a chunk."""
    content = f"{file_path}_{chunk_index}_{chunk_text[:50]}"
    return hashlib.md5(content.encode()).hexdigest()


def ingest_file(file_path: Path) -> int:
    """
    Ingest a single file: extract text, chunk it, embed, and store.
    
    Args:
        file_path: Path to the file to ingest
        
    Returns:
        Number of chunks created
    """
    print(f"Processing {file_path.name}...")
    
    # Extract text
    try:
        text = extract_text_from_file(file_path)
    except Exception as e:
        print(f"Error extracting text from {file_path}: {e}")
        return 0
    
    if not text.strip():
        print(f"Warning: {file_path.name} appears to be empty")
        return 0
    
    # Split into chunks
    chunks = split_text_into_chunks(text)
    print(f"  Split into {len(chunks)} chunks")
    
    # Process each chunk
    chunk_ids = []
    embeddings = []
    metadatas = []
    documents = []
    
    for idx, chunk in enumerate(chunks):
        chunk_id = generate_chunk_id(file_path, idx, chunk)
        chunk_ids.append(chunk_id)
        
        # Get embedding
        try:
            embedding = embed_text(chunk)
            embeddings.append(embedding)
        except Exception as e:
            print(f"  Error embedding chunk {idx}: {e}")
            continue
        
        # Prepare metadata
        metadatas.append({
            "source": str(file_path.name),
            "file_path": str(file_path),
            "chunk_index": idx,
            "total_chunks": len(chunks)
        })
        documents.append(chunk)
    
    # Store in ChromaDB
    if chunk_ids:
        try:
            collection.add(
                ids=chunk_ids,
                embeddings=embeddings,
                metadatas=metadatas,
                documents=documents
            )
            print(f"  Stored {len(chunk_ids)} chunks in database")
        except Exception as e:
            print(f"  Error storing chunks: {e}")
            return 0
    
    return len(chunk_ids)


def ingest_new_files(file_paths: Optional[List[Path]] = None, docs_dir: Optional[Path] = None) -> dict:
    """
    Ingest new files into the vector database.
    
    Args:
        file_paths: List of specific file paths to ingest (optional)
        docs_dir: Directory to scan for files (optional, defaults to data/docs)
        
    Returns:
        Dictionary with ingestion results
    """
    if docs_dir is None:
        docs_dir = Path(__file__).parent.parent / "data" / "docs"
    
    # Get list of files to process
    files_to_process = []
    
    if file_paths:
        files_to_process = [Path(f) for f in file_paths if Path(f).exists()]
    else:
        # Scan docs directory
        if docs_dir.exists():
            for ext in [".pdf", ".txt", ".md", ".markdown"]:
                files_to_process.extend(docs_dir.glob(f"*{ext}"))
    
    if not files_to_process:
        print("No files to process")
        return {"processed": 0, "chunks": 0}
    
    total_chunks = 0
    processed_files = 0
    
    for file_path in files_to_process:
        try:
            chunks = ingest_file(file_path)
            total_chunks += chunks
            processed_files += 1
        except Exception as e:
            print(f"Failed to process {file_path}: {e}")
    
    result = {
        "processed": processed_files,
        "chunks": total_chunks
    }
    
    print(f"\nIngestion complete: {processed_files} files, {total_chunks} chunks")
    return result


if __name__ == "__main__":
    # Run ingestion on all files in data/docs
    ingest_new_files()

