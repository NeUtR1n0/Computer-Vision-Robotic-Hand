# **COMPUTER VISION ROBOTIC HAND** 

## **Complete Project Documentation & Technical Setup Guide** 

**Repository:** Computer-Vision-Robotic-Hand **Project Category:** Robotics | Embedded Systems | Computer Vision | Human-Robot Interaction 

**Controller:** ESP32 DevKit V1 

**Programming Languages:** Python and C++ 

**Frameworks:** Arduino Framework, PlatformIO, MediaPipe and OpenCV 

## **1. PROJECT OVERVIEW** 

## **1.1 Introduction** 

The Computer Vision Robotic Hand is a hand-mimicking robotic system designed to replicate human hand movements using real-time computer vision. 

The system captures a person's hand movements through a laptop camera, identifies hand landmarks using Google's MediaPipe Hand Landmarker, processes the detected landmarks using Python and OpenCV, and converts finger movements into servo motor commands. 

These commands are transmitted to an ESP32 microcontroller through serial communication. The ESP32 communicates with a PCA9685 PWM servo driver, which controls the servo motors responsible for the movement of the robotic hand. 

The system supports independent finger movement and horizontal rotation of the entire hand through a separate base servo. 

## **1.2 Project Objectives** 

- Develop a computer-vision-based robotic hand control system. 

- Track human hand movements in real time. 

- Detect individual finger positions and flexion. 

- Convert human finger movements into corresponding robotic servo movements. 

- Implement individual finger control. 

- Establish reliable communication between Python and ESP32. 

- Develop a calibration mechanism for improving movement accuracy. 

- Integrate embedded hardware and computer vision into one functional system. 

## **1.3 Working Principle** 

The project operates through the following stages: 

1. A laptop camera captures the user's hand. 

2. MediaPipe identifies 21 hand landmarks. 

3. Python processes the landmark coordinates. 

4. Finger angles and flexion values are calculated. 

5. Calibration parameters map the detected movement into servo commands. 

6. Filtered commands are transmitted through USB serial communication. 

7. ESP32 receives and processes the commands. 

8. PCA9685 generates PWM signals for the connected servo motors. 

9. The robotic hand reproduces the detected movements. 

## **2. SYSTEM ARCHITECTURE** 

The project consists of two major subsystems. 

## **2.1 Computer Vision Subsystem** 

Responsible for: 

- Camera input. 

- Hand detection. 

- Landmark tracking. 

- Finger flexion calculation. 

- Calibration. 

- Filtering and smoothing. 

- Serial communication. 

Technologies: 

- Python 

- OpenCV 

- MediaPipe 

- NumPy 

- PySerial 

## **2.2 Embedded Control Subsystem** 

Responsible for: 

- Receiving serial commands. 

- Processing finger positions. 

- Controlling servo angles. 

- Generating PWM signals. 

- Initializing servo positions. 

Technologies: 

- ESP32 DevKit V1 

- Arduino Framework 

- PlatformIO(because VS code is used as the IDE ) 

- PCA9685 

- Adafruit PWM Servo Driver library 

## **2.3 Architecture Diagram** 

Camera Input 

↓ MediaPipe Hand Landmark Detection ↓ Landmark Processing and Finger Angle Calculation ↓ Calibration and Filtering ↓ Python Serial Communication ↓ ESP32 Microcontroller ↓ PCA9685 PWM Servo Driver ↓ Five Finger Servos + One Base Servo ↓ Robotic Hand Movement 

## **3. HARDWARE COMPONENTS** 

|**Component**|**Quantity**|**Purpose**|
|---|---|---|
|ESP32 DevKit V1|1|Main microcontroller|
|PCA9685 16-channel PWM driver|1|Servo control|
|MG90S metal gear servo|5|Individual finger movement|
|MG995 servo|1|Horizontal base rotation|
|5V 50W SMPS|1|External servo power supply|
|USB cable|1|ESP32 programming and serial<br>communication|
|Robotic hand mechanical<br>assembly|1|Physical hand mechanism|
|Connecting wires|As required  i|Electrical connections|
|Laptop with webcam|1|Computer vision processing|



**Note:** The project uses five MG90S servos for the fingers and one MG995 servo for horizontal rotation of the entire hand. 

## **4. HARDWARE CONNECTIONS AND WIRING** 

## **4.1 ESP32 to PCA9685 Connections** 

The PCA9685 communicates with the ESP32 through the I2C protocol. 

The following connections are used: 

## **ESP32 DevKit V1 PCA9685** 

|GPIO 21|SDA|
|---|---|
|GPIO 22|SCL|
|3V3|VCC|
|GND|GND|



The I2C address detected during hardware testing was: 

0x40 

The additional address 0x70 may appear during an I2C scan because of the PCA9685's broadcast/all-call address. 

## **4.2 PCA9685 to Servo Connections** 

The five finger servos and the base servo are connected to the PWM output channels of the PCA9685. 

Each servo has three connections: 

## **Servo wire Connection** 

Signal Corresponding PCA9685 channel signal pin VCC External 5V servo supply GND Common ground 

The typical servo wire colours are: 

- Brown/Black: Ground 

- Red: Power 

- Orange/Yellow: Signal 

**Important:** Verify the actual wire colours and polarity of each servo before connecting. 

The project uses separate servo channels for finger and base movement. Confirm the final channel assignments from the working firmware before publishing the wiring diagram. 

## **4.3 External Power Supply** 

The project uses a 5V, 50W switched-mode power supply. 

Its nominal output current capacity is: 



<!-- Start of picture text -->
I  = P<br>V<br><!-- End of picture text -->

The external supply powers the servo motors through the PCA9685 servo power terminals. 

## **Power Distribution** 

## **Power supply Connection** 

+5V DC PCA9685 V+ GND PCA9685 GND GND ESP32 GND 

The ESP32 is powered through USB during development. 

## **Critical electrical precautions:** 

1. Do not power the servo motors from the ESP32 3.3V or 5V output. 

2. Connect the external servo supply to the PCA9685 servo power input, not its logic VCC. 

3. Maintain a common ground between ESP32, PCA9685 and the external power supply. 

4. Check the SMPS output voltage and polarity before connecting the servos. 

5. Never connect the mains AC terminals of the SMPS while the circuit is exposed or being handled. 

6. Use suitable wiring, connectors and protection for the servo current. 

7. Verify that the power supply can handle simultaneous servo loads, including startup and stall currents. 

The PCA9685 logic supply and servo supply are separate electrical connections. 

## **4.4 Servo Channel Mapping** 

The project uses six servo motors: 

## **Servo Function** 

MG90S 1 Thumb 

MG90S 2 Index finger 

MG90S 3 Middle finger 

MG90S 4 Ring finger 

MG90S 5 Little finger 

MG995 6 Horizontal base rotation 

The base servo controls the horizontal rotation of the entire robotic hand. 

The exact PCA9685 channel allocation should be recorded from the final working firmware. 

## **4.5 Wiring Diagram** 

A detailed wiring diagram should be included in: 

hardware/wiring_diagram.png 

The diagram should illustrate: 

- ESP32 to PCA9685 I2C connections. 

- PCA9685 logic power. 

- External 5V servo power. 

- Common ground. 

- All six servo connections. 

- Individual servo channel labels. 

## **5. SOFTWARE REQUIREMENTS** 

## **5.1 Development Environment** 

The project uses the following software: 

|**Software**|**Purpose**|
|---|---|
|Visual Studio Code <br>PlatformIO|Development environment<br>ESP32 firmware development|
|Python|Computer vision processing|
|OpenCV|Camera processing|
|MediaPipe|Hand landmark detection|
|NumPy|Numerical processing|
|PySerial|Serial communication|



## **5.2 Python Dependencies** 

The main Python dependencies include: 

- opencv-python 

- mediapipe 

- numpy 

- pyserial 

The exact dependency versions should be recorded from the working environment in requirements.txt. 

## **5.3 ESP32 Firmware Dependencies** 

The ESP32 firmware uses: 

- PlatformIO 

- Arduino Framework 

- Adafruit PWM Servo Driver library 

The PlatformIO configuration is stored in: 

firmware/platformio.ini 

## **7. SOFTWARE INSTALLATION AND CONFIGURATION** 

## **7.1 Install Visual Studio Code** 

Download and install Visual Studio Code. 

<u>https://code.visualstudio.com/</u> 

Install the PlatformIO IDE extension for ESP32 firmware development. 

## **7.2 Install Python** 

Install a compatible Python version. 

Verify the installation: 

python --version 

Verify pip: 

pip --version 

## **7.3 Set Up the Python Environment** 

Open a terminal inside the vision directory. 

Create a virtual environment: 

python -m venv .venv 

Activate it on Windows: 

.venv\Scripts\activate 

Install dependencies: 

pip install -r requirements.txt 

## **7.4 MediaPipe Model Installation** 

The project uses Google's MediaPipe Hand Landmarker model. 

The required model file is: 

hand_landmarker.task 

Download the official model from: 

<u>https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/ float16/1/hand_landmarker.task</u> 

Place it inside: 

vision/ 

└── models/ 

└── hand_landmarker.task 

The Python application must reference the correct model path. 

## **7.5 Configure ESP32 Firmware** 

1. Open Visual Studio Code. 

2. Open the firmware directory. 

3. Allow PlatformIO to initialize the project. 

4. Check the ESP32 board configuration in platformio.ini. 

5. Connect the ESP32 through USB. 

6. Select the correct serial port. 

7. Build the firmware. 

8. Upload the firmware. 

The firmware should initialize the PCA9685 and configure the servo channels before accepting movement commands. 

## **8. HAND CALIBRATION** 

## **8.1 Purpose** 

Calibration converts detected human finger movement into usable robotic hand servo positions. 

Different users, camera positions and hand geometries can produce different landmark measurements. 

Therefore, calibration is necessary to establish the open and closed reference positions. 

## **8.2 Calibration File** 

The project stores calibration information in: 

hand_calibration.json 

The file contains open and closed reference measurements for the finger landmarks used by the application. 

## **8.3 Calibration Procedure** 

The calibration interface uses the following keyboard controls: 

## **Key Function** 

- O Capture open-hand pose 

- C Capture closed-hand pose 

- R Reset calibration 

- Q Quit application 

Recommended procedure: 

1. Position the hand in front of the camera. 

2. Keep the palm visible. 

3. Capture the fully open hand using O. 

4. Capture the closed fist using C. 

5. Check the detected finger values. 

6. Save the calibration. 

7. Restart tracking and verify the movements. 

## **8.4 Calibration Considerations** 

- Keep the camera position consistent. 

- Avoid excessive lighting changes. 

- Keep the hand inside the camera frame. 

- Avoid obstructing the fingers. 

- Ensure the open and closed poses are clearly distinguishable. 

- Recalibrate if the mapping becomes inaccurate. 

## **9. COMPUTER VISION IMPLEMENTATION** 

## **9.1 MediaPipe Hand Landmarker** 

MediaPipe identifies 21 landmarks on the human hand. 

These landmarks represent: 

- Wrist. 

- Thumb joints. 

- Index finger joints. 

- Middle finger joints. 

- Ring finger joints. 

- Little finger joints. 

The detected landmark coordinates are processed to estimate finger movement. 

## **9.2 Finger Flexion Calculation** 

The application uses selected finger-joint measurements to estimate flexion. 

The measurements are calibrated against the user's open and closed hand positions. A normalized flexion value can be represented as: 



<!-- Start of picture text -->
θ  - θ open<br>F  =<br>θ closed− θ open<br><!-- End of picture text -->

Where: 

- (F) = Normalized flexion. 

- (\theta) = Current measured angle. 

- (\theta_{open}) = Open-hand reference. 

- (\theta_{closed}) = Closed-hand reference. 

The normalized value is then constrained to the intended control range. 

The exact angle selection and mapping are implemented in the Python application. 

## **9.3 Filtering and Smoothing** 

The project uses a One Euro Filter to reduce unwanted movement fluctuations. The filtering configuration includes: 

- Minimum cutoff: 1.0 

- Beta: 0.05 

- Derivative cutoff: 1.0 

Filtering helps reduce jitter and provides smoother servo movement. 

## **10. SERIAL COMMUNICATION PROTOCOL** 

The computer vision subsystem communicates with the ESP32 using USB serial communication. 

The project uses a baud rate of: 

115200 

## **10.1 Command Format** 

The transmitted packet follows this structure: 

HAND,<thumb>,<index>,<middle>,<ring>,<little>,<base> 

Each field represents the corresponding finger or base position. 

## **Field Description** 

HAND Packet identifier 

thumb Thumb position 

index Index finger position 

middle Middle finger position 

ring Ring finger position little Little finger position 

base Horizontal base servo position 

## **10.2 Example Command** 

HAND,8,12,4,4,0,90 

## **10.3 Example ESP32 Acknowledgement** 

ACK,HAND,8,12,4,4,0,90 

The acknowledgement indicates that the ESP32 has processed the received command. 

The exact valid ranges, packet validation rules and update intervals should be documented according to the final firmware and Python implementation. 

## **11. SERVO CONTROL** 

The PCA9685 is used to control the servo motors through PWM signals. 

It provides multiple independent PWM channels, reducing the direct PWM control requirements of the ESP32. 

The five MG90S servos control individual finger movement. 

The MG995 servo controls horizontal rotation of the robotic hand. 

The application initializes servo positions and subsequently updates them according to the received movement commands. 

Servo limits should be configured according to the mechanical constraints of the assembled hand. 

Avoid commanding a servo beyond its safe mechanical travel range. 

## **12. TROUBLESHOOTING** 

|**Problem**|**Possible solution**|
|---|---|
|ESP32 not detected|Check USB cable and drivers|
|Upload failure|Check COM port and BOOT procedure|
|PCA9685 not detected|Check SDA, SCL, VCC and GND|
|Servo not moving|Check external supply and signal wiring|
|Multiple servos behave incorrectly|Verify channel allocation|
|Hand tracking unavailable|Check camera permissions and model path|
|Hand tracking jitter|Check lighting, camera position and filtering|
|Finger movement inaccurate|Recalibrate open and closed poses|
|Serial communication failure|Verify COM port and baud rate|
|Base servo moves unexpectedly|Check base channel mapping and command values|



## **13. TESTING AND VALIDATION** 

The project was developed and tested through individual hardware and software stages. The validation process included: 

1. ESP32 board detection and firmware uploading. 

2. I2C communication verification. 

3. PCA9685 address detection. 

4. Individual servo testing. 

5. Finger servo integration. 

6. Base servo testing. 

7. Camera-based hand tracking. 

8. Open and closed pose calibration. 

9. Serial communication between Python and ESP32. 

10. Integrated robotic hand movement testing. 

The five finger servos and the separate base servo were tested as part of the hardware integration process. 

## **14. RESULTS** 

The completed prototype integrates computer vision, embedded control and servo-based mechanical actuation. 

The system is designed to reproduce human hand movements through camera-based tracking and individual servo control. 

The main engineering outcome is the integration of: 

- Real-time hand landmark detection. 

- Finger movement estimation. 

- Calibration-based control. 

- Serial communication. 

- Multi-servo actuation. 

- Horizontal robotic hand rotation. 

Actual measured latency, tracking accuracy and repeatability should be added only after systematic testing. 

## **15. LIMITATIONS** 

The current prototype has several practical limitations: 

- Performance depends on camera visibility and lighting. 

- Finger tracking can become less reliable when fingers overlap. 

- Servo accuracy depends on mechanical construction and calibration. 

- Mechanical backlash and servo tolerances can affect movement. 

- The system requires a connected computer for real-time vision processing. 

- The external power supply must support simultaneous servo loads. 

The project is a functional robotic hand prototype and should not be represented as a certified medical prosthesis. 

## **16. FUTURE IMPROVEMENTS** 

Potential future developments include: 

1. Improved individual finger-joint control. 

2. More robust finger occlusion handling. 

3. Improved tracking and motion prediction. 

4. Machine-learning-based movement estimation. 

5. Wireless communication between computer and robotic hand. 

6. Embedded or edge-based inference. 

7. Improved mechanical design and joint movement. 

8. Force and tactile feedback. 

9. Gesture recognition. 

10. Performance benchmarking and optimization. 

These are potential improvements rather than claims about existing functionality. 

## **17. REFERENCES AND RESOURCES** 

- MediaPipe: <u>https://ai.google.dev/edge/mediapipe/solutons/vision/hand_landmarkeri</u> 

- OpenCV: <u>https://opencv.org/</u> 

- ESP32 Documentation: <u>https://docs.espressif.com/</u> 

- PlatformIO: <u>https://platormio.org/f</u> 

- Adafruit PCA9685 Library: <u>https://github.com/adafruit/Adafruit-PWM-Servo-DriverLibrary</u> 

- Python: <u>https://www.python.org/</u> 

## **18. PROJECT CREDITS** 

**Project:** Computer Vision Robotic Hand 

## **Primary Development Areas:** 

- Computer Vision 

- Embedded Systems 

- Robotics 

- Hardware Integration 

- Python Programming 

- ESP32 Firmware Development 

This repository contains the source code, hardware documentation, software setup instructions and supporting materials required to understand and reproduce the project. 

_End of Project Documentation._ 

