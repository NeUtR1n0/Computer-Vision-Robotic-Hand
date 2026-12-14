
#include <Arduino.h>
#include <Wire.h>
#include <Adafruit_PWMServoDriver.h>
#include <stdlib.h>
#include <string.h>

#define SDA_PIN 21
#define SCL_PIN 22

#define SERIAL_BAUD 115200

Adafruit_PWMServoDriver pwm(0x40);

const int servoChannels[6] = {0, 1, 2, 3, 4, 5};

const int MIN_PULSE = 500;
const int MAX_PULSE = 2500;

const int START_ANGLE = 0;

char inputBuffer[100];
int bufferIndex = 0;

// ============================================================
// SERVO CONTROL
// ============================================================

void setServoAngle(int channel, int angle) {

    angle = constrain(angle, 0, 180);

    int pulseUs = map(
        angle,
        0,
        180,
        MIN_PULSE,
        MAX_PULSE
    );

    int ticks = (int)(
        pulseUs * 4096.0 / 20000.0
    );

    pwm.setPWM(channel, 0, ticks);
}

// ============================================================
// INITIALIZATION
// ============================================================

void initializeAllServos() {

    Serial.println("Initializing servos at ZERO...");

    for (int i = 0; i < 6; i++) {

        setServoAngle(
            servoChannels[i],
            START_ANGLE
        );

        delay(100);
    }

    delay(1500);

    Serial.println("All six servos at ZERO.");
}

// ============================================================
// SERIAL PACKET PROCESSING
// ============================================================

void processCommand(char *command) {

    char *savePointer = nullptr;

    char *token = strtok_r(
        command,
        ",",
        &savePointer
    );

    if (token == nullptr || strcmp(token, "HAND") != 0) {
        Serial.println("ERROR,Invalid header");
        return;
    }

    int values[6];

    for (int i = 0; i < 6; i++) {

        token = strtok_r(
            nullptr,
            ",",
            &savePointer
        );

        if (token == nullptr) {
            Serial.println("ERROR,Missing angle");
            return;
        }

        char *endPointer;

        long value = strtol(
            token,
            &endPointer,
            10
        );

        if (endPointer == token || *endPointer != '\0') {
            Serial.println("ERROR,Invalid number");
            return;
        }

        if (value < 0 || value > 180) {
            Serial.println("ERROR,Angle outside 0-180");
            return;
        }

        values[i] = (int)value;
    }

    if (strtok_r(nullptr, ",", &savePointer) != nullptr) {
        Serial.println("ERROR,Too many angles");
        return;
    }

    // FIVE FINGER SERVOS

    for (int i = 0; i < 5; i++) {

        setServoAngle(
            servoChannels[i],
            values[i]
        );
    }

    // MG995 BASE SERVO

    setServoAngle(
        servoChannels[5],
        values[5]
    );

    // SEND ACKNOWLEDGEMENT

    Serial.print("ACK,HAND");

    for (int i = 0; i < 6; i++) {
        Serial.print(",");
        Serial.print(values[i]);
    }

    Serial.println();
}

// ============================================================
// SETUP
// ============================================================

void setup() {

    Serial.begin(SERIAL_BAUD);

    Wire.begin(SDA_PIN, SCL_PIN);

    pwm.begin();

    pwm.setPWMFreq(50);

    delay(500);

    initializeAllServos();

    Serial.println("ROBOTIC HAND READY");
    Serial.println("Waiting for Python...");
}

// ============================================================
// MAIN LOOP
// ============================================================

void loop() {

    while (Serial.available()) {

        char incoming = Serial.read();

        if (incoming == '\n') {

            inputBuffer[bufferIndex] = '\0';

            if (bufferIndex > 0) {
                processCommand(inputBuffer);
            }

            bufferIndex = 0;
        }

        else if (incoming != '\r') {

            if (bufferIndex < sizeof(inputBuffer) - 1) {

                inputBuffer[bufferIndex++] = incoming;

            } else {

                bufferIndex = 0;

                Serial.println("ERROR,Command too long");
            }
        }
    }
}
