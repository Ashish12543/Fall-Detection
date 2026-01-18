# Alert Escalation System Documentation

## Overview

The Alert Escalation System provides intelligent alert escalation logic that automatically escalates alerts based on:
- **No Response**: Escalates if caregivers don't respond within timeout periods
- **Fall Severity**: Higher severity falls start at higher escalation levels
- **Repeated Missed Medicines**: Multiple missed doses trigger higher escalation levels
- **Time-Based Escalation**: Automatic escalation after configurable timeouts

## Escalation Levels

### Level 1: Primary Caregiver
- **Initial alert** sent to primary caregiver
- **Timeout**: 5 minutes (300 seconds)
- **Action**: If no response, escalates to Level 2

### Level 2: Secondary Caregiver/Backup
- **Escalated alert** sent to secondary caregivers
- **Timeout**: 10 minutes total (600 seconds from initial alert)
- **Action**: If no response, escalates to Level 3

### Level 3: Emergency Services
- **Critical alert** sent to all caregivers + emergency services
- **Maximum level** - no further escalation
- **Action**: Emergency services contacted (simulated)

## Escalation Logic

### Fall Detection Escalation

**Severity Calculation:**
- **Critical**: Confidence ≥ 0.9 AND all indicators (drop + posture + inactivity)
- **High**: Confidence ≥ 0.8
- **Medium**: Confidence ≥ 0.6
- **Low**: Confidence < 0.6

**Initial Level Assignment:**
- Critical/High severity → **Level 2** (starts escalated)
- Medium/Low severity → **Level 1** (normal escalation)

**Escalation Timeline:**
```
Level 1 → Level 2: After 5 minutes (if no response)
Level 2 → Level 3: After 10 minutes total (if no response)
```

### Missed Medicine Escalation

**Repeated Miss Detection:**
- **1 missed dose**: Level 1 (normal)
- **2 missed doses**: Level 2 (warning)
- **3+ missed doses**: Level 3 (critical)

**Initial Level Assignment:**
- 3+ recent misses → **Level 3** (critical)
- 2 recent misses → **Level 2** (warning)
- 1 missed dose → **Level 1** (normal)

**Escalation Timeline:**
```
Level 1 → Level 2: After 5 minutes (if no response)
Level 2 → Level 3: After 10 minutes total (if no response)
```

## Usage

### Basic Setup

```python
from notifications.alert_escalation import AlertEscalationSystem, AlertType
from notifications.phone_notification import SimulatedPhoneNotification

# Initialize phone notifications
phone_notifier = SimulatedPhoneNotification(enabled=True)

# Initialize escalation system
escalation = AlertEscalationSystem(phone_notifier)
```

### Creating Alerts

#### Fall Detection Alert

```python
fall_data = {
    "node_id": "camera_01",
    "location": "Room 101",
    "confidence": 0.92,
    "drop_detected": True,
    "posture_changed": True,
    "inactivity_detected": True
}

alert_id = escalation.create_alert(
    AlertType.FALL_DETECTION,
    fall_data,
    severity="high"  # "low", "medium", "high", "critical"
)
```

#### Missed Medicine Alert

```python
missed_medicine_data = {
    "medicine_name": "Blood pressure medication",
    "dosage": "1 tablet",
    "scheduled_time": "09:00"
}

alert_id = escalation.create_alert(
    AlertType.MISSED_MEDICINE,
    missed_medicine_data,
    severity="medium"
)
```

### Recording Responses

```python
# When caregiver responds to alert
escalation.record_response(alert_id)

# This stops escalation for this alert
```

### Monitoring Active Alerts

```python
# Get all active alerts
active_alerts = escalation.get_active_alerts()

for alert in active_alerts:
    print(f"Alert ID: {alert['alert_id']}")
    print(f"Current Level: {alert['current_level']}")
    print(f"Responded: {alert['responded']}")
```

## Integration

### Backend Server Integration

The escalation system is automatically integrated with the backend server:

```python
# Fall detection automatically uses escalation
if data.get('fall_detected', False):
    severity = determine_severity(data)
    alert_id = escalation_system.create_alert(
        AlertType.FALL_DETECTION,
        data,
        severity=severity
    )
```

### Medicine Scheduler Integration

The medicine scheduler uses escalation for missed doses:

```python
# Medicine scheduler creates escalation alerts
scheduler = MedicineScheduler(
    voice_alert_system=voice_alerts,
    phone_notifier=phone_notifier,
    escalation_system=escalation_system  # Pass escalation system
)
```

## Configuration

### Escalation Timeouts

```python
# Customize escalation timeouts
escalation.escalation_timeouts = {
    EscalationLevel.LEVEL_1_PRIMARY: 300,    # 5 minutes
    EscalationLevel.LEVEL_2_SECONDARY: 600,  # 10 minutes
    EscalationLevel.LEVEL_3_EMERGENCY: 900   # 15 minutes
}
```

### Severity Thresholds

```python
# Fall severity thresholds
escalation.HIGH_SEVERITY_THRESHOLD = 0.8
escalation.MEDIUM_SEVERITY_THRESHOLD = 0.6

# Missed medicine thresholds
escalation.MISSED_MEDICINE_WARNING_COUNT = 2
escalation.MISSED_MEDICINE_CRITICAL_COUNT = 3
```

## Alert Messages

### Level 1 Alert (Primary Caregiver)

```
⚠️ FALL DETECTION ALERT ⚠️

Location: Room 101
Camera: camera_01
Confidence: 92%
Time: 2025-01-01 12:00:00

Please respond immediately.
```

### Level 2 Alert (Secondary Caregiver)

```
⚠️ FALL DETECTION ESCALATED ALERT ⚠️

Location: Room 101
Camera: camera_01
Confidence: 92%
Time: 2025-01-01 12:00:00

Escalated: No response from primary caregiver.
Please respond immediately.
```

### Level 3 Alert (Emergency)

```
🚨 FALL DETECTION EMERGENCY ALERT 🚨

Location: Room 101
Camera: camera_01
Confidence: 92%
Time: 2025-01-01 12:00:00

URGENT: No response received. Emergency services may be contacted.
Please respond immediately.
```

## Response Tracking

### Response Time Calculation

```python
alert = escalation.get_alert_status(alert_id)
if alert and alert['responded']:
    response_time = alert['response_time'] - alert['created_at']
    print(f"Response time: {response_time:.1f} seconds")
```

### Response Rate Monitoring

```python
# Calculate response rate
total_alerts = len(escalation.alert_history)
responded_alerts = sum(1 for a in escalation.alert_history if a.get('responded'))
response_rate = responded_alerts / total_alerts if total_alerts > 0 else 0
print(f"Response rate: {response_rate:.1%}")
```

## Testing

Test the escalation system:

```bash
python test_alert_escalation.py
```

This demonstrates:
- Fall detection escalation
- Missed medicine escalation
- Time-based escalation
- Response tracking

## Code Location

- **Main Module**: `notifications/alert_escalation.py`
- **Class**: `AlertEscalationSystem`
- **Enums**: `AlertType`, `EscalationLevel`
- **Integration**: `backend/server.py`, `voice_alerts/medicine_scheduler.py`

## Future Enhancements

1. **Smart Escalation**: ML-based escalation prediction
2. **Response Prediction**: Predict caregiver response likelihood
3. **Adaptive Timeouts**: Adjust timeouts based on historical response times
4. **Multi-Channel Escalation**: SMS → Phone Call → Emergency Services
5. **Escalation Analytics**: Track escalation patterns and effectiveness
6. **Custom Escalation Rules**: User-defined escalation rules
7. **Geographic Escalation**: Escalate based on caregiver location
8. **Priority Queues**: Different escalation speeds for different alert types
