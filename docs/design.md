# Softlock Sorcerer: design

A "game" that does not like you. The Softlock Sorcerer would rather you left, and the
game is getting past him: every obvious way in shows you out, and the real one is
hidden where no one looks.

## The front door (0.1)

1. **Loading.** Black, edge to edge. "Game Loading", large, and under it, quieter,
   "The Softlock Sorcerer kindly asks you to leave...". A bar that stalls and lurches
   (menukit's `fitful` pace) for 4.5 seconds, though there's nothing to load. Keys and
   clicks don't hurry it.
2. **The title.** "Softlock Sorcerer" and three buttons: Play, Settings, Quit. Play
   and Quit close the game, and so does Esc; Settings opens the settings.
3. **The settings.** Theme (Midnight, Daylight), Full screen, Music, Sound effects.
   Changes apply at once and are written at once. Back (or Esc) returns to the title.

## The safety net (0.2)

Breaking the game is how it's played, so its breaks are staged, and its real code must
never break. menukit's `Flow` guards every call into a screen: a real failure (one
nobody planned) is written to `crashes.log` beside the settings, with its traceback, and
the screen is replaced by "Even the Sorcerer didn't plan for that.", whose only ways on
are back to the title (afresh) or Quit. A real crash is never progress. Too many at
once, and the game closes cleanly (status 70) rather than loop. Errors Qt and threads
would only print go the same way.

The flow also keeps what reaches the screens sane, so nothing a player does to the keys,
the mouse or the window can truly overload it: steps of time 0 to 0.25 seconds, at most
24 keys and clicks between ticks (the rest counted, for a spam set piece to read), and
points off in infinity ignored. `tests/test_safety.py` throws 200 random storms of keys,
clicks, floods, odd times and impossible points at the real game, and expects no fault.

## The first break: the way in (spoilers)

The real game is found in the settings (`overdrive.py`). The volumes stop at 0 and
100 %, but hammer the key against a limit at 8 presses a second or more (glitchkit's
`SpamMeter`, over the last second) and the volume breaks through, to -10 % or 110 %,
and "...That wasn't supposed to happen." For 0.6 s after, that volume ignores its keys,
so the spam that broke it doesn't carry it on. Past its limits a volume is an 8-bit
number (glitchkit's `INT8`): stepped on past 120 % the music wraps round to -126 %
("It went all the way round."). Brought back between 0 and 100 % it's mended ("Better.").
At a limit the Sorcerer says so under the title ("That's as loud as it goes.").

Sound effects below zero and music above 100 %, in the Midnight theme and full screen:
the moment all four are true, "Congratulations, you found the real game" opens, with a
Play button that, for now, shows you out. Escape goes back to the settings.

Broken volumes last only while the game is open; `settings.json` only ever holds 0 to
100 %. Holding a key down doesn't break through: only pressing it, fast, does.

## Next

- **The real game**, behind that Play button.
- Music and sound effects (soundkit), at the settings' volumes.
- The phone: a Flet back end for menukit (`menukit/flet/`), then the game's `mobile/`.
