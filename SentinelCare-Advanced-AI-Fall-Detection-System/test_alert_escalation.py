"""
Test Alert Escalation System

This script demonstrates the alert escalation system with:
- Fall detection escalation based on severity
- Missed medicine escalation based on repeated misses
- Time-based escalation (no response)
- Response tracking

Usage:
    python test_alert_escalation.py
"""

from notifications.alert_escalation import AlertEscalationSystem, AlertType, EscalationLevel
from notifications.phone_notification import SimulatedPhoneNotification
import time
from datetime import datetime


def main():
    """
    Demonstrate alert escalation functionality.
    """
    print("=" * 80)
    print("Alert Escalation System - Test")
    print("=" * 80)
    print("\nThis test demonstrates:")
    print("  1. Fall detection escalation (based on severity)")
    print("  2. Missed medicine escalation (based on repeated misses)")
    print("  3. Time-based escalation (no response)")
    print("  4. Response tracking")
    print("\n" + "=" * 80 + "\n")
    
    # Initialize phone notifications
    print("1. Initializing phone notification system...")
    phone_notifier = SimulatedPhoneNotification(enabled=True)
    
    # Initialize escalation system
    print("2. Initializing alert escalation system...")
    escalation = AlertEscalationSystem(phone_notifier)
    
    # Test 1: Fall detection with high severity
    print("\n" + "=" * 80)
    print("TEST 1: Fall Detection - High Severity")
    print("=" * 80)
    
    fall_alert_data = {
        "node_id": "camera_01",
        "location": "Room 101",
        "confidence": 0.92,
        "server_timestamp": datetime.now().isoformat(),
        "drop_detected": True,
        "posture_changed": True,
        "inactivity_detected": True
    }
    
    alert_id_1 = escalation.create_alert(
        AlertType.FALL_DETECTION,
        fall_alert_data,
        severity="high"
    )
    
    print(f"\nAlert ID: {alert_id_1}")
    print("High severity fall → Starts at Level 2")
    print("Escalation timeline:")
    print(f"  - Level 2 → Level 3: After {escalation.escalation_timeouts[EscalationLevel.LEVEL_2_SECONDARY]}s")
    
    # Test 2: Missed medicine - first miss
    print("\n" + "=" * 80)
    print("TEST 2: Missed Medicine - First Miss")
    print("=" * 80)
    
    missed_medicine_data_1 = {
        "medicine_name": "Blood pressure medication",
        "dosage": "1 tablet",
        "scheduled_time": "09:00",
        "missed_at": datetime.now().isoformat()
    }
    
    alert_id_2 = escalation.create_alert(
        AlertType.MISSED_MEDICINE,
        missed_medicine_data_1,
        severity="medium"
    )
    
    print(f"\nAlert ID: {alert_id_2}")
    print("First missed dose → Starts at Level 1")
    print("Escalation timeline:")
    print(f"  - Level 1 → Level 2: After {escalation.escalation_timeouts[EscalationLevel.LEVEL_1_PRIMARY]}s")
    print(f"  - Level 2 → Level 3: After {escalation.escalation_timeouts[EscalationLevel.LEVEL_2_SECONDARY]}s")
    
    # Test 3: Missed medicine - repeated misses (simulate)
    print("\n" + "=" * 80)
    print("TEST 3: Missed Medicine - Repeated Misses")
    print("=" * 80)
    
    # Simulate multiple misses by adding to history
    for i in range(2):
        missed_data = {
            "medicine_name": "Pain relief",
            "dosage": "2 capsules",
            "scheduled_time": f"{9+i}:00",
            "missed_at": datetime.now().isoformat()
        }
        escalation.alert_history.append({
            "alert_id": f"test_{i}",
            "alert_type": AlertType.MISSED_MEDICINE.value,
            "timestamp": datetime.now().isoformat(),
            "severity": "medium",
            "alert_data": missed_data
        })
    
    missed_medicine_data_3 = {
        "medicine_name": "Pain relief",
        "dosage": "2 capsules",
        "scheduled_time": "11:00",
        "missed_at": datetime.now().isoformat()
    }
    
    alert_id_3 = escalation.create_alert(
        AlertType.MISSED_MEDICINE,
        missed_medicine_data_3,
        severity="high"  # High because of repeated misses
    )
    
    print(f"\nAlert ID: {alert_id_3}")
    print("3rd missed dose → Starts at Level 2 (repeated misses)")
    print("Escalation timeline:")
    print(f"  - Level 2 → Level 3: After {escalation.escalation_timeouts[EscalationLevel.LEVEL_2_SECONDARY]}s")
    
    # Show active alerts
    print("\n" + "=" * 80)
    print("Active Alerts:")
    print("=" * 80)
    active = escalation.get_active_alerts()
    for alert in active:
        print(f"\n  Alert ID: {alert['alert_id']}")
        print(f"  Type: {alert['alert_type']}")
        print(f"  Severity: {alert['severity']}")
        print(f"  Current Level: {alert['current_level']}")
        print(f"  Responded: {alert['responded']}")
    
    # Test response
    print("\n" + "=" * 80)
    print("TEST 4: Simulating Response")
    print("=" * 80)
    print(f"\nSimulating response to alert {alert_id_2}...")
    escalation.record_response(alert_id_2)
    
    print("\n" + "=" * 80)
    print("Escalation monitoring is running.")
    print("Alerts will escalate automatically if no response received.")
    print("=" * 80)
    print("\nPress Ctrl+C to stop monitoring...\n")
    
    try:
        # Monitor escalation
        while True:
            time.sleep(10)
            
            active = escalation.get_active_alerts()
            if active:
                print(f"\n[Status] Active alerts: {len(active)}")
                for alert in active:
                    alert_id = alert['alert_id']
                    current_level = alert['current_level']
                    created_at = alert.get('created_at', 0)
                    elapsed = time.time() - created_at
                    print(f"  - {alert_id[:20]}... | Level: {current_level} | Elapsed: {elapsed:.0f}s")
    
    except KeyboardInterrupt:
        print("\n\nStopping escalation monitoring...")
        escalation.stop_escalation_monitoring()
        print("Test completed!")


if __name__ == "__main__":
    main()
