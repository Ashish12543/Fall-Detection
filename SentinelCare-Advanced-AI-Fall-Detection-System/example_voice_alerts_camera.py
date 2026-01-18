"""
Example: Voice Alerts with Camera Node

This example demonstrates how to use voice alerts with the camera node,
including fall detection alerts and medicine reminders.

Usage:
    python example_voice_alerts_camera.py
"""

from camera_nodes.camera_node import CameraNode
import time


def main():
    """
    Demonstrate voice alerts integrated with camera node.
    """
    print("=" * 70)
    print("Voice Alerts with Camera Node Example")
    print("=" * 70)
    print("\nThis example demonstrates:")
    print("  1. Camera node with voice alerts enabled")
    print("  2. Automatic fall detection voice alerts")
    print("  3. Medicine reminder system")
    print("\n" + "=" * 70)
    
    # Create camera node with voice alerts enabled
    print("\n1. Creating camera node with voice alerts...")
    camera = CameraNode(
        camera_id=0,
        node_id="voice_alerts_demo",
        window_name="Voice Alerts Demo",
        enable_voice_alerts=True  # Enable voice alerts
    )
    
    # Check if voice alerts are available
    if camera.voice_alerts:
        print("   ✓ Voice alerts initialized successfully")
        
        # Add medicine reminders
        print("\n2. Adding medicine reminders...")
        camera.voice_alerts.add_medicine_reminder(
            medicine_name="Morning medication",
            reminder_time="09:00",
            frequency="daily",
            dosage="1 tablet"
        )
        camera.voice_alerts.add_medicine_reminder(
            medicine_name="Afternoon vitamins",
            reminder_time="14:00",
            frequency="daily",
            dosage="2 capsules"
        )
        camera.voice_alerts.add_medicine_reminder(
            medicine_name="Evening medication",
            reminder_time="20:00",
            frequency="daily",
            dosage="1 tablet"
        )
        
        print("   ✓ Medicine reminders added")
        print("\n   Reminders will be spoken at scheduled times:")
        reminders = camera.voice_alerts.list_reminders()
        for reminder in reminders:
            print(f"     - {reminder['medicine_name']} at {reminder['reminder_time']}")
        
        print("\n3. Starting camera stream...")
        print("   - Fall detection will trigger voice alerts automatically")
        print("   - Medicine reminders will check every minute")
        print("   - Press 'q' in the video window to stop")
        print("\n" + "=" * 70)
        
        # Start streaming
        # Voice alerts will work automatically:
        # - Fall detection → "Are you okay?" alert
        # - Medicine reminders → Spoken at scheduled times
        camera.start_streaming()
        
    else:
        print("   ✗ Voice alerts not available")
        print("   Install pyttsx3: pip install pyttsx3")
        print("\n   Starting camera without voice alerts...")
        camera.start_streaming()
    
    print("\n" + "=" * 70)
    print("Example completed!")
    print("=" * 70)


if __name__ == "__main__":
    main()
