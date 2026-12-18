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

## Next

- **The way in**: the real start button, hidden in the settings (menukit's
  `OptionsScreen` takes `extra` buttons for it), while Play keeps showing you out.
- Music and sound effects (soundkit), at the settings' volumes.
- The phone: a Flet back end for menukit (`menukit/flet/`), then the game's `mobile/`.
