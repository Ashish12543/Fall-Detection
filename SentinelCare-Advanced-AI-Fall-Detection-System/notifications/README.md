# Notifications Module

This module handles sending notifications to caregivers and emergency contacts.

## Supported Channels

- **Email** - Via SMTP (Gmail, Outlook, etc.)
- **SMS** - Via Twilio API
- **Push Notifications** - Via Firebase Cloud Messaging

## Usage Example

```python
from notifications.notification_service import NotificationService, EmailNotification

# Initialize service
service = NotificationService()

# Add email channel
email = EmailNotification(
    smtp_server="smtp.gmail.com",
    smtp_port=587,
    username="your_email@gmail.com",
    password="your_password"
)
service.add_channel(email)

# Send fall alert
detection = {
    "node_id": "camera_01",
    "location": "Room 101",
    "fall_detected": True
}
recipients = ["caregiver@example.com"]
service.send_fall_alert(detection, recipients)
```

## Configuration

Set environment variables or update `config.py`:

- `SMTP_SERVER` - Email server address
- `SMTP_USERNAME` - Email username
- `SMTP_PASSWORD` - Email password
- `TWILIO_ACCOUNT_SID` - Twilio account SID
- `TWILIO_AUTH_TOKEN` - Twilio auth token
- `FCM_API_KEY` - Firebase API key
