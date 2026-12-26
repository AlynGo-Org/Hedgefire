"""The dropdowns of the game's lobby, for the checks that click them (run-runtime-test.py --lobby and --lan --options).

Every place is a fraction of the window's client area, to which the lobby stretches.
"""
from __future__ import annotations

import json

from branding import KIT

LAYOUT = KIT / 'reports' / 'lobby-screens.json'  # each dropdown's widget and the point of its arrow (scripts/build-lobby-screens.js)
# A dropdown's list opens under it: its first item 30 px below the dropdown's middle and the next ones
# 24 px apart, the items' text from 205 px left of the arrow, in a client area of 2560 x 1421 (captures
# of run 20261206T054434Z).
LIST_FIRST, LIST_PITCH, LIST_LEFT, LIST_SIZE = 30, 24, 205, (2560, 1421)


def read_layout() -> dict:
    return json.loads(LAYOUT.read_text(encoding='utf-8'))


def choose_point(arrow: tuple[float, float], item: int) -> tuple[float, float]:
    """Where a dropdown's open list shows its `item` (1 the first), for a click."""
    x, y = arrow
    return (round(x - LIST_LEFT / LIST_SIZE[0], 5), round(y + (LIST_FIRST + LIST_PITCH * (item - 1)) / LIST_SIZE[1], 5))
