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

## Next

- **The way in**: the real start button, hidden in the settings (menukit's
  `OptionsScreen` takes `extra` buttons for it), while Play keeps showing you out.
- Music and sound effects (soundkit), at the settings' volumes.
- The phone: a Flet back end for menukit (`menukit/flet/`), then the game's `mobile/`.
