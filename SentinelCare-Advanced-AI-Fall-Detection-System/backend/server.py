"""
Backend Server Implementation

Main server application that coordinates camera nodes and notifications.
Uses Flask to provide REST API endpoints for receiving and monitoring events.

Features:
- Receives events from camera nodes (fall detection, activity recognition, etc.)
- Logs all events with timestamps
- Prints formatted event information for monitoring
- Stores events in database
- Provides REST API for querying events

Author: [Your Name]
Date: [Current Date]
Project: Smart Elderly Care System - Final Year Project
"""

from flask import Flask, request, jsonify
from datetime import datetime
from typing import Dict, List, Optional
import json
import logging
from logging.handlers import RotatingFileHandler
import os
from backend.database import Database

# Import phone notification service (SIMULATED)
try:
    from notifications.phone_notification import SimulatedPhoneNotification
    PHONE_NOTIFICATIONS_AVAILABLE = True
except ImportError:
    PHONE_NOTIFICATIONS_AVAILABLE = False
    print("[Backend Server] Warning: Phone notification module not available")

# Import alert escalation system
try:
    from notifications.alert_escalation import AlertEscalationSystem, AlertType
    ESCALATION_AVAILABLE = True
except ImportError:
    ESCALATION_AVAILABLE = False
    AlertEscalationSystem = None
    AlertType = None

# Import medicine scheduler for missed dose notifications
try:
    from voice_alerts.medicine_scheduler import MedicineScheduler
    MEDICINE_SCHEDULER_AVAILABLE = True
except ImportError:
    MEDICINE_SCHEDULER_AVAILABLE = False
    MedicineScheduler = None

# Initialize Flask application
app = Flask(__name__)

# Configure logging
# This sets up both file logging and console logging for monitoring
log_format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
logging.basicConfig(
    level=logging.INFO,
    format=log_format,
    handlers=[
        # Console handler for real-time monitoring
        logging.StreamHandler(),
        # File handler with rotation (prevents log files from growing too large)
        RotatingFileHandler(
            'backend/logs/server.log',
            maxBytes=10*1024*1024,  # 10MB
            backupCount=5
        )
    ]
)

# Create logs directory if it doesn't exist
os.makedirs('backend/logs', exist_ok=True)

# Get logger instance
logger = logging.getLogger(__name__)

# Initialize database connection
# This stores events persistently for later analysis
db = Database(db_path="elderly_care.db")

# Initialize phone notification service (SIMULATED)
# ⚠️ This is a simulation for demonstration purposes ⚠️
# In production, replace with real SMS/Push notification service
phone_notifier: Optional[SimulatedPhoneNotification] = None
if PHONE_NOTIFICATIONS_AVAILABLE:
    try:
        phone_notifier = SimulatedPhoneNotification(enabled=True)
        logger.info("Phone notification service initialized (SIMULATED MODE)")
    except Exception as e:
        logger.warning(f"Could not initialize phone notifications: {e}")
        phone_notifier = None

# Initialize alert escalation system
# This manages escalation based on response time, severity, and patterns
escalation_system: Optional[AlertEscalationSystem] = None
if ESCALATION_AVAILABLE and phone_notifier:
    try:
        escalation_system = AlertEscalationSystem(phone_notifier)
        logger.info("Alert escalation system initialized")
    except Exception as e:
        logger.warning(f"Could not initialize escalation system: {e}")
        escalation_system = None

# In-memory storage for recent detection events (for quick access)
# In production, this could be replaced with Redis or similar cache
detection_events: List[Dict] = []
MAX_MEMORY_EVENTS = 1000  # Keep last 1000 events in memory


def print_event(event_data: Dict, event_type: str = "EVENT"):
    """
    Print formatted event information to console for monitoring.
    
    This function provides a human-readable display of events for real-time monitoring.
    It formats the event data with colors and clear structure.
    
    Args:
        event_data (dict): Event data dictionary
        event_type (str): Type of event (EVENT, ALERT, WARNING, etc.)
    """
    timestamp = event_data.get('server_timestamp', datetime.now().isoformat())
    node_id = event_data.get('node_id', 'unknown')
    
    # Format timestamp for display
    try:
        dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
        formatted_time = dt.strftime('%Y-%m-%d %H:%M:%S')
    except:
        formatted_time = timestamp
    
    # Print event header
    print("\n" + "=" * 80)
    print(f"[{event_type}] {formatted_time}")
    print("=" * 80)
    print(f"Node ID:        {node_id}")
    
    # Print event-specific information
    if event_type == "FALL DETECTED":
        print(f"⚠️  FALL DETECTED!")
        print(f"Confidence:     {event_data.get('confidence', 0.0):.2%}")
        print(f"Location:       {event_data.get('location', 'Unknown')}")
        if 'reason' in event_data:
            print(f"Reason:         {event_data.get('reason')}")
        if 'drop_detected' in event_data:
            print(f"Drop Detected:  {event_data.get('drop_detected', False)}")
        if 'posture_changed' in event_data:
            print(f"Posture Change: {event_data.get('posture_changed', False)}")
    
    elif event_type == "ACTIVITY":
        activity_class = event_data.get('activity_class', 'Unknown')
        activity_name = event_data.get('activity_name', 'Unknown')
        inactivity_duration = event_data.get('inactivity_duration', 0.0)
        print(f"Activity:       {activity_class} ({activity_name})")
        print(f"Inactivity:     {inactivity_duration:.1f} seconds")
        if 'movement_detected' in event_data:
            print(f"Movement:       {'Detected' if event_data.get('movement_detected') else 'None'}")
    
    elif event_type == "PERSON DETECTION":
        person_detected = event_data.get('person_detected', False)
        confidence = event_data.get('confidence', 0.0)
        num_persons = event_data.get('num_persons', 0)
        print(f"Person:         {'Detected' if person_detected else 'Not Detected'}")
        if person_detected:
            print(f"Confidence:     {confidence:.2%}")
            print(f"Count:          {num_persons}")
    
    else:
        # Generic event printing
        for key, value in event_data.items():
            if key not in ['node_id', 'server_timestamp', 'timestamp']:
                print(f"{key.capitalize():15} {value}")
    
    print("=" * 80 + "\n")


@app.route('/health', methods=['GET'])
def health_check():
    """
    Health check endpoint to verify server is running.
    
    Returns:
        JSON response with server status
    """
    logger.info("Health check requested")
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "service": "Smart Elderly Care System Backend",
        "version": "1.0.0"
    })


@app.route('/api/detections', methods=['POST'])
def receive_detection():
    """
    Receive detection events from camera nodes.
    
    This endpoint receives various types of events:
    - Fall detection events
    - Activity recognition events
    - Person detection events
    - General system events
    
    Expected JSON payload:
    {
        "node_id": "camera_01",
        "timestamp": 1234567890.123,
        "event_type": "fall_detection",  // Optional
        "fall_detected": true,
        "confidence": 0.85,
        "location": "room_101",
        "activity_class": "C1",  // For activity events
        "person_detected": true,  // For person detection events
        ... (other event-specific fields)
    }
    
    Returns:
        JSON response confirming receipt
    """
    try:
        data = request.get_json()
        
        if not data:
            logger.warning("Received empty request body")
            return jsonify({
                "error": "Empty request body",
                "message": "Please provide JSON data"
            }), 400
        
        # Validate required fields
        required_fields = ['node_id', 'timestamp']
        if not all(field in data for field in required_fields):
            logger.warning(f"Missing required fields. Received: {list(data.keys())}")
            return jsonify({
                "error": "Missing required fields",
                "required": required_fields,
                "received": list(data.keys())
            }), 400
        
        # Add server timestamp
        data['server_timestamp'] = datetime.now().isoformat()
        
        # Determine event type for logging and display
        event_type = data.get('event_type', 'detection')
        
        # Determine specific event type based on data
        if data.get('fall_detected', False):
            event_type_display = "FALL DETECTED"
            logger.critical(f"FALL DETECTED by {data['node_id']} at {data.get('location', 'unknown location')}")
        elif 'activity_class' in data:
            event_type_display = "ACTIVITY"
            logger.info(f"Activity update from {data['node_id']}: {data.get('activity_class')}")
        elif 'person_detected' in data:
            event_type_display = "PERSON DETECTION"
            logger.debug(f"Person detection from {data['node_id']}")
        else:
            event_type_display = "EVENT"
            logger.info(f"Event received from {data['node_id']}")
        
        # Store event in database
        try:
            db.insert_detection_event(data)
            logger.debug(f"Event stored in database: {data['node_id']}")
        except Exception as db_error:
            logger.error(f"Database error: {db_error}")
            # Continue even if database fails (graceful degradation)
        
        # Store in memory (for quick access)
        detection_events.append(data)
        
        # Limit memory usage (keep only recent events)
        if len(detection_events) > MAX_MEMORY_EVENTS:
            detection_events.pop(0)  # Remove oldest event
        
        # Print event to console for monitoring
        print_event(data, event_type_display)
        
        # Log to file
        logger.info(f"Event received: {event_type} from {data['node_id']}")
        
        # If fall detected, trigger alert escalation
        if data.get('fall_detected', False):
            logger.critical(
                f"FALL ALERT - Node: {data['node_id']}, "
                f"Location: {data.get('location', 'unknown')}, "
                f"Confidence: {data.get('confidence', 0.0):.2%}"
            )
            
            # Determine fall severity based on confidence and indicators
            confidence = data.get('confidence', 0.0)
            drop_detected = data.get('drop_detected', False)
            posture_changed = data.get('posture_changed', False)
            inactivity_detected = data.get('inactivity_detected', False)
            
            # Calculate severity for escalation
            if confidence >= 0.9 and drop_detected and posture_changed and inactivity_detected:
                severity = "critical"
            elif confidence >= 0.8:
                severity = "high"
            elif confidence >= 0.6:
                severity = "medium"
            else:
                severity = "low"
            
            # Use escalation system if available
            if escalation_system:
                try:
                    alert_id = escalation_system.create_alert(
                        AlertType.FALL_DETECTION,
                        data,
                        severity=severity
                    )
                    logger.info(f"Fall alert created with escalation: {alert_id}, severity: {severity}")
                except Exception as e:
                    logger.error(f"Error creating escalation alert: {e}")
                    # Fallback to direct notification
                    if phone_notifier:
                        phone_notifier.send_fall_alert(data)
            else:
                # Fallback: Direct notification without escalation
                if phone_notifier:
                    try:
                        phone_notifier.send_fall_alert(data)
                        logger.info("Phone notifications sent (SIMULATED) to caregivers")
                    except Exception as e:
                        logger.error(f"Error sending phone notifications: {e}")
        
        # Send activity alerts for extended inactivity (Sleeping - C1)
        elif data.get('activity_class') == 'C1':
            # Extended inactivity detected - may require attention
            if phone_notifier:
                try:
                    phone_notifier.send_activity_alert(data)
                    logger.info("Activity alert sent (SIMULATED) to caregivers")
                except Exception as e:
                    logger.error(f"Error sending activity alert: {e}")
        
        # Handle missed medicine alerts with escalation
        elif data.get('event_type') == 'missed_medicine' or 'missed_dose' in str(data.get('event_type', '')):
            # Missed medicine dose - use escalation system
            if escalation_system:
                try:
                    # Count recent misses for this medicine
                    medicine_name = data.get('medicine_name', 'Unknown')
                    recent_misses = escalation_system._count_recent_misses(medicine_name)
                    
                    # Determine severity based on repeated misses
                    if recent_misses >= 3:
                        severity = "critical"
                    elif recent_misses >= 2:
                        severity = "high"
                    else:
                        severity = "medium"
                    
                    alert_id = escalation_system.create_alert(
                        AlertType.MISSED_MEDICINE,
                        data,
                        severity=severity
                    )
                    logger.info(f"Missed medicine alert created with escalation: {alert_id}")
                except Exception as e:
                    logger.error(f"Error creating missed medicine escalation: {e}")
                    # Fallback
                    if phone_notifier:
                        phone_notifier.send_missed_dose_alert(data)
            else:
                # Fallback: Direct notification
                if phone_notifier:
                    phone_notifier.send_missed_dose_alert(data)
        
        return jsonify({
            "status": "received",
            "message": "Event recorded successfully",
            "event_id": len(detection_events),  # Simple ID (in production, use DB ID)
            "timestamp": data['server_timestamp']
        }), 200
        
    except json.JSONDecodeError as e:
        logger.error(f"JSON decode error: {e}")
        return jsonify({
            "error": "Invalid JSON format",
            "message": str(e)
        }), 400
        
    except Exception as e:
        logger.error(f"Error processing detection event: {e}", exc_info=True)
        return jsonify({
            "error": "Internal server error",
            "message": str(e)
        }), 500


@app.route('/api/detections', methods=['GET'])
def get_detections():
    """
    Retrieve all detection events (with optional filtering).
    
    Query parameters:
        - limit: Maximum number of events to return
        - node_id: Filter by camera node ID
        - fall_detected: Filter by fall detection status (true/false)
    
    Returns:
        JSON array of detection events
    """
    try:
        # Get query parameters
        limit = request.args.get('limit', type=int)
        node_id = request.args.get('node_id')
        fall_detected = request.args.get('fall_detected')
        
        # Filter events
        filtered_events = detection_events.copy()
        
        if node_id:
            filtered_events = [e for e in filtered_events if e.get('node_id') == node_id]
        
        if fall_detected is not None:
            fall_bool = fall_detected.lower() == 'true'
            filtered_events = [e for e in filtered_events if e.get('fall_detected') == fall_bool]
        
        # Apply limit
        if limit:
            filtered_events = filtered_events[-limit:]
        
        return jsonify({
            "count": len(filtered_events),
            "events": filtered_events
        }), 200
        
    except Exception as e:
        return jsonify({
            "error": str(e)
        }), 500


@app.route('/api/nodes', methods=['GET'])
def get_camera_nodes():
    """
    Get list of registered camera nodes.
    
    Returns:
        JSON array of camera node information
    """
    # TODO: Implement actual node registry
    # In production, this would query a database or service registry
    
    nodes = [
        {
            "node_id": "camera_01",
            "location": "room_101",
            "status": "active",
            "last_seen": datetime.now().isoformat()
        }
    ]
    
    return jsonify({
        "count": len(nodes),
        "nodes": nodes
    }), 200


@app.route('/api/stats', methods=['GET'])
def get_statistics():
    """
    Get system statistics.
    
    Returns:
        JSON object with system statistics
    """
    total_detections = len(detection_events)
    fall_detections = sum(1 for e in detection_events if e.get('fall_detected', False))
    
    stats = {
        "total_detections": total_detections,
        "fall_detections": fall_detections,
        "normal_detections": total_detections - fall_detections,
        "uptime": "N/A"  # TODO: Calculate actual uptime
    }
    
    return jsonify(stats), 200


@app.route('/api/events', methods=['POST'])
def receive_event():
    """
    Generic event endpoint for receiving any type of event from camera nodes.
    
    This is a more flexible endpoint that can handle various event types:
    - Fall detection
    - Activity recognition
    - Person detection
    - System status updates
    - Custom events
    
    Expected JSON payload:
    {
        "node_id": "camera_01",
        "timestamp": 1234567890.123,
        "event_type": "fall_detection" | "activity" | "person_detection" | "status",
        "data": {
            // Event-specific data
        }
    }
    
    Returns:
        JSON response confirming receipt
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({"error": "Empty request body"}), 400
        
        # Validate required fields
        if 'node_id' not in data or 'timestamp' not in data:
            return jsonify({
                "error": "Missing required fields: node_id, timestamp"
            }), 400
        
        # Add server timestamp
        data['server_timestamp'] = datetime.now().isoformat()
        event_type = data.get('event_type', 'unknown')
        
        # Log event
        logger.info(f"Event received: {event_type} from {data['node_id']}")
        
        # Store in database
        try:
            db.insert_detection_event(data)
        except Exception as db_error:
            logger.error(f"Database error: {db_error}")
        
        # Store in memory
        detection_events.append(data)
        if len(detection_events) > MAX_MEMORY_EVENTS:
            detection_events.pop(0)
        
        # Print for monitoring
        print_event(data, event_type.upper())
        
        return jsonify({
            "status": "received",
            "message": f"{event_type} event recorded",
            "timestamp": data['server_timestamp']
        }), 200
        
    except Exception as e:
        logger.error(f"Error processing event: {e}", exc_info=True)
        return jsonify({"error": str(e)}), 500


def run_server(host: str = '0.0.0.0', port: int = 5000, debug: bool = False):
    """
    Run the Flask development server with logging and monitoring.
    
    This function starts the backend server and sets up logging.
    The server will:
    - Listen for events from camera nodes
    - Log all events to file and console
    - Print formatted event information for monitoring
    - Store events in database
    
    Args:
        host: Host address to bind to (default: '0.0.0.0' for all interfaces)
        port: Port number to listen on (default: 5000)
        debug: Enable debug mode (default: False)
    
    Example:
        run_server(host='0.0.0.0', port=5000, debug=True)
    """
    print("\n" + "=" * 80)
    print("Smart Elderly Care System - Backend Server")
    print("=" * 80)
    print(f"Starting server on {host}:{port}")
    print(f"Debug mode: {debug}")
    print(f"Logging to: backend/logs/server.log")
    print("=" * 80)
    print("\nServer is ready to receive events from camera nodes.")
    print("Monitoring console output for real-time event display.")
    
    # Phone notification status
    if phone_notifier:
        print(f"\n📱 Phone Notifications: ENABLED (SIMULATED MODE)")
        print(f"   ⚠️  No actual phone notifications will be sent")
        print(f"   Caregivers: {len(phone_notifier.list_caregivers())} registered")
    else:
        print(f"\n📱 Phone Notifications: DISABLED")
    
    # Alert escalation status
    if escalation_system:
        print(f"\n🚨 Alert Escalation: ENABLED")
        print(f"   - Level 1 → Level 2: {escalation_system.escalation_timeouts[EscalationLevel.LEVEL_1_PRIMARY]}s")
        print(f"   - Level 2 → Level 3: {escalation_system.escalation_timeouts[EscalationLevel.LEVEL_2_SECONDARY]}s")
        print(f"   - Escalation based on: Response time, Fall severity, Repeated misses")
    else:
        print(f"\n🚨 Alert Escalation: DISABLED")
    
    print("\nPress Ctrl+C to stop the server.\n")
    
    logger.info(f"Starting backend server on {host}:{port}")
    
    try:
        app.run(host=host, port=port, debug=debug)
    except KeyboardInterrupt:
        print("\n\nShutting down server...")
        logger.info("Server shutdown requested")
    except Exception as e:
        logger.error(f"Server error: {e}", exc_info=True)
        raise


if __name__ == '__main__':
    """
    Main entry point for running the backend server.
    
    This starts the Flask development server that:
    - Receives events from camera nodes via POST requests
    - Logs all events to file and console
    - Prints formatted event information for monitoring
    - Stores events in SQLite database
    - Provides REST API for querying events
    
    Usage:
        python backend/server.py
        
    Or via main.py:
        python main.py --mode backend
    """
    # Run the server
    # Default configuration: listen on all interfaces, port 5000, debug enabled
    run_server(host='0.0.0.0', port=5000, debug=True)
