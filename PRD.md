# PRD: Screen Coordinates → Servo Control (Yaw + Pitch)

## 1. Overview

We are extending the existing Nerf autonomous turret system to convert detected object coordinates into servo control signals.

The current system:

* Uses YOLOv8 on the server to detect objects and return center coordinates
* Uses a Raspberry Pi client to:

  * Capture frames
  * Send frames to server
  * Receive target coordinates
  * Print offsets

Goal of this PRD:
👉 Add functionality to convert detected screen coordinates into servo angles (yaw + pitch) and output control signals.

IMPORTANT:

* Do NOT change the existing architecture
* Do NOT modify detection pipeline
* Only extend the pipeline AFTER detection

---

## 2. Current System (Context)

From existing code:

* Server (`main.py`):

  * Returns:

    * `center`: [x, y]
    * `frame_center`: [cx, cy]

* Pi Client (`pi_client.py`):

  * Receives:

    ```python
    center = result["center"]
    frame_center = result["frame_center"]
    ```
  * Computes:

    ```python
    offset_x = target_x - center_x
    offset_y = target_y - center_y
    ```

👉 This offset is the input to our new module.

---

## 3. Goal

Convert:

```python
(offset_x, offset_y)
```

Into:

```python
(yaw_angle, pitch_angle)
```

Then output:

```python
send_to_servos(yaw_angle, pitch_angle)
```

---

## 4. System Design

### New Module: `servo_controller.py`

Create a new module responsible for:

1. Converting pixel offsets → angular offsets
2. Mapping angles → servo PWM signals
3. Sending signals to servos (GPIO)

---

## 5. Coordinate Conversion

### Inputs:

* `offset_x` (pixels)
* `offset_y` (pixels)
* frame width, height

### Assumptions:

* Camera is fixed
* Turret rotates around center of frame
* Linear mapping approximation is acceptable

---

### Step 1: Normalize coordinates

```python
norm_x = offset_x / (frame_width / 2)
norm_y = offset_y / (frame_height / 2)
```

Range:

* norm_x ∈ [-1, 1]
* norm_y ∈ [-1, 1]

---

### Step 2: Map to angles

Define:

```python
MAX_YAW = 90      # degrees
MAX_PITCH = 45    # degrees
```

Compute:

```python
yaw_angle = norm_x * MAX_YAW
pitch_angle = -norm_y * MAX_PITCH
```

(Note: negative because screen y increases downward)

---

## 6. Servo Mapping

Servos operate in:

* typically 0°–180°

Define neutral:

```python
YAW_CENTER = 90
PITCH_CENTER = 90
```

Final angles:

```python
servo_yaw = YAW_CENTER + yaw_angle
servo_pitch = PITCH_CENTER + pitch_angle
```

Clamp:

```python
servo_yaw = clamp(servo_yaw, 0, 180)
servo_pitch = clamp(servo_pitch, 0, 180)
```

---

## 7. Servo Output Interface

### Function signature:

```python
def send_to_servos(yaw: float, pitch: float) -> None:
```

### Initial implementation (placeholder):

* Print values
* Later replace with GPIO PWM

Example:

```python
print(f"SERVO → yaw={yaw:.1f}, pitch={pitch:.1f}")
```

---

## 8. Integration Point

Modify ONLY this part of `pi_client.py`:

Current code:

```python
print(f"TARGET: {smooth}, offset: ({offset_x}, {offset_y})")
```

Replace with:

```python
yaw, pitch = self.servo_controller.compute_angles(offset_x, offset_y)
self.servo_controller.send_to_servos(yaw, pitch)
```

---

## 9. Class Design

### New class:

```python
class ServoController:
    def __init__(self, frame_width, frame_height):
        ...

    def compute_angles(self, offset_x, offset_y):
        ...

    def send_to_servos(self, yaw, pitch):
        ...
```

---

## 10. Initialization

Inside `PiTurretClient.__init__()`:

```python
self.servo_controller = ServoController(
    frame_width=FRAME_WIDTH,
    frame_height=FRAME_HEIGHT
)
```

---

## 11. Future Extensions (NOT part of this PRD)

Do NOT implement now, but design should allow:

* PID control (smooth aiming)
* Deadzone (ignore tiny offsets)
* Calibration offsets
* Servo speed limiting
* Ballistic compensation (gravity drop)
* Hardware PWM (pigpio / RPi.GPIO)

---

## 12. Constraints

* Must not break:

  * detection pipeline
  * API communication
  * safety logic (human detection)

* Must run on Raspberry Pi Zero

* Must be lightweight (no heavy dependencies)

---

## 13. Acceptance Criteria

Feature is complete when:

✅ Offsets are converted into angles
✅ Angles are clamped and stable
✅ Output is printed each frame
✅ No changes to detection pipeline
✅ Code is modular and clean

---

## 14. Example Output

```
TARGET: (320, 240), offset: (50, -30)
SERVO → yaw=112.5, pitch=102.0
```

---

## 15. File Changes Summary

### New:

* `servo_controller.py`

### Modified:

* `pi_client.py` (ONLY integration point)

---

## 16. Key Insight

The system does NOT need 3D reconstruction.

We are doing:
👉 image-space error → angular correction

This is effectively:
👉 "center the target in the frame"

Which is sufficient for aiming.

---

END OF PRD
