"""Tests for the screens: the loading screen, the title's ways out, and the settings."""

from __future__ import annotations

import unittest

from menukit.flow import Flow
from menukit.loading import Loading
from menukit.menu import Menu
from menukit.options import OptionsScreen
from menukit.screen import Quit

from softlocksorcerer import screens, words
from softlocksorcerer.overdrive import Volumes
from softlocksorcerer.settings import MUSIC, SHEET


def through_loading(flow: Flow) -> None:
    for _ in range(int(screens.LOADING_SECONDS * 10) + 1):
        flow.tick(0.1)


class LoadingTests(unittest.TestCase):
    def test_it_is_black_and_asks_you_to_leave(self) -> None:
        loading = screens.loading(1)
        self.assertEqual(loading.backdrop, "#000000")
        self.assertEqual([line.words for line in loading.lines], [words.LOADING, words.LEAVE])
        self.assertEqual(loading.seconds, screens.LOADING_SECONDS)
        self.assertGreater(loading.lines[0].size, loading.lines[1].size)  # prominent

    def test_a_note_goes_quietly_under_it(self) -> None:
        loading = screens.loading(1, "The settings were damaged.")
        self.assertEqual(loading.lines[-1].words, "The settings were damaged.")


class FlowTests(unittest.TestCase):
    def test_it_loads_for_a_while_then_shows_the_title(self) -> None:
        flow = screens.flow(SHEET.defaults(), 3)
        self.assertIsInstance(flow.screen, Loading)
        for _ in range(int((screens.LOADING_SECONDS - 0.5) * 10)):
            flow.tick(0.1)
        flow.key("Enter")  # no hurrying it
        self.assertIsInstance(flow.screen, Loading)
        for _ in range(10):
            flow.tick(0.1)
        self.assertIsInstance(flow.screen, Menu)
        self.assertEqual(len(flow.stack), 1)

    def test_play_and_quit_show_you_out(self) -> None:
        menu = screens.title(Volumes(SHEET.defaults()))
        labels = [item.label for item in menu.items]
        self.assertEqual(labels, [words.PLAY, words.SETTINGS, words.QUIT])
        self.assertEqual((menu.items[0].act(), menu.items[2].act()), (Quit(), Quit()))
        self.assertEqual(menu.key("Escape"), Quit())
        self.assertEqual(menu.subtitle, "")

    def test_quitting_from_the_title_finishes_the_flow(self) -> None:
        flow = screens.flow(SHEET.defaults(), 3)
        through_loading(flow)
        flow.key("Enter")  # Play
        self.assertEqual((flow.finished, flow.status), (True, 0))

    def test_settings_opens_the_settings_and_back_returns(self) -> None:
        settings = SHEET.defaults()
        flow = screens.flow(settings, 3)
        through_loading(flow)
        flow.key("Down")
        flow.key("Enter")  # Settings
        self.assertIsInstance(flow.screen, OptionsScreen)
        self.assertFalse(flow.finished)
        for _ in range(2):
            flow.key("Down")
        flow.key("Right")
        self.assertEqual(settings[MUSIC], 80)
        flow.key("Escape")
        self.assertIsInstance(flow.screen, Menu)


if __name__ == "__main__":
    unittest.main()
