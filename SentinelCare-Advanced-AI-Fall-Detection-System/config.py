"""
Configuration Module

Centralized configuration for the Smart Elderly Care System.
Loads settings from environment variables or config files.
"""

import os
from typing import Dict, Optional


class Config:
    """
    Application configuration class.
    """
    
    # Server Configuration
    SERVER_HOST: str = os.getenv("SERVER_HOST", "0.0.0.0")
    SERVER_PORT: int = int(os.getenv("SERVER_PORT", "5000"))
    DEBUG: bool = os.getenv("DEBUG", "False").lower() == "true"
    
    # Backend Server URL (for camera nodes to send events)
    BACKEND_SERVER_URL: str = os.getenv("BACKEND_SERVER_URL", "http://localhost:5000")
    BACKEND_ENABLED: bool = os.getenv("BACKEND_ENABLED", "True").lower() == "true"
    
    # Database Configuration
    DATABASE_PATH: str = os.getenv("DATABASE_PATH", "elderly_care.db")
    
    # Camera Configuration
    DEFAULT_CAMERA_ID: int = int(os.getenv("DEFAULT_CAMERA_ID", "0"))
    FRAME_RATE: int = int(os.getenv("FRAME_RATE", "30"))
    RESOLUTION_WIDTH: int = int(os.getenv("RESOLUTION_WIDTH", "640"))
    RESOLUTION_HEIGHT: int = int(os.getenv("RESOLUTION_HEIGHT", "480"))
    
    # Fall Detection Configuration
    FALL_DETECTION_THRESHOLD: float = float(os.getenv("FALL_DETECTION_THRESHOLD", "0.7"))
    POSE_MODEL_PATH: Optional[str] = os.getenv("POSE_MODEL_PATH", None)
    
    # Notification Configuration
    # Email Settings
    SMTP_SERVER: str = os.getenv("SMTP_SERVER", "smtp.gmail.com")
    SMTP_PORT: int = int(os.getenv("SMTP_PORT", "587"))
    SMTP_USERNAME: Optional[str] = os.getenv("SMTP_USERNAME", None)
    SMTP_PASSWORD: Optional[str] = os.getenv("SMTP_PASSWORD", None)
    
    # SMS Settings (Twilio)
    TWILIO_ACCOUNT_SID: Optional[str] = os.getenv("TWILIO_ACCOUNT_SID", None)
    TWILIO_AUTH_TOKEN: Optional[str] = os.getenv("TWILIO_AUTH_TOKEN", None)
    TWILIO_FROM_NUMBER: Optional[str] = os.getenv("TWILIO_FROM_NUMBER", None)
    
    # Push Notification Settings (Firebase)
    FCM_API_KEY: Optional[str] = os.getenv("FCM_API_KEY", None)
    FCM_PROJECT_ID: Optional[str] = os.getenv("FCM_PROJECT_ID", None)
    
    # Emergency Contacts
    EMERGENCY_CONTACTS: list = os.getenv(
        "EMERGENCY_CONTACTS", 
        "caregiver@example.com,+1234567890"
    ).split(",")
    
    # Camera Node Configuration
    CAMERA_NODES: Dict[str, Dict] = {
        "camera_01": {
            "camera_id": 0,
            "location": "Room 101",
            "enabled": True
        }
    }
    
    @classmethod
    def get_camera_node_config(cls, node_id: str) -> Optional[Dict]:
        """
        Get configuration for a specific camera node.
        
        Args:
            node_id: Camera node identifier
            
        Returns:
            Configuration dictionary or None if not found
        """
        return cls.CAMERA_NODES.get(node_id)
    
    @classmethod
    def validate(cls) -> bool:
        """
        Validate configuration settings.
        
        Returns:
            True if configuration is valid, False otherwise
        """
        # Add validation logic here
        return True


# Create global config instance
config = Config()
