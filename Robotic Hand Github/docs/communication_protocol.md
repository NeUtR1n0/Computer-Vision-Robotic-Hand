# Serial Communication Protocol

## Overview

The Python vision application communicates with the ESP32 over USB serial. The development configuration used a baud rate of **115200**.

The command carries five finger values and one base-rotation value.

## Host-to-device command

```text
HAND,<thumb>,<index>,<middle>,<ring>,<little>,<base>
```

Example observed during development:

```text
HAND,8,12,4,4,0,90
```

| Field position | Name | Meaning |
|---:|---|---|
| 1 | `HAND` | Packet identifier |
| 2 | `thumb` | Thumb actuator target |
| 3 | `index` | Index finger target |
| 4 | `middle` | Middle finger target |
| 5 | `ring` | Ring finger target |
| 6 | `little` | Little finger target |
| 7 | `base` | Horizontal base-rotation target |

The example values are illustrative of an observed packet, not a declaration of the complete valid range. Confirm value limits and units in both the Python sender and ESP32 receiver before implementing another client.

## Device acknowledgement

An acknowledgement observed during development:

```text
ACK,HAND,8,12,4,4,0,90
```

This indicates that the ESP32 returned an acknowledgement containing the command values. Confirm whether the firmware sends this acknowledgement for every valid packet or only under particular conditions.

## Connection settings

| Parameter | Development setting |
|---|---|
| Transport | USB serial |
| Baud rate | 115200 |
| Development COM port | COM5 |
| Packet identifier | `HAND` |
| Acknowledgement prefix | `ACK` |

The COM port is assigned by the operating system and will differ between computers. Select the correct port in the Python configuration.

## Packet framing and parsing

The final source code should be treated as authoritative for:
- Line terminator (`\n`, `\r\n` or another delimiter).
- Whether whitespace is accepted.
- Integer or floating-point parsing.
- Number of required fields.
- Invalid packet handling.
- Timeout and reconnection behavior.
- Acknowledgement frequency.
- Accepted numeric ranges.

Do not infer these details from the example packet alone.

## Debugging checklist

1. Confirm the ESP32 appears as a serial device.
2. Select the correct COM port.
3. Confirm the baud rate is 115200 on both sides.
4. Ensure no other application has the serial port open.
5. Confirm each command contains the `HAND` identifier and six numeric values.
6. Inspect the ESP32 serial monitor for received packets and acknowledgements.
7. Verify the base value is present; the base actuator must not be silently omitted.
8. If movement is incorrect, compare parsed values with the firmware's servo-channel mapping.

## Safety and reliability

- Validate packet length and numeric ranges in firmware.
- Use safe servo limits based on the actual mechanism.
- Define a safe behavior for serial disconnection.
- Avoid uncontrolled repeated commands if parsing fails.
- Keep the base servo at a known safe position when no valid command is available.
