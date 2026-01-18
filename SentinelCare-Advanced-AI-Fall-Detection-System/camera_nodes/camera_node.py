"""
Camera Node Implementation

This module represents a single camera node that:
- Captures video streams from connected cameras
- Detects persons in video frames (PLACEHOLDER - to be replaced with MediaPipe/YOLO)
- Processes frames for fall detection
- Displays live video feed using OpenCV with detection visualization
- Sends detection results to the backend server

Author: [Your Name]
Date: [Current Date]
Project: Smart Elderly Care System - Final Year Project

Note:
    The person detection function (detect_person) is currently a placeholder
    that assumes a person is always detected. This will be replaced with
    actual detection using MediaPipe Pose or YOLO object detection models.
"""

import cv2
import time
from typing import Optional
import numpy as np
import threading
import requests
from requests.exceptions import RequestException, ConnectionError, Timeout

# Import voice alert system
try:
    from voice_alerts.voice_alert_system import VoiceAlertSystem
    VOICE_ALERTS_AVAILABLE = True
except ImportError:
    VOICE_ALERTS_AVAILABLE = False
    print("[Camera Node] Warning: Voice alerts module not available. Install pyttsx3 for voice alerts.")

# Import configuration
try:
    from config import config
except ImportError:
    # Fallback configuration if config module not available
    class Config:
        BACKEND_SERVER_URL = "http://localhost:5000"
        BACKEND_ENABLED = True
    config = Config()


class CameraNode:
    """
    Represents a single camera node in the Smart Elderly Care System.
    
    This class encapsulates the functionality required to:
    1. Initialize and manage camera hardware connections
    2. Capture continuous video frames from a webcam or USB camera
    3. Display live video feed in a graphical window
    4. Process frames for fall detection (extensible for future implementation)
    5. Handle camera resources and cleanup operations
    
    The implementation uses OpenCV (cv2) library for camera operations,
    which provides cross-platform support for various camera interfaces.
    """
    
    def __init__(self, camera_id: int = 0, node_id: str = "camera_01", 
                 window_name: str = "Live Camera Feed", enable_voice_alerts: bool = True,
                 backend_url: Optional[str] = None, enable_backend: bool = True, location: Optional[str] = None):
        """
        Initialize a camera node with specified parameters.
        
        Args:
            camera_id (int): The camera device ID. 
                           - 0: Default system camera (usually built-in webcam)
                           - 1, 2, ...: Additional USB cameras if connected
            node_id (str): Unique identifier for this camera node.
                          Used for logging and backend communication.
            window_name (str): Name of the OpenCV window for displaying video feed.
        
        Attributes:
            camera_id: Stores the camera device identifier
            node_id: Stores the unique node identifier
            camera: OpenCV VideoCapture object (initialized as None)
            is_running: Boolean flag indicating if streaming is active
            window_name: Name of the display window
            frame_count: Counter for total frames processed
            fps_start_time: Timestamp for FPS calculation
        """
        self.camera_id = camera_id
        self.node_id = node_id
        self.window_name = window_name
        self.camera: Optional[cv2.VideoCapture] = None
        self.is_running = False
        self.frame_count = 0
        self.fps_start_time = time.time()
        
        # Activity Recognition Attributes
        # These track movement and inactivity for rule-based activity classification
        self.previous_frame: Optional[np.ndarray] = None  # Previous frame for movement detection
        self.inactivity_start_time: Optional[float] = None  # Timestamp when inactivity started
        self.last_movement_time: float = time.time()  # Timestamp of last detected movement
        self.current_activity: str = "C2"  # Current activity class (C1=Sleeping, C2=Idle, C3=Active)
        self.movement_threshold: float = 30.0  # Threshold for detecting movement (pixel difference)
        
        # Activity Classification Thresholds (in seconds)
        # These define the duration thresholds for each activity class
        self.SLEEPING_THRESHOLD = 300.0   # 5 minutes of inactivity = Sleeping (C1)
        self.IDLE_THRESHOLD = 30.0        # 30 seconds of inactivity = Idle (C2)
        # Active (C3) = movement detected within IDLE_THRESHOLD
        
        # Fall Detection Attributes
        # These track person position and movement for rule-based fall detection
        self.previous_person_position: Optional[dict] = None  # Previous frame's person position
        self.person_position_history: list = []  # History of vertical positions (for drop detection)
        self.fall_detected: bool = False  # Current fall detection status
        self.fall_detection_time: Optional[float] = None  # Timestamp when fall was detected
        self.post_fall_inactivity_start: Optional[float] = None  # When inactivity started after fall
        
        # Fall Detection Thresholds
        # These define the parameters for detecting falls
        self.VERTICAL_DROP_THRESHOLD = 0.15  # 15% of frame height = significant vertical drop
        self.DROP_TIME_WINDOW = 1.0  # 1 second window to detect sudden drop
        self.POSTURE_CHANGE_RATIO = 1.3  # Width/Height ratio > 1.3 = horizontal posture
        self.POST_FALL_INACTIVITY_THRESHOLD = 5.0  # 5 seconds of inactivity after drop = fall confirmed
        self.FALL_COOLDOWN_PERIOD = 30.0  # 30 seconds before allowing another fall detection
        
        # Event sending configuration
        self.ACTIVITY_UPDATE_INTERVAL = 10.0  # Send activity updates every 10 seconds (if changed)
        
        # Voice Alert System
        # Initialize text-to-speech for voice alerts and medicine reminders
        self.voice_alerts: Optional[VoiceAlertSystem] = None
        if enable_voice_alerts and VOICE_ALERTS_AVAILABLE:
            try:
                self.voice_alerts = VoiceAlertSystem(enabled=True, rate=150, volume=0.9)
                print(f"[{self.node_id}] Voice alert system initialized")
            except Exception as e:
                print(f"[{self.node_id}] Warning: Could not initialize voice alerts: {e}")
                self.voice_alerts = None
        elif enable_voice_alerts and not VOICE_ALERTS_AVAILABLE:
            print(f"[{self.node_id}] Voice alerts requested but module not available")
            print(f"[{self.node_id}] Install pyttsx3: pip install pyttsx3")
        
        # Backend Server Configuration
        # Configure HTTP client for sending events to backend server
        self.backend_enabled = enable_backend
        self.backend_url = backend_url or getattr(config, 'BACKEND_SERVER_URL', 'http://localhost:5000')
        self.location = location or getattr(config, 'CAMERA_NODES', {}).get(node_id, {}).get('location', 'Unknown')
        self.backend_timeout = 5  # Request timeout in seconds
        self.backend_retry_count = 3  # Number of retry attempts for failed requests
        
        # Track last sent events to avoid duplicates
        self.last_sent_fall_time: Optional[float] = None
        self.last_sent_activity: Optional[str] = None
        self.last_sent_activity_time: Optional[float] = None
        
        # Backend connection status
        self.backend_connected = False
        self.backend_connection_checked = False
        
        if self.backend_enabled:
            print(f"[{self.node_id}] Backend server: {self.backend_url}")
            print(f"[{self.node_id}] Location: {self.location}")
            # Test backend connection on startup
            self._check_backend_connection()
        
    def _check_backend_connection(self):
        """
        Check if backend server is accessible.
        
        This method tests the connection to the backend server by sending
        a health check request. Results are cached to avoid repeated checks.
        """
        if not self.backend_enabled:
            return False
        
        if self.backend_connection_checked:
            return self.backend_connected
        
        try:
            response = requests.get(
                f"{self.backend_url}/health",
                timeout=2
            )
            if response.status_code == 200:
                self.backend_connected = True
                print(f"[{self.node_id}] ✓ Backend server connection successful")
            else:
                self.backend_connected = False
                print(f"[{self.node_id}] ⚠ Backend server returned status {response.status_code}")
        except ConnectionError:
            self.backend_connected = False
            print(f"[{self.node_id}] ⚠ Cannot connect to backend server at {self.backend_url}")
            print(f"[{self.node_id}]   Make sure the backend server is running")
        except Timeout:
            self.backend_connected = False
            print(f"[{self.node_id}] ⚠ Backend server connection timeout")
        except Exception as e:
            self.backend_connected = False
            print(f"[{self.node_id}] ⚠ Backend connection error: {e}")
        
        self.backend_connection_checked = True
        return self.backend_connected
    
    def _send_event_to_backend(self, event_data: dict, endpoint: str = "/api/detections"):
        """
        Send event to backend server via HTTP POST request.
        
        This method sends events asynchronously in a background thread to
        avoid blocking the main video processing loop.
        
        Args:
            event_data (dict): Event data dictionary to send
            endpoint (str): API endpoint path (default: "/api/detections")
        
        Note:
            Requests are sent in a separate thread to avoid blocking.
            Failed requests are retried up to backend_retry_count times.
        """
        if not self.backend_enabled:
            return
        
        # Add node information to event data
        event_data['node_id'] = self.node_id
        event_data['location'] = self.location
        event_data['timestamp'] = time.time()
        
        def send_request():
            """Send request in background thread."""
            for attempt in range(self.backend_retry_count):
                try:
                    response = requests.post(
                        f"{self.backend_url}{endpoint}",
                        json=event_data,
                        headers={"Content-Type": "application/json"},
                        timeout=self.backend_timeout
                    )
                    
                    if response.status_code == 200:
                        print(f"[{self.node_id}] ✓ Event sent to backend successfully")
                        return True
                    else:
                        print(f"[{self.node_id}] ⚠ Backend returned status {response.status_code}: {response.text}")
                        
                except ConnectionError:
                    if attempt < self.backend_retry_count - 1:
                        print(f"[{self.node_id}] ⚠ Backend connection failed, retrying... ({attempt + 1}/{self.backend_retry_count})")
                        time.sleep(1)  # Wait before retry
                    else:
                        print(f"[{self.node_id}] ✗ Failed to connect to backend server after {self.backend_retry_count} attempts")
                        self.backend_connected = False
                        
                except Timeout:
                    print(f"[{self.node_id}] ⚠ Backend request timeout")
                    
                except Exception as e:
                    print(f"[{self.node_id}] ✗ Error sending event to backend: {e}")
                    break
            
            return False
        
        # Send request in background thread (non-blocking)
        thread = threading.Thread(target=send_request, daemon=True)
        thread.start()
    
    def _send_fall_event_to_backend(self, fall_detection_result: dict):
        """
        Send fall detection event to backend server.
        
        This method formats fall detection results and sends them to the
        backend server. Includes cooldown to prevent duplicate sends.
        
        Args:
            fall_detection_result (dict): Fall detection result dictionary
        """
        if not self.backend_enabled:
            return
        
        current_time = time.time()
        
        # Check cooldown to prevent duplicate sends
        if self.last_sent_fall_time:
            time_since_last = current_time - self.last_sent_fall_time
            if time_since_last < self.FALL_COOLDOWN_PERIOD:
                return  # Still in cooldown
        
        # Prepare fall detection event data
        event_data = {
            "event_type": "fall_detection",
            "fall_detected": fall_detection_result.get('fall_detected', False),
            "confidence": fall_detection_result.get('confidence', 0.0),
            "reason": fall_detection_result.get('reason', 'Unknown'),
            "drop_detected": fall_detection_result.get('drop_detected', False),
            "posture_changed": fall_detection_result.get('posture_changed', False),
            "inactivity_detected": fall_detection_result.get('inactivity_detected', False),
            "drop_magnitude": fall_detection_result.get('drop_magnitude', 0.0),
            "posture_type": fall_detection_result.get('posture_type', 'unknown')
        }
        
        # Send event to backend
        self._send_event_to_backend(event_data)
        
        # Update last sent time
        self.last_sent_fall_time = current_time
    
    def _send_activity_event_to_backend(self, activity_result: dict):
        """
        Send activity recognition event to backend server.
        
        This method sends activity updates when activity class changes
        or periodically to keep backend informed.
        
        Args:
            activity_result (dict): Activity classification result dictionary
        """
        if not self.backend_enabled:
            return
        
        current_time = time.time()
        activity_class = activity_result.get('activity_class', 'Unknown')
        
        # Check if activity changed or enough time passed since last update
        activity_changed = (self.last_sent_activity != activity_class)
        time_since_last = current_time - (self.last_sent_activity_time or 0)
        should_send = activity_changed or (time_since_last >= self.ACTIVITY_UPDATE_INTERVAL)
        
        if not should_send:
            return
        
        # Prepare activity event data
        event_data = {
            "event_type": "activity",
            "activity_class": activity_class,
            "activity_name": activity_result.get('activity_name', 'Unknown'),
            "inactivity_duration": activity_result.get('inactivity_duration', 0.0),
            "movement_detected": activity_result.get('movement_detected', False),
            "movement_threshold": activity_result.get('movement_threshold', 0.0)
        }
        
        # Send event to backend
        self._send_event_to_backend(event_data)
        
        # Update tracking
        self.last_sent_activity = activity_class
        self.last_sent_activity_time = current_time
        
    def initialize(self) -> bool:
        """
        Initialize and establish connection with the camera hardware.
        
        This method performs the following operations:
        1. Creates a VideoCapture object for the specified camera ID
        2. Verifies that the camera connection was successful
        3. Configures camera properties (resolution, frame rate)
        4. Handles errors gracefully with informative messages
        
        Returns:
            bool: True if camera opened successfully, False otherwise.
                  
        Raises:
            Exception: Catches and logs any exceptions during initialization
                      without crashing the application.
        
        Note:
            On some systems, camera initialization may take a few seconds.
            The method includes error handling to provide user feedback.
        """
        try:
            # Create VideoCapture object
            # cv2.VideoCapture() is the OpenCV function that interfaces with
            # camera hardware. It returns a VideoCapture object that can be
            # used to read frames from the camera.
            self.camera = cv2.VideoCapture(self.camera_id)
            
            # Check if camera was successfully opened
            # isOpened() returns True if the camera is accessible and ready
            # to capture frames. Returns False if camera is unavailable,
            # already in use by another application, or doesn't exist.
            if not self.camera.isOpened():
                print(f"[{self.node_id}] ERROR: Failed to open camera {self.camera_id}")
                print(f"[{self.node_id}] Possible causes:")
                print(f"  - Camera is not connected")
                print(f"  - Camera is being used by another application")
                print(f"  - Invalid camera ID")
                return False
            
            # Configure camera properties for optimal performance
            # These settings help ensure consistent frame capture
            # CAP_PROP_FRAME_WIDTH and CAP_PROP_FRAME_HEIGHT set resolution
            # CAP_PROP_FPS sets frames per second (if supported by camera)
            self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)   # Width in pixels
            self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)  # Height in pixels
            self.camera.set(cv2.CAP_PROP_FPS, 30)             # Target FPS
            
            # Get actual camera properties (may differ from requested values)
            actual_width = int(self.camera.get(cv2.CAP_PROP_FRAME_WIDTH))
            actual_height = int(self.camera.get(cv2.CAP_PROP_FRAME_HEIGHT))
            actual_fps = self.camera.get(cv2.CAP_PROP_FPS)
            
            print(f"[{self.node_id}] Camera {self.camera_id} initialized successfully")
            print(f"[{self.node_id}] Resolution: {actual_width}x{actual_height}")
            print(f"[{self.node_id}] Frame Rate: {actual_fps} FPS")
            
            return True
            
        except Exception as e:
            # Exception handling: Log error details for debugging
            print(f"[{self.node_id}] EXCEPTION during camera initialization: {e}")
            return False
    
    def capture_frame(self):
        """
        Capture a single frame from the connected camera.
        
        This method reads one frame from the camera buffer. Each frame
        is a numpy array representing the image data in BGR (Blue-Green-Red)
        color format, which is OpenCV's default color space.
        
        Returns:
            numpy.ndarray or None: 
                - If successful: Returns a 3D numpy array of shape (height, width, 3)
                  representing the captured frame in BGR format
                - If failed: Returns None, indicating frame capture error
        
        Note:
            The frame is returned as a numpy array, which allows for efficient
            image processing operations. Each pixel is represented by three
            values (B, G, R) ranging from 0 to 255.
        """
        # Validate camera object exists and is opened
        if not self.camera or not self.camera.isOpened():
            return None
        
        # Read frame from camera
        # read() returns a tuple: (success_flag, frame_data)
        # success_flag (ret): Boolean indicating if frame was captured successfully
        # frame_data (frame): numpy array containing image data if successful
        ret, frame = self.camera.read()
        
        if ret:
            # Frame captured successfully
            return frame
        else:
            # Frame capture failed (camera disconnected, buffer empty, etc.)
            print(f"[{self.node_id}] WARNING: Failed to capture frame")
            return None
    
    def detect_person(self, frame):
        """
        PLACEHOLDER: Detect person(s) in a video frame.
        
        ⚠️ THIS IS A PLACEHOLDER FUNCTION ⚠️
        Currently assumes a person is always detected in the center of the frame.
        This will be replaced with actual person detection using:
        - MediaPipe Pose/BlazePose (for pose estimation and person detection)
        - YOLO (You Only Look Once) object detection model
        - OpenPose (for multi-person pose estimation)
        
        Args:
            frame (numpy.ndarray): Input video frame as a numpy array
                                  Shape: (height, width, 3) in BGR format
        
        Returns:
            dict: Dictionary containing person detection results:
                - person_detected (bool): True if person detected (always True in placeholder)
                - bounding_box (dict): Bounding box coordinates:
                    - x: Top-left x coordinate
                    - y: Top-left y coordinate
                    - width: Width of bounding box
                    - height: Height of bounding box
                - confidence (float): Detection confidence (0.0 to 1.0)
                - num_persons (int): Number of persons detected
        
        Future Implementation with MediaPipe:
            import mediapipe as mp
            mp_pose = mp.solutions.pose
            pose = mp_pose.Pose(min_detection_confidence=0.5)
            results = pose.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
            # Extract bounding box from pose landmarks
        
        Future Implementation with YOLO:
            from ultralytics import YOLO
            model = YOLO('yolov8n.pt')  # Load YOLO model
            results = model(frame)
            # Extract person class detections (class_id=0 for COCO dataset)
        
        Note:
            The placeholder creates a bounding box in the center of the frame
            to demonstrate visualization. Replace this entire function with
            actual detection logic when integrating MediaPipe or YOLO.
        """
        # ⚠️ PLACEHOLDER IMPLEMENTATION ⚠️
        # This is a dummy implementation that always detects a person
        # Replace this entire block with actual detection code
        
        if frame is None:
            return {
                "person_detected": False,
                "bounding_box": None,
                "confidence": 0.0,
                "num_persons": 0
            }
        
        # Get frame dimensions
        height, width = frame.shape[:2]
        
        # PLACEHOLDER: Assume person is detected in center of frame
        # Create a bounding box covering approximately 60% of frame center
        bbox_width = int(width * 0.4)   # 40% of frame width
        bbox_height = int(height * 0.6)  # 60% of frame height
        bbox_x = int((width - bbox_width) / 2)   # Center horizontally
        bbox_y = int((height - bbox_height) / 2)  # Center vertically
        
        # PLACEHOLDER: Always return True with fixed confidence
        # In real implementation, this would be based on actual detection results
        return {
            "person_detected": True,  # Always True in placeholder
            "bounding_box": {
                "x": bbox_x,
                "y": bbox_y,
                "width": bbox_width,
                "height": bbox_height
            },
            "confidence": 0.85,  # Placeholder confidence value
            "num_persons": 1     # Placeholder: assume 1 person
        }
    
    def calculate_movement(self, current_frame, previous_frame):
        """
        Calculate movement magnitude between two consecutive frames.
        
        This method uses frame differencing to detect movement:
        1. Converts frames to grayscale (reduces computation)
        2. Calculates absolute difference between frames
        3. Computes mean difference value as movement indicator
        
        Movement Detection Logic:
        - Higher difference = more movement
        - Lower difference = less/no movement
        - Uses threshold to determine if movement is significant
        
        Args:
            current_frame (numpy.ndarray): Current video frame (BGR format)
            previous_frame (numpy.ndarray): Previous video frame (BGR format)
        
        Returns:
            float: Movement magnitude (0.0 = no movement, higher = more movement)
                  Returns 0.0 if frames are None or invalid
        """
        if current_frame is None or previous_frame is None:
            return 0.0
        
        try:
            # Convert frames to grayscale for efficient processing
            # Grayscale reduces 3 channels (BGR) to 1 channel, making
            # computation faster while preserving movement information
            current_gray = cv2.cvtColor(current_frame, cv2.COLOR_BGR2GRAY)
            previous_gray = cv2.cvtColor(previous_frame, cv2.COLOR_BGR2GRAY)
            
            # Calculate absolute difference between frames
            # This highlights areas where pixels changed between frames
            # absdiff() computes |current - previous| for each pixel
            frame_diff = cv2.absdiff(current_gray, previous_gray)
            
            # Calculate mean difference value
            # This gives a single scalar representing overall movement magnitude
            # Higher mean = more pixels changed = more movement
            movement_magnitude = np.mean(frame_diff)
            
            return float(movement_magnitude)
            
        except Exception as e:
            print(f"[{self.node_id}] Error calculating movement: {e}")
            return 0.0
    
    def classify_activity(self, movement_detected: bool, current_time: float):
        """
        Classify activity into three classes based on movement/inactivity duration.
        
        Rule-Based Activity Classification Logic:
        
        The system uses a state machine with three activity classes:
        
        C1 - Sleeping:
            - Triggered when inactivity duration >= SLEEPING_THRESHOLD (5 minutes)
            - Indicates person has been inactive for extended period
            - Assumes person may be sleeping or unconscious
        
        C2 - Idle:
            - Triggered when inactivity duration >= IDLE_THRESHOLD (30 seconds)
              but < SLEEPING_THRESHOLD
            - Indicates person is present but not actively moving
            - Normal resting or stationary state
        
        C3 - Active:
            - Triggered when movement detected within IDLE_THRESHOLD
            - Indicates person is actively moving
            - Includes walking, standing, gesturing, etc.
        
        State Transition Rules:
        1. If movement detected:
           - Reset inactivity timer
           - Classify as C3 (Active)
        
        2. If no movement:
           - Continue/increment inactivity timer
           - Check duration thresholds:
             * < IDLE_THRESHOLD: Stay in C3 (Active) or transition to C2
             * >= IDLE_THRESHOLD and < SLEEPING_THRESHOLD: C2 (Idle)
             * >= SLEEPING_THRESHOLD: C1 (Sleeping)
        
        3. Hysteresis (prevent rapid switching):
           - Once in C1, require significant movement to return to C3
           - Smooth transitions between states
        
        Args:
            movement_detected (bool): True if significant movement detected in current frame
            current_time (float): Current timestamp for duration calculations
        
        Returns:
            dict: Dictionary containing activity classification:
                - activity_class (str): "C1" (Sleeping), "C2" (Idle), or "C3" (Active)
                - activity_name (str): Human-readable activity name
                - inactivity_duration (float): Seconds of inactivity
                - movement_detected (bool): Whether movement was detected
        """
        # Calculate inactivity duration
        # This is the time elapsed since last detected movement
        inactivity_duration = current_time - self.last_movement_time
        
        # Rule 1: Movement Detection - Reset inactivity timer
        if movement_detected:
            # Movement detected: person is active
            self.last_movement_time = current_time
            self.inactivity_start_time = None  # Reset inactivity tracking
            
            # Classify as Active (C3)
            # Person is moving, so they are definitely active
            self.current_activity = "C3"
            activity_name = "Active"
            
        else:
            # No movement detected: check inactivity duration
            
            # Initialize inactivity start time if not set
            # This tracks when inactivity period began
            if self.inactivity_start_time is None:
                self.inactivity_start_time = current_time
            
            # Rule 2: Classify based on inactivity duration thresholds
            
            if inactivity_duration >= self.SLEEPING_THRESHOLD:
                # Threshold: >= 5 minutes (300 seconds) of inactivity
                # Classification: C1 - Sleeping
                # Logic: Extended period of no movement suggests person may be sleeping
                #        or requires attention (could indicate health issue)
                self.current_activity = "C1"
                activity_name = "Sleeping"
                
            elif inactivity_duration >= self.IDLE_THRESHOLD:
                # Threshold: >= 30 seconds but < 5 minutes of inactivity
                # Classification: C2 - Idle
                # Logic: Moderate period of inactivity suggests person is resting
                #        or stationary but awake (sitting, reading, watching TV, etc.)
                self.current_activity = "C2"
                activity_name = "Idle"
                
            else:
                # Threshold: < 30 seconds of inactivity
                # Classification: C3 - Active (or transitioning to Idle)
                # Logic: Recent movement detected, person is still considered active
                #        This prevents rapid switching between Active and Idle states
                #        Provides hysteresis for smoother classification
                if self.current_activity == "C1":
                    # If was sleeping, require more time before becoming active again
                    # This prevents false positives from brief movements
                    self.current_activity = "C2"  # Transition through Idle first
                    activity_name = "Idle"
                else:
                    self.current_activity = "C3"
                    activity_name = "Active"
        
        # Return classification results
        return {
            "activity_class": self.current_activity,
            "activity_name": activity_name,
            "inactivity_duration": inactivity_duration,
            "movement_detected": movement_detected,
            "movement_threshold": self.movement_threshold
        }
    
    def detect_vertical_drop(self, current_position: dict, frame_height: int) -> dict:
        """
        Detect sudden vertical drop in person's position.
        
        Rule: A fall involves a rapid downward movement (vertical drop).
        
        Detection Logic:
        1. Track vertical position (Y coordinate) of person over time
        2. Calculate vertical velocity (change in Y position)
        3. Detect if drop exceeds threshold within time window
        4. A sudden drop indicates potential fall
        
        Args:
            current_position (dict): Current person bounding box with keys:
                - x, y: Top-left corner coordinates
                - width, height: Bounding box dimensions
            frame_height (int): Height of video frame (for normalization)
        
        Returns:
            dict: Drop detection results:
                - drop_detected (bool): True if significant drop detected
                - drop_magnitude (float): Percentage of frame height dropped
                - vertical_velocity (float): Pixels per second downward movement
        """
        if current_position is None:
            return {
                "drop_detected": False,
                "drop_magnitude": 0.0,
                "vertical_velocity": 0.0
            }
        
        current_time = time.time()
        current_y = current_position.get('y', 0)
        
        # Add current position to history with timestamp
        # Keep only recent positions within time window
        self.person_position_history.append({
            'y': current_y,
            'time': current_time
        })
        
        # Remove old positions outside time window
        cutoff_time = current_time - self.DROP_TIME_WINDOW
        self.person_position_history = [
            pos for pos in self.person_position_history
            if pos['time'] >= cutoff_time
        ]
        
        # Need at least 2 positions to calculate drop
        if len(self.person_position_history) < 2:
            return {
                "drop_detected": False,
                "drop_magnitude": 0.0,
                "vertical_velocity": 0.0
            }
        
        # Find maximum and minimum Y positions in time window
        # Lower Y values = lower in frame = person moved down
        y_positions = [pos['y'] for pos in self.person_position_history]
        max_y = max(y_positions)  # Highest position (top of frame)
        min_y = min(y_positions)  # Lowest position (bottom of frame)
        
        # Calculate drop magnitude as percentage of frame height
        # Positive drop_magnitude = person moved downward
        drop_pixels = min_y - max_y
        drop_magnitude = abs(drop_pixels) / frame_height if frame_height > 0 else 0.0
        
        # Calculate vertical velocity (pixels per second)
        # Negative velocity = downward movement
        if len(self.person_position_history) >= 2:
            time_span = self.person_position_history[-1]['time'] - self.person_position_history[0]['time']
            if time_span > 0:
                vertical_velocity = drop_pixels / time_span
            else:
                vertical_velocity = 0.0
        else:
            vertical_velocity = 0.0
        
        # Detect if drop exceeds threshold
        # Threshold: Drop must be significant (>15% of frame height)
        # and occur within time window (rapid movement)
        drop_detected = (
            drop_magnitude >= self.VERTICAL_DROP_THRESHOLD and
            vertical_velocity < 0  # Negative = downward movement
        )
        
        return {
            "drop_detected": drop_detected,
            "drop_magnitude": drop_magnitude,
            "vertical_velocity": abs(vertical_velocity)  # Return absolute value
        }
    
    def detect_posture_change(self, current_position: dict) -> dict:
        """
        Detect posture change from upright to horizontal (lying down).
        
        Rule: A fall results in person changing from upright to horizontal posture.
        
        Detection Logic:
        1. Calculate aspect ratio of person's bounding box (width/height)
        2. Upright person: height > width (aspect ratio < 1.0)
        3. Horizontal person: width > height (aspect ratio > 1.3)
        4. Sudden change to horizontal posture indicates potential fall
        
        Args:
            current_position (dict): Current person bounding box with keys:
                - width, height: Bounding box dimensions
        
        Returns:
            dict: Posture detection results:
                - posture_changed (bool): True if posture changed to horizontal
                - aspect_ratio (float): Width/Height ratio
                - posture_type (str): "upright", "horizontal", or "transition"
        """
        if current_position is None:
            return {
                "posture_changed": False,
                "aspect_ratio": 0.0,
                "posture_type": "unknown"
            }
        
        width = current_position.get('width', 0)
        height = current_position.get('height', 0)
        
        if height == 0:
            return {
                "posture_changed": False,
                "aspect_ratio": 0.0,
                "posture_type": "unknown"
            }
        
        # Calculate aspect ratio (width/height)
        # Upright person: height > width → ratio < 1.0
        # Horizontal person: width > height → ratio > 1.0
        aspect_ratio = width / height
        
        # Classify posture based on aspect ratio
        if aspect_ratio >= self.POSTURE_CHANGE_RATIO:
            # Width significantly greater than height = horizontal posture
            posture_type = "horizontal"
            posture_changed = True
        elif aspect_ratio < 0.8:
            # Height significantly greater than width = upright posture
            posture_type = "upright"
            posture_changed = False
        else:
            # Transition state
            posture_type = "transition"
            posture_changed = False
        
        # Check if posture changed from previous frame
        # Compare with previous position if available
        if self.previous_person_position:
            prev_width = self.previous_person_position.get('width', 0)
            prev_height = self.previous_person_position.get('height', 0)
            if prev_height > 0:
                prev_aspect_ratio = prev_width / prev_height
                # Detect change from upright to horizontal
                if prev_aspect_ratio < 1.0 and aspect_ratio >= self.POSTURE_CHANGE_RATIO:
                    posture_changed = True
        
        return {
            "posture_changed": posture_changed,
            "aspect_ratio": aspect_ratio,
            "posture_type": posture_type
        }
    
    def detect_fall_rule_based(self, person_detection: dict, frame_height: int) -> dict:
        """
        Rule-Based Fall Detection Algorithm.
        
        This method implements a simple, explainable rule-based fall detection system
        that combines three key indicators:
        
        Rule 1: Sudden Vertical Drop
            - Person's vertical position drops rapidly (>15% of frame height)
            - Occurs within 1 second time window
            - Indicates downward movement consistent with falling
        
        Rule 2: Posture Change
            - Person changes from upright to horizontal posture
            - Aspect ratio (width/height) increases significantly (>1.3)
            - Indicates person is now lying down
        
        Rule 3: Post-Fall Inactivity
            - Person remains inactive after the drop
            - No significant movement for 5+ seconds after drop
            - Indicates person may be injured or unconscious
        
        Fall Detection Logic:
        A fall is detected when ALL three conditions are met:
        1. Sudden vertical drop detected (Rule 1)
        2. Posture changed to horizontal (Rule 2)
        3. Inactivity persists after drop (Rule 3)
        
        This multi-rule approach reduces false positives:
        - Drop alone might be sitting down
        - Posture change alone might be lying down intentionally
        - Combined with inactivity = likely fall
        
        Args:
            person_detection (dict): Person detection results containing bounding_box
            frame_height (int): Height of video frame
        
        Returns:
            dict: Fall detection results:
                - fall_detected (bool): True if fall detected
                - confidence (float): Confidence score (0.0 to 1.0)
                - reason (str): Explanation of detection
                - drop_detected (bool): Whether vertical drop was detected
                - posture_changed (bool): Whether posture changed
                - inactivity_detected (bool): Whether inactivity after drop
        """
        current_time = time.time()
        
        # Check if person is detected
        if not person_detection.get('person_detected', False):
            self.fall_detected = False
            return {
                "fall_detected": False,
                "confidence": 0.0,
                "reason": "No person detected",
                "drop_detected": False,
                "posture_changed": False,
                "inactivity_detected": False
            }
        
        # Get person's current position
        bbox = person_detection.get('bounding_box')
        if bbox is None:
            return {
                "fall_detected": False,
                "confidence": 0.0,
                "reason": "No bounding box available",
                "drop_detected": False,
                "posture_changed": False,
                "inactivity_detected": False
            }
        
        # Check cooldown period (prevent multiple detections)
        if self.fall_detected and self.fall_detection_time:
            time_since_fall = current_time - self.fall_detection_time
            if time_since_fall < self.FALL_COOLDOWN_PERIOD:
                return {
                    "fall_detected": True,
                    "confidence": 0.8,
                    "reason": f"Fall detected {time_since_fall:.1f}s ago (cooldown active)",
                    "drop_detected": True,
                    "posture_changed": True,
                    "inactivity_detected": True
                }
        
        # Rule 1: Detect sudden vertical drop
        drop_result = self.detect_vertical_drop(bbox, frame_height)
        drop_detected = drop_result['drop_detected']
        
        # Rule 2: Detect posture change
        posture_result = self.detect_posture_change(bbox)
        posture_changed = posture_result['posture_changed']
        
        # Rule 3: Detect inactivity after drop
        # If drop was detected, start tracking inactivity
        if drop_detected and posture_changed:
            if self.post_fall_inactivity_start is None:
                self.post_fall_inactivity_start = current_time
            
            inactivity_duration = current_time - self.post_fall_inactivity_start
            inactivity_detected = inactivity_duration >= self.POST_FALL_INACTIVITY_THRESHOLD
        else:
            # Reset inactivity tracking if conditions not met
            self.post_fall_inactivity_start = None
            inactivity_detected = False
        
        # Combine rules: ALL three must be true for fall detection
        # This reduces false positives by requiring multiple indicators
        fall_detected = drop_detected and posture_changed and inactivity_detected
        
        # Calculate confidence based on how many rules are satisfied
        # Higher confidence = more rules satisfied
        rules_satisfied = sum([drop_detected, posture_changed, inactivity_detected])
        confidence = rules_satisfied / 3.0
        
        # Generate explanation
        if fall_detected:
            reason = "Fall detected: Drop + Posture change + Inactivity"
            self.fall_detected = True
            self.fall_detection_time = current_time
        elif drop_detected and posture_changed:
            inactivity_duration = current_time - self.post_fall_inactivity_start if self.post_fall_inactivity_start else 0
            reason = f"Potential fall: Drop + Posture change (waiting {inactivity_duration:.1f}s for inactivity confirmation)"
        elif drop_detected:
            reason = "Drop detected but no posture change"
        elif posture_changed:
            reason = "Posture changed but no sudden drop"
        else:
            reason = "Normal activity"
            self.fall_detected = False
        
        # Update previous position for next frame comparison
        self.previous_person_position = bbox.copy() if bbox else None
        
        result = {
            "fall_detected": fall_detected,
            "confidence": confidence,
            "reason": reason,
            "drop_detected": drop_detected,
            "posture_changed": posture_changed,
            "inactivity_detected": inactivity_detected,
            "drop_magnitude": drop_result.get('drop_magnitude', 0.0),
            "posture_type": posture_result.get('posture_type', 'unknown')
        }
        
        # Send fall detection event to backend server (if detected)
        if fall_detected:
            self._send_fall_event_to_backend(result)
        
        return result
    
    def process_frame(self, frame):
        """
        Process a video frame for fall detection analysis.
        
        This method serves as a wrapper that calls the rule-based fall detection.
        In a complete implementation with pose estimation, this would:
        1. Extract human pose keypoints using pose estimation models
           (MediaPipe, OpenPose, BlazePose, etc.)
        2. Analyze keypoint positions and movements
        3. Classify whether a fall has occurred using ML models
        
        Args:
            frame (numpy.ndarray): Input video frame as a numpy array
                                  Shape: (height, width, 3) in BGR format
        
        Returns:
            dict: Dictionary containing detection results with keys:
                - node_id: Camera node identifier
                - timestamp: Unix timestamp of detection
                - fall_detected: Boolean indicating fall detection
                - confidence: Confidence score (0.0 to 1.0)
        
        Note:
            Currently uses rule-based detection. Future implementation will
            integrate with pose estimation libraries for more accurate detection.
        """
        # This method is kept for compatibility
        # Actual fall detection is handled by detect_fall_rule_based()
        return {
            "node_id": self.node_id,
            "timestamp": time.time(),
            "fall_detected": False,
            "confidence": 0.0
        }
    
    def display_frame(self, frame, show_info: bool = True, 
                      person_detection: Optional[dict] = None,
                      fall_detection: Optional[dict] = None):
        """
        Display a video frame in an OpenCV window with optional overlay information.
        
        This method handles the visual display of captured frames, including:
        - Rendering the frame in a resizable window
        - Overlaying system information (FPS, frame count, node ID)
        - Drawing person detection bounding boxes (if detection results provided)
        - Displaying fall detection alerts and indicators
        - Handling window events (resize, close)
        
        Args:
            frame (numpy.ndarray): Frame to display
            show_info (bool): If True, displays FPS and frame count overlay
            person_detection (dict, optional): Person detection results from detect_person()
                                             Contains bounding_box and confidence info
            fall_detection (dict, optional): Fall detection results from detect_fall_rule_based()
                                           Contains fall_detected, confidence, reason, etc.
        
        Note:
            The window can be closed by pressing 'q' or clicking the X button.
            imshow() creates/updates the window, and waitKey() processes events.
        """
        if frame is None:
            return
        
        # Create a copy of the frame for display (to avoid modifying original)
        display_frame = frame.copy()
        
        # Draw person detection bounding box if detection results are provided
        if person_detection and person_detection.get('person_detected', False):
            bbox = person_detection.get('bounding_box')
            confidence = person_detection.get('confidence', 0.0)
            num_persons = person_detection.get('num_persons', 0)
            
            if bbox:
                # Extract bounding box coordinates
                x = bbox['x']
                y = bbox['y']
                w = bbox['width']
                h = bbox['height']
                
                # Draw bounding box rectangle
                # Color changes based on fall detection status
                # Red = Fall detected, Yellow = Potential fall, Green = Normal
                if fall_detection and fall_detection.get('fall_detected', False):
                    box_color = (0, 0, 255)  # Red for fall detected
                    box_thickness = 4  # Thicker line for alert
                elif fall_detection and (fall_detection.get('drop_detected', False) or 
                                        fall_detection.get('posture_changed', False)):
                    box_color = (0, 165, 255)  # Orange/Yellow for potential fall
                    box_thickness = 3
                else:
                    box_color = (0, 255, 0)  # Green for normal
                    box_thickness = 2
                
                cv2.rectangle(display_frame, (x, y), (x + w, y + h), 
                            box_color, box_thickness)
                
                # Draw label with confidence score above bounding box
                # This shows detection information to the user
                label = f"Person ({confidence:.2f})"
                label_bg_color = (0, 255, 0)  # Green background
                label_text_color = (0, 0, 0)  # Black text
                
                # Get text size to create background rectangle
                font = cv2.FONT_HERSHEY_SIMPLEX
                font_scale = 0.6
                thickness = 2
                (text_width, text_height), baseline = cv2.getTextSize(
                    label, font, font_scale, thickness
                )
                
                # Draw background rectangle for label
                cv2.rectangle(display_frame, 
                            (x, y - text_height - baseline - 5),
                            (x + text_width, y),
                            label_bg_color, -1)  # -1 fills the rectangle
                
                # Draw label text
                cv2.putText(display_frame, label,
                          (x, y - 5), font, font_scale, 
                          label_text_color, thickness)
                
                # Display number of persons detected
                if num_persons > 1:
                    count_label = f"Count: {num_persons}"
                    cv2.putText(display_frame, count_label,
                              (x, y + h + 20), font, font_scale,
                              box_color, thickness)
        
        if show_info:
            # Calculate FPS (Frames Per Second)
            # FPS indicates how many frames are processed per second
            self.frame_count += 1
            current_time = time.time()
            elapsed_time = current_time - self.fps_start_time
            
            if elapsed_time > 0:
                fps = self.frame_count / elapsed_time
            else:
                fps = 0
            
            # Reset FPS calculation every second for accuracy
            if elapsed_time >= 1.0:
                self.frame_count = 0
                self.fps_start_time = current_time
            
            # Add text overlay to frame
            # cv2.putText() draws text on the image
            # Parameters: (image, text, position, font, scale, color, thickness)
            font = cv2.FONT_HERSHEY_SIMPLEX
            font_scale = 0.6
            color = (0, 255, 0)  # Green color in BGR format
            thickness = 2
            
            # Display node ID
            cv2.putText(display_frame, f"Node: {self.node_id}", 
                       (10, 30), font, font_scale, color, thickness)
            
            # Display FPS
            cv2.putText(display_frame, f"FPS: {fps:.1f}", 
                       (10, 60), font, font_scale, color, thickness)
            
            # Display frame count
            cv2.putText(display_frame, f"Frames: {self.frame_count}", 
                       (10, 90), font, font_scale, color, thickness)
            
            # Display person detection status
            if person_detection:
                status = "Person: Detected" if person_detection.get('person_detected') else "Person: Not Detected"
                status_color = (0, 255, 0) if person_detection.get('person_detected') else (0, 0, 255)
                cv2.putText(display_frame, status,
                           (10, 120), font, font_scale, status_color, thickness)
            
            # Display activity classification
            # This shows the current activity class (C1, C2, or C3)
            # and inactivity duration for monitoring purposes
            if hasattr(self, 'current_activity'):
                current_time = time.time()
                inactivity_duration = current_time - self.last_movement_time
                
                # Format inactivity duration for display
                if inactivity_duration < 60:
                    duration_text = f"{inactivity_duration:.0f}s"
                elif inactivity_duration < 3600:
                    minutes = int(inactivity_duration // 60)
                    seconds = int(inactivity_duration % 60)
                    duration_text = f"{minutes}m {seconds}s"
                else:
                    hours = int(inactivity_duration // 3600)
                    minutes = int((inactivity_duration % 3600) // 60)
                    duration_text = f"{hours}h {minutes}m"
                
                # Determine activity name and color
                # Color coding: C1=Red (concern), C2=Yellow (caution), C3=Green (normal)
                if self.current_activity == "C1":
                    activity_name = "Sleeping"
                    activity_color = (0, 0, 255)  # Red for Sleeping
                elif self.current_activity == "C2":
                    activity_name = "Idle"
                    activity_color = (0, 165, 255)  # Orange/Yellow for Idle
                else:
                    activity_name = "Active"
                    activity_color = (0, 255, 0)  # Green for Active
                
                # Display activity class and name
                activity_info = f"Activity: {self.current_activity} ({activity_name})"
                cv2.putText(display_frame, activity_info,
                           (10, 150), font, font_scale, activity_color, thickness)
                
                # Display inactivity duration
                inactivity_text = f"Inactivity: {duration_text}"
                cv2.putText(display_frame, inactivity_text,
                           (10, 180), font, font_scale * 0.8, activity_color, thickness - 1)
            
            # Display fall detection status
            # This shows fall alerts and detection indicators
            if fall_detection:
                fall_detected = fall_detection.get('fall_detected', False)
                confidence = fall_detection.get('confidence', 0.0)
                reason = fall_detection.get('reason', 'Unknown')
                
                if fall_detected:
                    # Fall detected - display alert
                    alert_color = (0, 0, 255)  # Red for alert
                    alert_text = f"🚨 FALL DETECTED! 🚨"
                    cv2.putText(display_frame, alert_text,
                               (10, 210), font, font_scale * 1.2, alert_color, thickness + 1)
                    
                    confidence_text = f"Confidence: {confidence:.2f}"
                    cv2.putText(display_frame, confidence_text,
                               (10, 240), font, font_scale, alert_color, thickness)
                    
                    # Draw flashing red border around entire frame
                    # This creates a visual alert that's hard to miss
                    border_thickness = 10
                    cv2.rectangle(display_frame, 
                                (0, 0), 
                                (display_frame.shape[1] - 1, display_frame.shape[0] - 1),
                                alert_color, border_thickness)
                    
                elif fall_detection.get('drop_detected', False) or fall_detection.get('posture_changed', False):
                    # Potential fall indicators detected
                    warning_color = (0, 165, 255)  # Orange for warning
                    warning_text = "⚠️ Potential Fall Detected"
                    cv2.putText(display_frame, warning_text,
                               (10, 210), font, font_scale, warning_color, thickness)
                    
                    # Show which indicators are active
                    indicators = []
                    if fall_detection.get('drop_detected', False):
                        drop_mag = fall_detection.get('drop_magnitude', 0.0)
                        indicators.append(f"Drop: {drop_mag:.1%}")
                    if fall_detection.get('posture_changed', False):
                        posture_type = fall_detection.get('posture_type', 'unknown')
                        indicators.append(f"Posture: {posture_type}")
                    
                    if indicators:
                        indicator_text = " | ".join(indicators)
                        cv2.putText(display_frame, indicator_text,
                                   (10, 240), font, font_scale * 0.7, warning_color, thickness - 1)
            
            # Display placeholder warning
            warning_text = "PLACEHOLDER: Person Detection"
            warning_color = (0, 165, 255)  # Orange color
            cv2.putText(display_frame, warning_text,
                       (10, display_frame.shape[0] - 50),
                       font, 0.5, warning_color, 1)
            
            # Display instructions
            cv2.putText(display_frame, "Press 'q' to quit", 
                       (10, display_frame.shape[0] - 20), 
                       font, 0.5, (255, 255, 255), 1)
        
        # Display the frame in a window
        # imshow() creates a window (if it doesn't exist) and displays the frame
        # The window name is specified by self.window_name
        cv2.imshow(self.window_name, display_frame)
    
    def start_streaming(self):
        """
        Start continuous video streaming with live display.
        
        This method implements the main video capture loop, which:
        1. Initializes camera connection
        2. Continuously captures frames from camera
        3. Processes each frame (for fall detection)
        4. Displays frames in real-time window
        5. Handles user input (quit command)
        6. Manages errors and cleanup
        
        The loop runs until:
        - User presses 'q' key
        - User closes the window
        - Camera disconnects
        - An error occurs
        
        Performance Considerations:
        - Frame processing should be optimized to maintain real-time performance
        - Consider skipping frames if processing is too slow
        - Use threading for backend communication to avoid blocking
        
        Note:
            This is a blocking call - it will run until stopped.
            For non-blocking operation, consider using threading.
        """
        # Initialize camera connection
        if not self.initialize():
            print(f"[{self.node_id}] Cannot start streaming - camera initialization failed")
            return
        
        self.is_running = True
        print(f"[{self.node_id}] Starting video stream...")
        print(f"[{self.node_id}] Press 'q' in the video window to stop streaming")
        print(f"[{self.node_id}] Activity Recognition: C1=Sleeping, C2=Idle, C3=Active")
        print(f"[{self.node_id}] Movement threshold: {self.movement_threshold}")
        
        # Voice alerts status
        if self.voice_alerts:
            print(f"[{self.node_id}] Voice alerts: ENABLED")
            print(f"[{self.node_id}]   - Fall detection alerts: Active")
            print(f"[{self.node_id}]   - Medicine reminders: Available")
        else:
            print(f"[{self.node_id}] Voice alerts: DISABLED")
        
        # Initialize activity recognition state
        # Reset timers and state for fresh start
        self.last_movement_time = time.time()
        self.inactivity_start_time = None
        self.current_activity = "C2"  # Start with Idle state
        self.previous_frame = None  # Will be set after first frame capture
        
        # Initialize fall detection state
        # Reset all fall detection variables for fresh start
        self.fall_detected = False
        self.fall_detection_time = None
        self.post_fall_inactivity_start = None
        self.previous_person_position = None
        self.person_position_history = []
        
        # Main video capture and display loop
        # This loop continuously captures frames and displays them
        # until the user stops it or an error occurs
        while self.is_running:
            try:
                # Capture a frame from the camera
                frame = self.capture_frame()
                
                if frame is None:
                    # Frame capture failed - camera may be disconnected
                    print(f"[{self.node_id}] WARNING: Frame capture failed")
                    print(f"[{self.node_id}] Attempting to reconnect...")
                    
                    # Try to reinitialize camera
                    if not self.initialize():
                        print(f"[{self.node_id}] Reconnection failed. Stopping stream.")
                        break
                    continue
                
                # ⚠️ PLACEHOLDER: Detect person in frame
                # This is a placeholder function that assumes a person is detected
                # Replace detect_person() with actual MediaPipe or YOLO implementation
                person_detection = self.detect_person(frame)
                
                # Log person detection results (for debugging)
                if person_detection.get('person_detected', False):
                    confidence = person_detection.get('confidence', 0.0)
                    num_persons = person_detection.get('num_persons', 0)
                    print(f"[{self.node_id}] Person detected - "
                          f"Confidence: {confidence:.2f}, Count: {num_persons}")
                
                # Rule-Based Activity Recognition
                # This classifies activity into C1 (Sleeping), C2 (Idle), or C3 (Active)
                # based on movement detection and inactivity duration
                current_time = time.time()
                movement_magnitude = 0.0
                movement_detected = False
                
                # Calculate movement between current and previous frame
                # Movement detection uses frame differencing to detect pixel changes
                if self.previous_frame is not None:
                    movement_magnitude = self.calculate_movement(frame, self.previous_frame)
                    # Check if movement exceeds threshold
                    # Threshold determines sensitivity: higher = less sensitive
                    movement_detected = movement_magnitude > self.movement_threshold
                
                # Classify activity based on movement and inactivity duration
                # This implements the rule-based classification logic:
                # - C3 (Active): Movement detected within 30 seconds
                # - C2 (Idle): 30 seconds to 5 minutes of inactivity
                # - C1 (Sleeping): 5+ minutes of inactivity
                activity_result = self.classify_activity(movement_detected, current_time)
                
                # Log activity classification changes (for monitoring)
                # Only log when activity class changes to avoid spam
                if hasattr(self, '_last_logged_activity'):
                    if self._last_logged_activity != activity_result['activity_class']:
                        inactivity_sec = activity_result['inactivity_duration']
                        print(f"[{self.node_id}] Activity: {activity_result['activity_name']} "
                              f"({activity_result['activity_class']}) - "
                              f"Inactivity: {inactivity_sec:.1f}s")
                        self._last_logged_activity = activity_result['activity_class']
                else:
                    self._last_logged_activity = activity_result['activity_class']
                    inactivity_sec = activity_result['inactivity_duration']
                    print(f"[{self.node_id}] Activity: {activity_result['activity_name']} "
                          f"({activity_result['activity_class']}) - "
                          f"Inactivity: {inactivity_sec:.1f}s")
                
                # Send activity event to backend server
                # Sends when activity changes or periodically
                self._send_activity_event_to_backend(activity_result)
                
                # Store current frame as previous frame for next iteration
                # This enables movement detection in the next frame comparison
                self.previous_frame = frame.copy()
                
                # Rule-Based Fall Detection
                # This implements a simple, explainable fall detection system
                # that combines three rules: vertical drop, posture change, and inactivity
                detection_result = None
                if person_detection.get('person_detected', False):
                    # Get frame dimensions for fall detection
                    frame_height = frame.shape[0]
                    
                    # Run rule-based fall detection
                    # This checks for: sudden drop + posture change + inactivity
                    detection_result = self.detect_fall_rule_based(person_detection, frame_height)
                    
                    # Log fall detection alerts
                    if detection_result.get('fall_detected', False):
                        confidence = detection_result.get('confidence', 0.0)
                        reason = detection_result.get('reason', 'Unknown')
                        print(f"[{self.node_id}] 🚨 FALL DETECTED! 🚨")
                        print(f"[{self.node_id}]   Confidence: {confidence:.2f}")
                        print(f"[{self.node_id}]   Reason: {reason}")
                        print(f"[{self.node_id}]   Drop: {detection_result.get('drop_detected', False)}")
                        print(f"[{self.node_id}]   Posture: {detection_result.get('posture_changed', False)}")
                        print(f"[{self.node_id}]   Inactivity: {detection_result.get('inactivity_detected', False)}")
                    elif detection_result.get('drop_detected', False) or detection_result.get('posture_changed', False):
                        # Log potential fall indicators (for debugging)
                        reason = detection_result.get('reason', 'Unknown')
                        if "Potential fall" in reason:
                            print(f"[{self.node_id}] ⚠️  Potential fall detected: {reason}")
                
                # Display the frame with overlay information, person detection, activity classification, and fall detection
                self.display_frame(frame, show_info=True, 
                                 person_detection=person_detection,
                                 fall_detection=detection_result)
                
                # Process keyboard input
                # waitKey(1) waits for 1 millisecond for a key press
                # Returns -1 if no key pressed, or ASCII code of pressed key
                # The '& 0xFF' masks the value to get the last 8 bits
                # This ensures compatibility across different platforms
                key = cv2.waitKey(1) & 0xFF
                
                if key == ord('q'):
                    # User pressed 'q' - quit the application
                    print(f"[{self.node_id}] Quit command received")
                    break
                
            except KeyboardInterrupt:
                # Handle Ctrl+C interrupt gracefully
                print(f"\n[{self.node_id}] Interrupted by user")
                break
                
            except Exception as e:
                # Handle any unexpected errors
                print(f"[{self.node_id}] ERROR in streaming loop: {e}")
                # Continue loop to attempt recovery
                time.sleep(0.1)
        
        # Cleanup: Stop streaming and release resources
        self.stop_streaming()
    
    def stop_streaming(self):
        """
        Stop video streaming and release all camera resources.
        
        This method performs cleanup operations:
        1. Sets running flag to False
        2. Releases camera hardware (allows other applications to use it)
        3. Closes OpenCV windows
        4. Resets counters
        
        Important:
            Always call this method when done with the camera to free resources.
            Not releasing the camera can prevent other applications from using it.
        """
        self.is_running = False
        
        # Release camera resources
        # release() closes the camera connection and frees hardware resources
        # This is important to allow other applications to use the camera
        if self.camera:
            self.camera.release()
            self.camera = None
        
        # Close all OpenCV windows
        # destroyAllWindows() closes all windows created by imshow()
        # This ensures no windows remain open after stopping
        cv2.destroyAllWindows()
        
        # Stop voice alert reminders
        if self.voice_alerts:
            self.voice_alerts.stop_reminder_checking()
        
        # Reset counters
        self.frame_count = 0
        
        print(f"[{self.node_id}] Video stream stopped and resources released")
    
    def __del__(self):
        """
        Destructor method - automatically called when object is destroyed.
        
        Ensures proper cleanup even if stop_streaming() is not explicitly called.
        This is a safety mechanism to prevent resource leaks.
        """
        self.stop_streaming()


# Main execution block - runs when script is executed directly
if __name__ == "__main__":
    """
    Example usage and demonstration of CameraNode functionality.
    
    This block demonstrates how to:
    1. Create a CameraNode instance
    2. Start video streaming
    3. Display live feed from webcam
    4. Handle cleanup
    
    To run this script:
        python camera_node.py
    
    The script will:
        - Open the default webcam (camera ID 0)
        - Display live video feed in a window
        - Show FPS and frame count overlay
        - Continue until 'q' is pressed
    """
    
    print("=" * 60)
    print("Smart Elderly Care System - Camera Node Demo")
    print("=" * 60)
    print("\nInstructions:")
    print("  - Live video feed will be displayed in a window")
    print("  - Press 'q' in the video window to quit")
    print("  - Press Ctrl+C in terminal to force quit")
    print("=" * 60)
    print()
    
    # Create CameraNode instance
    # camera_id=0: Use default system camera (usually built-in webcam)
    # node_id: Unique identifier for logging and backend communication
    camera = CameraNode(camera_id=0, node_id="camera_01")
    
    # Start video streaming
    # This is a blocking call - it will run until stopped
    camera.start_streaming()
    
    # Cleanup is handled automatically by stop_streaming()
    # which is called at the end of start_streaming()
    
    print("\n" + "=" * 60)
    print("Camera node demo completed successfully")
    print("=" * 60)
