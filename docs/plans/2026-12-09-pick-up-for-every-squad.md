# Pick-up for Every Squad Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use `running-a-plan` to implement this plan. Run every
> task to the end in one go; the Execution protocol below is the complete list of stops. Steps use
> checkbox (`- [ ]`) syntax for tracking. Do NOT use superpowers:executing-plans or
> superpowers:subagent-driven-development — both are banned (global rules §9, §10).

**Goal:** Every squad of men picks weapons up, one weapon per man of its full strength who holds no
special weapon of his own: the machine gun and mortar crews, the towed guns' crews, the officers and
the gun capture crews of every army; the US sniper squads and the medics stay unable (row 4 of the
requests of 2026-12-07).

**Architecture:** The squad weapons layer (`scripts/lib/squad-weapons.js`) stops taking only squads
that can already pick up: it reads each squad's loadout, counts the men of its soldier rows (entities
of `ebps/races/<army>/soldiers`) less those whose own weapon is a sniper rifle or a flamethrower, or a
capture squad's crew row, and sets `can_pick_up` and `num_slots` from that; the rest of the layer
(Drop buttons, packages, companions) follows as for any squad it takes. Every build that writes a squad
file already applies the layer; the held weapon models follow the same scope, so the new soldiers'
animators get the weapon models.

**Tech Stack:** RGD data builds in Node (`scripts/build-squad-weapons.js` and the builds that apply its
layer), the animator build in Python (`scripts/build-held-weapon-models.py`), the runtime harness.

**Spec:** [docs/squad-weapons.md](../squad-weapons.md), "Decisions (owner, 2026-12-07)", "Measured for
the design (2026-12-09)" and "Design (approved 2026-12-09)" with the owner's answers.

## Execution protocol

Run every task and every step to the end without stopping. Do not report between tasks and do not ask
whether to continue. There is no checkpoint inside this plan: the owner plays the `squad_weapons`
manual scene with the other manual scenes of the requests of 2026-12-07.

Everything else is a ruling: decide it with the spec as the authority, record it in the Run record at
the end of this plan, keep going.

## Global constraints

- Read before acting: `AGENTS.md`, `README.md`, [squad-weapons.md](../squad-weapons.md),
  [held-weapon-models.md](../held-weapon-models.md), [runtime-testing.md](../runtime-testing.md).
- Never build, deploy or start a test while a game runs.
- Every chat message to the owner is Persian; every file, comment and commit is English.
- Commits go on `main`, staged by name; `python scripts/check-identity.py --tracked --git` prints
  `clean` first; the message ends with `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
- `docs/changes.md` changes in the same commit as the behaviour.
- Every gameplay change passes an in-game case that was seen failing first.
- The numbers of the spec: one slot per man; rank 5's soldier adds none; the US sniper squads
  (`sniper_squad`, `_sp_m07`, `_sp_reinforcement`) and the three medic squads never pick up.

## Review focus

1. A towed gun's crew ordered to pick up a weapon lying beside its gun: the crew walks with the gun or
   a man leaves it; either way the weapon must end in the squad and the gun keep its crew.
2. A capture squad formed by fewer men than its crew row (a two-man squad capturing an MG): it may
   hold up to its crew row; the case uses a full capture.
3. A squad that the rule leaves with no slot but that picks up in stock (a campaign commando sniper
   alone, the test flame squad): it must lose the pick-up, not return to its stock slots.
4. A crew's own gun entity in the loadout must not be taken for a soldier, neither by the layer's count
   nor by the held weapon models' list of soldier animators.
5. The crews' Drop buttons must find a free cell of their command cards; a crew whose card is full
   gets none of that role and is listed in the report.

## Files

- Modify: `config/squad-weapons.json` (a `pick_up` block), `scripts/lib/squad-weapons.js` (the rule),
  `scripts/build-squad-weapons.js`, `scripts/build-infantry-behaviour.js`,
  `scripts/build-weapon-production.js`, `scripts/list-held-weapon-facts.js` (the new `inScope`
  signature, soldier rows only).
- Rebuilt: every squad file the builds write, the held weapon models, their reports.
- Create: `tests/runtime/cases/squad_weapons_crews.scar`.
- Modify: `tests/runtime/play/squad_weapons.scar` (crews to try), `docs/squad-weapons.md`,
  `docs/held-weapon-models.md`, `docs/changes.md`, `docs/roadmap.md`.

### Task 1: The case, red on the current build

**Files:** Create `tests/runtime/cases/squad_weapons_crews.scar`.

- [x] **Step 1: Write the case.** Per tester race, each squad on a spot of its own near the start,
  fresh (its men its full strength), and `slots + 2` of the race's anti-tank ground weapon laid 3 m
  from it; every weapon's pick-up ordered (`Command_SquadEntity(..., SCMD_PickUpSlotItem, ...)`,
  queued); 40 s later the squad holds exactly `slots` and the rest lie on the ground. Squads and their
  slots (the rule over the data, scratch `pickup-rule.js`):
  - US: `soldiers/heavy_machine_gun_section` 3, `soldiers/mortar_section` 3,
    `soldiers/heavy_machine_gun_section_m2hb` 3, `vehicles/m1_57mm_at_squad` 3,
    `soldiers/command_platoon` 1; never: `soldiers/medic_squad` 0, `soldiers/sniper_squad` 0.
  - Wehrmacht: `soldiers/heavy_machine_gun_section` 3, `soldiers/mortar_section` 3,
    `soldiers/officer_squad` 1, `vehicles/50mm_pak38` 3, `vehicles/75mm_pak40` 5; never:
    `soldiers/medic_squad` 0, `soldiers/sniper` 0.
  - Panzer Elite: `soldiers/heavy_machine_gun_section` 3, `soldiers/mortar_section` 3,
    `soldiers/officer_squad` 1, `vehicles/50mm_pak38` 3, `soldiers/mortar_120mm_pe_section` 5;
    never: `soldiers/medic_squad` 0.
  - British: `soldiers/heavy_machine_gun_section` 3, `soldiers/mortar_section` 2,
    `soldiers/commando_hmg_squad` 3, `vehicles/cw_towed_at_squad` 3,
    `vehicles/25_pounder_artillery_squad` 3, `soldiers/mortar_4_2_inch` 4.
  - Every race: a capture: an enemy MG team's crew killed in one step, the race's line squad captures
    the gun (`Cmd_CaptureTeamWeapon`), and the capture squad that forms picks up as above (3).
  - Every race: the first crew of its list, after the pick-up, keeps its entities (its gun among them)
    and presses its anti-tank Drop button (`Cmd_Ability` with the cell the build reports): its
    weapons are on the ground within 6 m and it holds none.
- [x] **Step 2: Run it red** for the four races on the deployed build:
  `python scripts/run-runtime-test.py squad_weapons_crews --race <race> --timeout 900`.
  Expected: every crew, officer and capture squad holds 0 (fails), the never squads hold 0 (pass);
  the Drop steps fail (no button).

### Task 2: The rule in the layer

**Files:** `config/squad-weapons.json`, `scripts/lib/squad-weapons.js`, the callers above.

- [x] **Step 1: Config.** `pick_up`: `soldiers` (the soldier entity folder pattern), `special`
  (`path`: `sniper|flame_throwers`, `name`: `sniper|flame|flamm`, case-insensitive), `never` (the six
  squads), notes; `expect.squads` set to the stock squads the new rule takes.
- [x] **Step 2: Layer.** Export `soldierRows(data)` (rows naming an entity of the soldiers pattern),
  `slotsFor(relative, data)` (null for a squad of `never` or one with neither soldier rows nor exactly
  one crew row; else the men less the special ones, or the crew row's `max`), and
  `inScope(relative, data)` = `slotsFor > 0`, or `slotsFor === 0` while the squad picks up in stock
  (the layer then sets 0 slots and adds no Drop button). `apply` sets `can_pick_up` true (false at 0
  slots) and `num_slots`; the report entry records both before and after. `fullStrength` gives way to
  `slotsFor` (rank 5's soldier still adds none, `capacity.veterancy_soldier`).
- [x] **Step 3: Callers.** `inScope(relative, data)` in `build-squad-weapons.js`,
  `build-infantry-behaviour.js`, `build-weapon-production.js`, `list-held-weapon-facts.js`; the facts
  list reads soldier rows only.
- [x] **Step 4: Rebuild** in the kit's order (`run-all-checks.sh` order): veterancy, garrison repair,
  Elite Mortar, Blitzkrieg weapons, squad weapons, infantry behaviour, weapon production, then every
  `--check`. Expected: every check passes; the report's squads match the scratch rule (274 squads);
  the 79 squads of before keep their slots but the six the scratch run named.

### Task 3: The held weapon models of the new soldiers

- [x] **Step 1:** `python scripts/build-held-weapon-models.py --write` then `--check`, and its unit
  tests (`python -m unittest discover -s scripts/tests` or the kit's command); new animators listed in
  its report; any animator it cannot resolve is a ruling recorded here.

### Task 4: Green, regressions, the look

- [x] **Step 1: Deploy** (`python scripts/manage.py deploy`), no game running.
- [x] **Step 2: Green:** `squad_weapons_crews` for the four races.
- [x] **Step 3: Regressions:** `squad_weapons_capacity`, `squad_weapons_drop`, `ui_squad_weapons` (four
  races each), `crew_flight` (four races), `held_heavy_machine_guns` (US), `blitzkrieg_weapons` (US).
- [x] **Step 4: Look:** captures of a crewman, an officer and a gun crewman holding a picked weapon (the
  weapon shows in their hands).

### Task 5: Docs, the manual scene, commit

- [x] **Step 1:** `docs/squad-weapons.md` (as built, verification), `docs/held-weapon-models.md` (the
  animators), `docs/changes.md`, `docs/roadmap.md` row 4.
- [x] **Step 2:** `tests/runtime/play/squad_weapons.scar`: an MG team, a towed anti-tank gun, an officer
  where the army has one, and an enemy MG left without its crew to capture, each with weapons lying
  beside it.
- [x] **Step 3: Commit.**

## Run record

Rulings and results, in the order made.

1. Asked before the build (2026-12-09), after the capture probe: the towed guns' own crews pick up too
   (the owner: yes, as the crews that capture the same guns do). The scope became every squad of
   `sbps/races/<army>` whose loadout names soldiers, or one crew row, not only the soldiers folders.
2. Ruling: the medics are not made in the case. The engine makes no medic squad from a script outside
   an Aid Station (run `20261209T172430Z`); they are out of scope, so their stock files are untouched,
   which the build's check holds. Cost if wrong: none in game; a medic squad's pick-up is stock.
3. Ruling: the case captures a towed PaK 38, not a machine gun. A carried gun whose crew was killed in
   one step was on the ground in some runs and gone in others (runs `20261209T173455Z`, `173808Z`,
   `173944Z`); a towed gun stays.
4. Ruling: a squad without an ability list (13 crews: howitzers, the British 25-pounder and mortar
   sections, the Bofors, campaign crews) gets the stock `squad_ability_ext` (its template file) for its
   Drop buttons, as every other squad lists one.
5. Ruling: Blitzkrieg's four crew blueprints (82nd paratroopers, the Panzer Elite camouflaged crews,
   the British 2-inch and 4.2-inch mortar crews) are written by `build-held-weapon-models.py` from
   Blitzkrieg's archives with the weapons' models; `copy-blitzkrieg-art.py` copies what they list, not
   them (`config/blitzkrieg-copies.json` `art.held_blueprints`). Without it their men would hold a
   picked weapon unseen, the defect of 2026-12-02.
6. Ruling: the US machine gunners' blueprint, which the motion tree writes with Blitzkrieg's carried
   guns, takes the soldier's models on that text (one file); the US Lieutenant, whose animator has the
   spotter's carbine (`own_weapons`), gets it and the shops' weapons in one override. The test that
   called a soldier in both lists a failure now holds the merge.
7. Ruling: the campaign's four La Fiere paratrooper squads keep their stock pick-up (none)
   (`pick_up.unseen`). Their animators are only in `DLC2Data.sga`, which the held models build does
   not read, so a weapon they picked up would not show in their hands. Whether an override in
   Hedgefire's data would reach the DLC2 module, which mounts that archive itself, was not measured.
   Cost if wrong: four campaign squads cannot pick up, as in the stock game.
8. Ruling: a squad bound to a stationary gun (`team_weapon_type` `tp_stationary`) keeps its stock
   pick-up: the British mortar section, given two slots, took none of five PIATs 3 m away (run
   `20261209T180733Z`); 26 squads (the British mortar emplacements, the 88 mm Flak, the Bofors, the
   Flakvierling and their capture squads). Cost if wrong: those crews still cannot pick up.
9. The 4.2-inch team took 3 of 4 in the case's first layout; `probe_mortar_pickup` (run
   `20261209T182007Z`) found 4 of 6 within 10 s in the open: some PIATs lay out of reach at its spot.
   The case's squads stand three to a row since.
10. `build-elite-mortar.js` has no check mode: run as a dry check it wrote its squad with the new
    layer while a test batch ran, and the next run's deployment check refused; the file and its
    manifest were restored from Git and rebuilt in order.
11. Ruling: `squad_weapons_crews` and `squad_weapons_drop` lay a weapon beside a man of the squad and
    run from the fixed start (`SLOC=1`). Weapons laid a few metres off lay beyond a fence or hedge at
    some spots and starts (the PaK 40 beside a wall, `20261209T183711Z`; the drop case's first type
    from the south-western start, `190745Z` to `194124Z`, unrelated to this change: nothing of those
    squads, their animators or the drop rule had changed). Recorded in runtime-testing.md.
12. Results: `squad_weapons_crews` red on the build before (`20261209T174418Z` US, `174256Z`
    Wehrmacht, `174542Z` Panzer Elite, `174856Z` British) and green after (final form `200059Z`,
    `200246Z`, `200421Z`, `200554Z`); the regressions of Task 4 green (squad-weapons.md, Verification
    (2026-12-09)); every headless check green; the held models' tests 70 of 70; the weapons seen in
    the crews' hands (held-weapon-models.md, The crews (2026-12-09)).
