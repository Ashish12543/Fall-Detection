"""
Notification Service

Handles sending notifications via multiple channels:
- SMS (via Twilio or similar)
- Email (via SMTP)
- Push notifications (via Firebase Cloud Messaging)
"""

from typing import Dict, List, Optional
from abc import ABC, abstractmethod
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart


class NotificationChannel(ABC):
    """
    Abstract base class for notification channels.
    Each channel (SMS, Email, Push) should implement this interface.
    """
    
    @abstractmethod
    def send(self, recipient: str, message: str, subject: Optional[str] = None) -> bool:
        """
        Send a notification.
        
        Args:
            recipient: Recipient address/phone number
            message: Notification message content
            subject: Optional subject/title
            
        Returns:
            True if sent successfully, False otherwise
        """
        pass


class EmailNotification(NotificationChannel):
    """
    Email notification channel using SMTP.
    """
    
    def __init__(self, smtp_server: str, smtp_port: int, 
                 username: str, password: str):
        """
        Initialize email notification service.
        
        Args:
            smtp_server: SMTP server address
            smtp_port: SMTP server port
            username: SMTP username/email
            password: SMTP password
        """
        self.smtp_server = smtp_server
        self.smtp_port = smtp_port
        self.username = username
        self.password = password
    
    def send(self, recipient: str, message: str, subject: Optional[str] = None) -> bool:
        """
        Send an email notification.
        
        Args:
            recipient: Recipient email address
            message: Email body content
            subject: Email subject line
            
        Returns:
            True if sent successfully, False otherwise
        """
        try:
            # Create message
            msg = MIMEMultipart()
            msg['From'] = self.username
            msg['To'] = recipient
            msg['Subject'] = subject or "Smart Elderly Care System Alert"
            
            # Add body
            msg.attach(MIMEText(message, 'plain'))
            
            # Send email
            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.starttls()
            server.login(self.username, self.password)
            server.send_message(msg)
            server.quit()
            
            print(f"Email sent successfully to {recipient}")
            return True
            
        except Exception as e:
            print(f"Failed to send email to {recipient}: {e}")
            return False


class SMSNotification(NotificationChannel):
    """
    SMS notification channel (placeholder for Twilio or similar service).
    """
    
    def __init__(self, api_key: str, api_secret: str, from_number: str):
        """
        Initialize SMS notification service.
        
        Args:
            api_key: API key for SMS service (e.g., Twilio Account SID)
            api_secret: API secret (e.g., Twilio Auth Token)
            from_number: Sender phone number
        """
        self.api_key = api_key
        self.api_secret = api_secret
        self.from_number = from_number
    
    def send(self, recipient: str, message: str, subject: Optional[str] = None) -> bool:
        """
        Send an SMS notification.
        
        Args:
            recipient: Recipient phone number
            message: SMS message content
            subject: Ignored for SMS
            
        Returns:
            True if sent successfully, False otherwise
        """
        try:
            # TODO: Implement actual SMS sending using Twilio or similar
            # Example with Twilio:
            # from twilio.rest import Client
            # client = Client(self.api_key, self.api_secret)
            # message = client.messages.create(
            #     body=message,
            #     from_=self.from_number,
            #     to=recipient
            # )
            
            print(f"[SMS] Would send to {recipient}: {message}")
            return True
            
        except Exception as e:
            print(f"Failed to send SMS to {recipient}: {e}")
            return False


class PushNotification(NotificationChannel):
    """
    Push notification channel (Firebase Cloud Messaging or similar).
    """
    
    def __init__(self, api_key: str, project_id: str):
        """
        Initialize push notification service.
        
        Args:
            api_key: Firebase API key or similar
            project_id: Firebase project ID
        """
        self.api_key = api_key
        self.project_id = project_id
    
    def send(self, recipient: str, message: str, subject: Optional[str] = None) -> bool:
        """
        Send a push notification.
        
        Args:
            recipient: Device token or user ID
            message: Notification message content
            subject: Notification title
            
        Returns:
            True if sent successfully, False otherwise
        """
        try:
            # TODO: Implement actual push notification using FCM
            # Example with Firebase:
            # from firebase_admin import messaging
            # message = messaging.Message(
            #     notification=messaging.Notification(
            #         title=subject or "Alert",
            #         body=message
            #     ),
            #     token=recipient
            # )
            # messaging.send(message)
            
            print(f"[Push] Would send to {recipient}: {subject} - {message}")
            return True
            
        except Exception as e:
            print(f"Failed to send push notification to {recipient}: {e}")
            return False


class NotificationService:
    """
    Main notification service that coordinates multiple channels.
    """
    
    def __init__(self):
        """Initialize notification service with available channels."""
        self.channels: List[NotificationChannel] = []
    
    def add_channel(self, channel: NotificationChannel):
        """
        Add a notification channel.
        
        Args:
            channel: Notification channel instance
        """
        self.channels.append(channel)
    
    def send_fall_alert(self, detection_data: Dict, recipients: List[str]):
        """
        Send fall detection alert to all recipients via all channels.
        
        Args:
            detection_data: Dictionary containing detection event data
            recipients: List of recipient addresses/phone numbers
        """
        # Format alert message
        node_id = detection_data.get('node_id', 'Unknown')
        location = detection_data.get('location', 'Unknown location')
        timestamp = detection_data.get('server_timestamp', 'Unknown time')
        
        subject = "🚨 Fall Detection Alert"
        message = f"""
ALERT: Fall Detected!

Location: {location}
Camera Node: {node_id}
Time: {timestamp}

Please check on the resident immediately.
        """.strip()
        
        # Send via all channels to all recipients
        for recipient in recipients:
            for channel in self.channels:
                channel.send(recipient, message, subject)
    
    def send_notification(self, recipients: List[str], message: str, 
                         subject: Optional[str] = None):
        """
        Send a general notification.
        
        Args:
            recipients: List of recipient addresses
            message: Notification message
            subject: Optional subject/title
        """
        for recipient in recipients:
            for channel in self.channels:
                channel.send(recipient, message, subject)


if __name__ == "__main__":
    # Example usage
    notification_service = NotificationService()
    
    # Add email channel (configure with actual credentials)
    # email = EmailNotification(
    #     smtp_server="smtp.gmail.com",
    #     smtp_port=587,
    #     username="your_email@gmail.com",
    #     password="your_password"
    # )
    # notification_service.add_channel(email)
    
    # Add SMS channel (configure with actual credentials)
    # sms = SMSNotification(
    #     api_key="your_twilio_sid",
    #     api_secret="your_twilio_token",
    #     from_number="+1234567890"
    # )
    # notification_service.add_channel(sms)
    
    # Example detection data
    detection = {
        "node_id": "camera_01",
        "location": "Room 101",
        "server_timestamp": "2025-01-01T12:00:00",
        "fall_detected": True
    }
    
    recipients = ["caregiver@example.com", "+1234567890"]
    
    # Send alert
    # notification_service.send_fall_alert(detection, recipients)
    print("Notification service initialized")
