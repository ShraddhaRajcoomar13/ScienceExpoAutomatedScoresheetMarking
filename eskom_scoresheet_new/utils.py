"""Small shared helpers used by more than one module."""

from __future__ import annotations

import shutil
from pathlib import Path

IMAGE_EXTENSIONS = {
    ".jpg",
    ".jpeg",
    ".png",
    ".tif",
    ".tiff",
    ".bmp",
    ".webp",
    ".heic",
    ".heif",
    ".avif",
    ".jpe",
    ".jfif",
    ".jfi",
}


def discover_judging_folders(root: Path, expected: list[str], create_missing: bool = True) -> list[Path]:
    """Return judging folders under `root`, creating missing ones when requested.

    Missing folders are created by default so the pipeline can initialize its
    expected input structure at runtime without manual setup."""
    folders: list[Path] = []
    for name in expected:
        folder = root / name
        if folder.exists():
            if folder.is_dir():
                folders.append(folder)
            continue

        if create_missing:
            folder.mkdir(parents=True, exist_ok=True)
        if folder.is_dir():
            folders.append(folder)
    return folders


def ensure_subfolders(folder: Path) -> dict[str, Path]:
    """Create processed/errors/logs subfolders under a judging folder and
    return their paths."""
    subfolders = {
        "processed": folder / "processed",
        "errors": folder / "errors",
        "logs": folder / "logs",
    }
    for path in subfolders.values():
        path.mkdir(parents=True, exist_ok=True)
    return subfolders


def list_images(folder: Path) -> list[Path]:
    """Images directly inside `folder`, skipping processed/errors/logs
    subfolders and anything already moved there on a prior run."""
    skip_dirs = {"processed", "errors", "logs"}
    return sorted(
        p for p in folder.iterdir()
        if p.is_file()
        and p.suffix.lower() in IMAGE_EXTENSIONS
        and p.parent.name not in skip_dirs
    )


def move_file(src: Path, dest_folder: Path) -> Path:
    """Move a file into dest_folder, disambiguating name collisions so a
    rerun never silently overwrites a previous result."""
    dest_folder.mkdir(parents=True, exist_ok=True)
    dest = dest_folder / src.name
    counter = 1
    while dest.exists():
        dest = dest_folder / f"{src.stem}__{counter}{src.suffix}"
        counter += 1
    shutil.move(str(src), str(dest))
    return dest
