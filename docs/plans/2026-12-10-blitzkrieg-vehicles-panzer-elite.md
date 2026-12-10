# Blitzkrieg Vehicles (Panzer Elite) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use `running-a-plan` to implement this plan. Run every
> task to the end in one go; the Execution protocol below is the complete list of stops. Steps use
> checkbox (`- [ ]`) syntax for tracking. Do NOT use superpowers:executing-plans or
> superpowers:subagent-driven-development — both are banned (global rules §9, §10).

**Goal:** Blitzkrieg's Panzer Elite vehicles in Hedgefire's Panzer Elite HQ, Logistik Kompanie, Panzer Artillerie
Kommand and Panzerjäger Kommand, as Blitzkrieg places and gates them (the owner's decisions of 2026-12-09),
self-contained and on the stock scale. The last army of row 5.

**Architecture:** The machinery of the three earlier armies ([US](2026-12-09-blitzkrieg-vehicles-us.md),
[British](2026-12-10-blitzkrieg-vehicles-british.md), [Wehrmacht](2026-12-10-blitzkrieg-vehicles-wehrmacht.md):
the inventory, the shared copier with its two-pass gates, `scripts/build-blitzkrieg-vehicles.js`, the building layer
`scripts/lib/blitzkrieg-vehicles.js` with `added_submenus`, the case `blitzkrieg_vehicles`), with the Panzer Elite's
differences: the Logistik Kompanie is a weapon shop with Blitzkrieg's submenu (the British HQ truck's case), and two
buildings need a second page (the Sturm Armory's case).

**Tech Stack:** RGD data builds in Node (`scripts/lib/rgd-edit.js`), the art copier in Python
(`scripts/copy-blitzkrieg-art.py`), the runtime harness.

**Spec:** [docs/blitzkrieg-vehicles.md](../blitzkrieg-vehicles.md): Decisions (2026-12-07, 2026-12-09), Design
(2026-12-09), the proposed inventory's Panzer Elite rows; the earlier armies' Run records, whose rulings carry over
unless this plan says otherwise.

## Execution protocol

Run every task and every step to the end without stopping. Do not report between tasks and do not ask whether
to continue. There is no checkpoint inside this plan: the owner sees the Panzer Elite vehicles in the manual scenes
at the end of the requests of 2026-12-07.

Everything else is a ruling: decide it with the spec as the authority, record it in the Run record at the end
of this plan, keep going.

## Global constraints

- Read before acting: `AGENTS.md`, `README.md`, [blitzkrieg-vehicles.md](../blitzkrieg-vehicles.md),
  [blitzkrieg-architecture.md](../blitzkrieg-architecture.md) (Copying from Blitzkrieg),
  [weapon-production.md](../weapon-production.md) (the Logistik Kompanie's shop, the team buildings),
  [runtime-testing.md](../runtime-testing.md), the earlier armies' plans.
- Never reference a file under the game's `Blitzkrieg\` folder at run time; `scripts/check-blitzkrieg-references.js`
  must pass.
- Never build, deploy or start a test while a game runs; never write the workspace while a test runs.
- Every chat message to the owner is Persian; every file, comment and commit is English.
- Commits on `main`, staged by name (never Codex's `xvidff.*`); `check-identity.py --tracked --git` prints `clean`;
  `docs/changes.md` in the same commit as the behaviour.
- Every gameplay change passes an in-game case seen failing first.
- The US, British and Wehrmacht stay as they are: their files keep their bytes (the report's sha256), their cases
  pass again.

## Measured (2026-12-10, while writing this plan)

Read from `reference/blitzkrieg` (patch layer first) against the stock data and the mod source; scratch scripts.

- **The buildings.** 39 vehicles: the HQ 2 (Blitzkrieg's recon motorcycle at cell 2, the Opel Blitz with Flak 38 at
  4), the Logistik Kompanie 11 (Blitzkrieg's submenu toggle and its research `upgrade/axis_pe/research/upg_logistikkompanie`
  at cell 9), the Panzer Artillerie Kommand 18 and the Panzerjäger Kommand 8. The Kampfgruppe Kompanie adds none.
- **The Logistik Kompanie** is the Panzer Elite's weapon shop (config/weapon-production.json, pages at cells 5, 7 and 8):
  the shop's pages and the vehicles' submenu must never show together (`shops[].page_mark`, as the British HQ truck's).
- **Too many for one page.** The Panzer Artillerie Kommand's stock squads (the 250 sniper half-track 1, the Bergetiger 2,
  the Hotchkiss or the short Panzer IV 3) and the Panzerjäger Kommand's (the Tankbuster team 1, the 222 armoured car 2,
  the Marder III 3) do not fit beside Blitzkrieg's (cells 1 to 7 and 10; 1 to 5): the layout fails for both.
- **Weapon production's teams** stand in both: the Panzer Artillerie Kommand's 210 mm Nebelwerfer at 4, the Panzerjäger
  Kommand's 37 mm and Pak 40 at 4 and 5 (`team_buildings`, without a `page_mark`).
- **Gates.** Doctrines `pe_scorched_earth`, `pe_tank_destroyer`, `pe_luftwaffe_support`; fourteen tree nodes named in
  gates (`_00` to `_30`); nine Blitzkrieg reward medals (the 250/8, 250/9, 234/4, Geschützwagen, Jagdpanzer IV/48,
  Panzer IV J, Tiger, King Tiger and Nashorn). `upgrade_panzer_elite_stug` is named only where its absence is asked
  (the short Panzer IVs and the Panzer III N): no building sells it, no reward grants it.
- **Shared with the Wehrmacht.** Blitzkrieg's Panzer Elite `panzer_iii_n_squad`, which the Wehrmacht copy brought, and
  the Wehrmacht folder's Ferdinand (`sbps/races/axis/vehicles/sdkfz_184_ferdinand_elefant_squad`); the Panzer Elite's
  Nashorn is `nashorn_squad_th`, not the Wehrmacht's.

## Rulings made in planning

1. Buildings: `buildings.axis_panzer_elite` = the HQ, the Logistik Kompanie, the Panzer Artillerie Kommand, the Panzerjäger
   Kommand.
2. The Logistik Kompanie: `shops[].page_mark` for the Panzer Elite shop (the British HQ truck's ruling 6); its own
   squads keep weapon production's cells.
3. `added_submenus` for the Panzer Artillerie Kommand and the Panzerjäger Kommand (the Sturm Armory's ruling):
   Blitzkrieg's squads on the main page at its cells, the stock squads on the submenu at their stock cells; the teams on
   the main page (`team_buildings.pe_panzer_artillerie_kommand.page_mark`, `pe_panzerjager_kommand.page_mark`).
4. A gate that asks a state's absence needs no seller (it holds while the state is never had): the inventory checks
   sellers and rewards for gates that ask a state's presence only.
5. Gates, scale, veterancy (the Panzer Elite is in scope: the stock Panther's rank icons), art and AI as the earlier
   armies.

## Review focus

1. The Logistik Kompanie: the shop's pages and the vehicles' submenu never together.
2. The two added submenus: Blitzkrieg's main page by doctrine, the stock squads on the submenu, the teams on the main
   page.
3. The Wehrmacht's shared files unchanged (the Panzer III N squad, the Ferdinand).
4. The earlier armies' output unchanged by a byte, their cases green.

### Task 1: Inventory (Panzer Elite)

- [ ] Config: `buildings.axis_panzer_elite`; `added_submenus` (ruling 3); the inventory's seller check on present gates
  only (ruling 4); `node scripts/inventory-blitzkrieg-vehicles.js`: the earlier armies' entries unchanged; references,
  `commander_nodes`, `veterancy_icon_squads.axis_panzer_elite`; `--check` green.

### Task 2: The copies

- [ ] `node scripts/build-blitzkrieg-vehicles.js --write` and each failure in turn (weapons, numbers, names); the earlier
  armies' sha256 as before; art (`config/blitzkrieg-copies.json` from the reference check), AI, the reference check
  green.

### Task 3: The buildings

- [ ] `shops[].page_mark` (ruling 2), the two team buildings' `page_mark` (ruling 3); rebuild every build that writes a
  Panzer Elite building or squad; every headless check green; the gates evaluated by doctrine (each binary expression
  read by its own reason).

### Task 4: In game

- [ ] The `axis_panzer_elite` table of `blitzkrieg_vehicles` (phases: none, the three doctrines, the nine rewards where
  they replace a vehicle); red on the deployment before, then green; the captures looked at.
- [ ] The earlier armies' runs green; regressions: `blitzkrieg_teams` Panzer Elite (posted clicks), `weapon_production_ui`
  Panzer Elite (posted clicks: the Logistik Kompanie's pages beside the submenu), `weapon_production_pages` Panzer Elite,
  `base_reinforcement_hq` Panzer Elite, `ai_weapon_production` with the Panzer Elite AI, `game_options` Panzer Elite,
  `smart_retreat` Panzer Elite, 20 starts.

### Task 5: Docs and commit

- [ ] `docs/blitzkrieg-vehicles.md` (Panzer Elite as built and verified; the status line: row 5 complete),
  `docs/weapon-production.md`, `docs/changes.md`, `docs/roadmap.md` row 5; this plan's boxes and Run record; commit.

## Run record

Rulings and results, in the order made.
