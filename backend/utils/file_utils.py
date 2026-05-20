from __future__ import annotations

import re
from datetime import datetime
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]

OUTPUT_DIRS = {
    "audio": ROOT_DIR / "audio",
    "images": ROOT_DIR / "images",
    "videos": ROOT_DIR / "videos",
    "outputs": ROOT_DIR / "outputs",
    "temp": ROOT_DIR / "temp",
}


def ensure_project_dirs() -> None:
    for directory in OUTPUT_DIRS.values():
        directory.mkdir(parents=True, exist_ok=True)


def slugify(text: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9]+", "_", text.strip().lower()).strip("_")
    return slug[:60] or "lesson"


def timestamp() -> str:
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def write_text_file(path: Path, content: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return path