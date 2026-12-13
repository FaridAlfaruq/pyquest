"""Headless validator checking asset manifests against template schema and processed PNGs."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

from PIL import Image


REQUIRED_TOP_KEYS = {"schema_version", "game_id", "assets"}
REQUIRED_ASSET_KEYS = {
    "id",
    "category",
    "raw_path",
    "processed_path",
    "dimensions",
    "grid",
    "transparency",
    "scaling",
    "preserve_original",
}


def validate_manifest_data(data: dict[str, Any], repo_root: Path) -> list[str]:
    """Validate manifest dict against schema and actual files; return error strings."""
    errors: list[str] = []
    missing_top = REQUIRED_TOP_KEYS - set(data.keys())
    if missing_top:
        errors.append(f"Missing top-level keys: {sorted(missing_top)}")
        return errors

    if not isinstance(data["game_id"], str) or not data["game_id"]:
        errors.append("game_id must be a non-empty string")
    if not isinstance(data["assets"], list) or not data["assets"]:
        errors.append("assets must be a non-empty list")
        return errors

    seen_ids: set[str] = set()
    for idx, entry in enumerate(data["assets"]):
        prefix = f"assets[{idx}]"
        if not isinstance(entry, dict):
            errors.append(f"{prefix}: entry must be an object")
            continue
        missing = REQUIRED_ASSET_KEYS - set(entry.keys())
        if missing:
            errors.append(f"{prefix}: missing keys {sorted(missing)}")
            continue

        asset_id = entry["id"]
        if not isinstance(asset_id, str) or not asset_id:
            errors.append(f"{prefix}: id must be a non-empty string")
        elif asset_id in seen_ids:
            errors.append(f"{prefix}: duplicate asset id '{asset_id}'")
        seen_ids.add(str(asset_id))

        if entry["scaling"] != "nearest-neighbor":
            errors.append(f"{prefix} ({asset_id}): scaling must be 'nearest-neighbor'")
        if entry["preserve_original"] is not True:
            errors.append(f"{prefix} ({asset_id}): preserve_original must be true")

        raw_file = repo_root / entry["raw_path"]
        if not raw_file.is_file():
            errors.append(f"{prefix} ({asset_id}): missing raw_path '{entry['raw_path']}'")

        proc_file = repo_root / entry["processed_path"]
        if not proc_file.is_file():
            errors.append(f"{prefix} ({asset_id}): missing processed_path '{entry['processed_path']}'")
            continue

        with Image.open(proc_file) as img:
            actual_w, actual_h = img.size
            has_alpha_band = "A" in img.getbands()

        dims = entry["dimensions"]
        if dims.get("width_px") != actual_w or dims.get("height_px") != actual_h:
            errors.append(
                f"{prefix} ({asset_id}): dimensions {dims} do not match image size {(actual_w, actual_h)}"
            )

        grid = entry["grid"]
        tw = grid.get("tile_width_px", 0)
        th = grid.get("tile_height_px", 0)
        cols = grid.get("columns", 0)
        rows = grid.get("rows", 0)
        if tw <= 0 or th <= 0 or cols <= 0 or rows <= 0:
            errors.append(f"{prefix} ({asset_id}): grid values must be positive integers")
        elif tw * cols != actual_w or th * rows != actual_h:
            errors.append(
                f"{prefix} ({asset_id}): grid {cols}x{rows} of {tw}x{th} != image {(actual_w, actual_h)}"
            )

        trans = entry["transparency"]
        if entry["category"] == "background":
            if trans.get("has_alpha") is not has_alpha_band:
                errors.append(
                    f"{prefix} ({asset_id}): background has_alpha={trans.get('has_alpha')} does not match image alpha={has_alpha_band}"
                )
        elif trans.get("has_alpha") is not True or not has_alpha_band:
            errors.append(f"{prefix} ({asset_id}): processed asset must have alpha transparency")

    return errors


def validate_manifest_file(manifest_path: Path, repo_root: Path) -> list[str]:
    """Load JSON manifest file and validate its contents."""
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    return validate_manifest_data(data, repo_root)


def main(argv: list[str] | None = None) -> int:
    args = argv if argv is not None else sys.argv[1:]
    repo_root = Path(__file__).resolve().parents[2]
    manifest_path = (
        Path(args[0])
        if args
        else repo_root / "games" / "pyquest" / "assets" / "processed" / "manifest.json"
    )
    errors = validate_manifest_file(manifest_path, repo_root)
    if errors:
        for err in errors:
            print(f"ERROR: {err}")
        return 1
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    print(f"MANIFEST_OK: {len(data['assets'])} assets validated at {manifest_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
