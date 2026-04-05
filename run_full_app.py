import subprocess
import time
import os
import sys
import webbrowser
from pathlib import Path

if sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

def run_app():
    print("🚀 Initializing Internal IT Assist Bot...")
    
    # Use the current python executable to run sub-processes
    python_exe = sys.executable
    
    # 1. Start Mock Ollama
    print("📡 Starting Mock LLM Service (127.0.0.1:11435)...")
    mock_process = subprocess.Popen([python_exe, "mock_ollama.py"])
    
    # 2. Start Backend
    print("⚙️  Starting FastAPI Backend (127.0.0.1:8000)...")
    backend_process = subprocess.Popen([python_exe, "-m", "backend.main"])
    
    # Wait for services to initialize
    time.sleep(3)
    
    # 3. Open Frontend
    frontend_path = Path("frontend/index.html").absolute()
    print(f"🖥️  Opening Frontend: {frontend_path}")
    webbrowser.open(f"file:///{frontend_path}")
    
    print("\n✅ System matches operational state.")
    print("Press Ctrl+C to terminate all services.")
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n🛑 Terminating services...")
        mock_process.terminate()
        backend_process.terminate()
        print("Done.")

if __name__ == "__main__":
    run_app()
