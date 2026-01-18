"""
Example Usage Script

This script demonstrates how to use the Smart Elderly Care System components.
Run this to see how the system works together.
"""

from camera_nodes.camera_node import CameraNode
from backend.database import Database
from notifications.notification_service import NotificationService
from config import config


def example_camera_node():
    """Example: Initialize and use a camera node."""
    print("\n=== Camera Node Example ===")
    
    # Create camera node
    camera = CameraNode(camera_id=0, node_id="camera_01")
    
    # Initialize camera
    if camera.initialize():
        print("✓ Camera initialized successfully")
        
        # Capture a frame (example)
        frame = camera.capture_frame()
        if frame is not None:
            print("✓ Frame captured successfully")
            
            # Process frame for fall detection
            result = camera.process_frame(frame)
            print(f"  Detection result: {result}")
        else:
            print("✗ Failed to capture frame")
    else:
        print("✗ Camera initialization failed")
    
    camera.stop_streaming()


def example_database():
    """Example: Use the database to store and retrieve events."""
    print("\n=== Database Example ===")
    
    # Initialize database
    db = Database()
    
    # Register a camera node
    db.register_camera_node("camera_01", "Room 101")
    print("✓ Camera node registered")
    
    # Insert a detection event
    from datetime import datetime
    event = {
        "node_id": "camera_01",
        "timestamp": datetime.now().timestamp(),
        "fall_detected": False,
        "confidence": 0.5,
        "location": "Room 101"
    }
    event_id = db.insert_detection_event(event)
    print(f"✓ Detection event inserted (ID: {event_id})")
    
    # Retrieve events
    events = db.get_detection_events(limit=5)
    print(f"✓ Retrieved {len(events)} events")
    
    # Close database
    db.close()


def example_notifications():
    """Example: Send notifications."""
    print("\n=== Notifications Example ===")
    
    # Initialize notification service
    service = NotificationService()
    
    # Note: In a real scenario, you would add actual notification channels
    # For example:
    # email = EmailNotification(
    #     smtp_server=config.SMTP_SERVER,
    #     smtp_port=config.SMTP_PORT,
    #     username=config.SMTP_USERNAME,
    #     password=config.SMTP_PASSWORD
    # )
    # service.add_channel(email)
    
    print("✓ Notification service initialized")
    print("  (Add notification channels in production)")
    
    # Example detection data
    detection = {
        "node_id": "camera_01",
        "location": "Room 101",
        "server_timestamp": "2025-01-01T12:00:00",
        "fall_detected": True
    }
    
    recipients = ["caregiver@example.com"]
    print(f"  Would send alert to: {recipients}")
    # service.send_fall_alert(detection, recipients)


def example_configuration():
    """Example: Access configuration settings."""
    print("\n=== Configuration Example ===")
    
    print(f"Server Host: {config.SERVER_HOST}")
    print(f"Server Port: {config.SERVER_PORT}")
    print(f"Fall Detection Threshold: {config.FALL_DETECTION_THRESHOLD}")
    print(f"Default Camera ID: {config.DEFAULT_CAMERA_ID}")
    
    # Get camera node config
    node_config = config.get_camera_node_config("camera_01")
    if node_config:
        print(f"\nCamera Node Config:")
        print(f"  Location: {node_config.get('location')}")
        print(f"  Enabled: {node_config.get('enabled')}")


def main():
    """Run all examples."""
    print("=" * 60)
    print("Smart Elderly Care System - Example Usage")
    print("=" * 60)
    
    # Run examples
    example_configuration()
    example_database()
    example_notifications()
    # example_camera_node()  # Uncomment if you have a camera connected
    
    print("\n" + "=" * 60)
    print("Examples completed!")
    print("=" * 60)
    print("\nTo start the system:")
    print("  Backend:  python main.py --mode backend")
    print("  Camera:   python main.py --mode camera --node-id camera_01")


if __name__ == "__main__":
    main()
