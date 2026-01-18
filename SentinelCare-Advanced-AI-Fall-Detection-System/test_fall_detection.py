"""
Test Script for Rule-Based Fall Detection

This script demonstrates the rule-based fall detection functionality.
It shows how the system detects falls using three rules:
1. Sudden vertical drop
2. Posture change (upright to horizontal)
3. Post-fall inactivity

Usage:
    python test_fall_detection.py
"""

from camera_nodes.camera_node import CameraNode


def main():
    """
    Demonstrate rule-based fall detection functionality.
    
    The system will:
    1. Detect sudden vertical drops in person position
    2. Detect posture changes (upright to horizontal)
    3. Confirm fall if inactivity persists after drop
    4. Display visual alerts when fall is detected
    """
    print("=" * 70)
    print("Rule-Based Fall Detection Test")
    print("=" * 70)
    print("\nFall Detection Rules:")
    print("  1. Sudden Vertical Drop: Person moves down rapidly (>15% of frame)")
    print("  2. Posture Change: Person changes from upright to horizontal")
    print("  3. Post-Fall Inactivity: Person remains inactive for 5+ seconds")
    print("\n" + "=" * 70)
    print("\nDetection Process:")
    print("  - All three rules must be satisfied for fall detection")
    print("  - Visual indicators:")
    print("    * Red bounding box = Fall detected")
    print("    * Orange bounding box = Potential fall")
    print("    * Green bounding box = Normal")
    print("  - Alert messages displayed on screen and console")
    print("\n" + "=" * 70)
    print("\nNote:")
    print("  This uses placeholder person detection.")
    print("  In production, integrate with MediaPipe/YOLO for accurate detection.")
    print("\n" + "=" * 70)
    print("\nStarting camera node with fall detection...")
    print("Press 'q' in the video window to quit\n")
    
    # Create camera node
    # Fall detection is automatically enabled
    camera = CameraNode(
        camera_id=0,
        node_id="fall_detection_test",
        window_name="Fall Detection Test"
    )
    
    # Start streaming
    # Fall detection runs automatically in the streaming loop
    camera.start_streaming()
    
    print("\n" + "=" * 70)
    print("Test completed!")
    print("=" * 70)
    print("\nFall Detection Summary:")
    print("  - Rule-based detection: Simple and explainable")
    print("  - Multi-rule approach: Reduces false positives")
    print("  - Visual alerts: Clear indication of fall events")
    print("  - Ready for integration with pose estimation models")


if __name__ == "__main__":
    main()
