# PyQuest AI 2 Specification: Object Tracking, MediaPipe Hands & Face Mesh AR

Covers **Timedoor Academy Meetings 9–16** (`level = 5`) with **16 Normal quests** (`ai2n01`–`ai2n16`) and **16 Hard quests** (`ai2h01`–`ai2h16`).

## Technical Architecture
- **MediaPipe + OpenCV Shims (`mediapipe_sim.py`, `cv2_sim.py`, `ai_vision.py`):** Mapped to `import mediapipe as mp`, `import cv2`, `import numpy as np`, `import itertools`, and `import ai_vision` (`AI2_ALLOWED_IMPORTS = {"math", "random", "itertools", "numpy", "cv2", "mediapipe", "ai_vision"}`, `max_steps = 5000`).
- **Deterministic Grading + Live Webcam AR:** Validators grade against deterministic multi-frame streams, 21-point hand poses, and 468-point Face Mesh landmarks across scales (`0.6x`–`2.0x`), while the browser `Live Cam` toggle provides real-time Euclidean motion tracking and lazy-loaded MediaPipe Hands (Virtual Painter) & Face Mesh (Pig Nose + Dragon Fire Breath) previews.

## Zone & Meeting Mapping
- **Zone 1 (`ai2n01`–`ai2n04` / `ai2h01`–`ai2h04`, M9–M10):** Thresholding, contours, `boundingRect`, centroid distance, `EuclideanDistTracker` (persistent IDs + pruning + `TrailTracker`), and anti-double-count `TrafficCounter`.
- **Zone 2 (`ai2n05`–`ai2n08` / `ai2h05`–`ai2h08`, M11–M12):** Hand landmarks, mandatory `enumerate()` positioning, Left/Right 5-finger `tipIds = [4, 8, 12, 16, 20]`, stateful `VirtualPainter` (zero stray lines), and binary/alpha canvas masking.
- **Zone 3 (`ai2n09`–`ai2n12` / `ai2h09`–`ai2h12`, M13–M14):** Face Mesh nose landmarks (`49, 279, 5`), eye tilt angle, edge-safe Pig Nose masking, `FaceMeshDetector.get_size()` (`itertools.chain` + `boundingRect`), and multi-face Dragon mask targeting.
- **Zone 4 (`ai2n13`–`ai2n16` / `ai2h13`–`ai2h16`, M15–M16):** Scale-invariant `(part_h / face_h) * 100 > threshold` mouth/eye detection (`15%` / `4.5%`), conditional Dragon Fire masking, gesture-controlled AR/tracker pinch-lock, and `ARFilterStudio` / `AIVisionDirector` final exams.
