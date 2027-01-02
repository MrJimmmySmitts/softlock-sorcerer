"""Softlock Sorcerer's screens, and the :class:`~menukit.flow.Flow` through them (no toolkit).

The game opens on a black loading screen that takes its time (:data:`LOADING_SECONDS`,
however little there is to load), then the title screen. Play and Quit show the player
out; Settings opens the settings, where the way into the real game hides
(:mod:`softlocksorcerer.overdrive`). A real crash, one nobody planned, is logged and answered with
:func:`_recover`'s screen: never progress, only a way back to the title.
"""

from __future__ import annotations

from collections.abc import Callable

from menukit.faults import Fault
from menukit.flow import Flow
from menukit.loading import Line, Loading, fitful
from menukit.menu import Item, Menu
from menukit.recovery import recovery
from menukit.screen import Back, Push, Quit, Reset, Screen
from settingskit.sheet import Settings

from softlocksorcerer import words
from softlocksorcerer.overdrive import SettingsScreen, Volumes

LOADING_SECONDS = 4.5
"""How long the loading screen takes, for nothing."""
_LEAVE_COLOUR = "#B3AC9F"
"""The Sorcerer's request, a little quieter than the heading."""
_NOTE_COLOUR = "#6B665C"


def loading(seed: int, note: str = "") -> Loading:
    """Return the loading screen: black, its words, and a bar that lurches as ``seed`` has it.

    ``note`` is a quiet line under them (why the settings started afresh, say). Once it's
    done it goes back to what's underneath.
    """
    lines: tuple[Line, ...] = (
        Line(words.LOADING, 110, "#FFFFFF", bold=True),
        Line(words.LEAVE, 40, _LEAVE_COLOUR),
    )
    if note:
        lines += (Line(note, 24, _NOTE_COLOUR),)
    return Loading(lines, LOADING_SECONDS, Back, pace=fitful(seed))


def title(volumes: Volumes) -> Menu:
    """Return the title screen: Play and Quit show you out, Settings opens the settings.

    Escape leaves too.
    """
    return Menu(
        words.TITLE,
        (
            Item(words.PLAY, Quit),
            Item(words.SETTINGS, lambda: Push(settings_screen(volumes))),
            Item(words.QUIT, Quit),
        ),
        leave=Quit(),
    )


def settings_screen(volumes: Volumes) -> SettingsScreen:
    """Return the settings screen over ``volumes`` (Back goes back)."""
    return SettingsScreen(volumes, real_game)


def real_game() -> Menu:
    """Return the screen for finding the real game: its Play shows you out, for now.

    Escape goes back to the settings.
    """
    return Menu(words.FOUND, (Item(words.PLAY, Quit),), leave=Back())


def _recover(volumes: Volumes) -> Callable[[Fault], Screen]:
    """Return what makes the screen shown after a real crash: back to the title, or quit.

    A real crash is never progress: the way back is the title, afresh (every screen
    cleared away), and the crash is in the log.
    """

    def screen(fault: Fault) -> Screen:
        items = (
            Item(words.TO_TITLE, lambda: Reset(title(volumes))),
            Item(words.QUIT, Quit),
        )
        return recovery(fault, title=words.BROKEN, items=items)

    return screen


def flow(
    settings: Settings,
    seed: int,
    *,
    note: str = "",
    faulted: Callable[[Fault], None] = lambda _fault: None,
) -> Flow:
    """Return the game's flow: the loading screen over the title, which it goes back to.

    Every real crash goes to ``faulted`` (the crash log), and :func:`_recover`'s screen
    takes the broken one's place. Broken volumes last as long as the flow (and a crash's
    way back to the title keeps them).
    """
    volumes = Volumes(settings)
    made = Flow(title(volumes), faulted=faulted, recover=_recover(volumes))
    made.apply(Push(loading(seed, note)))
    return made
