# Weapon range and sight

Requested on 2026-11-07 (snipers, machine guns, infantry launchers) and 2026-11-22 (tank, tank
destroyer and anti-tank guns). Base: original Tales of Valor 2.602 attributes.
Targets and multipliers live in `config/range-sight.json`; this page explains scope.

| Group | Range | Sight | Applied to |
| --- | --- | --- | --- |
| Snipers | x2 | x2 | 6 sniper rifles; 8 sniper entities |
| Machine guns | x1.5 | x1.5 (team crews only) | 57 machine-gun weapons; 5 crew entities |
| Infantry anti-tank launchers | x1.5 | x1.5 | 10 launchers; 11 slot items, 2 campaign entities |
| Tank and tank destroyer guns (`tank_gun`) | x2 | unchanged | 34 main guns |
| Anti-tank guns (`anti_tank_gun`) | x1.5 | unchanged | 16 guns |

## How range is scaled

Each weapon's `weapon_bag.range.max` and the four distance bands in
`weapon_bag.range.mid` (`short`, `medium`, `long`, `distant`) are multiplied.
Scaling the bands keeps each weapon's accuracy, damage and cooldown profile at
the same relative distance. `range.min` is unchanged.

Examples: US sniper rifle 50 -> 100, MG42 45 -> 67.5, .30 cal 40 -> 60,
Bazooka / Panzerschreck / PIAT 35 -> 52.5, Sherman / Tiger / Panzer IV 40 -> 80,
Panther 47.5 -> 95, 57mm / Pak 38 60 -> 90, 88mm Flak 36 100 -> 150.

## Tank, tank destroyer and anti-tank guns

User decisions of 2026-11-22: tank and tank destroyer guns x2, anti-tank guns x1.5, and no sight
change for either.

- **Tank and tank destroyer guns (x2):** the main gun of every tank, light tanks included
  (Sherman, Pershing, Cromwell, Churchill and its AVRE petard 35 -> 70, Stuart,
  Tetrarch, Hotchkiss, Panzer IV and the Panzer Elite's short 75mm 30 -> 60, Panther, Tiger,
  King Tiger 45 -> 90, Firefly 55 -> 110), the guns their upgrades fit (Sherman 76mm,
  Pershing HVAP, Hotchkiss 50mm, Panzer Elite APCR rounds), the Villers-Bocage Tiger's
  ammunition variants (60 -> 120 and 40 -> 80), and the tank destroyers and assault guns
  (M10, M18 Hellcat, Jagdpanther 45 -> 90; StuG IV, Hetzer 40 -> 80; StuH 42 45 -> 90).
- **Anti-tank guns (x1.5):** every weapon the stock data files under `anti_tank_gun`: the US 57mm
  (also the British 6-pounder's weapon), the British 17-pounder 64 -> 96, the Pak 38, the
  88mm Flak 36 with its campaign variants (100 -> 150; Carpiquet 85 -> 127.5), and the
  self-propelled Marder III and Geschutzwagen (60 -> 90) and Panzer Elite AT halftrack
  (45 -> 67.5), with their special rounds.
- **Sight unchanged.** A gun fires, without an order, at what any squad of its player sees, so a
  long shot needs a spotter: snipers (70 to 80 m) or machine-gun teams (52.5 m); on its own a tank
  sees 35 m and an anti-tank gun 45 m. Measured in game by `cannon_range` (see Runtime acceptance).
  The Blitzkrieg team also lengthened cannon range (Sherman 60, Tiger 65) and cut tank sight
  (35 -> 20), but gave tanks and tank destroyers extended sight against enemy vehicles, 70 to 90 m
  (`blitzkrieg-architecture.md`, pattern 9). Offered that extension after the first build, the user
  kept sight unchanged (2026-11-22).
- **Shared weapons.** The Panther gun also arms the Pantherturm map defense, the Sherman gun the
  M4 Crocodile, and the US 57mm weapon the British 6-pounder; all of them change with it.
- **Excluded:** armored cars (M8, both Staghounds, Sdkfz 234 with its 50mm upgrade, Sdkfz 222)
  and flak vehicles and guns (Ostwind, Wirbelwind, Flakvierling, Bofors), by the user's choice;
  canister rounds (Stuart and Staghound, which share one weapon, and La Fiere), short-range
  anti-infantry rounds; smoke launchers; damage-over-time helper weapons; the Henschel aircraft
  gun; and `kwk36_88mm_tiger_gun_spg_ace` (already 180, used by no unit).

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

- **Tank and anti-tank guns:** the harness case `cannon_range`, once per army (commands in its
  header). Each changed gun must hit an unarmed truck beyond its stock range and inside its new one,
  with no order; the army's armored car (range unchanged) must stay silent at the same distance in
  the same lane; every gun must keep its stock sight. The US Sherman's shot is spotted by a sniper
  alone, before the map is revealed. All passed on 2026-11-22, 52 checks, no failure:

  | Army | Run | Hits (stock -> new range: distance) | Silent control |
  | --- | --- | --- | --- |
  | US | `20261121T232731Z` | Sherman 40 -> 80: 60 m, spotted by the sniper only; M10 45 -> 90: 67 m; 57mm 60 -> 90: 73 m | M8 at 60 m |
  | Wehrmacht | `20261121T232849Z` | Panzer IV and StuG IV 40 -> 80: 60 m; Pak 38 60 -> 90: 77.5 m; 88mm Flak 36 100 -> 150: 124 m | Sdkfz 234 at 60 m |
  | Panzer Elite | `20261121T233016Z` | Marder III 60 -> 90: 71 m; Jagdpanther 45 -> 90: 67 m | Sdkfz 222 at 67 m |
  | British | `20261121T233122Z` | Firefly 55 -> 110: 71 m; 17 Pounder 64 -> 96: 80 m; Churchill 40 -> 80: 60 m | Staghound at 60 m |

  The same case run before the change could not tell a short range from a blocked line of fire
  (run `20261121T225421Z`): on `2p_argentan_crossroads` hedges block many lanes, which the case now
  works around (`docs/runtime-testing.md`, Writing a case). The silent controls stand in for the
  stock behaviour: the same lane and distance, a gun of the same stock range. Start-up check with
  these overrides deployed: 20 starts, no crash (run `20261121T233338Z-boots`).
- **Snipers, machine guns and launchers:** data checks only. In Skirmish, compare a sniper, an HMG
  team and a Bazooka/Panzerschreck squad against their previous range circles and fog-of-war
  reveal. Confirm the launcher sight bonus appears when the upgrade is bought and survives
  reinforcement.
- **Campaign:** start fresh missions; existing saves are not evidence.
- **LAN:** identical files on every peer.
