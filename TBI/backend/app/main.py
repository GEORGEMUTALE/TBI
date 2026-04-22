"""
TBI Pupil Live Tracker - Main Application
"""
import os
import sys

# First, configure OpenCV for headless environment
from app.cv2_config import CV2_AVAILABLE

if not CV2_AVAILABLE:
    print("ERROR: OpenCV is required for this application")
    sys.exit(1)

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.routes import websocket, video_feed

app = FastAPI(title="TBI Pupil Live Tracker", version="1.0.0")

# CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(websocket.router, prefix="/api")
app.include_router(video_feed.router, prefix="/api")

# Serve frontend files
frontend_path = os.path.join(os.path.dirname(__file__), "../../frontend")
if os.path.exists(frontend_path):
    app.mount("/", StaticFiles(directory=frontend_path, html=True), name="frontend")
    print(f"✓ Frontend mounted from {frontend_path}")
else:
    print(f"⚠ Frontend not found at {frontend_path}")

@app.get("/health")
async def health_check():
    return {"status": "live", "message": "TBI Pupil Tracker is running"}

@app.get("/api/info")
async def get_info():
    return {
        "name": "TBI Pupil Tracker",
        "version": "1.0.0",
        "status": "running",
        "opencv_available": CV2_AVAILABLE
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
