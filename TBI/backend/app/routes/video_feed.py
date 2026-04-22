from fastapi import APIRouter, Response
from app.cv2_config import cv2

router = APIRouter()
camera = None

@router.get("/video-feed")
async def video_feed():
    """MJPEG video feed endpoint for testing"""
    async def generate():
        global camera
        try:
            camera = cv2.VideoCapture(0)
            while True:
                success, frame = camera.read()
                if not success:
                    break
                
                ret, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 70])
                yield (b'--frame\r\n'
                       b'Content-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n')
        except Exception as e:
            print(f"Video feed error: {e}")
        finally:
            if camera:
                camera.release()
    
    return Response(generate(), media_type="multipart/x-mixed-replace; boundary=frame")

@router.on_event("shutdown")
async def shutdown():
    global camera
    if camera:
        camera.release()
