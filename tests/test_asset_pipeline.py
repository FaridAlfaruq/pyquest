"""Automated tests for the PyQuest pixel-art asset slicing and manifest validator."""

from __future__ import annotations

import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image


PIPELINE_DIR = Path(__file__).resolve().parents[1] / "tools" / "asset_pipeline"
if str(PIPELINE_DIR) not in sys.path:
    sys.path.insert(0, str(PIPELINE_DIR))

from slicer import (  # noqa: E402
    crop_inclusive,
    crop_masked_components,
    extract_connected_components,
    extract_connected_components_labeled,
    find_col_segments,
    find_row_bands,
    pack_grid_sheet,
    place_in_cell,
    tight_bbox,
)
from validate_manifest import validate_manifest_data  # noqa: E402


def _make_overhanging_sheet() -> Image.Image:
    """Create a 100x40 sheet with two sprites where sprite 2 crosses x=50."""
    img = Image.new("RGBA", (100, 40), (0, 0, 0, 0))
    px = img.load()
    # Sprite 1: x=6..25, y=8..31
    for x in range(6, 26):
        for y in range(8, 32):
            px[x, y] = (200, 80, 40, 255)
    # Sprite 2: x=46..79, y=10..33 (overhangs naive x=50 midpoint!)
    for x in range(46, 80):
        for y in range(10, 34):
            px[x, y] = (40, 120, 220, 255)
    # Add a 1px stray noise speck at (95, 2) that should be filtered out.
    px[95, 2] = (255, 255, 255, 255)
    return img


def test_gutter_slicer_preserves_overhanging_sprite_and_filters_noise() -> None:
    sheet = _make_overhanging_sheet()
    alpha = np.array(sheet)[:, :, 3]

    bands = find_row_bands(alpha, threshold=10, min_height=10)
    assert bands == [(8, 33)]

    y0, y1 = bands[0]
    cols = find_col_segments(alpha, y0, y1, threshold=10, min_width=8)
    assert cols == [(6, 25), (46, 79)]

    cells = []
    for x0, x1 in cols:
        bbox = tight_bbox(alpha, (x0, y0, x1, y1))
        crop = crop_inclusive(sheet, bbox)
        cells.append(place_in_cell(crop, 64, 64, align="bottom-center", padding=2, uniform_scale=1.0))

    packed = pack_grid_sheet([cells], 64, 64)
    assert packed.size == (128, 64)

    # Second sprite was 34px wide; ensure full width survives inside second cell (x=64..127).
    right_cell_alpha = np.array(packed)[:, 64:128, 3]
    ys, xs = np.where(right_cell_alpha > 0)
    assert (xs.max() - xs.min() + 1) == 34
    # Bottom-center with padding=2 places bottom opaque pixel at y = 64 - 2 - 1 = 61.
    assert ys.max() == 61


def test_connected_components_filters_tiny_specks() -> None:
    arr = np.zeros((40, 40), dtype=np.uint8)
    arr[5:15, 5:15] = 255  # area 100
    arr[25:27, 25:27] = 255  # area 4 (speck)

    boxes = extract_connected_components(arr, (0, 0, 39, 39), threshold=10, min_area=50)
    assert boxes == [(5, 5, 14, 14)]


def test_masked_component_crop_isolates_nested_prop_without_bleed() -> None:
    img = Image.new("RGBA", (60, 60), (0, 0, 0, 0))
    arr = np.array(img)
    # L-shaped outer wall (blue) wrapping around inner planter (green).
    arr[5:15, 5:50] = (0, 0, 255, 255)
    arr[5:50, 40:50] = (0, 0, 255, 255)
    arr[22:36, 12:30] = (0, 255, 0, 255)
    img = Image.fromarray(arr, mode="RGBA")
    alpha = arr[:, :, 3]

    region = (0, 0, 59, 59)
    labels, comps = extract_connected_components_labeled(alpha, region, threshold=10, min_area=50)
    assert len(comps) == 2

    wall_lbl, wall_box, _ = max(comps, key=lambda item: (item[1][2] - item[1][0]) * (item[1][3] - item[1][1]))
    wall_crop = crop_masked_components(img, region, labels, [wall_lbl], wall_box)
    wall_colors = {tuple(px.tolist()) for px in np.array(wall_crop).reshape(-1, 4)}
    assert (0, 255, 0, 255) not in wall_colors
    assert (0, 0, 255, 255) in wall_colors


def test_find_row_bands_merges_small_internal_subrow_gaps() -> None:
    alpha = np.zeros((100, 20), dtype=np.uint8)
    alpha[5:20, :] = 255    # header (15px)
    alpha[30:55, :] = 255   # sub-row A (25px)
    alpha[60:85, :] = 255   # sub-row B (25px), gap=5px

    bands = find_row_bands(alpha, threshold=10, min_height=40, merge_gap=8)
    assert bands == [(30, 84)]


def test_nearest_neighbor_preserves_crisp_colors_without_blur() -> None:
    src = Image.new("RGBA", (8, 8), (0, 0, 0, 0))
    px = src.load()
    for x in range(4):
        for y in range(8):
            px[x, y] = (255, 0, 0, 255)
            px[x + 4, y] = (0, 0, 255, 255)

    cell = place_in_cell(src, 32, 32, align="center", padding=0, uniform_scale=4.0)
    colors = {tuple(px.tolist()) for px in np.array(cell).reshape(-1, 4)}
    assert colors == {(255, 0, 0, 255), (0, 0, 255, 255)}


def test_manifest_validator_accepts_valid_and_rejects_bad_entries() -> None:
    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp_path = Path(tmp_dir)
        raw_file = tmp_path / "raw.png"
        proc_file = tmp_path / "proc.png"
        Image.new("RGBA", (32, 32), (10, 20, 30, 255)).save(raw_file)
        Image.new("RGBA", (64, 32), (10, 20, 30, 255)).save(proc_file)

        valid = {
            "schema_version": "1.0.0",
            "game_id": "pyquest",
            "assets": [
                {
                    "id": "demo_sheet",
                    "category": "npc_sheet",
                    "raw_path": "raw.png",
                    "processed_path": "proc.png",
                    "dimensions": {"width_px": 64, "height_px": 32},
                    "grid": {"tile_width_px": 32, "tile_height_px": 32, "columns": 2, "rows": 1},
                    "transparency": {"has_alpha": True, "transparent_color": None},
                    "scaling": "nearest-neighbor",
                    "preserve_original": True,
                    "notes": "",
                }
            ],
        }
        assert validate_manifest_data(valid, tmp_path) == []

        bad_scaling = {**valid, "assets": [{**valid["assets"][0], "scaling": "bilinear"}]}
        assert any("nearest-neighbor" in err for err in validate_manifest_data(bad_scaling, tmp_path))

        bad_grid = {
            **valid,
            "assets": [{**valid["assets"][0], "grid": {"tile_width_px": 32, "tile_height_px": 32, "columns": 3, "rows": 1}}],
        }
        assert any("grid" in err for err in validate_manifest_data(bad_grid, tmp_path))

        rgb_only = tmp_path / "no_alpha.png"
        Image.new("RGB", (64, 32), (10, 20, 30)).save(rgb_only)
        bad_alpha = {**valid, "assets": [{**valid["assets"][0], "processed_path": "no_alpha.png"}]}
        assert any("alpha" in err for err in validate_manifest_data(bad_alpha, tmp_path))

        bg_ok = {
            **valid,
            "assets": [
                {
                    "id": "bg_demo",
                    "category": "background",
                    "raw_path": "raw.png",
                    "processed_path": "no_alpha.png",
                    "dimensions": {"width_px": 64, "height_px": 32},
                    "grid": {"tile_width_px": 64, "tile_height_px": 32, "columns": 1, "rows": 1},
                    "transparency": {"has_alpha": False, "transparent_color": None},
                    "scaling": "nearest-neighbor",
                    "preserve_original": True,
                    "notes": "",
                }
            ],
        }
        assert validate_manifest_data(bg_ok, tmp_path) == []
