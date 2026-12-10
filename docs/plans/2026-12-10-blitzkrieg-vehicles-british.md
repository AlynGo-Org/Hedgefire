# Blitzkrieg Vehicles (British) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use `running-a-plan` to implement this plan. Run every
> task to the end in one go; the Execution protocol below is the complete list of stops. Steps use
> checkbox (`- [ ]`) syntax for tracking. Do NOT use superpowers:executing-plans or
> superpowers:subagent-driven-development — both are banned (global rules §9, §10).

**Goal:** Blitzkrieg's British vehicles in Hedgefire's British HQ, Field Support and Armoured Command
trucks, as Blitzkrieg places and gates them (the owner's decisions of 2026-12-09), self-contained and on
the stock scale.

**Architecture:** The US machinery ([US plan](2026-12-09-blitzkrieg-vehicles-us.md): the inventory, the
shared copier, `scripts/build-blitzkrieg-vehicles.js`, the building layer `scripts/lib/blitzkrieg-vehicles.js`,
the case `blitzkrieg_vehicles`), extended where the British differ: their production buildings are trucks
(vehicle squads), Blitzkrieg's truck lists hold infantry too, its commander nodes are named `royal_*_NN`,
two stock squads it fields differ from the stock files, and the HQ truck is a weapon shop whose pages must
never show together with the vehicles' submenu.

**Tech Stack:** RGD data builds in Node (`scripts/lib/rgd-edit.js`), the art copier in Python
(`scripts/copy-blitzkrieg-art.py`), the runtime harness.

**Spec:** [docs/blitzkrieg-vehicles.md](../blitzkrieg-vehicles.md): Decisions (2026-12-07, 2026-12-09),
Design (2026-12-09), the proposed inventory's British rows; the US plan's Run record, whose rulings carry
over unless this plan says otherwise.

## Execution protocol

Run every task and every step to the end without stopping. Do not report between tasks and do not ask
whether to continue. There is no checkpoint inside this plan: the owner sees the British vehicles in the
manual scenes at the end of the requests of 2026-12-07; the Wehrmacht and Panzer Elite follow in plans of
their own.

Everything else is a ruling: decide it with the spec as the authority, record it in the Run record at
the end of this plan, keep going.

## Global constraints

- Read before acting: `AGENTS.md`, `README.md`, [blitzkrieg-vehicles.md](../blitzkrieg-vehicles.md),
  [blitzkrieg-architecture.md](../blitzkrieg-architecture.md) (Copying from Blitzkrieg, Rules for future
  features), [weapon-production.md](../weapon-production.md) (the British shop, its pages and menu cells),
  [runtime-testing.md](../runtime-testing.md), the US plan.
- Never reference a file under the game's `Blitzkrieg\` folder at run time; read `reference/blitzkrieg`
  (patch layer first) at build time only. `scripts/check-blitzkrieg-references.js` must pass.
- Never build, deploy or start a test while a game runs; never write the workspace while a test runs.
- Every chat message to the owner is Persian; every file, comment and commit is English.
- Commits go on `main`, staged by name (never Codex's `xvidff.*`); `check-identity.py --tracked --git`
  prints `clean`; `docs/changes.md` in the same commit as the behaviour.
- Every gameplay change passes an in-game case seen failing first.
- The US stays as it is: every US file the vehicles build writes keeps its bytes (compare the report's
  `files` sha256 for US paths before and after), and `blitzkrieg_vehicles` passes for the US again.
- Towed guns and infantry stay out (row 2's teams; row 5 is vehicles).

## Measured (2026-12-10, while writing this plan)

Read from `reference/blitzkrieg` (patch layer first) against the stock data and the mod source; scratch
scripts, not kept.

- **The buildings.** Blitzkrieg's British vehicles come from four truck entities:
  `ebps/races/allies_commonwealth/vehicles/hq.rgd` and `hq_reinforcement.rgd` (the same list; weapon
  production already treats both as the British shop), `soldiers_hq.rgd` (Field Support) and
  `armoured_hq.rgd` (Armoured Command). Their lists add 39 squads: 8 infantry (`tommy_boys_at_squad_build_hq`,
  `sapper_squad`, `tommy_assault_squad`, `tommy_at_squad`, `tommy_squad_canadian`, `tank_commander`,
  `sapper_re_squad_build`, `commando_squad_build`), 4 teams (left out as towed already) and 27 vehicles:
  HQ truck 5 (C15TA ambulance, Daimler scout car, Daimler armoured car, Wasp, the Royal Engineers' repair
  carrier), Field Support 10 (C15TA armoured truck, Kangaroo, Stuart recce, the Staghound, T48, Autocar,
  two Tetrarchs, M21, M16), Armoured Command 10 (Crusader AA, Sherman V, M10 Achilles, Comet, five
  Churchills, the AVRE). A squad's first loadout entity names `vehicle` in `type_ext.unit_type_list`
  exactly for the vehicles.
- **Names** in mixed case (`C15TA_sanni_truck_squad`, `churchill_MK_VI_squad`); the building layer
  compares lower-case paths, the inventory wrote them as Blitzkrieg spells them (all US names were lower
  case).
- **The submenus.** `building_submenue_cw` (HQ trucks), `building_submenue` (Field Support, the US
  toggle) and `building_submenue_cw_armoured_truck` (Armoured Command) all add
  `upgrade/ability_lock_out_submenue` at cell 11; the last requires the Royal Engineers doctrine
  (`upgrade/royal_engineers`, stock).
- **Gates.** Doctrines `royal_engineers`, `royal_commandos`, `royal_canadian_artillery` (stock player
  upgrades). Blitzkrieg's tree nodes named in gates: `royal_engineers_01`, `_11`, `_12`, `_21`, `_30`
  (the stock trees have `_00` to `_02` and `_10` to `_12`; Blitzkrieg's `_00` to `_33` and named ones).
  The officers: `allies_cw/commonwealth_building_lieutenant_upgrade`, `_captain_upgrade` and
  `_command_tank_upgrade` are stock player upgrades the race's start actions grant while the player has a
  Lieutenant, a Captain or a Command Tank (`racebps/allied_commonwealth`). Rewards: three Blitzkrieg medals,
  `reward_cw_00_c15ta` (`upgrade_british_C15TA`), `reward_cw_01_wasp_carrier` (`upgrade_cw_wasp_uc`),
  `reward_cw_03_tetrarch_cs` (`upgrade_cw_tetrarch_cs`). No research.
- **Two stock squads Blitzkrieg fields otherwise.** The Staghound: the stock file needs the ToV reward
  `upgrade_british_staghound` (the Armoured Command truck's cell 2, in place of the Command Tank);
  Blitzkrieg's version moves it to the Field Support truck with the Captain and a cap of four. The AVRE:
  the stock squad is the Royal Engineers' call-in (`commonwealth_churchill_avre_reinforcement`, node `_11`);
  Blitzkrieg's version adds it to the Armoured Command truck with a cap of one. The US Jeep's and CCKW
  truck's Blitzkrieg versions differ from stock only by the page mark and the CCKW's Barracks
  (`stock_requirements`).
- **The trucks in Hedgefire today.** HQ trucks (weapon production's shop): own squads Tommies 1 (or the
  Canadians), Lieutenant 2, Bren carrier 3, Field Support truck 5 and Armoured Command truck 6 (weapon
  production's `menu_cells`, out of the build menu), Eselschreck 6 (never shown); the Replacement Depot
  (upgrade) 4; the setup ability and pack-up upgrade 9; the shop's page buttons 7, 8, 10 and Back 9
  (`hedgefire_weapons_page_*_allied_N`, `hedgefire_weapons_back`; the machine guns' button file is shared
  with the US Supply Yard). The shop's pages hide the truck's own buttons by `hedgefire_weapons_open`.
  Field Support: Sappers 1, Captain 2, Stuart 3, row 2's teams 4 to 7 (`team_buildings.cw_field_support_truck`,
  no `page_mark`), setup 9. Armoured Command: Cromwell 1 (or the Kangaroo reward), Command Tank 2 (or the
  Staghound reward), Firefly 3, setup 9.
- **Veterancy.** Blitzkrieg gives its British vehicles combat ranks 1 to 4 (the Comet at 25, 55, 90, 135
  experience, the Daimler at 8, 16, 32); the stock British vehicles have none (rank experience 0, no
  icons), and Hedgefire's veterancy keeps the British to their officers ([veterancy.md](../veterancy.md)).
- **Scale references** (stock against Blitzkrieg, hit points, speed, manpower, fuel, time): the Bren carrier
  0.91, 1.37, 0.82, 1, 1; the Stuart 0.86, 1.12, 0.88, 1.5, 1.13; the Tetrarch 0.94, 1.25, 0.83, 1, 1; the
  Cromwell 1, 0.78, 1.03, 1.75, 1; the M4 Sherman 1, 1.27, 1.02, 2.25, 1.22; the M10 0.73, 1.33, 0.94,
  1.57, 1.13; the M8 Greyhound 0.5, 0.71, 0.85, 1, 1; the M3 1, 1.09, 1, 1.25, 1; the Jeep 1, 0.9, 0.92,
  none, 1; the Churchill 0.93, **2.88**, 0.86, 1, 0.6 (Blitzkrieg's Churchill call-in moves at 1.3, every
  Churchill it builds and its AVRE at 2.5); the AVRE 1, 1.5, 0.71, 1, 1.

## Rulings made in planning

1. Infantry stays out: the inventory lists a squad only when its first loadout entity is a vehicle (row 5
   is vehicles; the owner's scope of 2026-12-07). Cost if wrong: eight infantry squads for a later request.
2. `hq_reinforcement.rgd` is a building of the layer beside `hq.rgd` (Blitzkrieg gives it the same list).
3. A stock squad whose Blitzkrieg version requires otherwise than the stock file (all requirement nodes
   compared field by field, but for the page mark and a structure `stock_requirements` adds) is copied
   from Blitzkrieg under the stock prefix (`hedgefire_bk_`), as Blitzkrieg's own `_build` squads copy its
   stock vehicles, so the stock squad keeps its stock role: the Staghound stays the Armoured Command
   truck's reward and the AVRE the Royal Engineers' call-in ("their stock call-ins stay as they are", and
   the stock rewards as the US Hellcat's), while the copies are made where and as Blitzkrieg makes them.
   The US Jeep and CCKW truck stay stock files (their versions require the same). Cost if wrong: the
   Staghound in two trucks, as the two Hellcats; one config entry to place the stock file instead.
4. The Kangaroo: the stock reward in the Armoured Command truck stays, Blitzkrieg's `_build` squad joins
   the Field Support truck (two Kangaroo buttons with both, as the two Hellcats).
5. The officer gates stay (stock state); the case gives the AI the officers themselves, since the race's
   start actions hold the upgrades only while one lives.
6. The HQ trucks' two page systems never show together: the shop's page buttons hide while the vehicles'
   submenu is open, and the submenu toggle hides while a shop page is open; the layout counts the page
   buttons on the main page only, Back on neither (it shows only on a shop page), so Blitzkrieg's squads keep
   their submenu cells 7, 8 and 10. An own squad whose cell weapon production sets (`menu_cells`) keeps that
   cell. Cost if wrong: a click more to reach the other system.
7. Veterancy: the copies of an army outside Hedgefire's veterancy scope take the rank table of their army's
   stock vehicle (config `veterancy_icon_squads`: the Cromwell's, no combat ranks), as every British vehicle
   in Hedgefire; the US copies keep the US treatment. Cost if wrong: one config switch to keep Blitzkrieg's
   ranks (and copy their textures).
8. References (design item 5; the same vehicle where the stock data has it, else its class): the Bren
   carrier variants the Bren carrier; the Stuart recce the Stuart; both Tetrarchs the Tetrarch; the C15TA
   ambulance and armoured truck the Jeep, their fuel the Greyhound's (the US WC54's way); the Daimler scout
   and armoured cars the M8 Greyhound (the light armoured car, as the US M20s); the British T48, Autocar,
   M16 and M21 the M3 (as the US ones); the Crusader AA and the Comet the Cromwell; the Sherman V the US M4
   Sherman (the 75 mm Sherman: the Firefly would price it at 286 and 50); the Achilles the US M10; the gun
   Churchills the Churchill, their speed the AVRE's (`number_references`: on the Churchill's ratio they would
   run at 7.2, faster than any stock tank, because Blitzkrieg's call-in Churchill alone moves at 1.3); the
   Kangaroo, Staghound and AVRE copies, whose entities are stock, themselves. Consequences to show the owner:
   the Achilles at 9.05 speed (Blitzkrieg's is a third faster than its M10).

## Review focus

1. The Staghound and the AVRE: the stock squads keep their stock requirements and places; the copies are
   made only in the trucks Blitzkrieg gives them (the build fails if a squad stands in two buildings apart).
2. On the HQ trucks, the vehicles' submenu and a shop page never show at once: the toggle refused while a
   page is open, the page buttons gone while the submenu is open (the case checks the first by the mark,
   the captures the second).
3. Mixed-case names: every inventory path is lower case, so the layer finds its squads and the reference
   check its copies.
4. The two command trucks of the HQ truck keep cells 5 and 6, outside the build menu (weapon production's
   owner decision of 2026-12-07).
5. The US output unchanged by a byte, its case green again.

### Task 1: Inventory (British)

**Files:** `scripts/inventory-blitzkrieg-vehicles.js`, `scripts/build-blitzkrieg-vehicles.js`,
`config/blitzkrieg-vehicles.json`.

- [ ] Config: `buildings.allies_commonwealth` (`hq`, `hq_reinforcement`, `soldiers_hq`, `armoured_hq`
  under `ebps/races/allies_commonwealth/vehicles/`); `commander_node_pattern`, the one pattern of a tree
  node both scripts read in place of their own `TREE_NODE`: `^upgrade/((?:allied|axis|cw|commonwealth|pe|panzer_elite|royal)[a-z_]*?)_\d+\.rgd$`.
- [ ] Inventory: vehicles only (ruling 1); every path lower case; ruling 3 for stock squads: `from`
  Blitzkrieg's path, `file` the copy path (`copies.stock_prefix`), `stock: false`; the build copies
  `squad.from ?? squad.file`.
- [ ] `node scripts/inventory-blitzkrieg-vehicles.js` (write): the US entries unchanged (`git diff` of the
  config shows only British entries and new keys); 27 British squads; problems name the missing
  references and nodes.
- [ ] Hand-set: `references` (ruling 8), `number_references` (the C15TAs' fuel the Greyhound's where they
  have fuel; the Churchills' `moving_ext.speed_max` the AVRE's), `commander_nodes` (the five nodes to
  `upgrade/royal_engineers.rgd`), `veterancy_icon_squads.allies_commonwealth` (the Cromwell) with ruling 7
  in its note; the inventory `--check` green.

### Task 2: The British copies

**Files:** `scripts/build-blitzkrieg-vehicles.js`, `config/blitzkrieg-vehicles.json` (`weapon_references`,
`name_fixes`, `drop`), `config/blitzkrieg-copies.json` (`art`), the generated mod files and strings.

- [ ] Ruling 7 in the build's veterancy step: an army outside `veterancy.config.scope.races` takes the whole
  `veterancy_rank_info` of its `veterancy_icon_squads` squad.
- [ ] `node scripts/build-blitzkrieg-vehicles.js --write`, then each failure in turn: a weapon without a
  reference (the 2-pounder, 6-pounder, 75 mm, 77 mm, 95 mm and 3-inch howitzers, 17-pounder, Besa,
  Bren, Wasp flamethrower, 20 mm AA) gets a stock weapon both games hold that hits as it does; a number
  without a ratio its `number_references`; a name that is nowhere its `name_fixes` or `drop`. Each a ruling
  in the Run record.
- [ ] The US files' sha256 in `reports/blitzkrieg-vehicles-verification.json` as before (save the report's
  US rows first).
- [ ] Art: the British models, icons and actions in `config/blitzkrieg-copies.json` `art` from the reference
  check's failures; `tools/art-venv/Scripts/python.exe scripts/copy-blitzkrieg-art.py --write`; the art
  log's missing-texture names supplied as stand-ins or listed (the US way).
- [ ] AI: `node scripts/build-blitzkrieg-ai.js --write`; `node scripts/check-blitzkrieg-references.js` green;
  `node scripts/build-blitzkrieg-weapons.js --check` green (the teams unchanged).

### Task 3: The trucks

**Files:** `scripts/lib/blitzkrieg-vehicles.js`, `scripts/lib/weapon-production.js`,
`config/weapon-production.json`, `scripts/build-blitzkrieg-vehicles.js`.

- [ ] `team_buildings.cw_field_support_truck.page_mark` = `upgrade/ability_lock_out_submenue.rgd` (the
  teams on the main page, as the US Motor Pool's).
- [ ] Ruling 6: `shops[].page_mark` for the British shop; the weapon production layer gives its page
  buttons `required_entity_upgrade` on that mark absent, `usage_and_display`; the vehicles layer counts a
  shop's page buttons on the main page only and Back on neither, and an own squad's cell is weapon
  production's `menu_cells` entry where there is one; the build gives a toggle placed in a shop building
  `hedgefire_weapons_open` absent, `usage_and_display`.
- [ ] A squad the layer places does not use the production build menu (`use_production_build_menu` false).
- [ ] Rebuild every build that writes a British truck, a squad of one or a page button (weapon production,
  base reinforcement, garrison repair, squad weapons, veterancy, infantry behaviour, sniper spotter, smart
  retreat, game options, the vehicles build), then every headless check (scratch `run-all-checks.sh`):
  green; the report's `layouts` read against Blitzkrieg's cells.

### Task 4: In game

**Files:** `tests/runtime/cases/blitzkrieg_vehicles.scar`, `tests/runtime/harness.scar`,
`tests/runtime/cases/blitzkrieg_teams.scar`.

- [ ] The truck set-up steps of `blitzkrieg_teams` (open ground in the player's territory, the instant
  setup ability, the stock one after 15 s) become a harness function returning steps, used by both cases.
- [ ] `blitzkrieg_vehicles` per army (the tester's race picks the table; the US table as it is). British:
  the AI's Lieutenant, Captain and Command Tank spawned invulnerable beside its start; its Field Support
  and Armoured Command trucks spawned and set up there; phases none, Royal Engineers, Royal Commandos,
  Royal Commandos with the Tetrarch CS reward, Royal Canadian Artillery, the Wasp and C15TA rewards, each
  vehicle made in its truck by the AI and the others refused; the tester's three trucks' panels captured
  (main page, submenu; the HQ truck with a shop page open, its toggle refused there); every vehicle's hit
  points, 20 m driven and fire.
- [ ] Red on the deployment before (the British blueprints missing); then build, deploy, green; the
  captures looked at; the logs compared with the day's runs.
- [ ] The US run of `blitzkrieg_vehicles` green.
- [ ] Regressions: `blitzkrieg_teams` British (posted clicks: the Field Support truck's teams on its main
  page), `weapon_production_pages` British, `weapon_production_ui` British (the shop's pages pressed with
  the submenu beside them), `base_reinforcement_hq` British, `ai_weapon_production` with the British AI,
  `game_options` British control and infantry only, `smart_retreat` British, 20 starts.

### Task 5: Docs and commit

- [ ] `docs/blitzkrieg-vehicles.md` (British as built and verified), `docs/weapon-production.md` (the HQ
  truck's two page systems), `docs/changes.md`, `docs/roadmap.md` row 5,
  `docs/blitzkrieg-architecture.md` and `docs/runtime-testing.md` where a fact or rule was learned; this
  plan's boxes and Run record; commit.

## Run record

Rulings and results, in the order made.
