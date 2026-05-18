#!/usr/bin/env python3
"""
Shopping Site Startup Script
This script helps you start both backend and frontend services easily.
"""

import os
import sys
import subprocess
import threading
import time
import webbrowser
from pathlib import Path

def check_python_version():
    """Check if Python version is compatible."""
    if sys.version_info < (3, 7):
        print("Error: Python 3.7 or higher is required.")
        sys.exit(1)
    print(f"✓ Python {sys.version.split()[0]} detected")

def check_dependencies():
    """Check if required dependencies are installed."""
    try:
        import flask
        import flask_cors
        print("✓ Backend dependencies are available")
        return True
    except ImportError as e:
        print(f"✗ Missing dependency: {e}")
        print("Please run: pip install -r backend/requirements.txt")
        return False

def start_backend():
    """Start the Flask backend server."""
    print("🚀 Starting backend server...")
    backend_dir = Path("backend")
    if not backend_dir.exists():
        print("✗ Backend directory not found")
        return None
    
    os.chdir(backend_dir)
    try:
        # Start Flask app
        process = subprocess.Popen([sys.executable, "app.py"])
        print("✓ Backend server started on http://localhost:5000")
        return process
    except Exception as e:
        print(f"✗ Failed to start backend: {e}")
        return None

def start_frontend():
    """Start the frontend server."""
    print("🎨 Starting frontend server...")
    frontend_dir = Path("frontend")
    if not frontend_dir.exists():
        print("✗ Frontend directory not found")
        return None
    
    os.chdir(frontend_dir)
    try:
        # Try to start with Python's built-in HTTP server
        process = subprocess.Popen([sys.executable, "-m", "http.server", "3000"])
        print("✓ Frontend server started on http://localhost:3000")
        return process
    except Exception as e:
        print(f"✗ Failed to start frontend: {e}")
        return None

def open_browser():
    """Open the browser after a short delay."""
    time.sleep(3)
    try:
        webbrowser.open("http://localhost:3000")
        print("🌐 Browser opened to http://localhost:3000")
    except:
        print("Could not open browser automatically")

def main():
    """Main function to start the shopping site."""
    print("=" * 50)
    print("🛍️  Shopping Site Startup")
    print("=" * 50)
    
    # Check requirements
    check_python_version()
    if not check_dependencies():
        sys.exit(1)
    
    # Change to project directory
    project_dir = Path(__file__).parent
    os.chdir(project_dir)
    print(f"📁 Working directory: {project_dir.absolute()}")
    
    # Start servers
    backend_process = start_backend()
    frontend_process = start_frontend()
    
    if not backend_process or not frontend_process:
        print("\n✗ Failed to start servers")
        if backend_process:
            backend_process.terminate()
        if frontend_process:
            frontend_process.terminate()
        sys.exit(1)
    
    # Open browser in a separate thread
    browser_thread = threading.Thread(target=open_browser)
    browser_thread.daemon = True
    browser_thread.start()
    
    print("\n" + "=" * 50)
    print("🎉 Shopping Site is running!")
    print("📱 Frontend: http://localhost:3000")
    print("🔧 Backend API: http://localhost:5000")
    print("📚 API Docs: http://localhost:5000/api/products")
    print("\nPress Ctrl+C to stop the servers")
    print("=" * 50)
    
    try:
        # Wait for processes
        backend_process.wait()
        frontend_process.wait()
    except KeyboardInterrupt:
        print("\n\n🛑 Stopping servers...")
        if backend_process:
            backend_process.terminate()
        if frontend_process:
            frontend_process.terminate()
        print("✓ Servers stopped")

if __name__ == "__main__":
    main()