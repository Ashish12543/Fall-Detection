# Rule-Based Activity Recognition Documentation

## Overview

The camera node includes a rule-based activity recognition system that classifies human activity into three categories based on movement detection and inactivity duration:

- **C1 - Sleeping**: Extended inactivity (≥ 5 minutes)
- **C2 - Idle**: Moderate inactivity (30 seconds to 5 minutes)
- **C3 - Active**: Recent movement detected (< 30 seconds of inactivity)

## Classification Logic

### Movement Detection

The system uses **frame differencing** to detect movement:

1. **Frame Conversion**: Converts consecutive frames to grayscale for efficient processing
2. **Difference Calculation**: Computes absolute difference between current and previous frame
3. **Movement Magnitude**: Calculates mean pixel difference as movement indicator
4. **Threshold Comparison**: Compares magnitude against threshold (default: 30.0)

```python
movement_magnitude = mean(|current_frame - previous_frame|)
movement_detected = movement_magnitude > threshold
```

### Activity Classification Rules

The classification follows a state machine with three states:

#### State Transition Rules

1. **Movement Detected**:
   - Reset inactivity timer
   - Classify as **C3 (Active)**
   - Logic: Person is actively moving

2. **No Movement - Check Duration**:
   - Continue tracking inactivity duration
   - Classify based on thresholds:
     - **< 30 seconds**: C3 (Active) - Recent movement, still active
     - **30 seconds to 5 minutes**: C2 (Idle) - Resting or stationary
     - **≥ 5 minutes**: C1 (Sleeping) - Extended inactivity

3. **Hysteresis**:
   - Prevents rapid state switching
   - Requires significant movement to transition from C1 to C3
   - Smooth transitions between states

### Thresholds

| Threshold | Duration | Classification | Description |
|-----------|----------|----------------|-------------|
| Active | < 30 seconds | C3 | Person is actively moving |
| Idle | 30s - 5min | C2 | Person is resting/stationary |
| Sleeping | ≥ 5 minutes | C1 | Extended inactivity period |

## Implementation Details

### Key Methods

#### `calculate_movement(current_frame, previous_frame)`

Calculates movement magnitude between two frames using frame differencing.

**Algorithm**:
1. Convert frames to grayscale
2. Calculate absolute difference
3. Compute mean difference value

**Returns**: Movement magnitude (float)

#### `classify_activity(movement_detected, current_time)`

Classifies activity based on movement detection and inactivity duration.

**Logic Flow**:
```
IF movement_detected:
    Reset inactivity timer
    Return C3 (Active)
ELSE:
    Calculate inactivity_duration
    IF inactivity_duration >= SLEEPING_THRESHOLD:
        Return C1 (Sleeping)
    ELIF inactivity_duration >= IDLE_THRESHOLD:
        Return C2 (Idle)
    ELSE:
        Return C3 (Active)  # Still within active window
```

**Returns**: Dictionary with:
- `activity_class`: "C1", "C2", or "C3"
- `activity_name`: "Sleeping", "Idle", or "Active"
- `inactivity_duration`: Seconds of inactivity
- `movement_detected`: Boolean

### Configuration

Activity recognition can be configured via instance variables:

```python
# Movement detection threshold
self.movement_threshold = 30.0  # Adjust sensitivity

# Activity classification thresholds (seconds)
self.SLEEPING_THRESHOLD = 300.0   # 5 minutes
self.IDLE_THRESHOLD = 30.0        # 30 seconds
```

### State Variables

The system maintains the following state:

- `previous_frame`: Previous frame for movement comparison
- `last_movement_time`: Timestamp of last detected movement
- `inactivity_start_time`: When current inactivity period began
- `current_activity`: Current activity class ("C1", "C2", or "C3")

## Visual Display

The activity classification is displayed on the video feed:

- **Activity Class**: Shows "C1", "C2", or "C3" with activity name
- **Color Coding**:
  - C1 (Sleeping): Red
  - C2 (Idle): Orange/Yellow
  - C3 (Active): Green
- **Inactivity Duration**: Shows time since last movement

## Use Cases

### Elderly Care Monitoring

1. **C1 (Sleeping)**: 
   - Monitor extended rest periods
   - Alert if sleeping duration exceeds normal patterns
   - Check for potential health issues

2. **C2 (Idle)**:
   - Normal resting state
   - Person is present but not moving
   - Typical for reading, watching TV, etc.

3. **C3 (Active)**:
   - Person is moving normally
   - Walking, standing, gesturing
   - Normal daily activities

### Integration with Fall Detection

Activity recognition complements fall detection:

- **Active → Idle transition**: Normal activity change
- **Active → Sleeping rapid transition**: Potential fall indicator
- **Extended Sleeping**: May require caregiver check

## Limitations and Future Improvements

### Current Limitations

1. **Frame Differencing**: 
   - Sensitive to camera movement
   - May detect environmental changes (lighting, shadows)
   - Not person-specific

2. **Simple Thresholds**:
   - Fixed thresholds may not suit all scenarios
   - No adaptation to individual patterns

3. **No Pose Information**:
   - Cannot distinguish between sitting and lying down
   - Cannot detect subtle movements

### Future Enhancements

1. **Pose-Based Detection**:
   - Use MediaPipe/YOLO to detect person pose
   - Classify based on body position (standing, sitting, lying)
   - More accurate activity recognition

2. **Machine Learning**:
   - Train models on activity patterns
   - Adaptive thresholds per individual
   - Pattern recognition for normal vs. abnormal inactivity

3. **Multi-Person Support**:
   - Track multiple persons separately
   - Individual activity classification
   - Group activity analysis

4. **Environmental Filtering**:
   - Filter out camera movement
   - Ignore lighting changes
   - Focus on person-specific movement

## Testing

To test activity recognition:

```bash
# Run camera node
python camera_nodes/camera_node.py

# Observe activity classification:
# - Move around → Should show C3 (Active)
# - Sit still for 30+ seconds → Should transition to C2 (Idle)
# - Remain inactive for 5+ minutes → Should transition to C1 (Sleeping)
```

## Code Location

- **Main Implementation**: `camera_nodes/camera_node.py`
- **Methods**:
  - `calculate_movement()`: Line ~253
  - `classify_activity()`: Line ~290
  - Integration in `start_streaming()`: Line ~686

## References

- Frame Differencing: Computer Vision technique for motion detection
- Activity Recognition: Pattern classification based on temporal features
- State Machine: Finite state automaton for activity modeling
