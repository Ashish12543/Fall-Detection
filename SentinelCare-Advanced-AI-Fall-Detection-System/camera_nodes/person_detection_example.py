"""
Person Detection Example

This script demonstrates the person detection placeholder functionality.
It shows how the detect_person() method works and how it will be
replaced with MediaPipe or YOLO in the future.

⚠️ NOTE: This uses a PLACEHOLDER implementation that always detects
a person in the center of the frame. Replace detect_person() with
actual detection logic when integrating MediaPipe or YOLO.
"""

from camera_nodes.camera_node import CameraNode


def main():
    """
    Demonstrate person detection placeholder functionality.
    
    This example:
    1. Creates a camera node
    2. Starts video streaming
    3. Shows person detection visualization (bounding boxes)
    4. Displays placeholder warning messages
    """
    print("=" * 70)
    print("Person Detection Placeholder Demo")
    print("=" * 70)
    print("\n⚠️  IMPORTANT: This uses a PLACEHOLDER person detection function")
    print("   that always assumes a person is detected in the center.")
    print("\n   Future implementation will use:")
    print("   - MediaPipe Pose/BlazePose for pose estimation")
    print("   - YOLO (You Only Look Once) for object detection")
    print("   - OpenPose for multi-person pose estimation")
    print("\n" + "=" * 70)
    print("\nStarting camera node with person detection...")
    print("Press 'q' in the video window to quit\n")
    
    # Create camera node
    camera = CameraNode(
        camera_id=0,
        node_id="person_detection_demo",
        window_name="Person Detection (PLACEHOLDER)"
    )
    
    # Start streaming - person detection will run automatically
    # The detect_person() method is called in the streaming loop
    camera.start_streaming()
    
    print("\n" + "=" * 70)
    print("Demo completed!")
    print("=" * 70)


if __name__ == "__main__":
    main()
