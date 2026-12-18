"""Tests for the settings: what's offered, where they're kept, and a damaged file."""

from __future__ import annotations

import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from settingskit import store

from softlocksorcerer.palette import THEMES
from softlocksorcerer.settings import FULL_SCREEN, MUSIC, SHEET, SOUNDS, THEME, settings_path


class SettingsTests(unittest.TestCase):
    def test_the_defaults(self) -> None:
        self.assertEqual(
            SHEET.defaults().values,
            {THEME: "Midnight", FULL_SCREEN: False, MUSIC: 70, SOUNDS: 80},
        )

    def test_every_theme_has_a_palette(self) -> None:
        self.assertEqual(SHEET.option(THEME).choices, tuple(THEMES))  # type: ignore[attr-defined]

    def test_they_are_kept_in_the_games_own_folder(self) -> None:
        with mock.patch.dict(os.environ, {"SOFTLOCK_HOME": "/somewhere"}):
            self.assertEqual(settings_path(), Path("/somewhere") / store.NAME)

    def test_a_hostile_file_starts_afresh(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / store.NAME
            values = {THEME: "Neon"}
            path.write_text(json.dumps({"sheet": SHEET.name, "version": 1, "values": values}))
            settings, why = store.load(path, SHEET)
        self.assertEqual(settings.values, SHEET.defaults().values)
        self.assertIn("damaged", why)


if __name__ == "__main__":
    unittest.main()
