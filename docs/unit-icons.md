# Unit icons

No two units a player can make show one icon. Requested by the owner on 2026-12-16, after the demo's Weapons
Support Center showed two machine gun teams and three mortar teams with the stock .30 cal's and 60 mm's icons:
"in the game no two groups' icons may be alike; if two mortar or machine gun teams carry different weapons, their
icons have to differ too, in the theme of these icons, and check the other armies".

Status: **built 2026-12-16**, every army; the buttons [looked at in game](#verification).

## What an icon is

`squad_ui_ext.icon_name` names a squad's icon, and the game derives three textures from it under
`Data/art/ui/ingame/`:

| Where it shows | Texture | Size |
| --- | --- | --- |
| The button that makes the squad | `units/<icon>.rgt` (a vehicle's: `vehicles/<icon>.rgt`) | 64 x 64 |
| The panel of the selected squad (soldiers) | `portraits/<icon>_portrait.rgt` | 104 x 72 |
| Over the squad in the world, and in the list of squads | `symbols/<icon>_symbol.rgt` | 36 x 36 |

A missing one shows magenta or nothing.

A structure's `ui_ext.icon_name` gives its portrait the same way: `buildings/<icon>` gives `portraits/<icon>_portrait`,
`tmp/buildings/<icon>` `tmp/portraits/<icon>_portrait`. The structures copied from Blitzkrieg (the emplacements, nests, mines and
retreat points: 24 icons) came without theirs and showed BAD UI once selected, from 2026-12-17 to 24.
`scripts/copy-blitzkrieg-art.py` brings a portrait with every building's icon now and stops where there is none; the case
`structure_portraits` selects each of them.

## Units that had another's icon

Found by reading every squad a building or an ability of the four armies makes in skirmish (286 icons).

| Army | Unit | Had the icon of | Now |
| --- | --- | --- | --- |
| US | .50 cal M2HB machine gun team | .30 cal team | drawn: the gunner behind the heavy gun, `.50` in the badge |
| US | 81 mm M1 mortar team | 60 mm team | drawn: the larger tube and bipod, `81` in the badge |
| US | Elite Mortar Section | 60 mm team in the world and the panel (its button was its own) | drawn: a star in the badge, all three textures |
| US | CCKW truck | half-track | the truck's own |
| British | Churchill Mk VI | Mk IV | its own |
| British | Churchill Mk IV, both forms | Mk VI | the stock Churchill's |
| Wehrmacht | Panzer IV Ausf. F2 | stock Panzer IV | its own |
| Panzer Elite | Panther Ausf. G | Ausf. D | its own |

The vehicles came that way from Blitzkrieg, which carries an icon for each but names another.
The 32 icons still shown by more than one squad each belong to one unit made in more ways than one (a second
building, a doctrine's own, a reinforcement, by air): `same_unit` in the config lists them by name.

## Icons the stock game lacks

The US Command Squad names `units\unit_allied_officer`, the Panzer Elite mortar bunker and the Panther
turret two building icons that no stock archive holds, so the game shows its pink BAD UI square (owner's
report, 2026-12-16). Blitzkrieg holds them, in the stock style; `config/blitzkrieg-copies.json` (`art.textures`)
copies them with the officer's portrait and world symbol. `scripts/check-blitzkrieg-references.js` now fails on
any name of that kind instead of listing it.

The engine finds a unit's sign in the world and in the selection by its icon's name, whatever folder the icon lies in. The Panzer Elite's Jagdtiger and
Wirbelwind show an ability's and an upgrade's icon, for which the copying brought no sign: an empty shield in the selection until 2026-12-26 (found by
`stonewall_voices`, run `20261226T171934Z`, which selects every unit). Both now have Blitzkrieg's.

## Files

- `config/unit-icons.json`: `drawn` (the three icons Hedgefire draws), `squads` (the icon a squad shows instead of
  its own) and `same_unit`.
- `design/hedgefire/unit-icons/`: the Codex masters and their prompts.
- `scripts/export-unit-icons.py`: the three textures of each drawn icon, on the templates of its family's stock
  ones. The man comes from the master; the white badge from the stock symbol, with the calibre written into it as
  Blitzkrieg writes 120 into the Granatwerfer's. It replaced `export-elite-mortar-icon.py`.
- `scripts/lib/unit-icons.js`: sets the icons while a build writes the squad
  (`scripts/lib/blitzkrieg-source.js`, `build-veterancy.js`, `build-blitzkrieg-vehicles.js`).
- `scripts/check-unit-icons.js`: the check below.

To give a unit an icon of its own: a master in the design folder, its line in `drawn` and in `squads`, the
export, and the builds that write the squad.

## Verification

- `node scripts/check-unit-icons.js`: fails when two squads of one army show one icon and are not listed as one
  unit, when a listed pair no longer shares one, when a squad of the config shows another icon, when a drawn
  texture is missing, or when a unit an army can make has no sign (`symbols/<icon>_symbol`) in the mod or the stock
  archives. With the M2HB team's squad as it was before, it fails naming the .30 cal team and the M2HB team; before
  the two signs came it named the Jagdtiger and the Wirbelwind.
- `local\tools\art-venv\Scripts\python.exe scripts\export-unit-icons.py --check`: every texture is the export of its
  master, byte for byte, and decodes to the same pixels.
- In game, 2026-12-16: the Weapons Support Center's six teams show six different buttons (a capture of the
  `blitzkrieg_weapons` scene).
