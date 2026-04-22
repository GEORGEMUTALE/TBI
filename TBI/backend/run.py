#!/usr/bin/env python
"""
Startup script for TBI Pupil Tracker
"""
import os
import sys

# Add backend directory to path
backend_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, backend_dir)

# Set environment variables for headless OpenCV
os.environ['OPENCV_IO_ENABLE_OPENEXR'] = '1'
os.environ['QT_QPA_PLATFORM'] = 'offscreen'
os.environ['DISPLAY'] = ':99'

if __name__ == "__main__":
    import uvicorn
    print("=" * 50)
    print("TBI Pupil Live Tracker")
    print("=" * 50)
    print(f"Starting server on http://0.0.0.0:8000")
    print("Press Ctrl+C to stop")
    print("=" * 50)
    
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
