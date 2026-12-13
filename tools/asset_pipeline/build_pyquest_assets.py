"""Build lightweight nearest-neighbor processed assets and manifest for PyQuest."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

from slicer import (
    BBox,
    crop_inclusive,
    crop_masked_components,
    extract_connected_components,
    extract_connected_components_labeled,
    find_col_segments,
    find_row_bands,
    merge_boxes,
    pack_grid_sheet,
    place_in_cell,
    resize_exact_nearest,
    scale_nearest,
    tight_bbox,
)
from validate_manifest import validate_manifest_file


RAW_COBE = "games/pyquest/assets/raw/Gemini_Generated_Image_yydu07yydu07yydu.png"
RAW_COBE_EXPR = "games/pyquest/assets/raw/Gemini_Generated_Image_wxcy5zwxcy5zwxcy.png"
RAW_NPCS = "games/pyquest/assets/raw/Gemini_Generated_Image_yxbxojyxbxojyxbx.png"
RAW_ICONS = "games/pyquest/assets/raw/Gemini_Generated_Image_u074mhu074mhu074.png"
RAW_TILES = "games/pyquest/assets/raw/Gemini_Generated_Image_shqdwxshqdwxshqd.png"
RAW_BACKGROUNDS = [
    ("bg_zone1_gate", "games/pyquest/assets/raw/Gemini_Generated_Image_odwfy4odwfy4odwf.jpeg"),
    ("bg_zone2_canteen", "games/pyquest/assets/raw/Gemini_Generated_Image_dmq6fidmq6fidmq6.jpeg"),
    ("bg_zone3_club", "games/pyquest/assets/raw/Gemini_Generated_Image_xxfo0jxxfo0jxxfo.jpeg"),
    ("bg_zone4_park", "games/pyquest/assets/raw/Gemini_Generated_Image_qbkmccqbkmccqbkm.jpeg"),
]

CHARACTER_CELL = 64
ICON_SIZE = 32
TILE_SIZE = 32
BG_WIDTH = 480
BG_HEIGHT = 270
SOURCE_TILE_PX = 137.0

NPC_IDS = [
    "cat_scarf",
    "fox_cap",
    "bunny_ribbon",
    "panda_chef",
    "raccoon_clerk",
]

ICON_IDS = [
    # Row 1: Status & Uang
    "coin",
    "coin_stack",
    "cash_bill",
    "wallet",
    "battery_full",
    "battery_mid",
    "battery_low",
    "bolt_yellow",
    "bolt_ar",
    "battery_bolt",
    "ar_glasses",
    "energy_shield",
    # Row 2: Makanan & Minuman Kantin
    "sandwich",
    "melon_bread",
    "milk_strawberry",
    "milk_chocolate",
    "apple_red",
    "apple_green",
    "iced_tea",
    "juice_box",
    "onigiri",
    "snack_chips",
    "ramen_bowl",
    "water_bottle",
    # Row 3: Isi Tas Sekolah
    "backpack_blue",
    "backpack_red",
    "notebook_closed",
    "notebook_open",
    "pencil",
    "pen",
    "pencil_case",
    "eraser",
    "ruler",
    "student_id",
    "calculator",
    "water_tumbler",
    # Row 4: Koleksi & Loker
    "locker_closed",
    "locker_open",
    "lockbox_closed",
    "lockbox_open",
    "sticker_star",
    "sticker_bolt",
    "sticker_robot",
    "sticker_paw",
    "card_profile",
    "card_badge",
    "locker_key",
    "medal_set",
]

ZONE_TILE_NAMES = {
    1: [
        "paving_grid", "paving_moss", "dirt_path_top", "soil_speckled", "stairs_top", "brick_wall_top",
        "paving_plain", "grass_tuft", "dirt_path_mid", "mud_edge", "stairs_bottom", "brick_wall_mid",
    ],
    2: [
        "tile_blue_top", "tile_cream_top", "checker_top", "wall_blue", "wall_mosaic_a", "wall_mosaic_b",
        "tile_blue_bottom", "tile_cream_bottom", "checker_bottom", "wall_cream_a", "wall_cream_b", "wall_cream_c",
    ],
    3: [
        "floor_beige_top", "floor_gray_top", "tech_floor_top", "wall_gray_plain", "wall_grid_top", "wall_outlet",
        "floor_beige_bottom", "floor_gray_bottom", "tech_floor_bottom", "wall_window_a", "wall_cream_plain", "wall_window_b",
    ],
    4: [
        "stone_grid_top", "park_path_a", "park_path_b", "curb_road", "wood_deck", "cobble_a",
        "stone_grid_bottom", "park_grass_a", "park_grass_b", "park_grass_c", "wood_bridge", "cobble_b",
    ],
}

# Verified inclusive prop bounding boxes per zone from raw tileset right-hand regions.
ZONE_PROPS: dict[int, list[tuple[str, BBox]]] = {
    1: [
        ("school_gate_closed", (952, 125, 1250, 264)),
        ("school_gate_open", (952, 281, 1250, 413)),
        ("chain_fence_closed", (1269, 145, 1459, 262)),
        ("chain_fence_open", (1269, 295, 1536, 411)),
        ("notice_board", (1486, 134, 1649, 262)),
        ("park_sign", (1559, 285, 1667, 410)),
        ("trees_pair", (1668, 124, 1997, 410)),
        ("bush_small", (2012, 138, 2093, 203)),
        ("planter_box", (2021, 227, 2139, 307)),
        ("flower_planter", (1965, 335, 2091, 410)),
        ("stone_wall_top_corner", (2116, 121, 2297, 250)),
        ("flower_bush", (2156, 229, 2245, 307)),
        ("stone_wall_bottom_corner", (2116, 274, 2296, 411)),
    ],
    2: [
        ("canteen_table_chairs", (945, 580, 1149, 687)),
        ("canteen_table_stools", (951, 730, 1144, 840)),
        ("round_table_stools", (1182, 585, 1337, 691)),
        ("counter_register", (1364, 587, 1561, 690)),
        ("canteen_serving_bar", (1181, 722, 1561, 840)),
        ("snack_shelf_tall", (1586, 566, 1739, 690)),
        ("food_display_case", (1583, 723, 1742, 840)),
        ("snack_rack_a", (1764, 588, 1843, 682)),
        ("snack_rack_b", (1866, 589, 1944, 682)),
        ("vending_red", (1764, 707, 1845, 840)),
        ("vending_blue", (1861, 707, 1942, 840)),
        ("menu_board_a", (1971, 563, 2101, 655)),
        ("menu_board_b", (2124, 563, 2278, 655)),
        ("cashier_desk", (1960, 735, 2099, 840)),
        ("fridge_narrow", (2118, 693, 2200, 840)),
        ("fridge_wide", (2210, 682, 2295, 840)),
    ],
    3: [
        ("lockers_4_closed", (941, 994, 1109, 1126)),
        ("lockers_4_one_open", (941, 1146, 1108, 1279)),
        ("lockers_3_one_open", (1124, 994, 1251, 1126)),
        ("lockers_2_open_bag", (1124, 1146, 1271, 1281)),
        ("locker_2_open_gear", (1294, 994, 1422, 1126)),
        ("lockers_3_open_full", (1280, 1147, 1446, 1280)),
        ("desk_pc", (1472, 1002, 1670, 1126)),
        ("desk_robotics_a", (1472, 1140, 1670, 1279)),
        ("desk_electronics", (1688, 1011, 1886, 1126)),
        ("desk_robotics_b", (1688, 1136, 1886, 1279)),
        ("whiteboard", (1920, 993, 2086, 1106)),
        ("chalkboard", (2112, 993, 2298, 1106)),
        ("tools_wires_set", (1906, 1146, 2058, 1275)),
        ("trophy_case_a", (2077, 1141, 2182, 1279)),
        ("trophy_case_b", (2193, 1141, 2298, 1279)),
    ],
    4: [
        ("park_bench_ornate", (954, 1455, 1136, 1565)),
        ("park_bench_wood", (952, 1600, 1137, 1714)),
        ("street_lamp_tall", (1164, 1444, 1231, 1715)),
        ("street_lamp_short", (1252, 1494, 1298, 1715)),
        ("finish_arch", (1325, 1480, 1563, 1715)),
        ("bike_rack", (1594, 1491, 1743, 1564)),
        ("trash_bin_metal", (1598, 1611, 1657, 1715)),
        ("trash_bin_green", (1678, 1620, 1739, 1715)),
        ("hedge_long", (1765, 1476, 1971, 1564)),
        ("bush_flowers_row", (1768, 1572, 1970, 1630)),
        ("iron_fence_a", (1765, 1638, 1903, 1715)),
        ("iron_fence_b", (1907, 1638, 2045, 1716)),
        ("park_tree_a", (1984, 1423, 2135, 1625)),
        ("park_tree_b", (2149, 1423, 2297, 1624)),
        ("park_stone_wall", (2081, 1638, 2300, 1715)),
    ],
}


def make_manifest_entry(
    asset_id: str,
    category: str,
    raw_path: str,
    processed_path: str,
    image: Image.Image,
    tile_w: int,
    tile_h: int,
    cols: int,
    rows: int,
    notes: str = "",
    has_alpha: bool = True,
) -> dict[str, Any]:
    """Create a manifest record matching docs/asset_manifest_template.json."""
    return {
        "id": asset_id,
        "category": category,
        "raw_path": raw_path,
        "processed_path": processed_path,
        "dimensions": {
            "width_px": image.width,
            "height_px": image.height,
        },
        "grid": {
            "tile_width_px": tile_w,
            "tile_height_px": tile_h,
            "columns": cols,
            "rows": rows,
        },
        "transparency": {
            "has_alpha": has_alpha,
            "transparent_color": None,
        },
        "scaling": "nearest-neighbor",
        "preserve_original": True,
        "notes": notes,
    }


def save_png(image: Image.Image, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path, format="PNG", optimize=True)


def build_cobe_and_crystal(repo_root: Path) -> list[dict[str, Any]]:
    raw_im = Image.open(repo_root / RAW_COBE).convert("RGBA")
    alpha = np.array(raw_im)[:, :, 3]
    row_bands = find_row_bands(alpha, threshold=10, min_height=100)
    if len(row_bands) != 4:
        raise ValueError(f"Expected 4 Cobe rows, got {len(row_bands)}")

    frame_crops: list[list[Image.Image]] = []
    max_w = 0
    max_h = 0
    crystal_bbox: BBox | None = None

    for r_idx, (y0, y1) in enumerate(row_bands):
        col_segs = find_col_segments(alpha, y0, y1, threshold=10, min_width=50)
        if len(col_segs) != 4:
            raise ValueError(f"Expected 4 Cobe cols in row {r_idx}, got {len(col_segs)}")
        row_crops: list[Image.Image] = []
        for c_idx, (x0, x1) in enumerate(col_segs):
            bbox = tight_bbox(alpha, (x0, y0, x1, y1))
            if r_idx == 2 and c_idx == 0:
                # Row 3 frame 0 contains Cobe + standalone crystal pedestal; keep pedestal separately too.
                ccs = extract_connected_components(alpha, bbox, min_area=80)
                if len(ccs) >= 2:
                    crystal_bbox = sorted(ccs, key=lambda b: b[0])[-1]
            crop = crop_inclusive(raw_im, bbox)
            max_w = max(max_w, crop.width)
            max_h = max(max_h, crop.height)
            row_crops.append(crop)
        frame_crops.append(row_crops)

    uniform_scale = (CHARACTER_CELL - 4) / max(max_w, max_h)
    cells = [
        [
            place_in_cell(crop, CHARACTER_CELL, CHARACTER_CELL, align="bottom-center", padding=2, uniform_scale=uniform_scale)
            for crop in row
        ]
        for row in frame_crops
    ]
    sheet = pack_grid_sheet(cells, CHARACTER_CELL, CHARACTER_CELL)
    sheet_rel = "games/pyquest/assets/processed/characters/cobe_sheet.png"
    save_png(sheet, repo_root / sheet_rel)

    entries = [
        make_manifest_entry(
            asset_id="cobe_sheet",
            category="character_sheet",
            raw_path=RAW_COBE,
            processed_path=sheet_rel,
            image=sheet,
            tile_w=CHARACTER_CELL,
            tile_h=CHARACTER_CELL,
            cols=4,
            rows=4,
            notes="Rows: 0=idle/wave, 1=walk, 2=collect, 3=celebrate.",
        )
    ]

    if crystal_bbox is not None:
        crystal_crop = crop_inclusive(raw_im, crystal_bbox)
        crystal_norm = place_in_cell(crystal_crop, TILE_SIZE, TILE_SIZE, align="bottom-center", padding=1)
        crystal_rel = "games/pyquest/assets/processed/props/crystal_pedestal.png"
        save_png(crystal_norm, repo_root / crystal_rel)
        entries.append(
            make_manifest_entry(
                asset_id="prop_crystal_pedestal",
                category="prop",
                raw_path=RAW_COBE,
                processed_path=crystal_rel,
                image=crystal_norm,
                tile_w=crystal_norm.width,
                tile_h=crystal_norm.height,
                cols=1,
                rows=1,
                notes="Extracted from Cobe row 3 frame 0 standalone pedestal component.",
            )
        )
    return entries


def build_npcs(repo_root: Path) -> list[dict[str, Any]]:
    raw_im = Image.open(repo_root / RAW_NPCS).convert("RGBA")
    alpha = np.array(raw_im)[:, :, 3]
    row_bands = find_row_bands(alpha, threshold=10, min_height=100)
    if len(row_bands) != len(NPC_IDS):
        raise ValueError(f"Expected {len(NPC_IDS)} NPC rows, got {len(row_bands)}")

    all_rows: list[list[Image.Image]] = []
    max_w = 0
    max_h = 0
    for r_idx, (y0, y1) in enumerate(row_bands):
        col_segs = find_col_segments(alpha, y0, y1, threshold=10, min_width=50)
        if len(col_segs) != 4:
            raise ValueError(f"Expected 4 poses in NPC row {r_idx}, got {len(col_segs)}")
        row_crops: list[Image.Image] = []
        for x0, x1 in col_segs:
            bbox = tight_bbox(alpha, (x0, y0, x1, y1))
            crop = crop_inclusive(raw_im, bbox)
            max_w = max(max_w, crop.width)
            max_h = max(max_h, crop.height)
            row_crops.append(crop)
        all_rows.append(row_crops)

    uniform_scale = (CHARACTER_CELL - 4) / max(max_w, max_h)
    entries: list[dict[str, Any]] = []
    for npc_id, row_crops in zip(NPC_IDS, all_rows):
        cells = [
            place_in_cell(crop, CHARACTER_CELL, CHARACTER_CELL, align="bottom-center", padding=2, uniform_scale=uniform_scale)
            for crop in row_crops
        ]
        sheet = pack_grid_sheet([cells], CHARACTER_CELL, CHARACTER_CELL)
        rel_path = f"games/pyquest/assets/processed/npcs/{npc_id}_sheet.png"
        save_png(sheet, repo_root / rel_path)
        entries.append(
            make_manifest_entry(
                asset_id=f"npc_{npc_id}",
                category="npc_sheet",
                raw_path=RAW_NPCS,
                processed_path=rel_path,
                image=sheet,
                tile_w=CHARACTER_CELL,
                tile_h=CHARACTER_CELL,
                cols=4,
                rows=1,
                notes="Poses: 0=wave, 1=walk/carry, 2=action, 3=celebrate.",
            )
        )
    return entries


def build_icons(repo_root: Path) -> list[dict[str, Any]]:
    raw_im = Image.open(repo_root / RAW_ICONS).convert("RGBA")
    alpha = np.array(raw_im)[:, :, 3]
    # Header banners are <=95px tall, icon rows are 150-162px tall, labels are <=33px tall.
    icon_bands = find_row_bands(alpha, threshold=10, min_height=120)
    if len(icon_bands) != 4:
        raise ValueError(f"Expected 4 icon bands, got {len(icon_bands)}")

    entries: list[dict[str, Any]] = []
    icon_idx = 0
    for band_idx, (y0, y1) in enumerate(icon_bands):
        col_segs = find_col_segments(alpha, y0, y1, threshold=10, min_width=40)
        if len(col_segs) != 12:
            raise ValueError(f"Expected 12 icons in band {band_idx}, got {len(col_segs)}")
        for x0, x1 in col_segs:
            icon_id = ICON_IDS[icon_idx]
            icon_idx += 1
            bbox = tight_bbox(alpha, (x0, y0, x1, y1))
            crop = crop_inclusive(raw_im, bbox)
            norm = place_in_cell(crop, ICON_SIZE, ICON_SIZE, align="center", padding=1)
            rel_path = f"games/pyquest/assets/processed/icons/{icon_id}.png"
            save_png(norm, repo_root / rel_path)
            entries.append(
                make_manifest_entry(
                    asset_id=f"icon_{icon_id}",
                    category="icon",
                    raw_path=RAW_ICONS,
                    processed_path=rel_path,
                    image=norm,
                    tile_w=ICON_SIZE,
                    tile_h=ICON_SIZE,
                    cols=1,
                    rows=1,
                    notes="Label text stripped; centered nearest-neighbor 32x32 icon.",
                )
            )
    return entries


def build_tiles_and_props(repo_root: Path) -> list[dict[str, Any]]:
    raw_im = Image.open(repo_root / RAW_TILES).convert("RGBA")
    alpha = np.array(raw_im)[:, :, 3]
    # Zone headers are ~72px; zone content bands are ~288-294px (Zone 3 has a 9px internal sub-row gap).
    zone_bands = find_row_bands(alpha, threshold=10, min_height=200, merge_gap=20)
    if len(zone_bands) != 4:
        raise ValueError(f"Expected 4 zone content bands, got {len(zone_bands)}")

    entries: list[dict[str, Any]] = []
    prop_scale = TILE_SIZE / SOURCE_TILE_PX

    for zone_idx, (zy0, zy1) in enumerate(zone_bands, start=1):
        # Tiles occupy the left 6 columns (x <= 936).
        tile_alpha = alpha[zy0 : zy1 + 1, :937]
        tile_rows_rel = find_row_bands(tile_alpha, threshold=10, min_height=80)
        if len(tile_rows_rel) != 2:
            raise ValueError(f"Zone {zone_idx}: expected 2 tile rows, got {len(tile_rows_rel)}")

        tile_names = ZONE_TILE_NAMES[zone_idx]
        t_idx = 0
        for ry0, ry1 in tile_rows_rel:
            abs_y0 = zy0 + ry0
            abs_y1 = zy0 + ry1
            col_segs = find_col_segments(alpha[:, :937], abs_y0, abs_y1, threshold=10, min_width=80)
            if len(col_segs) != 6:
                raise ValueError(f"Zone {zone_idx}: expected 6 tile cols, got {len(col_segs)}")
            for x0, x1 in col_segs:
                tile_id = tile_names[t_idx]
                t_idx += 1
                bbox = tight_bbox(alpha, (x0, abs_y0, x1, abs_y1))
                crop = crop_inclusive(raw_im, bbox)
                resized = resize_exact_nearest(crop, TILE_SIZE, TILE_SIZE)
                rel_path = f"games/pyquest/assets/processed/tiles/zone{zone_idx}/{tile_id}.png"
                save_png(resized, repo_root / rel_path)
                entries.append(
                    make_manifest_entry(
                        asset_id=f"tile_z{zone_idx}_{tile_id}",
                        category=f"tile_zone{zone_idx}",
                        raw_path=RAW_TILES,
                        processed_path=rel_path,
                        image=resized,
                        tile_w=TILE_SIZE,
                        tile_h=TILE_SIZE,
                        cols=1,
                        rows=1,
                        notes=f"Zone {zone_idx} base 32x32 tile.",
                    )
                )

        # Props occupy verified regions on the right side of each zone.
        # Label components across the whole zone prop area so nested/L-shaped props never bleed.
        prop_area = (938, zy0, raw_im.width - 1, zy1)
        zone_labels, zone_components = extract_connected_components_labeled(
            alpha, prop_area, threshold=10, min_area=80
        )
        for prop_id, region in ZONE_PROPS[zone_idx]:
            rx0, ry0, rx1, ry1 = region
            matched = [
                (lbl, cbox)
                for lbl, cbox, (cx, cy) in zone_components
                if rx0 <= cx <= rx1 and ry0 <= cy <= ry1
            ]
            if not matched:
                raise ValueError(f"Zone {zone_idx} prop '{prop_id}' matched no component in {region}")
            bbox = merge_boxes(cbox for _, cbox in matched)
            crop = crop_masked_components(raw_im, prop_area, zone_labels, [lbl for lbl, _ in matched], bbox)
            scaled = scale_nearest(crop, prop_scale)
            rel_path = f"games/pyquest/assets/processed/props/zone{zone_idx}/{prop_id}.png"
            save_png(scaled, repo_root / rel_path)
            entries.append(
                make_manifest_entry(
                    asset_id=f"prop_z{zone_idx}_{prop_id}",
                    category=f"prop_zone{zone_idx}",
                    raw_path=RAW_TILES,
                    processed_path=rel_path,
                    image=scaled,
                    tile_w=scaled.width,
                    tile_h=scaled.height,
                    cols=1,
                    rows=1,
                    notes=f"Zone {zone_idx} prop scaled proportionally to 32px tile grid.",
                )
            )

    return entries


def build_cobe_expressions(repo_root: Path) -> list[dict[str, Any]]:
    raw_im = Image.open(repo_root / RAW_COBE_EXPR).convert("RGBA")
    alpha = np.array(raw_im)[:, :, 3]
    row_bands = find_row_bands(alpha, threshold=10, min_height=100)
    if len(row_bands) != 2:
        raise ValueError(f"Expected 2 Cobe expression rows, got {len(row_bands)}")

    frame_crops: list[list[Image.Image]] = []
    max_w = 0
    max_h = 0
    for r_idx, (y0, y1) in enumerate(row_bands):
        col_segs = find_col_segments(alpha, y0, y1, threshold=10, min_width=50)
        if len(col_segs) != 4:
            raise ValueError(f"Expected 4 Cobe expression cols in row {r_idx}, got {len(col_segs)}")
        row_crops: list[Image.Image] = []
        for x0, x1 in col_segs:
            bbox = tight_bbox(alpha, (x0, y0, x1, y1))
            crop = crop_inclusive(raw_im, bbox)
            max_w = max(max_w, crop.width)
            max_h = max(max_h, crop.height)
            row_crops.append(crop)
        frame_crops.append(row_crops)

    uniform_scale = (CHARACTER_CELL - 4) / max(max_w, max_h)
    cells = [
        [
            place_in_cell(crop, CHARACTER_CELL, CHARACTER_CELL, align="bottom-center", padding=2, uniform_scale=uniform_scale)
            for crop in row
        ]
        for row in frame_crops
    ]
    sheet = pack_grid_sheet(cells, CHARACTER_CELL, CHARACTER_CELL)
    rel_path = "games/pyquest/assets/processed/characters/cobe_expressions_sheet.png"
    save_png(sheet, repo_root / rel_path)
    return [
        make_manifest_entry(
            asset_id="cobe_expressions_sheet",
            category="character_sheet",
            raw_path=RAW_COBE_EXPR,
            processed_path=rel_path,
            image=sheet,
            tile_w=CHARACTER_CELL,
            tile_h=CHARACTER_CELL,
            cols=4,
            rows=2,
            notes="Rows: 0=confused, 1=thinking.",
        )
    ]


def build_backgrounds(repo_root: Path) -> list[dict[str, Any]]:
    entries: list[dict[str, Any]] = []
    for bg_id, raw_rel in RAW_BACKGROUNDS:
        raw_im = Image.open(repo_root / raw_rel).convert("RGB")
        resized = resize_exact_nearest(raw_im, BG_WIDTH, BG_HEIGHT)
        rel_path = f"games/pyquest/assets/processed/backgrounds/{bg_id}.png"
        save_png(resized, repo_root / rel_path)
        entries.append(
            make_manifest_entry(
                asset_id=bg_id,
                category="background",
                raw_path=raw_rel,
                processed_path=rel_path,
                image=resized,
                tile_w=BG_WIDTH,
                tile_h=BG_HEIGHT,
                cols=1,
                rows=1,
                notes="Full 16:9 zone scene resized via nearest-neighbor.",
                has_alpha=False,
            )
        )
    return entries


def build_all(repo_root: Path | None = None) -> Path:
    root = repo_root if repo_root is not None else Path(__file__).resolve().parents[2]
    assets: list[dict[str, Any]] = []
    assets.extend(build_cobe_and_crystal(root))
    assets.extend(build_cobe_expressions(root))
    assets.extend(build_npcs(root))
    assets.extend(build_icons(root))
    assets.extend(build_tiles_and_props(root))
    assets.extend(build_backgrounds(root))

    manifest = {
        "schema_version": "1.0.0",
        "game_id": "pyquest",
        "assets": assets,
    }
    manifest_path = root / "games" / "pyquest" / "assets" / "processed" / "manifest.json"
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    errors = validate_manifest_file(manifest_path, root)
    if errors:
        raise RuntimeError("Generated manifest failed validation:\n" + "\n".join(errors))
    return manifest_path


if __name__ == "__main__":
    out_manifest = build_all()
    print(f"BUILT_OK: {out_manifest}")
