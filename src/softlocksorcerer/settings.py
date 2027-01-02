"""Softlock Sorcerer's settings: :data:`SHEET`, kept in :func:`settings_path`.

They're settingskit's: checked as they're read, a damaged file put aside, and written
each time one changes. Real crashes are logged beside them (:func:`crash_log_path`). The
folder is savekit's (``SOFTLOCK_HOME`` to use a throwaway one, as ``task preview`` does).
"""

from __future__ import annotations

from pathlib import Path

from menukit import faults
from savekit import place
from settingskit.options import Choice, Steps, Toggle
from settingskit.sheet import Sheet
from settingskit.store import NAME

from softlocksorcerer.palette import THEMES

THEME = "theme"
FULL_SCREEN = "full_screen"
MUSIC = "music"
SOUNDS = "sounds"

SHEET = Sheet(
    "softlock-sorcerer",
    (
        Choice(THEME, "Theme", tuple(THEMES)),
        Toggle(FULL_SCREEN, "Full screen"),
        Steps(MUSIC, "Music", 0, 100, every=10, default=70, unit="%"),
        Steps(SOUNDS, "Sound effects", 0, 100, every=10, default=80, unit="%"),
    ),
)
"""What the player can change."""


def _save_dir() -> Path:
    """Return the folder the game keeps its files in."""
    return place.save_dir("SOFTLOCK_HOME", "SoftlockSorcerer", "softlock-sorcerer")


def settings_path() -> Path:
    """Return the file the settings are kept in."""
    return _save_dir() / NAME


def crash_log_path() -> Path:
    """Return the file real crashes are logged in (menukit's), beside the settings."""
    return _save_dir() / faults.NAME
