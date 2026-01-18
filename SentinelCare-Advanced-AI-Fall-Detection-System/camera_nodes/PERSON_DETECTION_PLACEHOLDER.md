# Person Detection Placeholder Documentation

## ⚠️ Important Notice

The `detect_person()` method in `camera_node.py` is currently a **PLACEHOLDER** implementation. It does not perform actual person detection but instead assumes a person is always detected in the center of the frame for demonstration purposes.

## Current Implementation

### What It Does

The placeholder function:
- Always returns `person_detected = True`
- Creates a bounding box in the center of the frame (40% width, 60% height)
- Returns a fixed confidence score of 0.85
- Assumes 1 person is detected

### Code Location

The placeholder is located in:
- **File**: `camera_nodes/camera_node.py`
- **Method**: `CameraNode.detect_person(frame)`
- **Line**: ~173

## Visual Indicators

When running the camera node, you will see:
1. **Green bounding box** drawn in the center of the frame
2. **"Person (0.85)" label** above the bounding box
3. **"PLACEHOLDER: Person Detection"** warning text at the bottom
4. **"Person: Detected"** status in the info overlay

## Future Implementation Options

### Option 1: MediaPipe Pose

MediaPipe provides real-time pose estimation and can detect persons:

```python
import mediapipe as mp
import cv2

def detect_person_mediapipe(self, frame):
    """Replace placeholder with MediaPipe implementation."""
    mp_pose = mp.solutions.pose
    mp_drawing = mp.solutions.drawing_utils
    
    with mp_pose.Pose(
        min_detection_confidence=0.5,
        min_tracking_confidence=0.5
    ) as pose:
        # Convert BGR to RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = pose.process(rgb_frame)
        
        if results.pose_landmarks:
            # Calculate bounding box from landmarks
            landmarks = results.pose_landmarks.landmark
            # Extract min/max x,y coordinates
            # Return bounding box and confidence
```

**Installation:**
```bash
pip install mediapipe
```

### Option 2: YOLO (You Only Look Once)

YOLO is a popular object detection model that can detect persons:

```python
from ultralytics import YOLO
import cv2

def detect_person_yolo(self, frame):
    """Replace placeholder with YOLO implementation."""
    # Load YOLO model (downloads automatically on first use)
    model = YOLO('yolov8n.pt')  # nano model for speed
    
    # Run inference
    results = model(frame, classes=[0])  # class 0 = person in COCO
    
    detections = []
    for result in results:
        boxes = result.boxes
        for box in boxes:
            # Extract bounding box coordinates
            x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
            confidence = box.conf[0].cpu().numpy()
            
            detections.append({
                'person_detected': True,
                'bounding_box': {
                    'x': int(x1),
                    'y': int(y1),
                    'width': int(x2 - x1),
                    'height': int(y2 - y1)
                },
                'confidence': float(confidence),
                'num_persons': len(boxes)
            })
    
    return detections[0] if detections else {'person_detected': False}
```

**Installation:**
```bash
pip install ultralytics
```

### Option 3: OpenPose

OpenPose provides multi-person pose estimation:

```python
# Requires OpenPose installation and Python bindings
# More complex setup required
```

## Integration Steps

To replace the placeholder:

1. **Choose your detection method** (MediaPipe or YOLO recommended)

2. **Install required dependencies**:
   ```bash
   pip install mediapipe  # For MediaPipe
   # OR
   pip install ultralytics  # For YOLO
   ```

3. **Replace the `detect_person()` method** in `camera_node.py`:
   - Remove the placeholder code (lines ~217-240)
   - Implement actual detection logic
   - Maintain the same return format (dictionary structure)

4. **Update return format** if needed:
   - Ensure `person_detected` is boolean
   - Ensure `bounding_box` contains x, y, width, height
   - Ensure `confidence` is float between 0.0 and 1.0
   - Ensure `num_persons` is integer

5. **Test the implementation**:
   ```bash
   python camera_nodes/camera_node.py
   ```

6. **Remove placeholder warnings**:
   - Remove "PLACEHOLDER: Person Detection" text from display
   - Update docstrings to reflect actual implementation

## Testing

Run the example to see the placeholder in action:

```bash
python camera_nodes/person_detection_example.py
```

Or run the camera node directly:

```bash
python camera_nodes/camera_node.py
```

## Notes

- The placeholder is designed to demonstrate the visualization pipeline
- Actual detection will improve accuracy and enable real fall detection
- MediaPipe is recommended for real-time performance on edge devices
- YOLO provides better accuracy but may be slower on low-end hardware
- Consider using TensorFlow Lite or ONNX for optimized models on edge devices
