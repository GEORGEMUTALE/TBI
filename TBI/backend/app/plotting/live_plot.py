import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from io import BytesIO
import base64
from typing import List, Dict, Optional

def generate_live_graph(times: List[float], radii: List[float], 
                       flash_time: Optional[float], metrics: Dict) -> str:
    if not times or not radii:
        return ""
    
    fig, ax = plt.subplots(figsize=(10, 5))
    
    ax.plot(times, radii, 'b-', linewidth=2, alpha=0.8, label='Pupil Size')
    
    if flash_time and flash_time > 0:
        ax.axvline(x=flash_time, color='red', linestyle='--', 
                  linewidth=2, label='Flash', alpha=0.8)
    
    ax.plot(times[-1], radii[-1], 'go', markersize=8, label='Current')
    
    metrics_text = f"Baseline: {metrics['baseline']:.1f}px\nCurrent: {metrics['current']:.1f}px\nMin: {metrics['min']:.1f}px"
    ax.text(0.02, 0.98, metrics_text, transform=ax.transAxes,
            fontsize=10, verticalalignment='top',
            bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))
    
    ax.set_xlabel('Time (ms)', fontsize=12)
    ax.set_ylabel('Pupil Radius (pixels)', fontsize=12)
    ax.set_title('Live Pupil Tracking', fontsize=14, fontweight='bold')
    ax.grid(True, alpha=0.3)
    ax.legend(loc='upper right')
    
    plt.tight_layout()
    
    buffer = BytesIO()
    plt.savefig(buffer, format='png', dpi=100)
    buffer.seek(0)
    image_base64 = base64.b64encode(buffer.getvalue()).decode()
    plt.close(fig)
    
    return image_base64

def generate_final_graph(time_series: List[Dict], flash_time: float, metrics: Dict) -> str:
    if not time_series:
        return ""
    
    times = [d["time_ms"] for d in time_series]
    radii = [d["pupil_radius"] for d in time_series]
    
    fig, ax = plt.subplots(figsize=(12, 6))
    
    ax.plot(times, radii, 'b-', linewidth=2.5, label='Pupil Radius')
    
    if flash_time > 0:
        ax.axvline(x=flash_time, color='red', linestyle='--', 
                  linewidth=2, label=f'Flash at {flash_time:.0f}ms')
    
    baseline_mask = np.array(times) < flash_time if flash_time > 0 else np.ones(len(times), dtype=bool)
    if np.any(baseline_mask):
        ax.plot(np.array(times)[baseline_mask], np.array(radii)[baseline_mask], 
               'g-', linewidth=3, alpha=0.7, label='Baseline')
    
    min_idx = np.argmin(radii)
    ax.plot(times[min_idx], radii[min_idx], 'ro', markersize=10, label='Minimum')
    ax.annotate(f'Min: {radii[min_idx]:.1f}px', 
               xy=(times[min_idx], radii[min_idx]),
               xytext=(times[min_idx] + 100, radii[min_idx] + 5),
               fontsize=10, arrowprops=dict(arrowstyle='->', color='red'))
    
    metrics_text = f"""Final Metrics:
Baseline: {metrics['baseline_size']:.2f}px
Minimum: {metrics['min_size']:.2f}px
Change: {metrics['percent_change']:.1f}%
Latency: {metrics['latency']:.0f}ms
Velocity: {abs(metrics['constriction_velocity']):.2f}px/ms
Recovery: {metrics['recovery_time']:.0f}ms"""
    
    ax.text(0.02, 0.98, metrics_text, transform=ax.transAxes,
            fontsize=10, verticalalignment='top',
            bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.8))
    
    ax.set_xlabel('Time (ms)', fontsize=12, fontweight='bold')
    ax.set_ylabel('Pupil Radius (pixels)', fontsize=12, fontweight='bold')
    ax.set_title('Pupil Reaction Analysis - TBI Screening', fontsize=14, fontweight='bold')
    ax.grid(True, alpha=0.3)
    ax.legend(loc='upper right')
    
    plt.tight_layout()
    
    buffer = BytesIO()
    plt.savefig(buffer, format='png', dpi=150)
    buffer.seek(0)
    image_base64 = base64.b64encode(buffer.getvalue()).decode()
    plt.close(fig)
    
    return image_base64
