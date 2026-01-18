"""
Test Script for Voice Alert System

This script demonstrates the voice alert functionality including:
- Fall detection alerts
- Medicine reminders
- Voice configuration

Usage:
    python test_voice_alerts.py
"""

from voice_alerts.voice_alert_system import VoiceAlertSystem
import time


def main():
    """
    Demonstrate voice alert system functionality.
    """
    print("=" * 70)
    print("Voice Alert System Test")
    print("=" * 70)
    
    # Initialize voice alert system
    print("\n1. Initializing voice alert system...")
    voice_system = VoiceAlertSystem(enabled=True, rate=150, volume=0.9)
    
    # Test basic voice
    print("\n2. Testing basic voice output...")
    voice_system.speak("Hello, this is a test of the voice alert system.")
    time.sleep(2)
    
    # Test fall detection alert
    print("\n3. Testing fall detection alert...")
    print("   (This will speak: 'Are you okay?')")
    voice_system.alert_fall_detected()
    time.sleep(3)
    
    # Test potential fall alert
    print("\n4. Testing potential fall alert...")
    voice_system.alert_potential_fall()
    time.sleep(3)
    
    # Add medicine reminders
    print("\n5. Adding medicine reminders...")
    voice_system.add_medicine_reminder(
        medicine_name="Blood pressure medication",
        reminder_time="09:00",
        frequency="daily",
        dosage="1 tablet"
    )
    voice_system.add_medicine_reminder(
        medicine_name="Pain relief",
        reminder_time="14:30",
        frequency="daily",
        dosage="2 capsules"
    )
    voice_system.add_medicine_reminder(
        medicine_name="Evening vitamins",
        reminder_time="20:00",
        frequency="daily",
        dosage="1 capsule"
    )
    
    # List reminders
    print("\n6. Current medicine reminders:")
    reminders = voice_system.list_reminders()
    for i, reminder in enumerate(reminders, 1):
        print(f"   {i}. {reminder['medicine_name']}")
        print(f"      Time: {reminder['reminder_time']}")
        print(f"      Dosage: {reminder['dosage']}")
        print(f"      Frequency: {reminder['frequency']}")
    
    # Test voice configuration
    print("\n7. Testing voice configuration...")
    print("   Setting slower speech rate...")
    voice_system.set_rate(100)
    voice_system.speak("This is slower speech.")
    time.sleep(2)
    
    print("   Setting faster speech rate...")
    voice_system.set_rate(200)
    voice_system.speak("This is faster speech.")
    time.sleep(2)
    
    print("   Resetting to normal rate...")
    voice_system.set_rate(150)
    
    # Test volume adjustment
    print("\n8. Testing volume adjustment...")
    print("   Setting lower volume...")
    voice_system.set_volume(0.5)
    voice_system.speak("This is quieter.")
    time.sleep(2)
    
    print("   Resetting to normal volume...")
    voice_system.set_volume(0.9)
    
    print("\n" + "=" * 70)
    print("Voice Alert System Test Completed!")
    print("=" * 70)
    print("\nMedicine reminders are now active.")
    print("Reminders will be spoken at the scheduled times.")
    print("\nTo test reminders immediately, modify the reminder times")
    print("to match the current time (HH:MM format).")
    print("\nPress Ctrl+C to stop.")


if __name__ == "__main__":
    try:
        main()
        
        # Keep running to demonstrate reminder checking
        # In real usage, this would run in the background
        print("\nWaiting for reminders (checking every minute)...")
        while True:
            time.sleep(60)
    except KeyboardInterrupt:
        print("\n\nStopping voice alert system...")
        print("Test completed!")
