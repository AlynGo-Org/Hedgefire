"""Hedgefire's command card layout: workspace/Hedgefire/Data/game/taskbar.lua, the stock file with one change of Blitzkrieg's.

The stock card shows a squad's build menu in cell 5 (a second and a third menu in 6). Blitzkrieg moved it to 6 (and 7) and gave cell 5 to
Hold Position, which every one of its infantry squads has; on the stock card that order covered the menu, so that Blitzkrieg's
copied squads could build nothing (seen 2026-12-22: the Combat Engineers, the Royal Engineer Sappers' first menu). The squad's own
hold fire toggle, whose cell the menu takes, moves from 6 to 7, as there. A third menu, which only Hedgefire's Pioneers have
(their guns and emplacements, 2026-12-23), stands in cell 10: their demolitions, which the layout holds there, cover it on the card's
second page alone. Cell 3 is Attack Ground's once a squad has a flamethrower. A building's card (entity_commands) stays.
docs/blitzkrieg-remaining.md, group 2; the orders' cells: config/command-cards.json.

  python scripts/build-command-card.py --write | --check
"""
from __future__ import annotations

import sys
from pathlib import Path

from rgt_icons import archive_file

KIT = Path(__file__).resolve().parents[1]
TARGET = KIT / 'workspace/Hedgefire/Data/game/taskbar.lua'
ARCHIVE = KIT.parent / 'WW2/Archives/WW2Data.sga'
SQUAD_COMMANDS = b'squad_commands = '
CHANGES = (
    (b'uilist = { command_buttons[5], command_buttons[6], command_buttons[6] },',
     b'uilist = { command_buttons[6], command_buttons[7], command_buttons[10] },'),
    (b'{ bind = "command_toggle_camouflage", ui = command_buttons[6],',
     b'{ bind = "command_toggle_camouflage", ui = command_buttons[7],'),
)


def build() -> bytes:
    stock = archive_file(ARCHIVE, 'game/taskbar.lua') or archive_file(ARCHIVE, 'data/game/taskbar.lua')
    if stock is None:
        raise SystemExit(f'{ARCHIVE.name}: no game/taskbar.lua')
    start = stock.index(b'\n' + SQUAD_COMMANDS)
    head, squads = stock[:start], stock[start:]
    for old, new in CHANGES:
        if old not in squads:
            raise SystemExit(f'taskbar.lua: squad_commands no longer hold {old.decode()}')
        squads = squads.replace(old, new, 1)
    return head + squads


def main() -> int:
    if sys.argv[1:] not in (['--write'], ['--check']):
        raise SystemExit(__doc__)
    wanted = build()
    if sys.argv[1] == '--write':
        TARGET.parent.mkdir(parents=True, exist_ok=True)
        TARGET.write_bytes(wanted)
    if not TARGET.is_file() or TARGET.read_bytes() != wanted:
        print(f'FAIL {TARGET.relative_to(KIT).as_posix()} differs from the stock file with its changes; run --write')
        return 1
    print(f'{{"ok": true, "file": "{TARGET.relative_to(KIT).as_posix()}", "changes": {len(CHANGES)}}}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
