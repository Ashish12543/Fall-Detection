"""
Test Script for Activity Recognition

This script demonstrates the rule-based activity recognition functionality.
It shows how the system classifies activities into C1 (Sleeping), C2 (Idle), 
and C3 (Active) based on movement and inactivity duration.

Usage:
    python test_activity_recognition.py
"""

from camera_nodes.camera_node import CameraNode


def main():
    """
    Demonstrate activity recognition functionality.
    
    The system will:
    1. Detect movement between frames
    2. Track inactivity duration
    3. Classify activity into C1, C2, or C3
    4. Display classification on video feed
    """
    print("=" * 70)
    print("Activity Recognition Test")
    print("=" * 70)
    print("\nActivity Classification:")
    print("  C1 - Sleeping: ≥ 5 minutes of inactivity")
    print("  C2 - Idle: 30 seconds to 5 minutes of inactivity")
    print("  C3 - Active: Movement detected within 30 seconds")
    print("\n" + "=" * 70)
    print("\nInstructions:")
    print("  1. Move around → Should show C3 (Active)")
    print("  2. Sit still for 30+ seconds → Should transition to C2 (Idle)")
    print("  3. Remain inactive for 5+ minutes → Should transition to C1 (Sleeping)")
    print("  4. Press 'q' in the video window to quit")
    print("\n" + "=" * 70)
    print("\nStarting camera node with activity recognition...\n")
    
    # Create camera node
    # Activity recognition is automatically enabled
    camera = CameraNode(
        camera_id=0,
        node_id="activity_recognition_test",
        window_name="Activity Recognition Test"
    )
    
    # Start streaming
    # Activity recognition runs automatically in the streaming loop
    camera.start_streaming()
    
    print("\n" + "=" * 70)
    print("Test completed!")
    print("=" * 70)


if __name__ == "__main__":
    main()
