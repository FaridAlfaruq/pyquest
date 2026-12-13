"""Build a self-contained static web bundle in dist/ for GitHub Pages deployment."""

from __future__ import annotations

import shutil
from pathlib import Path


def build_dist(repo_root: Path | None = None) -> Path:
    """Assemble web UI, processed assets, and pure-Python modules into dist/."""
    root = repo_root if repo_root is not None else Path(__file__).resolve().parents[1]
    dist_dir = root / "dist"
    if dist_dir.exists():
        shutil.rmtree(dist_dir)
    dist_dir.mkdir(parents=True, exist_ok=True)

    web_src = root / "games" / "pyquest" / "web"
    for item in web_src.iterdir():
        if item.is_file():
            shutil.copy2(item, dist_dir / item.name)

    processed_src = root / "games" / "pyquest" / "assets" / "processed"
    shutil.copytree(processed_src, dist_dir / "assets" / "processed")

    shared_dest = dist_dir / "py" / "games" / "shared"
    shared_dest.mkdir(parents=True, exist_ok=True)
    for py_file in (root / "games" / "shared").glob("*.py"):
        shutil.copy2(py_file, shared_dest / py_file.name)

    src_dest = dist_dir / "py" / "games" / "pyquest" / "src"
    src_dest.mkdir(parents=True, exist_ok=True)
    for py_file in (root / "games" / "pyquest" / "src").glob("*.py"):
        shutil.copy2(py_file, src_dest / py_file.name)

    # Prevent GitHub Pages Jekyll processing from ignoring or altering files.
    (dist_dir / ".nojekyll").write_text("", encoding="utf-8")
    return dist_dir


if __name__ == "__main__":
    out_dir = build_dist()
    files = [p for p in out_dir.rglob("*") if p.is_file()]
    total_bytes = sum(p.stat().st_size for p in files)
    print(f"DIST_OK: {len(files)} files, {total_bytes} bytes at {out_dir}")
