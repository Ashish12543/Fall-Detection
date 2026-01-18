"""
Medicine Reminder Scheduler

This module provides a comprehensive medicine reminder system with:
- Scheduled voice alerts at configured times
- Confirmation tracking (waits for user acknowledgment)
- Missed dose detection and caregiver notifications
- Multiple medicine support
- Flexible scheduling (daily, weekly, custom)

Author: [Your Name]
Date: [Current Date]
Project: Smart Elderly Care System - Final Year Project
"""

import time
import threading
from typing import Dict, List, Optional
from datetime import datetime, timedelta
from enum import Enum

# Import escalation system for missed dose alerts
try:
    from notifications.alert_escalation import AlertEscalationSystem, AlertType
    ESCALATION_AVAILABLE = True
except ImportError:
    ESCALATION_AVAILABLE = False
    AlertEscalationSystem = None
    AlertType = None


class ReminderStatus(Enum):
    """Status of a medicine reminder."""
    PENDING = "pending"      # Scheduled but not yet time
    ALERTED = "alerted"       # Alert sent, waiting for confirmation
    CONFIRMED = "confirmed"   # User confirmed taking medicine
    MISSED = "missed"         # Time passed without confirmation
    SKIPPED = "skipped"       # User explicitly skipped


class MedicineScheduler:
    """
    Medicine reminder scheduler with confirmation tracking.
    
    Features:
    - Scheduled voice alerts at configured times
    - Waits for user confirmation
    - Detects missed doses
    - Notifies caregivers of missed doses
    - Supports multiple medicines
    - Flexible scheduling options
    """
    
    def __init__(self, voice_alert_system, confirmation_timeout: int = 300,
                 phone_notifier=None, escalation_system=None):
        """
        Initialize medicine scheduler.
        
        Args:
            voice_alert_system: VoiceAlertSystem instance for voice alerts
            confirmation_timeout: Seconds to wait for confirmation before marking as missed (default: 5 minutes)
            phone_notifier: Optional phone notification service for missed dose alerts
            escalation_system: Optional alert escalation system for intelligent escalation
        """
        self.voice_alerts = voice_alert_system
        self.phone_notifier = phone_notifier  # For caregiver notifications
        self.escalation_system = escalation_system  # For alert escalation
        self.confirmation_timeout = confirmation_timeout  # 5 minutes default
        
        # Medicine reminders list
        # Each reminder contains: medicine_name, times, dosage, frequency, etc.
        self.medicines: List[Dict] = []
        
        # Active reminders waiting for confirmation
        # Key: reminder_id, Value: reminder data with status
        self.active_reminders: Dict[str, Dict] = {}
        
        # Missed doses tracking
        self.missed_doses: List[Dict] = []
        
        # Scheduler thread
        self.scheduler_thread: Optional[threading.Thread] = None
        self.scheduler_running = False
        
        # Confirmation callbacks (for user interaction)
        # In production, this would be connected to voice recognition or UI buttons
        self.pending_confirmations: Dict[str, float] = {}  # reminder_id -> alert_time
        
        print("[Medicine Scheduler] Initialized")
        print(f"[Medicine Scheduler] Confirmation timeout: {confirmation_timeout} seconds")
    
    def add_medicine(self, medicine_name: str, times: List[str], 
                    dosage: str = "", frequency: str = "daily",
                    description: str = "") -> str:
        """
        Add a medicine to the reminder schedule.
        
        Args:
            medicine_name (str): Name of the medicine
            times (List[str]): List of reminder times in "HH:MM" format (24-hour)
                              Example: ["09:00", "14:30", "20:00"]
            dosage (str): Dosage information (e.g., "1 tablet", "2 capsules")
            frequency (str): Frequency - "daily", "weekly", or "custom"
            description (str): Additional description/notes
        
        Returns:
            str: Reminder ID for tracking
        
        Example:
            add_medicine("Blood pressure medication", ["09:00", "21:00"], "1 tablet", "daily")
        """
        reminder_id = f"{medicine_name}_{int(time.time())}"
        
        medicine = {
            "reminder_id": reminder_id,
            "medicine_name": medicine_name,
            "times": times,
            "dosage": dosage,
            "frequency": frequency,
            "description": description,
            "enabled": True,
            "created_at": datetime.now().isoformat()
        }
        
        self.medicines.append(medicine)
        
        print(f"[Medicine Scheduler] Added medicine: {medicine_name}")
        print(f"[Medicine Scheduler]   Times: {', '.join(times)}")
        print(f"[Medicine Scheduler]   Dosage: {dosage}")
        
        # Start scheduler if not running
        if not self.scheduler_running:
            self.start_scheduler()
        
        return reminder_id
    
    def remove_medicine(self, reminder_id: str):
        """
        Remove a medicine from the schedule.
        
        Args:
            reminder_id (str): Reminder ID to remove
        """
        self.medicines = [m for m in self.medicines if m.get('reminder_id') != reminder_id]
        print(f"[Medicine Scheduler] Removed medicine: {reminder_id}")
    
    def start_scheduler(self):
        """
        Start the medicine reminder scheduler thread.
        
        This thread continuously checks for scheduled reminder times
        and triggers voice alerts when it's time to take medicine.
        """
        if self.scheduler_running:
            return
        
        self.scheduler_running = True
        
        def scheduler_loop():
            """Main scheduler loop - checks every minute for reminder times."""
            print("[Medicine Scheduler] Scheduler started")
            
            while self.scheduler_running:
                try:
                    current_time = datetime.now()
                    current_time_str = current_time.strftime("%H:%M")
                    
                    # Check each medicine for scheduled times
                    for medicine in self.medicines:
                        if not medicine.get('enabled', True):
                            continue
                        
                        reminder_id = medicine.get('reminder_id')
                        medicine_name = medicine.get('medicine_name')
                        times = medicine.get('times', [])
                        
                        # Check if current time matches any scheduled time
                        if current_time_str in times:
                            # Check if already alerted today (prevent duplicates)
                            if reminder_id in self.active_reminders:
                                continue  # Already alerted, waiting for confirmation
                            
                            # Trigger reminder alert
                            self._trigger_reminder(medicine)
                    
                    # Check for missed doses (timeout expired)
                    self._check_missed_doses()
                    
                    # Sleep for 60 seconds before next check
                    time.sleep(60)
                    
                except Exception as e:
                    print(f"[Medicine Scheduler] Error in scheduler loop: {e}")
                    time.sleep(60)
        
        # Start scheduler thread
        self.scheduler_thread = threading.Thread(target=scheduler_loop, daemon=True)
        self.scheduler_thread.start()
    
    def stop_scheduler(self):
        """Stop the medicine reminder scheduler."""
        self.scheduler_running = False
        print("[Medicine Scheduler] Scheduler stopped")
    
    def _trigger_reminder(self, medicine: Dict):
        """
        Trigger a medicine reminder alert.
        
        This method:
        1. Sends voice alert
        2. Creates active reminder entry
        3. Starts confirmation timeout timer
        
        Args:
            medicine (dict): Medicine reminder data
        """
        reminder_id = medicine.get('reminder_id')
        medicine_name = medicine.get('medicine_name')
        dosage = medicine.get('dosage', '')
        
        # Format reminder message
        if dosage:
            message = f"Medicine reminder. It's time to take {medicine_name}. {dosage}."
        else:
            message = f"Medicine reminder. It's time to take {medicine_name}."
        
        # Add confirmation instruction
        message += " Please confirm after taking your medicine."
        
        # Send voice alert
        if self.voice_alerts:
            self.voice_alerts.speak(message, priority="high")
        
        # Create active reminder entry
        alert_time = time.time()
        self.active_reminders[reminder_id] = {
            "reminder_id": reminder_id,
            "medicine_name": medicine_name,
            "dosage": dosage,
            "alert_time": alert_time,
            "status": ReminderStatus.ALERTED,
            "timeout_at": alert_time + self.confirmation_timeout
        }
        
        self.pending_confirmations[reminder_id] = alert_time
        
        print(f"[Medicine Scheduler] ⏰ Reminder triggered: {medicine_name}")
        print(f"[Medicine Scheduler]   Waiting for confirmation (timeout: {self.confirmation_timeout}s)")
    
    def confirm_medicine_taken(self, reminder_id: str) -> bool:
        """
        Confirm that medicine was taken.
        
        This method should be called when the user confirms taking medicine.
        In production, this could be triggered by:
        - Voice command ("I took my medicine")
        - Button press on device
        - Mobile app confirmation
        
        Args:
            reminder_id (str): Reminder ID to confirm
        
        Returns:
            bool: True if confirmation successful, False if reminder not found
        """
        if reminder_id not in self.active_reminders:
            print(f"[Medicine Scheduler] ⚠️  Reminder {reminder_id} not found or already processed")
            return False
        
        reminder = self.active_reminders[reminder_id]
        
        # Update status
        reminder['status'] = ReminderStatus.CONFIRMED
        reminder['confirmed_at'] = time.time()
        
        # Calculate time taken to confirm
        alert_time = reminder.get('alert_time', 0)
        confirmation_time = reminder.get('confirmed_at', 0)
        time_taken = confirmation_time - alert_time
        
        # Remove from active reminders
        del self.active_reminders[reminder_id]
        if reminder_id in self.pending_confirmations:
            del self.pending_confirmations[reminder_id]
        
        # Send confirmation acknowledgment
        medicine_name = reminder.get('medicine_name', 'Medicine')
        if self.voice_alerts:
            self.voice_alerts.speak(
                f"Thank you. {medicine_name} confirmed.",
                priority="normal"
            )
        
        print(f"[Medicine Scheduler] ✓ Medicine confirmed: {medicine_name}")
        print(f"[Medicine Scheduler]   Time to confirm: {time_taken:.1f} seconds")
        
        return True
    
    def skip_medicine(self, reminder_id: str, reason: str = ""):
        """
        Skip a medicine reminder (user explicitly chooses not to take).
        
        Args:
            reminder_id (str): Reminder ID to skip
            reason (str): Optional reason for skipping
        """
        if reminder_id not in self.active_reminders:
            return False
        
        reminder = self.active_reminders[reminder_id]
        reminder['status'] = ReminderStatus.SKIPPED
        reminder['skipped_at'] = time.time()
        reminder['skip_reason'] = reason
        
        # Remove from active reminders
        del self.active_reminders[reminder_id]
        if reminder_id in self.pending_confirmations:
            del self.pending_confirmations[reminder_id]
        
        medicine_name = reminder.get('medicine_name', 'Medicine')
        print(f"[Medicine Scheduler] ⏭️  Medicine skipped: {medicine_name}")
        
        # Note: Skipped medicines don't trigger caregiver alerts
        # Only missed doses (timeout) trigger alerts
        
        return True
    
    def _check_missed_doses(self):
        """
        Check for missed doses (confirmation timeout expired).
        
        This method checks all active reminders and marks them as missed
        if the confirmation timeout has expired. Missed doses trigger
        caregiver notifications.
        """
        current_time = time.time()
        missed_reminders = []
        
        for reminder_id, reminder in list(self.active_reminders.items()):
            timeout_at = reminder.get('timeout_at', 0)
            
            # Check if timeout expired
            if current_time >= timeout_at:
                # Mark as missed
                reminder['status'] = ReminderStatus.MISSED
                reminder['missed_at'] = current_time
                
                # Add to missed doses list
                missed_dose = {
                    "reminder_id": reminder_id,
                    "medicine_name": reminder.get('medicine_name'),
                    "dosage": reminder.get('dosage'),
                    "scheduled_time": datetime.fromtimestamp(reminder.get('alert_time')).strftime("%H:%M"),
                    "missed_at": datetime.fromtimestamp(current_time).isoformat(),
                    "timeout_duration": self.confirmation_timeout
                }
                self.missed_doses.append(missed_dose)
                missed_reminders.append(reminder)
                
                # Remove from active reminders
                del self.active_reminders[reminder_id]
                if reminder_id in self.pending_confirmations:
                    del self.pending_confirmations[reminder_id]
        
        # Notify caregivers of missed doses
        for missed in missed_reminders:
            self._notify_caregiver_missed_dose(missed)
    
    def _notify_caregiver_missed_dose(self, missed_reminder: Dict):
        """
        Notify caregiver that a dose was missed.
        
        This method:
        1. Formats missed dose alert
        2. Sends notification to caregiver (via phone notification system)
        3. Logs the missed dose
        
        Args:
            missed_reminder (dict): Missed reminder data
        """
        medicine_name = missed_reminder.get('medicine_name', 'Medicine')
        dosage = missed_reminder.get('dosage', '')
        scheduled_time = datetime.fromtimestamp(
            missed_reminder.get('alert_time', time.time())
        ).strftime("%H:%M")
        
        # Format alert message
        if dosage:
            alert_message = (
                f"⚠️ MISSED DOSE ALERT ⚠️\n\n"
                f"Medicine: {medicine_name}\n"
                f"Dosage: {dosage}\n"
                f"Scheduled Time: {scheduled_time}\n"
                f"Status: Not confirmed within {self.confirmation_timeout // 60} minutes\n\n"
                f"Please check on the resident."
            )
        else:
            alert_message = (
                f"⚠️ MISSED DOSE ALERT ⚠️\n\n"
                f"Medicine: {medicine_name}\n"
                f"Scheduled Time: {scheduled_time}\n"
                f"Status: Not confirmed\n\n"
                f"Please check on the resident."
            )
        
        print("\n" + "=" * 80)
        print("⚠️  MISSED DOSE DETECTED")
        print("=" * 80)
        print(f"Medicine: {medicine_name}")
        print(f"Scheduled Time: {scheduled_time}")
        print(f"Timeout: {self.confirmation_timeout} seconds")
        print("=" * 80)
        
        # Log missed dose
        logger_message = (
            f"MISSED DOSE - Medicine: {medicine_name}, "
            f"Scheduled: {scheduled_time}, "
            f"Timeout: {self.confirmation_timeout}s"
        )
        print(f"[Medicine Scheduler] {logger_message}")
        
        # Prepare missed dose data for caregiver notification
        missed_dose_data = {
            "medicine_name": medicine_name,
            "dosage": dosage,
            "scheduled_time": scheduled_time,
            "missed_at": datetime.now().isoformat(),
            "timeout_duration": self.confirmation_timeout
        }
        
        # Use escalation system if available (for intelligent escalation)
        if self.escalation_system and ESCALATION_AVAILABLE:
            try:
                # Count recent misses to determine severity
                recent_misses = self.escalation_system._count_recent_misses(medicine_name)
                
                # Determine severity based on repeated misses
                if recent_misses >= 3:
                    severity = "critical"
                elif recent_misses >= 2:
                    severity = "high"
                else:
                    severity = "medium"
                
                # Create escalation alert
                alert_id = self.escalation_system.create_alert(
                    AlertType.MISSED_MEDICINE,
                    missed_dose_data,
                    severity=severity
                )
                print(f"[Medicine Scheduler] ✓ Escalation alert created: {alert_id}")
                print(f"[Medicine Scheduler]   Severity: {severity} (Recent misses: {recent_misses})")
            except Exception as e:
                print(f"[Medicine Scheduler] ✗ Error creating escalation alert: {e}")
                # Fallback to direct notification
                if self.phone_notifier:
                    self.phone_notifier.send_missed_dose_alert(missed_dose_data)
        
        # Fallback: Direct notification if escalation not available
        elif self.phone_notifier:
            try:
                self.phone_notifier.send_missed_dose_alert(missed_dose_data)
                print("[Medicine Scheduler] ✓ Caregiver notification sent (SIMULATED)")
            except Exception as e:
                print(f"[Medicine Scheduler] ✗ Error sending caregiver notification: {e}")
        else:
            print("[Medicine Scheduler] ⚠ Phone notifier not available - caregiver notification skipped")
        
        print("=" * 80 + "\n")
    
    def get_active_reminders(self) -> List[Dict]:
        """
        Get list of active reminders waiting for confirmation.
        
        Returns:
            List of active reminder dictionaries
        """
        return list(self.active_reminders.values())
    
    def get_missed_doses(self, limit: Optional[int] = None) -> List[Dict]:
        """
        Get list of missed doses.
        
        Args:
            limit (int, optional): Maximum number of missed doses to return
        
        Returns:
            List of missed dose dictionaries
        """
        if limit:
            return self.missed_doses[-limit:]
        return self.missed_doses.copy()
    
    def get_all_medicines(self) -> List[Dict]:
        """
        Get list of all scheduled medicines.
        
        Returns:
            List of medicine dictionaries
        """
        return self.medicines.copy()
    
    def simulate_confirmation(self, medicine_name: str) -> bool:
        """
        Simulate confirmation for testing purposes.
        
        This method finds the active reminder for a medicine and confirms it.
        Useful for testing without actual user interaction.
        
        Args:
            medicine_name (str): Name of medicine to confirm
        
        Returns:
            bool: True if confirmation successful
        """
        # Find active reminder by medicine name
        for reminder_id, reminder in self.active_reminders.items():
            if reminder.get('medicine_name') == medicine_name:
                return self.confirm_medicine_taken(reminder_id)
        
        print(f"[Medicine Scheduler] ⚠️  No active reminder found for: {medicine_name}")
        return False


if __name__ == "__main__":
    """
    Test the medicine scheduler system.
    """
    print("=" * 80)
    print("Medicine Scheduler Test")
    print("=" * 80)
    print("\nThis test demonstrates:")
    print("  1. Adding medicines to schedule")
    print("  2. Triggering reminders")
    print("  3. Confirming medicine taken")
    print("  4. Detecting missed doses")
    print("\n" + "=" * 80 + "\n")
    
    # Import voice alert system
    from voice_alerts.voice_alert_system import VoiceAlertSystem
    
    # Initialize voice alerts
    voice_alerts = VoiceAlertSystem(enabled=True)
    
    # Initialize medicine scheduler
    scheduler = MedicineScheduler(
        voice_alert_system=voice_alerts,
        confirmation_timeout=60  # 1 minute for testing (normally 5 minutes)
    )
    
    # Add test medicines
    print("1. Adding test medicines...")
    scheduler.add_medicine(
        medicine_name="Blood pressure medication",
        times=["09:00", "21:00"],
        dosage="1 tablet",
        frequency="daily"
    )
    
    scheduler.add_medicine(
        medicine_name="Pain relief",
        times=["14:00"],
        dosage="2 capsules",
        frequency="daily"
    )
    
    # Show scheduled medicines
    print("\n2. Scheduled medicines:")
    medicines = scheduler.get_all_medicines()
    for med in medicines:
        print(f"   - {med['medicine_name']} at {', '.join(med['times'])}")
    
    print("\n" + "=" * 80)
    print("Scheduler is running.")
    print("Reminders will trigger at scheduled times.")
    print("Use scheduler.confirm_medicine_taken(reminder_id) to confirm.")
    print("Use scheduler.simulate_confirmation(medicine_name) for testing.")
    print("=" * 80)
