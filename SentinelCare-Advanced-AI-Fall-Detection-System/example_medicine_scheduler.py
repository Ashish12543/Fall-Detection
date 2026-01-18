"""
Medicine Scheduler Integration Example

This example demonstrates how to integrate the medicine reminder scheduler
with the camera node and phone notification system.

Usage:
    python example_medicine_scheduler.py
"""

from voice_alerts.voice_alert_system import VoiceAlertSystem
from voice_alerts.medicine_scheduler import MedicineScheduler
from notifications.phone_notification import SimulatedPhoneNotification
import time
from datetime import datetime, timedelta


def main():
    """
    Demonstrate medicine scheduler integration.
    """
    print("=" * 80)
    print("Medicine Reminder Scheduler - Integration Example")
    print("=" * 80)
    print("\nThis example demonstrates:")
    print("  1. Setting up medicine scheduler with voice alerts")
    print("  2. Adding medicines with scheduled times")
    print("  3. Voice alerts at scheduled times")
    print("  4. Confirmation tracking")
    print("  5. Missed dose detection")
    print("  6. Caregiver notifications for missed doses")
    print("\n" + "=" * 80 + "\n")
    
    # Initialize voice alert system
    print("1. Initializing voice alert system...")
    voice_alerts = VoiceAlertSystem(enabled=True, rate=150, volume=0.9)
    
    # Initialize phone notification system
    print("2. Initializing phone notification system...")
    phone_notifier = SimulatedPhoneNotification(enabled=True)
    
    # Initialize medicine scheduler
    print("3. Initializing medicine scheduler...")
    scheduler = MedicineScheduler(
        voice_alert_system=voice_alerts,
        confirmation_timeout=300,  # 5 minutes
        phone_notifier=phone_notifier  # For caregiver notifications
    )
    
    # Add medicines
    print("\n4. Adding medicines to schedule...")
    
    # Get current time for testing
    current_time = datetime.now()
    
    # Add medicines with times (adjust to current time for testing)
    # For demo, we'll use standard times
    scheduler.add_medicine(
        medicine_name="Morning blood pressure medication",
        times=["09:00"],
        dosage="1 tablet",
        frequency="daily",
        description="Take with breakfast"
    )
    
    scheduler.add_medicine(
        medicine_name="Afternoon pain relief",
        times=["14:00"],
        dosage="2 capsules",
        frequency="daily"
    )
    
    scheduler.add_medicine(
        medicine_name="Evening medication",
        times=["21:00"],
        dosage="1 tablet",
        frequency="daily"
    )
    
    # Show scheduled medicines
    print("\n5. Scheduled medicines:")
    medicines = scheduler.get_all_medicines()
    for i, med in enumerate(medicines, 1):
        print(f"\n   Medicine {i}:")
        print(f"   Name: {med['medicine_name']}")
        print(f"   Times: {', '.join(med['times'])}")
        print(f"   Dosage: {med['dosage']}")
        print(f"   Frequency: {med['frequency']}")
    
    print("\n" + "=" * 80)
    print("Medicine Scheduler is now active!")
    print("=" * 80)
    print("\nHow it works:")
    print("  1. At scheduled times, voice alert will play:")
    print("     'Medicine reminder. It's time to take [Medicine]. [Dosage].'")
    print("     'Please confirm after taking your medicine.'")
    print("\n  2. System waits for confirmation (5 minutes timeout)")
    print("\n  3. If confirmed:")
    print("     Voice: 'Thank you. [Medicine] confirmed.'")
    print("\n  4. If not confirmed within timeout:")
    print("     - Dose marked as MISSED")
    print("     - Caregiver receives phone notification (SIMULATED)")
    print("\n" + "=" * 80)
    print("\nTesting confirmation:")
    print("  To test confirmation, use:")
    print("    scheduler.simulate_confirmation('Medicine Name')")
    print("\n" + "=" * 80)
    print("\nScheduler is running in background.")
    print("Reminders will trigger at scheduled times.")
    print("Press Ctrl+C to stop.\n")
    
    try:
        # Monitor scheduler status
        while True:
            time.sleep(30)  # Check every 30 seconds
            
            # Show status
            active = scheduler.get_active_reminders()
            missed = scheduler.get_missed_doses()
            
            if active or missed:
                print(f"\n[Status Update] Active: {len(active)}, Missed: {len(missed)}")
                
                if active:
                    for reminder in active:
                        medicine_name = reminder.get('medicine_name')
                        timeout_at = reminder.get('timeout_at', 0)
                        time_remaining = max(0, timeout_at - time.time())
                        minutes = int(time_remaining // 60)
                        seconds = int(time_remaining % 60)
                        print(f"   ⏰ {medicine_name}: {minutes}m {seconds}s remaining")
                
                if missed:
                    print(f"\n   ⚠️  Missed doses: {len(missed)}")
                    for dose in missed[-3:]:
                        print(f"      - {dose.get('medicine_name')} at {dose.get('scheduled_time')}")
    
    except KeyboardInterrupt:
        print("\n\nStopping medicine scheduler...")
        scheduler.stop_scheduler()
        print("Example completed!")


if __name__ == "__main__":
    main()
