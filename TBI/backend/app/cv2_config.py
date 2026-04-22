"""
OpenCV configuration for headless environment
This MUST be imported before any other module that uses cv2
"""
import os
import sys

# Set environment variables for headless operation
os.environ['OPENCV_IO_ENABLE_OPENEXR'] = '1'
os.environ['QT_QPA_PLATFORM'] = 'offscreen'
os.environ['DISPLAY'] = ':99'
os.environ['OPENCV_OPENCL_RUNTIME'] = ''

# Try to import cv2
try:
    import cv2
    CV2_AVAILABLE = True
    print(f"✓ OpenCV loaded successfully (version: {cv2.__version__})")
except ImportError as e:
    print(f"✗ OpenCV import failed: {e}")
    CV2_AVAILABLE = False
    cv2 = None

# Export cv2
__all__ = ['cv2', 'CV2_AVAILABLE']
