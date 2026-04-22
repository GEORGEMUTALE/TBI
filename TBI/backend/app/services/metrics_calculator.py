import numpy as np
from typing import List, Dict

class MetricsCalculator:
    def calculate_metrics(self, time_series: List[Dict], flash_time: float) -> Dict:
        if not time_series:
            return {}
        
        times = np.array([d["time_ms"] for d in time_series])
        radii = np.array([d["pupil_radius"] for d in time_series])
        
        if flash_time > 0:
            pre_flash = times < flash_time
            if np.any(pre_flash):
                baseline_size = np.mean(radii[pre_flash])
            else:
                baseline_size = np.mean(radii[:min(10, len(radii))])
        else:
            baseline_size = np.mean(radii[:min(10, len(radii))])
        
        if flash_time > 0:
            post_flash = times >= flash_time
            if np.any(post_flash):
                min_size = np.min(radii[post_flash])
            else:
                min_size = np.min(radii)
        else:
            min_size = np.min(radii)
        
        percent_change = ((min_size - baseline_size) / baseline_size) * 100
        
        latency = self._calculate_latency(times, radii, flash_time)
        constriction_velocity = self._calculate_velocity(times, radii, flash_time)
        recovery_time = self._calculate_recovery(times, radii, flash_time, baseline_size)
        
        return {
            "baseline_size": float(baseline_size),
            "min_size": float(min_size),
            "percent_change": float(percent_change),
            "latency": float(latency),
            "constriction_velocity": float(constriction_velocity),
            "recovery_time": float(recovery_time)
        }
    
    def _calculate_latency(self, times, radii, flash_time):
        if flash_time <= 0:
            return 0.0
            
        post_flash = np.where(times >= flash_time)[0]
        if len(post_flash) < 2:
            return 0.0
            
        for i in range(1, len(post_flash)):
            idx = post_flash[i]
            prev_idx = post_flash[i-1]
            if radii[idx] < radii[prev_idx]:
                return times[idx] - flash_time
        return 0.0
    
    def _calculate_velocity(self, times, radii, flash_time):
        if flash_time <= 0:
            return 0.0
            
        post_flash = times >= flash_time
        if not np.any(post_flash):
            return 0.0
            
        post_times = times[post_flash]
        post_radii = radii[post_flash]
        
        if len(post_times) < 2:
            return 0.0
            
        min_idx = np.argmin(post_radii)
        if min_idx == 0:
            return 0.0
            
        time_diff = post_times[min_idx] - post_times[0]
        radius_diff = post_radii[min_idx] - post_radii[0]
        
        if time_diff > 0:
            return radius_diff / time_diff
        return 0.0
    
    def _calculate_recovery(self, times, radii, flash_time, baseline):
        if flash_time <= 0:
            return 0.0
            
        post_flash = times >= flash_time
        if not np.any(post_flash):
            return 0.0
            
        min_idx = np.argmin(radii[post_flash]) + np.where(post_flash)[0][0]
        recovery_threshold = baseline * 0.75
        
        for i in range(min_idx, len(times)):
            if radii[i] >= recovery_threshold:
                return times[i] - times[min_idx]
        return 0.0
