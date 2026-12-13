"""Pure image-slicing and nearest-neighbor normalization helpers for pixel-art assets."""

from __future__ import annotations

from collections import deque
from typing import Iterable

import numpy as np
from PIL import Image


BBox = tuple[int, int, int, int]  # inclusive (x0, y0, x1, y1)


def find_row_bands(
    alpha: np.ndarray,
    threshold: int = 10,
    min_height: int = 16,
    merge_gap: int = 0,
) -> list[tuple[int, int]]:
    """Return inclusive (y0, y1) bands containing opaque pixels above threshold."""
    row_has_content = (alpha > threshold).any(axis=1)
    raw_bands: list[tuple[int, int]] = []
    start: int | None = None
    for y, has_px in enumerate(row_has_content):
        if has_px and start is None:
            start = y
        elif not has_px and start is not None:
            raw_bands.append((start, y - 1))
            start = None
    if start is not None:
        raw_bands.append((start, len(row_has_content) - 1))

    if merge_gap > 0 and raw_bands:
        merged: list[tuple[int, int]] = [raw_bands[0]]
        for y0, y1 in raw_bands[1:]:
            prev_y0, prev_y1 = merged[-1]
            if (y0 - prev_y1 - 1) <= merge_gap:
                merged[-1] = (prev_y0, y1)
            else:
                merged.append((y0, y1))
        raw_bands = merged

    return [(y0, y1) for y0, y1 in raw_bands if (y1 - y0 + 1) >= min_height]


def find_col_segments(
    alpha: np.ndarray,
    y0: int,
    y1: int,
    threshold: int = 10,
    min_width: int = 8,
) -> list[tuple[int, int]]:
    """Return inclusive (x0, x1) column segments within a vertical band."""
    col_has_content = (alpha[y0 : y1 + 1, :] > threshold).any(axis=0)
    segments: list[tuple[int, int]] = []
    start: int | None = None
    for x, has_px in enumerate(col_has_content):
        if has_px and start is None:
            start = x
        elif not has_px and start is not None:
            if (x - start) >= min_width:
                segments.append((start, x - 1))
            start = None
    if start is not None and (len(col_has_content) - start) >= min_width:
        segments.append((start, len(col_has_content) - 1))
    return segments


def tight_bbox(
    alpha: np.ndarray,
    bbox: BBox,
    threshold: int = 10,
) -> BBox:
    """Trim transparent margins inside an inclusive bounding box."""
    x0, y0, x1, y1 = bbox
    sub = alpha[y0 : y1 + 1, x0 : x1 + 1] > threshold
    ys, xs = np.where(sub)
    if len(xs) == 0:
        raise ValueError(f"Region {bbox} has no pixels above alpha threshold {threshold}")
    return (
        x0 + int(xs.min()),
        y0 + int(ys.min()),
        x0 + int(xs.max()),
        y0 + int(ys.max()),
    )


def extract_connected_components_labeled(
    alpha: np.ndarray,
    region: BBox,
    threshold: int = 10,
    min_area: int = 64,
) -> tuple[np.ndarray, list[tuple[int, BBox, tuple[float, float]]]]:
    """Label 8-connected components inside region; return label map and (label, bbox, centroid)."""
    rx0, ry0, rx1, ry1 = region
    mask = alpha[ry0 : ry1 + 1, rx0 : rx1 + 1] > threshold
    height, width = mask.shape
    labels = np.zeros((height, width), dtype=np.int32)
    components: list[tuple[int, BBox, tuple[float, float]]] = []
    next_label = 1

    for r in range(height):
        for c in range(width):
            if not mask[r, c] or labels[r, c] != 0:
                continue
            queue: deque[tuple[int, int]] = deque([(r, c)])
            labels[r, c] = next_label
            pts: list[tuple[int, int]] = []
            min_r = max_r = r
            min_c = max_c = c
            sum_r = sum_c = 0
            while queue:
                cr, cc = queue.popleft()
                pts.append((cr, cc))
                sum_r += cr
                sum_c += cc
                if cr < min_r:
                    min_r = cr
                if cr > max_r:
                    max_r = cr
                if cc < min_c:
                    min_c = cc
                if cc > max_c:
                    max_c = cc
                for dr in (-1, 0, 1):
                    for dc in (-1, 0, 1):
                        if dr == 0 and dc == 0:
                            continue
                        nr, nc = cr + dr, cc + dc
                        if 0 <= nr < height and 0 <= nc < width and mask[nr, nc] and labels[nr, nc] == 0:
                            labels[nr, nc] = next_label
                            queue.append((nr, nc))
            area = len(pts)
            if area >= min_area:
                bbox = (rx0 + min_c, ry0 + min_r, rx0 + max_c, ry0 + max_r)
                centroid = (rx0 + sum_c / area, ry0 + sum_r / area)
                components.append((next_label, bbox, centroid))
                next_label += 1
            else:
                for pr, pc in pts:
                    labels[pr, pc] = 0
    return labels, components


def extract_connected_components(
    alpha: np.ndarray,
    region: BBox,
    threshold: int = 10,
    min_area: int = 64,
) -> list[BBox]:
    """Find 8-connected opaque components inside region, filtering tiny specks."""
    _, components = extract_connected_components_labeled(alpha, region, threshold=threshold, min_area=min_area)
    return [bbox for _, bbox, _ in components]


def crop_masked_components(
    image: Image.Image,
    region: BBox,
    labels: np.ndarray,
    selected_labels: Iterable[int],
    bbox: BBox,
) -> Image.Image:
    """Crop bbox while zeroing pixels not belonging to selected component labels."""
    rx0, ry0, _, _ = region
    bx0, by0, bx1, by1 = bbox
    label_set = set(selected_labels)
    crop_arr = np.array(crop_inclusive(image, bbox)).copy()
    sub_labels = labels[by0 - ry0 : by1 - ry0 + 1, bx0 - rx0 : bx1 - rx0 + 1]
    keep_mask = np.isin(sub_labels, list(label_set))
    crop_arr[~keep_mask] = (0, 0, 0, 0)
    return Image.fromarray(crop_arr, mode="RGBA")


def merge_boxes(boxes: Iterable[BBox]) -> BBox:
    """Return the enclosing inclusive bounding box of one or more boxes."""
    box_list = list(boxes)
    if not box_list:
        raise ValueError("Cannot merge empty box sequence")
    return (
        min(b[0] for b in box_list),
        min(b[1] for b in box_list),
        max(b[2] for b in box_list),
        max(b[3] for b in box_list),
    )


def crop_inclusive(image: Image.Image, bbox: BBox) -> Image.Image:
    """Crop an inclusive (x0, y0, x1, y1) region from an RGBA image."""
    x0, y0, x1, y1 = bbox
    return image.crop((x0, y0, x1 + 1, y1 + 1))


def scale_nearest(
    image: Image.Image,
    scale: float,
    min_size: int = 1,
) -> Image.Image:
    """Resize image using strict nearest-neighbor filtering."""
    new_w = max(min_size, int(round(image.width * scale)))
    new_h = max(min_size, int(round(image.height * scale)))
    return image.resize((new_w, new_h), Image.Resampling.NEAREST)


def resize_exact_nearest(
    image: Image.Image,
    target_w: int,
    target_h: int,
) -> Image.Image:
    """Resize image to exact dimensions using nearest-neighbor filtering."""
    return image.resize((target_w, target_h), Image.Resampling.NEAREST)


def place_in_cell(
    sprite: Image.Image,
    cell_w: int,
    cell_h: int,
    align: str = "bottom-center",
    padding: int = 2,
    uniform_scale: float | None = None,
) -> Image.Image:
    """Scale sprite with nearest-neighbor and align inside a transparent cell."""
    usable_w = max(1, cell_w - 2 * padding)
    usable_h = max(1, cell_h - 2 * padding)
    scale = uniform_scale if uniform_scale is not None else min(usable_w / sprite.width, usable_h / sprite.height)

    scaled = scale_nearest(sprite, scale)
    # Clamp only if rounding pushed a dimension 1px over cell size.
    if scaled.width > cell_w or scaled.height > cell_h:
        clamp_scale = min(cell_w / scaled.width, cell_h / scaled.height)
        scaled = scale_nearest(scaled, clamp_scale)

    canvas = Image.new("RGBA", (cell_w, cell_h), (0, 0, 0, 0))
    if align == "bottom-center":
        dest_x = (cell_w - scaled.width) // 2
        dest_y = max(0, cell_h - padding - scaled.height)
    elif align == "center":
        dest_x = (cell_w - scaled.width) // 2
        dest_y = (cell_h - scaled.height) // 2
    else:
        raise ValueError(f"Unsupported align mode: {align}")

    canvas.paste(scaled, (dest_x, dest_y), scaled)
    return canvas


def pack_grid_sheet(
    cells: list[list[Image.Image]],
    cell_w: int,
    cell_h: int,
) -> Image.Image:
    """Pack a 2D list of uniform cells into a transparent sprite sheet."""
    if not cells or not cells[0]:
        raise ValueError("Cells matrix cannot be empty")
    rows = len(cells)
    cols = len(cells[0])
    sheet = Image.new("RGBA", (cols * cell_w, rows * cell_h), (0, 0, 0, 0))
    for r, row in enumerate(cells):
        if len(row) != cols:
            raise ValueError(f"Inconsistent column count at row {r}: expected {cols}, got {len(row)}")
        for c, cell in enumerate(row):
            if cell.size != (cell_w, cell_h):
                raise ValueError(f"Cell ({r}, {c}) size {cell.size} does not match {(cell_w, cell_h)}")
            sheet.paste(cell, (c * cell_w, r * cell_h), cell)
    return sheet
