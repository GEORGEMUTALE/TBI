from app.cv2_config import cv2
import numpy as np

class PupilDetectorOpenCV:
    def detect_pupil(self, eye_region):
        if eye_region is None or eye_region.size == 0:
            return None
        
        try:
            gray = cv2.cvtColor(eye_region, cv2.COLOR_BGR2GRAY)
            blurred = cv2.GaussianBlur(gray, (5, 5), 0)
            
            circles = cv2.HoughCircles(
                blurred,
                cv2.HOUGH_GRADIENT,
                dp=1,
                minDist=20,
                param1=50,
                param2=30,
                minRadius=3,
                maxRadius=min(eye_region.shape[0], eye_region.shape[1]) // 2
            )
            
            if circles is not None:
                circles = np.round(circles[0, :]).astype("int")
                largest_circle = max(circles, key=lambda x: x[2])
                return float(largest_circle[2])
            
            _, threshold = cv2.threshold(blurred, 30, 255, cv2.THRESH_BINARY_INV)
            contours, _ = cv2.findContours(threshold, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            if contours:
                largest_contour = max(contours, key=cv2.contourArea)
                (x, y), radius = cv2.minEnclosingCircle(largest_contour)
                
                if radius > 2:
                    return float(radius)
            
            return None
            
        except Exception as e:
            print(f"Pupil detection error: {e}")
            return None
