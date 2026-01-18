"""
Test Medicine Scheduler

This script demonstrates the medicine reminder scheduler with:
- Scheduled voice alerts
- Confirmation tracking
- Missed dose detection
- Caregiver notifications

Usage:
    python test_medicine_scheduler.py
"""

from voice_alerts.voice_alert_system import VoiceAlertSystem
from voice_alerts.medicine_scheduler import MedicineScheduler
from notifications.phone_notification import SimulatedPhoneNotification
import time
from datetime import datetime, timedelta


def main():
    """
    Demonstrate medicine scheduler functionality.
    """
    print("=" * 80)
    print("Medicine Reminder Scheduler - Test")
    print("=" * 80)
    print("\nThis test demonstrates:")
    print("  1. Adding medicines to schedule")
    print("  2. Voice alerts at scheduled times")
    print("  3. Confirmation tracking")
    print("  4. Missed dose detection")
    print("  5. Caregiver notifications for missed doses")
    print("\n" + "=" * 80 + "\n")
    
    # Initialize voice alert system
    print("1. Initializing voice alert system...")
    voice_alerts = VoiceAlertSystem(enabled=True, rate=150, volume=0.9)
    
    # Initialize phone notification system (for caregiver alerts)
    print("2. Initializing phone notification system...")
    phone_notifier = SimulatedPhoneNotification(enabled=True)
    
    # Initialize medicine scheduler
    print("3. Initializing medicine scheduler...")
    scheduler = MedicineScheduler(
        voice_alert_system=voice_alerts,
        confirmation_timeout=120,  # 2 minutes for testing (normally 5 minutes)
        phone_notifier=phone_notifier  # For caregiver notifications
    )
    
    # Add test medicines
    print("\n4. Adding medicines to schedule...")
    
    # Get current time and add reminders for near-future times (for testing)
    current_time = datetime.now()
    test_time_1 = (current_time + timedelta(minutes=1)).strftime("%H:%M")
    test_time_2 = (current_time + timedelta(minutes=3)).strftime("%H:%M")
    
    print(f"   Test reminder times: {test_time_1}, {test_time_2}")
    print("   (Adjust these to match current time for testing)")
    
    scheduler.add_medicine(
        medicine_name="Blood pressure medication",
        times=[test_time_1, "21:00"],  # One near-future time for testing
        dosage="1 tablet",
        frequency="daily"
    )
    
    scheduler.add_medicine(
        medicine_name="Pain relief",
        times=[test_time_2],
        dosage="2 capsules",
        frequency="daily"
    )
    
    # Show scheduled medicines
    print("\n5. Scheduled medicines:")
    medicines = scheduler.get_all_medicines()
    for med in medicines:
        print(f"   - {med['medicine_name']}")
        print(f"     Times: {', '.join(med['times'])}")
        print(f"     Dosage: {med['dosage']}")
    
    print("\n" + "=" * 80)
    print("Scheduler is running!")
    print("=" * 80)
    print("\nInstructions:")
    print(f"  1. Wait for reminder at {test_time_1} or {test_time_2}")
    print("  2. When reminder triggers, confirm using:")
    print("     scheduler.confirm_medicine_taken(reminder_id)")
    print("     OR")
    print("     scheduler.simulate_confirmation('Medicine Name')")
    print("  3. If not confirmed within timeout, caregiver will be notified")
    print("\n" + "=" * 80)
    print("\nWaiting for reminders...")
    print("(Press Ctrl+C to stop)\n")
    
    try:
        # Keep running and monitor reminders
        while True:
            time.sleep(10)
            
            # Show active reminders
            active = scheduler.get_active_reminders()
            if active:
                print(f"\n[Status] Active reminders waiting for confirmation: {len(active)}")
                for reminder in active:
                    medicine_name = reminder.get('medicine_name')
                    alert_time = reminder.get('alert_time', 0)
                    timeout_at = reminder.get('timeout_at', 0)
                    time_remaining = timeout_at - time.time()
                    if time_remaining > 0:
                        print(f"   - {medicine_name}: {time_remaining:.0f}s remaining")
            
            # Show missed doses
            missed = scheduler.get_missed_doses()
            if missed:
                print(f"\n[Status] Missed doses: {len(missed)}")
                for dose in missed[-3:]:  # Show last 3
                    print(f"   - {dose.get('medicine_name')} at {dose.get('scheduled_time')}")
    
    except KeyboardInterrupt:
        print("\n\nStopping scheduler...")
        scheduler.stop_scheduler()
        print("Test completed!")


if __name__ == "__main__":
    from datetime import timedelta
    main()
