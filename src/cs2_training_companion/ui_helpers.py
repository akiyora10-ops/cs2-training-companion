from __future__ import annotations

from pathlib import Path

from textual.app import App


def copy_text(text: str) -> tuple[bool, str]:
    try:
        import pyperclip

        pyperclip.copy(text)
        return True, "Copied to clipboard"
    except Exception as exc:  # clipboard can be unavailable in headless terminals
        return False, f"Clipboard unavailable: {exc}"


def save_text(text: str, filename: str) -> tuple[bool, str]:
    try:
        from .data_utils import output_dir

        path: Path = output_dir() / filename
        path.write_text(text, encoding="utf-8")
        return True, f"Saved to {path}"
    except Exception as exc:
        return False, f"Save failed: {exc}"


def notify(app: App, message: str, error: bool = False) -> None:
    try:
        app.notify(message, severity="error" if error else "information")
    except Exception:
        pass
