"""Names vulture thinks unused, each checked by hand: what calls them, it can't see.

Rewrite with ``python -m vulture src --min-confidence 60 --make-whitelist``, only after
checking.
"""

_.subtitle  # unused attribute (src\softlocksorcerer\overdrive.py): menukit's OptionsScreen draws it
