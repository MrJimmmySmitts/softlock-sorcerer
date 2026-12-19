# Softlock Sorcerer

A "game" that does not like you. Free, for Windows and Linux: download it from the
[latest release](https://github.com/MrJimmmySmitts/softlock-sorcerer/releases/latest)
(unpack it anywhere and run `SoftlockSorcerer`). The design:
[docs/design.md](docs/design.md).

Early days: the front door only. A black loading screen that takes its time, then the
title screen, where Play and Quit show you out and Settings opens the settings (theme,
full screen, music and sound volumes), kept between runs. Somewhere in those settings,
something gives way, if you're rough enough with it.

## Play

With Python 3.11+: `python -m pip install -r requirements/app.txt -e .`, then
`python -m softlocksorcerer` (`--seed N` for the same lurching loading bar each time).

| | Keys | Mouse |
| --- | --- | --- |
| Move between buttons | Up and Down, W and S, Tab | Point |
| Press | Enter or Space | Click |
| Change a setting | Left and Right, A and D (Enter steps on) | Click the value's left or right half |
| Back, or leave | Esc | |

The settings are kept in `settings.json`, and any real crash in `crashes.log` beside it: `%APPDATA%\SoftlockSorcerer` on Windows,
`~/.local/share/softlock-sorcerer` on Linux.

## Work on it

The tasks are in `Taskfile.yml` ([taskfile.dev](https://taskfile.dev)): `task --list`.

| When | Task |
| --- | --- |
| Once | `task setup` (the game editable, the libraries at their tag, the tools) |
| Changing a library too | `task setup:kits` (alloworld-kits beside this repository, editable) |
| While working | `task fix`, `task test -- -k name`, `task preview` (throwaway settings) |
| Before every commit | `task check` |
| Builds | `task build:desktop` |
| A release | Bump the version (`pyproject.toml` and `softlocksorcerer.__version__`), commit, tag `vX.Y.Z` and push the tag: the Release workflow builds Windows and Linux into a draft release to check and publish |

### Layout of the `softlocksorcerer` package

| Module | What's in it |
| --- | --- |
| `screens` | The loading screen, the title, the settings screen, and the flow through them (menukit's; no toolkit, like everything but `desktop/`) |
| `settings` | What the player can change (settingskit's sheet), and where it's kept |
| `overdrive` | The first break, and the settings screen it happens on (spoilers: see docs/design.md) |
| `palette` | Midnight (AlloWorld's Midnight and Gold) and Daylight |
| `words` | Every word the Sorcerer says |
| `desktop/` | The Qt window: menukit's, with the settings applied as they change |

The libraries are from
[alloworld-kits](https://github.com/MrJimmmySmitts/alloworld-kits): `menukit` (the
screens and their window), `settingskit` (the settings) and `glitchkit` (the breaks:
numbers that overflow, a meter for button spam) are new with this game, on `sketchkit`
and `savekit`. They're pinned by tag in `requirements/libs.txt`, by range in
`pyproject.toml`.

## Licence

Proprietary: AlloWorld, all rights reserved. See [LICENSE](LICENSE).
