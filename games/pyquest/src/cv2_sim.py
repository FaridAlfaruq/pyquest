"""Pure-Python + NumPy OpenCV educational shim for PyQuest AI Vision Lab (browser/Pyodide safe)."""

from __future__ import annotations

from collections import deque
from types import SimpleNamespace
from typing import Any

import numpy as np

COLOR_BGR2GRAY = 6
COLOR_BGR2RGB = 4
COLOR_RGB2BGR = 4
COLOR_GRAY2BGR = 8

THRESH_BINARY = 0
THRESH_BINARY_INV = 1
ADAPTIVE_THRESH_MEAN_C = 0

RETR_EXTERNAL = 0
RETR_TREE = 3
CHAIN_APPROX_NONE = 1
CHAIN_APPROX_SIMPLE = 2

FONT_HERSHEY_SIMPLEX = 0
FONT_HERSHEY_PLAIN = 1
FONT_HERSHEY_COMPLEX = 3
FILLED = -1

CAP_PROP_FRAME_COUNT = 7
CAP_PROP_POS_FRAMES = 1

_FRAME_META: dict[tuple[int, float, int], dict[str, Any]] = {}


def _as_uint8(img: Any) -> np.ndarray:
    arr = np.asarray(img)
    return np.clip(arr, 0, 255).astype(np.uint8)


def _norm_ksize(ksize: tuple[int, int] | int) -> tuple[int, int]:
    if isinstance(ksize, int):
        k = max(1, int(ksize))
        return (k, k)
    kw = max(1, int(ksize[0]))
    kh = max(1, int(ksize[1]))
    return (kw, kh)


def _box_mean_2d(channel: np.ndarray, kw: int, kh: int) -> np.ndarray:
    h, w = channel.shape
    px = kw // 2
    py = kh // 2
    padded = np.pad(channel.astype(np.float64), ((py, py), (px, px)), mode="edge")
    out = np.zeros((h, w), dtype=np.float64)
    for dy in range(kh):
        for dx in range(kw):
            out += padded[dy : dy + h, dx : dx + w]
    return out / float(kw * kh)


def cvtColor(img: np.ndarray, code: int) -> np.ndarray:
    """Convert image color spaces (BGR<->GRAY, BGR<->RGB) using OpenCV formulas."""
    arr = _as_uint8(img)
    if code == COLOR_BGR2GRAY:
        if arr.ndim == 2:
            return arr.copy()
        gray = 0.114 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.299 * arr[:, :, 2]
        return np.clip(np.round(gray), 0, 255).astype(np.uint8)
    if code in (COLOR_BGR2RGB, COLOR_RGB2BGR):
        if arr.ndim == 2:
            return np.stack([arr, arr, arr], axis=-1)
        return arr[:, :, ::-1].copy()
    if code == COLOR_GRAY2BGR:
        if arr.ndim == 3:
            return arr.copy()
        return np.stack([arr, arr, arr], axis=-1)
    return arr.copy()


def resize(
    img: np.ndarray,
    dsize: tuple[int, int],
    fx: float = 0.0,
    fy: float = 0.0,
) -> np.ndarray:
    """Resize image via nearest-neighbor sampling supporting dsize or fx/fy scaling."""
    arr = _as_uint8(img)
    src_h, src_w = arr.shape[:2]
    tw, th = int(dsize[0]), int(dsize[1])
    if tw == 0 and th == 0:
        tw = max(1, int(round(src_w * float(fx or 1.0))))
        th = max(1, int(round(src_h * float(fy or 1.0))))
    tw = max(1, tw)
    th = max(1, th)
    ys = np.clip((np.arange(th) * src_h) // th, 0, src_h - 1)
    xs = np.clip((np.arange(tw) * src_w) // tw, 0, src_w - 1)
    return arr[np.ix_(ys, xs)].copy()


def flip(img: np.ndarray, flipCode: int) -> np.ndarray:
    """Flip image horizontally (>0), vertically (0), or both (<0)."""
    arr = _as_uint8(img)
    if flipCode > 0:
        return arr[:, ::-1].copy()
    if flipCode == 0:
        return arr[::-1, ...].copy()
    return arr[::-1, ::-1].copy()


def blur(img: np.ndarray, ksize: tuple[int, int]) -> np.ndarray:
    """Apply normalized box blur across 2D or 3D BGR image."""
    arr = _as_uint8(img)
    kw, kh = _norm_ksize(ksize)
    if arr.ndim == 2:
        return np.clip(np.round(_box_mean_2d(arr, kw, kh)), 0, 255).astype(np.uint8)
    channels = [np.round(_box_mean_2d(arr[:, :, c], kw, kh)) for c in range(arr.shape[2])]
    return np.clip(np.stack(channels, axis=-1), 0, 255).astype(np.uint8)


def boxFilter(img: np.ndarray, ddepth: int, ksize: tuple[int, int]) -> np.ndarray:
    """Apply normalized box filter matching OpenCV boxFilter signature."""
    return blur(img, ksize)


def GaussianBlur(img: np.ndarray, ksize: tuple[int, int], sigmaX: float = 0) -> np.ndarray:
    """Apply smooth 2-pass box approximation of Gaussian blur."""
    kw, kh = _norm_ksize(ksize)
    first = blur(img, (max(1, kw // 2 | 1), max(1, kh // 2 | 1)))
    return blur(first, (max(1, kw // 2 | 1), max(1, kh // 2 | 1)))


def medianBlur(img: np.ndarray, ksize: int) -> np.ndarray:
    """Apply median filter over a square kernel."""
    arr = _as_uint8(img)
    k = max(1, int(ksize) | 1)
    pad = k // 2

    def _med2d(ch: np.ndarray) -> np.ndarray:
        h, w = ch.shape
        padded = np.pad(ch, ((pad, pad), (pad, pad)), mode="edge")
        stack = [padded[dy : dy + h, dx : dx + w] for dy in range(k) for dx in range(k)]
        return np.median(np.stack(stack, axis=0), axis=0).astype(np.uint8)

    if arr.ndim == 2:
        return _med2d(arr)
    return np.stack([_med2d(arr[:, :, c]) for c in range(arr.shape[2])], axis=-1)


def bilateralFilter(img: np.ndarray, d: int, sigmaColor: float, sigmaSpace: float) -> np.ndarray:
    """Apply edge-preserving color smoothing for Cartoonizer pipeline."""
    arr = _as_uint8(img).astype(np.float64)
    k = max(3, min(7, int(d) | 1))
    pad = k // 2
    if arr.ndim == 2:
        arr = arr[:, :, None]
    h, w, c_count = arr.shape
    padded = np.pad(arr, ((pad, pad), (pad, pad), (0, 0)), mode="edge")
    acc = np.zeros_like(arr)
    w_sum = np.zeros((h, w, 1), dtype=np.float64)
    sc2 = max(1.0, float(sigmaColor) ** 2)
    for dy in range(k):
        for dx in range(k):
            nbr = padded[dy : dy + h, dx : dx + w, :]
            diff2 = np.sum((nbr - arr) ** 2, axis=-1, keepdims=True)
            weight = np.exp(-diff2 / (2.0 * sc2))
            acc += nbr * weight
            w_sum += weight
    out = np.clip(np.round(acc / np.maximum(w_sum, 1e-6)), 0, 255).astype(np.uint8)
    return out[:, :, 0] if img.ndim == 2 else out


def threshold(src: np.ndarray, thresh: float, maxval: float, type_: int) -> tuple[float, np.ndarray]:
    """Apply binary or inverted binary threshold to grayscale array."""
    arr = _as_uint8(src)
    if arr.ndim == 3:
        arr = cvtColor(arr, COLOR_BGR2GRAY)
    hi = np.uint8(max(0, min(255, int(round(maxval)))))
    if type_ == THRESH_BINARY_INV:
        out = np.where(arr > thresh, np.uint8(0), hi)
    else:
        out = np.where(arr > thresh, hi, np.uint8(0))
    return float(thresh), out.astype(np.uint8)


def adaptiveThreshold(
    src: np.ndarray,
    maxValue: float,
    adaptiveMethod: int,
    thresholdType: int,
    blockSize: int,
    C: float,
) -> np.ndarray:
    """Compute local adaptive threshold edge mask for Cartoonizer."""
    arr = _as_uint8(src)
    if arr.ndim == 3:
        arr = cvtColor(arr, COLOR_BGR2GRAY)
    bs = max(3, int(blockSize) | 1)
    local_mean = _box_mean_2d(arr, bs, bs)
    hi = np.uint8(max(0, min(255, int(round(maxValue)))))
    if thresholdType == THRESH_BINARY_INV:
        return np.where(arr > (local_mean - C), np.uint8(0), hi).astype(np.uint8)
    return np.where(arr > (local_mean - C), hi, np.uint8(0)).astype(np.uint8)


def Canny(img: np.ndarray, threshold1: float, threshold2: float) -> np.ndarray:
    """Compute discrete gradient edge map from grayscale/BGR image."""
    arr = _as_uint8(img)
    if arr.ndim == 3:
        arr = cvtColor(arr, COLOR_BGR2GRAY)
    f = arr.astype(np.int32)
    padded = np.pad(f, ((1, 1), (1, 1)), mode="edge")
    gx = np.abs(padded[1:-1, 2:] - padded[1:-1, :-2])
    gy = np.abs(padded[2:, 1:-1] - padded[:-2, 1:-1])
    mag = gx + gy
    low = min(float(threshold1), float(threshold2))
    return np.where(mag >= low, np.uint8(255), np.uint8(0)).astype(np.uint8)


def inRange(img: np.ndarray, lowerb: Any, upperb: Any) -> np.ndarray:
    """Create binary mask (0/255) for pixels within [lowerb, upperb]."""
    arr = _as_uint8(img)
    lo = np.asarray(lowerb, dtype=np.uint8)
    hi = np.asarray(upperb, dtype=np.uint8)
    if arr.ndim == 2:
        hits = (arr >= lo) & (arr <= hi)
    else:
        hits = np.all((arr >= lo) & (arr <= hi), axis=-1)
    return np.where(hits, np.uint8(255), np.uint8(0)).astype(np.uint8)


def bitwise_and(src1: np.ndarray, src2: np.ndarray, mask: np.ndarray | None = None) -> np.ndarray:
    """Apply NumPy bitwise AND with optional 2D mask."""
    a = _as_uint8(src1)
    b = _as_uint8(src2)
    combined = np.bitwise_and(a, b)
    if mask is None:
        return combined
    m = np.asarray(mask) > 0
    if combined.ndim == 3 and m.ndim == 2:
        m = m[:, :, None]
    return np.where(m, combined, np.uint8(0)).astype(np.uint8)


def bitwise_or(src1: np.ndarray, src2: np.ndarray, mask: np.ndarray | None = None) -> np.ndarray:
    """Apply NumPy bitwise OR with optional 2D mask."""
    a = _as_uint8(src1)
    b = _as_uint8(src2)
    combined = np.bitwise_or(a, b)
    if mask is None:
        return combined
    m = np.asarray(mask) > 0
    if combined.ndim == 3 and m.ndim == 2:
        m = m[:, :, None]
    return np.where(m, combined, np.uint8(0)).astype(np.uint8)


def bitwise_not(src: np.ndarray) -> np.ndarray:
    """Invert pixel bits."""
    return np.bitwise_not(_as_uint8(src))


def add(src1: np.ndarray, src2: np.ndarray) -> np.ndarray:
    """Saturating uint8 addition."""
    a = _as_uint8(src1).astype(np.int32)
    b = _as_uint8(src2).astype(np.int32)
    return np.clip(a + b, 0, 255).astype(np.uint8)


def findContours(mask: np.ndarray, mode: int, method: int) -> tuple[list[np.ndarray], None]:
    """Extract 4-connected foreground components as OpenCV-style (N, 1, 2) contours."""
    arr = _as_uint8(mask)
    if arr.ndim == 3:
        arr = cvtColor(arr, COLOR_BGR2GRAY)
    h, w = arr.shape
    visited = np.zeros((h, w), dtype=bool)
    contours: list[np.ndarray] = []

    for sy in range(h):
        for sx in range(w):
            if arr[sy, sx] == 0 or visited[sy, sx]:
                continue
            pts: list[list[int]] = []
            q: deque[tuple[int, int]] = deque([(sx, sy)])
            visited[sy, sx] = True
            while q:
                cx, cy = q.popleft()
                pts.append([cx, cy])
                for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
                    if 0 <= nx < w and 0 <= ny < h and not visited[ny, nx] and arr[ny, nx] > 0:
                        visited[ny, nx] = True
                        q.append((nx, ny))
            contours.append(np.array(pts, dtype=np.int32).reshape(-1, 1, 2))
    return contours, None


def contourArea(cnt: np.ndarray) -> float:
    """Return foreground pixel area of contour."""
    arr = np.asarray(cnt)
    if arr.size == 0:
        return 0.0
    return float(arr.reshape(-1, 2).shape[0])


def boundingRect(cnt: np.ndarray) -> tuple[int, int, int, int]:
    """Return axis-aligned (x, y, w, h) bounding box for contour or Nx2 landmark array."""
    pts = np.asarray(cnt).reshape(-1, 2)
    if pts.shape[0] == 0:
        return (0, 0, 0, 0)
    x_min = int(np.min(pts[:, 0]))
    y_min = int(np.min(pts[:, 1]))
    x_max = int(np.max(pts[:, 0]))
    y_max = int(np.max(pts[:, 1]))
    return (x_min, y_min, max(1, x_max - x_min + 1), max(1, y_max - y_min + 1))


def _set_px(img: np.ndarray, x: int, y: int, color: Any) -> None:
    h, w = img.shape[:2]
    if 0 <= x < w and 0 <= y < h:
        if img.ndim == 2:
            img[y, x] = int(color[0] if isinstance(color, (tuple, list)) else color)
        else:
            c = color if isinstance(color, (tuple, list, np.ndarray)) else (color, color, color)
            img[y, x] = np.array(c[: img.shape[2]], dtype=np.uint8)


def rectangle(
    img: np.ndarray,
    pt1: tuple[int, int],
    pt2: tuple[int, int],
    color: Any,
    thickness: int = 1,
) -> np.ndarray:
    """Draw axis-aligned rectangle outline or filled box onto img."""
    x1, y1 = int(pt1[0]), int(pt1[1])
    x2, y2 = int(pt2[0]), int(pt2[1])
    lx, rx = min(x1, x2), max(x1, x2)
    ty, by = min(y1, y2), max(y1, y2)
    if thickness < 0:
        for py in range(ty, by + 1):
            for px_x in range(lx, rx + 1):
                _set_px(img, px_x, py, color)
        return img
    t = max(1, int(thickness))
    for offset in range(t):
        for px_x in range(lx, rx + 1):
            _set_px(img, px_x, ty + offset, color)
            _set_px(img, px_x, by - offset, color)
        for py in range(ty, by + 1):
            _set_px(img, lx + offset, py, color)
            _set_px(img, rx - offset, py, color)
    return img


def circle(
    img: np.ndarray,
    center: tuple[int, int],
    radius: int,
    color: Any,
    thickness: int = 1,
) -> np.ndarray:
    """Draw filled or outline circle onto img."""
    cx, cy = int(center[0]), int(center[1])
    r = max(0, int(radius))
    h, w = img.shape[:2]
    x0, x1 = max(0, cx - r), min(w - 1, cx + r)
    y0, y1 = max(0, cy - r), min(h - 1, cy + r)
    r2 = r * r
    inner2 = max(0, (r - max(1, abs(int(thickness)))) ** 2)
    for py in range(y0, y1 + 1):
        for px_x in range(x0, x1 + 1):
            d2 = (px_x - cx) ** 2 + (py - cy) ** 2
            if thickness < 0:
                if d2 <= r2:
                    _set_px(img, px_x, py, color)
            elif inner2 <= d2 <= r2:
                _set_px(img, px_x, py, color)
    return img


def line(
    img: np.ndarray,
    pt1: tuple[int, int],
    pt2: tuple[int, int],
    color: Any,
    thickness: int = 1,
) -> np.ndarray:
    """Draw straight line using Bresenham stepping."""
    x0, y0 = int(pt1[0]), int(pt1[1])
    x1, y1 = int(pt2[0]), int(pt2[1])
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    r = max(0, (int(thickness) - 1) // 2)
    for s in range(steps + 1):
        gx = int(round(x0 + (x1 - x0) * (s / steps)))
        gy = int(round(y0 + (y1 - y0) * (s / steps)))
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                _set_px(img, gx + dx, gy + dy, color)
    return img


def putText(
    img: np.ndarray,
    text: str,
    org: tuple[int, int],
    fontFace: int,
    fontScale: float,
    color: Any,
    thickness: int = 1,
) -> np.ndarray:
    """Stamp compact marker pixel glyphs for putText calls without external font files."""
    ox, oy = int(org[0]), int(org[1])
    for idx, _ch in enumerate(str(text)[:12]):
        _set_px(img, ox + idx * 2, oy, color)
    return img


def drawContours(
    img: np.ndarray,
    contours: list[np.ndarray],
    contourIdx: int,
    color: Any,
    thickness: int = 1,
) -> np.ndarray:
    """Draw specified contour or all contours (-1) onto img."""
    targets = contours if contourIdx < 0 else [contours[contourIdx]]
    for cnt in targets:
        pts = np.asarray(cnt).reshape(-1, 2)
        for px_x, py in pts:
            _set_px(img, int(px_x), int(py), color)
    return img


class _MOG2Sim:
    """Simplified frame-difference background subtractor matching Meeting 9 API."""

    def __init__(self, history: int = 100, varThreshold: float = 40) -> None:
        self.history = history
        self.varThreshold = float(varThreshold)
        self._bg: np.ndarray | None = None

    def apply(self, frame: np.ndarray) -> np.ndarray:
        arr = _as_uint8(frame).astype(np.int32)
        if self._bg is None:
            self._bg = arr.copy()
            return np.zeros(arr.shape[:2], dtype=np.uint8)
        if arr.ndim == 3:
            diff = np.mean(np.abs(arr - self._bg), axis=-1)
        else:
            diff = np.abs(arr - self._bg)
        return np.where(diff > self.varThreshold, np.uint8(255), np.uint8(0)).astype(np.uint8)


def createBackgroundSubtractorMOG2(history: int = 100, varThreshold: float = 40) -> _MOG2Sim:
    """Create deterministic background subtractor for Meeting 9 object tracking."""
    return _MOG2Sim(history=history, varThreshold=varThreshold)


def register_synthetic_detections(
    img: np.ndarray,
    faces: list[tuple[float, float, float, float, float]] | None = None,
    ssd: list[tuple[int, float, float, float, float, float]] | None = None,
) -> np.ndarray:
    """Attach deterministic Caffe face/SSD detections to an image signature for dnn.forward()."""
    arr = _as_uint8(img)
    key = (arr.size, float(arr.sum()), int(arr.flat[0]) if arr.size else 0)
    _FRAME_META[key] = {
        "faces": list(faces or []),
        "ssd": list(ssd or []),
    }
    return arr


class _Blob(np.ndarray):
    """NumPy float32 blob carrying source image signature for CaffeNetSim."""

    _sig: tuple[int, float, int] | None = None


def _blobFromImage(
    image: np.ndarray,
    scalefactor: float = 1.0,
    size: tuple[int, int] = (300, 300),
    mean: Any = (0, 0, 0),
) -> _Blob:
    arr = _as_uint8(image)
    sig = (arr.size, float(arr.sum()), int(arr.flat[0]) if arr.size else 0)
    resized = resize(arr, size)
    if resized.ndim == 2:
        resized = cvtColor(resized, COLOR_GRAY2BGR)
    mean_arr = np.asarray(mean, dtype=np.float32)
    f = (resized.astype(np.float32) - mean_arr) * float(scalefactor)
    chw = np.transpose(f, (2, 0, 1))[None, ...].copy()
    blob = chw.view(_Blob)
    blob._sig = sig
    return blob


class _CaffeNetSim:
    """Deterministic OpenCV Caffe DNN stub returning (1, 1, N, 7) detection tensors."""

    def __init__(self, prototxt: str, model: str) -> None:
        self.prototxt = str(prototxt)
        self.model = str(model)
        self.is_ssd = "mobilenet" in (self.prototxt + self.model).lower()
        self._sig: tuple[int, float, int] | None = None

    def setInput(self, blob: Any) -> None:
        self._sig = getattr(blob, "_sig", None)

    def forward(self) -> np.ndarray:
        meta = _FRAME_META.get(self._sig or (0, 0.0, 0), {})
        if self.is_ssd:
            rows = meta.get("ssd") or [
                (15, 0.92, 0.10, 0.15, 0.45, 0.85),
                (8, 0.81, 0.55, 0.40, 0.85, 0.82),
                (5, 0.35, 0.70, 0.10, 0.80, 0.30),
            ]
            out = np.zeros((1, 1, len(rows), 7), dtype=np.float32)
            for idx, (cls_id, conf, x1, y1, x2, y2) in enumerate(rows):
                out[0, 0, idx] = [0.0, float(cls_id), float(conf), x1, y1, x2, y2]
            return out

        rows_face = meta.get("faces") or [
            (0.95, 0.25, 0.20, 0.65, 0.70),
            (0.32, 0.05, 0.05, 0.20, 0.20),
        ]
        out = np.zeros((1, 1, len(rows_face), 7), dtype=np.float32)
        for idx, (conf, x1, y1, x2, y2) in enumerate(rows_face):
            out[0, 0, idx] = [0.0, 1.0, float(conf), x1, y1, x2, y2]
        return out


def _readNetFromCaffe(prototxt: str, model: str = "") -> _CaffeNetSim:
    return _CaffeNetSim(prototxt, model)


dnn = SimpleNamespace(
    blobFromImage=_blobFromImage,
    readNetFromCaffe=_readNetFromCaffe,
)
