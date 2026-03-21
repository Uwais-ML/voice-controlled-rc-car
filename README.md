# 🚗 Voice & Vision Controlled RC Car

An AI-based robotic system that controls an RC car using **voice commands** and **real-time hand gesture recognition**, powered by computer vision and speech recognition.

---

## 🔥 Features

- 🎤 Voice Control (Forward, Back, Left, Right, Stop, Speed control)
- 👋 Hand Gesture Control using OpenCV
- 🔄 Dynamic Mode Switching (Voice ↔ Vision)
- ⚡ Real-time communication with ESP32 via sockets
- 🧠 Multi-modal AI system (Speech + Vision)
- - 🌐 Web-based control support via HTTP parsing
- 📱 Compatible with mobile controller apps (WiFi control)
- - 📏 Obstacle detection using ultrasonic sensor
- 🛑 Automatic stop when obstacle is too close

---

## 🧠 How It Works

### 🎤 Voice Control
- Uses Vosk Speech Recognition
- Converts speech → text
- Maps commands to robot movement

### 👁️ Vision Control
- Uses OpenCV for hand detection
- Tracks contour + centroid of hand
- Direction based on position (left/right/center)
- Speed based on contour area

### 📡 Communication
- Python sends commands via sockets
- ESP32 receives and controls motors

---

## ⚙️ Tech Stack

- Python
- OpenCV
- Vosk (Speech Recognition)
- NumPy
- Socket Programming
- ESP32 (Hardware)

---

## 🎮 Controls

### Voice Commands
- "forward"
- "back"
- "left"
- "right"
- "stop"
- "fast"
- "slow"
- "video" (switch to vision mode)

### Vision Controls
- Hand Left → Car moves left
- Hand Center → Car moves forward
- Hand Right → Car moves right
- No hand → Car stops

---
## 🌐 IoT Integration

The system supports HTTP-based communication, allowing the RC car to be controlled from external applications and mobile devices over WiFi.

This makes the system:
- Platform independent
- Easily extendable
- Compatible with existing controller apps

## 🤖 Autonomous Safety Layer

In addition to manual control (voice/vision), the system includes a safety layer using an ultrasonic sensor.

This ensures:
- Collision prevention
- Real-time environment awareness
- Safer navigation

## 🔗 Hardware Code
ESP32 code available here:
https://github.com/choudharyowais473/esp32-rc-car-control

## 📦 Installation

```bash
pip install opencv-python numpy sounddevice vosk
