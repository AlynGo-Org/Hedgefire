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

- [x] `scripts/lib/blitzkrieg-vehicles.js` `apply(relative, data)`: the squads into the production list,
  the submenu ability and marker, the research into the upgrade table; the layout of design item 4;
  applied by `build-weapon-production.js` (Motor Pool), the HQ's writer, and the vehicles build (Tank
  Depot); `--check` of each verifies it.

### Task 5: In game

- [x] Case `tests/runtime/cases/blitzkrieg_vehicles.scar` (US): per vehicle, gates granted by script,
  built in its building's queue, out, 20 m driven, main gun fired at a target; the numbers against the
  scale; the pages captured with the submenu toggled by `Cmd_Ability`; red on the deployment before.
- [x] Build, check everything (`run-all-checks`), deploy, green; look at the captures; the game's
  warnings log free of new missing models, textures, sounds (run record items 18 to 21; verification in
  [blitzkrieg-vehicles.md](../blitzkrieg-vehicles.md#verification-us-2026-12-10)).
- [x] Regressions: `blitzkrieg_teams` and `weapon_production_pages` (US), `base_reinforcement_hq` (US),
  the boots (with `ai_weapon_production`, `game_options` and `ai_crew_pickup`: run record item 22).

### Task 6: Docs and commit

- [x] `docs/blitzkrieg-vehicles.md` (as built, verification), `docs/changes.md`, `docs/roadmap.md` row
  5, the weapon production and base reinforcement docs where their buildings gained the layer; commit
  (`d316751`; the runner's fatal error handling `cb27503`).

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
13. Ruling (Task 4, the panel): the owner's cells for the teams (2026-12-07) outrank design item 4, the
    agent's call: the teams stay, and a Blitzkrieg squad whose cell a team holds moves (the T48, the M20
    utility car). A building's own squads keep their stock cell unless an item of the layer takes it, and
    a stock overlap stays (the HQ's Eselschreck and Airborne engineers share cell 6 in the stock game);
    what moves takes the first cell free on its page, else the other, Hedgefire's own squads first (the
    M8 keeps the Motor Pool's main page, cell 10). A building Blitzkrieg gives no submenu gets none (the
    HQ). Blitzkrieg's research shares its cell where Blitzkrieg's does (the Tank Depot's two steps).
    Cost if wrong: cells moved in `scripts/lib/blitzkrieg-vehicles.js`, seen in the manual scene.
14. Ruling: weapon production's own check counted the vehicles' submenu squads in the teams' cells
    without pages (the T48 on the submenu's cell 4 against the 37 mm team on the main page's); in a building
    of the vehicles' layout, the layout checks the teams' cells page by page, and weapon production's check
    leaves its squads and buttons out. The teams' main-page requirement is weapon production's own
    (`team_buildings[].page_mark`), since its check compares a team's requirements exactly.
15. Found 2026-12-10, reading each vehicle's gates under each doctrine (scratch `gate-eval`): the M4A3,
    the M4A3E8 and Blitzkrieg's Hellcat could never be built. Their gates name commander tree nodes under
    the stock nodes' names, which Blitzkrieg gives its own content (its `allied_armor_00` is "Research:
    M4A3(76)W Sherman", the stock one "Raid"); the gate policy kept them as stock state. Ruling, under the
    owner's decision on tree nodes: every tree node a copy's gate names becomes its doctrine, stock-named or
    not (config `commander_nodes`; the inventory now reads nested gates). Cost if wrong: those vehicles
    come with the doctrine alone, as the other Blitzkrieg nodes do.
16. Found 2026-12-10: the .50 cal jeep's copy had no machine gun (Blitzkrieg names it with the `.rgd`
    extension, which the copier does not follow), and row 2's three M1A1 capture squads name their gun so.
    The reference check now refuses such names (seen failing on the four); the name fixes give the `.lua`
    names. The correction to the decisions' M16 example is in the spec (2026-12-10).
17. The case's way (Task 5): no script call makes a building produce a squad for the tester, and the
    owner's posted clicks do not cover vehicle buttons, so the US AI opponent makes each vehicle in its
    buildings through its own production (`AI_DoString`, `Request_Production`, as `game_options` does), its
    doctrine and rewards changed between phases (`Player_RemoveUpgrade`, which the engine module exports;
    `Cmd_InstantUpgrade`); the tester's copies are driven and fire.
18. Found 2026-12-10, the case's first run on the new build (`20261209T222447Z`; the owner saw the game
    window show "Fatal AI Error - Execution Paused" and said he had met it in a game of his own before):
    the AI log's "failed to call tactic demand function TacticDemand_NearEnemyClump_M21_Mortar_HE", once
    the AI had made the M21. Fourteen AI functions the copies name (the vehicles' and row 2's teams':
    the 81 mm and 4.2-inch mortars' barrages, the M5's HVAP round) exist only in Blitzkrieg's AI scripts.
    Ruling: copy them, as every other dependency, with the Blitzkrieg-only helpers and constant settings
    they use (`scripts/build-blitzkrieg-ai.js`, `Data/ai/hedgefire_blitzkrieg_ai.ai`, imported by the mod's
    `default.ai`); the reference check refuses a name no AI script defines (seen failing on fourteen, green
    with the module); the cases forbid the AI log's "failed to call". The test game was stopped by the
    agent (the harness's own game, its AI paused for good). Cost if wrong: an AI tactic tuned by Blitzkrieg
    (its barrage distances, 70 to 180 m) where the stock game has none.
19. Found 2026-12-10, the case's second run (`20261209T224054Z`; the owner saw the game paused again and
    asked for a way to notice such errors instead of waiting): the AI log's "failed to call filter
    TacticFilter_TrivialReject". The runner now ends a run at the first fatal SCAR or AI error and fails
    every run whose logs hold one ([runtime-testing.md](../runtime-testing.md#fatal-errors); the same error
    then ended run `230253Z` 2.5 s after it was written, where `224054Z` waited until the agent closed the
    game at 759 s), so the cases' "failed to call" forbids went. The cause was row 4, not the vehicles: squad
    weapons let 16 towed gun squads pick up whose AI pick-up filter is `TacticFilter_TrivialReject`, which
    no script defines ([squad-weapons.md](../squad-weapons.md#the-ais-pick-up-tactic-found-2026-12-10);
    `ai_crew_pickup` red at the second the AI's gun was made). Ruling: define it as returning false
    (`Data/ai/hedgefire_tactics.ai`), so the AI's gun crews do not pick up, as before row 4, and drop the
    reference check's exemption for names stock attribute files use. Cost if wrong: the AI's towed gun
    crews leave weapons on the ground that a player's crews would take; giving them
    `TacticFilter_TrivialAccept` in the squad layer instead is a small change.
20. Found 2026-12-10, the case's first full run with the AI working (`20261209T232005Z`, 197 checks, 35
    failed), each traced in game before a change: (a) the AI made 5 of the first phase's 7 vehicles and
    none afterwards. Its personnel reached its cap, 124 of 125, at game second 660, its own army bought
    with the 30,000 of each resource the case gives (run `233434Z`, the AI's state logged every minute),
    and the case's requests were in task group 13, which Hedgefire's weapon purchases took after the
    probe that chose it: the stock budget system kills its budgets' requests that have not started, so
    a request waiting for a busy building was lost. Ruling: the harness's own group
    (`TZ_AI_REQUEST_GROUP`, 20), the AI's own unit purchases off during the phases (the stock
    `EnableComponent(false, COMPONENT_BuildUnits)`), each phase's leftover requests killed; `game_options`
    and the probes that asked in 13 moved to the group too. (b) Three vehicles "did not fire": the T48
    killed its 100-point truck with its first round within the 2 s the check skipped; the M24 fired in a
    clean lane (`20261209T234013Z`) where the case had left the hulks of the earlier tests' trucks on the
    targets' spots; the M15A1's mount faces the rear and turns 145 degrees either way, so a target ahead,
    behind its cab, is out of its reach (Blitzkrieg's data, unchanged). Ruling: a hit counts from the
    order on, the lane is cleared by despawning, the M15A1's target stands behind it. (c) The art log of
    every run since the vehicles named three textures of the M4A3E8's mudguards, drawn with the engine's
    default texture: the copier read texture sets and strings, not the textures materials name; it now
    does, and they come from the M4A3(76)W's identical mudguards (`art.stand_ins`). The M8 HMC's
    mudguards material names Relic's own `\ww2\datasrc\engine\texture_white`: listed under `missing`, no
    stand-in (what a white map would look like there is unknown).
21. Found 2026-12-10 in the green runs (`20261210T000717Z`, 219 checks; `001626Z`) and their captures:
    (a) the M21 had passed by chance: its mortar reads as attacking one second per round, 13 to 26 s and
    then about 12 s apart (`20261210T000443Z`, three trials), so "attacking for 2 s without a break" never
    held. Ruling: a vehicle fires when its target loses health or it reads as attacking at two moments
    1.5 s apart, within 60 s. (b) The submenu toggle's right arrow had no `_hover` texture, which the
    stock back button has: exported from it, mirrored. (c) The tester's HQ showed the CCKW truck
    buildable without a Barracks: Blitzkrieg requires one, the stock call-in's file none. Ruling: config
    `stock_requirements`, applied by the building layer, and a check that every stock squad Blitzkrieg
    makes buildable requires Blitzkrieg's structures; the case gives the AI a Barracks. The other new
    lines of the art, design and warnings logs were older than the vehicles (in 23 to 1,081 runs since
    November) or Blitzkrieg's and the stock game's own: actions its models name that neither archive
    holds (`team_colour_1_action`, `set_random_variable`, `tube_num_00`, `act_snd_blitz_boost`; the
    stock Pershing's `snd_pershing_70mm_fire`; `attach_gunner02`, which the stock Bofors and 88 mm name
    too), and the armoured jeep's gunner, which Blitzkrieg's unchanged entity creates twice.
22. The regressions (2026-12-10), each failure traced before a change, none in the mod: `game_options`'
    control timed out once, its AI having destroyed the passive tester under the annihilate win
    condition (ruling: the tester's buildings invulnerable, as `blitzkrieg_vehicles` keeps its HQ; green
    `010612Z`, and infantry only `010831Z`); `blitzkrieg_teams` failed twice in `20261210T011031Z`: one
    posted click queued the .30 cal team twice (the capture before the next press shows it), and the
    75 mm howitzer did not fire within its 45 s (24.5 s the run before). Ruling: the fire check of both
    cases moves to the harness (`TZ_FireScene`: health lost from the order on, or attacking at two
    moments 1.5 s apart, within 60 s), and the agent looks at the queue before each press; green
    `013557Z` (82 checks). The Priest then did not fire once in `blitzkrieg_vehicles` (`012529Z`):
    ordered to attack a squad 50 m ahead it drives up to it and fires its machine gun
    (`tmp_priest_fire`, run `012941Z`, three trials, not kept); its gun is now fired by its barrage
    (`013140Z`, 220 checks). Green as well: `weapon_production_pages` US (`004830Z`),
    `base_reinforcement_hq` US (`004944Z`), `ai_weapon_production` with the US AI (`005102Z`), 20
    starts (`005454Z`).
