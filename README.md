# Autonomous Turret Track: Nerf-Bullseye-Seg

## Overview
Autonomy pushes engineering beyond direct control and into the realm of independent decision-making. This project transforms a standard Nerf platform into a **self-directed autonomous system**.

By integrating **Computer Vision** (YOLOv8 + SAM 2.1) with precise hardware control, the turret can:
- Sense its environment  
- Interpret visual data  
- Independently track and neutralize targets  
- **Convert detected screen coordinates into servo control signals** (yaw + pitch) for dual-axis aiming

—all without human intervention.

---

## Objectives
- **Computer Vision Integration**  
  Real-time target detection and segmentation with a live camera feed displayed via an LED or monitor interface.

- **Fully Autonomous Logic**  
  A static or mobile system capable of identifying, tracking, and firing at a target autonomously.

- **Engineering Presentation**  
  A documented journey of system design, functionality, and iterative problem-solving.

---

## Constraints and Compliance
- **Dual-Axis Aiming**  
  Precise movement across at least two axes (Pitch and Yaw).

- **Autonomous Firing**  
  Launch sequence triggered independently based on CV “lock-on.”

- **Non-Invasive Modification**  
  Strictly follows the *no-modifications* rule — the Nerf gun is fired using **external actuators only**, with no changes to the original firing mechanism or pellets.

- **Durability**  
  Built to withstand repeated testing and high-vibration firing sequences.

---

## Tech Stack
- **Detection:** YOLOv8 (real-time object detection)  
- **Segmentation:** SAM 2.1 (Segment Anything Model)  
- **Safety Logic:** Integrated human-avoidance protocols (skips processing if `cls == 0`)  
- **Servo Control:** Pixel offsets → angular conversion (yaw/pitch) with clamped 0–180° output  
- **Language:** Python 3.11+

---

## Repository Structure
```plaintext
nerf-bullseye-seg/
├── nerf_detector.py      # Core CV detection and tracking logic
├── servo_controller.py   # Pixel offsets → servo angles (yaw + pitch)
├── pi_client.py         # Raspberry Pi client: motion detection, API calls, servo output
├── nerf-api/            # Server API (YOLOv8 detection)
│   ├── main.py          # Detection endpoint
│   └── requirements.txt
├── Instructions.md      # Hardware setup and calibration guide
├── nerf-turrent-instructions.md
└── .gitignore           # Excludes heavy model weights (.pt files)
```

### Servo Control Pipeline

After detection returns target coordinates, the system:

1. **Compute offset** — Target center vs. frame center (pixels)
2. **Normalize** — Offset ÷ (frame_dim / 2) → range [-1, 1]
3. **Map to angles** — Normalized value × MAX_YAW/MAX_PITCH (degrees)
4. **Servo position** — Center (90°) + angle, clamped to 0–180°
5. **Output** — Printed per frame (placeholder for future GPIO PWM)

Example output:
```
SERVO → yaw=112.5, pitch=102.0
```
--- 

## Created By 
**BU Women in Data Science (WiDS)**

**Connect With Us**
- **Instagram:** @bu_wids
- **Email:** bostonuwids@gmail.com
 


