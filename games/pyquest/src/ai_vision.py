"""Deterministic synthetic images, SSD/Face tensors, and MediaPipe landmarks for AI 1 & AI 2."""

from __future__ import annotations

import math
from typing import Any

import numpy as np

from games.pyquest.src.cv2_sim import register_synthetic_detections
from games.pyquest.src.mediapipe_sim import Landmark, LandmarkList

MOBILENET_CLASSES: list[str] = [
    "background",
    "aeroplane",
    "bicycle",
    "bird",
    "boat",
    "bottle",
    "bus",
    "car",
    "cat",
    "chair",
    "cow",
    "diningtable",
    "dog",
    "horse",
    "motorbike",
    "person",
    "pottedplant",
    "sheep",
    "sofa",
    "train",
    "tvmonitor",
]


def make_sample_image(kind: str = "garden", size: int = 16) -> np.ndarray:
    """Create deterministic (size, size, 3) uint8 BGR pixel image for curriculum exercises."""
    h = w = int(size)
    img = np.zeros((h, w, 3), dtype=np.uint8)

    if kind == "garden":
        img[:, :] = [90, 140, 80]
        img[2:6, 10:14] = [40, 210, 240]
        img[5:12, 3:9] = [60, 180, 70]
        img[12:, :] = [70, 100, 130]
    elif kind == "noisy":
        img[:, :] = [80, 110, 140]
        img[4:12, 4:12] = [200, 210, 220]
        img[7, 7] = [20, 20, 20]
    elif kind == "green_leaf":
        img[:, :] = [140, 80, 60]
        img[3:13, 4:12] = [30, 210, 40]
    elif kind == "face_scene":
        img[:, :] = [180, 200, 220]
        img[3:11, 4:12] = [140, 175, 225]
        img[5, 6] = [40, 40, 50]
        img[5, 9] = [40, 40, 50]
        img[8, 6:10] = [90, 90, 190]
        register_synthetic_detections(img, faces=[(0.95, 0.25, 0.1875, 0.75, 0.6875)])
    elif kind == "portrait":
        img[:, :] = [120, 170, 210]
        img[2:14, 4:12] = [160, 180, 230]
        register_synthetic_detections(
            img,
            faces=[(0.92, 0.25, 0.125, 0.75, 0.875)],
            ssd=[(15, 0.94, 0.25, 0.125, 0.75, 0.875), (8, 0.42, 0.0, 0.5, 0.2, 0.9)],
        )
    elif kind == "highway":
        img[:, :] = [70, 75, 80]
        img[4:12, 5:11] = [220, 230, 240]
    else:
        img[:, :] = [100, 150, 200]
    return img


def make_face_detections(rows: list[tuple[float, float, float, float, float]]) -> np.ndarray:
    """Build (1, 1, N, 7) Caffe face detection tensor from (conf, x1, y1, x2, y2)."""
    out = np.zeros((1, 1, len(rows), 7), dtype=np.float32)
    for idx, (conf, x1, y1, x2, y2) in enumerate(rows):
        out[0, 0, idx] = [0.0, 1.0, float(conf), float(x1), float(y1), float(x2), float(y2)]
    return out


def make_ssd_detections(rows: list[tuple[int, float, float, float, float, float]]) -> np.ndarray:
    """Build (1, 1, N, 7) MobileNetSSD tensor from (class_id, conf, x1, y1, x2, y2)."""
    out = np.zeros((1, 1, len(rows), 7), dtype=np.float32)
    for idx, (cls_id, conf, x1, y1, x2, y2) in enumerate(rows):
        out[0, 0, idx] = [0.0, float(cls_id), float(conf), float(x1), float(y1), float(x2), float(y2)]
    return out


def make_hand_landmarks(
    fingers_up: list[bool] | tuple[bool, ...] = (False, True, True, False, False),
    tip_x: float = 0.5,
    tip_y: float = 0.3,
    handedness: str = "Right",
) -> LandmarkList:
    """Create 21 normalized MediaPipe hand landmarks matching Timedoor tipIds=[4,8,12,16,20]."""
    pts = [Landmark(0.5, 0.85) for _ in range(21)]
    # Wrist & palm base
    pts[0] = Landmark(0.5, 0.85)
    pts[1], pts[2], pts[3] = Landmark(0.42, 0.76), Landmark(0.36, 0.68), Landmark(0.32, 0.60)
    # Thumb tip (4): Right hand open -> x > lm[3].x; closed -> x < lm[3].x (mirrored for Left)
    thumb_open = bool(fingers_up[0]) if len(fingers_up) > 0 else False
    if handedness.lower() == "right":
        pts[4] = Landmark(0.40 if thumb_open else 0.24, 0.54)
    else:
        pts[4] = Landmark(0.24 if thumb_open else 0.40, 0.54)

    base_xs = [0.42, 0.50, 0.58, 0.66]
    tip_ids = [8, 12, 16, 20]
    pip_ids = [6, 10, 14, 18]
    for idx, (bx, tip_id, pip_id) in enumerate(zip(base_xs, tip_ids, pip_ids)):
        is_up = bool(fingers_up[idx + 1]) if idx + 1 < len(fingers_up) else False
        fx = tip_x if tip_id == 8 else bx
        pip_y = 0.56
        ty = tip_y if (tip_id == 8 and is_up) else (0.28 if is_up else 0.68)
        pts[pip_id - 1] = Landmark(fx, 0.66)
        pts[pip_id] = Landmark(fx, pip_y)
        pts[pip_id + 1] = Landmark(fx, (pip_y + ty) * 0.5)
        pts[tip_id] = Landmark(fx, ty)

    return LandmarkList(landmark=pts)


def make_face_mesh_landmarks(
    mouth_open_pct: float = 20.0,
    left_eye_pct: float = 6.0,
    right_eye_pct: float = 6.0,
    scale: float = 1.0,
    cx: float = 0.5,
    cy: float = 0.5,
    tilt_deg: float = 0.0,
) -> LandmarkList:
    """Create 468 MediaPipe FaceMesh landmarks honoring Timedoor oval/lip/eye % ratios."""
    pts = [Landmark(cx, cy) for _ in range(468)]
    face_h = 0.40 * float(scale)
    face_w = 0.30 * float(scale)
    rad = math.radians(float(tilt_deg))

    def _rot(dx: float, dy: float) -> Landmark:
        rx = dx * math.cos(rad) - dy * math.sin(rad)
        ry = dx * math.sin(rad) + dy * math.cos(rad)
        return Landmark(cx + rx, cy + ry)

    # Face oval bounds (10=top, 152=bottom, 234=left, 454=right, 338=upper-right)
    pts[10] = _rot(0.0, -face_h * 0.5)
    pts[152] = _rot(0.0, face_h * 0.5)
    pts[234] = _rot(-face_w * 0.5, 0.0)
    pts[454] = _rot(face_w * 0.5, 0.0)
    pts[338] = _rot(face_w * 0.25, -face_h * 0.42)

    # Nose landmarks (49=left nostril, 279=right nostril, 5=nose center)
    pts[5] = _rot(0.0, -face_h * 0.02)
    pts[49] = _rot(-face_w * 0.14, face_h * 0.04)
    pts[279] = _rot(face_w * 0.14, face_h * 0.04)

    # Lips (13=top inner, 14=bottom inner, 61=left corner, 291=right corner)
    lip_h = face_h * (float(mouth_open_pct) / 100.0)
    pts[13] = _rot(0.0, face_h * 0.20 - lip_h * 0.5)
    pts[14] = _rot(0.0, face_h * 0.20 + lip_h * 0.5)
    pts[61] = _rot(-face_w * 0.18, face_h * 0.20)
    pts[291] = _rot(face_w * 0.18, face_h * 0.20)

    # Left eye (159=top, 145=bottom, 33=outer, 133=inner)
    le_h = face_h * (float(left_eye_pct) / 100.0)
    pts[159] = _rot(-face_w * 0.22, -face_h * 0.15 - le_h * 0.5)
    pts[145] = _rot(-face_w * 0.22, -face_h * 0.15 + le_h * 0.5)
    pts[33] = _rot(-face_w * 0.30, -face_h * 0.15)
    pts[133] = _rot(-face_w * 0.14, -face_h * 0.15)

    # Right eye (386=top, 374=bottom, 362=inner, 263=outer)
    re_h = face_h * (float(right_eye_pct) / 100.0)
    pts[386] = _rot(face_w * 0.22, -face_h * 0.15 - re_h * 0.5)
    pts[374] = _rot(face_w * 0.22, -face_h * 0.15 + re_h * 0.5)
    pts[362] = _rot(face_w * 0.14, -face_h * 0.15)
    pts[263] = _rot(face_w * 0.30, -face_h * 0.15)

    return LandmarkList(landmark=pts)


def serialize_vision_frame(img: np.ndarray, max_dim: int = 24) -> dict[str, Any]:
    """Convert NumPy BGR/grayscale array into a compact JSON-serializable RGB grid."""
    from games.pyquest.src import cv2_sim

    arr = np.asarray(img)
    if arr.ndim == 2:
        bgr = cv2_sim.cvtColor(arr, cv2_sim.COLOR_GRAY2BGR)
    else:
        bgr = np.clip(arr, 0, 255).astype(np.uint8)
    h, w = bgr.shape[:2]
    if h > max_dim or w > max_dim:
        bgr = cv2_sim.resize(bgr, (min(w, max_dim), min(h, max_dim)))
        h, w = bgr.shape[:2]
    rgb = bgr[:, :, ::-1]
    return {
        "w": int(w),
        "h": int(h),
        "rgb": rgb.reshape(-1, 3).tolist(),
    }
