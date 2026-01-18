# Backend Server Documentation

## Overview

The backend server is a Flask-based REST API that receives, logs, and monitors events from camera nodes in the Smart Elderly Care System.

## Features

- **Event Reception**: Receives events from camera nodes via HTTP POST
- **Logging**: Comprehensive logging to both file and console
- **Monitoring**: Formatted console output for real-time event monitoring
- **Database Storage**: Persistent storage of events in SQLite database
- **REST API**: Query endpoints for retrieving events and statistics

## Installation

Install dependencies:

```bash
pip install Flask flask-cors requests
```

## Running the Server

### Direct Execution

```bash
python backend/server.py
```

### Via main.py

```bash
python main.py --mode backend
```

The server will start on `http://localhost:5000` by default.

## API Endpoints

### Health Check

**GET** `/health`

Check if server is running.

**Response**:
```json
{
  "status": "healthy",
  "timestamp": "2025-01-01T12:00:00",
  "service": "Smart Elderly Care System Backend",
  "version": "1.0.0"
}
```

### Receive Detection Events

**POST** `/api/detections`

Receive detection events from camera nodes.

**Request Body**:
```json
{
  "node_id": "camera_01",
  "timestamp": 1234567890.123,
  "fall_detected": true,
  "confidence": 0.85,
  "location": "room_101",
  "reason": "Drop + Posture change + Inactivity"
}
```

**Response**:
```json
{
  "status": "received",
  "message": "Event recorded successfully",
  "event_id": 1,
  "timestamp": "2025-01-01T12:00:00"
}
```

### Get Detection Events

**GET** `/api/detections`

Retrieve detection events with optional filtering.

**Query Parameters**:
- `limit`: Maximum number of events (optional)
- `node_id`: Filter by camera node ID (optional)
- `fall_detected`: Filter by fall status (optional)

**Example**:
```
GET /api/detections?limit=10&fall_detected=true
```

### Get Statistics

**GET** `/api/stats`

Get system statistics.

**Response**:
```json
{
  "total_detections": 150,
  "fall_detections": 5,
  "normal_detections": 145,
  "uptime": "N/A"
}
```

## Event Types

The server handles various event types:

### Fall Detection Events

```json
{
  "node_id": "camera_01",
  "timestamp": 1234567890.123,
  "fall_detected": true,
  "confidence": 0.85,
  "location": "room_101",
  "reason": "Drop + Posture change + Inactivity",
  "drop_detected": true,
  "posture_changed": true,
  "inactivity_detected": true
}
```

### Activity Recognition Events

```json
{
  "node_id": "camera_01",
  "timestamp": 1234567890.123,
  "event_type": "activity",
  "activity_class": "C2",
  "activity_name": "Idle",
  "inactivity_duration": 45.5,
  "movement_detected": false
}
```

### Person Detection Events

```json
{
  "node_id": "camera_01",
  "timestamp": 1234567890.123,
  "event_type": "person_detection",
  "person_detected": true,
  "confidence": 0.92,
  "num_persons": 1,
  "location": "room_101"
}
```

## Logging

The server logs events to:

1. **Console**: Real-time formatted output for monitoring
2. **File**: `backend/logs/server.log` (rotating, max 10MB, 5 backups)

### Log Levels

- **CRITICAL**: Fall detection alerts
- **INFO**: Normal events and status updates
- **DEBUG**: Detailed debugging information
- **WARNING**: Missing fields or validation issues
- **ERROR**: Server errors and exceptions

## Monitoring

Events are printed to console in a formatted display:

```
================================================================================
[FALL DETECTED] 2025-01-01 12:00:00
================================================================================
Node ID:        camera_01
⚠️  FALL DETECTED!
Confidence:     85.00%
Location:       room_101
Reason:         Drop + Posture change + Inactivity
Drop Detected:  True
Posture Change: True
================================================================================
```

## Testing

### Using Event Sender

Send test events to the server:

```bash
python backend/event_sender.py
```

This will:
1. Check server health
2. Send test fall detection event
3. Send test activity event
4. Send test person detection event

### Using curl

```bash
# Health check
curl http://localhost:5000/health

# Send fall detection event
curl -X POST http://localhost:5000/api/detections \
  -H "Content-Type: application/json" \
  -d '{
    "node_id": "camera_01",
    "timestamp": 1234567890.123,
    "fall_detected": true,
    "confidence": 0.85,
    "location": "room_101"
  }'

# Get events
curl http://localhost:5000/api/detections?limit=10
```

### Using Python requests

```python
import requests

# Send event
response = requests.post(
    "http://localhost:5000/api/detections",
    json={
        "node_id": "camera_01",
        "timestamp": 1234567890.123,
        "fall_detected": True,
        "confidence": 0.85
    }
)
print(response.json())
```

## Database

Events are stored in SQLite database (`elderly_care.db`).

### Database Schema

See `backend/database.py` for schema details.

### Querying Database

```python
from backend.database import Database

db = Database()
events = db.get_detection_events(limit=10, fall_detected=True)
for event in events:
    print(event)
```

## Configuration

Server configuration can be modified in `run_server()`:

```python
run_server(
    host='0.0.0.0',  # Listen on all interfaces
    port=5000,       # Port number
    debug=True       # Enable debug mode
)
```

## Integration with Camera Nodes

Camera nodes should send events to the backend server:

```python
import requests

def send_event_to_backend(event_data, server_url="http://localhost:5000"):
    """Send event to backend server."""
    try:
        response = requests.post(
            f"{server_url}/api/detections",
            json=event_data,
            headers={"Content-Type": "application/json"},
            timeout=5
        )
        return response.status_code == 200
    except Exception as e:
        print(f"Error sending event: {e}")
        return False
```

## File Structure

```
backend/
├── __init__.py
├── server.py          # Main Flask server
├── database.py        # Database operations
├── event_sender.py    # Test utility for sending events
├── README.md          # This file
└── logs/
    └── server.log     # Log file (created automatically)
```

## Troubleshooting

### Server won't start

- Check if port 5000 is already in use
- Verify Flask is installed: `pip install Flask`
- Check for syntax errors in server.py

### Events not being received

- Verify server is running: `curl http://localhost:5000/health`
- Check camera node is sending to correct URL
- Review server logs in `backend/logs/server.log`

### Database errors

- Check database file permissions
- Verify SQLite is available (included in Python)
- Check database path is writable

## Future Enhancements

- WebSocket support for real-time event streaming
- Authentication and authorization
- Rate limiting
- Event filtering and aggregation
- Dashboard for visualization
- Integration with notification services
