# Phone Notification Module (SIMULATED)

## ⚠️ Important Notice

This module **SIMULATES** phone notifications for demonstration purposes.  
**NO ACTUAL PHONE NOTIFICATIONS ARE SENT.**

This is designed for:
- Final year project demonstrations
- Testing and development
- System integration testing
- Educational purposes

## Overview

The phone notification module simulates sending alerts to caregivers' phones when critical events occur in the Smart Elderly Care System.

### Features

- **SMS Simulation**: Simulates sending SMS messages to caregivers
- **Push Notification Simulation**: Simulates push notifications to mobile devices
- **Fall Detection Alerts**: Automatically triggered when falls are detected
- **Activity Alerts**: Triggered for extended inactivity (Sleeping - C1)
- **Notification History**: Tracks all simulated notifications
- **Caregiver Management**: Add/remove caregiver phone numbers

## Usage

### Basic Usage

```python
from notifications.phone_notification import SimulatedPhoneNotification

# Initialize notification service
phone_notifier = SimulatedPhoneNotification(enabled=True)

# Send fall alert
fall_event = {
    "node_id": "camera_01",
    "location": "Room 101",
    "confidence": 0.85,
    "server_timestamp": "2025-01-01T12:00:00"
}
phone_notifier.send_fall_alert(fall_event)
```

### Integration with Backend Server

The phone notification system is automatically integrated with the backend server:

```python
# Backend server automatically sends notifications when:
# 1. Fall detection event received
# 2. Extended inactivity detected (C1 - Sleeping)
```

## Alert Types

### Fall Detection Alert

**Trigger**: When backend receives fall detection event

**Message Format**:
```
🚨 FALL DETECTED 🚨

Location: Room 101
Camera: camera_01
Time: 2025-01-01 12:00:00
Confidence: 85%

Please check on the resident immediately.
Reply 'OK' to acknowledge.
```

**Recipients**: All registered caregivers

### Activity Alert

**Trigger**: When extended inactivity detected (C1 - Sleeping)

**Message Format**:
```
⚠️ Activity Alert

Location: Room 101
Status: Sleeping (Extended inactivity detected)
Please check on the resident.
```

## Caregiver Management

### Add Caregiver

```python
phone_notifier.add_caregiver_phone("+1-555-9999")
```

### Remove Caregiver

```python
phone_notifier.remove_caregiver_phone("+1-555-9999")
```

### List Caregivers

```python
caregivers = phone_notifier.list_caregivers()
for phone in caregivers:
    print(phone)
```

## Notification History

View notification history:

```python
# Get all notifications
history = phone_notifier.get_notification_history()

# Get last 10 notifications
recent = phone_notifier.get_notification_history(limit=10)
```

## Console Output

When notifications are sent, the console displays:

```
================================================================================
📱 SIMULATED SMS NOTIFICATION
================================================================================
To:      +1-555-0100
Time:    2025-01-01 12:00:00
Message: 🚨 FALL DETECTED 🚨
         Location: Room 101
         ...
================================================================================
⚠️  NOTE: This is a SIMULATION - No actual SMS was sent
================================================================================
```

## Production Implementation

To implement real phone notifications, replace the simulation methods with actual API calls:

### SMS (Twilio Example)

```python
from twilio.rest import Client

def send_sms_real(phone_number, message):
    client = Client(account_sid, auth_token)
    message = client.messages.create(
        body=message,
        from_=twilio_number,
        to=phone_number
    )
    return message.sid is not None
```

### Push Notifications (Firebase Example)

```python
from firebase_admin import messaging

def send_push_real(device_token, title, body):
    message = messaging.Message(
        notification=messaging.Notification(
            title=title,
            body=body
        ),
        token=device_token
    )
    response = messaging.send(message)
    return response is not None
```

## Testing

Test the phone notification system:

```bash
python test_phone_notifications.py
```

Or test with backend server:

```bash
# Terminal 1: Start backend server
python backend/server.py

# Terminal 2: Send test event
python backend/event_sender.py
```

## Configuration

### Default Caregivers

Default caregiver phone numbers (simulated):
- `+1-555-0100` - Primary caregiver
- `+1-555-0101` - Secondary caregiver
- `+1-555-0102` - Emergency contact

### Enable/Disable

```python
# Disable notifications
phone_notifier.set_enabled(False)

# Enable notifications
phone_notifier.set_enabled(True)
```

## Integration Points

### Backend Server Integration

The backend server automatically triggers phone notifications when:

1. **Fall Detection Event Received**:
   ```python
   if data.get('fall_detected', False):
       phone_notifier.send_fall_alert(data)
   ```

2. **Extended Inactivity Detected**:
   ```python
   if data.get('activity_class') == 'C1':
       phone_notifier.send_activity_alert(data)
   ```

## Limitations

### Current Limitations

1. **Simulation Only**: No actual phone notifications sent
2. **No Delivery Confirmation**: Cannot verify delivery status
3. **No Retry Logic**: Does not retry failed sends (simulation always succeeds)
4. **No Rate Limiting**: Does not enforce SMS rate limits

### Future Enhancements

1. **Real SMS Integration**: Twilio API integration
2. **Push Notifications**: Firebase Cloud Messaging
3. **Delivery Tracking**: Track notification delivery status
4. **Retry Logic**: Retry failed notifications
5. **Rate Limiting**: Enforce API rate limits
6. **Multi-Channel**: Support multiple notification channels
7. **Priority Levels**: Different urgency levels
8. **Acknowledgment**: Track caregiver acknowledgments

## Code Location

- **Main Module**: `notifications/phone_notification.py`
- **Class**: `SimulatedPhoneNotification`
- **Backend Integration**: `backend/server.py` (lines ~70-77, ~265-280)

## Example Output

When a fall is detected:

```
================================================================================
📱 SENDING FALL ALERT TO CAREGIVERS
================================================================================
Recipients: 3 caregiver(s)
Location: Room 101
Node: camera_01
================================================================================

================================================================================
📱 SIMULATED SMS NOTIFICATION
================================================================================
To:      +1-555-0100
Time:    2025-01-01 12:00:00
Message: 🚨 FALL DETECTED 🚨
         Location: Room 101
         Camera: camera_01
         Time: 2025-01-01 12:00:00
         Confidence: 85%
         Please check on the resident immediately.
================================================================================
⚠️  NOTE: This is a SIMULATION - No actual SMS was sent
================================================================================
```

## Notes

- All notifications are clearly marked as **SIMULATED**
- Console output includes warnings that no actual notifications are sent
- Suitable for demonstrations and testing
- Easy to replace with real implementations when ready
