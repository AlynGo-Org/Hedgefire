"""Hedgefire's command card layout: workspace/Hedgefire/Data/game/taskbar.lua, the stock file with one change of Blitzkrieg's and the
unit pages of the Operations modes.

The stock card shows a squad's build menu in cell 5 (a second and a third menu in 6). Blitzkrieg moved it to 6 (and 7) and gave cell 5 to
Hold Position, which every one of its infantry squads has; on the stock card that order covered the menu, so that Blitzkrieg's
copied squads could build nothing (seen 2026-12-22: the Combat Engineers, the Royal Engineer Sappers' first menu). The squad's own
hold fire toggle, whose cell the menu takes, moves from 6 to 7, as there. A third menu, which only Hedgefire's Pioneers have
(their guns and emplacements, 2026-12-23), stands in cell 10: their demolitions, which the layout holds there, cover it on the card's
second page alone. Cell 3 is Attack Ground's once a squad has a flamethrower. docs/blitzkrieg-remaining.md, group 2; the orders'
cells: config/command-cards.json.

A building's card has the eleven unit pages of the engine (binding squad_production_menu_button, spawner_ext.squad_table_submenu_01 to 11),
which only the Operations module's card of the stock game shows: the Stonewall headquarters sells through them (docs/stonewall.md). A page
holds eleven units, where the stock one had eight, for its Back button stands in cell 9 alone. A building without such a page shows none.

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
ENTITY_COMMANDS = b'entity_commands ='
CHANGES = (
    (b'uilist = { command_buttons[5], command_buttons[6], command_buttons[6] },',
     b'uilist = { command_buttons[6], command_buttons[7], command_buttons[10] },'),
    (b'{ bind = "command_toggle_camouflage", ui = command_buttons[6],',
     b'{ bind = "command_toggle_camouflage", ui = command_buttons[7],'),
)
PAGES = range(1, 12)
PAGE_CELLS = (1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 12)
BACK = b'''			bind = "menu_cancel", ui = command_buttons_row3[1], hk = "escape",
			texture = { file = "commands/icon_command_back", art = "icon" },
			disabled_texture = { file = "commands/icon_command_back", art = "icon_disabled" },
			hover_texture = { file = "commands/icon_command_back_hover", art = "icon_hover" },
			tt = tooltip_desc("$40881", "$40882"),
'''


def page_function() -> bytes:
    cells = b''.join(b'\t\t\t\tcommand_buttons[%d],\n' % cell for cell in PAGE_CELLS)
    return (b'function make_squad_menu_commands(target_, menu_index_)\n\n\treturn\n\t{\n\t\t{\n\t\t\tbind = "production_repeat",\n'
            b'\t\t\ttarget = target_,\n\t\t\ttype = "squad",\n\t\t\tgroup = "command_panel",\n\t\t\tmenu_index = menu_index_,\n\t\t\tuilist =\n\t\t\t{\n'
            + cells + b'\t\t\t},\n\t\t\tcontent =\n\t\t\t{\n\t\t\t\t{ bind = "production_button",\n'
            b'\t\t\t\t\thover_texture = { file = "", art = "icon_hover" },\n\t\t\t\t\tdisabled_texture = { file = "", art = "icon_disabled" },\n'
            b'\t\t\t\t\ttt = tt_help_box },\n\t\t\t},\n\t\t},\n\n\t\t{\n' + BACK + b'\t\t}\n\n\t}\n\nend\n\n')


def page_buttons() -> bytes:
    return b'\t-- the unit pages of the Operations modes (Hedgefire: docs/stonewall.md)\n' + b''.join(
        b'\t{ bind = "squad_production_menu_button", name = "entity_squad_production_menu_button_%02d",\n'
        b'\t\tdisabled_texture = { file = "", art = "icon_disabled" }, ui = command_buttons[%d],\n'
        b'\t\tsubmenu = "build_submenu_squads_%02d", menu_index = %d, tt = tt_help_box },\n' % (n, n, n, n) for n in PAGES) + b'\n'


def page_tables(indent: bytes) -> bytes:
    return b''.join(b'%sbuild_submenu_squads_%02d = make_squad_menu_commands("entity", %d),\n' % (indent, n, n) for n in PAGES)


def once(data: bytes, old: bytes, new: bytes, what: str) -> bytes:
    if data.count(old) != 1:
        raise SystemExit(f'taskbar.lua: {what} stands {data.count(old)} times, not once')
    return data.replace(old, new)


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
    data = head + squads
    end = b'\r\n' if b'\r\n' in data else b'\n'
    crlf = lambda text: text.replace(b'\n', end)
    veterans = b'function make_veterancy_menu_commands(target_)'
    data = once(data, veterans, crlf(page_function()) + veterans, 'the veterans\' menu')
    # The buttons: in the building's card, before its build menu.
    cards = data.index(end + ENTITY_COMMANDS)
    menu = data.index(b'-- build menu', cards)
    menu = data.rindex(end, 0, menu) + len(end)
    data = data[:menu] + crlf(page_buttons()) + data[menu:]
    # The pages: beside the veterans' page of every panel that shows a building's card.
    own = b'build_veteran_squads = make_veterancy_menu_commands("entity"),' + end
    count, at = 0, 0
    while (at := data.find(own, at)) >= 0:
        line = data.rindex(end, 0, at) + len(end)
        block = crlf(page_tables(data[line:at]))
        at += len(own)
        data = data[:at] + block + data[at:]
        at += len(block)
        count += 1
    if not count:
        raise SystemExit('taskbar.lua: no panel shows a building\'s card')
    return data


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
    print(f'{{"ok": true, "file": "{TARGET.relative_to(KIT).as_posix()}", "changes": {len(CHANGES)}, "pages": {len(PAGES)}}}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
