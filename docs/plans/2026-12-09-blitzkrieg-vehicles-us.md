# Blitzkrieg Vehicles (US) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use `running-a-plan` to implement this plan. Run every
> task to the end in one go; the Execution protocol below is the complete list of stops. Steps use
> checkbox (`- [ ]`) syntax for tracking. Do NOT use superpowers:executing-plans or
> superpowers:subagent-driven-development — both are banned (global rules §9, §10).

**Goal:** Blitzkrieg's US vehicles in Hedgefire's US Motor Pool, Tank Depot and HQ, as Blitzkrieg places
and gates them (the owner's decisions of 2026-12-09), self-contained and on the stock scale.

**Architecture:** An inventory script reads Blitzkrieg's US buildings into `config/blitzkrieg-vehicles.json`.
A build (`scripts/build-blitzkrieg-vehicles.js`) copies each squad with every Blitzkrieg-only file it
names, by the copier the team weapons use (taken out of `scripts/lib/blitzkrieg-team.js` into
`scripts/lib/blitzkrieg-copy.js`), maps its gates, scales its numbers to a stock reference and applies the
squad layers. A building layer (`scripts/lib/blitzkrieg-vehicles.js`) puts the squads, Blitzkrieg's
submenu ability and the copied research into each building, applied by the build that writes it.

**Tech Stack:** RGD data builds in Node (`scripts/lib/rgd-edit.js`), the art copier in Python
(`scripts/copy-blitzkrieg-art.py`), the runtime harness.

**Spec:** [docs/blitzkrieg-vehicles.md](../blitzkrieg-vehicles.md): Decisions (2026-12-07, 2026-12-09),
Measured, Design (2026-12-09), the proposed inventory's US rows.

## Execution protocol

Run every task and every step to the end without stopping. Do not report between tasks and do not ask
whether to continue. There is no checkpoint inside this plan: the owner sees the US vehicles in the
manual scenes at the end of the requests of 2026-12-07; the British, Wehrmacht and Panzer Elite follow
in plans of their own, on this one's machinery.

Everything else is a ruling: decide it with the spec as the authority, record it in the Run record at
the end of this plan, keep going.

## Global constraints

- Read before acting: `AGENTS.md`, `README.md`, [blitzkrieg-vehicles.md](../blitzkrieg-vehicles.md),
  [blitzkrieg-architecture.md](../blitzkrieg-architecture.md) (Copying from Blitzkrieg, Rules for future
  features), [blitzkrieg-weapons.md](../blitzkrieg-weapons.md) (Copies, Team weapons, the scale),
  [weapon-production.md](../weapon-production.md) (team buildings), [runtime-testing.md](../runtime-testing.md).
- Never reference a file under the game's `Blitzkrieg\` folder at run time; read `reference/blitzkrieg`
  (patch layer first) at build time only. `scripts/check-blitzkrieg-references.js` must pass.
- Never build, deploy or start a test while a game runs; never write the workspace while a test runs.
- Every chat message to the owner is Persian; every file, comment and commit is English.
- Commits go on `main`, staged by name (never Codex's `scripts/xvidff.*`); `check-identity.py --tracked
  --git` prints `clean`; `docs/changes.md` in the same commit as the behaviour.
- Every gameplay change passes an in-game case seen failing first.
- Towed guns stay out (row 2's teams). `build-blitzkrieg-weapons.js --check` stays green after the
  copier is shared: its output does not change by a byte.

## Review focus

1. A vehicle whose gate names Blitzkrieg-only state that is neither research nor a commander node must
   not stay hidden forever: it is listed in the report with its requirement made `required_none`.
2. Two squads on one cell and page of a building: the build fails, naming them.
3. A copied file whose path a stock file has (Blitzkrieg's own version of a stock vehicle): the copy goes
   under the stock prefix and every reference follows; the stock vehicle keeps its stock behaviour.
4. A vehicle whose reference is missing from either game: the build fails rather than leaving numbers
   unscaled.
5. The Company Commanders off option: no doctrine upgrade is granted, so each cell shows its
   no-doctrine vehicle; the case checks one such pair (the M16 and the M15A1).

### Task 1: Inventory

- [x] `scripts/inventory-blitzkrieg-vehicles.js` (`--write`/`--check`): for each building of config
  `buildings` (US: `motorpool`, `2nd_motorpool`, `hq`), Blitzkrieg's production list against
  Hedgefire's (the mod source, else stock); each squad Blitzkrieg adds that is no towed gun: its file,
  cell (`squad_ui_ext.ui_group_position`), page (the `display` requirement on the submenu marker) and
  requirements (kind, upgrade, presence); the research those name and where Blitzkrieg sells it (the
  building's upgrade table). Writes `config/blitzkrieg-vehicles.json` `inventory`; the hand-set parts
  (`reference` per squad, rulings) live beside it and are checked, not written.
- [x] Set each US squad's `reference` (a stock vehicle squad held by both games, of its class) and the
  doctrine of each Blitzkrieg commander node the gates name (`allied_armor_20` to `allied_armor`).

### Task 2: The shared copier

- [x] Move `copy`, `kindOf`, `dropGates`, the string and reference handling out of `planTeams` into
  `scripts/lib/blitzkrieg-copy.js` (`createCopier(context, options)`), the gate policy an option
  (`gate(entry, named)` returning keep, replace or none). `planTeams` uses it with today's policy.
- [x] `node scripts/build-blitzkrieg-weapons.js --check`: green, the report unchanged.

### Task 3: The vehicles build

- [x] `scripts/build-blitzkrieg-vehicles.js --write/--check`: per inventory squad, the copy with the
  owner's gate policy (stock upgrade kept; commander node to its doctrine; research to its copy; other
  Blitzkrieg-only state `required_none`, listed); the scale of item 5 of the design (entity and weapon
  numbers against the reference, by role); the squad layers (as `applyLayers` for the teams); strings
  (feature `blitzkrieg-vehicles` in `scripts/lib/localization.js`); the report
  `reports/blitzkrieg-vehicles-verification.json`.
- [x] Art: the vehicles' models and icons in `config/blitzkrieg-copies.json` `art`, copied by
  `scripts/copy-blitzkrieg-art.py`; `scripts/check-blitzkrieg-references.js` green.

Implementation notes for Task 3 (read 2026-12-09):

- Share, do not copy, the weapons build's helpers: move `toRef`, `toRelative` (lower case), `bkFile`
  (`copies.layers`), `stockHas`, `readBk`, `copyPath` (`copies.stock_prefix`), `leaf`/`setLeaf`, the
  weapon-bag `scale` (with `copies.scale`), `referenceBags` and `applyLayers` from
  `scripts/build-blitzkrieg-weapons.js` into `scripts/lib/blitzkrieg-source.js`; the weapons build
  imports them and its `--check` stays green.
- `modHas` for the vehicles: the mod source holds the file and this build did not write it, so a
  team's copy (the weapons build's) is used as it is, never copied or scaled twice.
- The gate policy (`context.gate` of `scripts/lib/blitzkrieg-copy.js`): a binary expression
  `recurse`; a requirement naming a node of `commander_nodes` gets that doctrine's upgrade and `keep`;
  one naming research (`inventory[].research`, `research_elsewhere`) or a reward's upgrade (`rewards`)
  `keep` (the walk copies it); any other `drop`, listed in the report.
- The scale: the reference squad's entity (Hedgefire's: stock; Blitzkrieg's: its layer's file, else
  stock) against the copy's entity: `health_ext.hitpoints`, `moving_ext.speed_max`, the cost and time of
  `cost_ext.time_cost`, the population; each number the copy's times stock over Blitzkrieg's reference.
  Weapons pair by role through a weapon reference table (config `weapon_references`: a pattern on the
  Blitzkrieg weapon's path to a stock weapon: tank guns, vehicle machine guns, rockets, mortars,
  howitzers), scaled by the shared `scale`; a weapon a team's copy already scaled is left.
- Rewards: the medals of `rewards` copied (with their images under `art/ui/ingame/medals`, by
  `copy-blitzkrieg-art.py` `art.textures`) and their strings.

### Task 4: The building layer

- [ ] `scripts/lib/blitzkrieg-vehicles.js` `apply(relative, data)`: the squads into the production list,
  the submenu ability and marker, the research into the upgrade table; the layout of design item 4;
  applied by `build-weapon-production.js` (Motor Pool), the HQ's writer, and the vehicles build (Tank
  Depot); `--check` of each verifies it.

### Task 5: In game

- [ ] Case `tests/runtime/cases/blitzkrieg_vehicles.scar` (US): per vehicle, gates granted by script,
  built in its building's queue, out, 20 m driven, main gun fired at a target; the numbers against the
  scale; the pages captured with the submenu toggled by `Cmd_Ability`; red on the deployment before.
- [ ] Build, check everything (`run-all-checks`), deploy, green; look at the captures; the game's
  warnings log free of new missing models, textures, sounds.
- [ ] Regressions: `blitzkrieg_teams` and `weapon_production_pages` (US), `base_reinforcement_hq` (US),
  the boots.

### Task 6: Docs and commit

- [ ] `docs/blitzkrieg-vehicles.md` (as built, verification), `docs/changes.md`, `docs/roadmap.md` row
  5, the weapon production and base reinforcement docs where their buildings gained the layer; commit.

## Run record

Rulings and results, in the order made.

1. Inventory (`scripts/inventory-blitzkrieg-vehicles.js`, run 2026-12-09): 28 US squads (Motor Pool 12, Tank
   Depot 10, HQ 6 of which the Jeep and the CCKW truck are stock squads Blitzkrieg makes there); research
   `motorpool_upgrade` (Motor Pool), `tank_depot_upgrade` and `_2` (Tank Depot); `armory_hvss`, which the
   M4A3E8's gate names, sold at the Weapon Support Center (`support_weapons`), so the building layer
   reaches that building too.
2. Ruling: only the research a vehicle's gate names is copied (not Blitzkrieg's repair facility or HQ
   healing upgrades, which no vehicle needs). Cost if wrong: those upgrades are another feature's.
3. Ruling: Blitzkrieg's reward medals that grant a gated upgrade are copied: `reward_us_02_m24` (the M24
   in place of the Stuart) and `reward_us_04_m36` (the M36B1 in place of the 76 mm Jumbo). Rewards are the
   stock reward units' mechanism (Tales of Valor has nine, such as `reward_staghound_allies`, which brings
   the T17 in place of the M8), so Hedgefire has their state, and the owner chose the reward Tigers as
   Blitzkrieg has them. The case grants their upgrades by script; the reward list in the army
   customization is the owner's to see in the manual scene. Cost if wrong: two rewards more in the list.
4. Ruling: Blitzkrieg's tree nodes `allied_armor_03`, `_20`, `_22` stand for the Armor Company,
   `allied_infantry_03` and `_33` for the Infantry Company (the owner's decision: the doctrine's choice is
   enough).
5. Ruling: the references per vehicle by class (config `references`): halftracks the M3, armoured cars
   and light tanks the M8 Greyhound, Shermans and the Priest the M4, the Jacksons the M10, jeeps and the
   Dodge the Jeep, trucks the CCKW, the Pershing and the Hellcat their stock selves. Blitzkrieg's game is
   its layers over the stock data, so a stock squad serves as the reference in both. Revised in item 9.
6. Art (2026-12-09): the vehicles' 25 models, 73 icons, 2 munitions and 11 actions added to
   `config/blitzkrieg-copies.json` `art` from the reference check's failures (184 art names);
   `check-blitzkrieg-references.js` green. The copier takes a model with no mesh (the M21's mortar
   gunner: `.rgo` and `.rga` only) and gives a mesh texture that no archive holds its stand-in or lists it
   as missing, as sounds were. Ruling: stand-ins for the M20's occlusion map (the M8's, which its visible
   mesh uses) and the 76 mm Shermans' maps named with the words reordered (Blitzkrieg holds both orders
   for its Canadian 76 mm Sherman). Cost if wrong: a texture on the wrong UVs, seen in the manual scene.
   The half-tracks' `50_cal_ringout_test_2` stays silent: the stock M3's model names it and the stock
   game lacks it too.
7. Found 2026-12-09: `build-blitzkrieg-weapons.js --check` failed (83 team files and the team strings)
   once the vehicles were copied: the teams' gate policy counted the vehicles' copies of Blitzkrieg's
   submenu marker, the M5's research and the ammunition item as Hedgefire's state. Ruling: the builds
   are layered, teams first: the weapons build counts the vehicles' copies as Blitzkrieg's (its plan is
   the same with or without them) and fails if a team comes to name one; the vehicles build uses the
   teams' copies. Seen failing, fixed, check green with the team files unchanged.
8. Ruling: the smart retreat leaves out every vehicle with a reinforce radius but the British trucks
   (it left out the `*halftrack*` blueprints): Blitzkrieg's WC54 ambulance moves and is often at the
   front, the owner's reason for the half-tracks (2026-12-05). The SCAR module is unchanged; config
   `halftracks_left_out` became `vehicles_left_out`. Cost if wrong: the WC54 not a retreat point.
9. Ruling (scale, after reading every number): a squad's reference is the same vehicle in the stock data
   where there is one (the US Stuart and Priest: the Commonwealth's), else its class; light tanks the
   Stuart, not the M8 Greyhound, which Blitzkrieg alone doubled in hit points and made 41 % faster (the
   Chaffee 400 became 200 hit points); the Autocar its M3 chassis, not the CCKW (its manpower became 0).
   A number whose reference is 0 in either game fails the build unless config `number_references`
   gives it another reference or keeps Blitzkrieg's (null): the ammunition truck's manpower the jeep's,
   its munitions kept (no stock vehicle costs any), the jeeps' and WC54's fuel the Greyhound's. Every
   copied weapon is scaled, not only the hardpoints' (15 were not: the ammunition abilities' slot items,
   the M16's `add_weapon`, barrages, wreck cook-offs), against a stock weapon Blitzkrieg holds too (the
   76 mm guns the 75 mm gun: Blitzkrieg has no version of the stock upgunned 76 mm, so the ratio mixed the
   scales) that hits as the copy does (the Jumbo's HEAT shot the Greyhound's 37 mm, the Stuart's HE the
   75 mm); both rules fail the build (each seen failing). Long-range modes keep Blitzkrieg's reach over
   their gun (`range_factor`); the wreck cook-offs keep Blitzkrieg's numbers (its infantry has the stock
   hit points). Veterancy ranks 1 to 3 take the army's stock vehicle icons (`veterancy_icon_squads`):
   the Commonwealth's references show none. Cost if wrong: numbers the owner's scene shows, all in the
   report.
10. To show the owner: the Shermans' and Jacksons' fuel against their stock references (the 76 mm Jumbo
    180, the M36B1 173, the stock Pershing 180) is higher than Blitzkrieg's prices suggest against its
    Pershing (80 and 110 against 150): Blitzkrieg cut the M4's and M10's fuel more than the Pershing's.
    Within the approved design (one reference per class); the owner decides at the scene.
11. Ruling: a gate on the vehicles' own state that Hedgefire never has stays (false), what it names copied
    so it resolves: the armoured jeep's branch for a converted forward HQ (built at the HQ by the other
    branch), the ambush item of Blitzkrieg's bushes (cover by the other branch), the ammunition items'
    second slots. Cost if wrong: four small dead files.
12. Ruling: `docs/changes.md` gets its line with the building layer (Task 4), when the vehicles first
    appear in a building; the copies alone change nothing a player sees.
