# Working on Softlock Sorcerer

For anyone, person or coding agent, changing this repository. README.md describes the
game and its layout; docs/design.md, its design. The tasks are in `Taskfile.yml`.

## The project

A standalone game for the desktop (Qt): a "game" that does not like you. Free and
offline-only: no accounts, servers or tracking.

- `src/softlocksorcerer/`: the game. Everything but `desktop/` (Qt) is toolkit-free;
  `tests/test_layout.py` checks it.
- The libraries are alloworld-kits' (`menukit`, `settingskit`, `glitchkit`,
  `sketchkit`, `savekit`), pinned by tag. Code general enough for another game goes
  there, not here: a new kind of screen belongs in menukit, a new kind of setting in
  settingskit, a new kind of break in glitchkit. Don't write what the kits (or a
  well-known library) already do.
- The Sorcerer's words live in `words.py`, the colours in `palette.py`.

## Standards (as alloworld-kits and Number Go Up)

- **One module per concern**, under about 400 lines.
- **A file shows only what something else uses.** The rest starts with `_`, and `task check`
  refuses a public name only its own file needs (`task names`; `python -m auditkit.names --fix`
  puts it right). What only other projects use is listed in `pyproject.toml`, under
  `[tool.auditkit]`; any other reason goes on the name's line: `# public - the page lists it`.
  Words that belong together are a `StrEnum`, and a name several files have is reached through
  its module (`limits.MOST`).
- **Style**: PEP 8 at 99 columns, Google-style docstrings on every public module, class
  and function. Run `task fix`, then `task check` before every commit: lint, types (the
  tests too), dead code (vulture, with a checked allow-list), dependencies, bandit, and
  the tests with coverage (at least 90%).
- **Suppressions say why**: `# noqa: N802 - Qt's name`.
- **Data from outside is hostile until checked**: the settings file is read through
  settingskit's `Sheet.from_dict`, which refuses anything of another shape; test it with
  something hostile.
- **No secrets in the repository**.
- **Tests** for every change, at the level where it can break: the screens and their
  flow, the settings, the desktop window (Qt offscreen).
- **Versions** have three parts, [Full Release].[Major Update].[Minor Update] (`0.12.3`),
  and never a fourth. Full Release stays 0 until the game is finished: 1.0.0 is the
  final version. A feature release (something new to play) bumps the Major Update and
  resets the Minor (`0.12.3` to `0.13.0`); fixes, tuning and small changes bump the Minor
  Update (`0.12.3` to `0.12.4`). Each part goes up to 99. A release bumps `pyproject.toml` and
  `softlocksorcerer.__version__` together; push the tag only when asked.

## The same in every AlloWorld project

A rule, check or fix here that would suit the other projects goes into all of them at once.

- **Known vulnerabilities**: `task cves` whenever a package is added or upgraded, and before a
  release. A finding is fixed by moving the pin to the fixed version, at once.
- **Data from outside is hostile until checked**, and nothing secret is ever in the repository.
- **Git's hooks** (`.githooks/`, turned on by `task setup`): every commit is linted and
  type-checked first, and nothing is pushed straight to `main`. Work goes on a branch and
  reaches `main` by a pull request. Never go round them.

## Heavy runs

Tests, coverage, scene recordings and anything else heavy run through their task, or
`python -m leashkit -- <command>` for what the tasks don't cover: never on their own, never
several side by side. It gives them their turn (a few heavy runs at a time on the whole
computer), 4 processors, 8 GB and 30 minutes, and closes whatever they leave. Exit code 75
means it didn't run (no turn, or little memory free): try later, don't go round it.

## Commits

One sensible commit per piece of work: a short summary line, then what changed and why.
Write the message to a file and use `git commit -F <file>` (on Windows, never a
PowerShell here-string or a pipe). Asking for a commit includes pushing it.
