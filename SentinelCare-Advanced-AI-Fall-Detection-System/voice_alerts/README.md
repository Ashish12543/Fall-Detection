# Voice Alert System Documentation

## Overview

The Voice Alert System provides text-to-speech functionality for the Smart Elderly Care System. It enables the system to speak alerts, reminders, and notifications using the laptop's speakers.

## Features

- **Fall Detection Alerts**: Speaks "Are you okay?" when a fall is detected
- **Medicine Reminders**: Automated reminders at scheduled times
- **System Notifications**: Voice alerts for system events
- **Configurable Settings**: Adjustable speech rate, volume, and voice selection
- **Thread-Safe**: Non-blocking speech synthesis using background threads
- **Cross-Platform**: Works on Windows, macOS, and Linux

## Installation

Install the required dependency:

```bash
pip install pyttsx3
```

## Usage

### Basic Usage

```python
from voice_alerts.voice_alert_system import VoiceAlertSystem

# Initialize voice alert system
voice_system = VoiceAlertSystem(enabled=True, rate=150, volume=0.9)

# Speak a message
voice_system.speak("Hello, this is a test message")

# Fall detection alert
voice_system.alert_fall_detected()  # Speaks "Are you okay?"
```

### Medicine Reminders

```python
# Add medicine reminders
voice_system.add_medicine_reminder(
    medicine_name="Blood pressure medication",
    reminder_time="09:00",  # 9:00 AM
    frequency="daily",
    dosage="1 tablet"
)

voice_system.add_medicine_reminder(
    medicine_name="Pain relief",
    reminder_time="14:30",  # 2:30 PM
    frequency="daily",
    dosage="2 capsules"
)

# Start checking reminders (runs in background)
voice_system.start_reminder_checking()

# List all reminders
reminders = voice_system.list_reminders()
for reminder in reminders:
    print(f"{reminder['medicine_name']} at {reminder['reminder_time']}")

# Remove a reminder
voice_system.remove_reminder("Blood pressure medication")
```

### Configuration

```python
# Adjust speech rate (words per minute)
voice_system.set_rate(150)  # Default: 150 WPM

# Adjust volume (0.0 to 1.0)
voice_system.set_volume(0.9)  # Default: 0.9 (90%)

# Enable/disable voice alerts
voice_system.set_enabled(True)  # Enable
voice_system.set_enabled(False)  # Disable
```

## Integration with Camera Node

The voice alert system is automatically integrated with the camera node:

```python
from camera_nodes.camera_node import CameraNode

# Create camera node with voice alerts enabled
camera = CameraNode(
    camera_id=0,
    node_id="camera_01",
    enable_voice_alerts=True  # Enable voice alerts
)

# Voice alerts will automatically trigger on fall detection
camera.start_streaming()

# Add medicine reminders via camera node
if camera.voice_alerts:
    camera.voice_alerts.add_medicine_reminder(
        "Morning medication",
        "08:00",
        "daily",
        "1 tablet"
    )
```

## Alert Types

### Fall Detection Alert

**Trigger**: When fall is detected by the rule-based fall detection system

**Message**: "Are you okay? A fall has been detected. Please respond if you need help."

**Cooldown**: 60 seconds (prevents repeated alerts for same fall)

### Potential Fall Alert

**Trigger**: When drop or posture change is detected (before confirmation)

**Message**: "Please be careful. Unusual movement detected."

### Medicine Reminder

**Trigger**: At scheduled reminder times

**Message**: "Medicine reminder. It's time to take [medicine_name]. [dosage]."

**Frequency**: Checks every minute, reminds once per day per medicine

## Platform Support

### Windows
- Uses SAPI5 TTS engine
- Multiple voices available (e.g., "Zira", "David")
- High-quality speech synthesis

### macOS
- Uses NSSpeechSynthesizer
- Multiple voices available (e.g., "Samantha", "Alex")
- Natural-sounding speech

### Linux
- Uses espeak TTS engine
- May require installation: `sudo apt-get install espeak`
- Multiple languages supported

## Thread Safety

The voice alert system uses background threads to prevent blocking:

- **Message Queue**: Messages are queued and processed asynchronously
- **Reminder Thread**: Medicine reminders checked in separate thread
- **Non-Blocking**: Main application continues running while speaking

## Error Handling

The system gracefully handles errors:

- **TTS Engine Failure**: Disables voice alerts, continues operation
- **Missing Dependencies**: Warns user, falls back to console output
- **Thread Errors**: Logs errors, continues processing

## Limitations

1. **Offline Only**: Requires system TTS engine (no cloud services)
2. **Voice Quality**: Depends on system-installed voices
3. **Language Support**: Limited to languages supported by TTS engine
4. **No Interruption**: Cannot interrupt ongoing speech (queued instead)

## Future Enhancements

1. **Cloud TTS**: Integration with Google Cloud TTS or Amazon Polly
2. **Custom Voices**: Support for custom voice models
3. **Multiple Languages**: Multi-language support
4. **Voice Commands**: Speech recognition for user interaction
5. **Emotional Tone**: Adjust tone based on alert type

## Testing

Test the voice alert system:

```bash
python voice_alerts/voice_alert_system.py
```

This will:
1. Test basic voice output
2. Test fall detection alert
3. Add sample medicine reminders
4. Demonstrate reminder checking

## Code Location

- **Main Module**: `voice_alerts/voice_alert_system.py`
- **Class**: `VoiceAlertSystem`
- **Integration**: `camera_nodes/camera_node.py` (lines ~85-95, ~950-960)
