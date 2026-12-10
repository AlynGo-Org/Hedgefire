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

- [x] Config: `buildings.axis_panzer_elite`; `added_submenus` (ruling 3); the inventory's seller check on present gates
  only (ruling 4); `node scripts/inventory-blitzkrieg-vehicles.js`: the earlier armies' entries unchanged; references,
  `commander_nodes`, `veterancy_icon_squads.axis_panzer_elite`; `--check` green.

### Task 2: The copies

- [x] `node scripts/build-blitzkrieg-vehicles.js --write` and each failure in turn (weapons, numbers, names); the earlier
  armies' sha256 as before; art (`config/blitzkrieg-copies.json` from the reference check), AI, the reference check
  green.

### Task 3: The buildings

- [x] `shops[].page_mark` (ruling 2), the two team buildings' `page_mark` (ruling 3); rebuild every build that writes a
  Panzer Elite building or squad; every headless check green; the gates evaluated by doctrine (each binary expression
  read by its own reason).

### Task 4: In game

- [x] The `axis_panzer_elite` table of `blitzkrieg_vehicles` (phases: none, the three doctrines, the nine rewards where
  they replace a vehicle); red on the deployment before, then green; the captures looked at.
- [x] The earlier armies' runs green; regressions: `blitzkrieg_teams` Panzer Elite (posted clicks), `weapon_production_ui`
  Panzer Elite (posted clicks: the Logistik Kompanie's pages beside the submenu), `weapon_production_pages` Panzer Elite,
  `base_reinforcement_hq` Panzer Elite, `ai_weapon_production` with the Panzer Elite AI, `game_options` Panzer Elite,
  `smart_retreat` Panzer Elite, 20 starts.

### Task 5: Docs and commit

- [x] `docs/blitzkrieg-vehicles.md` (Panzer Elite as built and verified; the status line: row 5 complete),
  `docs/weapon-production.md`, `docs/changes.md`, `docs/roadmap.md` row 5; this plan's boxes and Run record; commit.

## Run record

Rulings and results, in the order made.

1. Inventory: 39 vehicles (the HQ 2, the Logistik Kompanie 11, the Panzer Artillerie Kommand 18, the Panzerjäger
   Kommand 8); the earlier armies' entries unchanged by a byte; sellers looked for only where a gate asks presence
   (ruling 4).
2. The gate rule by place: a requirement on Blitzkrieg-only state goes from a table of requirements (it holds) and
   becomes a branch that never holds in an OR; under the rule before ("present: never met") the Logistik research,
   which Blitzkrieg ties to its Truppenforschung building, could never be bought. The US, British and Wehrmacht
   output unchanged by it.
3. Blitzkrieg's data errors: the 250 mortar half-track names its three grenade upgrades with a leading space
   (`name_fixes`, as the Comet's APDS ability), the Jagdtiger its high explosive gun under `tank_gun` (`tank_gun_he`);
   the Jagdtiger wreck's rebuilt squad and entity, which Blitzkrieg never shipped (`drop`, as the Sturmtiger's).
4. Numbers without a ratio: the 251 ambulance's fuel on the Wehrmacht 251's, the 221 with the PzB 41 on the 222's,
   the two Tiger aces' fuel and time on the Tiger's (the Wehrmacht precedent).
5. Weapons: the 250 mortar half-track's airburst round (its WGr 39 upgrade) on the stock 81 mm mortar; the two Stuka
   plane references an earlier gate rule needed are gone (no copy brings Truppenforschung's air strike now).
6. The Logistik Kompanie: Blitzkrieg's ten squad cells, its research, the building's three own squads and the shop's
   three page buttons need every cell of both pages but the three the building's own buttons hold on both. Ruling:
   its own buttons show on the main page only (config `main_page_own_buttons`), the research that finds no cell free
   on both pages stands on the submenu alone (scripts/lib/blitzkrieg-vehicles.js), shown there by the mark. Cost if
   wrong: the grenade and squad size upgrades one toggle away from the vehicles' page.
7. Full requirement tables: the stock requirement table holds seven slots, and the Jagdpanther and the Jagdtiger use
   all seven. Ruling: a full table empties a requirement another of the table repeats before the page mark goes in
   (their tree node, which `commander_nodes` turns into the doctrine they already require); only a full table, so
   the earlier armies are unchanged.
8. A stock entity two squads field (the Panzer Elite Panzer IV of Blitzkrieg's Tank Hunter squad and of its copy of
   the stock squad) is priced once, by the first.
9. Weapon production's page-button check counted an own squad the vehicles put on their submenu as standing in the
   main mode (the Logistik Kompanie's at 5): such a squad now stands in no main-mode cell.
10. Shared files: Blitzkrieg's toggle `abilities/building_submenue` hides while a shop page is open (the Logistik
    Kompanie is the first shop to carry it; no other building has a page); the Panzer Elite shop's page buttons hide
    while the submenu is open; Blitzkrieg's Panzer Elite Panzer III N squad, which the Wehrmacht copy brought, is now
    placed (the Wehrmacht's is its own folder's). 722 of the 724 earlier copies unchanged.
11. Art: 14 models, 52 icons, 6 actions; seven stand-ins and five names Blitzkrieg lacks itself at first
    (config/blitzkrieg-copies.json `stand_ins_note`), eight and four after item 15 (3,019 files).
12. Gates evaluated by doctrine, reward and the stock light and heavy arms upgrades (scratch): Blitzkrieg's
    Panzerjäger vehicles ask the light arms without the heavy, its Panzer Artillerie Tigers and Panther the heavy
    without the light; every vehicle is made in some state. The case's fifteen phases follow.
13. Red on the deployment before (`--no-deployment-check`): `20261210T132828Z`, 38 of the 39 squad blueprints
    missing (the Panzer III N squad came with the Wehrmacht copy).
14. The first run on the copies (`20261210T133124Z`, 361 checks) found: the AI bought the arms upgrades itself (the
    case now removes the AI's tech and add-on budgets and ends its build order); the stock Panzer Elite Panzer IV
    entity holds no weapon, so both Panzer IVs on it stood unarmed (config `blitzkrieg_versions` copies Blitzkrieg's
    armed version under the prefix); the Panzer IV family was scaled on that placeholder's squad, 300 manpower and
    30 s (now on the Wehrmacht Panzer IV, as the Wehrmacht copies); the stock 250/7 mortar half-track never
    attacked a squad (the case fires it by its barrage).
15. Green: `20261210T140008Z`, 362 checks: the 39 squads made in their buildings in their fifteen phases within 30
    to 329 game seconds of the request, the 22 refusals held, the 39 vehicles' scaled hit points, 20 m driven, the 36
    armed ones firing, the three submenus opened by their toggles with each doctrine, the Logistik Kompanie's shop
    page and submenu never together; the AI's doctrine and upgrades held through every phase. Its art log drew the
    Jagdpanzer IV/70 (V)'s base diffuse with the default texture (in no archive; the model's actions swap in an
    early or a late one): Ruling: its late diffuse stands in, the copy being Blitzkrieg's late Jagdpanzer IV. Cost
    if wrong: an early skin shown late.
16. Regressions on that build, green: `blitzkrieg_vehicles` Panzer Elite again (`20261210T141222Z`, 362),
    `weapon_production_pages` Panzer Elite (`142125Z`, 14), `base_reinforcement_hq` Panzer Elite (`142308Z`, 32),
    `game_options` Panzer Elite control and infantry only (`142845Z`, 7; `143107Z`, 22), `smart_retreat` Panzer
    Elite (`143320Z`, 55), `blitzkrieg_vehicles` Wehrmacht (`143511Z`, 344), British (`144217Z`, 248) and US
    (`144705Z`, 233), 20 starts (`145147Z`), `blitzkrieg_teams` Panzer Elite with its posted clicks (`151912Z`,
    70), `weapon_production_ui` Panzer Elite with its posted clicks (`153043Z`, 8).
17. `ai_weapon_production` with the Panzer Elite AI: green once in three (`151451Z`, 11 checks); `142447Z` and
    `150957Z` failed its rifle-or-machine-gun and hand-over checks, every weapon laid by the shop, as
    `20261206T070458Z` did before this stage. The receivers' log: from game minute 4 every receiving squad of
    that AI held an item per man, so the module had no squad to hand to and, the tank standing, bought only
    anti-tank weapons. Nothing in this stage touches the module, the AI's scripts or the Panzer Elite infantry.
    Open, suspected only: in `142447Z` a squad with room (3 men, 0 items: the one the case gives with the tank)
    stood when a Panzerschreck was laid; a probe giving that weapon to a fresh Panzer Grenadier squad by
    `Squad_GiveSlotItem` would settle whether the give was refused.
18. Found by looking at the shop's pages (`weapon_production_ui`'s session and `weapon_production_pages`'
    captures of `142125Z`, which the run's checks cannot see): Blitzkrieg's 250 mortar half-track, greyed without
    the Logistik research, stood at cell 4 of the anti-tank and machine gun pages, which leave that cell free.
    Cause: Blitzkrieg's squads on the Logistik Kompanie's main page (cells 1 to 4) carried the submenu's mark but
    not weapon production's open mark, which hides the shop's own buttons on a page; the Logistik Kompanie is the
    first shop with Blitzkrieg's squads on its main page. Fix (scripts/lib/blitzkrieg-vehicles.js): a squad of the
    layer on a shop building's main page carries the open mark, absent, reason display; the shop's own squads keep
    theirs from weapon production. `build-blitzkrieg-vehicles.js --check` named exactly the five squads before the
    rebuild. After it, every build and headless check green, deployed: `weapon_production_pages` Panzer Elite
    (`20261210T154250Z`, 14 checks; its captures show only the weapons and Back on each page, the main page as
    before) and `blitzkrieg_vehicles` Panzer Elite (`154455Z`, 362: the five squads made in their phases as before).
    Lesson: a case's captures are part of its verdict; this one passed `142125Z` with the leak in two of them.
