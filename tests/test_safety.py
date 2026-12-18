"""Tests for the safety net: the real game never faults, and a crash goes back to the title."""

from __future__ import annotations

import math
import random
import unittest

from menukit.faults import Fault
from menukit.flow import MOST_SCREENS, Flow
from menukit.menu import Menu
from menukit.screen import Move, Push, Screen
from sketchkit.sketch import XY

from softlocksorcerer import screens, words
from softlocksorcerer.settings import SHEET

KEYS = ("Up", "Down", "Left", "Right", "Enter", "Space", "Escape", "Tab", "W", "A", "S",
        "D", "Backspace", "F13", "Q", "Z")  # fmt: skip


class Notes:
    """Takes any drawing call, and keeps the words."""

    def __init__(self) -> None:
        from softlocksorcerer.palette import MIDNIGHT

        self.colours = MIDNIGHT
        self.words: list[str] = []

    def text(self, x: float, y: float, words: str, **_: object) -> None:
        self.words.append(words)

    def points(self, units: float) -> float:
        return units

    def __getattr__(self, name: str) -> object:
        return lambda *args, **kwargs: None


class Breaks(Screen):
    def key(self, name: str) -> Move | None:
        raise ValueError("the Sorcerer's code, broken for real")


class RecoveryTests(unittest.TestCase):
    def test_a_real_crash_is_logged_and_goes_back_to_the_title(self) -> None:
        heard: list[Fault] = []
        flow = screens.flow(SHEET.defaults(), 1, faulted=heard.append)
        flow.apply(Push(Breaks()))
        flow.key("A")
        self.assertEqual([fault.kind for fault in heard], ["ValueError"])
        notes = Notes()
        flow.draw(notes)  # type: ignore[arg-type]
        self.assertIn(words.BROKEN, notes.words)
        flow.key("Enter")  # Back to the title
        self.assertEqual(len(flow.stack), 1)
        self.assertIsInstance(flow.screen, Menu)
        self.assertEqual(flow.screen.title, words.TITLE)  # type: ignore[attr-defined]

    def test_or_quits(self) -> None:
        flow = screens.flow(SHEET.defaults(), 1)
        flow.apply(Push(Breaks()))
        flow.key("A")
        flow.key("Down")
        flow.key("Enter")
        self.assertEqual(flow.status, 0)


class FuzzTests(unittest.TestCase):
    def test_nothing_a_player_does_crashes_the_game_for_real(self) -> None:
        for seed in range(200):
            heard: list[Fault] = []
            settings = SHEET.defaults()
            flow: Flow = screens.flow(settings, seed, faulted=heard.append)
            chance = random.Random(seed)
            for _ in range(500):
                roll = chance.random()
                if roll < 0.45:
                    for _ in range(chance.choice((1, 1, 1, 50))):  # now and then, a flood
                        flow.key(chance.choice(KEYS))
                elif roll < 0.6:
                    at = XY(chance.uniform(-300, 1900), chance.uniform(-300, 1200))
                    flow.press(at) if chance.random() < 0.5 else flow.point(at)
                elif roll < 0.85:
                    flow.tick(chance.choice((0.016, 0.25, 3.0, -1.0, math.nan, math.inf)))
                elif roll < 0.95:
                    flow.draw(Notes())  # type: ignore[arg-type]
                else:
                    flow.press(XY(math.nan, -math.inf))
                if flow.finished:
                    break
            with self.subTest(seed=seed):
                self.assertEqual([fault.summary for fault in heard], [])
                self.assertTrue(flow.status in (None, 0))
                self.assertLessEqual(len(flow.stack), MOST_SCREENS)


if __name__ == "__main__":
    unittest.main()
