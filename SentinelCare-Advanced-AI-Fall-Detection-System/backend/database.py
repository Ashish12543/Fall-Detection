"""
Database Module

Handles database operations for storing detection events, camera nodes,
and system configuration. Uses SQLite for simplicity (can be upgraded
to PostgreSQL/MySQL for production).
"""

import sqlite3
from datetime import datetime
from typing import Dict, List, Optional
import json


class Database:
    """
    Database handler for the Smart Elderly Care System.
    
    Manages:
    - Detection events storage
    - Camera node registration
    - System configuration
    """
    
    def __init__(self, db_path: str = "elderly_care.db"):
        """
        Initialize database connection.
        
        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = db_path
        self.conn = None
        self._initialize_database()
    
    def _initialize_database(self):
        """Create database tables if they don't exist."""
        self.conn = sqlite3.connect(self.db_path)
        cursor = self.conn.cursor()
        
        # Detection events table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS detection_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                node_id TEXT NOT NULL,
                timestamp REAL NOT NULL,
                server_timestamp TEXT NOT NULL,
                fall_detected INTEGER NOT NULL,
                confidence REAL,
                location TEXT,
                metadata TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Camera nodes table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS camera_nodes (
                node_id TEXT PRIMARY KEY,
                location TEXT,
                status TEXT DEFAULT 'active',
                last_seen TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Notifications table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS notifications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                event_id INTEGER,
                notification_type TEXT NOT NULL,
                recipient TEXT NOT NULL,
                status TEXT DEFAULT 'pending',
                sent_at TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (event_id) REFERENCES detection_events(id)
            )
        ''')
        
        self.conn.commit()
        print("Database initialized successfully")
    
    def insert_detection_event(self, event_data: Dict) -> int:
        """
        Insert a detection event into the database.
        
        Args:
            event_data: Dictionary containing event data
            
        Returns:
            ID of the inserted event
        """
        cursor = self.conn.cursor()
        
        cursor.execute('''
            INSERT INTO detection_events 
            (node_id, timestamp, server_timestamp, fall_detected, confidence, location, metadata)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            event_data.get('node_id'),
            event_data.get('timestamp'),
            event_data.get('server_timestamp', datetime.now().isoformat()),
            1 if event_data.get('fall_detected', False) else 0,
            event_data.get('confidence'),
            event_data.get('location'),
            json.dumps(event_data.get('metadata', {}))
        ))
        
        self.conn.commit()
        return cursor.lastrowid
    
    def get_detection_events(self, limit: Optional[int] = None, 
                            node_id: Optional[str] = None,
                            fall_detected: Optional[bool] = None) -> List[Dict]:
        """
        Retrieve detection events from the database.
        
        Args:
            limit: Maximum number of events to return
            node_id: Filter by camera node ID
            fall_detected: Filter by fall detection status
            
        Returns:
            List of detection event dictionaries
        """
        cursor = self.conn.cursor()
        
        query = "SELECT * FROM detection_events WHERE 1=1"
        params = []
        
        if node_id:
            query += " AND node_id = ?"
            params.append(node_id)
        
        if fall_detected is not None:
            query += " AND fall_detected = ?"
            params.append(1 if fall_detected else 0)
        
        query += " ORDER BY timestamp DESC"
        
        if limit:
            query += " LIMIT ?"
            params.append(limit)
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        
        # Convert to list of dictionaries
        columns = [desc[0] for desc in cursor.description]
        events = [dict(zip(columns, row)) for row in rows]
        
        return events
    
    def register_camera_node(self, node_id: str, location: str):
        """
        Register or update a camera node.
        
        Args:
            node_id: Unique camera node identifier
            location: Physical location of the camera
        """
        cursor = self.conn.cursor()
        
        cursor.execute('''
            INSERT OR REPLACE INTO camera_nodes (node_id, location, last_seen)
            VALUES (?, ?, ?)
        ''', (node_id, location, datetime.now().isoformat()))
        
        self.conn.commit()
    
    def get_camera_nodes(self) -> List[Dict]:
        """
        Get all registered camera nodes.
        
        Returns:
            List of camera node dictionaries
        """
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM camera_nodes")
        
        columns = [desc[0] for desc in cursor.description]
        rows = cursor.fetchall()
        
        return [dict(zip(columns, row)) for row in rows]
    
    def close(self):
        """Close database connection."""
        if self.conn:
            self.conn.close()


if __name__ == "__main__":
    # Example usage
    db = Database()
    
    # Register a camera node
    db.register_camera_node("camera_01", "room_101")
    
    # Insert a detection event
    event = {
        "node_id": "camera_01",
        "timestamp": datetime.now().timestamp(),
        "fall_detected": False,
        "confidence": 0.5,
        "location": "room_101"
    }
    event_id = db.insert_detection_event(event)
    print(f"Inserted event with ID: {event_id}")
    
    # Retrieve events
    events = db.get_detection_events(limit=10)
    print(f"Retrieved {len(events)} events")
    
    db.close()
