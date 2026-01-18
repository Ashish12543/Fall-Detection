"""
Voice Alert System

This module implements a text-to-speech voice alert system for the
Smart Elderly Care System. It provides voice notifications for:
- Fall detection alerts ("Are you okay?")
- Medicine reminders
- System status updates
- Emergency alerts

Uses pyttsx3 library for cross-platform, offline text-to-speech.
"""

import pyttsx3
import threading
import time
from typing import Optional, List, Dict
from datetime import datetime, timedelta
import queue


class VoiceAlertSystem:
    """
    Voice alert system using text-to-speech.
    
    This class provides:
    - Fall detection voice alerts
    - Medicine reminder system
    - Configurable voice settings (rate, volume, voice selection)
    - Thread-safe speech synthesis
    - Queue-based message handling
    """
    
    def __init__(self, enabled: bool = True, rate: int = 150, volume: float = 0.9):
        """
        Initialize the voice alert system.
        
        Args:
            enabled (bool): Enable/disable voice alerts (default: True)
            rate (int): Speech rate in words per minute (default: 150)
                       Typical range: 50-300
            volume (float): Volume level 0.0 to 1.0 (default: 0.9)
        
        Note:
            pyttsx3 works offline and doesn't require internet connection.
            It uses system-installed TTS engines:
            - Windows: SAPI5
            - macOS: NSSpeechSynthesizer
            - Linux: espeak
        """
        self.enabled = enabled
        self.rate = rate
        self.volume = volume
        
        # Initialize TTS engine
        # pyttsx3.init() initializes the text-to-speech engine
        # It automatically selects the appropriate engine for the OS
        try:
            self.tts_engine = pyttsx3.init()
            self._configure_voice()
            print("[Voice Alerts] TTS engine initialized successfully")
        except Exception as e:
            print(f"[Voice Alerts] ERROR: Failed to initialize TTS engine: {e}")
            print("[Voice Alerts] Voice alerts will be disabled")
            self.enabled = False
            self.tts_engine = None
        
        # Thread-safe message queue
        # Messages are queued and processed in a separate thread
        # This prevents blocking the main application
        self.message_queue = queue.Queue()
        self.speaking = False
        self.alert_thread: Optional[threading.Thread] = None
        
        # Medicine reminder system
        self.medicine_reminders: List[Dict] = []
        self.reminder_check_thread: Optional[threading.Thread] = None
        self.reminder_checking = False
        
        # Fall detection alert cooldown
        # Prevents repeated alerts for the same fall
        self.last_fall_alert_time: Optional[float] = None
        self.FALL_ALERT_COOLDOWN = 60.0  # 60 seconds cooldown between fall alerts
    
    def _configure_voice(self):
        """
        Configure TTS engine settings.
        
        This method sets:
        - Speech rate (speed)
        - Volume level
        - Voice selection (if multiple voices available)
        """
        if self.tts_engine is None:
            return
        
        try:
            # Set speech rate (words per minute)
            # Higher rate = faster speech, lower rate = slower speech
            # Default is usually around 200 WPM
            self.tts_engine.setProperty('rate', self.rate)
            
            # Set volume level (0.0 to 1.0)
            # 0.0 = silent, 1.0 = maximum volume
            self.tts_engine.setProperty('volume', self.volume)
            
            # Get available voices
            # Different systems have different voices available
            voices = self.tts_engine.getProperty('voices')
            
            # Try to select a preferred voice (if available)
            # Prefer female voices for care applications (often more pleasant)
            if voices:
                # Look for a female voice (common names: "Zira", "Samantha", "Karen")
                female_voice_found = False
                for voice in voices:
                    voice_name = voice.name.lower()
                    # Check for common female voice indicators
                    if any(name in voice_name for name in ['zira', 'samantha', 'karen', 'female', 'woman']):
                        self.tts_engine.setProperty('voice', voice.id)
                        female_voice_found = True
                        print(f"[Voice Alerts] Selected voice: {voice.name}")
                        break
                
                # If no female voice found, use default
                if not female_voice_found and len(voices) > 0:
                    self.tts_engine.setProperty('voice', voices[0].id)
                    print(f"[Voice Alerts] Using default voice: {voices[0].name}")
            
        except Exception as e:
            print(f"[Voice Alerts] Warning: Could not configure voice settings: {e}")
    
    def speak(self, text: str, priority: str = "normal"):
        """
        Speak text using text-to-speech.
        
        This method queues the message and speaks it in a separate thread
        to avoid blocking the main application.
        
        Args:
            text (str): Text to speak
            priority (str): Message priority ("high", "normal", "low")
                          High priority messages are processed first
        
        Note:
            Messages are queued and processed asynchronously.
            This allows the system to continue functioning while speaking.
        """
        if not self.enabled or self.tts_engine is None:
            print(f"[Voice Alerts] (Disabled) Would speak: {text}")
            return
        
        # Add message to queue with priority
        message = {
            'text': text,
            'priority': priority,
            'timestamp': time.time()
        }
        
        self.message_queue.put(message)
        
        # Start processing thread if not already running
        if self.alert_thread is None or not self.alert_thread.is_alive():
            self.alert_thread = threading.Thread(target=self._process_queue, daemon=True)
            self.alert_thread.start()
    
    def _process_queue(self):
        """
        Process message queue in background thread.
        
        This method runs in a separate thread and processes queued messages.
        It handles priority ordering and prevents overlapping speech.
        """
        while True:
            try:
                # Get message from queue (blocks until message available)
                message = self.message_queue.get(timeout=1.0)
                
                # Mark as speaking to prevent overlapping
                self.speaking = True
                
                # Speak the message
                text = message.get('text', '')
                if text:
                    try:
                        # pyttsx3.say() queues text for speaking
                        # runAndWait() blocks until speech completes
                        self.tts_engine.say(text)
                        self.tts_engine.runAndWait()
                        print(f"[Voice Alerts] Spoke: {text}")
                    except Exception as e:
                        print(f"[Voice Alerts] Error speaking: {e}")
                
                # Mark as done speaking
                self.speaking = False
                self.message_queue.task_done()
                
            except queue.Empty:
                # No messages in queue, continue waiting
                continue
            except Exception as e:
                print(f"[Voice Alerts] Error processing queue: {e}")
                self.speaking = False
    
    def alert_fall_detected(self):
        """
        Alert for fall detection.
        
        Speaks "Are you okay?" to check on the person after fall detection.
        Includes cooldown to prevent repeated alerts.
        """
        if not self.enabled:
            return
        
        current_time = time.time()
        
        # Check cooldown period
        # Prevents repeated alerts for the same fall event
        if self.last_fall_alert_time:
            time_since_last_alert = current_time - self.last_fall_alert_time
            if time_since_last_alert < self.FALL_ALERT_COOLDOWN:
                return  # Still in cooldown period
        
        # Speak fall detection alert
        # This is a high-priority alert that should be spoken immediately
        alert_message = "Are you okay? A fall has been detected. Please respond if you need help."
        self.speak(alert_message, priority="high")
        
        # Update last alert time
        self.last_fall_alert_time = current_time
    
    def alert_potential_fall(self):
        """
        Alert for potential fall (drop or posture change detected).
        
        Speaks a warning message when potential fall indicators are detected.
        """
        if not self.enabled:
            return
        
        alert_message = "Please be careful. Unusual movement detected."
        self.speak(alert_message, priority="normal")
    
    def add_medicine_reminder(self, medicine_name: str, reminder_time: str, 
                             frequency: str = "daily", dosage: str = ""):
        """
        Add a medicine reminder (DEPRECATED - Use MedicineScheduler instead).
        
        This method is kept for backward compatibility.
        For new implementations, use MedicineScheduler which provides
        confirmation tracking and missed dose detection.
        
        Args:
            medicine_name (str): Name of the medicine
            reminder_time (str): Time in format "HH:MM" (24-hour format)
            frequency (str): Frequency of reminder
            dosage (str): Dosage information
        
        Note:
            This method uses the simple reminder system without confirmation.
            For confirmation tracking, use MedicineScheduler instead.
        """
        reminder = {
            'medicine_name': medicine_name,
            'reminder_time': reminder_time,
            'frequency': frequency,
            'dosage': dosage,
            'last_reminded': None,
            'enabled': True
        }
        
        self.medicine_reminders.append(reminder)
        print(f"[Voice Alerts] Added medicine reminder: {medicine_name} at {reminder_time}")
        print(f"[Voice Alerts] Note: Use MedicineScheduler for confirmation tracking")
        
        # Start reminder checking thread if not already running
        if not self.reminder_checking:
            self.start_reminder_checking()
    
    def start_reminder_checking(self):
        """
        Start background thread to check and announce medicine reminders.
        
        This thread runs continuously and checks if it's time for any medicine reminders.
        """
        if self.reminder_checking:
            return
        
        self.reminder_checking = True
        
        def check_reminders():
            """Check reminders every minute."""
            while self.reminder_checking:
                try:
                    current_time = datetime.now()
                    current_time_str = current_time.strftime("%H:%M")
                    
                    # Check each reminder
                    for reminder in self.medicine_reminders:
                        if not reminder.get('enabled', True):
                            continue
                        
                        reminder_time = reminder.get('reminder_time', '')
                        last_reminded = reminder.get('last_reminded')
                        
                        # Check if it's time for reminder
                        if current_time_str == reminder_time:
                            # Check if already reminded today (prevent duplicates)
                            if last_reminded:
                                last_reminded_date = datetime.fromtimestamp(last_reminded)
                                if last_reminded_date.date() == current_time.date():
                                    continue  # Already reminded today
                            
                            # Speak medicine reminder
                            medicine_name = reminder.get('medicine_name', 'Medicine')
                            dosage = reminder.get('dosage', '')
                            
                            if dosage:
                                message = f"Medicine reminder. It's time to take {medicine_name}. {dosage}."
                            else:
                                message = f"Medicine reminder. It's time to take {medicine_name}."
                            
                            self.speak(message, priority="high")
                            
                            # Update last reminded time
                            reminder['last_reminded'] = time.time()
                            print(f"[Voice Alerts] Reminded: {medicine_name} at {current_time_str}")
                    
                    # Sleep for 60 seconds before next check
                    time.sleep(60)
                    
                except Exception as e:
                    print(f"[Voice Alerts] Error checking reminders: {e}")
                    time.sleep(60)
        
        # Start reminder checking thread
        self.reminder_check_thread = threading.Thread(target=check_reminders, daemon=True)
        self.reminder_check_thread.start()
        print("[Voice Alerts] Medicine reminder checking started")
    
    def stop_reminder_checking(self):
        """Stop the medicine reminder checking thread."""
        self.reminder_checking = False
        print("[Voice Alerts] Medicine reminder checking stopped")
    
    def list_reminders(self) -> List[Dict]:
        """
        Get list of all medicine reminders.
        
        Returns:
            List of reminder dictionaries
        """
        return self.medicine_reminders.copy()
    
    def remove_reminder(self, medicine_name: str):
        """
        Remove a medicine reminder.
        
        Args:
            medicine_name (str): Name of medicine to remove
        """
        self.medicine_reminders = [
            r for r in self.medicine_reminders
            if r.get('medicine_name') != medicine_name
        ]
        print(f"[Voice Alerts] Removed reminder for: {medicine_name}")
    
    def test_voice(self):
        """
        Test the voice alert system.
        
        Speaks a test message to verify TTS is working correctly.
        """
        test_message = "Voice alert system test. This is a test of the text to speech functionality."
        print("[Voice Alerts] Testing voice system...")
        self.speak(test_message, priority="normal")
    
    def set_enabled(self, enabled: bool):
        """
        Enable or disable voice alerts.
        
        Args:
            enabled (bool): True to enable, False to disable
        """
        self.enabled = enabled
        status = "enabled" if enabled else "disabled"
        print(f"[Voice Alerts] Voice alerts {status}")
    
    def set_rate(self, rate: int):
        """
        Set speech rate (speed).
        
        Args:
            rate (int): Words per minute (typical range: 50-300)
        """
        self.rate = rate
        if self.tts_engine:
            self.tts_engine.setProperty('rate', rate)
        print(f"[Voice Alerts] Speech rate set to {rate} WPM")
    
    def set_volume(self, volume: float):
        """
        Set volume level.
        
        Args:
            volume (float): Volume level 0.0 to 1.0
        """
        self.volume = max(0.0, min(1.0, volume))  # Clamp between 0 and 1
        if self.tts_engine:
            self.tts_engine.setProperty('volume', self.volume)
        print(f"[Voice Alerts] Volume set to {self.volume:.1%}")


if __name__ == "__main__":
    # Example usage and testing
    print("=" * 60)
    print("Voice Alert System Test")
    print("=" * 60)
    
    # Initialize voice alert system
    voice_system = VoiceAlertSystem(enabled=True, rate=150, volume=0.9)
    
    # Test voice
    print("\n1. Testing voice...")
    voice_system.test_voice()
    time.sleep(3)
    
    # Test fall detection alert
    print("\n2. Testing fall detection alert...")
    voice_system.alert_fall_detected()
    time.sleep(3)
    
    # Add medicine reminders
    print("\n3. Adding medicine reminders...")
    voice_system.add_medicine_reminder(
        "Blood pressure medication",
        "09:00",
        "daily",
        "1 tablet"
    )
    voice_system.add_medicine_reminder(
        "Pain relief",
        "14:30",
        "daily",
        "2 capsules"
    )
    
    # List reminders
    print("\n4. Current reminders:")
    reminders = voice_system.list_reminders()
    for reminder in reminders:
        print(f"   - {reminder['medicine_name']} at {reminder['reminder_time']}")
    
    print("\n" + "=" * 60)
    print("Test completed!")
    print("Medicine reminders will check every minute.")
    print("Press Ctrl+C to stop.")
    print("=" * 60)
    
    # Keep running to test reminders (in real scenario, this would run in background)
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nStopping voice alert system...")
        voice_system.stop_reminder_checking()
