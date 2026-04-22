import numpy as np
from collections import deque
from datetime import datetime
import base64
from app.cv2_config import cv2
from app.services.pupil_detector import PupilDetector
from app.services.metrics_calculator import MetricsCalculator
from app.plotting.live_plot import generate_live_graph, generate_final_graph

class LivePupilTracker:
    def __init__(self, max_buffer_size=300):
        self.pupil_detector = PupilDetector()
        self.metrics_calculator = MetricsCalculator()
        
        self.time_data = deque(maxlen=max_buffer_size)
        self.radius_data = deque(maxlen=max_buffer_size)
        
        self.is_recording = False
        self.recording_start_time = None
        self.recording_data = []
        self.flash_time = None
        self.frame_count = 0
        self.baseline_frames = []
        
    def start_recording(self):
        self.is_recording = True
        self.recording_start_time = datetime.now()
        self.recording_data = []
        self.flash_time = None
        self.baseline_frames = []
        print("📹 Recording started")
        
    def stop_recording(self):
        self.is_recording = False
        print("⏹️ Recording stopped")
        
        if not self.recording_data:
            return {}
        
        metrics = self.metrics_calculator.calculate_metrics(
            self.recording_data,
            self.flash_time or 0
        )
        return metrics
    
    def trigger_flash(self, timestamp):
        self.flash_time = timestamp
        print(f"⚡ Flash triggered at {timestamp}ms")
    
    async def process_frame(self, frame_b64, timestamp, flash_triggered=False):
        try:
            img_data = base64.b64decode(frame_b64)
            nparr = np.frombuffer(img_data, np.uint8)
            frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            
            if frame is None:
                return None
            
            pupil_radius = self.pupil_detector.detect_pupil_size(frame)
            
            if pupil_radius is None:
                return None
            
            if self.recording_start_time:
                current_time = (datetime.now() - self.recording_start_time).total_seconds() * 1000
            else:
                current_time = self.frame_count * 33
            
            self.time_data.append(current_time)
            self.radius_data.append(pupil_radius)
            
            if self.is_recording:
                self.recording_data.append({
                    'time_ms': current_time,
                    'pupil_radius': pupil_radius
                })
                
                if current_time < 500 and len(self.baseline_frames) < 30:
                    self.baseline_frames.append(pupil_radius)
            
            if flash_triggered and not self.flash_time:
                self.flash_time = current_time
            
            self.frame_count += 1
            
            return {
                'pupil_radius': float(pupil_radius),
                'time_ms': float(current_time),
                'timestamp': timestamp
            }
            
        except Exception as e:
            print(f"Frame processing error: {e}")
            return None
    
    def get_live_graph(self):
        if len(self.time_data) < 5:
            return None
            
        current_metrics = {}
        if self.baseline_frames:
            current_metrics['baseline'] = np.mean(self.baseline_frames)
        else:
            current_metrics['baseline'] = np.mean(list(self.radius_data)[:10]) if self.radius_data else 0
            
        current_metrics['current'] = self.radius_data[-1] if self.radius_data else 0
        current_metrics['min'] = np.min(self.radius_data) if self.radius_data else 0
        
        return generate_live_graph(
            list(self.time_data),
            list(self.radius_data),
            self.flash_time,
            current_metrics
        )
    
    def get_final_graph(self):
        if not self.recording_data:
            return None
            
        metrics = self.metrics_calculator.calculate_metrics(
            self.recording_data,
            self.flash_time or 0
        )
        
        return generate_final_graph(self.recording_data, self.flash_time or 0, metrics)
