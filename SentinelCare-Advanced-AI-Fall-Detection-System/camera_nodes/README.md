# Camera Nodes Module

This module handles camera operations and fall detection.

## Components

### CameraNode
Main class for managing a single camera node. Handles:
- Camera initialization
- Frame capture
- Communication with backend server

### FallDetector
Fall detection algorithm that:
- Extracts pose keypoints from video frames
- Analyzes keypoints to detect falls
- Returns detection results with confidence scores

## Usage Example

```python
from camera_nodes.camera_node import CameraNode

# Initialize camera node
camera = CameraNode(camera_id=0, node_id="camera_01")

# Start streaming
camera.start_streaming()

# Process frames (handled automatically)
# Detection results are sent to backend server
```

## Integration with Backend

Camera nodes send detection results to the backend server via HTTP POST:

```python
POST /api/detections
{
    "node_id": "camera_01",
    "timestamp": 1234567890.123,
    "fall_detected": true,
    "confidence": 0.85,
    "location": "room_101"
}
```

## Fall Detection Algorithm

The fall detection algorithm uses pose estimation to:
1. Extract human pose keypoints (joints)
2. Analyze keypoint positions and movements
3. Classify whether a fall has occurred

Common indicators of falls:
- Person becomes horizontal (lying down)
- Rapid downward movement
- Keypoints below normal height threshold
