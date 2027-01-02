"""The first break: volumes pushed past their limits (no toolkit).

Music and sound effects go from 0 to 100 %, and the settings file only ever holds that.
But hammer the key against a limit fast enough (glitchkit's :class:`SpamMeter`, at
:data:`SPAM_NEED` presses a second) and the volume breaks through it. Past its limits a
volume is an 8-bit number (glitchkit's ``INT8``): push the music too high and it wraps
round to quiet, below zero. Brought back between 0 and 100 %, it's mended. Just after
breaking through, a volume ignores its keys for :data:`_STUNNED` seconds, so the spam
that broke it doesn't carry it on round.

The broken volumes last as long as the game is open (:class:`Volumes`). Sound effects
below zero and music above 100 %, in the Midnight theme and full screen, is
:meth:`Volumes.found`: the way to the real game.
"""

from __future__ import annotations

import math
from collections.abc import Callable

from glitchkit.numbers import INT8, Fixed
from glitchkit.spam import SpamMeter
from menukit.options import OptionsScreen
from menukit.screen import Move, Push, Screen, Stage
from settingskit.options import Steps
from settingskit.sheet import Settings
from sketchkit.sketch import Sketch

from softlocksorcerer import words
from softlocksorcerer.palette import MIDNIGHT
from softlocksorcerer.settings import FULL_SCREEN, MUSIC, SOUNDS, THEME

SPAM_NEED = 8.0
"""Presses a second against a volume's limit that break it."""
_STUNNED = 0.6
"""Seconds a volume ignores its keys after breaking through."""
_BREAKABLE = (MUSIC, SOUNDS)
"""The settings that can be pushed past their limits."""


class Volumes:
    """The volumes as far as the player has pushed them, while the game is open.

    Attributes:
        settings: The player's settings (kept 0 to 100 %, whatever happens here).
        broken: The volumes pushed past their limits, by key.
        said: What the Sorcerer last said about it.
        clock: Seconds this has heard pass (the stuns are timed by it).
    """

    def __init__(self, settings: Settings) -> None:
        """Hear the volumes in ``settings``, none of them broken yet."""
        self.settings = settings
        self.broken: dict[str, Fixed] = {}
        self.said = ""
        self.clock = 0.0
        self._stunned: dict[str, float] = {}
        self._meters = {
            (key, way): SpamMeter(need=SPAM_NEED) for key in _BREAKABLE for way in (-1, 1)
        }

    def _option(self, key: str) -> Steps:
        option = self.settings.sheet.option(key)
        assert isinstance(option, Steps)
        return option

    def value(self, key: str) -> int:
        """Return the volume ``key`` as the player has it, broken or not."""
        return self.broken[key].value if key in self.broken else int(self.settings[key])

    def shown(self, key: str) -> str:
        """Return the volume ``key`` in words, such as ``-10%``."""
        return self._option(key).shown(self.value(key))

    def step(self, key: str, by: int) -> None:
        """Step the volume ``key`` back (-1) or on (1): past a limit only once it's broken."""
        option = self._option(key)
        way = 1 if by > 0 else -1
        if self.clock < self._stunned.get(key, 0.0):
            return
        if key in self.broken:
            moved = self.broken[key] + way * option.every
            if option.low <= moved.value <= option.high:
                del self.broken[key]
                self.settings.set(key, moved.value)
                self.said = words.MENDED
            else:
                self.broken[key] = moved
                self.said = words.WRAPPED if moved.overflowed else words.BEYOND
            return
        if int(self.settings[key]) == (option.high if way > 0 else option.low):
            self._meters[key, way].press()
            self.said = words.AS_LOUD if way > 0 else words.AS_QUIET
            return
        self.settings.step(key, way)
        self.said = ""

    def tick(self, seconds: float) -> None:
        """Let ``seconds`` pass; a volume hammered hard enough breaks through its limit."""
        if math.isfinite(seconds) and seconds > 0:
            self.clock += seconds
        for (key, way), meter in self._meters.items():
            if meter.tick(seconds):
                meter.reset()
                option = self._option(key)
                limit = option.high if way > 0 else option.low
                if key not in self.broken and int(self.settings[key]) == limit:
                    self.broken[key] = INT8.of(limit + way * option.every)
                    self.said = words.BROKE_THROUGH
                    self._stunned[key] = self.clock + _STUNNED

    def found(self) -> bool:
        """Return whether the way to the real game is open.

        Sound effects below zero and music above 100 %, in Midnight and full screen.
        """
        return (
            self.settings[THEME] == MIDNIGHT.name
            and bool(self.settings[FULL_SCREEN])
            and self.value(SOUNDS) < 0
            and self.value(MUSIC) > self._option(MUSIC).high
        )


class SettingsScreen(OptionsScreen):
    """The settings screen, where the volumes can be broken, and the real game found.

    The moment :meth:`Volumes.found` comes true, it opens ``reveal``'s screen.
    """

    def __init__(self, volumes: Volumes, reveal: Callable[[], Screen]) -> None:
        """Make the screen over ``volumes``' settings."""
        super().__init__(words.SETTINGS, volumes.settings, back_label=words.BACK)
        self.volumes = volumes
        self.reveal = reveal

    def _opened(self, was: bool) -> Move | None:
        return Push(self.reveal()) if self.volumes.found() and not was else None

    def step(self, key: str, by: int) -> Move | None:
        """Step a setting; the volumes through :class:`Volumes`."""
        was = self.volumes.found()
        if key in _BREAKABLE:
            self.volumes.step(key, by)
        else:
            super().step(key, by)
            self.volumes.said = ""
        return self._opened(was)

    def shown(self, key: str) -> str:
        """Return a setting in words; the volumes as the player has them."""
        return self.volumes.shown(key) if key in _BREAKABLE else super().shown(key)

    def tick(self, seconds: float) -> Move | None:
        """Let the volumes hear time pass (it's how they break)."""
        was = self.volumes.found()
        self.volumes.tick(seconds)
        return self._opened(was)

    def draw(self, sketch: Sketch, stage: Stage) -> None:
        """Draw the settings, with the Sorcerer's remark under the title."""
        self.subtitle = self.volumes.said
        super().draw(sketch, stage)
