"""Tests for the first break: volumes pushed past their limits, and the real game found."""

from __future__ import annotations

import unittest

from glitchkit.numbers import INT8
from menukit.flow import Flow
from menukit.menu import Menu
from menukit.screen import Push, Quit, Stage
from settingskit.sheet import Settings

from softlocksorcerer import screens, words
from softlocksorcerer.overdrive import SPAM_NEED, SettingsScreen, Volumes
from softlocksorcerer.palette import DAYLIGHT, MIDNIGHT
from softlocksorcerer.settings import FULL_SCREEN, MUSIC, SHEET, SOUNDS, THEME

FRAME = 1 / 60


def hammer(volumes: Volumes, key: str, by: int, presses: int = 20, every: float = 0.05) -> None:
    """Press ``by`` on ``key`` ``presses`` times, ``every`` seconds apart (in frames)."""
    for _ in range(presses):
        volumes.step(key, by)
        for _ in range(round(every / FRAME)):
            volumes.tick(FRAME)


def break_through(volumes: Volumes, key: str, by: int) -> None:
    """Hammer ``key`` until it breaks (a human pace), then stop."""
    for _ in range(100):
        hammer(volumes, key, by, presses=1)
        if key in volumes.broken:
            return
    raise AssertionError(f"{key} never broke")


def to_limits(settings: Settings) -> None:
    settings.set(MUSIC, 100)
    settings.set(SOUNDS, 0)


class VolumeTests(unittest.TestCase):
    def setUp(self) -> None:
        self.settings = SHEET.defaults()
        to_limits(self.settings)
        self.volumes = Volumes(self.settings)

    def test_a_volume_stops_at_its_limit_when_pressed_slowly(self) -> None:
        hammer(self.volumes, MUSIC, 1, presses=30, every=0.5)
        self.assertEqual(self.volumes.value(MUSIC), 100)
        self.assertEqual(self.volumes.said, words.AS_LOUD)
        hammer(self.volumes, SOUNDS, -1, presses=30, every=0.5)
        self.assertEqual(self.volumes.said, words.AS_QUIET)
        self.assertEqual(self.volumes.broken, {})

    def test_hammered_fast_enough_it_breaks_through(self) -> None:
        self.assertLess(1 / 0.05, SPAM_NEED * 3)  # a human pace
        break_through(self.volumes, MUSIC, 1)
        self.assertEqual((self.volumes.value(MUSIC), self.volumes.shown(MUSIC)), (110, "110%"))
        self.assertEqual(self.volumes.said, words.BROKE_THROUGH)
        break_through(self.volumes, SOUNDS, -1)
        self.assertEqual(self.volumes.value(SOUNDS), -10)
        self.assertEqual(self.settings[MUSIC], 100)  # the file never holds the break
        self.assertEqual(self.settings[SOUNDS], 0)

    def test_too_loud_wraps_round(self) -> None:
        break_through(self.volumes, MUSIC, 1)
        self.volumes.step(MUSIC, 1)  # stunned: nothing
        self.assertEqual(self.volumes.value(MUSIC), 110)
        for _ in range(60):
            self.volumes.tick(FRAME)  # the stun wears off
        self.volumes.step(MUSIC, 1)
        self.assertEqual((self.volumes.value(MUSIC), self.volumes.said), (120, words.BEYOND))
        self.volumes.step(MUSIC, 1)
        self.assertEqual(self.volumes.said, words.WRAPPED)
        self.assertLess(self.volumes.value(MUSIC), 0)
        self.assertTrue(INT8.holds(self.volumes.value(MUSIC)))

    def test_brought_back_in_range_it_mends(self) -> None:
        break_through(self.volumes, SOUNDS, -1)
        for _ in range(60):
            self.volumes.tick(FRAME)  # the stun wears off
        self.volumes.step(SOUNDS, 1)
        self.assertEqual(self.volumes.said, words.MENDED)
        self.assertNotIn(SOUNDS, self.volumes.broken)
        self.assertEqual(self.volumes.value(SOUNDS), self.settings[SOUNDS])
        self.assertTrue(0 <= self.volumes.value(SOUNDS) <= 100)

    def test_away_from_a_limit_volumes_step_as_ever(self) -> None:
        self.settings.set(MUSIC, 50)
        hammer(self.volumes, MUSIC, 1, presses=3)
        self.assertEqual(self.settings[MUSIC], 80)

    def test_the_real_game_needs_all_four(self) -> None:
        break_through(self.volumes, MUSIC, 1)
        break_through(self.volumes, SOUNDS, -1)
        self.settings.set(THEME, MIDNIGHT.name)
        self.settings.set(FULL_SCREEN, value=True)
        self.assertTrue(self.volumes.found())
        for key, value in ((THEME, DAYLIGHT.name), (FULL_SCREEN, False)):
            with self.subTest(key=key):
                was = self.settings[key]
                self.settings.set(key, value)
                self.assertFalse(self.volumes.found())
                self.settings.set(key, was)
        hammer(self.volumes, SOUNDS, 1, presses=20)  # mended
        self.assertFalse(self.volumes.found())


class RevealTests(unittest.TestCase):
    def test_the_whole_way_through_the_real_game(self) -> None:
        settings = SHEET.defaults()
        flow: Flow = screens.flow(settings, 5)
        for _ in range(40):
            flow.tick(0.25)  # through the loading
        flow.key("Down")
        flow.key("Enter")  # Settings
        screen = flow.screen
        self.assertIsInstance(screen, SettingsScreen)
        assert isinstance(screen, SettingsScreen)
        rows = screen.keys

        def go(key: str, name: str, presses: int, every: float = 0.05) -> None:
            while rows[screen.focus] != key:
                flow.key("Down")
            for _ in range(presses):
                flow.key(name)
                for _ in range(round(every / FRAME)):
                    flow.tick(FRAME)

        go(THEME, "Right", 0)  # Midnight already
        self.assertEqual(settings[THEME], MIDNIGHT.name)
        go(FULL_SCREEN, "Enter", 1)
        go(MUSIC, "Right", 16)  # 70 to 100 %, then hammered through
        self.assertIs(flow.screen, screen)  # sounds still to go
        go(SOUNDS, "Left", 24)  # 80 to 0 %, then hammered through
        self.assertIsInstance(flow.screen, Menu)
        self.assertEqual(flow.screen.title, words.FOUND)  # type: ignore[attr-defined]
        flow.key("Escape")
        self.assertIs(flow.screen, screen)
        flow.key("Up")  # nothing changed: it doesn't open again
        self.assertIs(flow.screen, screen)
        go(SOUNDS, "Right", 0)
        flow.apply(Push(screens.real_game()))
        flow.key("Enter")  # Play
        self.assertEqual(flow.status, Quit().status)

    def test_the_sorcerer_remarks_under_the_title(self) -> None:
        settings = SHEET.defaults()
        settings.set(MUSIC, 100)
        screen = screens.settings_screen(Volumes(settings))
        screen.focus = screen.keys.index(MUSIC)
        screen.key("Right")

        class Notes:
            colours = MIDNIGHT

            def __init__(self) -> None:
                self.said: list[str] = []

            def text(self, x: float, y: float, words: str, **_: object) -> None:
                self.said.append(words)

            def points(self, units: float) -> float:
                return units

            def __getattr__(self, name: str) -> object:
                return lambda *args, **kwargs: None

        notes = Notes()
        screen.draw(notes, Stage())  # type: ignore[arg-type]
        self.assertIn(words.AS_LOUD, notes.said)
        self.assertIn("‹  100%  ›", notes.said)


if __name__ == "__main__":
    unittest.main()
