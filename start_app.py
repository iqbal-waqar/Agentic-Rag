#!/usr/bin/env python3

import os
import sys
import subprocess
import threading
import time

def check_dependencies():
    required_packages = {
        'fastapi': 'fastapi',
        'uvicorn': 'uvicorn', 
        'streamlit': 'streamlit',
        'requests': 'requests',
        'pinecone-client': 'pinecone'
    }
    
    missing = []
    for package, import_name in required_packages.items():
        try:
            __import__(import_name)
        except ImportError:
            missing.append(package)
    
    if missing:
        print(f"❌ Missing packages: {', '.join(missing)}")
        print(f"Install with: pip install {' '.join(missing)}")
        return False
    
    print("✅ All dependencies installed")
    return True

def start_backend():
    print("🚀 Starting Backend...")
    os.chdir("/home/rohail/Desktop/Agentic-Rag")
    subprocess.run(["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"])

def start_frontend():
    print("🎨 Starting Frontend...")
    time.sleep(3) 
    os.chdir("/home/rohail/Desktop/Agentic-Rag/frontend")
    subprocess.run(["streamlit", "run", "app.py", "--server.port", "8501"])

def main():
    print("🤖 Agentic RAG Chatbot")
    print("=" * 40)
    
    if not check_dependencies():
        sys.exit(1)
    
    print("\n📋 Starting servers:")
    print("   • Backend: http://localhost:8000")
    print("   • Frontend: http://localhost:8501")
    print("\n🔧 Press Ctrl+C to stop")
    print("-" * 40)
    
    try:
        backend_thread = threading.Thread(target=start_backend, daemon=True)
        backend_thread.start()
        
        start_frontend()
        
    except KeyboardInterrupt:
        print("\n👋 Shutting down...")

if __name__ == "__main__":
    main()