"""
Test Phone Notification System

This script demonstrates the simulated phone notification system.
It shows how caregivers receive alerts when critical events occur.

⚠️ IMPORTANT: This is a SIMULATION - No actual phone notifications are sent ⚠️

Usage:
    python test_phone_notifications.py
"""

from notifications.phone_notification import SimulatedPhoneNotification
from datetime import datetime
import time


def main():
    """
    Demonstrate simulated phone notification functionality.
    """
    print("=" * 80)
    print("Simulated Phone Notification System - Test")
    print("=" * 80)
    print("\n⚠️  IMPORTANT: This is a SIMULATION")
    print("   No actual phone notifications will be sent")
    print("   This is for demonstration purposes only")
    print("\n" + "=" * 80 + "\n")
    
    # Initialize phone notification service
    print("1. Initializing phone notification service...")
    phone_notifier = SimulatedPhoneNotification(enabled=True)
    
    # Show registered caregivers
    print("\n2. Registered caregivers:")
    caregivers = phone_notifier.list_caregivers()
    for i, phone in enumerate(caregivers, 1):
        print(f"   {i}. {phone}")
    
    # Test SMS simulation
    print("\n3. Testing SMS simulation...")
    phone_notifier.send_sms_simulation(
        phone_number="+1-555-0100",
        message="Test message: System is operational.",
        event_data={"event_type": "system_test"}
    )
    time.sleep(1)
    
    # Test fall detection alert
    print("\n4. Simulating fall detection alert...")
    fall_event = {
        "node_id": "camera_01",
        "location": "Room 101",
        "confidence": 0.92,
        "server_timestamp": datetime.now().isoformat(),
        "event_type": "fall_detection",
        "reason": "Drop + Posture change + Inactivity",
        "drop_detected": True,
        "posture_changed": True,
        "inactivity_detected": True
    }
    phone_notifier.send_fall_alert(fall_event)
    time.sleep(2)
    
    # Test activity alert (extended inactivity)
    print("\n5. Simulating activity alert (extended inactivity)...")
    activity_event = {
        "node_id": "camera_01",
        "location": "Room 101",
        "activity_class": "C1",
        "activity_name": "Sleeping",
        "inactivity_duration": 350.0,
        "event_type": "activity"
    }
    phone_notifier.send_activity_alert(activity_event)
    time.sleep(1)
    
    # Show notification history
    print("\n6. Notification history:")
    history = phone_notifier.get_notification_history()
    print(f"   Total notifications sent: {len(history)}")
    print("\n   Recent notifications:")
    for i, notif in enumerate(history[-5:], 1):
        notif_type = notif.get('type', 'Unknown')
        recipient = notif.get('phone_number', notif.get('device_token', 'Unknown'))
        timestamp = notif.get('timestamp', 'Unknown')
        print(f"   {i}. [{notif_type}] To: {recipient} at {timestamp}")
    
    print("\n" + "=" * 80)
    print("Test completed!")
    print("=" * 80)
    print("\n⚠️  Remember: This is a SIMULATION for demonstration purposes.")
    print("   For production use, integrate with:")
    print("   - Twilio API (SMS)")
    print("   - Firebase Cloud Messaging (Push notifications)")
    print("   - Apple Push Notification Service (APNS)")
    print("   - Google Cloud Messaging (GCM)")


if __name__ == "__main__":
    main()
