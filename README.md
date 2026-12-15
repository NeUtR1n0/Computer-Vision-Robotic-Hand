# Computer Vision Robotic Hand

A robotic hand that mimics your hand in real time. A webcam and MediaPipe track
21 hand landmarks, Python computes finger flexion, and an ESP32 drives six servos
through a PCA9685.

![demo](Media/7)

## How it works
```mermaid
flowchart LR
A[Webcam] --> B[MediaPipe landmarks]
B --> C[Finger flexion + calibration]
C --> D[One Euro filter]
D -->|USB serial 115200| E[ESP32]
E -->|I2C| F[PCA9685]
F --> G[5 finger servos + base servo]
```

## Features
- Individual control of all five fingers plus horizontal base rotation
- Per-user open/closed calibration
- One Euro filter for smooth, low-jitter motion

## Hardware
ESP32 DevKit V1, PCA9685, 5x MG90S, 1x MG995, 5V 50W SMPS, webcam

## Quick start
1. `cd vision && python -m venv .venv && .venv\Scripts\activate`
2. `pip install -r requirements.txt`
3. Download `hand_landmarker.task` into `vision/models/` (link in the docs)
4. Open `firmware/` in VS Code with PlatformIO, build and upload to the ESP32
5. Run the Python app, press `O` (open hand) then `C` (closed fist) to calibrate

## Documentation
Full wiring, protocol and troubleshooting:(docs/)

## Limitations
Needs good lighting, fingers can be lost when overlapping, and a computer is required for vision processing.

## Author
Shayantan Narayan Bose, B.Tech Electrical Engineering, Techno Main Salt Lake
