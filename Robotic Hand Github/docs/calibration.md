# Hand Calibration Guide

## Purpose

Calibration establishes the reference measurements for an open hand and a closed hand. The vision application uses these references to normalize observed finger movement into actuator control values.

Calibration is specific to the camera position, hand visibility, user and feature calculation. Recalibrate if the camera setup changes substantially or finger mapping becomes inaccurate.

## Calibration file

The project uses `hand_calibration.json` to store open and closed reference measurements. Keep a backup of a known-good calibration file before recalibrating.

The project has also used a separate `finger_individual_v11.json` file. Its exact role must be confirmed from the final Python code before treating it as a required runtime file or replacing it.

## Keyboard controls

The development application has used the following controls:

| Key | Action |
|---|---|
| `O` | Capture the open-hand reference pose |
| `C` | Capture the closed-hand reference pose |
| `R` | Reset calibration |
| `Q` | Quit the application |

Check the current script for the exact key handling and save behavior before relying on this table in a different version.

## Recommended procedure

1. Place the camera at the intended operating position.
2. Ensure the hand is well lit and fully visible.
3. Keep the palm orientation consistent with normal operation.
4. Start the serial vision application only after confirming the ESP32 is connected and the hand is mechanically safe.
5. Hold a comfortable, fully open hand pose and press `O`.
6. Hold a comfortable closed-fist pose and press `C`.
7. Check the on-screen values and ensure open and closed references are meaningfully different.
8. Save the calibration using the behavior implemented in the current script.
9. Test each finger independently, then test a full fist and open hand.
10. Back up the resulting JSON file.

## Quality checks

- Do not let fingers overlap unnecessarily during calibration.
- Keep the wrist and palm orientation stable.
- Avoid motion blur.
- Do not calibrate at the mechanical end-stop if the user cannot comfortably reproduce that pose.
- Check each finger independently; a full fist alone does not prove independent finger tracking.
- Confirm the base servo remains at its intended neutral position when the hand is not rotating.

## Troubleshooting

| Symptom | Checks |
|---|---|
| Finger does not reach full range | Re-capture open/closed references; inspect selected landmarks and mechanical linkage. |
| One finger behaves differently | Check landmark visibility, calibration values, servo linkage and channel mapping. |
| Unwanted jitter | Improve lighting, stabilize camera, inspect filtering settings. |
| Hand starts partially bent | Check firmware startup position, servo horn alignment and mechanical neutral position. |
| Base moves unexpectedly | Verify the base field in the serial packet and the base servo channel in firmware. |
| Calibration file not found | Check the path resolved by the Python script; do not create a differently named duplicate. |

## Safety

Remove servo power or disconnect mechanical linkages before testing uncertain limits. Keep fingers clear of moving linkages. Never force a servo against a mechanical stop. Calibration values do not override safe mechanical travel limits.

## Reproducibility

When sharing calibration data publicly, include a clearly labelled example calibration only if it is safe and useful for another setup. Explain that users may need to create their own calibration.
