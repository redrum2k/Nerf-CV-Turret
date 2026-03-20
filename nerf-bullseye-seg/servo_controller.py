"""
Servo Controller - Pixel offsets → Servo angles (yaw + pitch)

Converts detected object screen coordinates (offsets) into servo control signals.
Design allows future extensions: PID, deadzone, calibration, hardware PWM.
"""

from typing import Tuple

# Angular limits (degrees from center)
MAX_YAW = 90
MAX_PITCH = 45

# Servo neutral positions (0°–180° range)
YAW_CENTER = 90
PITCH_CENTER = 90


def _clamp(value: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, value))


class ServoController:
    """
    Converts pixel offsets to servo angles and sends control signals.
    """

    def __init__(self, frame_width: int, frame_height: int):
        self.frame_width = frame_width
        self.frame_height = frame_height

    def compute_angles(self, offset_x: float, offset_y: float) -> Tuple[float, float]:
        """
        Convert pixel offsets to servo angles (0–180°).

        Steps:
        1. Normalize offsets to [-1, 1]
        2. Map to angular offsets (degrees)
        3. Add center position and clamp to 0–180
        """
        # Normalize: norm_x, norm_y ∈ [-1, 1]
        norm_x = offset_x / (self.frame_width / 2)
        norm_y = offset_y / (self.frame_height / 2)

        # Map to angles (negative for y: screen y increases downward)
        yaw_angle = norm_x * MAX_YAW
        pitch_angle = -norm_y * MAX_PITCH

        # Servo positions from center, clamped
        servo_yaw = YAW_CENTER + yaw_angle
        servo_pitch = PITCH_CENTER + pitch_angle

        servo_yaw = _clamp(servo_yaw, 0, 180)
        servo_pitch = _clamp(servo_pitch, 0, 180)

        return (servo_yaw, servo_pitch)

    def send_to_servos(self, yaw: float, pitch: float) -> None:
        """
        Output servo control signals.

        Initial implementation: print values.
        Future: replace with GPIO PWM (pigpio / RPi.GPIO).
        """
        print(f"SERVO → yaw={yaw:.1f}, pitch={pitch:.1f}")
