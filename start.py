# ==========================================================
# MediaStudio Pro - One-Click Launcher
# Starts Backend Server & Launches Frontend Dashboard
# ==========================================================

import os
import sys
import time
import webbrowser
import subprocess
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent
BACKEND_SERVER = ROOT_DIR / "backend" / "server.py"

def main():
    print("=" * 60)
    print("   🎬 Launching MediaStudio Pro Suite")
    print("=" * 60)
    
    server_process = subprocess.Popen(
        [sys.executable, str(BACKEND_SERVER)],
        cwd=str(ROOT_DIR)
    )
    
    time.sleep(1.5)
    url = "http://127.0.0.1:8765/dashboard/"
    print(f"[*] Opening dashboard at: {url}")
    webbrowser.open(url)
    
    try:
        server_process.wait()
    except KeyboardInterrupt:
        print("\n[*] Stopping MediaStudio Pro...")
        server_process.terminate()

if __name__ == "__main__":
    main()
