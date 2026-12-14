# System Architecture

## Overview

The robotic hand is a computer-vision-controlled electromechanical system. The laptop performs image capture and hand-pose processing. The ESP32 receives the resulting actuator commands over USB serial and drives six servos through a PCA9685 PWM controller.

## Data flow

```mermaid
flowchart TD
    A[Laptop camera] --> B[OpenCV video capture]
    B --> C[MediaPipe Hand Landmarker]
    C --> D[21 hand landmarks]
    D --> E[Finger feature / flexion calculation]
    E --> F[Calibration mapping]
    F --> G[One Euro filtering / smoothing]
    G --> H[Serial packet over USB]
    H --> I[ESP32 DevKit V1]
    I --> J[I2C communication]
    J --> K[PCA9685 PWM driver]
    K --> L[Five MG90S finger servos]
    K --> M[MG995 base servo]
    L --> N[Robotic hand movement]
    M --> N
```

## Subsystems

### 1. Vision and processing (computer)

- Captures camera frames using OpenCV.
- Uses MediaPipe Hand Landmarker to detect the hand and its 21 landmarks.
- Computes finger flexion features from selected landmarks/joint angles.
- Applies saved open/closed calibration references.
- Smooths control values to reduce jitter.
- Sends a command packet over the configured serial port.

The exact feature selection and mapping are defined by the committed Python source and calibration files.

### 2. Embedded control (ESP32)

- Receives serial command packets from the computer.
- Parses the five finger targets and the base target.
- Communicates with the PCA9685 using I2C.
- Updates the configured PWM channels.

The final firmware is the source of truth for channel allocation, angle limits, startup position and packet validation.

### 3. Actuation (PCA9685 and servos)

- Five MG90S servos actuate the fingers.
- One MG995 servo rotates the hand horizontally at its base.
- Servo power is supplied by the external 5V SMPS through the PCA9685 servo power rail.

## Interfaces

| Interface | Connection | Purpose |
|---|---|---|
| Camera → PC | USB / built-in camera | Video input |
| PC → ESP32 | USB serial | Actuator command packets |
| ESP32 → PCA9685 | I2C, GPIO 21 SDA and GPIO 22 SCL | PWM controller configuration |
| PCA9685 → servos | PWM signal outputs | Servo position control |
| SMPS → servo rail | 5V DC and GND | External servo power |

## Runtime configuration

The project has used a serial baud rate of 115200. The Python application has used COM5 in the development setup, but this is machine-specific and must be changed to the port assigned on another computer.

The PCA9685 address observed during I2C scanning was `0x40`.

## Important implementation notes

- The camera and MediaPipe inference run on the computer; the ESP32 is not performing the hand-landmark inference.
- The base servo is a separate actuator and is represented as the final field in the serial command.
- Do not assume PCA9685 channel numbers from this diagram. Read the final firmware before documenting exact channel assignments.
- The external servo supply and ESP32 logic supply are separate; all grounds must be common.
