"""Softlock Sorcerer's screens, and the :class:`~menukit.flow.Flow` through them (no toolkit).

The game opens on a black loading screen that takes its time (:data:`LOADING_SECONDS`,
however little there is to load), then the title screen. Play and Quit show the player
out; Settings opens the settings, where one day the way into the game will hide
(``extra`` buttons on it).
"""

from __future__ import annotations

from menukit.flow import Flow
from menukit.loading import Line, Loading, fitful
from menukit.menu import Item, Menu
from menukit.options import OptionsScreen
from menukit.screen import Back, Push, Quit
from settingskit.sheet import Settings

from softlocksorcerer import words

LOADING_SECONDS = 4.5
"""How long the loading screen takes, for nothing."""
LEAVE_COLOUR = "#B3AC9F"
"""The Sorcerer's request, a little quieter than the heading."""
NOTE_COLOUR = "#6B665C"


def loading(seed: int, note: str = "") -> Loading:
    """Return the loading screen: black, its words, and a bar that lurches as ``seed`` has it.

    ``note`` is a quiet line under them (why the settings started afresh, say). Once it's
    done it goes back to what's underneath.
    """
    lines: tuple[Line, ...] = (
        Line(words.LOADING, 110, "#FFFFFF", bold=True),
        Line(words.LEAVE, 40, LEAVE_COLOUR),
    )
    if note:
        lines += (Line(note, 24, NOTE_COLOUR),)
    return Loading(lines, LOADING_SECONDS, Back, pace=fitful(seed))


def title(settings: Settings) -> Menu:
    """Return the title screen: Play and Quit show you out, Settings opens ``settings``.

    Escape leaves too.
    """
    return Menu(
        words.TITLE,
        (
            Item(words.PLAY, Quit),
            Item(words.SETTINGS, lambda: Push(settings_screen(settings))),
            Item(words.QUIT, Quit),
        ),
        leave=Quit(),
    )


def settings_screen(settings: Settings) -> OptionsScreen:
    """Return the settings screen over ``settings`` (Back goes back)."""
    return OptionsScreen(words.SETTINGS, settings, back_label=words.BACK)


def flow(settings: Settings, seed: int, *, note: str = "") -> Flow:
    """Return the game's flow: the loading screen over the title, which it goes back to."""
    made = Flow(title(settings))
    made.apply(Push(loading(seed, note)))
    return made
