from app.cv2_config import cv2
import mediapipe as mp
import numpy as np

class FaceMeshDetector:
    def __init__(self):
        self.mp_face_mesh = mp.solutions.face_mesh
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            static_image_mode=False,
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        
        self.LEFT_EYE_INDICES = [33, 133, 157, 158, 159, 160, 161, 173]
        self.RIGHT_EYE_INDICES = [362, 263, 387, 386, 385, 384, 398, 466]
        print("✓ FaceMesh detector initialized")
    
    def detect_face_landmarks(self, frame):
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.face_mesh.process(rgb_frame)
        
        if not results.multi_face_landmarks:
            return None
        
        return results.multi_face_landmarks[0]
    
    def extract_eye_regions(self, frame, landmarks):
        h, w = frame.shape[:2]
        
        left_eye_points = []
        right_eye_points = []
        
        for idx in self.LEFT_EYE_INDICES:
            x = int(landmarks.landmark[idx].x * w)
            y = int(landmarks.landmark[idx].y * h)
            left_eye_points.append([x, y])
        
        for idx in self.RIGHT_EYE_INDICES:
            x = int(landmarks.landmark[idx].x * w)
            y = int(landmarks.landmark[idx].y * h)
            right_eye_points.append([x, y])
        
        left_eye_bbox = self._get_bounding_box(left_eye_points, frame)
        right_eye_bbox = self._get_bounding_box(right_eye_points, frame)
        
        return left_eye_bbox, right_eye_bbox
    
    def _get_bounding_box(self, points, frame):
        points = np.array(points)
        x_min = max(0, np.min(points[:, 0]) - 10)
        x_max = min(frame.shape[1], np.max(points[:, 0]) + 10)
        y_min = max(0, np.min(points[:, 1]) - 10)
        y_max = min(frame.shape[0], np.max(points[:, 1]) + 10)
        
        if x_max <= x_min or y_max <= y_min:
            return None
        
        eye_region = frame[y_min:y_max, x_min:x_max]
        return eye_region if eye_region.size > 0 else None
