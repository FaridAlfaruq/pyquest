# PyQuest AI 1 Specification: AI Foundations, OOP, NumPy, OpenCV & MobileNetSSD

Covers **Timedoor Academy Meetings 1–8** (`level = 4`) with **16 Normal quests** (`ai1n01`–`ai1n16`) and **16 Hard quests** (`ai1h01`–`ai1h16`).

## Technical Architecture
- **Pyodide Lazy NumPy:** `pyodide_worker.js` loads `numpy` via `pyodide.loadPackage("numpy")` only when switching to `AI 1` or `AI 2`, preserving fast startup for Levels 1–3.
- **Pure-Python + NumPy OpenCV Shim (`cv2_sim.py` & `ai_vision.py`):** Mapped to `import cv2` and `import ai_vision` in `sandbox.py` (`AI1_ALLOWED_IMPORTS = {"math", "random", "numpy", "cv2", "ai_vision"}`, `max_steps = 5000`).
- **Live Webcam Playground (`live_cam.js`):** Camera-enabled OpenCV/SSD quests expose a `Live Cam` toggle on the right-hand task stage running real-time blur, Sobel/Canny edges, color masking, cartoonizer, and region bounding boxes in the browser.

## Zone & Meeting Mapping
- **Zone 1 (`ai1n01`–`ai1n04` / `ai1h01`–`ai1h04`, M1–M2):** Rule-based classifier, accuracy %, train/test split, zero-safe MinMax scaling, OOP `Robot`/`Character` & inheritance/polymorphism.
- **Zone 2 (`ai1n05`–`ai1n08` / `ai1h05`–`ai1h08`, M3–M4):** NumPy `3x3` & `3D` tensors, NumPy Tic-Tac-Toe win/draw judge, OpenCV ROI crop/resize/flip, box blur, circular bitwise mask, pure-NumPy 3x3 convolution.
- **Zone 3 (`ai1n09`–`ai1n12` / `ai1h09`–`ai1h12`, M5–M6):** Grayscale, Canny edges, contour count, color `inRange`, Cartoonizer, Caffe face detection `(1, 1, N, 7)` tensors, IoU + NMS, and `VideoFaceMonitor`.
- **Zone 4 (`ai1n13`–`ai1n16` / `ai1h13`–`ai1h16`, M7–M8):** MobileNetSSD 21-class detection, video tally, ROI intrusion alert, Portrait-Focus Cartoonizer, and `SmartCamera` / `AIInspector` coding exams.
