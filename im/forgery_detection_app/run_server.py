#!/usr/bin/env python
"""
Test script to start the Flask app and verify it works.
Run this as: python run_server.py
"""
import os
import sys
from pathlib import Path

# Setup path
APP_DIR = Path(__file__).parent
PARENT_DIR = APP_DIR.parent
sys.path.insert(0, str(PARENT_DIR))

# Change to app directory
os.chdir(str(APP_DIR))

# Start the Flask app
if __name__ == '__main__':
    print("=" * 70)
    print("STARTING FORGERY DETECTION FLASK APP")
    print("=" * 70)
    print(f"\nApp directory: {APP_DIR}")
    print(f"Parent directory: {PARENT_DIR}")
    print(f"Python executable: {sys.executable}")
    print(f"Python version: {sys.version}")
    print("\nStarting Flask server on http://0.0.0.0:5000")
    print("Press Ctrl+C to stop the server\n")
    
    from app import app
    
    # Run with proper configuration
    app.run(
        debug=False,  # Set to False for production-like behavior
        host='0.0.0.0',
        port=5000,
        threaded=True,
        use_reloader=False  # Disable reloader to avoid double startup
    )
