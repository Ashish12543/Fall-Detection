# Medicine Reminder Scheduler Documentation

## Overview

The Medicine Reminder Scheduler provides a comprehensive medicine management system with:
- **Scheduled Voice Alerts**: Automatic reminders at configured times
- **Confirmation Tracking**: Waits for user acknowledgment after taking medicine
- **Missed Dose Detection**: Automatically detects when doses are not confirmed
- **Caregiver Notifications**: Alerts caregivers when doses are missed
- **Multiple Medicine Support**: Manage multiple medicines with different schedules

## Features

### 1. Scheduled Reminders

- Add medicines with multiple daily times
- Automatic voice alerts at scheduled times
- Configurable dosage information
- Support for daily, weekly, or custom frequencies

### 2. Confirmation System

- Waits for user confirmation after reminder
- Configurable timeout period (default: 5 minutes)
- Tracks time taken to confirm
- Voice acknowledgment when confirmed

### 3. Missed Dose Detection

- Automatically detects missed doses (no confirmation within timeout)
- Tracks missed dose history
- Triggers caregiver notifications
- Logs missed dose details

### 4. Caregiver Notifications

- Sends alerts to caregivers when doses are missed
- Includes medicine name, dosage, and scheduled time
- Simulated phone notifications (SMS/Push)
- Multiple caregiver support

## Usage

### Basic Setup

```python
from voice_alerts.voice_alert_system import VoiceAlertSystem
from voice_alerts.medicine_scheduler import MedicineScheduler
from notifications.phone_notification import SimulatedPhoneNotification

# Initialize voice alerts
voice_alerts = VoiceAlertSystem(enabled=True)

# Initialize phone notifications (for caregiver alerts)
phone_notifier = SimulatedPhoneNotification(enabled=True)

# Initialize medicine scheduler
scheduler = MedicineScheduler(
    voice_alert_system=voice_alerts,
    confirmation_timeout=300,  # 5 minutes
    phone_notifier=phone_notifier  # For missed dose alerts
)
```

### Adding Medicines

```python
# Add medicine with multiple daily times
scheduler.add_medicine(
    medicine_name="Blood pressure medication",
    times=["09:00", "21:00"],  # Morning and evening
    dosage="1 tablet",
    frequency="daily"
)

# Add another medicine
scheduler.add_medicine(
    medicine_name="Pain relief",
    times=["14:00"],
    dosage="2 capsules",
    frequency="daily"
)
```

### Confirming Medicine Taken

```python
# Method 1: Confirm by reminder ID
reminder_id = "blood_pressure_medication_1234567890"
scheduler.confirm_medicine_taken(reminder_id)

# Method 2: Simulate confirmation by medicine name (for testing)
scheduler.simulate_confirmation("Blood pressure medication")
```

### Checking Status

```python
# Get active reminders waiting for confirmation
active = scheduler.get_active_reminders()
for reminder in active:
    print(f"{reminder['medicine_name']} - Waiting for confirmation")

# Get missed doses
missed = scheduler.get_missed_doses()
for dose in missed:
    print(f"Missed: {dose['medicine_name']} at {dose['scheduled_time']}")

# Get all scheduled medicines
medicines = scheduler.get_all_medicines()
```

## Workflow

### Normal Flow

```
1. Scheduled Time Reached
   ↓
2. Voice Alert: "It's time to take [Medicine]. [Dosage]."
   ↓
3. Wait for Confirmation (5 minutes timeout)
   ↓
4. User Confirms → Voice: "Thank you. [Medicine] confirmed."
   ↓
5. Reminder Completed ✓
```

### Missed Dose Flow

```
1. Scheduled Time Reached
   ↓
2. Voice Alert: "It's time to take [Medicine]. [Dosage]."
   ↓
3. Wait for Confirmation (5 minutes timeout)
   ↓
4. Timeout Expired (No Confirmation)
   ↓
5. Mark as Missed Dose
   ↓
6. Send Caregiver Notification (SIMULATED)
   ↓
7. Log Missed Dose
```

## Configuration

### Confirmation Timeout

```python
# Set timeout to 5 minutes (300 seconds)
scheduler = MedicineScheduler(
    voice_alert_system=voice_alerts,
    confirmation_timeout=300
)

# Set timeout to 10 minutes (600 seconds)
scheduler = MedicineScheduler(
    voice_alert_system=voice_alerts,
    confirmation_timeout=600
)
```

### Medicine Management

```python
# Remove medicine
scheduler.remove_medicine(reminder_id)

# Get reminder ID from medicine name
medicines = scheduler.get_all_medicines()
for med in medicines:
    if med['medicine_name'] == "Blood pressure medication":
        reminder_id = med['reminder_id']
        scheduler.remove_medicine(reminder_id)
```

## Integration with Camera Node

The medicine scheduler can be integrated with the camera node:

```python
from camera_nodes.camera_node import CameraNode
from voice_alerts.medicine_scheduler import MedicineScheduler
from notifications.phone_notification import SimulatedPhoneNotification

# Create camera node
camera = CameraNode(enable_voice_alerts=True)

# Initialize medicine scheduler
phone_notifier = SimulatedPhoneNotification(enabled=True)
scheduler = MedicineScheduler(
    voice_alert_system=camera.voice_alerts,
    phone_notifier=phone_notifier
)

# Add medicines
scheduler.add_medicine("Morning medication", ["09:00"], "1 tablet")
scheduler.add_medicine("Evening medication", ["21:00"], "1 tablet")

# Scheduler runs automatically in background
```

## Confirmation Methods

### Simulated Confirmation (For Testing)

```python
# Simulate confirmation by medicine name
scheduler.simulate_confirmation("Blood pressure medication")
```

### Production Implementation

In production, confirmation could be triggered by:

1. **Voice Command**: "I took my medicine" (requires speech recognition)
2. **Button Press**: Physical button on device
3. **Mobile App**: Confirmation via smartphone app
4. **Motion Detection**: Detect medicine-taking activity

Example voice command integration:
```python
# Pseudo-code for voice command integration
def on_voice_command(command):
    if "took my medicine" in command.lower():
        # Find active reminder and confirm
        active = scheduler.get_active_reminders()
        if active:
            scheduler.confirm_medicine_taken(active[0]['reminder_id'])
```

## Caregiver Notifications

When a dose is missed, caregivers receive notifications:

**SMS Format**:
```
⚠️ MISSED DOSE ALERT ⚠️

Medicine: Blood pressure medication
Dosage: 1 tablet
Scheduled Time: 09:00
Status: Not confirmed

Please check on the resident immediately.
```

## Status Tracking

### Reminder Statuses

- **PENDING**: Scheduled but not yet time
- **ALERTED**: Alert sent, waiting for confirmation
- **CONFIRMED**: User confirmed taking medicine
- **MISSED**: Timeout expired without confirmation
- **SKIPPED**: User explicitly skipped

### Monitoring

```python
# Check active reminders
active = scheduler.get_active_reminders()
print(f"Active reminders: {len(active)}")

# Check missed doses today
missed = scheduler.get_missed_doses()
today_missed = [d for d in missed if d['missed_at'].startswith(today)]
print(f"Missed doses today: {len(today_missed)}")
```

## Testing

Test the medicine scheduler:

```bash
python test_medicine_scheduler.py
```

This will:
1. Initialize scheduler
2. Add test medicines
3. Show scheduled medicines
4. Monitor for reminders
5. Demonstrate confirmation and missed dose detection

## Code Location

- **Main Module**: `voice_alerts/medicine_scheduler.py`
- **Class**: `MedicineScheduler`
- **Status Enum**: `ReminderStatus`
- **Integration**: Works with `VoiceAlertSystem` and `SimulatedPhoneNotification`

## Future Enhancements

1. **Voice Recognition**: Automatic confirmation via voice commands
2. **Mobile App Integration**: Confirmation via smartphone
3. **Medicine Inventory**: Track medicine supply
4. **Dosage History**: Log all confirmed doses
5. **Analytics**: Medicine adherence reports
6. **Prescription Management**: Link to doctor prescriptions
7. **Refill Reminders**: Alert when medicine is running low
