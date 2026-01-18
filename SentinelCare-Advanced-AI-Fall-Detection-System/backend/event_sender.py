"""
Event Sender Utility

This module provides a utility script to send test events to the backend server.
Useful for testing the server without running actual camera nodes.

Usage:
    python backend/event_sender.py
"""

import requests
import time
import json
from datetime import datetime


def send_fall_detection_event(server_url: str = "http://localhost:5000"):
    """
    Send a test fall detection event to the backend server.
    
    Args:
        server_url: Base URL of the backend server
    """
    event_data = {
        "node_id": "camera_01",
        "timestamp": time.time(),
        "fall_detected": True,
        "confidence": 0.85,
        "location": "room_101",
        "reason": "Drop + Posture change + Inactivity",
        "drop_detected": True,
        "posture_changed": True,
        "inactivity_detected": True
    }
    
    try:
        response = requests.post(
            f"{server_url}/api/detections",
            json=event_data,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            print(f"✓ Fall detection event sent successfully")
            print(f"  Response: {response.json()}")
        else:
            print(f"✗ Error sending event: {response.status_code}")
            print(f"  Response: {response.text}")
            
    except requests.exceptions.ConnectionError:
        print(f"✗ Error: Could not connect to server at {server_url}")
        print("  Make sure the backend server is running!")
    except Exception as e:
        print(f"✗ Error: {e}")


def send_activity_event(server_url: str = "http://localhost:5000"):
    """
    Send a test activity recognition event.
    
    Args:
        server_url: Base URL of the backend server
    """
    event_data = {
        "node_id": "camera_01",
        "timestamp": time.time(),
        "event_type": "activity",
        "activity_class": "C2",
        "activity_name": "Idle",
        "inactivity_duration": 45.5,
        "movement_detected": False
    }
    
    try:
        response = requests.post(
            f"{server_url}/api/detections",
            json=event_data,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            print(f"✓ Activity event sent successfully")
        else:
            print(f"✗ Error: {response.status_code}")
            
    except requests.exceptions.ConnectionError:
        print(f"✗ Error: Could not connect to server at {server_url}")
    except Exception as e:
        print(f"✗ Error: {e}")


def send_person_detection_event(server_url: str = "http://localhost:5000"):
    """
    Send a test person detection event.
    
    Args:
        server_url: Base URL of the backend server
    """
    event_data = {
        "node_id": "camera_01",
        "timestamp": time.time(),
        "event_type": "person_detection",
        "person_detected": True,
        "confidence": 0.92,
        "num_persons": 1,
        "location": "room_101"
    }
    
    try:
        response = requests.post(
            f"{server_url}/api/detections",
            json=event_data,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            print(f"✓ Person detection event sent successfully")
        else:
            print(f"✗ Error: {response.status_code}")
            
    except requests.exceptions.ConnectionError:
        print(f"✗ Error: Could not connect to server at {server_url}")
    except Exception as e:
        print(f"✗ Error: {e}")


def main():
    """
    Main function to demonstrate sending test events.
    """
    print("=" * 80)
    print("Backend Server - Event Sender Test")
    print("=" * 80)
    print("\nThis script sends test events to the backend server.")
    print("Make sure the backend server is running before using this script.")
    print("\n" + "=" * 80 + "\n")
    
    server_url = "http://localhost:5000"
    
    # Test health check
    print("1. Testing server health...")
    try:
        response = requests.get(f"{server_url}/health")
        if response.status_code == 200:
            print(f"   ✓ Server is healthy")
            print(f"   {response.json()}")
        else:
            print(f"   ✗ Server health check failed")
            return
    except requests.exceptions.ConnectionError:
        print(f"   ✗ Cannot connect to server at {server_url}")
        print(f"   Please start the backend server first:")
        print(f"   python backend/server.py")
        return
    
    print("\n2. Sending test events...\n")
    
    # Send different types of events
    print("   a) Fall detection event:")
    send_fall_detection_event(server_url)
    time.sleep(1)
    
    print("\n   b) Activity recognition event:")
    send_activity_event(server_url)
    time.sleep(1)
    
    print("\n   c) Person detection event:")
    send_person_detection_event(server_url)
    
    print("\n" + "=" * 80)
    print("Test events sent!")
    print("Check the backend server console for event monitoring output.")
    print("=" * 80)


if __name__ == "__main__":
    main()
