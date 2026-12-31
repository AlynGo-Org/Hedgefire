"""Hedgefire's command card layout: mod/Hedgefire/Data/game/taskbar.lua, the stock file with one change of Blitzkrieg's and the
unit pages of the Operations modes.

The stock card shows a squad's build menu in cell 5 (a second and a third menu in 6). Blitzkrieg moved it to 6 (and 7) and gave cell 5 to
Hold Position, which every one of its infantry squads has; on the stock card that order covered the menu, so that Blitzkrieg's
copied squads could build nothing (seen 2026-12-22: the Combat Engineers, the Royal Engineer Sappers' first menu). The squad's own
hold fire toggle, whose cell the menu takes, moves from 6 to 7, as there. A third menu, which only Hedgefire's Pioneers have
(their guns and emplacements, 2026-12-23), stands in cell 10: their demolitions, which the layout holds there, cover it on the card's
second page alone. Cell 3 is Attack Ground's once a squad has a flamethrower. docs/blitzkrieg-remaining.md, group 2; the orders'
cells: config/command-cards.json.

A building's card has unit pages of the engine (binding squad_production_menu_button, spawner_ext.squad_table_submenu_01 to 11), which only
the Operations module's card of the stock game shows: the Stonewall headquarters sells through them (docs/stonewall.md; config/stonewall.json:
menus, pages, cells). Its first page shows a button for each menu alone, the pages after the units' own; a menu's page holds nine units, the
stock Back button in cell 9 and, in cells 11 and 12, the buttons of the page before and the page after. A building without such pages shows
none of it.

A squad's card has four buttons more, beside its picture (scripts/build-taskbar-screens.js): the paths on which a Stonewall unit's points are
spent, squad upgrades of the group hero_panel. The normal and garrisoned cards use the same group.
A squad without such an upgrade shows none.

  python scripts/build-command-card.py --write | --check
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from rgt_icons import archive_file
from places import GAME, KIT, SOURCE

TARGET = SOURCE / 'Hedgefire/Data/game/taskbar.lua'
ARCHIVE = GAME / 'WW2/Archives/WW2Data.sga'
SQUAD_COMMANDS = b'squad_commands = '
ENTITY_COMMANDS = b'entity_commands ='
CHANGES = (
    (b'uilist = { command_buttons[5], command_buttons[6], command_buttons[6] },',
     b'uilist = { command_buttons[6], command_buttons[7], command_buttons[10] },'),
    (b'{ bind = "command_toggle_camouflage", ui = command_buttons[6],',
     b'{ bind = "command_toggle_camouflage", ui = command_buttons[7],'),
)
STONEWALL = json.loads((KIT / 'config/stonewall.json').read_text(encoding='utf-8'))
PAGES = [page['id'] for page in STONEWALL['pages']]  # table n + 1 of the building
BEFORE, AFTER = 11, 12
REINFORCE = b'-- squad reinforce button and progress bar'
PROMOTIONS = b'''-- the paths a Stonewall unit's points are spent on (Hedgefire: docs/stonewall.md)
			{
				bind = "production_repeat",
				name = "promotions",
				target = "squad",
				type = "sq_upgrade",
				group = "hero_panel",
				binder	= { type = "context_list", uilist = { "promotion_button_01", "promotion_button_02", "promotion_button_03", "promotion_button_04" } },
				content =
				{
					{ bind = "production_button",
					  disabled_texture = { file = "", art = "icon_disabled" },
					  tt = tt_help_box },
				},
			},

			'''
BACK = b'''			bind = "menu_cancel", ui = command_buttons_row3[1], hk = "escape",
			texture = { file = "commands/icon_command_back", art = "icon" },
			disabled_texture = { file = "commands/icon_command_back", art = "icon_disabled" },
			hover_texture = { file = "commands/icon_command_back_hover", art = "icon_hover" },
			tt = tooltip_desc("$40881", "$40882"),
'''


def page_button(name: str, cell: int, page: int, table: int | None = None) -> bytes:
    """The button of a page of units, with the picture and the words of the building's table `table` (the page's own by default)."""
    return (f'{{ bind = "squad_production_menu_button", name = "{name}", ui = command_buttons[{cell}],\n'
            f'\t\tdisabled_texture = {{ file = "", art = "icon_disabled" }},\n'
            f'\t\tsubmenu = "build_submenu_squads_{page:02d}", menu_index = {table or page}, tt = tt_help_box }},\n').encode()


def page_commands() -> bytes:
    """What the card shows while a page is open."""
    cells = b''.join(b'\t\t\tcommand_buttons[%d],\n' % cell for cell in STONEWALL['cells'])
    out = b''
    for menu in STONEWALL['menus']:
        for place, page in enumerate(menu['pages']):
            number = PAGES.index(page) + 1
            out += (b'squad_page_%02d_commands =\n{\n\t{\n\t\tbind = "production_repeat",\n\t\ttarget = "entity",\n\t\ttype = "squad",\n'
                    b'\t\tgroup = "command_panel",\n\t\tmenu_index = %d,\n\t\tuilist =\n\t\t{\n%s\t\t},\n\t\tcontent =\n\t\t{\n'
                    b'\t\t\t{ bind = "production_button",\n\t\t\t\thover_texture = { file = "", art = "icon_hover" },\n'
                    b'\t\t\t\tdisabled_texture = { file = "", art = "icon_disabled" },\n\t\t\t\ttt = tt_help_box },\n\t\t},\n\t},\n'
                    b'\t{\n%s\t},\n' % (number, number, cells, BACK))
            for step, cell, word in ((-1, BEFORE, 'before'), (1, AFTER, 'after')):
                if 0 <= place + step < len(menu['pages']):
                    out += b'\t' + page_button(f'entity_squad_page_{number:02d}_{word}', cell, number + step)
            out += b'}\n\n'
    return out


def page_buttons() -> bytes:
    """The buttons of the building's first page: one for each menu, which opens its first page."""
    return b"\t-- the menus of units of the Stonewall headquarters (Hedgefire: docs/stonewall.md)\n" + b''.join(
        b'\t' + page_button(f'entity_squad_production_menu_button_{place:02d}', menu['cell'], PAGES.index(menu['pages'][0]) + 1, len(PAGES) + place)
        for place, menu in enumerate(STONEWALL['menus'], 1)) + b'\n'


def page_tables(indent: bytes) -> bytes:
    return b''.join(b'%sbuild_submenu_squads_%02d = squad_page_%02d_commands,\n' % (indent, n, n) for n in range(1, len(PAGES) + 1))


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
    end = b'\r\n' if b'\r\n' in stock else b'\n'
    crlf = lambda text: text.replace(b'\n', end)
    # Both command lists can reinforce. Keep the same upgrade binding next to each one.
    held = head.index(end + b'squad_hold_commands =')
    inside = crlf(PROMOTIONS.replace(b'\n\t\t\t', b'\n\t'))
    head = head[:held] + once(head[held:], REINFORCE, inside + REINFORCE, 'held squad reinforcement')
    data = head + once(squads, REINFORCE, crlf(PROMOTIONS) + REINFORCE, 'squad reinforcement')
    veterans = b'function make_veterancy_menu_commands(target_)'
    data = once(data, veterans, crlf(page_commands()) + veterans, 'the veterans\' menu')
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
