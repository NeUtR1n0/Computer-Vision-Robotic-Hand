
import cv2
import json
import time
import serial
import numpy as np
import mediapipe as mp

from pathlib import Path
from collections import deque
from mediapipe.tasks import python
from mediapipe.tasks.python import vision


# ============================================================
# PATHS AND CONFIGURATION
# ============================================================

ROOT = Path(__file__).resolve().parents[1]

MODEL_PATH = ROOT / "models" / "hand_landmarker.task"

INDIVIDUAL_CALIBRATION_PATH = (
    Path(__file__).resolve().parent / "finger_individual_v11.json"
)

CAMERA_INDEX = 0
CAMERA_WIDTH = 960
CAMERA_HEIGHT = 540

MAX_HANDS = 2

SERIAL_PORT = "COM5"
SERIAL_BAUD = 115200
SERIAL_INTERVAL = 0.035

FINGER_MIN_ANGLE = 0
FINGER_MAX_ANGLE = 180

FINGERS = [
    "thumb",
    "index",
    "middle",
    "ring",
    "little"
]

FINGER_JOINTS = {
    "thumb": [(1, 2, 3), (2, 3, 4)],
    "index": [(5, 6, 7), (6, 7, 8)],
    "middle": [(9, 10, 11), (10, 11, 12)],
    "ring": [(13, 14, 15), (14, 15, 16)],
    "little": [(17, 18, 19), (18, 19, 20)]
}

FINGER_SENSITIVITY = {
    "thumb": 1.0,
    "index": 1.0,
    "middle": 1.0,
    "ring": 1.0,
    "little": 1.0
}

FINGER_CURVE_POWER = {
    "thumb": 0.80,
    "index": 0.90,
    "middle": 0.80,
    "ring": 0.80,
    "little": 0.80
}

FINGER_DEADZONE = {
    "thumb": 0.04,
    "index": 0.08,
    "middle": 0.04,
    "ring": 0.04,
    "little": 0.04
}

FINGER_SMOOTHING = 0.42

LANDMARK_HOLD_SECONDS = 0.45

MIN_INDIVIDUAL_SPAN = 8.0

CALIBRATION_SAMPLES_REQUIRED = 45

SHOW_LANDMARKS = True
MIRROR_CAMERA = True

# MG995 orientation-based control
BASE_ANGLE = 0
BASE_MAX_ANGLE = 180
BASE_SMOOTHING = 0.25

# Palm = 0 degrees
# Back of hand = 180 degrees
BASE_PALM_ANGLE = 0
BASE_BACK_ANGLE = 180

ORIENTATION_THRESHOLD = 0.12
ORIENTATION_HISTORY = 7

selected_hand = 0
servos_enabled = True


# ============================================================
# LOAD V11 INDIVIDUAL CALIBRATION 
# ============================================================

if not MODEL_PATH.exists():
    raise FileNotFoundError(
        f"Hand model not found: {MODEL_PATH}"
    )


def empty_individual_calibration():
    return {
        "palm": {
            finger: {
                "open": None,
                "closed": None
            }
            for finger in FINGERS
        }
    }


individual_calibration = empty_individual_calibration()

if INDIVIDUAL_CALIBRATION_PATH.exists():

    try:

        with open(
            INDIVIDUAL_CALIBRATION_PATH,
            "r"
        ) as file:

            loaded = json.load(file)

        if isinstance(loaded, dict):

            for finger in FINGERS:

                entry = (
                    loaded.get("palm", {})
                    .get(finger, {})
                )

                if isinstance(entry, dict):

                    individual_calibration["palm"][finger]["open"] = (
                        entry.get("open")
                    )

                    individual_calibration["palm"][finger]["closed"] = (
                        entry.get("closed")
                    )

        print("V11 individual calibration loaded.")

    except Exception as error:

        print("Could not load V11 calibration:", error)
        print("Starting with empty V11 calibration.")

else:

    print("No V11 individual calibration found.")
    print("Press K to perform V11 calibration.")


def save_individual_calibration():

    with open(
        INDIVIDUAL_CALIBRATION_PATH,
        "w"
    ) as file:

        json.dump(
            individual_calibration,
            file,
            indent=4
        )

    print(
        "\nV11 calibration saved:",
        INDIVIDUAL_CALIBRATION_PATH
    )


# ============================================================
# V11 CALIBRATION ENDPOINT SELECTION
# ============================================================

def get_finger_calibration(finger, orientation):

    # V11 individual calibration is used for BOTH orientations.
    

    entry = individual_calibration["palm"][finger]

    open_value = entry.get("open")
    closed_value = entry.get("closed")

    if open_value is None or closed_value is None:
        return None, None, "palm"

    open_value = float(open_value)
    closed_value = float(closed_value)

    span = abs(closed_value - open_value)

    if span < MIN_INDIVIDUAL_SPAN:
        return None, None, "palm"

    return open_value, closed_value, "palm"


# ============================================================
# MEDIAPIPE INITIALIZATION
# ============================================================

options = vision.HandLandmarkerOptions(
    base_options=python.BaseOptions(
        model_asset_path=str(MODEL_PATH)
    ),
    running_mode=vision.RunningMode.VIDEO,
    num_hands=MAX_HANDS,
    min_hand_detection_confidence=0.50,
    min_hand_presence_confidence=0.50,
    min_tracking_confidence=0.50
)

landmarker = vision.HandLandmarker.create_from_options(options)


# ============================================================
# SERIAL INITIALIZATION
# ============================================================

ser = None

try:

    ser = serial.Serial(
        SERIAL_PORT,
        SERIAL_BAUD,
        timeout=0.01,
        write_timeout=0.05
    )

    time.sleep(2)
    ser.reset_input_buffer()

    print(f"Connected to ESP32 on {SERIAL_PORT}")

except Exception as error:

    print("SERIAL ERROR:", error)
    print("Continuing in camera-only mode.")


# ============================================================
# FINGER STATES
# ============================================================

finger_state = {}

for finger in FINGERS:

    finger_state[finger] = {
        "raw": 0.0,
        "filtered": 0.0,
        "servo": 0,
        "last_valid_time": 0.0,
        "initialized": False,
        "valid": False,
        "profile": "palm"
    }

last_servo_values = {
    finger: 0 for finger in FINGERS
}


# ============================================================
# BASE STATE
# ============================================================

base_state = {
    "filtered": 0.0,
    "target": 0.0
}


# ============================================================
# ORIENTATION STATE
# ============================================================

orientation_votes = deque(maxlen=ORIENTATION_HISTORY)

last_orientation = "unknown"


# ============================================================
# CALIBRATION STATE
# ============================================================

calibration_mode = {
    "active": False,
    "finger_index": 0,
    "phase": "open",
    "collecting": False,
    "samples": []
}


def current_calibration_finger():

    index = calibration_mode["finger_index"]

    if index >= len(FINGERS):
        return None

    return FINGERS[index]


def start_individual_calibration():

    calibration_mode["active"] = True
    calibration_mode["finger_index"] = 0
    calibration_mode["phase"] = "open"
    calibration_mode["collecting"] = False
    calibration_mode["samples"] = []

    print("\n====================================")
    print("V11 INDIVIDUAL FINGER CALIBRATION")
    print("====================================")
    print("Keep your PALM facing the camera.")
    print("For each finger:")
    print("1. Extend all five fingers for OPEN.")
    print("2. Curl only the target finger for CLOSED.")
    print("3. Keep the other four fingers extended.")
    print("Press SPACE to collect each pose.")
    print("Press K again to cancel.")
    print("====================================")


def finish_individual_calibration():

    calibration_mode["active"] = False
    calibration_mode["collecting"] = False

    save_individual_calibration()

    print("\n====================================")
    print("V11 CALIBRATION COMPLETE")
    print("====================================")

    for finger in FINGERS:

        entry = individual_calibration["palm"][finger]

        print(
            f"{finger:8s} "
            f"OPEN: {entry['open']} "
            f"CLOSED: {entry['closed']}"
        )


def begin_measurement_collection():

    calibration_mode["collecting"] = True
    calibration_mode["samples"] = []

    finger = current_calibration_finger()
    phase = calibration_mode["phase"]

    print(
        f"\nCollecting {finger.upper()} "
        f"{phase.upper()} measurements..."
    )

    if phase == "open":
        print("Keep all five fingers extended.")

    else:
        print("Curl ONLY the target finger.")
        print("Keep the other four fingers extended.")


def collect_individual_measurement(landmarks, orientation):

    if not calibration_mode["active"]:
        return

    if not calibration_mode["collecting"]:
        return

    if orientation != "palm":
        return

    finger = current_calibration_finger()

    if finger is None:
        return

    measured = calculate_finger_flexion(
        landmarks,
        finger
    )

    if measured is None:
        return

    calibration_mode["samples"].append(float(measured))

    count = len(calibration_mode["samples"])

    if count < CALIBRATION_SAMPLES_REQUIRED:
        return

    endpoint = float(
        np.median(calibration_mode["samples"])
    )

    phase = calibration_mode["phase"]

    entry = individual_calibration["palm"][finger]

    if phase == "open":

        entry["open"] = endpoint

        print(
            f"\n{finger.upper()} OPEN captured: "
            f"{endpoint:.2f}"
        )

        calibration_mode["phase"] = "closed"

        print("Now curl only this finger.")
        print("Keep the other four fingers extended.")
        print("Press SPACE when ready.")

    else:

        open_value = entry.get("open")

        if open_value is None:

            print("OPEN measurement missing. Repeat calibration.")

            calibration_mode["phase"] = "open"

        else:

            span = abs(endpoint - float(open_value))

            if span < MIN_INDIVIDUAL_SPAN:

                print(
                    f"\nWARNING: {finger.upper()} span too small: "
                    f"{span:.2f} degrees."
                )

                print("Repeating this finger's OPEN measurement.")

                entry["open"] = None
                entry["closed"] = None

                calibration_mode["phase"] = "open"

            else:

                entry["closed"] = endpoint

                print(
                    f"\n{finger.upper()} CLOSED captured: "
                    f"{endpoint:.2f}"
                )

                print(
                    f"Individual span: {span:.2f} degrees"
                )

                save_individual_calibration()

                calibration_mode["finger_index"] += 1

                if calibration_mode["finger_index"] >= len(FINGERS):

                    calibration_mode["collecting"] = False
                    calibration_mode["samples"] = []

                    finish_individual_calibration()
                    return

                calibration_mode["phase"] = "open"

                next_finger = current_calibration_finger()

                print("\nNext finger:", next_finger.upper())
                print("Extend all five fingers.")
                print("Press SPACE to capture OPEN.")

    calibration_mode["collecting"] = False
    calibration_mode["samples"] = []


# ============================================================
# GEOMETRY
# ============================================================

def calculate_angle(a, b, c):

    a = np.array(
        [a.x, a.y, a.z],
        dtype=np.float64
    )

    b = np.array(
        [b.x, b.y, b.z],
        dtype=np.float64
    )

    c = np.array(
        [c.x, c.y, c.z],
        dtype=np.float64
    )

    ba = a - b
    bc = c - b

    norm_ba = np.linalg.norm(ba)
    norm_bc = np.linalg.norm(bc)

    if norm_ba < 1e-8 or norm_bc < 1e-8:
        return None

    cosine = np.dot(ba, bc) / (
        norm_ba * norm_bc
    )

    cosine = np.clip(cosine, -1.0, 1.0)

    return float(
        np.degrees(np.arccos(cosine))
    )


def calculate_finger_flexion(landmarks, finger):

    joint_flexions = []

    for a, b, c in FINGER_JOINTS[finger]:

        angle = calculate_angle(
            landmarks[a],
            landmarks[b],
            landmarks[c]
        )

        if angle is None:
            return None

        flexion = 180.0 - angle

        joint_flexions.append(
            float(np.clip(flexion, 0.0, 180.0))
        )

    return float(
        np.mean(joint_flexions)
    )


# ============================================================
# NORMALIZATION
# ============================================================

def normalize_flexion(raw_value, open_value, closed_value):

    span = closed_value - open_value

    if abs(span) < 1e-6:
        return None

    normalized = (
        raw_value - open_value
    ) / span

    return float(
        np.clip(normalized, 0.0, 1.0)
    )


# ============================================================
# PROCESS ONE FINGER
# ============================================================

def process_one_finger(
    finger,
    landmarks,
    orientation,
    now
):

    state = finger_state[finger]

    measured = calculate_finger_flexion(
        landmarks,
        finger
    )

    if measured is not None:

        open_value, closed_value, profile = (
            get_finger_calibration(
                finger,
                orientation
            )
        )

        
        if open_value is not None and closed_value is not None:

            normalized = normalize_flexion(
                measured,
                open_value,
                closed_value
            )

            if normalized is not None:

                state["raw"] = normalized
                state["profile"] = profile
                state["last_valid_time"] = now
                state["valid"] = True

                # DEADZONE
                deadzone = FINGER_DEADZONE[finger]

                if normalized <= deadzone:

                    normalized = 0.0

                else:

                    normalized = (
                        (normalized - deadzone)
                        / (1.0 - deadzone)
                    )

                # RESPONSE CURVE
                normalized = (
                    normalized ** FINGER_CURVE_POWER[finger]
                )

                normalized *= FINGER_SENSITIVITY[finger]

                normalized = float(
                    np.clip(normalized, 0.0, 1.0)
                )

                # SMOOTHING
                if not state["initialized"]:

                    state["filtered"] = normalized
                    state["initialized"] = True

                else:

                    state["filtered"] = (
                        FINGER_SMOOTHING * normalized
                        + (1.0 - FINGER_SMOOTHING)
                        * state["filtered"]
                    )

    # LANDMARK HOLD
    if (
        now - state["last_valid_time"]
        > LANDMARK_HOLD_SECONDS
    ):

        state["valid"] = False

    # SERVO ANGLE
    flexion = float(
        np.clip(
            state["filtered"],
            0.0,
            1.0
        )
    )

    servo_angle = (
        FINGER_MIN_ANGLE
        + flexion
        * (
            FINGER_MAX_ANGLE
            - FINGER_MIN_ANGLE
        )
    )

    servo_angle = int(
        round(
            np.clip(servo_angle, 0, 180)
        )
    )

    state["servo"] = servo_angle

    return servo_angle


# ============================================================
# MG995 BASE - PALM / BACK ORIENTATION
# ============================================================

def calculate_base_angle(orientation):

    if orientation == "back":

        target = BASE_BACK_ANGLE

    else:

        target = BASE_PALM_ANGLE

    base_state["target"] = float(target)

    base_state["filtered"] = (
        BASE_SMOOTHING * target
        + (1.0 - BASE_SMOOTHING)
        * base_state["filtered"]
    )

    return int(
        round(
            np.clip(
                base_state["filtered"],
                0.0,
                180.0
            )
        )
    )


# ============================================================
# PALM / BACK ORIENTATION
# ============================================================

def classify_orientation(landmarks):

    global last_orientation

    p5 = np.array([
        landmarks[5].x,
        landmarks[5].y,
        landmarks[5].z
    ])

    p9 = np.array([
        landmarks[9].x,
        landmarks[9].y,
        landmarks[9].z
    ])

    p17 = np.array([
        landmarks[17].x,
        landmarks[17].y,
        landmarks[17].z
    ])

    normal = np.cross(
        p9 - p5,
        p17 - p5
    )

    magnitude = np.linalg.norm(normal)

    if magnitude < 1e-8:

        return (
            last_orientation
            if last_orientation != "unknown"
            else "palm"
        )

    normal = normal / magnitude

    sign = 1.0

    value = normal[2] * sign

    if value > ORIENTATION_THRESHOLD:

        detected = "palm"

    elif value < -ORIENTATION_THRESHOLD:

        detected = "back"

    else:

        detected = "unknown"

    if detected != "unknown":
        orientation_votes.append(detected)

    palm_votes = sum(
        v == "palm" for v in orientation_votes
    )

    back_votes = sum(
        v == "back" for v in orientation_votes
    )

    if palm_votes >= 3:
        last_orientation = "palm"

    elif back_votes >= 3:
        last_orientation = "back"

    if last_orientation == "unknown":
        return "palm"

    return last_orientation


# ============================================================
# SERIAL PACKET
# ============================================================

last_serial_time = 0.0


def send_servo_packet(values, base_angle, force=False):

    global last_serial_time

    if ser is None or not ser.is_open:
        return

    now = time.time()

    if (
        not force
        and now - last_serial_time < SERIAL_INTERVAL
    ):
        return

    packet = (
        "HAND,"
        + ",".join(
            str(int(values[finger]))
            for finger in FINGERS
        )
        + f",{int(base_angle)}\n"
    )

    try:

        ser.write(
            packet.encode("utf-8")
        )

        last_serial_time = now

    except serial.SerialException as error:

        print("Serial write error:", error)


# ============================================================
# DRAW HAND LANDMARKS
# ============================================================

def draw_hand(frame, landmarks):

    height, width = frame.shape[:2]

    connections = [
        (1, 2), (2, 3), (3, 4),
        (5, 6), (6, 7), (7, 8),
        (9, 10), (10, 11), (11, 12),
        (13, 14), (14, 15), (15, 16),
        (17, 18), (18, 19), (19, 20),
        (5, 9), (9, 13), (13, 17), (5, 17)
    ]

    points = []

    for landmark in landmarks:

        points.append((
            int(landmark.x * width),
            int(landmark.y * height)
        ))

    for start, end in connections:

        cv2.line(
            frame,
            points[start],
            points[end],
            (0, 255, 0),
            2
        )

    for point in points:

        cv2.circle(
            frame,
            point,
            3,
            (0, 0, 255),
            -1
        )


# ============================================================
# DISPLAY PANEL
# ============================================================

def draw_panel(frame, orientation):

    y = 30

    cv2.putText(
        frame,
        f"Orientation: {orientation}",
        (20, y),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.65,
        (255, 255, 0),
        2
    )

    y += 30

    cv2.putText(
        frame,
        f"MG995 BASE: {base_state['filtered']:.1f} degrees",
        (20, y),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.48,
        (255, 255, 0),
        1
    )

    y += 35

    for finger in FINGERS:

        state = finger_state[finger]

        text = (
            f"{finger.upper():7s} "
            f"Flex: {state['filtered'] * 100:5.1f}% "
            f"Servo: {state['servo']:3d} "
            f"{'OK' if state['valid'] else 'HOLD'}"
        )

        color = (
            (0, 255, 0)
            if state["valid"]
            else (0, 165, 255)
        )

        cv2.putText(
            frame,
            text,
            (20, y),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.53,
            color,
            2
        )

        y += 27

    # Calibration overlay
    if calibration_mode["active"]:

        finger = current_calibration_finger()

        if finger is not None:

            phase = calibration_mode["phase"]

            cv2.rectangle(
                frame,
                (10, 220),
                (680, 410),
                (20, 20, 20),
                -1
            )

            cv2.putText(
                frame,
                "V11 INDIVIDUAL CALIBRATION",
                (25, 250),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.65,
                (0, 255, 255),
                2
            )

            cv2.putText(
                frame,
                f"Target: {finger.upper()}",
                (25, 285),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.58,
                (255, 255, 255),
                2
            )

            cv2.putText(
                frame,
                f"Pose: {phase.upper()}",
                (25, 320),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.58,
                (0, 255, 255),
                2
            )

            if calibration_mode["collecting"]:

                count = len(calibration_mode["samples"])

                cv2.putText(
                    frame,
                    f"Collecting: {count}/{CALIBRATION_SAMPLES_REQUIRED}",
                    (25, 355),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.55,
                    (0, 255, 0),
                    2
                )

            else:

                instruction = (
                    "Extend ALL fingers"
                    if phase == "open"
                    else "Curl ONLY target finger"
                )

                cv2.putText(
                    frame,
                    instruction + " | Press SPACE",
                    (25, 355),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.55,
                    (255, 255, 255),
                    1
                )

    cv2.putText(
        frame,
        "Q: Quit | TAB: Switch hand | X: Disable | E: Enable | K: Calibrate",
        (20, frame.shape[0] - 20),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.43,
        (255, 255, 255),
        1
    )


# ============================================================
# CAMERA
# ============================================================

camera = cv2.VideoCapture(CAMERA_INDEX)

camera.set(
    cv2.CAP_PROP_FRAME_WIDTH,
    CAMERA_WIDTH
)

camera.set(
    cv2.CAP_PROP_FRAME_HEIGHT,
    CAMERA_HEIGHT
)

if not camera.isOpened():

    landmarker.close()

    raise RuntimeError("Could not open camera.")


# ============================================================
# STARTUP
# ============================================================

print("\nROBOTIC HAND CONTROLLER")
print("-----------------------")
print("Q = Quit")
print("TAB = Switch hand")
print("X = Disable servo commands")
print("E = Enable servo commands")
print("K = Start V11 individual calibration")
print("SPACE = Capture current calibration pose")
print("V11 = Individual OPEN/CLOSED calibration")
print("COM5 = ESP32")
print("Packet = HAND,thumb,index,middle,ring,little,base")
print("MG995 = Palm 0 degrees / Back 180 degrees")
print("")

if ser is not None and ser.is_open:

    send_servo_packet(
        last_servo_values,
        BASE_ANGLE,
        force=True
    )


# ============================================================
# MAIN LOOP
# ============================================================

frame_timestamp_ms = 0

try:

    while True:

        success, frame = camera.read()

        if not success:
            continue

        if MIRROR_CAMERA:
            frame = cv2.flip(frame, 1)

        rgb = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2RGB
        )

        mp_image = mp.Image(
            image_format=mp.ImageFormat.SRGB,
            data=rgb
        )

        frame_timestamp_ms = max(
            frame_timestamp_ms + 1,
            int(time.monotonic() * 1000)
        )

        result = landmarker.detect_for_video(
            mp_image,
            frame_timestamp_ms
        )

        now = time.time()

        orientation = (
            last_orientation
            if last_orientation != "unknown"
            else "palm"
        )

        hand = None

        if result.hand_landmarks:

            if selected_hand >= len(result.hand_landmarks):
                selected_hand = 0

            hand = result.hand_landmarks[selected_hand]

        if hand is not None:

            image_landmarks = hand

            if (
                result.hand_world_landmarks
                and selected_hand < len(result.hand_world_landmarks)
            ):

                world_landmarks = (
                    result.hand_world_landmarks[selected_hand]
                )

            else:

                world_landmarks = image_landmarks

            if SHOW_LANDMARKS:
                draw_hand(frame, image_landmarks)

            orientation = classify_orientation(
                image_landmarks
            )

            # Collect V11 measurements.
            collect_individual_measurement(
                world_landmarks,
                orientation
            )

            # Process all five fingers independently.
            for finger in FINGERS:

                last_servo_values[finger] = process_one_finger(
                    finger,
                    world_landmarks,
                    orientation,
                    now
                )

            # MG995 responds to palm/back orientation.
            base_angle = calculate_base_angle(
                orientation
            )

        else:

            base_angle = int(
                round(base_state["filtered"])
            )

            for finger in FINGERS:

                state = finger_state[finger]

                if (
                    now - state["last_valid_time"]
                    > LANDMARK_HOLD_SECONDS
                ):
                    state["valid"] = False

        # Send six servo commands.
        if servos_enabled:

            send_servo_packet(
                last_servo_values,
                base_angle
            )

        draw_panel(
            frame,
            orientation
        )

        cv2.imshow(
            "Robotic Hand - V11 Individual Calibration",
            frame
        )

        key = cv2.waitKey(1) & 0xFF

        # QUIT
        if key == ord("q"):
            break

        # SWITCH HAND
        elif key == 9:

            if (
                result.hand_landmarks
                and len(result.hand_landmarks) > 1
            ):

                selected_hand = (
                    selected_hand + 1
                ) % len(result.hand_landmarks)

                orientation_votes.clear()
                last_orientation = "unknown"

                print("Selected hand:", selected_hand)

        # DISABLE SERVOS
        elif key == ord("x"):

            servos_enabled = False

            print("Servo commands disabled.")

        # ENABLE SERVOS
        elif key == ord("e"):

            servos_enabled = True

            print("Servo commands enabled.")

            send_servo_packet(
                last_servo_values,
                base_angle,
                force=True
            )

        # START / CANCEL CALIBRATION
        elif key == ord("k"):

            if calibration_mode["active"]:

                calibration_mode["active"] = False
                calibration_mode["collecting"] = False
                calibration_mode["samples"] = []

                print("\nV11 calibration cancelled.")

            else:

                start_individual_calibration()

        # CAPTURE OPEN / CLOSED POSE
        elif key == 32:

            if (
                calibration_mode["active"]
                and not calibration_mode["collecting"]
            ):

                if hand is None:

                    print("No hand detected. Show your hand.")

                elif orientation != "palm":

                    print("Turn your palm toward the camera.")

                else:

                    begin_measurement_collection()


# ============================================================
# CLEANUP
# ============================================================

finally:

    camera.release()

    cv2.destroyAllWindows()

    landmarker.close()

    if ser is not None and ser.is_open:
        ser.close()

    print("\nController stopped.")
