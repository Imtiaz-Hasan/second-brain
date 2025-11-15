"""
Quick test script to verify the setup is working correctly.
Run this after installing dependencies to check if everything is configured properly.
"""
import sys
import os
from pathlib import Path

# Fix Windows console encoding
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except:
        pass

def test_imports():
    """Test if all required packages can be imported."""
    print("Testing imports...")
    try:
        import fastapi
        import uvicorn
        import requests
        import chromadb
        import pydantic
        import pypdf
        print("[OK] All imports successful")
        return True
    except ImportError as e:
        print(f"[FAIL] Import error: {e}")
        print("Run: pip install -r requirements.txt")
        return False

def test_ollama_connection():
    """Test if Ollama is running and models are available."""
    print("\nTesting Ollama connection...")
    try:
        import requests
    except ImportError:
        print("[FAIL] requests module not installed. Run: pip install -r requirements.txt")
        return False
    
    try:
        resp = requests.get("http://localhost:11434/api/tags", timeout=5)
        if resp.status_code == 200:
            models = resp.json().get("models", [])
            model_names = [m.get("name", "") for m in models]
            
            has_mistral = any("mistral" in name for name in model_names)
            has_embed = any("nomic-embed" in name for name in model_names)
            
            if has_mistral and has_embed:
                print("[OK] Ollama is running and required models are available")
                return True
            else:
                print("[WARN] Ollama is running but missing models:")
                if not has_mistral:
                    print("   - Missing: mistral (run: ollama pull mistral)")
                if not has_embed:
                    print("   - Missing: nomic-embed-text (run: ollama pull nomic-embed-text)")
                return False
        else:
            print(f"[FAIL] Ollama returned status code: {resp.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("[FAIL] Cannot connect to Ollama. Make sure it's running on http://localhost:11434")
        print("   Start Ollama or run: ollama serve")
        return False
    except Exception as e:
        print(f"[FAIL] Error testing Ollama: {e}")
        return False

def test_directories():
    """Test if required directories exist."""
    print("\nTesting directory structure...")
    required_dirs = [
        Path("backend"),
        Path("frontend"),
        Path("data/docs"),
        Path("data/db")
    ]
    
    all_exist = True
    for dir_path in required_dirs:
        if dir_path.exists():
            print(f"[OK] {dir_path} exists")
        else:
            print(f"[FAIL] {dir_path} missing")
            all_exist = False
    
    return all_exist

def test_backend_files():
    """Test if backend files exist."""
    print("\nTesting backend files...")
    required_files = [
        Path("backend/main.py"),
        Path("backend/ingest.py"),
        Path("backend/qa.py"),
        Path("frontend/index.html")
    ]
    
    all_exist = True
    for file_path in required_files:
        if file_path.exists():
            print(f"[OK] {file_path} exists")
        else:
            print(f"[FAIL] {file_path} missing")
            all_exist = False
    
    return all_exist

def main():
    """Run all tests."""
    print("=" * 50)
    print("Second Brain Setup Verification")
    print("=" * 50)
    
    results = []
    results.append(("Imports", test_imports()))
    results.append(("Ollama Connection", test_ollama_connection()))
    results.append(("Directories", test_directories()))
    results.append(("Backend Files", test_backend_files()))
    
    print("\n" + "=" * 50)
    print("Summary:")
    print("=" * 50)
    
    all_passed = True
    for name, passed in results:
        status = "[PASS]" if passed else "[FAIL]"
        print(f"{name}: {status}")
        if not passed:
            all_passed = False
    
    print("=" * 50)
    
    if all_passed:
        print("\n[SUCCESS] All tests passed! You're ready to start the server.")
        print("Run: uvicorn backend.main:app --reload")
    else:
        print("\n[WARN] Some tests failed. Please fix the issues above.")
        sys.exit(1)

if __name__ == "__main__":
    main()

