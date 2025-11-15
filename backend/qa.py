"""
Question answering module for Second Brain.
Implements RAG (Retrieval-Augmented Generation) using vector search and Mistral.
"""
import requests
from typing import List, Dict, Tuple
import chromadb
from chromadb.config import Settings
from pathlib import Path
from .ingest import embed_text, collection, OLLAMA_API_URL


# Configuration
LLM_MODEL = "mistral"
TOP_K = 5


def retrieve_relevant_chunks(question: str, top_k: int = TOP_K) -> Dict:
    """
    Retrieve the most relevant chunks for a question using vector similarity.
    
    Args:
        question: User's question
        top_k: Number of top chunks to retrieve
        
    Returns:
        Dictionary containing documents, metadatas, distances, and ids
    """
    try:
        # Get embedding for the question
        question_embedding = embed_text(question)
        
        # Query ChromaDB
        results = collection.query(
            query_embeddings=[question_embedding],
            n_results=top_k
        )
        
        return results
    except Exception as e:
        print(f"Error retrieving chunks: {e}")
        return {
            "documents": [[]],
            "metadatas": [[]],
            "distances": [[]],
            "ids": [[]]
        }


def build_prompt(question: str, relevant_chunks: List[str], max_context_length: int = 8000) -> str:
    """
    Build a prompt for the LLM with context from retrieved chunks.
    
    Args:
        question: User's question
        relevant_chunks: List of relevant text chunks
        max_context_length: Maximum characters for context (to prevent timeouts)
        
    Returns:
        Formatted prompt string
    """
    if not relevant_chunks:
        return f"""You are a helpful AI assistant. Answer the following question based on your general knowledge.

Question: {question}

Answer:"""
    
    # Limit context size to prevent timeouts with very long contexts
    context_parts = []
    current_length = 0
    
    for i, chunk in enumerate(relevant_chunks):
        chunk_formatted = f"[Chunk {i+1}]\n{chunk}"
        chunk_length = len(chunk_formatted)
        
        # If adding this chunk would exceed limit, stop
        if current_length + chunk_length + len("\n\n---\n\n") > max_context_length:
            break
        
        context_parts.append(chunk_formatted)
        current_length += chunk_length + len("\n\n---\n\n")
    
    context = "\n\n---\n\n".join(context_parts)
    
    prompt = f"""You are a helpful AI assistant. Use ONLY the context provided below to answer the question. 
If the answer cannot be found in the context, say "I don't have enough information in the provided documents to answer this question."

Context from documents:
{context}

Question: {question}

Answer:"""
    
    return prompt


def ask_mistral(prompt: str) -> str:
    """
    Send a prompt to Mistral via Ollama API and get a response.
    
    Args:
        prompt: The prompt to send to Mistral
        
    Returns:
        The generated response text
    """
    try:
        # Calculate timeout based on prompt length (longer prompts need more time)
        # Base timeout of 60s, plus 1s per 100 characters, max 600s (10 minutes)
        prompt_length = len(prompt)
        calculated_timeout = min(60 + (prompt_length // 100), 600)
        
        resp = requests.post(
            f"{OLLAMA_API_URL}/api/chat",
            json={
                "model": LLM_MODEL,
                "messages": [
                    {"role": "user", "content": prompt}
                ],
                "stream": False
            },
            timeout=calculated_timeout
        )
        resp.raise_for_status()
        return resp.json()["message"]["content"]
    except requests.exceptions.Timeout:
        print(f"Error: Request to Mistral timed out after {calculated_timeout} seconds")
        return f"Error: The question is too complex or the context is too large. The request timed out after {calculated_timeout} seconds. Try asking a shorter, more specific question."
    except Exception as e:
        print(f"Error calling Mistral: {e}")
        return f"Error: Could not get response from Mistral. {str(e)}"


def answer_question(question: str, top_k: int = TOP_K) -> Tuple[str, List[Dict]]:
    """
    Answer a question using RAG: retrieve relevant chunks and generate answer.
    
    Args:
        question: User's question
        top_k: Number of chunks to retrieve
        
    Returns:
        Tuple of (answer, sources) where sources is a list of metadata dicts
    """
    if not question.strip():
        return "Please provide a question.", []
    
    # For very long questions, reduce number of chunks to prevent timeouts
    # Long questions often need more processing time, so we limit context
    adjusted_top_k = top_k
    if len(question) > 500:
        adjusted_top_k = max(3, top_k - 2)  # Reduce chunks for very long questions
    elif len(question) > 200:
        adjusted_top_k = max(4, top_k - 1)  # Slightly reduce for long questions
    
    # Retrieve relevant chunks
    results = retrieve_relevant_chunks(question, adjusted_top_k)
    
    # Extract documents and metadata
    if results["documents"] and len(results["documents"][0]) > 0:
        relevant_chunks = results["documents"][0]
        sources = []
        
        # Build sources list
        for i, metadata in enumerate(results["metadatas"][0]):
            source_info = {
                "source": metadata.get("source", "Unknown"),
                "file_path": metadata.get("file_path", ""),
                "chunk_index": metadata.get("chunk_index", i),
                "similarity": 1 - results["distances"][0][i] if results["distances"] and i < len(results["distances"][0]) else None
            }
            sources.append(source_info)
    else:
        relevant_chunks = []
        sources = []
    
    # Build prompt (with context size limiting for long questions)
    prompt = build_prompt(question, relevant_chunks)
    
    # Get answer from Mistral
    answer = ask_mistral(prompt)
    
    return answer, sources


if __name__ == "__main__":
    # Test the QA system
    test_question = "What is this document about?"
    answer, sources = answer_question(test_question)
    print(f"Question: {test_question}")
    print(f"Answer: {answer}")
    print(f"Sources: {sources}")

