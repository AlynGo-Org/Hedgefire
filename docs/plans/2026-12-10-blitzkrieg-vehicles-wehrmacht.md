# Blitzkrieg Vehicles (Wehrmacht) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use `running-a-plan` to implement this plan. Run every
> task to the end in one go; the Execution protocol below is the complete list of stops. Steps use
> checkbox (`- [ ]`) syntax for tracking. Do NOT use superpowers:executing-plans or
> superpowers:subagent-driven-development — both are banned (global rules §9, §10).

**Goal:** Blitzkrieg's Wehrmacht vehicles in Hedgefire's Wehrmacht HQ, Krieg Barracks, Sturm Armory and Panzer
Command, as Blitzkrieg places and gates them (the owner's decisions of 2026-12-09), self-contained and on the
stock scale.

**Architecture:** The US and British machinery ([US plan](2026-12-09-blitzkrieg-vehicles-us.md),
[British plan](2026-12-10-blitzkrieg-vehicles-british.md): the inventory, the shared copier,
`scripts/build-blitzkrieg-vehicles.js`, the building layer `scripts/lib/blitzkrieg-vehicles.js`, the case
`blitzkrieg_vehicles`), extended where the Wehrmacht differs: Blitzkrieg reorganised the Wehrmacht's buildings
(it moves stock squads between them), so one stock squad file would need two cells, and one building holds more
than a page; one squad names its entity without the file extension.

**Tech Stack:** RGD data builds in Node (`scripts/lib/rgd-edit.js`), the art copier in Python
(`scripts/copy-blitzkrieg-art.py`), the runtime harness.

**Spec:** [docs/blitzkrieg-vehicles.md](../blitzkrieg-vehicles.md): Decisions (2026-12-07, 2026-12-09), Design
(2026-12-09), the proposed inventory's Wehrmacht rows; the US and British plans' Run records, whose rulings carry
over unless this plan says otherwise.

## Execution protocol

Run every task and every step to the end without stopping. Do not report between tasks and do not ask whether
to continue. There is no checkpoint inside this plan: the owner sees the Wehrmacht vehicles in the manual scenes
at the end of the requests of 2026-12-07; the Panzer Elite follow in a plan of their own.

Everything else is a ruling: decide it with the spec as the authority, record it in the Run record at the end
of this plan, keep going.

## Global constraints

- Read before acting: `AGENTS.md`, `README.md`, [blitzkrieg-vehicles.md](../blitzkrieg-vehicles.md),
  [blitzkrieg-architecture.md](../blitzkrieg-architecture.md) (Copying from Blitzkrieg, Rules for future
  features), [weapon-production.md](../weapon-production.md) (the Krieg Barracks' teams),
  [runtime-testing.md](../runtime-testing.md), the US and British plans.
- Never reference a file under the game's `Blitzkrieg\` folder at run time; read `reference/blitzkrieg` (patch
  layer first) at build time only. `scripts/check-blitzkrieg-references.js` must pass.
- Never build, deploy or start a test while a game runs; never write the workspace while a test runs.
- Every chat message to the owner is Persian; every file, comment and commit is English.
- Commits go on `main`, staged by name (never Codex's `xvidff.*`); `check-identity.py --tracked --git` prints
  `clean`; `docs/changes.md` in the same commit as the behaviour.
- Every gameplay change passes an in-game case seen failing first.
- The US and British stay as they are: every US and British file the vehicles build writes keeps its bytes
  (the report's `files` sha256 before and after), and `blitzkrieg_vehicles` passes for both again.
- Towed guns and infantry stay out (row 2's teams; row 5 is vehicles).

## Measured (2026-12-10, while writing this plan)

Read from `reference/blitzkrieg` (patch layer first) against the stock data and the mod source; scratch scripts,
not kept.

- **The buildings.** Blitzkrieg's Wehrmacht vehicles come from four stock buildings: the HQ (`hq.rgd`: the
  motorcycle and the Schwimmwagen, which the stock Wehrmacht Quarters makes at cell 1, at its cell 2, and the
  stock Opel Blitz truck at 3, all requiring the Quarters), the Krieg Barracks (`platoon_support_building`,
  Blitzkrieg's submenu toggle at 11, 16 vehicles), the Sturm Armory (`company_support_building`, no submenu,
  15 vehicles in cells 1 to 8, one per cell per doctrine) and the Panzer Command (`battalion_support_building`,
  7 vehicles in cells 1 to 3 and the research `upgrade/axis/research/gebaude_panzerfabrik_heavytank` at 9).
  Blitzkrieg's Quarters and Quartermaster add none. Blitzkrieg reorganised the Wehrmacht: its Sturm Armory makes
  none of the stock Officer, 234 armoured car and Nebelwerfer, its Panzer Command none of the stock Panzer IV,
  Knight's Cross holders and Ostwind (the Panzer IV and the Ostwind are its Sturm Armory's), its Krieg Barracks
  neither the Grenadiers nor the mortar (its Quarters'). Hedgefire keeps every stock squad where the stock game
  makes it.
- **Phases.** Many gates name `upgrade/axis/research/phase_2`, `_3`, `_4`: stock upgrades the stock HQ sells
  ("Escalate to Skirmish, Assault, Battle Phase", cell 9) and the stock Krieg Barracks, Sturm Armory and Panzer
  Command require. Stock state: the gates stay.
- **Gates.** Doctrines `axis_defense`, `axis_blitzkrieg`, `axis_propaganda` (stock player upgrades). Tree nodes
  named in gates: `axis_defense_00`, `_10`, `_20`, `_23`; `axis_blitzkrieg_00`, `_10`, `_11`, `_13`, `_20`, `_31`,
  `_32`; `axis_propaganda_00`, `_01`, `_02`, `_10`, `_30` (stock names for some, Blitzkrieg's own for the rest; the
  inventory's screen-name rule decides each). Rewards: four Blitzkrieg medals grant `upgrade_axis_234_3`,
  `upgrade_axis_251_22`, `upgrade_axis_sturmpanzer_4`, `upgrade_axis_tiger`; `upgrade_voss_tiger` (the ToV medal
  `reward_voss_tiger`) and `upgrade_axis_schwimmwagen` are stock. Caps (`required_cap`, `required_squad` on the
  squad itself) and `required_entity` on the Sturm Armory or on a `grant_abilities` entity (every stock HQ) are
  state Hedgefire has.
- **Two stock squads, two cells.** One squad file holds one cell (`squad_ui_ext.ui_group_position`): the stock
  motorcycle and Schwimmwagen at cell 2 of the HQ would stand at cell 2 of the Quarters too, on the Volksgrenadiers.
  The layer does not see it (the Quarters is no building of the layer).
- **Too many for one page.** The Sturm Armory's own stock squads (234 armoured car 1, Officer 2, Nebelwerfer 3,
  StuG IV or the Geschützwagen reward 4) and Blitzkrieg's cells 1 to 8 need 12 cells: the layout fails ("no free
  cell for geschutzwagen_squad, stug_iv_squad").
- **A name without its extension.** Blitzkrieg's 251 with the Panzerbüchse 41 (`halftrack_squad_pzb41`, in the
  approved inventory) names its entity `ebps\races\axis\vehicles\sdkfz_251_halftrack_pzb41`, without `.lua`; the
  inventory read no entity for it and left it out. The file exists (`sdkfz_251_halftrack_pzb41.rgd`).
- **Out.** The Goliath, which Blitzkrieg's Krieg Barracks makes on its submenu: its unit type is
  `vehicle_self_propelled`, not `vehicle`, and the approved inventory does not list it. Blitzkrieg's
  `panzerkommandant_squad_def` (Sturm Armory cell 10) is infantry.
- **Weapon production.** The Krieg Barracks is the team building `wh_krieg_barracks` (the 37 mm, 75 mm Pak 40,
  88 mm Pak 43 and LeIG 18 at cells 5 to 8 of the main page), without a `page_mark`. The Wehrmacht's weapon shop is
  the Quartermaster: no vehicle building is a shop.
- **Veterancy.** The Wehrmacht is in Hedgefire's veterancy scope (config/veterancy.json `scope.races`), as the US.

## Rulings made in planning

1. Buildings: `buildings.axis` = the HQ, the Krieg Barracks, the Sturm Armory, the Panzer Command.
2. The stock squads Blitzkrieg makes in a building (the decision of 2026-12-09: "made there as Blitzkrieg makes
   them") keep ruling 3 of the British plan, and one more case is copied under the stock prefix: a stock squad
   that another stock building makes at another cell than Blitzkrieg's here (the motorcycle and the Schwimmwagen:
   the Quarters keeps the stock squads at cell 1, the HQ makes the copies at cell 2). The inventory reads the stock
   buildings' lists for it. Cost if wrong: two motorcycle buttons (HQ and Quarters); one inventory condition.
3. The Sturm Armory gets Blitzkrieg's submenu toggle (`abilities/building_submenue`, cell 11, the Krieg Barracks'
   and the US buildings' file), as Blitzkrieg gives its fullest buildings: Blitzkrieg's squads keep its cells on the
   main page, as in Blitzkrieg, and the building's own stock squads take the submenu at their stock cells, so each
   page is one game's panel (config `added_submenus`; the inventory gives the building that toggle and Blitzkrieg's
   squads the main page; the layer puts a building's own squads on the submenu where config adds the submenu). Cost
   if wrong: the familiar Sturm Armory one click away; swapping the pages is one rule in the layer.
4. The name fix: config `name_fixes` gives the PzB 41 half-track's entity its `.lua` name; the inventory reads
   loadouts through `name_fixes`; `scripts/check-blitzkrieg-references.js` refuses an attribute name without its
   extension where the file exists with one (rule 11's sibling; seen failing on the copy before the fix).
5. Gates as the US and British: doctrines kept; a Blitzkrieg node stands for its doctrine (config
   `commander_nodes`), a node with the stock node's screen name stays Hedgefire's; phases, caps, the Sturm Armory
   and HQ entity conditions, the stock rewards kept; the four reward medals copied; the heavy tank research copied
   and sold in the Panzer Command at its cell 9. A field naming a file nowhere is emptied (`drop`), listed.
6. The Krieg Barracks' teams stay on its main page (`team_buildings.wh_krieg_barracks.page_mark`, as the US Motor
   Pool's and the British Field Support truck's).
7. Veterancy: the copies take the US treatment (in scope); ranks 1 to 3 show the stock Panzer IV's icons
   (`veterancy_icon_squads.axis`).
8. References (design item 5; the same vehicle where the stock data has it, else its class): the 251 variants
   (Flak 38, Pak 36, KwK 37, Pak 40, PzB 41, mortar, stormtroopers) and the Sd.Kfz. 11 the stock 251
   (`halftrack_squad`); the 250/9 the Panzer Elite's 250 (`250_light_halftrack_squad`); the 234/3 and the 234 Puma
   the stock 234 armoured car; the Panzerwerfer 42 the stock Stuka half-track; the Flakpanzer 38 and the Möbelwagen
   the Ostwind; the Panzer III N and the Panzer IV E, H, J and command tank the Panzer IV; the StuG III, StuG IV
   late, the Jagdpanzer IV L/48 and L/70 and the StuPa IV the StuG IV; the Grille the Panzer Elite's Hummel; the
   Nashorn the Panzer Elite's Marder III; the Panther D the Panther; the Tiger late and the Sturmtiger the Tiger; the
   reward Tiger ace the stock Tiger ace; every `hedgefire_bk_` copy of a stock squad itself. Each ratio is read
   before it is used; a number with no ratio takes `number_references`.
9. The Nashorn lives in Blitzkrieg's Panzer Elite folder (`sbps/races/axis_panzer_elite/vehicles/nashorn_squad`):
   copied at its own path; the case names its folder. The Panzer Elite plan meets it again (one file, one cell).

## Review focus

1. The HQ's motorcycle and Schwimmwagen copies at cell 2, the Quarters' stock squads still at cell 1, alone.
2. The Sturm Armory: Blitzkrieg's main page by doctrine, the stock squads on the submenu at cells 1 to 4; the AI
   makes the main page's and the submenu's squads alike (display gates do not stop it).
3. The PzB 41 half-track has its entity: hit points, drives, fires.
4. The Krieg Barracks' teams on the main page at cells 5 to 8, Blitzkrieg's squads displaced by them on the
   submenu.
5. The US and British output unchanged by a byte, their cases green.

### Task 1: Inventory (Wehrmacht)

**Files:** `scripts/inventory-blitzkrieg-vehicles.js`, `config/blitzkrieg-vehicles.json`.

- [ ] Config: `buildings.axis` (ruling 1); `name_fixes` for the PzB 41 entity (ruling 4); `added_submenus`
  (ruling 3) with its note.
- [ ] Inventory: loadouts read through `name_fixes`; ruling 2 (a stock squad another stock building lists at
  another cell is copied); ruling 3 (a building of `added_submenus` gets that toggle, its Blitzkrieg squads the main
  page).
- [ ] `node scripts/inventory-blitzkrieg-vehicles.js`: the US and British entries unchanged (`git diff` of the
  config), the Wehrmacht's 45 vehicles; then the hand-set parts: `references` (ruling 8), `commander_nodes` (each
  Blitzkrieg node to its doctrine), `veterancy_icon_squads.axis`; `--check` green.

### Task 2: The Wehrmacht copies

**Files:** `scripts/build-blitzkrieg-vehicles.js`, `scripts/check-blitzkrieg-references.js`,
`config/blitzkrieg-vehicles.json` (`weapon_references`, `number_references`, `name_fixes`, `drop`),
`config/blitzkrieg-copies.json` (`art`), the generated mod files and strings.

- [ ] The reference check refuses an attribute name without its extension (ruling 4): run it on a scratch copy of
  the PzB 41 squad without the fix, see it fail, then with the fix.
- [ ] `node scripts/build-blitzkrieg-vehicles.js --write`, then each failure in turn: a weapon without a reference
  gets a stock weapon both games hold that hits as it does; a number without a ratio its `number_references`; a
  name nothing answers its `name_fixes` or `drop`. Each a ruling in the Run record.
- [ ] The US and British files' sha256 in `reports/blitzkrieg-vehicles-verification.json` as before.
- [ ] Art: the Wehrmacht's models, icons and actions in `config/blitzkrieg-copies.json` `art` from the reference
  check's failures; `tools/art-venv/Scripts/python.exe scripts/copy-blitzkrieg-art.py --write`; the art log's
  missing names supplied as stand-ins or listed.
- [ ] AI: `node scripts/build-blitzkrieg-ai.js --write`; `node scripts/check-blitzkrieg-references.js` green;
  `node scripts/build-blitzkrieg-weapons.js --check` green (the teams unchanged).

### Task 3: The buildings

**Files:** `scripts/lib/blitzkrieg-vehicles.js`, `config/weapon-production.json`, `scripts/build-blitzkrieg-vehicles.js`.

- [ ] `team_buildings.wh_krieg_barracks.page_mark` = `upgrade/ability_lock_out_submenue.rgd` (ruling 6).
- [ ] The layer: a building of `added_submenus` holds its own squads on the submenu at their stock cells (ruling 3).
- [ ] Rebuild every build that writes a Wehrmacht building or a squad of one (weapon production, base
  reinforcement, garrison repair, squad weapons, veterancy, infantry behaviour, sniper spotter, smart retreat, game
  options, the vehicles build), then every headless check (scratch `run-all-checks.sh`): green; the report's
  `layouts` read against Blitzkrieg's cells.
- [ ] Each vehicle's gates evaluated by doctrine and reward (scratch, as for the British): every vehicle buildable
  in some phase, no two squads shown in one cell of one page for one doctrine but Blitzkrieg's own overlaps
  (`display_gates` where Blitzkrieg itself shows two).

### Task 4: In game

**Files:** `tests/runtime/cases/blitzkrieg_vehicles.scar`.

- [ ] The axis table: every vehicle (its folder where it is not the army's: the Nashorn), the phases (none,
  Defense, Blitzkrieg, Blitzkrieg with the StuPa reward, Terror, Terror with the Tiger reward, Terror with the Voss
  Tiger reward, the 234/3 reward, the 251/22 reward, the Schwimmwagen reward), each with what it refuses; the
  research (the three phases and the heavy tank research) for the AI and the tester; the AI's Quarters, Krieg
  Barracks, Sturm Armory and Panzer Command beside its start; the tester's panels (the Krieg Barracks and the Sturm
  Armory with their submenus, the Panzer Command, the HQ) by doctrine.
- [ ] Red on the deployment before (the Wehrmacht blueprints missing); then build, deploy, green; the captures
  looked at; the logs compared with the day's runs.
- [ ] The US and British runs of `blitzkrieg_vehicles` green.
- [ ] Regressions: `blitzkrieg_teams` Wehrmacht with its posted clicks (the Krieg Barracks' teams on its main
  page), `weapon_production_pages` Wehrmacht, `base_reinforcement_hq` Wehrmacht, `ai_weapon_production` with the
  Wehrmacht AI, `game_options` Wehrmacht control and infantry only, `smart_retreat` Wehrmacht, 20 starts.

### Task 5: Docs and commit

- [ ] `docs/blitzkrieg-vehicles.md` (Wehrmacht as built and verified), `docs/weapon-production.md` (the Krieg
  Barracks' page mark), `docs/changes.md`, `docs/roadmap.md` row 5, `docs/blitzkrieg-architecture.md` and
  `docs/runtime-testing.md` where a fact or rule was learned; this plan's boxes and Run record; commit.

## Run record

Rulings and results, in the order made.
