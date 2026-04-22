from fastapi import APIRouter, WebSocket, WebSocketDisconnect
import base64
import json
import numpy as np
from app.cv2_config import cv2
from app.services.live_tracker import LivePupilTracker

router = APIRouter()
active_trackers = {}

@router.websocket("/live-track")
async def websocket_live_track(websocket: WebSocket):
    await websocket.accept()
    session_id = str(websocket.client)
    print(f"✅ New WebSocket connection: {session_id}")
    
    tracker = LivePupilTracker()
    active_trackers[session_id] = tracker
    
    try:
        while True:
            data = await websocket.receive_text()
            message = json.loads(data)
            
            if message['type'] == 'frame':
                result = await tracker.process_frame(
                    message['frame'],
                    message['timestamp'],
                    message.get('flash_triggered', False)
                )
                
                if result:
                    await websocket.send_json({
                        'type': 'update',
                        'pupil_radius': result['pupil_radius'],
                        'time_ms': result['time_ms'],
                        'timestamp': result['timestamp']
                    })
                    
                    # Send graph update every 10 frames
                    if tracker.frame_count % 10 == 0:
                        graph = tracker.get_live_graph()
                        if graph:
                            await websocket.send_json({
                                'type': 'graph_update',
                                'image': graph
                            })
            
            elif message['type'] == 'start_recording':
                tracker.start_recording()
                await websocket.send_json({
                    'type': 'recording_started',
                    'message': 'Analysis started'
                })
            
            elif message['type'] == 'stop_recording':
                final_metrics = tracker.stop_recording()
                final_graph = tracker.get_final_graph()
                
                await websocket.send_json({
                    'type': 'recording_stopped',
                    'metrics': final_metrics,
                    'graph': final_graph
                })
            
            elif message['type'] == 'flash':
                tracker.trigger_flash(message['timestamp'])
                await websocket.send_json({
                    'type': 'flash_triggered',
                    'timestamp': message['timestamp']
                })
                
    except WebSocketDisconnect:
        print(f"❌ WebSocket disconnected: {session_id}")
        if session_id in active_trackers:
            del active_trackers[session_id]
    except Exception as e:
        print(f"⚠ WebSocket error: {e}")
        await websocket.close()
