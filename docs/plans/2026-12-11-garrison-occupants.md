# Garrison occupants and house capacity Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use `running-a-plan` to implement this plan. Run every
> task to the end in one go; the Execution protocol below is the complete list of stops. Steps use
> checkbox (`- [x]`) syntax for tracking. Do NOT use superpowers:executing-plans or
> superpowers:subagent-driven-development — both are banned (global rules §9, §10).

**Goal:** Infantry inside any structure fight and see with their own range and sight plus 10 %, houses hold
twice the soldiers, and no production button hides behind a structure's Unload or Repair button.

**Architecture:** A new building layer, `scripts/lib/garrison-occupants.js` (settings
`config/garrison-occupants.json`), that every build writing a structure applies: the hold's
`use_building_target_scan_radius` off, and on-load modifiers (sight ×1.1, weapon range ×1.1 on each infantry
hardpoint) in `hold_ext.on_loading_modifiers`, the stock way a structure modifies its occupants; houses' soldier
slots (`hold_ext.num_slots`) doubled. `build-garrison-repair.js` applies it to what it writes; a new
`scripts/build-garrison-occupants.js` writes the other structures and checks all. The vehicles layout keeps cells
5 (Unload) and 7 (the garrison repair toggle) free on a building infantry can enter.

**Tech Stack:** Node RGD builds (`scripts/lib/rgd-edit.js`), SCAR runtime cases, `scripts/manage.py`.

## Owner's decisions (2026-12-11)

Asked after the owner's smart retreat scene, in which a sniper in a house reached far less than on the ground:

1. Every occupant of a structure targets and sees with its own range and sight, and every occupant gets 10 %
   more of both inside (the height); not only snipers.
2. Every structure infantry can enter by command: houses (converted ones included), HQs, bunkers, the US machine
   gun nest, the British slit trench; not vehicles.
3. Houses hold twice the soldiers (`num_slots`); the number of squads (`num_squad_slots`) stays.
4. The HQ's production buttons the Unload button hides (the US CCKW truck, the Panzer Elite Flak Opel Blitz, both
   at cell 5) move to free cells.

## Measured before (2026-12-11)

- 333 stock entity blueprints have a hold: 260 under `ebps/environment` (houses; the sight of 252 is 50 m), the
  HQs (12 soldiers, 4 squads), bunkers and the US machine gun nest (6), the British slit trench (7; its scan flag
  already off), crewed emplacements (no load command) and vehicles. All but the trenches and two houses read
  `use_building_target_scan_radius = true`.
- The stock data modifies occupants through `hold_ext.on_loading_modifiers` (a sight ×10, health regeneration);
  it gives `range_weapon_modifier` a hardpoint (`hardpoint_01`) and never an empty target. Infantry weapons stand
  on `hardpoint_01` (105 soldier blueprints) and `hardpoint_05` (7); slot items (picked-up weapons) on hardpoint
  index 1.
- `probe_converted_house_panel` (runs `20261211T090001Z`, `090131Z`, `090258Z`, `090424Z`): a converted house of
  every army shows Unload at 5 and the Repair toggle at 7, both free; on the US HQ (`ui_garrison_repair`
  `20261210T164535Z`) Unload hides the CCKW truck at 5.

## Execution protocol

Run every task to the end without stopping. Checkpoint: the owner's demo of the three changes at the end (a
prepared scene), after which the main demo goes on. Everything else is a ruling, recorded in the Run record.

### Task 1: The cases, red

- [x] `tests/runtime/cases/garrison_occupants.scar`: a five-star US sniper: on the ground a target just beyond
  its range is not fired at; in a house the same distance is fired at and one beyond 110 % is not; in a house it
  sees a target just beyond its ground sight; a house of 6 soldiers takes two 6-man squads. Red on the current
  build.

### Task 2: The layer and its builds

- [x] `config/garrison-occupants.json`, `scripts/lib/garrison-occupants.js` (apply, strip, rule),
  `build-garrison-repair.js` applying it, `scripts/build-garrison-occupants.js` (`--write`, `--check`); every
  build and headless check green.

### Task 3: The Unload and Repair cells

- [x] `scripts/lib/blitzkrieg-vehicles.js`: on a building infantry can enter, cells 5 and 7 are taken; rebuild;
  the US HQ's CCKW and the Panzer Elite HQ's Flak Opel Blitz on free cells.

### Task 4: Green, regressions, docs, commit, demo scene

- [x] Deploy; `garrison_occupants` green; regressions (`garrison_repair*`, `ui_garrison_repair`,
  `base_reinforcement_hold`, `held_heavy_machine_guns`, `sniper_spotter`, `blitzkrieg_vehicles` US and Panzer
  Elite, 10 starts); docs (`docs/garrison-occupants.md`, `changes.md`, `roadmap.md`); a manual scene for the
  owner; commit.

## Run record

Rulings and results, in the order made.

1. Case red on the stock build (`garrison_occupants`, run `20261211T091100Z`): sight 70 m inside (A), no fire at
   104 m from the house (B), one 6-man squad of two in a house of 6 (C).
2. First build (scan flag off, on-load modifiers on the structure, house soldier slots doubled), run
   `20261211T091927Z`: the capacity green, sight still 70 m inside. Ruling: on-load modifiers act on the holding
   entity, not on its occupants; the height became an always-on squad ability (`hedgefire_garrison_height`), by the
   stock precedent `commonwealth_bren_capture_enable`. Sight green from `20261211T093840Z`.
3. Ruling: the squad layer's scope is every squad that can be held and has squad abilities. Twelve stock squads have
   none (docs/garrison-occupants.md, Limits) and stay without it rather than gaining an extension; the weapon shops'
   62 stand-ins are no soldiers and stay out.
4. The range checks misled for a day: a kill was taken for the sniper's shot, while the base's machine gun nest killed
   what stood near the start; targets stood where the house has no window, or at the map's edge. For a while the scan
   flag was put back to stock on that evidence. Settled on 2026-12-16 by the engine's code (0x1025C850, 0x1025CCF0)
   and by asking whether the sniper himself attacks (`probe_garrison_flag`, run `20261216T080009Z`). Ruling: the flag
   off, as first planned. A "115 m" ground range of a sniper never in a house, noted on the way, was the same
   artefact: he shoots at 98 m and not at 105 m, with and without the height.
5. `garrison_occupants` red against the stock house (`20261216T081149Z`), green on the mod (`20261216T081414Z`).
6. The owner's look (2026-12-16): the three changes accepted, the headquarters' capacity asked for too and doubled
   (`hq_capacity`, red and green for three armies). Ruling: every structure of unit type `hq`, the campaign's
   included; bunkers, gun nests and trenches stay.
