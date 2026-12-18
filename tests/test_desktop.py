"""Tests for the desktop window: it opens on loading, applies settings, and quits."""

from __future__ import annotations

import json
import os
import sys
import tempfile
import unittest
from unittest import mock

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")  # no windows pop up

from menukit.loading import Loading
from menukit.qt.window import FlowWindow
from PySide6.QtWidgets import QApplication

from softlocksorcerer.desktop import main as desktop
from softlocksorcerer.palette import DAYLIGHT, MIDNIGHT
from softlocksorcerer.settings import (
    FULL_SCREEN,
    MUSIC,
    SHEET,
    THEME,
    crash_log_path,
    settings_path,
)


class DesktopTests(unittest.TestCase):
    def setUp(self) -> None:
        QApplication.instance() or QApplication([])
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        patch = mock.patch.dict(os.environ, {"SOFTLOCK_HOME": folder.name})
        patch.start()
        self.addCleanup(patch.stop)

    def run_window(self, arguments: list[str], play: object = None) -> tuple[int, FlowWindow]:
        opened: list[FlowWindow] = []

        def exec_(qt: QApplication) -> int:
            windows = [w for w in qt.topLevelWidgets() if isinstance(w, FlowWindow)]
            shown = [window for window in windows if window.isVisible()]
            self.assertEqual(len(shown), 1)  # the one just opened, not an earlier test's
            window = shown[0]
            opened.append(window)
            if callable(play):
                play(window)
            return 0

        with mock.patch.object(QApplication, "exec", exec_):
            status = desktop.main(arguments)
        for window in opened:
            window.close()
            window.deleteLater()
        return status, opened[0]

    def test_it_opens_on_the_loading_screen_in_midnight(self) -> None:
        status, window = self.run_window(["--seed", "4"])
        self.assertEqual(status, 0)
        self.assertIsInstance(window.view.flow.screen, Loading)
        self.assertIs(window.view.colours, MIDNIGHT)
        self.assertEqual(window.windowTitle(), "Softlock Sorcerer")

    def test_a_changed_setting_is_shown_and_written(self) -> None:
        def play(window: FlowWindow) -> None:
            for _ in range(40):  # through the loading, a quarter second at a time
                window.view.step(0.25)
            window.view.flow.key("Down")
            window.view.flow.key("Enter")  # Settings
            window.view.flow.key("Right")  # Theme: Daylight
            self.assertIs(window.view.colours, DAYLIGHT)
            window.view.flow.key("Down")
            window.view.flow.key("Enter")  # Full screen: on
            self.assertTrue(window.isFullScreen())
            window.view.flow.key("Enter")  # and off
            self.assertFalse(window.isFullScreen())
            window.view.flow.key("Down")
            window.view.flow.key("Left")  # Music: 60%

        self.run_window(["--seed", "4"], play)
        written = settings_path().read_text(encoding="utf-8")
        self.assertIn('"Daylight"', written)
        self.assertIn(f'"{MUSIC}": 60', written)

    def test_full_screen_is_kept_for_next_time(self) -> None:
        settings = SHEET.defaults()
        settings.set(FULL_SCREEN, True)
        settings_path().parent.mkdir(parents=True, exist_ok=True)
        settings_path().write_text(json.dumps(settings.to_dict()))
        _, window = self.run_window([])
        self.assertTrue(window.isFullScreen())

    def test_a_crash_outside_any_screen_is_logged(self) -> None:
        def play(window: FlowWindow) -> None:
            error = RuntimeError("a slot broke")
            sys.excepthook(type(error), error, None)

        self.run_window(["--seed", "4"], play)
        logged = crash_log_path().read_text(encoding="utf-8")
        self.assertIn("RuntimeError in outside.event: a slot broke", logged)

    def test_apply_ignores_what_the_window_doesnt_show(self) -> None:
        settings = SHEET.defaults()
        window = mock.Mock(spec=FlowWindow)
        desktop.apply(window, settings, MUSIC)
        desktop.apply(window, settings, THEME)
        window.set_colours.assert_called_once_with(MIDNIGHT)
        window.set_full_screen.assert_not_called()


if __name__ == "__main__":
    unittest.main()
