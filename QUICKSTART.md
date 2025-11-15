# Quick Start Guide

## Prerequisites Check

✅ **Ollama is installed and running**
✅ **Models are pulled**: `mistral` and `nomic-embed-text`

## Setup Steps

### 1. Install Python Dependencies

```bash
# Create virtual environment
python -m venv .venv

# Activate it (Windows PowerShell)
.\.venv\Scripts\Activate.ps1

# Or (Windows CMD)
.\.venv\Scripts\activate.bat

# Install dependencies
pip install -r requirements.txt
```

**Or use the setup script:**
```bash
setup.bat
```

### 2. Verify Setup (Optional)

```bash
python test_setup.py
```

This will check:
- All Python packages are installed
- Ollama is running and models are available
- Directory structure is correct
- All required files exist

### 3. Start the Server

**Option 1: Use the startup script**
```bash
start_server.bat
```

**Option 2: Manual start**
```bash
.\.venv\Scripts\Activate.ps1
uvicorn backend.main:app --reload
```

### 4. Open the Web Interface

Navigate to: **http://localhost:8000**

## First Steps

1. **Upload a document**:
   - Click "Choose File" or drag & drop
   - Supported formats: PDF, TXT, MD, MARKDOWN
   - Click "Upload & Process"
   - Wait for processing to complete

2. **Try the sample document**:
   - A sample.txt file is already in `data/docs/`
   - You can ingest it by running: `python -m backend.ingest`
   - Or just upload it through the UI

3. **Ask a question**:
   - Type your question in the text area
   - Click "Ask Question" or press Enter
   - View the answer and sources

## Example Questions

- "What is Second Brain?"
- "What are the key features?"
- "How does it work?"
- "What technology is used?"

## Troubleshooting

### Server won't start
- Make sure virtual environment is activated
- Check if port 8000 is already in use
- Verify all dependencies are installed: `pip list`

### Ollama connection errors
- Ensure Ollama is running: `ollama serve`
- Test connection: `curl http://localhost:11434/api/tags`
- Verify models: `ollama list`

### Empty answers
- Make sure you've uploaded at least one document
- Check the upload status (should show chunk count)
- Try simpler, more direct questions

### Import errors
- Activate virtual environment
- Reinstall dependencies: `pip install -r requirements.txt --force-reinstall`

## Project Structure

```
second-brain/
├── backend/
│   ├── main.py          # FastAPI server
│   ├── ingest.py        # Document processing
│   └── qa.py            # Question answering
├── frontend/
│   └── index.html       # Web UI
├── data/
│   ├── docs/            # Uploaded documents
│   └── db/              # ChromaDB database
├── requirements.txt     # Python dependencies
├── setup.bat           # Setup script
├── start_server.bat    # Server startup script
└── test_setup.py       # Setup verification
```

## Next Steps

- Upload your own documents
- Experiment with different questions
- Customize the chunk size and overlap in `backend/ingest.py`
- Adjust the number of retrieved chunks in `backend/qa.py`

Enjoy your Second Brain! 🧠

