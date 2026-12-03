from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from typing import Any


def bundle_root() -> Path:
    """Return the read-only data root used by PyInstaller bundles."""
    return Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parents[2]))


def project_root() -> Path:
    """Return the writable project root.

    Works for source checkouts, editable installs, and frozen binaries. In a
    frozen binary, user data is stored under ``~/.cs2-training-companion``.
    """
    env = os.environ.get("CS2_COMPANION_ROOT")
    if env:
        return Path(env)
    if getattr(sys, "frozen", False):
        return Path.home() / ".cs2-training-companion"
    current = Path(__file__).resolve()
    for parent in current.parents:
        if (parent / "pyproject.toml").exists():
            return parent
    return current.parents[2]


def data_dir() -> Path:
    if getattr(sys, "frozen", False) and not os.environ.get("CS2_COMPANION_ROOT"):
        return bundle_root() / "data"
    return project_root() / "data"


def progress_path() -> Path:
    return project_root() / "data" / "progress.json"


def profiles_path() -> Path:
    return project_root() / "data" / "profiles.json"


def favorites_path() -> Path:
    return project_root() / "data" / "favorites.json"


def output_dir() -> Path:
    path = project_root() / "output"
    path.mkdir(parents=True, exist_ok=True)
    return path


def load_json(path: Path, default: Any = None) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        return default if default is not None else {}


def save_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2), encoding="utf-8")


def load_pros() -> list[dict[str, Any]]:
    pros: list[dict[str, Any]] = []
    for path in sorted((data_dir() / "pros").glob("*.json")):
        item = load_json(path, {})
        if isinstance(item, dict) and item.get("name"):
            pros.append(item)
    return pros


def load_lineups() -> dict[str, list[dict[str, Any]]]:
    lineups: dict[str, list[dict[str, Any]]] = {}
    for path in sorted((data_dir() / "lineups").glob("*.json")):
        item = load_json(path, {})
        if isinstance(item, dict) and item.get("map"):
            lineups[item["map"]] = item.get("lineups", [])
    return lineups


def load_progress() -> dict[str, Any]:
    default = {
        "settings_finalized": False,
        "crosshair_set": False,
        "lineups_practiced": {},
        "training_history": {},
        "streak": 0,
        "last_training_date": "",
    }
    saved = load_json(progress_path(), {})
    default.update(saved or {})
    return default


def save_progress(progress: dict[str, Any]) -> None:
    save_json(progress_path(), progress)


def load_profiles() -> dict[str, dict[str, Any]]:
    saved = load_json(profiles_path(), {})
    return saved if isinstance(saved, dict) else {}


def save_profile(name: str, settings: dict[str, Any]) -> None:
    profiles = load_profiles()
    profiles[name] = settings
    save_json(profiles_path(), profiles)


def load_favorites() -> dict[str, list[str]]:
    saved = load_json(favorites_path(), {})
    if not isinstance(saved, dict):
        saved = {}
    return {
        "pros": [str(item) for item in saved.get("pros", [])],
        "lineups": [str(item) for item in saved.get("lineups", [])],
    }


def save_favorites(favorites: dict[str, list[str]]) -> None:
    save_json(favorites_path(), favorites)


def toggle_favorite(kind: str, key: str) -> bool:
    favorites = load_favorites()
    values = set(favorites.get(kind, []))
    if key in values:
        values.remove(key)
        active = False
    else:
        values.add(key)
        active = True
    favorites[kind] = sorted(values)
    save_favorites(favorites)
    return active
