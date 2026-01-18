"""
Test Backend Integration

This script demonstrates the camera node sending events to the backend server.
Make sure the backend server is running before running this test.

Usage:
    1. Start backend server: python backend/server.py
    2. Run this script: python test_backend_integration.py
"""

from camera_nodes.camera_node import CameraNode
import time


def main():
    """
    Test camera node integration with backend server.
    """
    print("=" * 80)
    print("Backend Integration Test")
    print("=" * 80)
    print("\nThis test demonstrates:")
    print("  1. Camera node connecting to backend server")
    print("  2. Sending fall detection events")
    print("  3. Sending activity recognition events")
    print("\n" + "=" * 80)
    print("\n⚠️  IMPORTANT: Make sure the backend server is running!")
    print("   Start it with: python backend/server.py")
    print("\n" + "=" * 80 + "\n")
    
    # Wait a moment for user to read
    time.sleep(2)
    
    # Create camera node with backend enabled
    print("1. Creating camera node with backend integration...")
    camera = CameraNode(
        camera_id=0,
        node_id="test_camera_01",
        window_name="Backend Integration Test",
        enable_voice_alerts=False,  # Disable voice for testing
        backend_url="http://localhost:5000",
        enable_backend=True,
        location="Test Room 101"
    )
    
    print("\n2. Starting camera stream...")
    print("   - Fall detection events will be sent automatically when detected")
    print("   - Activity updates will be sent every 10 seconds or on change")
    print("   - Check backend server console for received events")
    print("   - Press 'q' in video window to stop\n")
    
    # Start streaming
    # Events will be sent automatically:
    # - Fall detection → when fall is detected
    # - Activity updates → when activity changes or every 10 seconds
    camera.start_streaming()
    
    print("\n" + "=" * 80)
    print("Test completed!")
    print("=" * 80)
    print("\nCheck the backend server console to see received events.")
    print("Events should appear in formatted display format.")


if __name__ == "__main__":
    main()
