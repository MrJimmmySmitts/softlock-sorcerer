"""Softlock Sorcerer's colours: AlloWorld's Midnight and Gold, and a daylight theme.

The :class:`~sketchkit.palette.Palette` they fill in is sketchkit's; the screens use only
the theme's colours. Midnight is the site's own (``styles.css`` in AlloWorldSite).
"""

from __future__ import annotations

from sketchkit.palette import Palette

MIDNIGHT = Palette(
    name="Midnight",
    bg="#05070D",
    surface="#0B101B",
    raised="#111827",
    field="#080C14",
    track="#282621",
    border="#34322C",
    shadow="#000000",
    text="#EEE8DD",
    muted="#B3AC9F",
    faint="#6B665C",
    hover="#2F2B22",
    primary="#E9B949",
    primary_hover="#F5B83D",
    on_primary="#05070D",
    primary_soft="#2F2B22",
    green="#34D399",
    amber="#F5B83D",
    purple="#A78BFA",
    red="#F87171",
)
DAYLIGHT = Palette(
    name="Daylight",
    bg="#F4EFE6",
    surface="#FFFDF8",
    raised="#FFFFFF",
    field="#FAF6EE",
    track="#E6DECF",
    border="#D9CFBD",
    shadow="#D4CABA",
    text="#1A1712",
    muted="#5E574B",
    faint="#A39A8A",
    hover="#F3E7C9",
    primary="#9A6B0B",
    primary_hover="#7C5508",
    on_primary="#FFFFFF",
    primary_soft="#F6E8C6",
    green="#047857",
    amber="#B45309",
    purple="#6D28D9",
    red="#DC2626",
)
THEMES = {palette.name: palette for palette in (MIDNIGHT, DAYLIGHT)}
"""The themes by name, as the Theme setting holds them."""
