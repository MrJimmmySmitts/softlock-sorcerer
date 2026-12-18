"""Tests for how the game is put together: no toolkit in its core, and its versions."""

from __future__ import annotations

import ast
import tomllib
import unittest
from pathlib import Path

import softlocksorcerer

ROOT = Path(__file__).resolve().parent.parent
PACKAGE = ROOT / "src" / "softlocksorcerer"
TOOLKITS = ("PySide6", "flet", "menukit.qt", "sketchkit.qt", "sketchkit.flet")


def imports(path: Path) -> set[str]:
    found = set()
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.ImportFrom) and node.module:
            found.add(node.module)
        elif isinstance(node, ast.Import):
            found.update(alias.name for alias in node.names)
    return found


def project() -> dict[str, object]:
    with (ROOT / "pyproject.toml").open("rb") as stream:
        return dict(tomllib.load(stream)["project"])


class LayoutTests(unittest.TestCase):
    def test_only_the_desktop_uses_a_toolkit(self) -> None:
        for path in sorted(PACKAGE.rglob("*.py")):
            part = path.relative_to(PACKAGE).parts[0]
            for name in imports(path):
                if name.startswith(TOOLKITS):
                    self.assertEqual(part, "desktop", f"{path.name} imports {name}")

    def test_it_stands_alone(self) -> None:
        for path in sorted(PACKAGE.rglob("*.py")):
            names = imports(path)
            self.assertFalse(any(name.startswith(("numbergoup", "plop")) for name in names))

    def test_the_versions_agree(self) -> None:
        self.assertEqual(project()["version"], softlocksorcerer.__version__)

    def test_the_libraries_are_pinned_to_one_kits_tag(self) -> None:
        lines = (ROOT / "requirements" / "libs.txt").read_text(encoding="utf-8").splitlines()
        pins = [line for line in lines if "alloworld-kits@" in line]
        tags = {line.split("@")[2].split("#")[0] for line in pins}
        self.assertEqual(len(tags), 1, tags)
        declared = {str(item).split("[")[0].split(">")[0] for item in project()["dependencies"]}  # type: ignore[attr-defined]
        pinned = {line.split(" @")[0].split("[")[0] for line in pins}
        self.assertEqual(declared, pinned)


if __name__ == "__main__":
    unittest.main()
