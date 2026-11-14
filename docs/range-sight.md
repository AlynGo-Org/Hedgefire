# Weapon range and sight

Requested on 2026-11-07. Base: original Tales of Valor 2.602 attributes.
Targets and multipliers live in `config/range-sight.json`; this page explains scope.

| Group | Range | Sight | Applied to |
| --- | --- | --- | --- |
| Snipers | x2 | x2 | 6 sniper rifles; 8 sniper entities |
| Machine guns | x1.5 | x1.5 (team crews only) | 57 machine-gun weapons; 5 crew entities |
| Infantry anti-tank launchers | x1.5 | x1.5 | 10 launchers; 11 slot items, 2 campaign entities |

## How range is scaled

Each weapon's `weapon_bag.range.max` and the four distance bands in
`weapon_bag.range.mid` (`short`, `medium`, `long`, `distant`) are multiplied.
Scaling the bands keeps each weapon's accuracy, damage and cooldown profile at
the same relative distance. `range.min` is unchanged.

Examples: US sniper rifle 50 -> 100, MG42 45 -> 67.5, .30 cal 40 -> 60,
Bazooka / Panzerschreck / PIAT 35 -> 52.5.

## How sight is scaled

- **Snipers:** `sight_ext.sight_package.outer_radius` on the sniper entities
  (US 35 -> 70, Wehrmacht 40 -> 80, British commando 35 -> 70).
- **Machine-gun teams:** the same field on the dedicated crew entities
  (35 -> 52.5). These crews are used only by machine-gun squads. Vehicle and
  emplacement sight is unchanged.
- **Anti-tank launchers:** carriers are ordinary infantry, so their entity sight
  is not edited. Instead each launcher's slot item applies a
  `sight_radius_modifier` (x1.5, `apply_to_entity`) on pickup, the same mechanism
  the vanilla `villers_bocage_commander_slot_item` uses for its sight bonus. A
  squad sees as far as its best-sighted member, so a squad carrying a launcher
  sees 1.5x farther. Two La Fiere campaign Baker soldiers carry a fixed recoilless
  rifle without a slot item; their entity sight is scaled directly.

## Deliberate exclusions

- **Automatic rifles:** the three M1918 BAR weapons. They are rifles, not machine guns.
- **Placeholder weapons:** `mg42_mgnest_dummy*` (damage 1) on bunkers and British
  AT, mortar and Bofors emplacements. Changing them could alter how those
  emplacements acquire targets. `cw_vickers_hmg_dummy` does real damage (7) and
  is the British MG nest's weapon, so it is included.
- **Scripted campaign MGs:** `mg42_hmg_sp_m01`, `_attackplayer`, `_autotarget` and
  `mgnest_50cal_sp`, which already have range 400 for mission scripts, and the
  crew entity used only by them.
- **Aircraft** strafing guns and the vehicle-mounted Eselschreck.
- **Panzerfaust** and other one-shot launcher abilities: abilities define their
  own range, and the user chose shoulder launchers only.
- The British Recon marksman rifle (an ability weapon) and the unused PE sniper
  rifle are not sniper units.

Elite Mortar Section escorts carry a BAR and Thompson SMG, so this change does
not affect that squad.

## Commands

From `_Modding`:

```powershell
python .\scripts\manage.py snapshot
node .\scripts\set-range-sight.js --write
node .\scripts\set-range-sight.js --check
node .\scripts\set-sniper-population.js --check
python .\scripts\manage.py deploy
python .\scripts\manage.py check
```

Sniper entities carry both the population and the sight edit. Both are float
patches composed by `scripts/lib/rgd-edit.js` (`plannedFloatEdits`), so either
script builds and verifies the complete file. Float patches keep every native byte
except the edited floats and the CRC. Slot items are rebuilt structurally with
the native header and chunk metadata retained. `--check` asserts that each source
file decodes to vanilla plus exactly the planned edits; a corrupted file was
used to confirm that it fails. Evidence: `reports/range-sight-verification.json`.

## Runtime acceptance

These are data checks only.

- **Skirmish:** compare a sniper, an HMG team and a Bazooka/Panzerschreck squad
  against their previous range circles and fog-of-war reveal. Confirm the launcher
  sight bonus appears when the upgrade is bought and survives reinforcement.
- **Campaign:** start fresh missions; existing saves are not evidence.
- **LAN:** identical files on every peer.
