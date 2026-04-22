from app.cv2_config import cv2
import numpy as np
from app.vision.face_mesh_detector import FaceMeshDetector
from app.vision.pupil_detector_opencv import PupilDetectorOpenCV

class PupilDetector:
    def __init__(self):
        try:
            self.face_mesh = FaceMeshDetector()
            self.pupil_detector = PupilDetectorOpenCV()
            self.face_mesh_available = True
            print("✓ Face mesh detector initialized")
        except Exception as e:
            print(f"⚠ Face mesh detector failed: {e}")
            self.face_mesh_available = False
            self.pupil_detector = PupilDetectorOpenCV()
        
    def detect_pupil_size(self, frame):
        if frame is None or frame.size == 0:
            return None
            
        try:
            if self.face_mesh_available:
                landmarks = self.face_mesh.detect_face_landmarks(frame)
                
                if landmarks is None:
                    return self.pupil_detector.detect_pupil(frame)
                
                left_eye, right_eye = self.face_mesh.extract_eye_regions(frame, landmarks)
                
                left_pupil = self.pupil_detector.detect_pupil(left_eye) if left_eye is not None else None
                right_pupil = self.pupil_detector.detect_pupil(right_eye) if right_eye is not None else None
                
                valid_pupils = [p for p in [left_pupil, right_pupil] if p is not None]
                
                if valid_pupils:
                    return np.mean(valid_pupils)
                return None
            else:
                return self.pupil_detector.detect_pupil(frame)
                
        except Exception as e:
            print(f"Detection error: {e}")
            return None
