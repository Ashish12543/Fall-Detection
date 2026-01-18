"""
Phone Notification Module (SIMULATED)

⚠️ DEMO/SIMULATION MODULE ⚠️

This module SIMULATES sending phone notifications (SMS/Push) to caregivers.
It does NOT actually send real phone notifications.

For production use, integrate with:
- Twilio API (for SMS)
- Firebase Cloud Messaging (for push notifications)
- Apple Push Notification Service (APNS)
- Google Cloud Messaging (GCM)

Author: [Your Name]
Date: [Current Date]
Project: Smart Elderly Care System - Final Year Project
"""

import time
from typing import List, Dict, Optional
from datetime import datetime
import json


class SimulatedPhoneNotification:
    """
    SIMULATED Phone Notification Service
    
    ⚠️ THIS IS A DEMONSTRATION MODULE ⚠️
    This class simulates sending phone notifications without actually
    sending them. It prints notification details to console and logs
    them for demonstration purposes.
    
    In a real implementation, this would integrate with:
    - Twilio API for SMS notifications
    - Firebase Cloud Messaging for push notifications
    - Apple Push Notification Service (APNS)
    - Google Cloud Messaging (GCM)
    """
    
    def __init__(self, enabled: bool = True):
        """
        Initialize the simulated phone notification service.
        
        Args:
            enabled (bool): Enable/disable notifications (default: True)
        """
        self.enabled = enabled
        self.notification_history: List[Dict] = []
        self.max_history = 100  # Keep last 100 notifications
        
        # Simulated caregiver phone numbers
        # In production, these would be stored in a database
        self.caregiver_phones: List[str] = [
            "+1-555-0100",  # Primary caregiver
            "+1-555-0101",  # Secondary caregiver
            "+1-555-0102"  # Emergency contact
        ]
        
        print("[Phone Notifications] ⚠️  SIMULATED MODE - No actual phone notifications will be sent")
        print("[Phone Notifications] This is for demonstration purposes only")
    
    def send_sms_simulation(self, phone_number: str, message: str, 
                           event_data: Optional[Dict] = None) -> bool:
        """
        SIMULATE sending an SMS notification.
        
        ⚠️ SIMULATION ONLY - Does not send real SMS ⚠️
        
        This method simulates sending an SMS by:
        1. Formatting the message
        2. Printing to console (simulating delivery)
        3. Logging to notification history
        4. Simulating delivery delay
        
        Args:
            phone_number (str): Recipient phone number
            message (str): Message content to send
            event_data (dict, optional): Associated event data
        
        Returns:
            bool: True if simulation successful (always True in simulation)
        
        Real Implementation Example (Twilio):
            from twilio.rest import Client
            client = Client(account_sid, auth_token)
            message = client.messages.create(
                body=message,
                from_=twilio_number,
                to=phone_number
            )
            return message.sid is not None
        """
        if not self.enabled:
            print(f"[Phone Notifications] (Disabled) Would send SMS to {phone_number}")
            return False
        
        # Simulate SMS formatting
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Print simulated SMS notification
        print("\n" + "=" * 80)
        print("📱 SIMULATED SMS NOTIFICATION")
        print("=" * 80)
        print(f"To:      {phone_number}")
        print(f"Time:    {timestamp}")
        print(f"Message: {message}")
        if event_data:
            print(f"Event:   {event_data.get('event_type', 'Unknown')}")
            if event_data.get('location'):
                print(f"Location: {event_data.get('location')}")
        print("=" * 80)
        print("⚠️  NOTE: This is a SIMULATION - No actual SMS was sent")
        print("=" * 80 + "\n")
        
        # Simulate delivery delay (SMS typically takes 1-3 seconds)
        time.sleep(0.5)
        
        # Log notification to history
        notification = {
            "type": "SMS",
            "phone_number": phone_number,
            "message": message,
            "timestamp": timestamp,
            "event_data": event_data,
            "status": "simulated_delivered"
        }
        self._add_to_history(notification)
        
        return True
    
    def send_push_notification_simulation(self, device_token: str, title: str, 
                                         body: str, event_data: Optional[Dict] = None) -> bool:
        """
        SIMULATE sending a push notification.
        
        ⚠️ SIMULATION ONLY - Does not send real push notification ⚠️
        
        This method simulates sending a push notification by:
        1. Formatting notification payload
        2. Printing to console (simulating delivery)
        3. Logging to notification history
        
        Args:
            device_token (str): Device token/ID for push notification
            title (str): Notification title
            body (str): Notification body text
            event_data (dict, optional): Associated event data
        
        Returns:
            bool: True if simulation successful
        
        Real Implementation Example (Firebase):
            from firebase_admin import messaging
            message = messaging.Message(
                notification=messaging.Notification(
                    title=title,
                    body=body
                ),
                token=device_token,
                data={"event_data": json.dumps(event_data)}
            )
            response = messaging.send(message)
            return response is not None
        """
        if not self.enabled:
            print(f"[Phone Notifications] (Disabled) Would send push to {device_token[:10]}...")
            return False
        
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Print simulated push notification
        print("\n" + "=" * 80)
        print("🔔 SIMULATED PUSH NOTIFICATION")
        print("=" * 80)
        print(f"Device:  {device_token[:20]}...")
        print(f"Time:    {timestamp}")
        print(f"Title:   {title}")
        print(f"Body:    {body}")
        if event_data:
            print(f"Event:   {event_data.get('event_type', 'Unknown')}")
        print("=" * 80)
        print("⚠️  NOTE: This is a SIMULATION - No actual push notification was sent")
        print("=" * 80 + "\n")
        
        # Log notification
        notification = {
            "type": "Push",
            "device_token": device_token[:20] + "...",
            "title": title,
            "body": body,
            "timestamp": timestamp,
            "event_data": event_data,
            "status": "simulated_delivered"
        }
        self._add_to_history(notification)
        
        return True
    
    def send_fall_alert(self, event_data: Dict, recipients: Optional[List[str]] = None):
        """
        Send fall detection alert to caregivers' phones.
        
        ⚠️ SIMULATION ONLY ⚠️
        
        This method simulates sending critical fall detection alerts to
        all registered caregivers via SMS and push notifications.
        
        Args:
            event_data (dict): Fall detection event data containing:
                - node_id: Camera node identifier
                - location: Physical location
                - confidence: Detection confidence
                - timestamp: Event timestamp
            recipients (list, optional): List of phone numbers to notify
                                        If None, uses default caregiver list
        """
        if not self.enabled:
            return
        
        # Use provided recipients or default caregiver list
        phone_numbers = recipients or self.caregiver_phones
        
        # Format alert message
        node_id = event_data.get('node_id', 'Unknown')
        location = event_data.get('location', 'Unknown location')
        confidence = event_data.get('confidence', 0.0)
        timestamp = event_data.get('server_timestamp', datetime.now().isoformat())
        
        # Format timestamp for display
        try:
            dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
            formatted_time = dt.strftime('%Y-%m-%d %H:%M:%S')
        except:
            formatted_time = timestamp
        
        # Create alert message
        sms_message = (
            f"🚨 FALL DETECTED 🚨\n\n"
            f"Location: {location}\n"
            f"Camera: {node_id}\n"
            f"Time: {formatted_time}\n"
            f"Confidence: {confidence:.0%}\n\n"
            f"Please check on the resident immediately.\n"
            f"Reply 'OK' to acknowledge."
        )
        
        push_title = "🚨 Fall Detection Alert"
        push_body = f"Fall detected at {location}. Please check immediately."
        
        print("\n" + "=" * 80)
        print("📱 SENDING FALL ALERT TO CAREGIVERS")
        print("=" * 80)
        print(f"Recipients: {len(phone_numbers)} caregiver(s)")
        print(f"Location: {location}")
        print(f"Node: {node_id}")
        print("=" * 80 + "\n")
        
        # Send SMS to all caregivers
        for phone_number in phone_numbers:
            self.send_sms_simulation(phone_number, sms_message, event_data)
            time.sleep(0.2)  # Small delay between sends
        
        # Simulate push notifications (if device tokens were available)
        # In production, you would have device tokens stored
        print("[Phone Notifications] Push notifications would be sent to registered devices")
        print("[Phone Notifications] (Device tokens not configured in simulation mode)")
    
    def send_activity_alert(self, event_data: Dict, recipients: Optional[List[str]] = None):
        """
        Send activity-related alert (e.g., extended inactivity).
        
        ⚠️ SIMULATION ONLY ⚠️
        
        Args:
            event_data (dict): Activity event data
            recipients (list, optional): Phone numbers to notify
        """
        if not self.enabled:
            return
        
        phone_numbers = recipients or self.caregiver_phones
        activity_class = event_data.get('activity_class', 'Unknown')
        activity_name = event_data.get('activity_name', 'Unknown')
        location = event_data.get('location', 'Unknown')
        
        # Only send alert for Sleeping (C1) - extended inactivity
        if activity_class == "C1":
            message = (
                f"⚠️ Activity Alert\n\n"
                f"Location: {location}\n"
                f"Status: {activity_name} (Extended inactivity detected)\n"
                f"Please check on the resident."
            )
            
            for phone_number in phone_numbers:
                self.send_sms_simulation(phone_number, message, event_data)
    
    def send_missed_dose_alert(self, missed_dose_data: Dict, recipients: Optional[List[str]] = None):
        """
        Send missed dose alert to caregivers.
        
        ⚠️ SIMULATION ONLY ⚠️
        
        This method is called when a medicine dose is missed (not confirmed
        within the timeout period).
        
        Args:
            missed_dose_data (dict): Missed dose information containing:
                - medicine_name: Name of medicine
                - dosage: Dosage information
                - scheduled_time: When the dose was scheduled
                - missed_at: When it was marked as missed
            recipients (list, optional): Phone numbers to notify
        """
        if not self.enabled:
            return
        
        phone_numbers = recipients or self.caregiver_phones
        
        medicine_name = missed_dose_data.get('medicine_name', 'Medicine')
        dosage = missed_dose_data.get('dosage', '')
        scheduled_time = missed_dose_data.get('scheduled_time', 'Unknown')
        
        # Format missed dose alert message
        if dosage:
            message = (
                f"⚠️ MISSED DOSE ALERT ⚠️\n\n"
                f"Medicine: {medicine_name}\n"
                f"Dosage: {dosage}\n"
                f"Scheduled Time: {scheduled_time}\n"
                f"Status: Not confirmed\n\n"
                f"Please check on the resident immediately."
            )
        else:
            message = (
                f"⚠️ MISSED DOSE ALERT ⚠️\n\n"
                f"Medicine: {medicine_name}\n"
                f"Scheduled Time: {scheduled_time}\n"
                f"Status: Not confirmed\n\n"
                f"Please check on the resident immediately."
            )
        
        # Send to all caregivers
        print("\n" + "=" * 80)
        print("📱 SENDING MISSED DOSE ALERT TO CAREGIVERS")
        print("=" * 80)
        print(f"Medicine: {medicine_name}")
        print(f"Scheduled Time: {scheduled_time}")
        print(f"Recipients: {len(phone_numbers)} caregiver(s)")
        print("=" * 80 + "\n")
        
        for phone_number in phone_numbers:
            self.send_sms_simulation(phone_number, message, {
                "event_type": "missed_dose",
                "medicine_name": medicine_name,
                "scheduled_time": scheduled_time
            })
    
    def _add_to_history(self, notification: Dict):
        """
        Add notification to history log.
        
        Args:
            notification (dict): Notification data to log
        """
        self.notification_history.append(notification)
        
        # Limit history size
        if len(self.notification_history) > self.max_history:
            self.notification_history.pop(0)
    
    def get_notification_history(self, limit: Optional[int] = None) -> List[Dict]:
        """
        Get notification history.
        
        Args:
            limit (int, optional): Maximum number of notifications to return
        
        Returns:
            List of notification dictionaries
        """
        if limit:
            return self.notification_history[-limit:]
        return self.notification_history.copy()
    
    def add_caregiver_phone(self, phone_number: str):
        """
        Add a caregiver phone number to notification list.
        
        Args:
            phone_number (str): Phone number to add
        """
        if phone_number not in self.caregiver_phones:
            self.caregiver_phones.append(phone_number)
            print(f"[Phone Notifications] Added caregiver: {phone_number}")
    
    def remove_caregiver_phone(self, phone_number: str):
        """
        Remove a caregiver phone number from notification list.
        
        Args:
            phone_number (str): Phone number to remove
        """
        if phone_number in self.caregiver_phones:
            self.caregiver_phones.remove(phone_number)
            print(f"[Phone Notifications] Removed caregiver: {phone_number}")
    
    def list_caregivers(self) -> List[str]:
        """
        Get list of registered caregiver phone numbers.
        
        Returns:
            List of phone numbers
        """
        return self.caregiver_phones.copy()
    
    def set_enabled(self, enabled: bool):
        """
        Enable or disable phone notifications.
        
        Args:
            enabled (bool): True to enable, False to disable
        """
        self.enabled = enabled
        status = "enabled" if enabled else "disabled"
        print(f"[Phone Notifications] Notifications {status}")


if __name__ == "__main__":
    """
    Test the simulated phone notification system.
    """
    print("=" * 80)
    print("Simulated Phone Notification System - Test")
    print("=" * 80)
    print("\n⚠️  This is a SIMULATION - No actual phone notifications will be sent\n")
    
    # Initialize notification service
    phone_notifier = SimulatedPhoneNotification(enabled=True)
    
    # Test SMS simulation
    print("\n1. Testing SMS simulation...")
    phone_notifier.send_sms_simulation(
        phone_number="+1-555-0100",
        message="Test message: This is a simulated SMS notification.",
        event_data={"event_type": "test"}
    )
    
    time.sleep(1)
    
    # Test fall alert
    print("\n2. Testing fall detection alert...")
    fall_event = {
        "node_id": "camera_01",
        "location": "Room 101",
        "confidence": 0.85,
        "server_timestamp": datetime.now().isoformat(),
        "event_type": "fall_detection"
    }
    phone_notifier.send_fall_alert(fall_event)
    
    time.sleep(1)
    
    # Show notification history
    print("\n3. Notification history:")
    history = phone_notifier.get_notification_history()
    print(f"   Total notifications: {len(history)}")
    for i, notif in enumerate(history[-3:], 1):
        print(f"   {i}. {notif['type']} to {notif.get('phone_number', notif.get('device_token', 'Unknown'))}")
    
    print("\n" + "=" * 80)
    print("Test completed!")
    print("=" * 80)
    print("\n⚠️  Remember: This is a SIMULATION for demonstration purposes.")
    print("   For production, integrate with real SMS/Push notification services.")
