"""
Alert Escalation System

This module implements intelligent alert escalation logic that escalates alerts
based on:
- No response from caregivers
- Fall severity (confidence, multiple indicators)
- Repeated missed medicines
- Time-based escalation

Author: [Your Name]
Date: [Current Date]
Project: Smart Elderly Care System - Final Year Project
"""

import time
from typing import Dict, List, Optional
from datetime import datetime, timedelta
from enum import Enum


class EscalationLevel(Enum):
    """Escalation levels for alerts."""
    LEVEL_1_PRIMARY = "level_1_primary"      # Primary caregiver
    LEVEL_2_SECONDARY = "level_2_secondary"   # Secondary caregiver/backup
    LEVEL_3_EMERGENCY = "level_3_emergency"  # Emergency services/authorities


class AlertType(Enum):
    """Types of alerts that can be escalated."""
    FALL_DETECTION = "fall_detection"
    MISSED_MEDICINE = "missed_medicine"
    EXTENDED_INACTIVITY = "extended_inactivity"
    SYSTEM_ALERT = "system_alert"


class AlertEscalationSystem:
    """
    Alert escalation system that manages alert escalation based on:
    - Response time (no response triggers escalation)
    - Fall severity (high severity escalates faster)
    - Repeated missed medicines (pattern detection)
    - Time-based escalation (automatic escalation after timeout)
    
    Escalation Levels:
    - Level 1: Primary caregiver (initial alert)
    - Level 2: Secondary caregiver/backup (if no response)
    - Level 3: Emergency services (critical situations or no response)
    """
    
    def __init__(self, phone_notifier):
        """
        Initialize alert escalation system.
        
        Args:
            phone_notifier: Phone notification service instance
        """
        self.phone_notifier = phone_notifier
        
        # Escalation configuration
        self.escalation_timeouts = {
            EscalationLevel.LEVEL_1_PRIMARY: 300,    # 5 minutes
            EscalationLevel.LEVEL_2_SECONDARY: 600,  # 10 minutes (total)
            EscalationLevel.LEVEL_3_EMERGENCY: 900   # 15 minutes (total)
        }
        
        # Fall severity thresholds
        self.HIGH_SEVERITY_THRESHOLD = 0.8   # Confidence >= 0.8 = high severity
        self.MEDIUM_SEVERITY_THRESHOLD = 0.6  # Confidence >= 0.6 = medium severity
        
        # Repeated missed medicine thresholds
        self.MISSED_MEDICINE_WARNING_COUNT = 2    # 2 missed doses = warning
        self.MISSED_MEDICINE_CRITICAL_COUNT = 3   # 3+ missed doses = critical
        
        # Active alerts being tracked for escalation
        # Key: alert_id, Value: alert data with escalation info
        self.active_alerts: Dict[str, Dict] = {}
        
        # Alert history for pattern detection
        self.alert_history: List[Dict] = []
        self.max_history = 1000  # Keep last 1000 alerts
        
        # Caregiver response tracking
        # Key: alert_id, Value: response timestamp
        self.alert_responses: Dict[str, float] = {}
        
        # Escalation thread
        self.escalation_thread: Optional[threading.Thread] = None
        self.escalation_running = False
        
        print("[Alert Escalation] System initialized")
        print(f"[Alert Escalation] Escalation timeouts: Level 1={self.escalation_timeouts[EscalationLevel.LEVEL_1_PRIMARY]}s, "
              f"Level 2={self.escalation_timeouts[EscalationLevel.LEVEL_2_SECONDARY]}s, "
              f"Level 3={self.escalation_timeouts[EscalationLevel.LEVEL_3_EMERGENCY]}s")
    
    def create_alert(self, alert_type: AlertType, alert_data: Dict, 
                    severity: str = "medium") -> str:
        """
        Create a new alert and start escalation tracking.
        
        This method:
        1. Creates alert entry with escalation tracking
        2. Sends initial alert to Level 1 (primary caregiver)
        3. Starts escalation timer
        4. Determines initial escalation level based on severity
        
        Args:
            alert_type (AlertType): Type of alert
            alert_data (dict): Alert data (fall detection, missed medicine, etc.)
            severity (str): Alert severity ("low", "medium", "high", "critical")
        
        Returns:
            str: Alert ID for tracking
        """
        alert_id = f"{alert_type.value}_{int(time.time())}"
        current_time = time.time()
        
        # Determine initial escalation level based on severity
        initial_level = self._determine_initial_level(alert_type, alert_data, severity)
        
        # Create alert entry
        alert = {
            "alert_id": alert_id,
            "alert_type": alert_type.value,
            "alert_data": alert_data,
            "severity": severity,
            "created_at": current_time,
            "current_level": initial_level.value,
            "escalated_at": {},
            "responded": False,
            "response_time": None,
            "escalation_complete": False
        }
        
        # Add to active alerts
        self.active_alerts[alert_id] = alert
        
        # Add to history (include alert_data for medicine name tracking)
        self.alert_history.append({
            "alert_id": alert_id,
            "alert_type": alert_type.value,
            "timestamp": datetime.fromtimestamp(current_time).isoformat(),
            "severity": severity,
            "alert_data": alert_data.copy()  # Store alert data for pattern detection
        })
        if len(self.alert_history) > self.max_history:
            self.alert_history.pop(0)
        
        # Send initial alert
        self._send_alert(alert_id, initial_level)
        
        # Start escalation monitoring if not running
        if not self.escalation_running:
            self.start_escalation_monitoring()
        
        print(f"[Alert Escalation] Alert created: {alert_id}")
        print(f"[Alert Escalation]   Type: {alert_type.value}")
        print(f"[Alert Escalation]   Severity: {severity}")
        print(f"[Alert Escalation]   Initial Level: {initial_level.value}")
        
        return alert_id
    
    def _determine_initial_level(self, alert_type: AlertType, 
                                 alert_data: Dict, severity: str) -> EscalationLevel:
        """
        Determine initial escalation level based on alert type and severity.
        
        Logic:
        - Critical severity or high-confidence fall → Level 2 or 3
        - Repeated missed medicines → Level 2
        - Normal alerts → Level 1
        
        Args:
            alert_type: Type of alert
            alert_data: Alert data
            severity: Alert severity
        
        Returns:
            EscalationLevel: Initial escalation level
        """
        # Critical severity always starts at Level 2
        if severity == "critical":
            return EscalationLevel.LEVEL_2_SECONDARY
        
        # High severity fall detection → Level 2
        if alert_type == AlertType.FALL_DETECTION:
            confidence = alert_data.get('confidence', 0.0)
            if confidence >= self.HIGH_SEVERITY_THRESHOLD:
                return EscalationLevel.LEVEL_2_SECONDARY
            
            # Multiple indicators → higher initial level
            drop_detected = alert_data.get('drop_detected', False)
            posture_changed = alert_data.get('posture_changed', False)
            inactivity_detected = alert_data.get('inactivity_detected', False)
            
            if drop_detected and posture_changed and inactivity_detected:
                return EscalationLevel.LEVEL_2_SECONDARY
        
        # Repeated missed medicines → Level 2
        if alert_type == AlertType.MISSED_MEDICINE:
            medicine_name = alert_data.get('medicine_name', '')
            recent_misses = self._count_recent_misses(medicine_name)
            
            if recent_misses >= self.MISSED_MEDICINE_CRITICAL_COUNT:
                return EscalationLevel.LEVEL_3_EMERGENCY
            elif recent_misses >= self.MISSED_MEDICINE_WARNING_COUNT:
                return EscalationLevel.LEVEL_2_SECONDARY
        
        # Default: Level 1 (primary caregiver)
        return EscalationLevel.LEVEL_1_PRIMARY
    
    def _count_recent_misses(self, medicine_name: str, hours: int = 24) -> int:
        """
        Count recent missed doses for a medicine.
        
        Args:
            medicine_name: Name of medicine
            hours: Time window in hours (default: 24 hours)
        
        Returns:
            int: Number of missed doses in time window
        """
        cutoff_time = time.time() - (hours * 3600)
        count = 0
        
        # Check active alerts first
        for alert_id, alert in self.active_alerts.items():
            if alert.get('alert_type') == AlertType.MISSED_MEDICINE.value:
                alert_data = alert.get('alert_data', {})
                if alert_data.get('medicine_name') == medicine_name:
                    created_at = alert.get('created_at', 0)
                    if created_at >= cutoff_time:
                        count += 1
        
        # Check history
        for alert in self.alert_history:
            if (alert.get('alert_type') == AlertType.MISSED_MEDICINE.value and
                alert.get('timestamp')):
                try:
                    alert_time = datetime.fromisoformat(alert['timestamp']).timestamp()
                    if alert_time >= cutoff_time:
                        # Check medicine name from stored alert data if available
                        alert_data = alert.get('alert_data', {})
                        if alert_data.get('medicine_name') == medicine_name:
                            count += 1
                except:
                    pass
        
        return count
    
    def _send_alert(self, alert_id: str, level: EscalationLevel):
        """
        Send alert at specified escalation level.
        
        Args:
            alert_id: Alert identifier
            level: Escalation level
        """
        if alert_id not in self.active_alerts:
            return
        
        alert = self.active_alerts[alert_id]
        alert_data = alert['alert_data']
        alert_type = AlertType(alert['alert_type'])
        
        # Update escalation tracking
        alert['current_level'] = level.value
        alert['escalated_at'][level.value] = time.time()
        
        # Format alert message based on type and level
        if alert_type == AlertType.FALL_DETECTION:
            message = self._format_fall_alert(alert_data, level)
        elif alert_type == AlertType.MISSED_MEDICINE:
            message = self._format_missed_medicine_alert(alert_data, level)
        else:
            message = self._format_generic_alert(alert_data, level)
        
        # Send notification based on level
        if level == EscalationLevel.LEVEL_1_PRIMARY:
            # Send to primary caregivers
            if self.phone_notifier:
                self.phone_notifier.send_sms_simulation(
                    self.phone_notifier.caregiver_phones[0] if self.phone_notifier.caregiver_phones else "+1-555-0100",
                    message,
                    alert_data
                )
        
        elif level == EscalationLevel.LEVEL_2_SECONDARY:
            # Send to secondary caregivers
            print(f"[Alert Escalation] ⚠️  ESCALATING to Level 2 (Secondary Caregivers)")
            if self.phone_notifier and len(self.phone_notifier.caregiver_phones) > 1:
                for phone in self.phone_notifier.caregiver_phones[1:]:
                    self.phone_notifier.send_sms_simulation(phone, message, alert_data)
        
        elif level == EscalationLevel.LEVEL_3_EMERGENCY:
            # Send to all caregivers + emergency services
            print(f"[Alert Escalation] 🚨 ESCALATING to Level 3 (EMERGENCY)")
            if self.phone_notifier:
                # Send to all caregivers
                for phone in self.phone_notifier.caregiver_phones:
                    self.phone_notifier.send_sms_simulation(phone, message, alert_data)
            
            # In production, this would also call emergency services
            print(f"[Alert Escalation] 🚨 EMERGENCY SERVICES would be contacted here")
            print(f"[Alert Escalation]    (Simulated - no actual emergency call)")
    
    def _format_fall_alert(self, alert_data: Dict, level: EscalationLevel) -> str:
        """Format fall detection alert message."""
        node_id = alert_data.get('node_id', 'Unknown')
        location = alert_data.get('location', 'Unknown')
        confidence = alert_data.get('confidence', 0.0)
        timestamp = alert_data.get('server_timestamp', datetime.now().isoformat())
        
        severity_indicator = "🚨" if level == EscalationLevel.LEVEL_3_EMERGENCY else "⚠️"
        level_text = {
            EscalationLevel.LEVEL_1_PRIMARY: "ALERT",
            EscalationLevel.LEVEL_2_SECONDARY: "ESCALATED ALERT",
            EscalationLevel.LEVEL_3_EMERGENCY: "EMERGENCY ALERT"
        }[level]
        
        message = (
            f"{severity_indicator} FALL DETECTION {level_text} {severity_indicator}\n\n"
            f"Location: {location}\n"
            f"Camera: {node_id}\n"
            f"Confidence: {confidence:.0%}\n"
            f"Time: {timestamp}\n\n"
        )
        
        if level == EscalationLevel.LEVEL_3_EMERGENCY:
            message += "URGENT: No response received. Emergency services may be contacted.\n"
        elif level == EscalationLevel.LEVEL_2_SECONDARY:
            message += "Escalated: No response from primary caregiver.\n"
        
        message += "Please respond immediately."
        
        return message
    
    def _format_missed_medicine_alert(self, alert_data: Dict, level: EscalationLevel) -> str:
        """Format missed medicine alert message."""
        medicine_name = alert_data.get('medicine_name', 'Medicine')
        dosage = alert_data.get('dosage', '')
        scheduled_time = alert_data.get('scheduled_time', 'Unknown')
        
        severity_indicator = "🚨" if level == EscalationLevel.LEVEL_3_EMERGENCY else "⚠️"
        level_text = {
            EscalationLevel.LEVEL_1_PRIMARY: "MISSED DOSE",
            EscalationLevel.LEVEL_2_SECONDARY: "REPEATED MISSED DOSE",
            EscalationLevel.LEVEL_3_EMERGENCY: "CRITICAL: MULTIPLE MISSED DOSES"
        }[level]
        
        message = (
            f"{severity_indicator} {level_text} {severity_indicator}\n\n"
            f"Medicine: {medicine_name}\n"
        )
        
        if dosage:
            message += f"Dosage: {dosage}\n"
        
        message += f"Scheduled Time: {scheduled_time}\n\n"
        
        if level == EscalationLevel.LEVEL_3_EMERGENCY:
            message += "CRITICAL: Multiple missed doses detected. Immediate attention required.\n"
        elif level == EscalationLevel.LEVEL_2_SECONDARY:
            message += "Warning: Repeated missed doses. Please check on resident.\n"
        
        message += "Please respond immediately."
        
        return message
    
    def _format_generic_alert(self, alert_data: Dict, level: EscalationLevel) -> str:
        """Format generic alert message."""
        return f"Alert: {alert_data.get('message', 'System alert')}"
    
    def record_response(self, alert_id: str):
        """
        Record that a caregiver responded to an alert.
        
        This stops escalation for this alert.
        
        Args:
            alert_id: Alert identifier
        """
        if alert_id not in self.active_alerts:
            return False
        
        alert = self.active_alerts[alert_id]
        
        if alert['responded']:
            return True  # Already responded
        
        alert['responded'] = True
        alert['response_time'] = time.time()
        
        # Calculate response time
        created_at = alert.get('created_at', 0)
        response_time = alert['response_time'] - created_at
        
        print(f"[Alert Escalation] ✓ Response received for alert: {alert_id}")
        print(f"[Alert Escalation]   Response time: {response_time:.1f} seconds")
        print(f"[Alert Escalation]   Escalation stopped")
        
        # Remove from active alerts (no longer needs escalation)
        del self.active_alerts[alert_id]
        
        return True
    
    def start_escalation_monitoring(self):
        """
        Start background thread to monitor and escalate alerts.
        
        This thread continuously checks active alerts and escalates them
        if no response is received within timeout periods.
        """
        if self.escalation_running:
            return
        
        self.escalation_running = True
        
        def escalation_loop():
            """Main escalation monitoring loop."""
            print("[Alert Escalation] Escalation monitoring started")
            
            while self.escalation_running:
                try:
                    current_time = time.time()
                    
                    # Check each active alert for escalation
                    for alert_id, alert in list(self.active_alerts.items()):
                        if alert.get('responded', False):
                            continue  # Already responded
                        
                        if alert.get('escalation_complete', False):
                            continue  # Already escalated to max level
                        
                        # Check if escalation needed
                        self._check_escalation(alert_id, current_time)
                    
                    # Sleep for 30 seconds before next check
                    time.sleep(30)
                    
                except Exception as e:
                    print(f"[Alert Escalation] Error in escalation loop: {e}")
                    time.sleep(30)
        
        # Start escalation thread
        self.escalation_thread = threading.Thread(target=escalation_loop, daemon=True)
        self.escalation_thread.start()
    
    def _check_escalation(self, alert_id: str, current_time: float):
        """
        Check if alert needs escalation and escalate if necessary.
        
        Escalation Logic:
        1. Level 1 → Level 2: After LEVEL_1 timeout with no response
        2. Level 2 → Level 3: After LEVEL_2 timeout with no response
        3. Level 3: Maximum level, no further escalation
        
        Args:
            alert_id: Alert identifier
            current_time: Current timestamp
        """
        if alert_id not in self.active_alerts:
            return
        
        alert = self.active_alerts[alert_id]
        
        if alert.get('responded', False):
            return  # Already responded
        
        current_level = EscalationLevel(alert['current_level'])
        created_at = alert.get('created_at', current_time)
        elapsed_time = current_time - created_at
        
        # Check escalation to Level 2
        if current_level == EscalationLevel.LEVEL_1_PRIMARY:
            timeout = self.escalation_timeouts[EscalationLevel.LEVEL_1_PRIMARY]
            if elapsed_time >= timeout:
                print(f"[Alert Escalation] Escalating {alert_id} to Level 2")
                self._send_alert(alert_id, EscalationLevel.LEVEL_2_SECONDARY)
        
        # Check escalation to Level 3
        elif current_level == EscalationLevel.LEVEL_2_SECONDARY:
            timeout = self.escalation_timeouts[EscalationLevel.LEVEL_2_SECONDARY]
            if elapsed_time >= timeout:
                print(f"[Alert Escalation] Escalating {alert_id} to Level 3 (EMERGENCY)")
                self._send_alert(alert_id, EscalationLevel.LEVEL_3_EMERGENCY)
                alert['escalation_complete'] = True
        
        # Level 3: Check for immediate escalation based on severity
        elif current_level == EscalationLevel.LEVEL_3_EMERGENCY:
            # Already at max level
            alert['escalation_complete'] = True
    
    def stop_escalation_monitoring(self):
        """Stop escalation monitoring thread."""
        self.escalation_running = False
        print("[Alert Escalation] Escalation monitoring stopped")
    
    def get_active_alerts(self) -> List[Dict]:
        """Get list of active alerts being tracked."""
        return list(self.active_alerts.values())
    
    def get_alert_status(self, alert_id: str) -> Optional[Dict]:
        """Get status of a specific alert."""
        return self.active_alerts.get(alert_id)


if __name__ == "__main__":
    """
    Test the alert escalation system.
    """
    import threading
    
    print("=" * 80)
    print("Alert Escalation System - Test")
    print("=" * 80)
    
    from notifications.phone_notification import SimulatedPhoneNotification
    
    # Initialize phone notifications
    phone_notifier = SimulatedPhoneNotification(enabled=True)
    
    # Initialize escalation system
    escalation = AlertEscalationSystem(phone_notifier)
    
    # Test fall detection alert
    print("\n1. Creating fall detection alert...")
    fall_alert_data = {
        "node_id": "camera_01",
        "location": "Room 101",
        "confidence": 0.92,
        "server_timestamp": datetime.now().isoformat(),
        "drop_detected": True,
        "posture_changed": True,
        "inactivity_detected": True
    }
    alert_id = escalation.create_alert(
        AlertType.FALL_DETECTION,
        fall_alert_data,
        severity="high"
    )
    
    print(f"\nAlert ID: {alert_id}")
    print("Escalation will occur if no response received:")
    print(f"  - Level 1 → Level 2: After {escalation.escalation_timeouts[EscalationLevel.LEVEL_1_PRIMARY]}s")
    print(f"  - Level 2 → Level 3: After {escalation.escalation_timeouts[EscalationLevel.LEVEL_2_SECONDARY]}s")
    
    print("\n" + "=" * 80)
    print("Escalation monitoring is running.")
    print("Use escalation.record_response(alert_id) to simulate response.")
    print("=" * 80)
