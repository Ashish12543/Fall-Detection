# 🏥 Smart Elderly Care System

A Python-based intelligent monitoring system for elderly care facilities that uses camera nodes, a backend server, and phone notifications to detect falls and alert caregivers in real-time.

![Python](https://img.shields.io/badge/Python-3.8%2B-blue?logo=python)
![Status](https://img.shields.io/badge/Status-Development-yellow)
![License](https://img.shields.io/badge/License-MIT-green)

---

## 📋 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Project Structure](#project-structure)
- [Installation](#installation)
- [Configuration](#configuration)
- [Usage](#usage)
- [Architecture](#architecture)
- [API Documentation](#api-documentation)
- [Development](#development)
- [License](#license)

---

## 🎯 Overview

The **Smart Elderly Care System** is designed to monitor elderly residents using camera nodes that detect falls and other emergencies. When a fall is detected, the system automatically sends notifications to caregivers via SMS, email, or push notifications.

### Key Components

1. **Camera Nodes** - Capture and process video streams for fall detection
2. **Backend Server** - Coordinates camera nodes, stores events, and manages notifications
3. **Notification Service** - Sends alerts via multiple channels (SMS, Email, Push)

---

## ✨ Features

- 🎥 **Multi-Camera Support** - Deploy multiple camera nodes throughout a facility
- 🤖 **AI-Powered Fall Detection** - Uses pose estimation to detect falls accurately
- 📱 **Multi-Channel Notifications** - SMS, Email, and Push notifications
- 📊 **Event Logging** - Stores all detection events in a database
- 🔌 **RESTful API** - Easy integration with other systems
- ⚙️ **Configurable** - Adjustable detection thresholds and settings

---

## 📁 Project Structure

```
Smart-Elderly-Care-System/
│
├── camera_nodes/              # Camera node modules
│   ├── __init__.py
│   ├── camera_node.py         # Main camera node implementation
│   └── fall_detector.py       # Fall detection algorithm
│
├── backend/                    # Backend server modules
│   ├── __init__.py
│   ├── server.py              # Flask REST API server
│   └── database.py            # Database operations
│
├── notifications/              # Notification modules
│   ├── __init__.py
│   └── notification_service.py  # SMS, Email, Push notifications
│
├── config.py                  # Centralized configuration
├── main.py                    # Main entry point
├── requirements.txt           # Python dependencies
├── .gitignore                # Git ignore rules
└── README.md                 # This file
```

---

## 🚀 Installation

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- Camera/webcam (for testing)

### Setup Steps

1. **Clone the repository** (or navigate to project directory)
   ```bash
   cd Smart-Elderly-Care-System
   ```

2. **Create a virtual environment** (recommended)
   ```bash
   python -m venv venv
   
   # On Windows
   venv\Scripts\activate
   
   # On Linux/Mac
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables** (optional)
   Create a `.env` file in the root directory:
   ```env
   SERVER_HOST=0.0.0.0
   SERVER_PORT=5000
   DEBUG=True
   SMTP_USERNAME=your_email@gmail.com
   SMTP_PASSWORD=your_password
   TWILIO_ACCOUNT_SID=your_twilio_sid
   TWILIO_AUTH_TOKEN=your_twilio_token
   ```

---

## ⚙️ Configuration

Configuration can be set via:

1. **Environment variables** (recommended for sensitive data)
2. **config.py** file (for default values)

### Key Configuration Options

- `SERVER_HOST` - Backend server host (default: `0.0.0.0`)
- `SERVER_PORT` - Backend server port (default: `5000`)
- `FALL_DETECTION_THRESHOLD` - Detection sensitivity (default: `0.7`)
- `SMTP_SERVER` - Email server address
- `TWILIO_ACCOUNT_SID` - Twilio account SID for SMS
- `EMERGENCY_CONTACTS` - Comma-separated list of contact info

See `config.py` for all available options.

---

## 💻 Usage

### Starting the Backend Server

```bash
python main.py --mode backend
```

Or directly:
```bash
python backend/server.py
```

The server will start on `http://localhost:5000` by default.

### Starting a Camera Node

```bash
python main.py --mode camera --node-id camera_01 --camera-id 0
```

This starts a camera node that:
- Connects to camera device 0
- Processes video frames
- Sends detection results to the backend server

### Testing the API

**Health Check:**
```bash
curl http://localhost:5000/health
```

**Get Detection Events:**
```bash
curl http://localhost:5000/api/detections
```

**Get Camera Nodes:**
```bash
curl http://localhost:5000/api/nodes
```

---

## 🏗️ Architecture

```
┌─────────────────┐
│  Camera Node 1  │──┐
└─────────────────┘  │
                     │
┌─────────────────┐  │    ┌──────────────┐    ┌──────────────────┐
│  Camera Node 2  │──┼───▶│ Backend      │───▶│ Notification     │
└─────────────────┘  │    │ Server       │    │ Service          │
                     │    │              │    │                  │
┌─────────────────┐  │    │ - REST API   │    │ - SMS            │
│  Camera Node N  │──┘    │ - Database   │    │ - Email          │
└─────────────────┘       │ - Events     │    │ - Push           │
                          └──────────────┘    └──────────────────┘
```

### Data Flow

1. Camera nodes capture video frames
2. Fall detection algorithm processes frames
3. Detection results sent to backend server via HTTP POST
4. Backend stores events in database
5. If fall detected, notification service sends alerts
6. Caregivers receive notifications via configured channels

---

## 📡 API Documentation

### Endpoints

#### `GET /health`
Health check endpoint.

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2025-01-01T12:00:00",
  "service": "Smart Elderly Care System Backend"
}
```

#### `POST /api/detections`
Receive detection data from camera nodes.

**Request Body:**
```json
{
  "node_id": "camera_01",
  "timestamp": 1234567890.123,
  "fall_detected": true,
  "confidence": 0.85,
  "location": "room_101"
}
```

#### `GET /api/detections`
Retrieve detection events.

**Query Parameters:**
- `limit` - Maximum number of events (optional)
- `node_id` - Filter by camera node (optional)
- `fall_detected` - Filter by fall status (optional)

#### `GET /api/nodes`
Get list of registered camera nodes.

#### `GET /api/stats`
Get system statistics.

---

## 🔧 Development

### Running Tests

```bash
pytest
```

### Code Formatting

```bash
black .
```

### Linting

```bash
flake8 .
```

### Adding New Features

1. Create feature branch: `git checkout -b feature/new-feature`
2. Make changes and test
3. Commit: `git commit -m "Add new feature"`
4. Push: `git push origin feature/new-feature`
5. Create pull request

---

## 📝 TODO / Future Enhancements

- [ ] Implement actual pose estimation model integration
- [ ] Add real-time video streaming to web dashboard
- [ ] Implement user authentication and authorization
- [ ] Add web dashboard for monitoring
- [ ] Support for multiple pose estimation models
- [ ] Machine learning model training pipeline
- [ ] Docker containerization
- [ ] Unit tests and integration tests
- [ ] Performance optimization for edge devices

---

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 👥 Authors

- Your Name - *Initial work*

---

## 🙏 Acknowledgments

- Inspired by fall detection research and elderly care initiatives
- Uses open-source computer vision libraries
- Built with Flask, OpenCV, and other amazing Python libraries

---

## 📧 Contact

For questions or support, please open an issue on GitHub.

---

**Note:** This is a development/research project. For production use, ensure proper security measures, data privacy compliance, and thorough testing.
