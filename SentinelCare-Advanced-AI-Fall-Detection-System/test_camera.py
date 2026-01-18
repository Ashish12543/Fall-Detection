"""
Test Script for Camera Node

Simple test script to verify camera node functionality.
Run this to test webcam access and live feed display.

Usage:
    python test_camera.py
"""

from camera_nodes.camera_node import CameraNode


def main():
    """
    Main test function.
    
    Creates a camera node and starts streaming to verify:
    - Camera initialization
    - Frame capture
    - Live display
    """
    print("Testing Camera Node...")
    print("-" * 50)
    
    # Create camera node instance
    # Using default camera (ID 0) - usually the built-in webcam
    camera_node = CameraNode(
        camera_id=0,                    # Camera device ID
        node_id="test_camera_01",      # Unique node identifier
        window_name="Test Camera Feed" # Window title
    )
    
    # Start streaming - this will display live feed
    # Press 'q' in the video window to stop
    camera_node.start_streaming()
    
    print("\nTest completed!")


if __name__ == "__main__":
    main()
