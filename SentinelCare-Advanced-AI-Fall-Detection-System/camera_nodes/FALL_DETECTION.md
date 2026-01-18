# Rule-Based Fall Detection Documentation

## Overview

The camera node includes a simple, explainable rule-based fall detection system that combines three key indicators to detect falls:

1. **Sudden Vertical Drop** - Rapid downward movement
2. **Posture Change** - Transition from upright to horizontal
3. **Post-Fall Inactivity** - Person remains inactive after the drop

## Detection Rules

### Rule 1: Sudden Vertical Drop

**Logic**: A fall involves rapid downward movement.

**Detection Method**:
- Tracks person's vertical position (Y coordinate) over time
- Calculates vertical velocity (change in Y position per second)
- Detects if drop exceeds threshold within time window

**Parameters**:
- `VERTICAL_DROP_THRESHOLD`: 0.15 (15% of frame height)
- `DROP_TIME_WINDOW`: 1.0 seconds

**Algorithm**:
```
1. Track Y positions in 1-second sliding window
2. Calculate: drop_magnitude = (max_y - min_y) / frame_height
3. Calculate: vertical_velocity = drop_pixels / time_span
4. Detect if: drop_magnitude >= 0.15 AND velocity < 0 (downward)
```

**Example**:
- Person at Y=100 (top of frame)
- Person moves to Y=200 (lower in frame) within 0.5 seconds
- Frame height = 480 pixels
- Drop magnitude = (200-100)/480 = 0.21 (21%) → **Drop Detected**

### Rule 2: Posture Change

**Logic**: A fall results in person changing from upright to horizontal posture.

**Detection Method**:
- Calculates aspect ratio of person's bounding box (width/height)
- Upright person: height > width (ratio < 1.0)
- Horizontal person: width > height (ratio > 1.3)

**Parameters**:
- `POSTURE_CHANGE_RATIO`: 1.3 (width/height threshold)

**Algorithm**:
```
1. Calculate: aspect_ratio = bounding_box_width / bounding_box_height
2. Upright: aspect_ratio < 0.8
3. Horizontal: aspect_ratio >= 1.3
4. Detect change from upright to horizontal
```

**Example**:
- Upright person: width=100px, height=200px → ratio = 0.5
- After fall: width=200px, height=100px → ratio = 2.0
- Ratio change: 0.5 → 2.0 → **Posture Changed**

### Rule 3: Post-Fall Inactivity

**Logic**: After a fall, person remains inactive (doesn't get up).

**Detection Method**:
- Tracks inactivity duration after drop and posture change detected
- Confirms fall if inactivity persists beyond threshold

**Parameters**:
- `POST_FALL_INACTIVITY_THRESHOLD`: 5.0 seconds

**Algorithm**:
```
1. If drop AND posture change detected:
   - Start inactivity timer
2. Track movement after drop
3. If inactivity >= 5 seconds:
   - Confirm fall detection
```

**Example**:
- Drop detected at T=0s
- Posture changed at T=0.5s
- No movement detected until T=5.5s
- Inactivity duration = 5.0s → **Fall Confirmed**

## Combined Detection Logic

A fall is detected when **ALL THREE** rules are satisfied:

```
Fall Detected = Drop Detected AND Posture Changed AND Inactivity Confirmed
```

This multi-rule approach reduces false positives:
- **Drop alone** might be sitting down
- **Posture change alone** might be lying down intentionally
- **Combined with inactivity** = likely fall requiring attention

## State Machine

The fall detection uses a state machine:

```
Normal State
    ↓ (Drop + Posture Change detected)
Potential Fall State (waiting for inactivity confirmation)
    ↓ (Inactivity >= 5 seconds)
Fall Detected State
    ↓ (Cooldown period: 30 seconds)
Normal State (ready for next detection)
```

## Confidence Calculation

Confidence is calculated based on how many rules are satisfied:

```
confidence = (rules_satisfied) / 3.0

Where rules_satisfied = count of:
  - drop_detected
  - posture_changed
  - inactivity_detected
```

**Confidence Levels**:
- 1.0 (100%): All three rules satisfied → Fall confirmed
- 0.67 (67%): Two rules satisfied → Potential fall
- 0.33 (33%): One rule satisfied → Indicator detected
- 0.0 (0%): No indicators → Normal activity

## Configuration

Fall detection can be configured via instance variables:

```python
# Vertical drop detection
self.VERTICAL_DROP_THRESHOLD = 0.15  # 15% of frame height
self.DROP_TIME_WINDOW = 1.0  # 1 second window

# Posture change detection
self.POSTURE_CHANGE_RATIO = 1.3  # Width/Height ratio threshold

# Inactivity confirmation
self.POST_FALL_INACTIVITY_THRESHOLD = 5.0  # 5 seconds

# Cooldown period (prevents multiple detections)
self.FALL_COOLDOWN_PERIOD = 30.0  # 30 seconds
```

## Visual Indicators

When a fall is detected, the system displays:

1. **Red Bounding Box**: Person's bounding box turns red
2. **Alert Text**: "🚨 FALL DETECTED! 🚨" displayed on screen
3. **Confidence Score**: Shows detection confidence
4. **Red Border**: Flashing red border around entire frame
5. **Console Alert**: Detailed log message with detection details

## Use Cases

### Elderly Care Monitoring

1. **Immediate Alert**: Fall detected → Send notification to caregiver
2. **False Positive Reduction**: Multiple rules prevent false alarms
3. **Post-Fall Monitoring**: Track inactivity after fall detection

### Healthcare Facilities

1. **Patient Monitoring**: Monitor patients at risk of falls
2. **Incident Logging**: Record fall events with timestamps
3. **Response Coordination**: Alert medical staff immediately

## Limitations

### Current Limitations

1. **Placeholder Person Detection**:
   - Uses simulated person position
   - Actual detection requires MediaPipe/YOLO integration

2. **Simple Posture Detection**:
   - Based on bounding box aspect ratio
   - Cannot distinguish sitting vs. lying down
   - May miss subtle posture changes

3. **Environmental Factors**:
   - Camera movement can trigger false drops
   - Lighting changes may affect detection
   - Multiple persons not supported

### Future Improvements

1. **Pose-Based Detection**:
   - Use MediaPipe/YOLO for accurate person detection
   - Extract actual keypoints (head, shoulders, hips, knees)
   - Calculate angles and positions more accurately

2. **Machine Learning**:
   - Train models on fall/non-fall datasets
   - Improve accuracy and reduce false positives
   - Adaptive thresholds per individual

3. **Multi-Person Support**:
   - Track multiple persons separately
   - Individual fall detection per person
   - Handle occlusions and interactions

4. **Advanced Features**:
   - Detect fall direction (forward, backward, sideways)
   - Estimate fall severity
   - Predict fall risk based on movement patterns

## Testing

To test fall detection:

```bash
# Run camera node
python camera_nodes/camera_node.py

# Simulate fall:
# 1. Move person bounding box downward rapidly (simulated)
# 2. Change aspect ratio to horizontal (simulated)
# 3. Wait 5+ seconds without movement
# 4. Fall should be detected
```

## Code Location

- **Main Implementation**: `camera_nodes/camera_node.py`
- **Methods**:
  - `detect_vertical_drop()`: Line ~430
  - `detect_posture_change()`: Line ~480
  - `detect_fall_rule_based()`: Line ~540
  - Integration in `start_streaming()`: Line ~920

## Algorithm Flowchart

```
Start
  ↓
Capture Frame
  ↓
Detect Person
  ↓
[Person Detected?]
  ├─ No → Return "No Fall"
  └─ Yes → Continue
      ↓
Rule 1: Detect Vertical Drop
  ├─ Drop Detected? → Continue
  └─ No Drop → Return "No Fall"
      ↓
Rule 2: Detect Posture Change
  ├─ Posture Changed? → Continue
  └─ No Change → Return "No Fall"
      ↓
Rule 3: Track Inactivity
  ├─ Inactivity >= 5s? → FALL DETECTED
  └─ Still Active → "Potential Fall"
      ↓
Return Result
```

## References

- Fall Detection: Computer vision technique for safety monitoring
- Rule-Based Systems: Expert systems using if-then rules
- Activity Recognition: Pattern classification for human activities
