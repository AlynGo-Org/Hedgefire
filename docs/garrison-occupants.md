# Garrison occupants and house capacity

Infantry inside a structure fight and see with their own range and sight, 10 % more of both for the height, and
houses and headquarters hold twice the soldiers. Requested by the owner on 2026-12-11 after the smart retreat scene, where a sniper in
a house reached far less than on the ground. Plan: plans/2026-12-11-garrison-occupants.md.

Status: **built and verified in game on 2026-12-16** ([Verification](#verification)); the owner looked at
it in the [manual scene](#manual-scene) the same day and asked for the headquarters' capacity too, built then.

## Decisions (owner, 2026-12-11; 5: 2026-12-16)

1. Every occupant of a structure targets and sees with its own range and sight, and gets 10 % more of both inside;
   not only snipers.
2. Every structure infantry can enter by command: houses (converted ones included), HQs, bunkers, the US machine
   gun nest, the British slit trench. Not vehicles.
3. Houses hold twice the soldiers; the number of squads stays.
4. A production button that the structure's Unload button hides moves to a free cell.
5. The headquarters hold twice the soldiers too.

## The stock behaviour (measured 2026-12-11 and 2026-12-16)

- **A structure looks for its occupants' targets itself.** Every few ticks the hold searches a circle around the
  structure (`WW2Mod.dll` 0x1025CCF0) and hands what it finds to the soldiers inside. The circle's radius is the one
  thing `hold_ext.use_building_target_scan_radius` decides (0x1025C850): on, the structure's own sight (a house's
  50 m); off, the farthest range of a weapon inside (0x1025C790); either way plus the structure's half extent. Every
  stock structure but the British slit trench and two houses has it on.
- So a five-star US sniper (range 100 m, sight 70 m: [veterancy.md](veterancy.md)) in a stock house shot at once at an
  enemy 45 m away and never at 70 m or beyond, with the map revealed; on the ground he shot at once to 95 m
  (`probe_garrison_flag`, run `20261216T080009Z`).
- A hold's `on_loading_modifiers` act on the structure, not on its occupants: a sight ×1.1 there left the sniper's
  70 m (`garrison_occupants`, run `20261211T091927Z`). Every stock use fits (the British gun nests' regeneration).
- An occupant shoots only out of windows that face his target (`hold_ext.angle_of_fire`, 120). The house
  `plaster_2x1_01` as a script sets it down has none on its east side.
- A house's capacity is `hold_ext.num_slots` (soldiers, the panel's "Capacity 0/6") and `num_squad_slots` (squads).
- While a squad is inside a structure, its panel shows the stock taskbar's Unload button at cell 5, which hides a
  production button there: on the US HQ the CCKW truck, on the Panzer Elite HQ the Flak Opel Blitz, both placed at
  5 by Blitzkrieg's vehicles ([blitzkrieg-vehicles.md](blitzkrieg-vehicles.md); `ui_garrison_repair`
  `20261210T164535Z`). A converted house of every army shows Unload at 5 and the garrison repair toggle at 7, both
  free (`probe_converted_house_panel`, runs `20261211T090001Z` to `090424Z`). The longer lists of 2026-12-24 keep both free on the first page: the house
  fills 1, 2, 3, 4 and 6, on the second page 7 too, and turns its page at 8 ([officers-and-retreat-points.md](officers-and-retreat-points.md#as-built-2026-12-24)).

## As built (2026-12-16)

- **The structure layer** (`scripts/lib/garrison-occupants.js`, settings `config/garrison-occupants.json`): the scan
  flag off on every stock structure infantry enter by command (297: 251 houses, the HQs, bunkers, the US machine gun
  nest, the British slit trench), and `num_slots` doubled on the houses and on the 35 headquarters
  (unit type `hq`: the US, Wehrmacht and Panzer Elite HQs, 12 to 24 soldiers, and the campaign's buildings that
  serve as one). The squads (4 in an HQ) stay. The British HQ is a truck, which takes nobody.
- **The height**: `abilities/hedgefire_garrison_height.rgd`, a hidden squad ability, always on, enabled in a hold, its
  usage requirement garrisoned, as the stock `commonwealth_bren_capture_enable` and the garrison repair crews
  ([garrison-repair.md](garrison-repair.md)). Every soldier of the squad gets sight ×1.1 and weapon range ×1.1 on
  `hardpoint_01` to `hardpoint_05` while the squad is inside. It is the last squad layer: 257 squads that can be held
  and have squad abilities carry it, Blitzkrieg's copies and Hedgefire's own included.
- **The writers.** Every build that writes a structure or a squad applies the layers;
  `scripts/build-garrison-occupants.js` writes the ability, the 26 structures and 5 squads no other build writes, and
  its `--check` verifies all of them. It runs after the squad writers and the vehicles.
- **The Unload cell.** The vehicles layout (`scripts/lib/blitzkrieg-vehicles.js`) holds the structure's unload cell
  (`unload_cell`, 5) on a building infantry enter: the US HQ's CCKW truck moved to 8 and its ammunition truck to 10,
  the Panzer Elite HQ's Flak Opel Blitz to 8.

## Verification

`garrison_occupants`, US against the Wehrmacht, all 33 checks passed (run `20261216T081414Z`):

| Five-star sniper | On the ground | In a house |
| --- | --- | --- |
| Sight | 70 m | 77 m (and 70 m again outside) |
| Shoots within 10 s at | 95 m, not at 105 m | 70, 95 and 108 m, not at 116 m |

With the standing bonus, a rifleman sees 55 m outdoors and 60.5 m inside a house. A passenger has neither the 20 m standing bonus
nor a structure's 10 percent bonus. The half-track itself keeps its 35 m sight. On disembarking and coming to rest the rifleman again
sees 55 m. Run `20261229T170643Z` measured the whole sequence and the sniper's 70 / 77 / 70 m in 39 passing checks.

Riflemen beside him still shoot at an enemy 30 m away while one stands 80 m away. A house of 6 takes two 6-man squads. Against the stock house put back
into the deployed mod the same case fails at 70, 95 and 108 m and on the capacity (run `20261216T081149Z`).

Run again at the end with the regressions, all without a failure (2026-12-16): `garrison_occupants`
(`20261216T091451Z`), `garrison_repair`, `garrison_repair_armies` (Wehrmacht, Panzer Elite, British),
`garrison_repair_house`, `ui_garrison_repair` (`20261216T084120Z`, looked at: on the US HQ with Engineers inside Unload
at 5, Repair at 7, the CCKW truck at 8, its ammunition truck at 10; "Capacity 3/12" on the converted house),
`base_reinforcement_hold` (every army), `base_reinforcement_hq` (US, Panzer Elite), `held_heavy_machine_guns` (US,
Wehrmacht), `sniper_spotter`, `smart_retreat`, `squad_weapons_capacity` (Wehrmacht), `squad_weapons_drop` (US),
`blitzkrieg_vehicles` (US, Panzer Elite) and 20 starts of the game.

The headquarters: `hq_capacity` saw two 6-man squads of four enter the HQ of each army before the change (runs
`20261216T100838Z`, `101059Z`, `101256Z`) and all four after it, 24 soldiers, "Capacity 24/24" on the panel (US
`20261216T101712Z`, Wehrmacht `101901Z`, Panzer Elite `102050Z`).

## Limits

- Twelve stock squads that can be held have no squad abilities and stay without the height: the medics, the British
  mortar sections, the 25-pounder and Bofors crews and three campaign machine gun crews.
- The weapon range is measured on the sniper only; the other weapons carry the same modifier.
- Measured in Skirmish; the campaign's structures and squads carry the same layers, not tested there.

## Manual scene

`tests/runtime/play/garrison_occupants.scar` (US): a five-star sniper beside a house with enemy squads 75 m and
105 m out (the far one shown by a rifle squad of the player's), a house of 6 soldiers with two 6-man rifle squads,
and Engineers beside the HQ.

```text
python scripts/run-runtime-test.py --play garrison_occupants --race allies --enemy-race axis --game-option SLOC=1
```
