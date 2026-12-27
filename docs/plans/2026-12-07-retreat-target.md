# Smart Retreat Revision 2 (the engine chooses the point) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use `running-a-plan` to implement this plan. Run every
> task to the end in one go; the Execution protocol below is the complete list of stops. Steps use
> checkbox (`- [ ]`) syntax for tracking. Do NOT use superpowers:executing-plans or
> superpowers:subagent-driven-development — both are banned (global rules §9, §10).

**Goal:** A retreat order's first decision is the nearest reinforcement point: the path preview and
the squad's first step lead there, with no correction afterwards.

**Architecture:** Hedgefire's engine module puts a routine in front of the engine's retreat target
choice (`WW2Mod.dll` 2.602, `0x10377E90`); the routine picks the nearest of the points that the smart
retreat's SCAR module publishes through two new SCAR functions, and leaves engineers (marked in their
squad data) and every game without published points to the stock choice. The SCAR rule stops turning
retreats and only publishes the points.

**Tech Stack:** x86 assembly assembled by Keystone into the engine module's `.hfcave` section
(`scripts/build-engine-dll.py`, `scripts/pe_patch.py`), SCAR (Lua 5.1), the RGD data builds
(`scripts/build-smart-retreat.js`), the runtime harness (`scripts/run-runtime-test.py`).

**Spec:** [docs/smart-retreat.md](../smart-retreat.md), "Revision 2: the engine chooses the point"
(approved by the owner on 2026-12-07, commit `27c042f`), with the engine facts in "The stock
behaviour" ("How the engine chooses").

## Execution protocol

Run every task and every step to the end without stopping. Do not report between tasks and do not ask
whether to continue. The only checkpoint:

1. **After Task 5** — the owner plays the `smart_retreat` manual scene and looks at what only a
   person sees: the path preview drawn when Retreat is pressed, and the squad's first steps. It must
   lead to the forward point at once, with no turn after the first moment.

Everything else is a ruling: decide it with the spec as the authority, record it in the Run record at
the end of this plan, keep going.

## Global constraints

- Start only after the owner's manual scenes of the batch of 2026-12-05 have ended (the owner's
  instruction of 2026-12-07); never build, deploy or start a test while a game runs.
- Read before acting: `AGENTS.md`, `README.md`, [smart-retreat.md](../smart-retreat.md),
  [base-reinforcement.md](../base-reinforcement.md) "The engine patch" (the build's rules: no
  relocated byte at a site, no absolute address in a routine, original bytes checked, the 2.602
  SHA-256), [runtime-testing.md](../runtime-testing.md), `scripts/templates/game-options.asm`
  (how the module registers SCAR functions) and `config/engine-patch.json`.
- Every chat message to the owner is Persian; every file, comment and commit is English.
- Commits go on `main`, staged by name; `python scripts/check-identity.py --tracked --git` prints
  `clean` first; the message ends with `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
- `docs/changes.md` changes in the same commit as the behaviour.
- Every gameplay change passes an in-game case that was seen failing first.
- Multiplayer: the choice runs in the simulation; no random numbers, no local-player state.
- Campaign missions keep the stock retreat: SCAR publishes nothing there, so the routine never
  chooses.

---

### Task 1: The case sees the first decision (red)

**Files:**
- Modify: `tests/runtime/cases/smart_retreat.scar`

- [x] **Step 1: A first-decision check after every retreat order.** Where the case orders a retreat
  (the two `Cmd_Retreat(groups[name])` calls, near lines 234 and 239), the case first removes the
  smart retreat rule (`Rule_Remove(Hedgefire_SmartRetreat_Tick)`, so only the engine's own choice is
  read), orders the retreat, samples every 0.125 s for 1 s and then adds the rule back exactly as the
  template adds it. Each sample, while `Squad_HasDestination(squad)`, reads
  `Squad_GetDestination(squad)`. Check, once per retreat, with the stage's expected target (the point
  the case already names in "is the team's nearest point", or the HQ for stages 4, 5 and 6a; 6a and
  6b are stage 6's two retreats, the house not converted and then converted):

```lua
TZ_Check(stage .. ": first decision heads for " .. expected,
	samples > 0 and worst <= reach,
	samples .. " samples, farthest destination " .. f(worst) .. " m from " .. expected
		.. " (" .. reach .. " m allowed)")
```

  where `worst` is the largest distance from any sampled destination to the expected target's
  position and `reach` is the expected target's reinforce radius plus its footprint, as the case's
  "stopped at" check already computes it (`reach`, line 299).
- [x] **Step 2: Stage 7 under the new rule.** "the smart retreat rule gives him no target"
  (`data.turned`, line 348) reads a turn the rule will no longer make; replace it with: his
  destination lies farther from the forward point than its radius (crew flight's edge target, not the
  point).
- [x] **Step 3: Run it on the current mod and watch it fail.**

```powershell
python scripts/run-runtime-test.py smart_retreat --race allies --enemy-race axis --ally-race allies --game-option SLOC=1 --win-condition zannihilate --timeout 900
```

  Expected: FAIL on "first decision heads for" in stages 1, 1b, 2, 2b, 3 and 6b (the engine's choice
  is the HQ); stages 4, 5 and 6a pass (their target is the HQ). Record the run id.

### Task 2: Engineers marked in their squad data

**Files:**
- Modify: `scripts/build-smart-retreat.js`, `config/smart-retreat.json`
- Output: the 11 engineer squad files under `workspace/Hedgefire/Data/attrib/sbps/`

- [x] **Step 1: The marker.** For each of the 11 engineer blueprints already listed in
  `config/smart-retreat.json`, the build repeats the first entry of `squad_retreat_ext`
  `retreat_building_types` as one more `unit_typeNN` (the engine reads `unit_type00`, `01`, ... until
  one is missing: `0x103A11D0`). A list holding one unit type twice is the routine's sign of an
  engineer; the stock matching (any shared type) is unchanged. Note the marker's meaning in the
  config's notes.
- [x] **Step 2: The check.** `node scripts/build-smart-retreat.js --check` fails unless every
  engineer squad carries exactly one repeated entry and no other squad file of the mod or the stock
  game has a repeated entry. Run `--write`, then `--check`. Expected: exit 0.

### Task 3: The engine routine and the two SCAR functions

**Files:**
- Create: `scripts/templates/retreat-target.asm`
- Modify: `config/engine-patch.json` (version raised), `scripts/build-engine-dll.py` (only if the
  table needs a data reservation it cannot already express), `scripts/test-build-engine-dll.py`

Engine facts the routine uses (read 2026-12-07; check each before relying on it):

| What | Where |
| --- | --- |
| Target choice, stdcall `(Squad*, ConstTarget*) -> al`, `ret 8` | `0x10377E90`; its first 6 bytes `55 8B EC 83 E4 F8` (no relocation): the hook site |
| Squad owner | `[squad + 0x4C]` (Player*) |
| Retreat ext info | `push squad; call [GetPropertyBagGroup(Squad)]`, then `0x10012910` with the PBG in `esi` returns `SquadRetreatExtInfo*`; its `retreat_building_types` vector at `+0x04` (begin) and `+0x08` (end), 4-byte unit type ids |
| A player's entities | `[Player::GetEntities]` (import `0x10403E3C`), then `ObservableContainer<Entity>` begin and end (imports, as `0x10377E00` calls them) |
| Alive and built | `[entity + 0x50]` bits 4 and 3 set (as `0x10377D00` tests) |
| Allied player | `0x10379700` with `eax` = the other player, `edi` = the squad's owner, `ebx` = `[world + 0x1C8]`, world = `[0x105D4CCC]`; returns 2 for an ally (as `0x10377F69`..`0x10377F7E` call it) |
| Positions | `[Squad::GetPosition]` (`0x104047A0`, returns by hidden pointer), `[Entity::GetPosition]` (`0x10404798`, returns a pointer) |
| Entity id | `[EntityController::GetID]` (`0x10404078`) on `[entity + 0x3C]` |
| Set the target | `[ConstTarget::Reset()]`, then `[ConstTarget::Reset(Entity*, 0x18)]`, as `0x10377FD7` |
| SCAR registration | binder `0x10028AA0` = `void f(Player*)` (as `Player_ClearPopCapOverride`, registered at `0x1006AA5E`); binder `0x1005EE40` = `void f(Entity*)` (as `Entity_Kill`, at `0x1005DD63`); registration import `0x10403244`, as `register_getters` in `game-options.asm` |

- [x] **Step 1: Write the failing build test.** In `scripts/test-build-engine-dll.py`, a test that the
  built module carries the hook at `0x10377E90` (a `jmp` to `retreat_target`) and the two names
  `Hedgefire_ClearRetreatPoints` and `Hedgefire_AddRetreatPoint` in its data section, and that the
  original 6 bytes are checked before the write. Run
  `./tools/engine-venv/Scripts/python.exe scripts/test-build-engine-dll.py`. Expected: the new test
  fails, the others pass.
- [x] **Step 2: The table.** In the module's data: 128 entries of `{Player* owner, unsigned id}` and a
  count. `Hedgefire_ClearRetreatPoints(player)` removes that player's entries and remembers the player
  as the current owner; `Hedgefire_AddRetreatPoint(entity)` appends `{current owner, the entity's
  id}` (ignored when the table is full or no clear came first). Both are plain C-convention routines
  the binders call as they call `Player_ClearPopCapOverride` and `Entity_Kill`.
- [x] **Step 3: The registration.** Register both functions at the end of the `Setup_` registration,
  after the five getters, copying the stock sequences of `Player_ClearPopCapOverride` and
  `Entity_Kill` (binder, binding pushed, registration on the registry, the temporary released).
- [x] **Step 4: The routine `retreat_target`.** At `0x10377E90`, `jmp retreat_target`. The routine,
  with every register kept for the stock path:
  1. table empty, squad null, owner null, or no retreat ext info: run the 6 replaced bytes and jump to
     `0x10377E96` (the stock choice);
  2. engineer (a unit type id appears twice in `retreat_building_types`): stock choice;
  3. for the owner and every allied player, every entity of the player that is alive and built and
     whose id is in the table with that player as owner: keep the one with the least squared distance
     from the squad (first found wins a tie);
  4. one found: `ConstTarget::Reset()` and `ConstTarget::Reset(entity, 0x18)` on the second argument,
     `mov al, 1`, `ret 8`; none: the stock choice.
- [x] **Step 5: Build and test.** `./tools/engine-venv/Scripts/python.exe scripts/build-engine-dll.py`
  then `--check`, then the tests of Step 1. Expected: all pass.

### Task 4: The SCAR module publishes the points

**Files:**
- Modify: `scripts/templates/smart-retreat.scar` (and its built copy through
  `node scripts/build-smart-retreat.js --write`)

- [x] **Step 1:** Each tick of `Hedgefire_SmartRetreat_Tick`, in a game with a win condition, for
  each player: the active points it owns (`Hedgefire_SmartRetreat_Active`, as
  `Hedgefire_SmartRetreat_Points` gathers them), compared by entity id with what was last published
  for that player; when they differ, `Hedgefire_ClearRetreatPoints(player)` and
  `Hedgefire_AddRetreatPoint(entity)` for each, in the engine's order of the player's entities.
- [x] **Step 2:** Remove the turning: `Hedgefire_SmartRetreat_Send`, the new-retreat detection and
  the "pressed again" follow-up (design steps 4 and 5). `Hedgefire_SmartRetreat_Points` and
  `Hedgefire_SmartRetreat_Team` stay for the Replacement Depot.
- [x] **Step 3:** If the engine module lacks the two functions (`DllName = WW2Mod`), log it once and
  publish nothing: the stock retreat stands.
- [x] **Step 4:** `node scripts/build-smart-retreat.js --check`; the Lua syntax check of the kit
  passes.
- [x] **Step 5: The retreat state's command filter** ([smart-retreat.md](../smart-retreat.md#the-engine-change),
  `scripts/templates/retreat-command.asm`). List every template that orders `Cmd_Retreat` to a point
  (`grep -n "Cmd_Retreat" scripts/templates/*.scar`). If one of them can order a squad that is
  already retreating (crew flight's last man of a team its player had retreated), the filter stays;
  otherwise it goes with its site. Record the ruling in the Run record.

### Task 5: Green, regressions, records

**Files:**
- Modify: `docs/smart-retreat.md` (Revision 2 "as built", Verification), `docs/base-reinforcement.md`
  (the engine patch table: the new site), `docs/changes.md` (the smart retreat row: "the path is
  right from the first moment", since 2026-12-07), `docs/roadmap.md` (row 6), this plan's boxes
- Deploy: `python scripts/manage.py deploy` when no game runs

- [x] **Step 1: Green.** Deploy, then `smart_retreat` for the four armies (the commands in the case's
  header, each with `--ally-race` of its army). Expected: every check passes, "first decision heads
  for" included.
- [ ] **Step 2: Regressions.** `crew_flight` (four armies), `base_reinforcement_hq`,
  `base_reinforcement_hold` and `ui_base_reinforcement` (US and Wehrmacht), `ai_weapon_production`
  (US against the Panzer Elite AI: the AI retreats through the routine), `options_replay` (both
  variants), `--boots 20`, the headless checks (`build-*.js --check`, `build-engine-dll.py --check`,
  `manage.py check`). Expected: no failure.
- [x] **Step 3: Records and commit.** Write the run ids into `docs/smart-retreat.md`, update the
  docs listed above, tick these boxes, then:

```powershell
python scripts/check-identity.py --tracked --git
git add -- scripts/templates/retreat-target.asm config/engine-patch.json scripts/test-build-engine-dll.py scripts/templates/smart-retreat.scar scripts/build-smart-retreat.js config/smart-retreat.json tests/runtime/cases/smart_retreat.scar docs workspace reports
git commit -F commit-retreat-target.txt
```

  (`commit-retreat-target.txt` written to the scratchpad first with the Write tool.)

  Message: "Let the engine choose a retreat's nearest point, so the path is right from the first
  moment".

- [ ] **Step 4: Checkpoint 1.** Start the manual scene for the owner
  (`python scripts/run-runtime-test.py --play smart_retreat --race allies --enemy-race axis --ally-race allies --win-condition zannihilate`)
  with a short Persian list of what to look at, and record what the owner reports.

## Run record

Rulings made while running, in order (`Ruling: <what> — <why> — <what it costs if wrong>`):

1. Ruling: the red run read stage 1 only — its first decision went 70.1 m from the forward point, to
   the HQ (run `20261207T204415Z`, the case on the build before the change with
   `--no-deployment-check`); the new check had used `data.samples` and `data.since`, which the speed
   check of the same stage uses too, so the stage stopped there; renamed (`firstSamples`,
   `firstWorst`, `firstSince`). The other stages are read on the new build — if wrong: a stage that
   would have passed before too, which costs nothing.
2. Ruling: an entity's id is the one `EntityController::GetID` gives (`[[controller + 0x48] + 0x2C]`),
   read the same way when a point is published and when a target is chosen — `WW2Mod.dll` has no
   game-id function of its own (`Entity_GetGameID` is the engine's), and one function on both sides
   keeps them equal; if wrong: nothing, the id is only compared with itself.
3. Ruling: a candidate must not be under construction (its extension 1 with +0x14 non-zero), as the
   stock test at 0x10377D00 asks — the SCAR list never asked it, so a Barracks being built could be
   chosen; if wrong: a point under construction waits until it is built.
4. Ruling: the SCAR rule publishes every player's points again at every tick (0.25 s), without
   comparing with the last publication — the module's table is not part of a saved game, and a
   loaded game is right again within a tick; it costs a few dozen engine calls a tick.
5. Ruling: at init, in every game, campaign missions too, SCAR clears each player's entries — the
   table outlives a game within one session, and a Player of a new game can sit at the address of one
   of an earlier game; cleared, no stale entry matches a current player.
6. Ruling (Task 4, Step 5): the retreat state's command filter stays — crew flight orders
   `Cmd_Retreat(group, edge)` (`scripts/templates/crew-flight.scar`) for the last man of a team its
   player may already have retreated, and without the filter that order would be swallowed.
7. Ruling: the engineer mark is a squad layer (`scripts/lib/smart-retreat.js`) applied by the five
   builds that write squads, as the other squad layers are — all 11 engineer squads are written by
   other builds; `build-smart-retreat.js --check` verifies them and that no other squad holds a type
   twice.
8. Ruling: the distance is measured on the ground (x and z), as a player reads "nearest"; the SCAR
   rule measured in three dimensions, which differs only on slopes.
9. Ruling: the SCAR module no longer carries the engineer list or the turn-away setting (`config`
   keeps the list for the mark).
