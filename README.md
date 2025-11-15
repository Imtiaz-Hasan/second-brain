# 🧠 Second Brain

A personal knowledge assistant powered by RAG (Retrieval-Augmented Generation) that helps you store, search, and query your documents using local AI models.

## Features

- 📄 **Document Ingestion**: Upload and process PDF, TXT, and Markdown files
- 🔍 **Vector Search**: Automatic chunking and embedding of documents
- 💬 **Question Answering**: Ask questions and get answers based on your documents
- 🎨 **Modern UI**: Clean, responsive web interface
- 🚀 **Local AI**: Powered by Ollama with Mistral and Nomic Embed models
- 📊 **Source Attribution**: See which documents and chunks were used for each answer

## Tech Stack

- **Backend**: Python + FastAPI
- **Vector Database**: ChromaDB
- **LLM**: Mistral (via Ollama)
- **Embeddings**: Nomic Embed Text (via Ollama)
- **Frontend**: Vanilla HTML/CSS/JavaScript
- **Document Processing**: PyPDF for PDF extraction

## Prerequisites

1. **Ollama** installed and running
   - Download from [ollama.ai](https://ollama.ai)
   - Make sure it's running on `http://localhost:11434`

2. **Python 3.8+** installed

3. **Required Ollama Models**:
   ```bash
   ollama pull mistral
   ollama pull nomic-embed-text
   ```

## Installation

1. **Clone or navigate to the project directory**:
   ```bash
   cd second-brain
   ```

2. **Create a virtual environment**:
   ```bash
   python -m venv .venv
   ```

3. **Activate the virtual environment**:
   - **Windows (PowerShell)**:
     ```powershell
     .\.venv\Scripts\Activate.ps1
     ```
   - **Windows (CMD)**:
     ```cmd
     .\.venv\Scripts\activate.bat
     ```
   - **Linux/Mac**:
     ```bash
     source .venv/bin/activate
     ```

4. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

1. **Start the FastAPI server**:
   ```bash
   uvicorn backend.main:app --reload
   ```

   The server will start on `http://localhost:8000`

2. **Open the web interface**:
   - Navigate to `http://localhost:8000` in your browser
   - Or directly open `frontend/index.html` (if running locally)

3. **Upload documents**:
   - Click "Choose File" or drag and drop a PDF, TXT, or MD file
   - Click "Upload & Process" to ingest the document
   - Wait for the processing to complete (you'll see how many chunks were created)

4. **Ask questions**:
   - Type your question in the text area
   - Click "Ask Question" or press Enter
   - View the answer and sources

## Project Structure

```
second-brain/
├── backend/
│   ├── main.py          # FastAPI server
│   ├── ingest.py        # Document ingestion and embedding
│   └── qa.py            # Question answering with RAG
├── frontend/
│   └── index.html       # Web interface
├── data/
│   ├── docs/            # Uploaded documents (auto-created)
│   └── db/              # ChromaDB database (auto-created)
├── requirements.txt     # Python dependencies
└── README.md           # This file
```

## API Endpoints

### `POST /upload`
Upload a document for processing.

**Request**: Multipart form data with `file` field

**Response**:
```json
{
  "status": "ok",
  "message": "File processed successfully",
  "chunks_created": 15
}
```

### `POST /ask`
Ask a question about your documents.

**Request**:
```json
{
  "question": "What is the main topic of the documents?"
}
```

**Response**:
```json
{
  "answer": "The documents discuss...",
  "sources": [
    {
      "source": "document.pdf",
      "file_path": "data/docs/document.pdf",
      "chunk_index": 0,
      "similarity": 0.95
    }
  ]
}
```

### `GET /stats`
Get statistics about ingested documents.

**Response**:
```json
{
  "total_chunks": 150,
  "status": "ok"
}
```

## How It Works

1. **Document Ingestion**:
   - Documents are extracted (text from PDFs, plain text from TXT/MD)
   - Text is split into overlapping chunks (~1000 characters)
   - Each chunk is embedded using Nomic Embed Text model
   - Chunks and embeddings are stored in ChromaDB

2. **Question Answering**:
   - User's question is embedded using the same model
   - Vector similarity search finds the most relevant chunks
   - A prompt is built with the question and relevant context
   - Mistral generates an answer based on the context
   - Answer and source information are returned

## Configuration

You can modify these settings in `backend/ingest.py` and `backend/qa.py`:

- `CHUNK_SIZE`: Size of text chunks (default: 1000 characters)
- `CHUNK_OVERLAP`: Overlap between chunks (default: 200 characters)
- `TOP_K`: Number of chunks to retrieve for each question (default: 5)
- `OLLAMA_API_URL`: Ollama API endpoint (default: `http://localhost:11434`)

## Troubleshooting

### Ollama connection errors
- Make sure Ollama is running: `ollama serve` or start it from the application
- Verify models are installed: `ollama list`
- Check if the API is accessible: `curl http://localhost:11434/api/tags`

### Empty answers
- Make sure you've uploaded at least one document
- Check that documents were processed (look for chunk count in upload response)
- Try asking simpler, more direct questions

### Import errors
- Make sure virtual environment is activated
- Reinstall dependencies: `pip install -r requirements.txt`

## Future Enhancements

- [ ] Document tagging and categorization
- [ ] Support for more file formats (DOCX, HTML, etc.)
- [ ] Batch document upload
- [ ] Document deletion and management
- [ ] Export conversations
- [ ] Docker containerization
- [ ] Authentication and multi-user support
- [ ] Advanced search filters

## License

This project is open source and available for personal and educational use.

## Contributing

Feel free to submit issues, fork the repository, and create pull requests for any improvements.

---

**Built with ❤️ using FastAPI, Ollama, and ChromaDB**

