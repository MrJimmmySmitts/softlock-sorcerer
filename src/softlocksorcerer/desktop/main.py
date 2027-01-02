"""Softlock Sorcerer's window: ``python -m softlocksorcerer`` (``--seed N``).

The window is menukit's. The settings are written as they change and applied at once:
the theme, and full screen. Real crashes are logged to ``crashes.log`` beside them.
"""

from __future__ import annotations

import argparse
import random
import sys

from menukit.faults import FaultLog
from menukit.qt.window import FlowWindow, run
from settingskit import store
from settingskit.sheet import Settings

from softlocksorcerer import screens, words
from softlocksorcerer.palette import THEMES
from softlocksorcerer.settings import (
    FULL_SCREEN,
    SHEET,
    THEME,
    crash_log_path,
    settings_path,
)

_SIZE = (1280, 720)


def _options(arguments: list[str]) -> argparse.Namespace:
    """Return the options in ``arguments``: ``--seed N``."""
    parser = argparse.ArgumentParser(prog="softlocksorcerer", description=words.TITLE)
    parser.add_argument("--seed", type=int, default=None, help="how the loading bar lurches")
    return parser.parse_args(arguments)


def apply(window: FlowWindow, settings: Settings, key: str) -> None:
    """Show the change to the setting ``key`` in ``window``."""
    if key == THEME:
        window.set_colours(THEMES[str(settings[THEME])])
    elif key == FULL_SCREEN:
        window.set_full_screen(bool(settings[FULL_SCREEN]))


def main(arguments: list[str] | None = None) -> int:
    """Open the window and run until the Sorcerer sees you out; return the exit status."""
    chosen = _options(sys.argv[1:] if arguments is None else arguments)
    windows: list[FlowWindow] = []

    def changed(key: str) -> None:
        for window in windows:
            apply(window, settings, key)

    settings, why = store.keep(settings_path(), SHEET, changed)
    seed = chosen.seed if chosen.seed is not None else random.randrange(2**31)  # noqa: S311 - a loading bar's look, not a secret  # nosec B311

    def make() -> FlowWindow:
        log = FaultLog(crash_log_path())
        flow = screens.flow(settings, seed, note=why, faulted=log)
        windows.append(FlowWindow(words.TITLE, flow, THEMES[str(settings[THEME])], _SIZE))
        return windows[-1]

    return run(words.TITLE, make, full_screen=bool(settings[FULL_SCREEN]))
