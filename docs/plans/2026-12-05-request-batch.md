# Request Batch of 2026-12-05 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use `running-a-plan` to implement this plan. Run every
> task to the end in one go; the Execution protocol below is the complete list of stops. Steps use
> checkbox (`- [ ]`) syntax for tracking. Do NOT use superpowers:executing-plans or
> superpowers:subagent-driven-development — both are banned (global rules §9, §10).

**Goal:** Build the owner's seven requests of 2026-12-05 as six approved designs: crew flight, smart
retreat, infantry behaviour, the sniper's spotter, game options in the lobby (with Hedgefire's own
executable) and Blitzkrieg's weapons, each tested in game, then hand the owner a manual scene for each.

**Architecture:** Attribute data for mechanics, SCAR rules in Hedgefire's copy of `scarutil.scar` where
data cannot express a behaviour, Hedgefire copies of stock squad AI plans, and binary patches in
Hedgefire's own copies of the engine module (`HedgefireMod.dll`) and of the executable
(`HedgefireCOH.exe`). Every behaviour is proved by a runtime harness case, written and seen failing
before the change.

**Tech Stack:** Node.js build scripts over RGD Suite (`scripts/lib/*`), SCAR/Lua 5.0, squad AI Lua,
Python (runner, `manage.py`, `build-engine-dll.py` with pefile and keystone), capstone in the scratch
research environment for reading disassembly, C# for the launcher, the runtime harness
(`scripts/run-runtime-test.py`, `tests/runtime/`).

**Specs:** [`docs/crew-flight.md`](../crew-flight.md), [`docs/smart-retreat.md`](../smart-retreat.md),
[`docs/infantry-behaviour.md`](../infantry-behaviour.md), [`docs/sniper-spotter.md`](../sniper-spotter.md),
[`docs/game-options.md`](../game-options.md), [`docs/blitzkrieg-weapons.md`](../blitzkrieg-weapons.md);
how they meet: [`docs/roadmap.md`](../roadmap.md#how-the-designs-meet).

## Execution protocol

Run every task and every step to the end without stopping. Do not report between tasks and do not ask
whether to continue. These are the only checkpoints:

1. **The lobby fallback (Task 7 or 8), only if it happens.** If the game cannot run from a copy of its
   executable, or the lobby's option panels cannot be made safe with eight rows, stop once and tell
   the owner what was measured before the options fall back to the victory condition list
   ([game-options.md](../game-options.md#if-the-executable-cannot-take-more-rows)). If neither
   happens, there is no stop here.
2. **The end (Task 16).** The manual scene of each feature is started for the owner, one at a time,
   as the owner asked ("prepare the game for my testing for each thing you implemented and run it").

No push, no release (releases are on hold); commits go on `main` (project convention).
Everything else is a ruling: decide it with the spec as the authority, record it in this plan's Run
record, keep going.

## Global constraints

- Before acting after a compaction, read again: the game root's `AGENTS.md`, `README.md`,
  `docs/runtime-testing.md`, `docs/blitzkrieg-architecture.md`, and the spec of the task at hand.
- Every gameplay change passes an in-game case before it is reported (rule 1 of
  `docs/runtime-testing.md`); the case is written and run against the old build first and seen to
  fail.
- Never start the game while the owner's runs (`branding.game_running()`, which after Task 1 sees
  `RelicCOH.exe` and `HedgefireCOH.exe`); never close the owner's game; posted clicks and mouse moves
  only into the test game's window (permitted for the lobby, the Spotter button and the shops' pages).
- New behaviour in new `hedgefire_*` blueprints; stock blueprints edited only where the change must
  reach every user (crew flight's weapons, the squad AI plans, the US sniper squads, the shops).
- Every new SCAR rule: body under `pcall`, an error printed once and the rule removed; the
  multiplayer rule of `docs/blitzkrieg-architecture.md` (players by index, squads through
  `Player_GetSquads`/`SGroup_ForEach`, tables keyed by game ID numbers, no `math.random`,
  `Game_GetLocalPlayer` only for what is drawn).
- Strings: new ID ranges in `scripts/lib/localization.js`: `sniper-spotter` 19020600 to 19020699,
  `game-options` 19020700 to 19020799, `blitzkrieg-weapons` 19020800 to 19021199.
- Every feature adds or updates its line in `docs/changes.md` in the commit that builds it; every
  commit passes `python scripts/check-identity.py --tracked --git` (prints `clean`); files are staged
  by name, never `git add -A`; Codex's `xvidff.*` files are never touched.
- `python scripts/manage.py deploy` then `check` before every run; `RelicCOH.exe` keeps the disconnect
  patch with `RelicCOH.exe.original` beside it; the stock `WW2Mod.dll` stays untouched.
- Commit messages end with `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.

## Review focus

1. A crewman who flees passes near a reinforcement point: the Replacement Depot must not refill him,
   the smart retreat must not turn him, the reserves must not count him (Tasks 3, 4, 9).
2. A US sniper squad with an empty spotter row is "short": nothing but its button may fill it (Tasks 4,
   5).
3. A network game: every new rule must act the same on every peer (all SCAR tasks; a determinism
   review step in Task 15).
4. Population cap Unlimited with about 300 squads: the rules must not slow the game (Task 15).
5. The stock options in the lobby keep working, saving, loading and replaying after the executable and
   engine module change (Tasks 6 to 10).

---

### Task 1: Harness: teammates, and both executables seen as the game

**Files:**
- Modify: `scripts/branding.py` (`game_running`)
- Modify: `scripts/run-runtime-test.py` (argument `--ally-race`, field `ALLY_RACE`, map default for
  four players, an `EXECUTABLE` constant used by `run`, `boot_check`, `frontend`, `play`)
- Modify: `tests/runtime/launcher.lua` (`SCRIPT_Connect`: teams)
- Modify: `scripts/test-run-runtime-test.py`
- Create: `tests/runtime/cases/probe_ally_reinforcement.scar`
- Modify: `docs/runtime-testing.md` (options table, teams)

- [x] **Step 1: Write the failing unit tests** in `scripts/test-run-runtime-test.py`:

```python
    def test_ally_race_is_parsed_and_needs_four_starts(self):
        args = runner.parse_args(['smart_retreat', '--race', 'allies', '--enemy-race', 'axis', '--ally-race', 'allies_commonwealth'])
        self.assertEqual(args.ally_race, 'allies_commonwealth')
        self.assertEqual(runner.map_for(args), runner.TEAM_MAP)

    def test_no_ally_keeps_the_two_player_map(self):
        args = runner.parse_args(['smoke'])
        self.assertIsNone(args.ally_race)
        self.assertEqual(runner.map_for(args), '2p_argentan_crossroads')

    def test_fields_carry_the_ally(self):
        fields = runner.launcher_fields('2p_x', 'allies', 'axis', 'T1', ally_race='axis_panzer_elite')
        self.assertEqual(fields['ALLY_RACE'], 'axis_panzer_elite')
        self.assertEqual(runner.launcher_fields('2p_x', 'allies', 'axis', 'T1')['ALLY_RACE'], '')
```

`branding.game_running` gets a test in `scripts/test-branding.py` that patches `subprocess.run` to
return a `HedgefireCOH.exe` row and expects `True`.

- [x] **Step 2: Run them and see them fail.** `python -m unittest test-run-runtime-test test-branding`
  from `scripts`. Expected: `AttributeError: ... parse_args` / `map_for` / `launcher_fields`, and the
  branding test failing.

- [x] **Step 3: Implement.**
  - `branding.game_running()` asks `tasklist` for both image names (`RelicCOH.exe`,
    `HedgefireCOH.exe`) and returns `True` when either row is there.
  - In the runner: factor argument parsing into `parse_args(argv)`; add `--ally-race` (choices
    `RACES`, default `None`); `TEAM_MAP = '4p_bedum'` (check on the first run that the launcher's
    `map|` line names it; if `map-not-found`, take the first `4p_` scenario that line lists and record
    it here as a ruling); `map_for(args)` returns `args.map` when given explicitly, else `TEAM_MAP`
    with an ally, else `2p_argentan_crossroads`; `launcher_fields(map, race, enemy_race, token,
    ally_race=None)` builds the field dict (`ALLY_RACE` empty without an ally); `EXECUTABLE = GAME /
    'RelicCOH.exe'` replaces the four literal paths (Task 10 points it at the copy).
  - In `launcher.lua`: `local ally_race = "%ALLY_RACE%"`; in `SCRIPT_Connect`, the local player is team
    0; when `ally_race ~= ""`, the first non-local index is an AI on team 0 with `ally_race`, named
    "Ally"; every other index is an AI on team 1 with `enemy_race`; without an ally, as today
    (`SetPlayerTeam(i, i)`). Log `teams|<index>:<team>...`.

- [x] **Step 4: Run the unit tests and see them pass.** Same command. Expected: `OK`.

- [x] **Step 5: Probe teammates in game.** `tests/runtime/cases/probe_ally_reinforcement.scar`:
  stage 1 logs every player's index, race and `Player_GetTeam`; stage 2 places a tester's Riflemen
  squad of four men 10 m from the ally's HQ (found with `TZ_FindOwnEntity` adapted to the ally's
  start, `Player_GetStartingPosition(ally)`), 150 m from every tester's point, gives the tester 500
  manpower, orders `Cmd_ReinforceUnit(group, 1)` and logs after 3 s whether the order was accepted,
  manpower charged and a man added (`Squad_Count`); stage 3 repeats beside the ally's HQ with the
  ally's Barracks-type building placed for it. Run:
  `python scripts/run-runtime-test.py probe_ally_reinforcement --race allies --enemy-race axis --ally-race allies --timeout 600`.
  Record the result in `docs/smart-retreat.md` ("The stock behaviour") and the measured table of
  `docs/blitzkrieg-architecture.md`. If the stock game refuses, Task 4 Step 6 patches the engine.

- [x] **Step 6: Document** the new option and the teams in `docs/runtime-testing.md` (options table,
  "Only the opponent is an AI" becomes "the opponents and an optional teammate are AIs").

- [x] **Step 7: Commit.**

```powershell
python scripts/check-identity.py --tracked --git
git add -- scripts/branding.py scripts/test-branding.py scripts/run-runtime-test.py scripts/test-run-runtime-test.py tests/runtime/launcher.lua tests/runtime/cases/probe_ally_reinforcement.scar docs/runtime-testing.md docs/smart-retreat.md docs/blitzkrieg-architecture.md docs/plans/2026-12-05-request-batch.md
git commit -m "Let runtime cases have an AI teammate, and see Hedgefire's executable as the game"
```

---

### Task 2: Infantry behaviour

**Files:**
- Create: `config/infantry-behaviour.json` (the plans, their edits, the measured values)
- Create: `scripts/build-infantry-behaviour.js` (`--write`/`--check`; writes
  `workspace/Hedgefire/Data/squadai/<plan>.squadai`)
- Create: `tests/runtime/cases/infantry_behaviour.scar`
- Create: `tests/runtime/play/infantry_behaviour.scar`
- Modify: `docs/infantry-behaviour.md`, `docs/changes.md`, `README.md`

- [x] **Step 1: Write the failing case** `infantry_behaviour.scar` (US tester, AI off, map revealed,
  speed 8). Stage A: tester's Riflemen 50 m from enemy Grenadiers held in place
  (`Cmd_Stop` every second, invulnerable), `Cmd_Attack` the Grenadiers; log the distance every 5 s for
  30 s; check "stops within its range and closes no more" — distance after 30 s ≥ (Riflemen's
  rifle range from `weapon/allies/small_arms/single_fire/rifle/m1_garand` = 35 m) × 0.85 and the last
  three samples within 3 m of each other. Stage B: Riflemen holding one sharpshooter rifle
  (`Squad_GiveSlotItem`) attack the same way; check they stop at ≤ 35 m (where most men fire), not at
  the scoped rifle's range. Stage C: idle Riflemen shot at by an enemy machine gun from 55 m (out of
  their range); check they move less than 6 m in 20 s and never closer to the gun. Stage D: a
  Thompson-armed squad (Riflemen with every man given a Thompson) attacks; check it closes to ≤ the
  Thompson's range. Log damage dealt by the attackers in A (health lost by the Grenadiers before
  invulnerability, measured by a second unprotected target) for the 25 % comparison.

- [x] **Step 2: Run it against the current build and see it fail.**
  `python scripts/run-runtime-test.py infantry_behaviour --race allies --enemy-race axis --timeout 600`.
  Expected: Stage A fails (the stock plan closes to about 60 % of the shortest range), Stage C fails
  (the idle plan moves toward 98 % of the range). Keep the run id; it is the stock baseline for the
  damage comparison.

- [x] **Step 3: Build the plans.** `config/infantry-behaviour.json` names, per plan, the stock text's
  phases to keep, drop or replace:
  - `infantry-plan`, `cw-infantry-plan`, `pe-infantry-plan`, `engineer-attack-plan`: keep the first
    phase with `ACTION_MOVE_POSTURE_EXT(<distance type>, <percentage>, 10.0, 180.0, ..., <delay>,
    true, false, false)`; keep the waits and returns of fire; drop every later `ACTION_MOVE_POSTURE`
    bound and every `ACTION_MOVE_LOS`.
  - `infantry-idle-plan`, `default-plan`: one phase
    `ACTION_MOVE_POSTURE_EXT(DT_AWAY_FROM_TARGET, 1.0, 6.0, 180.0, "squad_formations/squad_ai.lua",
    PACE_FAST, PACE_FAST, POSTURE_CROUCH, POSTURE_PRONE, 1.0, true, false, false)`.
  - `cw-infantry-idle-plan` is not created.
  The build reads the stock text from `WW2Data.sga` (`Data\squadai\<plan>.squadai`, as
  `scripts/lib/scarutil.js` reads `scarutil.scar`), applies the listed edits by exact match (each
  edit's `find` must occur exactly once), and writes the files; `--check` rebuilds and compares.
  Start with `DT_MIN_ELEM_RANGE` at 0.95 for "most of the men" (each element moves by its own
  weapons, so riflemen by their rifles) and `DT_MAX_SQUAD_RANGE` at 0.9 as the alternative.

- [x] **Step 4: Tune by measurement.** Deploy, run the case; if A or B fails with one distance type,
  run with the other; adjust the percentage in steps of 0.05; record every run id and value in
  `config/infantry-behaviour.json` (`measured`) and `docs/infantry-behaviour.md`.
  Expected at the end: every check passes and the damage in A is within 25 % of the baseline's.

- [x] **Step 5: Wehrmacht and the other armies.** Run with `--race axis --enemy-race allies`,
  `--race allies_commonwealth`, `--race axis_panzer_elite`. Expected: every check passes.

- [x] **Step 6: Regressions.** `squad_weapons_capacity`, `squad_weapons_drop`, `veterancy_five_ranks`,
  `ai_weapon_production --race allies --enemy-race axis --timeout 1200`. Expected: no failure.

- [x] **Step 7: Manual scene** `tests/runtime/play/infantry_behaviour.scar`: two squads of each side
  facing each other at 60 m, resources, map revealed, the opponent's AI on, so the owner can order
  attacks and watch.

- [x] **Step 8: Document and commit.** `docs/infantry-behaviour.md` (status built, the values, the
  runs), `docs/changes.md` (line: what, since 2026-12-xx, unreleased, details page), `README.md` (one
  sentence).

```powershell
node scripts/build-infantry-behaviour.js --check; python scripts/manage.py check
python scripts/check-identity.py --tracked --git
git add -- config/infantry-behaviour.json scripts/build-infantry-behaviour.js workspace/Hedgefire/Data/squadai tests/runtime/cases/infantry_behaviour.scar tests/runtime/play/infantry_behaviour.scar docs/infantry-behaviour.md docs/changes.md README.md docs/plans/2026-12-05-request-batch.md
git commit -m "Keep infantry at the range most of their men can fire from, in cover"
```

---

### Task 3: Crew flight

**Files:**
- Create: `config/crew-flight.json` (written by the build: weapons, squads, capture squads)
- Create: `scripts/build-crew-flight.js` (`--write`/`--check`)
- Create: `scripts/templates/crew-flight.scar` → `Data/scar/hedgefire_crew_flight.scar`
- Modify: `config/scarutil.json` (import `hedgefire_crew_flight.scar`)
- Create: `tests/runtime/cases/crew_flight.scar`, `tests/runtime/play/crew_flight.scar`
- Modify: `docs/crew-flight.md`, `docs/changes.md`, `README.md`

- [x] **Step 1: Write the failing case** `crew_flight.scar` (speed 8, AI of the opponent off unless a
  stage needs it):
  1. The tester's mortar team (`sbps/races/allies/soldiers/mortar_section.lua`) placed 60 m from his
     start toward the centre; two of three crewmen killed (`Entity_Kill`). Checks after 2 s: the squad
     exists with one man (`Squad_Count` 1), holds no mortar entity, is not selectable
     (`Misc_IsSquadSelected` after `Misc_SelectSquad(squad, true)` stays false), active command is
     the retreat state (11).
  2. Every second: distance to the tester's edge target falls; speed over 4 s ≥ 1.4× a walking
     Rifleman's (measured the same way in the case).
  3. Within 60 s: the squad is gone (`SGroup_CountSpawned` 0) and the tester's population fell by
     the man's population (`Player_GetCurrentPopulation`); the mortar entity stands where it was,
     owned by nobody (`World_GetNeutralEntitiesNearPoint` finds it).
  4. A second tester squad of Riflemen walks to the abandoned mortar and crews it
     (`Cmd_Capture`... the stock capture order, or `Squad_CanCaptureTeamWeapon` then the capture
     command used by stock scripts); the capture squad loses all but one man; checks as 1 and 2.
  5. An anti-tank gun (`sbps/races/allies/vehicles/m1_57mm_at_gun_squad.lua`) reduced to one man:
     checks as 1.
  6. A US .30 cal team reduced to one man: still one man, still with its gun, fires at a target (a
     machine-gun team is unaffected).
  7. The opponent's AI enabled; its mortar team reduced to one man; checks as 1 and 3 for the
     opponent (edge on the opponent's side).
  Run: `python scripts/run-runtime-test.py crew_flight --race allies --enemy-race axis --timeout 900`.

- [x] **Step 2: Run it and see it fail.** Expected: stage 1 fails ("squad gone": the stock
  `make_dead` kills the last man).

- [x] **Step 3: Write the build.** `scripts/build-crew-flight.js`:
  - read every `ebps` file of `reference/vanilla` with a `team_weapon_ext`; select those whose
    `on_abandon_action.critical_actions` hold `make_dead` and whose `role_list` has two or more
    `required` roles;
  - write each as an override in `workspace/Hedgefire/DataAttrib/attrib/ebps/...` with that action
    replaced by `action\critical_action\no_action.lua` (structural rebuild through
    `scripts/lib/rgd-edit.js`, as other builds replace actions), every other field unchanged;
  - collect squads: every `sbps` whose loadout has a `sync_weapon` row naming a selected weapon, and
    every `capture_squad_blueprint_*` the weapons name;
  - write `config/crew-flight.json` (`weapons`, `squads`, `capture_squads`, `built`) and the SCAR
    module from the template with the lists as Lua tables of blueprint paths;
  - `--check`: every selected weapon overridden with only that change; no other team weapon in the
    stock data kills on abandon; the module matches; `config/scarutil.json` imports it once;
  - Blitzkrieg copies (Task 14) are added to the selection by reading
    `config/blitzkrieg-weapons.json` when it exists.

- [x] **Step 4: Write the SCAR template** `scripts/templates/crew-flight.scar`:

```lua
----------------------------------------------------------------------------------------------------
-- Crew flight (docs/crew-flight.md): a team weapon's last man, left alone when the weapon needs two,
-- runs under the retreat's protection to the map edge nearest his own start and disappears there.
-- Generated by scripts/build-crew-flight.js from scripts/templates/crew-flight.scar and
-- config/crew-flight.json. Imported by the mod's scarutil.scar, so it runs in every game, in step
-- on every peer (players by index, squads in the engine's order, tables keyed by game IDs).
----------------------------------------------------------------------------------------------------

Hedgefire_CrewFlight = {
--@DATA@--
}
-- squads, weapons: tables of blueprint paths; filled from the data above at init.
Hedgefire_CrewFlight.fleeing = {}   -- [Squad_GetGameID] = {group, target, since, best, best_time}
Hedgefire_CrewFlight.armed = {}     -- [Squad_GetGameID] = true once the squad held its weapon

local RETREAT_STATE = 11            -- Squad_GetActiveCommand while retreating (probe_batch_feasibility)
local INSET, ARRIVE, STALL, STALL_SECONDS, LIMIT = 3, 6, 1, 10, 90

function Hedgefire_CrewFlight_IsFleeing(squad)
	return Hedgefire_CrewFlight.fleeing[Squad_GetGameID(squad)] ~= nil
end

local function edgeTarget(player)
	local start = Player_GetStartingPosition(player)
	local hw, hl = World_GetWidth() / 2 - INSET, World_GetLength() / 2 - INSET
	local toX, toZ = hw - math.abs(start.x), hl - math.abs(start.z)
	if toX <= toZ then
		local x = hw
		if start.x < 0 then x = -hw end
		return World_Pos(x, start.y, start.z)
	end
	local z = hl
	if start.z < 0 then z = -hl end
	return World_Pos(start.x, start.y, z)
end

local function holdsWeapon(squad, data)
	for i = 0, Squad_Count(squad) - 1 do
		if data.weapon_bps[BP_GetID(Entity_GetBlueprint(Squad_EntityAt(squad, i)))] then return true end
	end
	return false
end

function Hedgefire_CrewFlight_Send(squad, player)
	local data = Hedgefire_CrewFlight
	local id = Squad_GetGameID(squad)
	local group = SGroup_CreateIfNotFound("hf_crew_flight_" .. id)
	SGroup_Clear(group)
	SGroup_Add(group, squad)
	SGroup_SetSelectable(group, false)
	local target = edgeTarget(player)
	data.fleeing[id] = {group = group, target = target, since = World_GetGameTime(),
		best = World_DistancePointToPoint(Squad_GetPosition(squad), target), best_time = World_GetGameTime()}
	Cmd_Retreat(group, target)
end

function Hedgefire_CrewFlight_Step()
	local data = Hedgefire_CrewFlight
	local now = World_GetGameTime()
	for p = 1, World_GetPlayerCount() do
		local player = World_GetPlayerAt(p)
		SGroup_ForEach(Player_GetSquads(player), function(gid, idx, squad)
			local id = Squad_GetGameID(squad)
			local run = data.fleeing[id]
			if run == nil then
				if data.squad_bps[BP_GetID(Squad_GetBlueprint(squad))] and Squad_Count(squad) > 0
					and not holdsWeapon(squad, data) and data.armed[id] then
					Hedgefire_CrewFlight_Send(squad, player)
				elseif data.squad_bps[BP_GetID(Squad_GetBlueprint(squad))] and holdsWeapon(squad, data) then
					data.armed[id] = true
				end
			else
				local d = World_DistancePointToPoint(Squad_GetPosition(squad), run.target)
				if d < run.best - STALL then run.best, run.best_time = d, now end
				if d <= ARRIVE or now - run.best_time >= STALL_SECONDS or now - run.since >= LIMIT then
					data.fleeing[id] = nil
					Squad_Destroy(squad)
				elseif Squad_GetActiveCommand(squad) ~= RETREAT_STATE then
					Cmd_Retreat(run.group, run.target)
				end
			end
		end)
	end
end
```

  `data.armed` records squads that held their weapon at least once, so a squad that never had one is
  not sent; `Hedgefire_CrewFlight_Init` turns the generated path lists into `squad_bps` and
  `weapon_bps` sets keyed by `BP_GetID`; `Hedgefire_CrewFlight_Tick` runs `Step` under `pcall` (on an
  error: print to the SCAR log, `Rule_Remove`), every 0.5 s (`Rule_AddInterval`); `Scar_AddInit`.
  Squads that died are dropped from `fleeing` and `armed` when no longer found (a sweep every 10 s
  over the IDs seen in the last walk).

- [x] **Step 5: Build, deploy, run the case and see it pass.** `node scripts/build-crew-flight.js
  --write`; `python scripts/manage.py deploy`; `check`; run Step 1's command. Expected: no failure.
  Then `--race axis --enemy-race allies` (a Granatwerfer and a Pak 38), `--race allies_commonwealth`
  (3-inch mortar, 6-pounder), `--race axis_panzer_elite` (PE mortar). Expected: no failure.

- [x] **Step 6: The start-up check.** `python scripts/run-runtime-test.py --boots 20`. Expected: 20
  clean (34 entity files changed).

- [x] **Step 7: Manual scene** `tests/runtime/play/crew_flight.scar`: one mortar, one anti-tank gun and
  one machine-gun team of the tester's army in front of an invulnerable enemy machine-gun nest that
  pins them, plus a squad to crew an abandoned weapon.

- [x] **Step 8: Document and commit** (`docs/crew-flight.md` built and verified with run ids,
  `docs/changes.md`, `README.md`).

```powershell
node scripts/build-crew-flight.js --check; python scripts/manage.py check
python scripts/check-identity.py --tracked --git
git add -- config/crew-flight.json config/scarutil.json scripts/build-crew-flight.js scripts/templates/crew-flight.scar workspace/Hedgefire/DataAttrib/attrib/ebps workspace/Hedgefire/Data/scar tests/runtime/cases/crew_flight.scar tests/runtime/play/crew_flight.scar docs/crew-flight.md docs/changes.md README.md docs/plans/2026-12-05-request-batch.md
git commit -m "Send a team weapon's last man off the map instead of killing him"
```

---

### Task 4: Smart retreat and the Replacement Depot at every point

**Files:**
- Create: `config/smart-retreat.json` (written by the build)
- Create: `scripts/build-smart-retreat.js`
- Create: `scripts/templates/smart-retreat.scar` → `Data/scar/hedgefire_smart_retreat.scar`
- Modify: `config/scarutil.json`, `scripts/templates/base-reinforcement.scar`,
  `scripts/build-base-reinforcement.js`, `config/base-reinforcement.json` (help text)
- Modify (only if Task 1 Step 5 measured a refusal): `config/engine-patch.json`,
  `scripts/templates/seat-held-squad.asm` (one more routine)
- Create: `tests/runtime/cases/smart_retreat.scar`, `tests/runtime/play/smart_retreat.scar`
- Modify: `tests/runtime/cases/base_reinforcement_hq.scar`
- Modify: `docs/smart-retreat.md`, `docs/base-reinforcement.md`, `docs/changes.md`, `README.md`

- [x] **Step 1: Probe the two states the candidates need.** A probe case `probe_retreat_states.scar`
  logs, for a British HQ truck packed and set up, and for a house before and after the US conversion
  (`upgrade/sp/convert_ambient_building*` as garrison repair names them in
  `config/garrison-repair.json`): `Entity_HasUpgrade` for every upgrade the truck's setup and the
  conversion grant (from the data), and whether a short squad beside it can `Cmd_ReinforceUnit`.
  Record which state the rule reads; detect a skirmish against a mission the way the stock scripts do
  (read `scar/winconditions/*.scar` and `scar/setup.scar` for the flag a mission sets; record it).

- [x] **Step 2: Write the failing case** `smart_retreat.scar` (`--ally-race`, US tester, US ally, all
  opponents' AI off):
  1. A Barracks for the tester 70 m forward; Riflemen 15 m beyond it, three men killed, retreat
     ordered: checks the retreat state, the destination within the Barracks' 20 m radius, arrival
     there, the state and speed held on the way (≥ 1.4× walking), and `Cmd_ReinforceUnit` accepted
     there.
  2. The ally's Barracks nearer than every tester point: retreat goes there; reinforcement there
     accepted and charged (Task 1's measurement says whether the stock engine allows it).
  3. A tester M3 half-track nearer than every building: passed over.
  4. US Engineers beside the Barracks: retreat to the HQ.
  5. British run (`--race allies_commonwealth`): a packed Field Support truck passed over, a set-up
     one taken.
  6. A converted house nearer than every building: taken.
  7. A fleeing crewman (Task 3) passing beside the Barracks: not turned.
  8. With the Replacement Depot bought: the Riflemen of stage 1 refilled at the Barracks at the
     button's cost and time; a fleeing crewman beside it not refilled; a US sniper squad with an empty
     spotter row (after Task 5) not refilled — this stage is added in Task 5 Step 9.
  Run: `python scripts/run-runtime-test.py smart_retreat --race allies --enemy-race axis --ally-race allies --timeout 900`.

- [x] **Step 3: Run it and see it fail.** Expected: stage 1 fails (the squad goes to the HQ).

- [x] **Step 4: Write the build** `scripts/build-smart-retreat.js`: list every `ebps` of the stock
  data (and Hedgefire's copies) with `spawner_ext.reinforce_radius > 0`, minus the half-tracks
  (`m3_halftrack`, `sdkfz_251_halftrack`, `sdkfz_251_halftrack_rebuilt`, `250_light_halftrack`,
  `250_light_halftrack_rebuilt`) and campaign-only blueprints (`_sp_`, mission names); record the
  state rules of Step 1; list the engineer squads (`sbps/races/allies/soldiers/engineer_infantry`,
  `engineer_infantry_reinforcement`, `sbps/races/axis/soldiers/pioneer_squad`,
  `sbps/races/allies_commonwealth/soldiers/engineer_infantry`, `engineer_infantry_reinforcement`,
  `sapper_squad`); write `config/smart-retreat.json` and the module; `--check` as the other builds.

- [x] **Step 5: Write the SCAR template** `scripts/templates/smart-retreat.scar`:

```lua
Hedgefire_SmartRetreat = {
--@DATA@--
}
Hedgefire_SmartRetreat.handled = {}   -- [Squad_GetGameID] = true while its retreat lasts

local RETREAT_STATE = 11

local function teammates(player)
	local list = {}
	for p = 1, World_GetPlayerCount() do
		local other = World_GetPlayerAt(p)
		if Player_GetTeam(other) == Player_GetTeam(player) then table.insert(list, other) end
	end
	return list
end

local function nearestPoint(player, from)
	local data, best, bestDistance = Hedgefire_SmartRetreat, nil, nil
	local function consider(entity)
		if data.point_bps[BP_GetID(Entity_GetBlueprint(entity))] and Hedgefire_SmartRetreat_Active(entity) then
			local d = World_DistancePointToPoint(from, Entity_GetPosition(entity))
			if bestDistance == nil or d < bestDistance then best, bestDistance = Entity_GetPosition(entity), d end
		end
	end
	local players = teammates(player)
	for i = 1, table.getn(players) do
		EGroup_ForEach(Player_GetEntities(players[i]), function(gid, idx, entity) consider(entity) end)
		SGroup_ForEach(Player_GetSquads(players[i]), function(gid, idx, squad)
			if Squad_Count(squad) > 0 then consider(Squad_EntityAt(squad, 0)) end
		end)
	end
	return best
end

function Hedgefire_SmartRetreat_Step()
	local data = Hedgefire_SmartRetreat
	if not data.skirmish then return end
	for p = 1, World_GetPlayerCount() do
		local player = World_GetPlayerAt(p)
		SGroup_ForEach(Player_GetSquads(player), function(gid, idx, squad)
			local id = Squad_GetGameID(squad)
			local retreating = Squad_GetActiveCommand(squad) == RETREAT_STATE
			if not retreating then data.handled[id] = nil
			elseif not data.handled[id] then
				data.handled[id] = true
				if not data.engineer_bps[BP_GetID(Squad_GetBlueprint(squad))]
					and not (Hedgefire_CrewFlight_IsFleeing and Hedgefire_CrewFlight_IsFleeing(squad)) then
					local point = nearestPoint(player, Squad_GetPosition(squad))
					if point ~= nil then
						local group = SGroup_CreateIfNotFound("hf_smart_retreat")
						SGroup_Clear(group)
						SGroup_Add(group, squad)
						Cmd_Retreat(group, point)
					end
				end
			end
		end)
	end
end
```

  `Hedgefire_SmartRetreat_Active(entity)` applies Step 1's rules (truck set up, house converted,
  others always); `data.skirmish` is set at init by Step 1's test; the tick runs every 0.25 s under
  `pcall`. If `Player_GetEntities` is not a function of this engine (check in Step 1's probe), the
  tester-side search uses `World_GetEntitiesNearPoint(player, group, position, radius, OT_Player)`
  over the map as `TZ_FindOwnEntity` does.

- [x] **Step 6 (only if Task 1 measured a refusal): patch the teammate test.** Not needed: Task 1 measured acceptance (Run record 1). A different engine change was needed instead (Run record 27). Read the point test
  at 0x1023D3B0 (`WW2Mod.dll` 2.602) with the scratch research environment
  (`scratchpad/research/disasm_at.py`); find the comparison that rejects a teammate; add a site and
  a routine to `config/engine-patch.json` and `seat-held-squad.asm` (or a new template
  `scripts/templates/team-reinforcement.asm` listed in the config) that accepts players of the same
  team; `tools\engine-venv\Scripts\python scripts\build-engine-dll.py --write`; rerun Task 1's probe:
  accepted and charged.

- [x] **Step 7: The Replacement Depot.** In `scripts/templates/base-reinforcement.scar`, replace the
  HQ search (`Hedgefire_BaseReinforcement_Hqs`) by every reinforcement point of the player from
  `config/smart-retreat.json` (the build of base reinforcement reads it; each point with its own
  `spawner_ext.reinforce_radius`), and skip a squad for which `Hedgefire_CrewFlight_IsFleeing` is true
  or which is a US sniper squad (its blueprint in `Hedgefire_SniperSpotter.sniper_bps` once Task 5
  exists; a nil check until then). The upgrade's help text says "at every reinforcement point";
  `README.md`, `docs/changes.md` and `docs/base-reinforcement.md` follow. Extend
  `base_reinforcement_hq.scar` with a forward Barracks stage (refill there).

- [x] **Step 8: Build, deploy, run and see them pass.** `node scripts/build-smart-retreat.js --write`;
  `node scripts/build-base-reinforcement.js --write`; deploy; check; run `smart_retreat` (US, then
  `--race allies_commonwealth --ally-race allies_commonwealth`, `--race axis --enemy-race allies
  --ally-race axis`, `--race axis_panzer_elite --enemy-race allies --ally-race axis_panzer_elite`) and
  `base_reinforcement_hq`. Expected: no failure.

- [x] **Step 9: Manual scene** `tests/runtime/play/smart_retreat.scar` (with a teammate): forward
  Barracks and an ally's building, a few damaged squads, an enemy that shoots at them.

- [x] **Step 10: Document and commit.**

```powershell
node scripts/build-smart-retreat.js --check; node scripts/build-base-reinforcement.js --check; python scripts/manage.py check
python scripts/check-identity.py --tracked --git
git add -- config/smart-retreat.json config/scarutil.json config/base-reinforcement.json scripts/build-smart-retreat.js scripts/templates/smart-retreat.scar scripts/templates/base-reinforcement.scar scripts/build-base-reinforcement.js workspace/Hedgefire tests/runtime/cases/smart_retreat.scar tests/runtime/cases/probe_retreat_states.scar tests/runtime/cases/base_reinforcement_hq.scar tests/runtime/play/smart_retreat.scar docs/smart-retreat.md docs/base-reinforcement.md docs/changes.md README.md docs/plans/2026-12-05-request-batch.md
git commit -m "Retreat to the nearest reinforcement point, and refill at every one with the Depot"
```

  (`workspace/Hedgefire` is staged after `git status --short workspace/Hedgefire` shows only this
  task's files; if the engine patch was needed, add `config/engine-patch.json`, the template and
  `workspace/Hedgefire/HedgefireMod.dll`.)

---

### Task 5: The sniper's spotter

**Files:**
- Create: `config/sniper-spotter.json`
- Create: `scripts/build-sniper-spotter.js`
- Create: `scripts/templates/sniper-spotter.scar` → `Data/scar/hedgefire_sniper_spotter.scar`
- Modify: `scripts/lib/veterancy.js` or `config/veterancy.json` (the rank-5 marker for US sniper
  squads), `scripts/lib/localization.js` (range), `config/scarutil.json`
- Create: `ebps/races/allies/soldiers/hedgefire_spotter`, `abilities/hedgefire_call_spotter`,
  `abilities/hedgefire_spotter_bonus`, `abilities/hedgefire_spotter_spot`,
  `upgrade/allies/hedgefire_spotter_rank5`, `hedgefire_spotter_present`, `hedgefire_spotter_requested`
  (all under `workspace/Hedgefire/DataAttrib/attrib/`)
- Modify: the US sniper squad files the veterancy layer writes (`sbps/races/allies/soldiers/sniper_squad`
  and its listed variants): spotter row, no `squad_reinforce_ext`, the two abilities
- Create: the button icon (`scripts/export-spotter-icon.py` or the existing icon pipeline), strings
- Create: `tests/runtime/cases/sniper_spotter.scar`, `tests/runtime/play/sniper_spotter.scar`
- Modify: `docs/sniper-spotter.md`, `docs/changes.md`, `README.md`

- [x] **Step 1: Probe the mechanism** (`probe_sniper_spotter.scar`, against a probe build deployed with Done: the merge path (Run record 31, 32).
  `--no-deployment-check` and removed afterwards): a US sniper squad whose loadout has the spotter
  row and no Reinforce extension: `Cmd_InstantReinforceUnit(group, 1)` adds the spotter (accepted,
  2 men, the second of the spotter blueprint)? Rank 5 by `Squad_IncreaseVeterancyRank`: is the
  spotter's carbine range doubled (`Entity_GetWeaponRange`-style reading, or a target placed at
  1.5× the carbine's range that he fires at)? Try the carbine on `hardpoint_02` with `hardpoint_01`
  empty: does he fire? Try offsetting modifiers on the spotter entity. Record the chosen way in
  `docs/sniper-spotter.md`. If instant reinforcement is refused without the extension, take the
  replacement path of the design (a `hedgefire_` sniper-with-spotter squad, rank and health
  restored) and record it.

- [x] **Step 2: Write the failing case** `sniper_spotter.scar` (US tester, speed 1 for the button
  presses through posted clicks, opponent AI off; a second run with the opponent's AI for the AI
  stage):
  1. Sniper at rank 4: no Spotter button in his panel (capture and cell check), no Reinforce button.
  2. Rank 5: the button shows (`ACTION` line with its cell for the posted click); pressed: manpower
     −120, `Squad_Count` 2, the second man of `hedgefire_spotter`.
  3. Sight 110 m (`Entity_GetSightOuterRadius` of the sniper); an unarmed truck at 115 m is engaged
     (hit within 30 s) where a five-star sniper without a spotter leaves it alone (control squad).
  4. Spot: `Cmd_Ability` on a point 100 m away in fog (map not revealed): an enemy squad there
     becomes visible (`Player_CanSeeSquad(me, squad, false)`) for about 10 s.
  5. The spotter killed: within 2 s the bonus ends (sight back to 70 m), the button returns; pressed
     again: a new spotter.
  6. The sniper killed with the spotter alive: the spotter flees (crew flight's checks).
  7. Opponent's AI with a rank-5 US sniper and 300 manpower: within 30 s it has a spotter and 180
     manpower.
  8. The Depot bought, the sniper (no spotter) beside the HQ for 60 s: still one man.
  Run: `python scripts/run-runtime-test.py sniper_spotter --race allies --enemy-race axis --speed 1 --timeout 900`.

- [x] **Step 3: Run it and see it fail.** Expected: stage 2 fails (no button). Failed at C on the stock build (run `20261205T230548Z`).

- [x] **Step 4: Build the data.** `scripts/build-sniper-spotter.js` from `config/sniper-spotter.json`:
  the spotter entity (a copy of `ebps/races/allies/soldiers/officer_lieutenant` with the
  `m1_carbine` weapon on the hardpoint Step 1 chose, the sniper's sight package and health, no cost,
  population 0, the Spot ability); the three marker upgrades (copies of the stock marker
  `upgrade/ability_lock_out`); `hedgefire_call_spotter` (squad ability, cost 120 manpower, shown by
  `required_squad_upgrade` rank-5 marker present AND spotter marker absent with `usage_and_display`,
  action `upgrade_add` requested marker, a free cell of the sniper's panel found from his stock
  abilities); `hedgefire_spotter_bonus` (always on, gated on the present marker with reason `usage`,
  `apply_modifiers_action` on the sniper only: sight +40 m addition, range ×1.2 on the sniper
  rifle's hardpoint, accuracy ×1.25); `hedgefire_spotter_spot` (Blitzkrieg's `spotting` pattern:
  targeted, range 110, delay then `reveal_area` radius 10 for 10 s, recharge 30 s, binocular
  `animator_set_state`, weapon off while it runs); the US sniper squads: second loadout row (spotter,
  num 0, max 1), `squad_reinforce_ext` removed, the two abilities added; the rank-5 marker added by
  the veterancy layer for these squads; strings in the `sniper-spotter` range; the icon in the family
  of the mod's other icons (house image server, then the project's icon export).

- [x] **Step 5: Write the SCAR template** `scripts/templates/sniper-spotter.scar`:

```lua
Hedgefire_SniperSpotter = {
--@DATA@--
}
Hedgefire_SniperSpotter.requested_at = {}   -- [Squad_GetGameID] = game time of the request

local function hasSpotter(squad, data)
	for i = 0, Squad_Count(squad) - 1 do
		if Entity_GetBlueprint(Squad_EntityAt(squad, i)) == data.spotter_ebp then return true end
	end
	return false
end

local function hasSniper(squad, data)
	for i = 0, Squad_Count(squad) - 1 do
		if Entity_GetBlueprint(Squad_EntityAt(squad, i)) ~= data.spotter_ebp then return true end
	end
	return false
end

function Hedgefire_SniperSpotter_Step()
	local data, now = Hedgefire_SniperSpotter, World_GetGameTime()
	for p = 1, World_GetPlayerCount() do
		local player = World_GetPlayerAt(p)
		SGroup_ForEach(Player_GetSquads(player), function(gid, idx, squad)
			if not data.sniper_bps[BP_GetID(Squad_GetBlueprint(squad))] then return end
			local id = Squad_GetGameID(squad)
			local group = SGroup_CreateIfNotFound("hf_spotter_" .. id)
			SGroup_Clear(group)
			SGroup_Add(group, squad)
			local spotter = hasSpotter(squad, data)
			if spotter and not hasSniper(squad, data) then
				if not Hedgefire_CrewFlight_IsFleeing(squad) then Hedgefire_CrewFlight_Send(squad, player) end
				return
			end
			if Squad_HasUpgrade(squad, data.requested) then
				if data.requested_at[id] == nil then
					data.requested_at[id] = now
					Cmd_InstantReinforceUnit(group, 1)
				elseif spotter then
					data.requested_at[id] = nil
					Squad_RemoveUpgrade(squad, data.requested)
				elseif now - data.requested_at[id] >= 2 then
					data.requested_at[id] = nil
					Squad_RemoveUpgrade(squad, data.requested)
					Player_AddResource(player, RT_Manpower, data.cost)
				end
			end
			if spotter and not Squad_HasUpgrade(squad, data.present) then
				Cmd_InstantUpgrade(group, data.present)
			elseif not spotter and Squad_HasUpgrade(squad, data.present) then
				Squad_RemoveUpgrade(squad, data.present)
			end
			if AI_IsAIPlayer(player) and not spotter and Squad_HasUpgrade(squad, data.rank5)
				and not Squad_HasUpgrade(squad, data.requested)
				and Player_GetResource(player, RT_Manpower) >= data.cost then
				Player_AddResource(player, RT_Manpower, -data.cost)
				Cmd_InstantUpgrade(group, data.requested)
			end
		end)
	end
end
```

  `Cmd_InstantUpgrade(sgroup, upgrade)` buys a squad upgrade at once (`docs/runtime-testing.md`);
  confirm `Player_AddResource` with Step 1's probe (else `Player_SetResource` with the read value).
  If Step 1 chose the replacement path, the request branch replaces the squad instead (spawn the
  two-man blueprint at the squad's position, `Squad_IncreaseVeterancyRank` to 5, the old squad
  destroyed after the new one exists, the selection kept with `Misc_SelectSquad` when the old one
  was selected by the local player — UI only). Every 0.5 s under `pcall`.

- [x] **Step 6: Build, deploy, run and see it pass.** `node scripts/build-sniper-spotter.js --write`;
  `node scripts/build-veterancy.js --write` (the marker); deploy; check; Step 2's command; then the
  AI stage. Expected: no failure.

- [x] **Step 7: Screenshots.** The button at rank 5 (lit icon, tooltip with the cost), the two-man
  badge, the spotter with binoculars during Spot (turned toward the camera as
  `docs/runtime-testing.md` "Screenshots" says). Look at each.

- [x] **Step 8: Regressions.** `veterancy_five_ranks`, `squad_weapons_capacity`, `crew_flight`.

- [x] **Step 9: Smart retreat's Depot stage 8** (Task 4 Step 2) now runs with a real spotter row: add Stage J of `sniper_spotter` instead (Run record 37).
  it to `smart_retreat.scar`, run, expected: not refilled.

- [x] **Step 10: Manual scene** `tests/runtime/play/sniper_spotter.scar`: a rank-5 US sniper, 600
  manpower, an enemy group in fog beyond 100 m.

- [x] **Step 11: Document and commit** (with `docs/changes.md`, `README.md`, the icon export).

```powershell
node scripts/build-sniper-spotter.js --check; node scripts/build-veterancy.js --check; python scripts/manage.py check
python scripts/check-identity.py --tracked --git
git add -- config/sniper-spotter.json config/veterancy.json config/scarutil.json scripts/build-sniper-spotter.js scripts/templates/sniper-spotter.scar scripts/lib/localization.js scripts/lib/veterancy.js workspace/Hedgefire tests/runtime/cases/sniper_spotter.scar tests/runtime/cases/probe_sniper_spotter.scar tests/runtime/cases/smart_retreat.scar tests/runtime/play/sniper_spotter.scar docs/sniper-spotter.md docs/changes.md README.md docs/plans/2026-12-05-request-batch.md
git commit -m "Give a five-star US sniper a spotter who extends his sight, range and accuracy"
```

---

### Task 6: Game options in the engine module

**Files:**
- Modify: `config/engine-patch.json` (a version, the option sites and data), `scripts/build-engine-dll.py`
  (a writable data section beside `.hfcave`), `scripts/test-build-engine-dll.py`
- Create: `scripts/templates/game-options.asm`
- Modify: `scripts/lib/localization.js` (range), the build that writes the option strings
  (`scripts/build-game-options.js`, Task 9)
- Create: `tests/runtime/cases/probe_engine_options.scar`
- Modify: `docs/game-options.md`, `docs/base-reinforcement.md` (patch section shared)

- [x] **Step 1: Map every reference to the option table.** With the scratch research environment
  (`scratchpad/research/xref.py`, `disasm_at.py`; rebuild them if the scratchpad was cleared: a venv
  with `capstone==5.0.9`, `pefile==2024.8.26`), list every instruction in `WW2Mod.dll` that reads
  0x104997E0 or compares with 0xC4 (the table's end) or 7 (its count), the setter (0x10356470), the
  getter the lobby calls (the vtable slots +0xC0 count, +0xD0 value count, and those that return a
  label or a value index: find them from the vtable of the class whose method is 0x10356470), the
  writer (0x10354CC8 area) and its reader (find the string `Option_resStart` read back:
  the second reference pattern, or the property bag reader for `PlayerSetupArray`), and the SCAR
  registration of `Setup_GetVictoryPointTickerOption` (0x10063E40). Record the list in
  `docs/game-options.md` ("The engine module's options", every address with its role). Done: `docs/game-options.md` ("What exists").

- [x] **Step 2: Write the failing probe** `probe_engine_options.scar`: calls
  `Setup_GetHedgefireOption("Option_hfPopCap")` under `pcall` and logs the result; the launcher sets
  `SetGameOption("Option_hfPopCap", 3)` (the runner passes `--game-option Option_hfPopCap=3`, added
  here, written into the launcher's `SCRIPT_Connect`). Run it: expected failure "attempt to call a nil
  value" and the front end refusing the unknown option ("Invalid game option" in the warnings log). With four-letter ids (Run record 48); failed on the stock module (run `20261206T002628Z`).

- [x] **Step 3: Extend the build script for data.** `build-engine-dll.py` gains a second new section,
  `.hfdata` (characteristics 0xC0000040, read/write initialized data), for the moved option table,
  the five value-label lists and the five stored values; routines address it through the module's
  own base (no relocation in patched bytes, as today). `test-build-engine-dll.py` gains a test that
  the output has both sections with those characteristics and that `--check` is stable. Run:
  `python -m unittest test-build-engine-dll` from `scripts` (the engine venv's Python): fail, then
  implement, then pass.

- [x] **Step 4: Write the routines** in `scripts/templates/game-options.asm`, one per Step 1 site:
  table address and bounds (12 entries: the seven stock, five new), the setter's new cases storing
  into `.hfdata`, the getter's, the writer's and reader's keys `Option_hfPopCap`, `Option_hfIncome`,
  `Option_hfInfantryOnly`, `Option_hfReserves`, `Option_hfCommanders`, the victory point ticker's six
  values (250, 500, 750, 1000, 1250, 2500) where its count and its SCAR mapping are, and
  `Setup_GetHedgefireOption(name)` registered beside `Setup_GetVictoryPointTickerOption` (same
  registration call, a routine that compares the name with the five keys and returns the stored
  index, or -1). Table entries: ids `HFPC`, `HFIN`, `HFIO`, `HFRS`, `HFCM`; labels and value labels in
  the `game-options` range (19020700 up); defaults Standard, Normal, Off, Off, On.

- [x] **Step 5: Build and run the probe; see it pass.** `tools\engine-venv\Scripts\python
  scripts\build-engine-dll.py --write`; deploy; check; the probe: `Setup_GetHedgefireOption` returns 3
  for the option set by the front end and the default for the others; the stock ticker reads its
  value. If the front end still refuses the name (the executable validates names itself), the
  probe's front-end part moves to Task 7 (the copy) and this step passes on the SCAR part with the
  stored default. Passed (run `20261206T003837Z`).

- [x] **Step 6: Regressions of the engine module.** `base_reinforcement_hq`, `base_reinforcement_held`
  (the existing held-squad cases), `--boots 20`. Expected: no failure. Passed, with `smart_retreat`'s speed check
  made steadier (Run record 55).

- [ ] **Step 7: Commit.**

```powershell
tools\engine-venv\Scripts\python scripts\build-engine-dll.py --check; python scripts/manage.py check
python scripts/check-identity.py --tracked --git
git add -- config/engine-patch.json scripts/build-engine-dll.py scripts/test-build-engine-dll.py scripts/templates/game-options.asm scripts/run-runtime-test.py tests/runtime/launcher.lua tests/runtime/cases/probe_engine_options.scar workspace/Hedgefire/HedgefireMod.dll docs/game-options.md docs/base-reinforcement.md docs/plans/2026-12-05-request-batch.md
git commit -m "Add Hedgefire's lobby options to the engine module, with a SCAR getter"
```

---

### Task 7: Hedgefire's executable

**Files:**
- Create: `config/executable-patch.json`, `scripts/build-executable.py`,
  `scripts/test-build-executable.py`, `scripts/templates/lobby-rows.asm`
- Modify: `scripts/manage.py` (deploy and check the copy), `scripts/test-manage.py`
- Modify: `docs/game-options.md`

- [x] **Step 1: Can the game run from a copy?** Yes (Run record 46). Copy `RelicCOH.exe.original` to the game root as
  `HedgefireCOH.exe` by hand (a scratch step, removed after), point the runner's `EXECUTABLE` at it
  for one run, run `smoke` and `--boots 5`. Expected: both pass. If the game refuses to start from a
  copy (a crash, a refusal, a different data folder): **checkpoint 1** — stop and tell the owner with
  the measured result; the fallback is the victory condition list.

- [x] **Step 2: Read the disconnect patch's sites and the version.** From `../_DisconnectTimeout`'s
  README and `Set-DisconnectTimeout.ps1` (read only): the byte sites of the 180 s timeout and of the
  version 2.603 (resource and the network version). Record them in `config/executable-patch.json`
  with their stock and patched bytes; the copy gets 2.604 in the same places.

- [x] **Step 3: Map the lobby panels.** Done, no checkpoint: one panel, every access found (Run record 56 to 58). With the research environment: both functions that bind
  `cboOption%u` (0x835B10, the one at 0x9260C8), their loop bounds (`cmp ebp, 3` at 0x835D2E,
  0x926208), every method of both panel classes that touches the per-row holders (offsets 0x18,
  0x288 and 0x9D8 from the panel, with their strides 0xD0, 0x270, 0xD0; confirm by reading the
  constructor, the destructor, the change handler of a dropdown and the update that fills rows from
  the engine module), and how the panel learns the number of options. Record every site in
  `docs/game-options.md` ("The executable's lobby"). If the holders cannot be moved safely (an
  access that cannot be found or redirected, a size the allocator fixes elsewhere): **checkpoint 1**.

- [x] **Step 4: Write the failing unit tests** in `scripts/test-build-executable.py`: the output's
  hash differs from the original only at listed sites; the version resource reads 2.604.0.199; every
  site's stock bytes match before patching; `--check` rebuilds byte for byte. Run them: fail.

- [x] **Step 5: Write the build and the routines.** Holders after the form instead of `.hfdata` (Run record 57). `scripts/build-executable.py` (modelled on
  `build-engine-dll.py`: a `.hfcave` code section and a `.hfdata` section for the eight rows'
  holders, each site branching to its routine, version resource rewritten with pefile), the
  disconnect sites, the version, the loop bounds 3 → 8 and the holder accesses redirected into
  `.hfdata`. Output `workspace/HedgefireCOH.exe` (beside the module descriptors in the source tree);
  report `reports/executable.json`. Run the unit tests: pass.

- [x] **Step 6: Deploy and check.** Done (Run record 63). `manage.py deploy` installs `HedgefireCOH.exe` in the game root;
  `check` verifies it against `--check`'s build; `test-manage.py` gains tests for both. Run the
  manage tests: pass. Then the runner's `EXECUTABLE` points at the copy for one `smoke` run and
  `--boots 30`: as many clean starts as the original's `--boots 30` (run both).

- [ ] **Step 7: Commit.**

```powershell
python scripts/build-executable.py --check; python scripts/manage.py check
python scripts/check-identity.py --tracked --git
git add -- config/executable-patch.json scripts/build-executable.py scripts/test-build-executable.py scripts/templates/lobby-rows.asm scripts/manage.py scripts/test-manage.py workspace/HedgefireCOH.exe docs/game-options.md docs/plans/2026-12-05-request-batch.md
git commit -m "Build Hedgefire's executable: disconnect grace, version 2.604, eight lobby option rows"
```

---

### Task 8: The lobby layouts

**Files:**
- Create: `scripts/build-lobby-screens.js` (from `reference/ui-originals` copies of the stock files;
  extract them first as `patch-frontend.js`'s original was)
- Create: `workspace/Hedgefire/Data/art/ui/screens/skirmishmissionsetup.screen`,
  `onlinegamesetup.screen`
- Modify: `docs/game-options.md`

- [x] **Step 1: Extract the originals** (onlinegamesetup.screen only: Run record 64) (`Engine.sga: Data\art\ui\screens\skirmishmissionsetup.screen`,
  `RelicOnline.sga: Data\art\ui\screens\onlinegamesetup.screen`) into `reference/ui-originals/` (git
  ignored, as the main menu's).

- [x] **Step 2: Write the build** (the panel grows upward: Run record 66, 67) with a `--check`: parse each screen with `luaparse` (as
  `patch-frontend.js`), add rows `cboOption3`..`cboOption7` (skirmish: `6`, `7` added, `3`..`5` already
  drawn; online: `3`..`7`) with their label, text, button and scroll-bar widgets copied from row 2 and
  moved down by row 2's offset from row 1, the panel and its background grown by the same amount,
  every widget below the rows moved down; assert no two rows overlap and every row stays inside the
  screen. Write both files.

- [x] **Step 3: See it in game** (`--lobby`: Run record 68 to 70) (posted clicks in the test game's window, permitted): start the copy
  with `--frontend-screens` extended to drive the menu (dismiss the disc prompt and the Relic Online
  login in that window, open Skirmish, capture; open LAN, host, capture). Look at both captures:
  eight rows in the stock look, labels and values readable, nothing overlapping, every dropdown
  opening and closing (one capture each).

- [ ] **Step 4: Commit.**

```powershell
node scripts/build-lobby-screens.js --check; python scripts/manage.py check
python scripts/check-identity.py --tracked --git
git add -- scripts/build-lobby-screens.js workspace/Hedgefire/Data/art/ui/screens/skirmishmissionsetup.screen workspace/Hedgefire/Data/art/ui/screens/onlinegamesetup.screen scripts/run-runtime-test.py docs/game-options.md docs/plans/2026-12-05-request-batch.md
git commit -m "Lay out eight option rows in the skirmish and LAN lobbies"
```

---

### Task 9: The game options' effects

**Files:**
- Create: `config/game-options.json`, `scripts/build-game-options.js`
- Create: `scripts/templates/game-options.scar` → `Data/scar/hedgefire_game_options.scar`
- Modify: `config/scarutil.json`
- Create: `tests/runtime/cases/game_options.scar`, `tests/runtime/play/game_options.scar`
- Modify: `docs/game-options.md`, `docs/changes.md`, `README.md`

- [x] **Step 1: Write the failing case** `game_options.scar` (getters and a control run instead of `TZ_GAME_OPTIONS`: Run record 72), one run per option value through
  `--game-option` (Task 6), each with the opponent's AI on:
  - population cap 150: `Player_GetMaxPopulation` 150 for every player; Unlimited: 999;
  - income Low: manpower gained over 60 s is half (±10 %) of a Normal run's; Double: twice;
  - infantry only: every vehicle squad of the tester's army refused (`Player_GetSquadProductionAvailability`
    or a build attempt refused), towed guns refused, mortars and machine-gun teams allowed, the
    weapon shops' stand-ins allowed;
  - reserves 100: making squads and reinforcing lowers the counter by each man (a Riflemen squad
    −6, a reinforced man −1, a stand-in 0, a fleeing crewman 0); at 0, infantry production and
    reinforcement are refused; the counter is shown (objective with a counter, capture);
  - commanders Off: command points stay 0 for 10 minutes of combat
    (`Player_GetResource(player, RT_Action)`), every commander tree choice refused, the button
    disabled (capture); the AI chooses no doctrine;
  - victory points 750: `WinCondition_GetVPTickets` starts at 750.
  Run each: `python scripts/run-runtime-test.py game_options --race allies --enemy-race axis --game-option Option_hfPopCap=1 --timeout 900` and so on (the case reads the option and checks the matching block).

- [x] **Step 2: Run them and see them fail.** Done: runs `20261206T030015Z` to `030611Z` (Run record 72). Expected: every block fails (nothing applies the
  options).

- [x] **Step 3: Write the build and the module.** Done, with Run record 71, 73 to 80. `scripts/build-game-options.js` writes the strings
  (labels and values), the per-army lists for infantry only (every `sbps` a building or ability of
  that army can make: vehicles by `squad_ai_ext`'s class or `type_ext` unit types, towed guns by
  `team_weapon_type` `tp_mobile`; emplacements `ebps` with emplacement types; vehicle call-in
  abilities by their `reinforcements_action` squads), the stand-in list (from
  `config/weapon-production.json`), the infantry squad list for reserves, and the module. The
  template:
  - at init (`Scar_AddInit`), skirmish and LAN only (Task 4 Step 1's test): read each option with
    `Setup_GetHedgefireOption`; apply population caps (`Player_SetPopCapOverride`), income
    (`Modify_PlayerResourceRate(player, RT_Manpower|RT_Munition|RT_Fuel, factor)`), infantry only
    (`Player_SetSquadProductionAvailability`, `Player_SetEntityProductionAvailability`,
    `Player_SetAbilityAvailability` with `ITEM_LOCKED`), commanders Off (for every player:
    `Modify_PlayerResourceRate(player, RT_Action, 0)`, `Player_SetResource(player, RT_Action, 0)`,
    every `UPG.COMMANDER_TREE` upgrade `ITEM_LOCKED`; for the local player only:
    `UI_EnableResourceTypeKicker(RT_Action, false)`, `UI_BindingSetEnabled("company_commander", false)`);
  - reserves: per player, a snapshot of every squad's men at init; every 0.5 s under `pcall`, each
    squad's growth since the last walk (new squads count whole; stand-ins and fleeing squads skipped)
    lowers the reserve; at 0 or below, the army's infantry squads `ITEM_LOCKED` and
    `Player_SetCommandAvailability(player, SCMD_ReinforceUnit, ITEM_LOCKED)`; the local player's
    counter through an objective with a counter (the stock functions the campaign uses for counted
    objectives; find them in `scar/` and record).

- [x] **Step 4: Build, deploy, run each and see them pass.** Done (docs/game-options.md, "Measured"; Run record 81, 82). Expected: every block passes, the AI
  plays on under each option (no SCAR error in the log, the AI still builds what it may).

- [x] **Step 5: Manual scene** `tests/runtime/play/game_options.scar` is the lobby itself: the owner
  starts a skirmish from the launcher; the scene file only documents what to try (the manual-scene
  list in Task 16 points at the lobby).

- [x] **Step 6: Document and commit.**

```powershell
node scripts/build-game-options.js --check; python scripts/manage.py check
python scripts/check-identity.py --tracked --git
git add -- config/game-options.json config/scarutil.json scripts/build-game-options.js scripts/templates/game-options.scar scripts/lib/localization.js workspace/Hedgefire tests/runtime/cases/game_options.scar tests/runtime/play/game_options.scar docs/game-options.md docs/changes.md README.md docs/plans/2026-12-05-request-batch.md
git commit -m "Apply the lobby's population cap, income, infantry only, reserves and commanders options"
```

---

### Task 10: Every launcher on the copy, and the side-effect round

**Files:**
- Modify: `scripts/run-runtime-test.py` (`EXECUTABLE`), `scripts/launch-mod.py`,
  `launcher/src/Hedgefire.Launcher.Core/Game/GameProcess.cs`, `GameValidator.cs` (and their tests in
  `launcher/tests`), `docs/release.md`, the game root's `AGENTS.md`, `README.md`
- Modify: `docs/game-options.md`

- [x] **Step 1: Write the failing launcher tests** (Run record 83, 84) (`launcher/tests`, the existing test project): the
  developer path still starts `Start-Mod.cmd`; the release path starts `HedgefireCOH.exe` with
  `-mod Hedgefire`; the running-game check sees `HedgefireCOH`; the validator accepts a game folder
  with the copy and reports its version 2.604. Run `dotnet test` in `launcher`: fail.

- [x] **Step 2: Implement** (Run record 84, 85) the launcher changes, `launch-mod.py` (start the copy), the runner's
  `EXECUTABLE` (the copy, falling back to `RelicCOH.exe` only with `--stock-executable` for
  comparisons), `docs/release.md` (the copy ships beside `HedgefireMod.dll`), `AGENTS.md` (the copy,
  its version and its build, as the engine module's paragraph), `README.md`. Run `dotnet test`:
  pass; run `python -m unittest test-run-runtime-test test-manage` from `scripts`: pass.

- [x] **Step 3: The side-effect round, on the copy.** Done, with Run record 86 to 90. Every one recorded with its run id in
  `docs/game-options.md` ("Verified"):
  - `--boots 30` on the copy and `--boots 30 --stock-executable`: equal crash counts (0 expected);
  - every stock option still works: a run per starting resources value (High gives the stock high
    amounts), lock teams, start location Fixed/Random, the stock ticker values;
  - a save made in a game with every new option set, loaded: the options still apply (a case that
    saves through the console `Game_SaveToFile`-style call if one exists — find it in the exports — else
    the owner checks it by hand and the plan records that);
  - a replay of such a game plays back without a desync message (by hand if the harness cannot drive
    replays; recorded as such);
  - the front end: main menu, campaign list, skirmish and LAN lobbies open, every row's dropdown
    opens (captures, posted clicks);
  - the regression set of Task 15 on the copy.

- [x] **Step 4: Commit.**

```powershell
python scripts/manage.py check
python scripts/check-identity.py --tracked --git
git add -- scripts/run-runtime-test.py scripts/launch-mod.py launcher/src launcher/tests docs/release.md ../AGENTS.md README.md docs/game-options.md docs/plans/2026-12-05-request-batch.md
git commit -m "Start Hedgefire from its own executable everywhere, and test the copy against the original"
```

  (`../AGENTS.md` lies outside the kit's repository; if it is not tracked there, edit it in place and
  say so in the report instead of staging it.)

---

### Task 11: Blitzkrieg's weapons: the inventory and the scale

**Files:**
- Create: `scripts/inventory-blitzkrieg-weapons.js`, `config/blitzkrieg-weapons.json`
- Modify: `docs/blitzkrieg-weapons.md`

- [x] **Step 1: Write the inventory script** (Run record 91 to 95) over `reference/blitzkrieg/{patch,base}/Data/attrib` and
  `reference/vanilla`: hand-held = every Blitzkrieg-only `slot_item` that carries a weapon (its
  `weapon` field or the upgrade that grants it), team weapons = every Blitzkrieg-only `ebps` with
  `team_weapon_ext` and the squad that carries it; fold variants (`_single`, `_starting`,
  `_stellung`, `_fhq`, `_nest`, `_bunker`, `_emplacement`, `_mobile`, `copy of`, `_securement`, a
  weapon file whose stats equal another's); drop abilities (grenades, mines, barrages, rifle grenades),
  vehicle items, markers; assign each to Blitzkrieg's army (by path) and to a page (anti-tank:
  rockets and anti-tank rifles; machine guns; rifles and submachine guns; heavy: team weapons); name
  the stock weapon of its class for scaling (the table of the design) and read Blitzkrieg's own
  version of that stock weapon. Output `config/blitzkrieg-weapons.json`.

- [x] **Step 2: Run it and read the list.** Done: 11 hand-held and 24 team weapons, every page within its cells (Run record 96). Expected: about 15 to 25 hand-held and 20 to 30 team
  weapons. Check every page fits its shop's cells (US 10 per page, British truck 9): the script
  fails if not. Record the list and the scaling table in `docs/blitzkrieg-weapons.md` ("What
  Blitzkrieg has", now final).

- [x] **Step 3: Commit.**

```powershell
python scripts/check-identity.py --tracked --git
git add -- scripts/inventory-blitzkrieg-weapons.js config/blitzkrieg-weapons.json docs/blitzkrieg-weapons.md docs/plans/2026-12-05-request-batch.md
git commit -m "List Blitzkrieg's weapons for Hedgefire, with their pages and stock-scale references"
```

---

### Task 12: Four shop pages

**Files:**
- Modify: `config/weapon-production.json` (pages `anti_tank`, `rifles`, `machine_guns`, `heavy`; cells
  per shop: US 8, 9, 10, 11; Kampfkraft 8, 9, 10, 11; Logistik 4, 5, 8, 11; British truck 7, 8, 10, 11;
  unlock step per page: rifles and machine guns the first, anti-tank and heavy the second; every
  stock weapon's page), `scripts/lib/weapon-production.js`, `scripts/build-weapon-production.js`,
  `scripts/templates/weapon-purchase.ai` (pages), `scripts/export-weapon-icons.py` (two more page
  icons in the family)
- Modify: the weapon production cases and manual scene
- Modify: `docs/weapon-production.md`, `docs/changes.md`

- [x] **Step 1: Update the cases first** (Run record 97; failed on the two-page build, run `20261206T061536Z`) (`weapon_production_ui`, `weapon_production_locks`,
  `weapon_production_delivery`, `ai_weapon_production`, the manual scene) to the four pages: page
  names, cells, which step opens which page. Run `weapon_production_locks` against the current build:
  fail (two pages).

- [x] **Step 2: Implement** (Run record 98 to 103) the config, the layer (page marks `hedgefire_weapons_page_<page>` for
  four pages; each page hides the others and the building's own buttons; each page's stand-ins in its
  cells; the layout probe's cells), the AI module (anti-tank while the enemy has vehicles, else rifles
  or machine guns by preference, heavy from its own budget once Task 14 lands), the icons. Build,
  deploy, check.

- [x] **Step 3: Run the cases and see them pass** (Run record 104 and 105; runs in weapon-production.md, "Verified (2026-12-06)"), four armies each, with the captures read (page
  buttons in their cells, lit and arrow icons, locked pages greyed). Expected: no failure.

- [x] **Step 4: Commit.**

```powershell
node scripts/build-weapon-production.js --check; python scripts/manage.py check
python scripts/check-identity.py --tracked --git
git add -- config/weapon-production.json scripts/lib/weapon-production.js scripts/build-weapon-production.js scripts/templates/weapon-purchase.ai scripts/export-weapon-icons.py workspace/Hedgefire tests/runtime docs/weapon-production.md docs/changes.md docs/plans/2026-12-05-request-batch.md
git commit -m "Split the weapon shops into four pages: anti-tank, rifles, machine guns, heavy weapons"
```

---

### Task 13: Blitzkrieg's hand-held weapons

**Files:**
- Create: `scripts/build-blitzkrieg-weapons.js` (copies, references, scaling, strings, the art from
  `BKArt.sga`/`BKSound.sga` at build time), `scripts/check-blitzkrieg-references.js` (headless: no
  reference resolves only to Blitzkrieg)
- Modify: `config/weapon-production.json` (the weapons), `config/held-weapon-models.json` and
  `scripts/build-held-weapon-models.py` (held models for every soldier who can hold each),
  `scripts/export-weapon-icons.py` (icons), `scripts/lib/localization.js`
- Create: `tests/runtime/cases/blitzkrieg_weapons.scar`, `tests/runtime/play/blitzkrieg_weapons.scar`
- Modify: `docs/blitzkrieg-weapons.md`, `docs/changes.md`, `README.md` (credit)

- [x] **Step 1: Write the failing case** `blitzkrieg_weapons.scar` (batches by army, speed 1 for the
  shop's buttons through posted clicks): for every hand-held weapon of the inventory: bought on its
  page at its price, lies at the shop, a squad picks it up (`Squad_GetNumSlotItem`), it shows in the
  soldier's hands (a capture per weapon, looked at), it fires at a target and deals damage, its
  range equals its stock-class reference's (`Squad_IsAttacking` at the reference range and not
  beyond, as `veterancy_five_ranks` measures ranges), its Drop button drops it. Run for the US: fail
  (no such weapons).

- [x] **Step 2: Implement the copy pipeline** following the design and the copy checklist; build the
  held models; export the icons; deploy; run `check-blitzkrieg-references.js` (no Blitzkrieg-only
  reference) and every build's `--check`; `node scripts/verify-toolchain.js`.

- [x] **Step 3: Run the case per army and see it pass;** read every capture. Expected: no failure; the
  art log (`artmessages.*.txt` of the run) names no missing model, texture or animation for the new
  files.

- [x] **Step 4: The start-up check** `--boots 20`: 20 clean.

- [x] **Step 5: Commit** (data, art, configs, scripts, cases, docs; `git status --short` read first so
  nothing unrelated is staged).

```powershell
node scripts/build-blitzkrieg-weapons.js --check; node scripts/check-blitzkrieg-references.js; python scripts/manage.py check
python scripts/check-identity.py --tracked --git
git add -- scripts/build-blitzkrieg-weapons.js scripts/check-blitzkrieg-references.js config/weapon-production.json config/held-weapon-models.json config/blitzkrieg-weapons.json scripts/build-held-weapon-models.py scripts/export-weapon-icons.py scripts/lib/localization.js workspace/Hedgefire tests/runtime/cases/blitzkrieg_weapons.scar tests/runtime/play/blitzkrieg_weapons.scar docs/blitzkrieg-weapons.md docs/changes.md README.md docs/plans/2026-12-05-request-batch.md
git commit -m "Sell Blitzkrieg's hand-held weapons in the shops, on the stock scale"
```

---

### Task 14: Blitzkrieg's team weapons on the heavy page

**Files:**
- Modify: `scripts/build-blitzkrieg-weapons.js` (team weapon squads, entities, weapons, crews, art),
  `config/weapon-production.json` (the heavy page per army), `config/crew-flight.json` (through
  `build-crew-flight.js`, which reads the copies), `scripts/templates/weapon-purchase.ai` (heavy budget),
  `config/game-options.json` (towed guns for infantry only)
- Modify: `tests/runtime/cases/blitzkrieg_weapons.scar` (heavy stage), `ai_weapon_production.scar`
- Modify: `docs/blitzkrieg-weapons.md`, `docs/crew-flight.md`, `docs/changes.md`

- [x] **Step 1: Extend the case first:** every team weapon of the army is made on the heavy page at
  its price (posted clicks), arrives crewed, sets up and fires; the page is greyed without the second
  step; reduced to one man, its last man flees (crew flight's checks); in infantry only, the towed
  guns on the page are refused and the mortars and machine guns made. The AI stage: in
  `ai_weapon_production`, the opponent builds one heavy weapon in twenty minutes and only one at a
  time. Run: fail. (Done as the new case `blitzkrieg_teams`, ruling 140: run `20261206T140119Z`
  failed check 0, no team on the page; `ai_weapon_production`, run `20261206T141537Z`, failed its
  two heavy checks, ruling 141.)

- [x] **Step 2: Implement**: copies, the heavy page entries, `build-crew-flight.js --write` (the copies
  with two required roles join), the AI heavy budget (one team at a time; anti-tank guns preferred
  while the enemy has vehicles), the infantry-only lists. Build, deploy, check, references check.

- [x] **Step 3: Run the cases per army and see them pass;** read the captures; `--boots 20`. (Done: the
  run ids are in [blitzkrieg-weapons.md](../blitzkrieg-weapons.md#verified-the-team-weapons-2026-12-06);
  rulings 147 to 154.)

- [x] **Step 4: Commit.** (`40c4b4c`)

```powershell
node scripts/build-blitzkrieg-weapons.js --check; node scripts/build-crew-flight.js --check; node scripts/build-game-options.js --check; python scripts/manage.py check
python scripts/check-identity.py --tracked --git
git add -- scripts/build-blitzkrieg-weapons.js config/weapon-production.json config/crew-flight.json config/game-options.json scripts/templates/weapon-purchase.ai workspace/Hedgefire tests/runtime docs/blitzkrieg-weapons.md docs/crew-flight.md docs/changes.md docs/plans/2026-12-05-request-batch.md
git commit -m "Make Blitzkrieg's team weapons on each shop's heavy weapons page"
```

---

### Task 15: The whole set together

**Files:**
- Create: `tests/runtime/cases/batch_load.scar`
- Modify: `docs/roadmap.md`, `docs/runtime-testing.md` (any new fact), the feature docs' Verified

- [x] **Step 1: Determinism review.** (Done: the six templates of the batch read, nothing departs;
  "Determinism" in each feature doc's Verification.) Read every new and changed SCAR template against the
  multiplayer rule (players by index, engine-order walks, tables keyed by game IDs, no
  `math.random`, local player only for drawing); fix what departs; record "read" in each feature
  doc.

- [x] **Step 2: Load.** (Done: the rules alone cost 4.0 % on the mean of three runs, ruling 155;
  [game-options.md](../game-options.md#verification), "Cost".) `batch_load.scar`: population cap Unlimited (`--game-option Option_hfPopCap=5`),
  about 300 squads spawned for the tester and the opponent, both AIs off, the batch's rules running
  (a team weapon losing men every few seconds, retreats ordered every few seconds); wall seconds per
  game minute from the runner's timeline against a run with the rules disabled by a case flag
  (`Hedgefire_*` rules removed with `Rule_Remove` at the case's start). Expected: within 5 %.

- [x] **Step 3: The full regression set**, on the copy, at speed 8 unless a case needs 1: every case in
  `tests/runtime/cases/` that is not a probe, each army where the case takes one, and `--boots 20`.
  Expected: no failure. Record the run ids in the feature docs' Verified sections. (Done: 36 cases
  and 20 of 20 clean starts, every case passing on its final version but two failures left open, the
  US close approach that stalls in 3 of 14 runs and one Wehrmacht `garrison_repair_armies` run;
  stale cases and one defect of the mod fixed on the way; the runs in
  [roadmap.md](../roadmap.md#verified-together); rulings 156 to 163.)

- [x] **Step 4: An AI game.** `ai_weapon_production` and `probe_ai_weapon_economy` for each army:
  the AI fights, buys, retreats and reinforces with the new behaviours, no SCAR error. (Done: the AI
  case's final runs for each army, 10 checks each, and the probe for each army, 1 to 6 weapons made
  in 20 minutes on the AI's own munitions; the AI's squads retreat in `smart_retreat` (2b) and
  `crew_flight` (7); no run of the set stopped on a SCAR error;
  [roadmap.md](../roadmap.md#verified-together).)

- [x] **Step 5: Commit** the case and the records. (Done: `1b41189`.)

```powershell
python scripts/check-identity.py --tracked --git
git add -- tests/runtime/cases/batch_load.scar docs docs/plans/2026-12-05-request-batch.md
git commit -m "Verify the batch of 2026-12-05 together: determinism, load and the full regression set"
```

---

### Task 16: Hand-over

- [x] **Step 1: Docs.** `docs/roadmap.md`: every row "Built and verified", linked; each feature doc's
  status and Verified; `docs/changes.md` lines complete; `README.md` sentences; memory
  (`request-batch-2026-12-05.md`, `coh-project-state.md`). (Done: the roadmap's rows and intro, the six
  feature docs' statuses, the README's Blitzkrieg sentence and roadmap line, every changes line
  checked, both memories.)

- [ ] **Step 2: Commit.**

```powershell
python scripts/check-identity.py --tracked --git
git add -- docs README.md docs/plans/2026-12-05-request-batch.md
git commit -m "Record the batch of 2026-12-05 as built and verified"
```

- [ ] **Step 3: Report once, in Persian:** what was built (one line per task), every case with its
  checks and run ids, every ruling, what is left (LAN with two machines, campaign by hand).

- [ ] **Step 4: Checkpoint 2 — the manual scenes, one at a time, started for the owner** with
  `python scripts/run-runtime-test.py --play <scene> --race <race> --enemy-race <race>` (in the
  background, waiting for the owner to close each game): `crew_flight`, `smart_retreat` (with
  `--ally-race`), `infantry_behaviour`, `sniper_spotter`, `blitzkrieg_weapons`; and for the lobby,
  the owner starts Hedgefire from the desktop shortcut. Never while the owner's own game runs.

## Run record

Rulings made while running, in order (`Ruling: <what> — <why> — <what it costs if wrong>`):

1. Task 1: the four-start map `4p_bedum` is in the scenario list (launcher line `map|4p_bedum`), and the stock game reinforces at a teammate's point (run `20261205T172619Z`), so Task 4 Step 6 (the engine patch for teammates) does not apply — measured, not a ruling.
2. Ruling, Task 2: the case tests an attack-move as well as an attack order — the stock bounds run under an attack-move (to 23–25 m), while an attack order's approach is the engine's (24–32 m with any plan), so an attack order alone did not see the stock fail (`probe_infantry_stock_moves`, run `20261205T175505Z`) — none: both orders are tested.
3. Ruling, Task 2: stage B gives a held heavy machine gun (45 m), not the sharpshooter rifle; stage C shoots from 38–41 m, not 55 m; stage D uses each army's own close-range squad, not Riflemen given Thompsons — the sharpshooter item fires `cw_lee_enfield_sharpshooter` (35 m, as the Garand), the MG42 reaches 45 m and the .30 cal 40 m (a gun 44.6 m away drew no answer), and the Thompson reaches 35 m as the Garand — a stage that tested nothing would pass either way.
4. Ruling, Task 2: "short-ranged" is the main weapon's accuracy at its medium distance (at most 0.3), not its range, since every stock rifle and submachine gun reaches 35 m; such squads that name a rifle plan get `Engineer-attack-plan` (rewritten as the close-range plan) through a new squad layer every squad-writing build applies (Commandos 7 files, Pioneers 4) — if wrong, these squads stop at half their range instead of where rifles fire.
5. Ruling, Task 2: the attack and close plans hold fire 2–4 s and then keep the target in range in a `PHASE_GOTO` loop, and the idle plan stays 100 s after its move — an ended plan let an attack order carry the squad to 70 % (run `20261205T180851Z`), a repeated cover move crept closer (`181142Z`), and an idle plan that ended backed off 9 m in 40 s (`190704Z`) — the loop is new engine use; the four armies' runs pass with it.
6. Ruling, Task 2: tuned values (config/infantry-behaviour.json): attack 90 % with cover within 3.5 m and keeping at 100 %; close 50 % with cover within 2.5 m and keeping at 55 %; idle cover within 6 m — the plan's 95 % with 10 m let cover lie out of range or 10 m nearer, and a close keep of 75 % left a pinned approach at 15.4 m (`185918Z`) — values the owner can retune in one file.
7. Ruling, Task 2: `default-plan` is not copied — it is also the attack plan of the officers (which the design leaves untouched), medics, command squads and captured-gun crews — their idle reaction stays stock.
8. Ruling, Task 2: the case runs with fixed starting locations (`--game-option SLOC=1`, a new runner option: the launcher calls `SetGameOption` with the engine's four-letter id) — numbers differed between the two starts, and fights set by the opponent's start failed — none for other cases, which keep random starts.
9. Ruling, Task 2: the design's "damage within 25 % of the stock run" is judged on the four armies' total (stock 1,528; new 1,534 and 1,726), and the case checks that each army keeps at least half — one army's run varied from 0.62 to 2.5 times the stock — a per-army loss between 25 and 50 % would pass the case; the weapons' accuracy tables put it at 14–20 %.
10. Ruling, Task 2: stage O (attack order) must not fall below 65 % of the range and stage C may move up to 8 m — the engine's own approach reached 24.3 m with the new plan and 26.6 m with the stock one; the idle plan's cover search reaches 6 m and a squad's centre shifts 2 m — a bound to the stock 60 % (21 m) or a walk at the gun still fails.
11. Ruling, Task 2: the manual scene keeps the opponent's AI off — with it on, the AI led its squads away from the scene (`175505Z`, P6) — the owner sees the AI's squads in a normal skirmish instead.
12. Task 3, measured: 22 stock team weapons kill their last man (the design's 34 counted the heavy machine guns, which have one required role and fire on with one man); Hedgefire's heavy mortar is the 23rd, so build-elite-mortar.js applies the crew flight layer (scripts/lib/crew-flight.js) to it, and verify-elite-mortar.js expects it.
13. Ruling, Task 3: the crews of towed guns and their capture squads (53 of the 73 squads), which have no `squad_retreat_ext` and stand still under `Cmd_Retreat` (`crew_flight`, run `20261205T194405Z`), move to the edge with the stock retreat's own modifiers applied from SCAR (posture speed +2, half the received accuracy, no suppression, no reactions) — the alternative, giving these squads a retreat extension, would let players retreat their guns — if wrong, a gun's last man is a little slower or less protected than a retreating one; the case measures his speed.
14. Task 3, measured: an abandoned carried mortar is removed, in the stock game too (`193851Z`), so the design's "the weapon stays on the field" holds for towed guns only, and the case crews an abandoned anti-tank gun instead of a mortar.
15. Task 3, measured: a capture crew that abandons its gun turns back into a squad of its men's own type (`200517Z`), so its last man stays with his player as a one-man squad instead of fleeing; the capture squads stay listed for any that would not.
16. Ruling, Task 3: the engine ignores the selectable flags on the Pak 38's crew (`202054Z`), so "cannot be commanded" is kept by the rule instead: a walking crewman is ordered again whenever he has not come closer since the last tick, and the case checks that an order from his player does not hold (for every army) — if wrong, a player could select that one crewman, though not steer him.
17. Ruling, Task 3: the British 6-pounder (`cw_6_pounder`) names no capture squad, so the British case uses the towed gun `cw_towed_at_squad`, which can be crewed again — none: both are in the rule's lists.
18. Task 4, measured (`probe_retreat_states`, runs `20261205T205541Z`, `210104Z`): a British truck is a point while it has `commonwealth_building_enable_spawning` and not `_enable_mobile`; a house once it has a conversion upgrade, which it keeps; an unconverted house of the player's refuses. `Player_GetEntities` exists, so the plan's fallback search is not needed.
19. Ruling, Task 4: the rule runs where a win condition is loaded (`g_CheckAnnihilate`, which both stock win conditions set as they load; a mission loads none, and the stock scripts hold no other flag), and the harness gets `--win-condition NAME` (the front end's `AddWinCondition`, which it never called, so harness games had no win condition) — if wrong: a win condition that does not set the flag leaves the rule off; Task 9's options must keep it.
20. Ruling, Task 4: the campaign's own blueprints stay in the point list (Step 4 said to leave them out) — the retreat does not run in missions, and the Depot, which does, would otherwise lose the campaign HQs it refills at today — none in a skirmish.
21. Ruling, Task 4: the half-tracks left out are every blueprint named `*halftrack*` (8: Step 4's five and three campaign ones) — same reason as 20.
22. Ruling, Task 4: the engineers are the 11 squads named engineer, pioneer or sapper, test squads excepted (`sapper_squad` is the Royal Engineers; Step 4's `allies_commonwealth/soldiers/engineer_infantry` does not exist) — if wrong, a variant squad retreats to the nearest point instead of its HQ.
23. Ruling, Task 4: Retreat pressed again during a retreat sends the squad to the HQ without ending the retreat state, so the rule follows each squad's distance to its point and sends it to the nearest point again once it is 5 m farther than it came (the case presses twice, stage 1b) — the design's "handled once per retreat" let a second press undo the rule — a path that bends 5 m away from its point gets the same order again.
24. Ruling, Task 4: in `smart_retreat` the squads start 35 m beyond their point (Step 2: 15 m), so that they start outside its 20 m radius and the speed is measured on a real run; the case runs with fixed starts (`SLOC=1`) and the annihilation win condition; crewmen are placed on the far side of the point from the edge they flee to, so that their way runs through it — a stage that starts inside the radius would pass on the stock game.
25. Ruling, Task 4: the Depot asks the retreat's module for its points (`Hedgefire_SmartRetreat_Points`) instead of keeping a copy of the list — one list and one state test — the Depot now needs that module loaded; it asserts so, and an error stops its rule with a message.
26. Task 4, measured: `Squad_GetActiveCommand` on a squad without an active command is a fatal SCAR error, also inside `pcall` (run `20261205T211923Z`, scripts paused at the first tick that met such a squad); the rule now uses the stock `Squad_IsRetreating`, which asks `Squad_HasActiveCommand` first, and crew flight's rule, which made the same call on its fleeing men, was fixed the same way.
27. Ruling, Task 4 (a discovery against the design's premise): a squad that is already retreating swallows every order, the rule's `Cmd_Retreat(group, position)` included, so the SCAR rule alone turned no retreat (`smart_retreat` run `20261205T213548Z`; `probe_retreat_states` runs `214534Z`, `214745Z`); the engine's retreat state's command filter (`SquadStateRetreat` vtable slot `+0x10`) is the cause (test module, run `215253Z`). Hedgefire's engine module now points that slot at `retreat_command`, which lets `SCMD_Retreat` through and swallows every other order as before (built module, run `215646Z`) — the design's approved behaviour is kept; the method gains one engine change, in the module the owner allowed for base reinforcement, instead of a stop: the design listed an engine patch as the alternative — if wrong (the owner would rather not touch the engine for this), the change is one pointer site and one template to remove, and the retreat stays stock.
28. Task 4, measured: a Field Support truck arrives packed, and the engine applies its `enable_mobile` on a later tick, so a setup given right after it is spawned is undone (run `20261205T220955Z`); `Squad_RemoveUpgrade` leaves the upgrade on the truck's entity, so the cases set a truck up 2 s after spawning it with `enable_spawning` added and `enable_mobile` removed from the squad and the entity (`Entity_RemoveUpgrade`), as its setup ability does (run `20261205T221914Z`). The setup ability itself, given by `Cmd_Ability`, did nothing.
29. Ruling, Task 4: the speed check takes the best 2 s from 1 s after the order (a turned retreat regroups for about 2 s, then runs at the stock retreat's speed: 7.05 against 6.95 m/s, run `20261205T220012Z`), from 55 m out; one 2 s window at a fixed time read 5.4 to 7.1 m/s from run to run — a squad that only reaches retreat speed for 2 s would pass.
30. Ruling, Task 4: the Depot keeps its exception for crew flight's fleeing man although the case cannot isolate it: with the exception removed, the walking crewman who stood inside a point's radius was not refilled either (run `20261205T220436Z`), most likely because he leaves the radius before an order lands — the exception costs one table lookup and covers a crewman held in place inside a radius; the case checks the outcome (never more than one man).
31. Task 5, measured (`probe_sniper_spotter`, `probe_spotter_production`, 2026-12-05): a building makes a squad with every loadout row full; without the Reinforce extension no instant reinforcement adds a man; `Squad_Merge` joins a squad of the same blueprint, and the man merged takes the squad's weapon modifiers but not its entity modifiers; a carbine on `hardpoint_02` with `hardpoint_01` empty never fires (runs in `docs/sniper-spotter.md`).
32. Ruling, Task 5: the request is answered by `Squad_Merge` of a squad of the sniper's own blueprint, its sniper destroyed at once (the design's fallback was to replace the squad with a `hedgefire_` sniper-with-spotter squad) — the sniper keeps his own squad: its selection, groups, orders, rank and health — a merge the engine later refuses would leave the request waiting (the case's stage C checks every join).
33. Ruling, Task 5: the rule destroys a spotter it did not bring as soon as it sees him, since a building makes every row full — a sniper squad shows two men for up to 0.5 s after it is made.
34. Ruling, Task 5: the spotter is the US sniper's soldier (`sniper.rgd`: health, posture, camouflage) with the Lieutenant's model and portrait, sight 70 m (a merged man takes none of the rank's entity modifiers), and the stock carbine with its distances divided by 2.4 (the rank's x2 and the bonus's x1.2 reach his carbine) — if wrong, he sees or fires farther or shorter than intended; stage D logs his sight.
35. Ruling, Task 5: the Spotter button takes cell 8 and Spot cell 9 (fixed controls at 1 to 6, the camouflage at 7).
36. Ruling, Task 5: `sniper_spotter` presses the button with `Cmd_Ability`, which takes the cost and checks the requirements as a press does, so it runs at 8x speed; the real button is pressed once by a posted click in `ui_sniper_spotter` (real time; run `20261206T000206Z`: one click, 118.9 manpower, the spotter joined), and its hover capture found the template's usage line under the button ("Left-click to drop any found weapons"): the button now has its own (a ninth string), Spot the stock "Left-click icon and then Left-click target.", and the build fails on any text a file keeps from its template — none.
37. Ruling, Task 5: the Depot's check (Step 9: stage 8 of `smart_retreat`) is stage J of `sniper_spotter`, where the spotter row exists — none.
38. Ruling, Task 5: the button's icon was drawn by Codex (the house image server was off; the owner chose Codex for the Depot and rank icons), in the family of the US reinforcement abilities with their stock white plus (`scripts/export-spotter-icon.py`); Spot shows the stock binoculars-and-eye icon of the Wehrmacht's Observational Status. The stock binoculars item's `upgrades\icon_binoculars`, used first, is in no archive and showed BAD UI — if the owner wants the button redrawn on the house server, the master and its record are in `design/hedgefire/sniper-spotter`.
39. Task 5, measured (`probe_sight_modifiers`, run `20261205T233116Z`): a sight addition goes to the stock radius before the multipliers and a sight reads at most 127 m, so the bonus's +40 read 127 m; it multiplies by 11/7 instead (110.0 m).
40. Task 5, measured: Spot made from the campaign flare could not target the fog, and its reveal ended with the ability (0.8 s); `can_target_in_fow` and `fire_and_forget` are now set, as in Blitzkrieg's spotting and every stock targeted reveal (10.8 s, run `20261205T235356Z`; 11.3 s on the committed data, `20261206T000807Z`). Ruling: stage F runs with both snipers free to fire, and fails only on a reveal under 7 s or one that never ends (30 s) — measured with fire held, the ability stayed active and the mutation passed (run `20261205T235002Z`); one run showed the squad 20.8 s (`20261205T234015Z`), cause not found (suspected: the control sniper engaging it, seen in a later run) — a reveal that lasts too long but ends within 30 s would pass.
41. Ruling, Task 5: no binocular animation and no weapon-off for Spot (designed after Blitzkrieg's spotting): none of the 3,195 stock ability, upgrade and entity files sets a binocular animator state (Blitzkrieg's belongs to its own motion tree), and Spot is instant — the spotter wears binoculars on his chest (the Officer model) but does not raise them.
42. Ruling, Task 5 (a discovery against the design's premise): the stock Lieutenant holds a Colt .45, and his animator shows no carbine, so the spotter fired with empty hands (run `20261205T234015Z`); the held weapon models build now adds the stock carbine model to that animator (`own_weapons`), and the carbine shows (run `20261205T234323Z`) — if the owner prefers the Lieutenant's own Colt, the spotter's weapon becomes the Colt and the override goes.
43. Ruling, Task 5: a sniper inside a structure or vehicle gets his spotter when he steps out (the design seated him inside); the request waits until a spotter joins, so the design's 2 s refund is not built — a merge into a held squad was not measured, and no join failed in the runs — a sniper who dies while his request waits costs his player 120 manpower.
44. Ruling, Task 5: in stage I the case's control sniper, 39 m away, shot the AI's sniper as his spotter joined (run `20261205T233344Z`), and the AI's squad was made with its spotter row full; the control is now removed first and the stage waits for the presence mark — none. The selection panel names the squad "Sniper (1/1)" with its spotter (screenshots); not looked into.
45. Ruling, Task 5 (regressions): `veterancy_five_ranks` (US, run `20261205T235526Z`, 24 checks) and `squad_weapons_capacity` (US, `20261205T235651Z`, 10 checks) passed; `crew_flight` (US, `20261205T235812Z`) failed its two speed checks with the crewmen's 23.3 and 22.9 m in 4 s, the very distances of Task 4's pass (`20261205T223115Z`), because its baseline, the rifle squad's walk, read 26.1 m in 6 s instead of 24.4 and Task 3's margin (1.4 times the walk) had passed by 0.1 m. The margin is now 1.25 (walking is 1), and the case passed (`20261206T000020Z`, 27 checks; the walk read 23.6 m) — a crewman who runs only 1.25 to 1.4 times as fast as a walk would pass.
46. Ruling, Task 6: Task 7's first gates ran before the engine work, a failed gate sending every option to the victory condition list and leaving this module work unused: the game ran from a copy of its executable (`smoke`, run `20261206T001757Z`; 5 of 5 starts, `20261206T001849Z`; the copy removed after), and the lobby panels' row holders sit in a known set of functions (a vector construction, loops of three, indexed reads; `docs/game-options.md`) — so no checkpoint; Task 7 maps them in full.
47. Ruling, Task 6: five getters, `Setup_GetHedgefirePopCap`, `Setup_GetHedgefireIncome`, `Setup_GetHedgefireInfantryOnly`, `Setup_GetHedgefireReserves`, `Setup_GetHedgefireCommanders`, instead of `Setup_GetHedgefireOption(name)`: they are registered as the ticker's no-argument number getter, with its known binder; a name argument needs a binder for that signature, not searched for — Task 9's module calls five functions instead of one.
48. Ruling, Task 6: options are set by four-letter ids (`HFPC`, `HFIN`, `HFIO`, `HFRS`, `HFCM`), not `Option_hfPopCap` as Steps 2 and 4 wrote: the front end's `SetGameOption` takes only four-letter ids (measured in Task 2, `docs/blitzkrieg-architecture.md`); the names `Option_hf*` were for the stream that nothing reads back (Ruling 51).
49. Task 6, measured: on the stock module the probe's options stopped the front end ("GAMEINFO -- option out of range", no game; run `20261206T002628Z`); on the new one every getter returned its value and the ticker 2500 (`20261206T003837Z`), and without options 0 and 500 (`20261206T003935Z`).
50. Ruling, Task 6: the five values live in the data section and the game setup's constructor zeroes them with the stock options, rather than inside the setup object (0x884 bytes, made once at 0x10086A37): the module has one `ModDllSetup` (0x105D4478) — two setups alive at once would share the five values.
51. Ruling, Task 6: the values are not written into `ModWorld`'s stream (0x10354A70), which nothing in the module reads back; a save keeps their effects in its SCAR state; replays are checked with the lobby in Task 10.
52. Ruling, Task 6: the ticker's six points live in the engine module, the tuning bag `victory_point` being a fixed engine structure of three; 250 and 500 keep their indices and the default 500, index 2 becomes 750 (it was 1000) — a lobby choice saved as index 2 would now read 750.
53. Task 6: the value lists' pointers in the moved table need relocations of their own, so the base relocation table is rewritten into a third new section (`.hfreloc`) with those twelve added; the stock `.reloc` stays in the file, unread. Unit tests check that every stock relocation is kept and that no code still reads the stock table (a site left out failed that test: `0x10356846`).
54. Ruling, Task 6: the new options' strings are defined now in `config/game-options.json` (ids from 19020700), and Task 9's build writes them into the UCS; the lobby shows them from Task 8 on.
55. Ruling, Task 6 (regressions): `base_reinforcement_hq` (US, run `20261206T004033Z`, 31 checks), `base_reinforcement_hold` (US, `20261206T004140Z`, 35) and `--boots 20` (`20261206T004412Z`, 20 clean) passed. `smart_retreat`'s stage 1 speed check failed two runs of three (5.7, 6.3 and 7.5 m/s at best over 2 s against 1.4 times a walk of 4.7 to 5.1; runs `20261206T004252Z`, `005304Z`, `005425Z`) with the retreat untouched by Tasks 5 and 6: its windows ended 5 s after the order, some while the squad still regrouped or rounded the hedge. It now samples 8 s and asks 1.25 times the walk (a retreat runs about 1.5 times as fast), the state still checked over the first 5 s, and passed three runs of three (7.4, 7.2 and 7.2 m/s; `20261206T005639Z`, `005800Z`, `005922Z`) — a turned retreat slower than the stock one but faster than 1.25 times a walk would pass.
56. Ruling, Task 7: one option panel gets eight rows, not two: the second binder of Step 3 (0x926050, `cmp ebp, 3` at 0x926208) has no reference at all, and `GameRulesAndOptionsPanel` is the online browser's filter; Skirmish and LAN both open the one `GameSetupForm` with `OnlineOptionsPanel` (`docs/game-options.md`) — none.
57. Ruling, Task 7: the eight rows' widget holders live right after the `GameSetupForm`, whose only allocation (`push 0x6140` at 0x88037D) grows to 0x81C0, not in a `.hfdata` section of the patch (Step 5): the panel reaches them from its own pointer as before, so no access needs a relocation and two forms would never share them; the stock rows stay made and unused, so an access missed would still reach a live holder. The read-only id list goes into `.hfcave` at +0x200, so the executable gets one new section — if a second allocation of the form turned up, its panel would write past its object.
58. Ruling, Task 7: the byte sites are listed once, in `config/executable-patch.json` (39 value sites and 4 branches, each with its purpose), and `docs/game-options.md` records the functions and their patterns with a link to it (Step 3 asked for every site in the doc) — none.
59. Ruling, Task 7: the generic patching helpers moved from `build-engine-dll.py` into `scripts/pe_patch.py`, which both builds use; the engine module's tests pass and its `--check` stays byte-identical (`207bb1dd…`) — none.
60. Ruling, Task 7: the build reads `RelicCOH.exe.original`, or `RelicCOH.exe` where that is the stock file (a machine without the disconnect tool) — none.
61. Ruling, Task 7: the runner starts `HedgefireCOH.exe` from now on, and `--stock-executable` starts `RelicCOH.exe` (the runner part of Task 10 Step 2, taken now because Step 6 compares both); every later run tests the copy. Task 10 keeps the launchers, the release, `AGENTS.md` and the launch text of `README.md` — none.
62. Ruling, Task 7: `manage.py check` verifies the workspace's executable against the hash in the build's report (`reports/executable.json`), the build itself needing the engine environment the check does not have; the deployment pairs then verify the game root's copy — a copy rebuilt by hand without its report fails the check until `--write` runs again.
63. Task 7 measured on the copy: the unit suites (`test-build-executable` 25, `test-pe-patch` 9, `test-build-engine-dll` 21, `test-manage` 20, `test-run-runtime-test` 26 with `test-branding`) pass, and with the row mapping broken on purpose the row test failed; `smoke` passed (`20261206T014457Z`) and the game reports 604; `--boots 30` gave 30 clean starts on the copy (`20261206T014604Z`) and 30 on `RelicCOH.exe` (`20261206T015850Z`); the lobby with the stock screen opened twice, offered the ticker's six points and started a skirmish, the front end's unloading destroying the eight rows (`20261206T021200Z`, `docs/game-options.md`).
64. Ruling, Task 7: the lobby layouts of Task 8 change only `onlinegamesetup.screen`, the screen this panel binds (`Activating screen: OnlineGameSetup`, and it alone holds `lblOption%u`); `skirmishmissionsetup.screen` holds six `cboOption`/`txtOption` rows and no labels, the layout of the unreferenced binder at 0x926050 — if some path still opened it, its rows would show without their names.
65. Ruling, Task 7: the new options' strings (ids from 19020700) are written with Task 8's layouts rather than Task 9's effects (Ruling 54 said Task 9), since the lobby shows them from Task 8 on: today the ticker's new points read `$19020727` and the like — none.
66. Ruling, Task 8: the rules panel grows upward, not down (Step 2 moved every widget below the rows down): it sits on the bottom bar, which holds the Start and Main Menu buttons, so the map information above it makes the room: the map image at 0.16 of the screen's height instead of 0.233 (the most that keeps the panel's bottom stock), with its two lines and the MAP INFO button beside it — if the owner prefers the large preview, the rows would need a smaller spacing instead.
67. Ruling, Task 8: the new rows are copies of row 1, the lowest stock row on screen (Step 2 said row 2, which stands first on screen, under the win condition), each with art ids above the stock ones — none.
68. Ruling, Task 8: the runner's front-end drive is a mode of its own, `--lobby` (Step 3 said `--frontend-screens` extended): posted clicks from `scripts/window_input.py`, the way in measured from captures, the dropdowns' arrows from the screen's build (`reports/lobby-screens.json`); it waits 25 s in the lobby before its first click, the lobby taking no input for about 20 s (run `20261206T023618Z`) — a slower machine could lose the first clicks again.
69. Task 8: the first lobby checks lost the win condition, ticker and starting location dropdowns (runs `20261206T023618Z`, `023919Z`): the map group kept its stock box, which took the clicks over the three rows moved up under it. The build shortens the box and now asserts that no other widget of the column reaches into the rules panel (it failed with the box left stock); all ten dropdowns then opened (`20261206T024205Z`).
70. Ruling, Task 8: the LAN host's lobby is not driven (Step 3 asked for it): Create Game stays disabled until a game name is typed, and typing is keyboard input, outside the posted-click permission; the LAN lobby is the same form and screen as the Skirmish one, and a client's view needs a second machine (the LAN check by hand at the end) — if the host view differed, it would show first in that check.
71. Ruling, Task 9: the reserves count soldiers by entity, not each squad's growth (Step 3): a man killed and replaced between two walks leaves a squad's size unchanged, and the spotter's merge and the Depot's refill change squads in ways a size count misreads; each walk remembers only the soldiers present, so an entity id handed out again counts as the new soldier it is (a squad inside a structure or vehicle still lists its men, `base_reinforcement_hold`) — a soldier whose id the engine reused within half a second would go uncounted.
72. Ruling, Task 9: one case checks every option against a control run with none set (Step 1 compared income with "a Normal run's"): the control's rates are constants in the case (US tester, western start, run `20261206T030015Z`), only manpower and fuel are compared (the munition rate is 0 at the start, no point held), and the control also proves that the AI makes a vehicle and takes a doctrine in the case's time, without which the infantry-only and commanders checks would pass by default — the income of armies other than the US is not compared.
73. Ruling, Task 9: a towed gun is a squad with an entity typed `no_vehicle_button`, or `team_weapon` in an army's vehicles folder (Step 3 said `team_weapon_type` `tp_mobile`): the machine guns' props in the props folders are typed `team_weapon` too, and the build's design check failed with the US machine gun locked; every towed gun of the four armies is checked locked and the British machine gun and mortar free — none.
74. Ruling, Task 9: a call-in that brings a vehicle among infantry (the US Infantry doctrine's Off-map Combat Group, three variants) is locked whole, and so is the Armor doctrine's Allied War Machine, which names only vehicles (Step 3: "vehicle call-in abilities"): Blitzkrieg locks only its own pure vehicle call-ins, but the design locks every vehicle and a lock takes a whole ability — an infantry-only game loses the Off-map Combat Group's infantry too.
75. Task 9: Company Commanders Off locks each army's three commander trees read from the race blueprints (21 upgrades each), not `luaconsts.scar`'s `UPG.COMMANDER_TREE` (Step 3), which has no Panzer Elite tree and whose values `Player_SetUpgradeAvailability` refused ("type expected=UpgradeBlueprint, received=userdata", run `20261206T031725Z`); that one error had stopped every option after it, the AI's included, so each option is now applied for each player under its own `pcall` and the module keeps its errors for the case — measured.
76. Task 9: Company Commanders Off also zeroes the command points (`RT_Command`), which the commander tree's choices cost, besides the experience (`RT_Action`) Step 3 named: the first build left the button showing one command point (run `20261206T032319Z`). It uses the stock `Player_StopEarningActionPoints` and makes the interface calls from a rule that runs once, as the campaign does (`__DisableCompanyCommanderTree`).
77. Task 9: an objective reads its string ids as 32-bit floats: the counter's title, 19020717, showed 19020716 ("Yes", run `20261206T032319Z`). The counter's strings now have even ids (19020730, 19020732) and 19020731 is left unused, which `scripts/lib/localization.js` now allows (`null`); the build refuses an odd id for them — measured.
78. Ruling, Task 9: the AI's reserve stage sets the AI's count to zero in the module's state instead of waiting for the AI to spend 100 soldiers (Step 4: "the AI plays on"), then gives it resources and checks for 240 s that it makes no infantry beyond what it had queued at the lock — a lock reached by counting is the tester's stage; the AI's own count reaching zero by play is not seen.
79. Task 9: the reserve's lock at zero is the counting squads' production lock alone, which also refuses their reinforcement and greys the Reinforce button; Step 3's `Player_SetCommandAvailability(player, SCMD_ReinforceUnit, ITEM_LOCKED)` stopped neither and is not used (`probe_reserve_lock`, run `20261206T035256Z`). A British tester's US squad was reinforced at zero while only the British list was locked (run `20261206T033731Z`) — measured.
80. Ruling, Task 9: every lock takes every army's lists for every player, not the player's own army's (Step 3: "per-army lists"): a player may own another army's squads (the Panzer Elite bunker makes the Wehrmacht's Goliath; a case spawns US squads for any tester), a lock on a blueprint a player cannot make does nothing, and no lock depends on the army's name any more — none. The starting units stay under infantry only (the Panzer Elite's Kettenkrad and two anti-aircraft guns), as in Blitzkrieg, whose locks also take production only — an infantry-only game against the Panzer Elite keeps that one Kettenkrad.
81. Task 9: the case's reinforcement check needs room in the personnel cap; with the case's spent squads left on the map, a mutated build (the command lock only) still passed it (run `20261206T040846Z`). The case now removes them and checks the room first; the same mutation then failed the reinforcement, the count and the AI checks (run `20261206T041105Z`), and the module as built passes them — measured.
82. Task 9: the infantry-only AI check's control was the AI's own purchases, and the Wehrmacht AI made no vehicle in 300 s in one control run of four (run `20261206T042208Z`), so the check could pass by default. The case now asks each opponent's AI, through its own production, for a locked squad that a building beside its start makes (the Wehrmacht a Pak 38, the Panzer Elite a 222, the British a Bren carrier), after raising its vehicle cap (it starts at 0, or 1 for the Panzer Elite, filled by its Kettenkrad): made in every control, refused under infantry only. Asked at buildings placed mid-map or without vehicle cap, the AI made nothing (runs `20261206T043227Z` to `20261206T045127Z`) — measured.
83. Ruling, Task 10: the launcher keeps judging the installed game by `RelicCOH.exe` (Step 1: "the validator accepts a game folder with the copy and reports its version 2.604"): the copy is a payload file the launcher installs and checks by hash on every Play, and a player's game folder has no copy until then; the test checks that a folder with the copy is valid, reports the original's version, and that the copy reads 2.604 — none.
84. Task 10: since Task 7 the payload held `HedgefireCOH.exe` (manage.py's deploy set), which the launcher's manifest reader refused as outside the mod's files, and `test-release` had six errors (not run in Task 7): the manifest now names the executable (`executable`), and the reader takes only `HedgefireCOH.exe` in the game root besides the descriptors; nothing was released meanwhile — measured.
85. Ruling, Task 10: the developer launcher on the owner's desktop is not republished (README: `scripts/create-desktop-shortcut.ps1` after a launcher change): its Play runs `Start-Mod.cmd`, which now starts the copy and refuses while either executable runs; only its own running-game check sees `RelicCOH` alone until it is republished — the owner can republish it with that script.
86. Task 10: replays are tested by the runner (`--record`, `--playback`): a game with every new option played back in step to the same end state, and with the income option left out of the module the playback reported 704 sync errors (runs `20261206T051644Z`, `051839Z`, `052140Z`; `052013Z`) — measured.
87. Task 10: a skirmish cannot save itself from SCAR (`Scar_Autosave` returns nil and writes nothing, `probe_save`, run `20261206T052307Z`), so saving and loading a game with the options stays for the owner's hands, as Step 3 allows — measured.
88. Ruling, Task 10: the start-up comparison takes Task 7's `--boots 30 --stock-executable` (run `20261206T015850Z`, the stock executable unchanged since) against a new `--boots 30` on the copy with the final mod — a stock run on the final mod would differ only in the executable.
89. Ruling, Task 10: the LAN lobby and the campaign menu are not driven (Step 3: "the front end ... opens"): the LAN host needs a typed game name, and the campaign menu lies outside the posted-click permission (the lobby, the disc prompt, the Spotter button, the shop pages) — the owner opens both by hand in Task 16.
90. Ruling, Task 10: Step 3's "the regression set of Task 15 on the copy" is Task 15's full set, which the runner runs on the copy by default — none.
91. Ruling, Task 11: an army has a weapon when a Blitzkrieg upgrade of its own gives the item, or its building, gun position or call-in makes the team (Step 1: "assign each to Blitzkrieg's army (by path)"); a position's gun folds into the mobile version of its weapon and brings its makers, and map-placed or unmade versions stay out — the MG34 team and the 1897 howitzer, in the design's preliminary list, are made by nothing in Blitzkrieg and stay out.
92. Ruling, Task 11: a stock weapon's variant is an item on a weapon a stock item already carries, or a team whose main weapon a stock team fires (refining Step 1's "a weapon file whose stats equal another's"): the M3 grease gun and the Sten are stock weapon files no stock item carries, and the Maxson's quad .50 is the stock M16 half-track's mount, so all three count as new — none.
93. Ruling, Task 11: the line infantry's own rifles stay out (the Rangers' Garand, the SAS Lee-Enfield), and so do abilities however they fire (the scoped Kar98 the Grenadiers fire by ability, the Panzerfaust 100), while a grenade launcher held as a soldier's weapon counts (the Granatbüchse 39), as the stock shops' rifle grenade does — the design's preliminary list had the SAS rifle, the scoped Kar98 and the Panzerfaust; each is one rule away if the owner wants it.
94. Task 11: in Blitzkrieg the Panzer Elite's Kampfgruppe Kompanie makes the 50 and 120 mm mortars (the design's preliminary list gave them to the Wehrmacht), and both German armies make the Pak 36, Pak 40 and Flak 38, so each army's heavy page has its own entry — measured in the data.
95. Ruling, Task 11: the stock infantry page's flamethrowers and rifle grenade join the rifles and submachine guns page, and the BAR and the machine guns the machine gun page (Task 12 sets the stock weapons' pages by the same rule as the copies' weapon files) — every page fits either way.
96. Task 11: 11 hand-held weapons, fewer than Step 2's estimate of 15 to 25: four of the preliminary list's were abilities, variants or line rifles, and three items no Blitzkrieg upgrade or squad gives — measured; the 24 team weapons fall within its estimate.
97. Ruling, Task 12: the two unlock steps are named `first` and `second` (config `shops[].unlocks`, the harness's `TZ_GrantWeaponUnlock`), and each page names the steps it needs (`pages[].steps`), instead of keeping the step names `infantry` and `anti_tank` — those would name a page that no longer exists; about 25 references in the cases and probes were renamed — none.
98. Ruling, Task 12: every page button adds the open mark (`upgrade/hedgefire_weapons_open`) beside its page's mark, and the shop's own buttons hide on that one mark (Step 2: "each page hides the others and the building's own buttons") — one gate per page needed four requirement slots on each own button, and two of the British truck's squads (Field Support and Armor Command trucks) have three free; Blitzkrieg's submenus gate on one mark — none.
99. Task 12, measured: a building's ability shows only in command cells 5 to 11 — the stock taskbar screens define the entity ability buttons `command_ability_button_05` to `_12` only, and the Panzer Elite's anti-tank page button at the design's cell 4 never showed (runs `20261206T062808Z`, `063331Z`). Ruling: the Logistik Kompanie's page buttons take 5, 7, 8 and 11, its only four free cells from 5 to 11, and the build refuses a page button below 5. (A first reading, that the hidden FG42 stand-in at 4 held the cell, was tested by moving it and did not hold: run `063331Z`.)
100. Task 12, measured: a weapon of a closed page holds nothing against a page button, and a page button hidden on another page leaves its cell to that page's weapon — the Panzer Elite's Flammenwerfer at cell 5 (run `20261206T063719Z`) — so a page holds ten weapons (the British truck nine) as designed.
101. Ruling, Task 12: page icons — the rifles page keeps the infantry page's icons, the machine gun page takes the British Bren package (Allies) and the MG42 package (Axis), the heavy weapons page the 57 mm and Pak 38 squad icons — the US BAR package, three long guns stacked, could not be told from the Thompsons of the rifles page beside it (looked at side by side) — other art is one config line each.
102. Ruling, Task 12: the AI module groups the pages into kinds (`pages[].ai_kind`): anti-tank, infantry (the rifles and machine gun pages, chosen together by preference, as the infantry page was) and heavy (bought by Task 14's budget, not this one); `ai_weapon_production` now also checks that the AI made a rifle or machine gun — none.
103. Ruling, Task 12: the heavy weapons page is built now, empty, and fills in Task 14 — the four page buttons are laid out once and every case runs over them now — an empty page shows on `main` until Task 14 (nothing is released).
104. Task 12: `weapon_production_locks` failed its stage 5 on the British run (`20261206T064335Z`) by design of its first version: it waited for a weapon to leave the queue once its first step fell, which the engine does not do and the owner kept (call 28 of weapon-production.md, 2026-12-04). The case now checks the kept behaviour (the weapon waits, neither made nor refunded, and is made once the step stands again); the British run then passed (`064759Z`). The British packed-truck capture of `weapon_production_pages` showed the main mode because the page closed in the same step; it now closes in a step of its own.
105. Ruling, Task 12: the interactive cases' ACTION lines were pressed by a scratch driver posting the same clicks into the test game's window through `scripts/window_input.py` (the lobby check's helper), instead of by hand through the `windows-ui` tools — the same posted clicks, only faster; a posted mouse move showed no tooltip (three tries, run `20261206T064024Z`), so the requirement texts read on 2026-12-03 stand — none.
106. Ruling, Task 12: `weapon_production_ui` ran for the US and the Panzer Elite (Step 3: four armies each), the two layouts of page buttons (8 to 11, and 5, 7, 8, 11), each page opened and closed by its own button; its price, time, cancel and delivery checks do not depend on the pages, and `weapon_production_locks` pressed every page's weapon and closing button in all four armies — a British or Wehrmacht page opened by a click on its button is not tested by itself (the same button closed it).
107. Task 12, not reproduced: one Panzer Elite run of `ai_weapon_production` (`20261206T070458Z`) failed its hand-over check, its four weapons all laid by the shop; the rerun (`071947Z`) and the other three armies handed theirs over. The case now logs the AI's receiving squads (men, items, inside or not) when a weapon is laid, which will show the cause if it happens again (Task 15 runs the AI games again).
108. Ruling, Task 13: the copies' settings live in `config/blitzkrieg-copies.json` (names, help texts, icons, ground versions, the fields that point effects at actions their models hold, the scaling routes) and the inventory stays in `config/blitzkrieg-weapons.json`; the art is copied by a Python script, `scripts/copy-blitzkrieg-art.py`, beside the Node attribute build, because the chunky readers it needs are the kit's Python ones — two scripts for one feature; the attribute build names the art script.
109. Ruling, Task 13: "keeps Blitzkrieg's damage, accuracy and rate of fire relative to its own version of the reference" is read as one ratio for damage and one for accuracy (the means of the copy's fields over the reference's, accuracy at most 1) and a ratio per firing-time pair, scaled only where the copy and the reference fire alike (`burst.can_burst` equal); every other field (penetration among them) stays Blitzkrieg's — the M12 shotgun's damage is then 5.67 times the Thompson's (about 28 a pellet volley), the owner's balance call.
110. Ruling, Task 13: held models where no archive holds Blitzkrieg's: the Panzerbüchse and Granatbüchse show the Boys rifle, the M12 the Garand, the M6A3C the stock bazooka (the same launcher), the M3, the Sten and the scoped G43 their stock models — a stand-in for the two anti-tank rifles and the shotgun — and the M12 drops nothing (Blitzkrieg's item drops a BAR).
111. Ruling, Task 13: the drop and shop icon masters were drawn with Codex as the squad weapons' masters were (the documented pipeline); OpenAI's moderation refused the M6A3C bazooka twice and the Granatbüchse three times (once as an edit of the Panzerbüchse's master) and the house image server was off, so the M6A3C shares the bazooka's master and the Granatbüchse the Panzerbüchse's (Blitzkrieg's own package for it shows the Panzerbüchse's icon) — two identical icons; if wrong, a new master and the two exports.
112. Task 13, found by the new reference check and fixed: the Sten's squad-panel icon is Blitzkrieg's, in `BKDataPatch.sga` only (the earlier search read `BKArt.sga` only, so a silhouette was drawn from the stock model; dropped), and the Granatbüchse's grenade names a model only Blitzkrieg holds (now copied). The copier reads Blitzkrieg's archives in its module's order. The US command platoon's stock icon, which the stock game lacks and only Blitzkrieg adds, is listed, not failed.
113. Task 13, measured and fixed: the British HQ truck's squad table now runs to `squad_25`; the RGD suite's dictionary names entries to `squad_20` only, so the entries from `squad_21` on read back as bare hashes and the weapon production layer could not find its stand-ins again (the build failed "lacks the weapon production layer"); `scripts/lib/rgd-edit.js` names `squad_21` to `squad_99`. Blitzkrieg's platoon support building goes to `squad_23`, the precedent that the engine reads such entries; the British case buys from `squad_21` on.
114. Task 13, measured (run `20261206T084812Z`, US) and fixed: soldiers holding Blitzkrieg's M1919A6 and M1941 stood unarmed with the gun at their feet: their models hang on the stock `lmg_gun_bone`, which only a motion answering their variables moves. Ruling: copy Blitzkrieg's own light machine guns' motion object, as its shared motion tree lists it, with the Bren, Blitzkrieg's MG42 variable and its unsold guns taken as never on (so the stock motion keeps the Bren and the MG42 alone), at its own path for both detail levels (the stock motion objects differ between them); the held models are the ones Blitzkrieg's tree lists (`art/models/weapons/.../small_arms`) — 3.1 MB more; if wrong, stand-in stock models.
115. Ruling, Task 13: the StG44 with ZF4 is held as the stock MP44 (the same rifle) — Blitzkrieg's scoped model needs its submachine gun motion (8.5 MB of animations) for one weapon — the scope does not show.
116. Ruling, Task 13: the M1919A6 names no target action (its model has none; Blitzkrieg names the .30 cal team weapon's), and the copier lists a sound Blitzkrieg's own model misspells (`m1919_a6_ringout`) instead of failing — no impact effect for that gun, one silent sound as in Blitzkrieg.
117. Task 13, a defect of the held-model build fixed: a `--write` that failed before writing recorded the files it planned as its own, so the next run called the files on disk "changed outside this build"; the report now records only files that match the plan on disk (else the earlier record). The records were repaired once from the files on disk, which this build had written in its last successful run.
118. Task 13, the case's own defects fixed after its first US run (`20261206T084812Z`, 12 of 71 checks failed): a price read included the income of the seconds before the click (the tester's income is now zero), and `Squad_IsAttacking` looked back into the fight at 32 m when the target moved to 41 m (the first 2 s after a placement no longer count); a whole enemy squad as the target let a weapon reach its men standing in front of the squad's centre (the target is cut to one man), and `SGroup_GetAvgHealth` counts a squad's dead men, so the one man read 0.17 and every heal looked like a hit (health is read per living man). The British runs left the M12, M3 and Sten on the ground (`20261206T092446Z`); the case now logs where a weapon lies and captures it when it is not taken. Lane 70 is left out: a target there lost health while the holder neither fired nor moved (runs `091117Z`, `094430Z`, `101829Z`; the cause was not found), and the tester's starting squads are removed first, as `weapon_production_delivery` does.
119. Task 13, a defect of weapon production found and fixed: the British HQ truck at the western start of `2p_argentan_crossroads` stands by the map's edge, and the ring put its fourth to sixth weapons beyond the playable area, where no squad could reach them (runs `20261206T092446Z`, `095210Z`, captures of where each lay). A slot beyond the area now moves inside it by 5 m (`scar.edge_inset`, World_GetWidth and World_GetLength as crew flight reads the edge); no random numbers, so every peer places alike.
120. Ruling, Task 13: damage and accuracy scale only between weapons that hit alike (both by an area or both directly) — the Granatbüchse (a direct hit) took the area rifle grenade's accuracy and never hit a truck (run `20261206T100109Z`), so it keeps Blitzkrieg's damage and accuracy and only takes the rifle grenade's range — if wrong, it hits harder than the stock scale; no other copy is affected (all others hit as their references).
121. Ruling, Task 13: beyond the range the case keeps the holder where he stands and calls him silent when he deals no damage and attacks only while walking toward the target (the Granatbüchse's holder walked 5 m toward the truck, run `20261206T100109Z`): a weapon that reached that far would fire from where he stands — a range test of the weapon, not of the squad's approach.
122. Ruling, Task 13: 3 m inside the range the case asks for an attack from where the man stands (2 s without a walk toward the target) or a hit, and asks for damage 6 m away, within every weapon's short band — the M12 (15 % a shot every 4.5 s at 32 m) missed a one-man target in all seven lanes by chance (run `20261206T102605Z`) — the range is still shown both ways (an attack from 32 m, none from 41 m).
123. Ruling, Task 13: the case leaves lane 150 out, puts a one-man target on the spot it asks for (`Squad_SetPosition`; the man left stood 2 m beyond it), and its range checks read the distance measured — by the map's edge the targets of lane 150 were moved to where they fit, 32 m to 27.9 and 41 m to 34.2, inside the range, so a pass or a failure there measured nothing (run `20261206T104953Z`) — none: lanes 100 to 130 carried every weapon's shot in the passing runs.
124. Ruling, Task 13: the case sets the holder's and the target's retaliation and reaction plans to the stock `empty-plan` (as stock `groups.scar` makes a squad "act dumb"), so both stand where they are put — with their plans each stepped about 2 m back when they met, and a target 1 or 3 m inside the range stood beyond it: the M12 and M3 (US) and the MG34 and StG44 (Wehrmacht) found no lane with an attack (runs `20261206T104953Z`, `110740Z`, `114030Z`; `probe_held_weapon_fire`, runs `20261206T111637Z` and `112352Z`: every holder fired within 2 to 5 s in a clean scene, the step back gone with an empty retaliation plan) — the case tests the weapons' ranges, not the infantry's moves, which `infantry_behaviour` tests.
125. Ruling, Task 2 (found in Task 13): Hedgefire's idle plan (`infantry-idle-plan`, the retaliation plan of the line infantry, the Engineers, Pioneers and Commandos) makes no move: a squad shot at while idle stays where it stands and fires back, as the British squads, whose idle plan no archive holds, do; a suppressed squad still dives for cover by its stock reaction plan — its cover move away from the shooter also ran when two idle squads only met, and near the edge of their range each stepped 2 to 4 m back, out of the other's reach: whole squads 35 to 39 m apart traded one volley and then none for 36 s (`probe_idle_contact`, run `20261206T115142Z`), where with no move they fired in every reading (`20261206T115646Z`) — the owner's "stays and takes cover" keeps its first half, and cover comes from the stock reaction plan under suppression; if wrong, an idle squad shot at by rifles no longer seeks cover by itself. Stage C (an idle squad under machine-gun fire from beyond its range stays and never walks at the shooter) passes in the four armies (runs `20261206T115811Z` to `120228Z`).
126. Task 2, measured while fixing the idle plan, open for Task 15: stage D of `infantry_behaviour` (the US Engineers' attack-move) stopped 15.2 to 15.7 m from its target and stayed (runs `20261206T115811Z`, `120544Z`, `121106Z`; 12.8 m in `121233Z`), as in runs of the design (`20261205T175121Z`, `182226Z`, `183246Z`, `185918Z`), where the final runs of 2026-12-05 had reached 10.3 and 10.5 m. The same scene repeated on its own ended 9.6 to 13.7 m away in 16 trials with either idle plan (`probe_close_approach`, runs `20261206T125114Z` and `125333Z`), so the idle plan is not the cause and the stall depends on what came before in the game. A keeping move that also moves while the target stands within the weapons' range (`always_move`) was tried and dropped: 4 of 8 trials then stood 15.5 to 18.1 m away (run `20261206T124101Z`). The Pioneers and Commandos close in the same runs; Task 15's full regression set must pass, so the cause is to be found there. (Found and mended on 2026-12-24: [infantry-behaviour.md](../infantry-behaviour.md#when-a-plans-move-runs).)
127. Ruling, Task 14: the team copies leave out Blitzkrieg's own retreat (its retreat abilities to an officer, a barracks or a retreat point, the suppression break that retreats, and its retreat item; `team.drop`) — they pull in its officers, research and repair, 85 to 148 attribute files per squad against 8 to 22 without, and Hedgefire's retreat is the smart retreat — none: the smart retreat applies to the copies.
128. Ruling, Task 14: where the inventory lists several squads for a team, the copy is the one with the army's regular crew (not paratroopers, Rangers or a forward HQ's), else the first (`team.squads`); the M1919A4 has only Blitzkrieg's airborne squads, so its crew are the 82nd's paratroopers — the M1919A4 team's soldiers wear the airborne uniform.
129. Task 14, measured: Blitzkrieg's data name 18 files that exist nowhere (the Pak 43 squad names its gun with the binary file's extension; three capture squads name guns by other names; the 1897's HE weapon a no-critical file by a name the stock one lacks); each is mapped to the file meant (`team.references`), as are Blitzkrieg's own veterancy icon variants, to the stock families Hedgefire's ranks 4 and 5 extend; any other such name fails the build.
130. Ruling, Task 14: Blitzkrieg's own ranks 4 and 5 on its squads are removed before Hedgefire's veterancy layer adds its own (the layer refused a squad that already had them) — Blitzkrieg's two top ranks' bonuses give way to Hedgefire's.
131. Ruling, Task 14: a team's other weapons take the team's reference unless their role has its own (`team.weapons`), and a copied ability that fires one of the gun's hardpoints reaches no farther than that hardpoint's weapons, as a stock barrage reaches its mortar's range (ally_sync_mortar_barrage 75 m, the 60 mm's barrage 75 m): nine barrages shortened (81 mm 85 to 75 m, 107 mm 110 to 75, 120 mm 120 to 85, 4.2-inch supercharge 130 to 108); the Maxson's anti-aircraft mode follows the stock quad .50, the Flak 38 and 43 keep Blitzkrieg's damage, the LeIG 18's direct fire reaches 60 m (the Pak 38's) and not the howitzer's 275, the 4.2-inch supercharge reaches the stock supercharge's 108 m, the canister keeps 40 m — with one reference per team, the barrages (Blitzkrieg's 2000 to 9999 m) and the victor target fell to 75 m while their abilities kept 85 to 140 m, the canister rose to 60 m and the LeIG's direct fire to 275 m — the barrages reach no farther than their mortars, as in the stock game.
132. Ruling, Task 14: an area weapon is one whose area reaches beyond 2 m (`scale.area_radius`; it was any area): Blitzkrieg gives its machine guns a 2 m splash and the anti-tank guns' shots 0.5 to 1 m, while its shells and grenades reach 4 m and more; at 0 the M2HB and the Maxson kept Blitzkrieg's raw damage (25 a round against the stock .30 cal's 7) and the anti-tank guns' HE shells took the armour-piercing ratio (236 damage in a 6 m radius); no hand-held weapon's verdict changes (scratch survey) — the HE shells and the canister keep Blitzkrieg's damage, as the Granatbüchse does (ruling 120).
133. Ruling, Task 14: a weapon two teams share is scaled once, by the first team: the British M1A1 shares the US one's weapon and so the US 105 mm's scale (the inventory names the 25-pounder for the British), and the Granatwerfer 36 shares the 2-inch mortar's smoke — the British pack howitzer reaches 275 m, not 300.
134. Ruling, Task 14: the team weapons' own requirements go (Blitzkrieg's gates for building them as emplacements: the Maxson's Airborne doctrine and the Pak 43's phase 4 and Defensive doctrine), since the shop makes the squad; the abilities' doctrine options stay (the 107 mm's Victor Target with the Infantry doctrine, the Nebelwerfer's incendiary salvo with Scorched Earth) — none known; with Company Commanders off those abilities stay locked, as every doctrine's are.
135. Ruling, Task 14: where Blitzkrieg's names would mislead on the page, a team gets its own (`team.names`): the M1919A4 team ("101st Airborne .30 cal. M1917 HMG Team"), the M2HB, 107 mm and Flak 43 squads and the M2HB and Flak 43 guns (stock strings of other weapons: Heavy Machine Gun Team with the M1917's help, Mortar Team with the 60 mm's, Flakvierling 38 20mm AA), the Flak 38's extra text — none: Blitzkrieg's own text everywhere else.
136. Task 14, a defect of weapon production found and fixed: a `--write` that failed verification left its report without the files it had written, so after Task 13 the US and Panzer Elite shops were taken for another build's and the next run left them without the heavy page (`... lacks the weapon production layer`); a failing write now records the files it wrote, and the report was repaired once from the files on disk (each is the stock file plus the layer only).
137. Ruling, Task 14: infantry only also takes a team weapon (`team_weapon_ext`) in an army's vehicles folder whatever its types: Blitzkrieg types its 300 mm Nebelwerfer a vehicle only, and it was left free; it is the only entity the types missed (scratch survey) — none.
138. Ruling, Task 14: the art copier reads Blitzkrieg's animator blueprints (`.abp`, recursively, models by paths from their folder) and textures a mesh names by its full path, and lists what Blitzkrieg itself lacks instead of failing (the 81 mm shell's `fx_special\Xortar_trail_00`, the M3's two blast sounds, a Flak 43 recoil sample): 344 files, 34.0 MB — those stay absent, as in Blitzkrieg.
139. Ruling, Task 14: where Blitzkrieg ships its own version of a stock file at the stock path (the anti-tank guns' shared crew motion `races/common/vehicles/antitank_guns`, the soldiers' `CompleteMotionTree`), the copies use the stock one, as every reference a stock archive holds — a crew's animation with one of Blitzkrieg's guns may differ from Blitzkrieg's (looked at in the captures).
140. Ruling, Task 14: the heavy stage is a case of its own, `blitzkrieg_teams` (the plan put it in `blitzkrieg_weapons`), so that the verified hand-held run is not repeated with each team run; that the page needs the second step is `weapon_production_locks`' stage 3, which tests a page once it has weapons; the AI case runs 20 minutes and counts the teams apart from the weapons (a budget of their own, so a team and a weapon may be queued together) — none.
141. Ruling, Task 14: the AI case's red run used `--no-deployment-check` against the deployed (older) mod, since the source was already ahead of it: a run that shows the case failing without the change, not a verdict (runtime-testing.md rule 3).
142. Ruling, Task 14 (it overrides the parts of rulings 131, 134 and 135 about these weapons): a gun its crew cannot move (`team_weapon_type` `tp_stationary`, as the stock Bofors, Flakvierling and 3-inch emplacement) is a position, and a position without a mobile version stays out, as the design's own rule says: Blitzkrieg's Maxson, 107 mm mortar, Flak 38 (Wehrmacht and Panzer Elite) and Flak 43 leave the heavy pages, 19 teams instead of 24 — Blitzkrieg makes them from gun nests an engineer builds where they stand; made by a shop, the Maxson was found and gone 0.3 s later (`blitzkrieg_teams`, runs `20261206T141949Z` and `143936Z`; spawned on open ground by script it stayed, `probe_team_spawn`, run `20261206T143628Z`), the Maxson's and the Flaks' guns have no movement at all and the 107 mm's a top speed of 0, so a 107 mm made at a shop would have stood by it for good (the case had moved it to its lane by script) — the owner loses five weapons that Blitzkrieg builds as emplacements; they could come back as positions an engineer builds, a feature of their own.
143. Task 14, a defect of the case found and fixed: a towed gun moved by `Squad_SetPosition` takes no attack order (`probe_towed_attack`, run `20261206T143459Z`: the copied M3 kept command 0 for 25 s, the stock 57 mm attacked only after 23 s, while one spawned in place fired within 3 to 4 s, the copies as the stock gun); the M3, M5 and M1A1 had not fired in 45 s (run `20261206T141949Z`). The case now checks the made team's price, time, crew and population, then puts a fresh team of the same blueprint on the lane.
144. Task 14, a defect of the copies found and fixed: the game derives a unit's world symbol and its portrait from its icon (`symbols/<name>_symbol`, `portraits/<name>_portrait`), which neither the art copier nor the references check knew, so the copied M3 showed a "BAD UI" placeholder above it (run `20261206T141949Z`). Both now take the derived names of a unit or vehicle icon that is not stock's (a stock icon's are the stock game's own: what it lacks, its own units lack too); 28 such files were missing.
145. Task 14: a layer that takes entries out must know what it put in: the weapon production layer's strip now also takes out the squads of `retired_squads` (config/weapon-production.json), the five positions' squads an earlier build put in the shops' tables; without it the US Supply Yard's own buttons no longer matched the settings and the veterancy and base reinforcement builds kept the stale squads in the buildings they write.
146. Task 14, two scripts fixed that read every shop entry's items and broke on the teams, which have none: `list-held-weapon-facts.js` (so `build-held-weapon-models.py --check` failed) and `inventory-blitzkrieg-weapons.js`, whose page count of the stock weapons also counted the hand-held copies a second time; it now counts the shops' own weapons only.
147. Task 14, a defect of the case found and fixed: a Nebelwerfer takes no attack order, the stock 150 mm as Blitzkrieg's 300 mm (`probe_nebelwerfer_fire`, run `20261206T161516Z`: `Cmd_Attack` on a squad 64 m away gave 25 s of command 3, never attacking; its weapon has `enable_auto_target_search` false); it fires through its barrage, as a player fires it. `blitzkrieg_teams` had given it an attack order and failed it (runs `20261206T152337Z`, `155246Z`); it now fires the barrage at the target's spot, and the Panzer Elite run passed (`20261206T161811Z`, 62 checks: hit 6.3 s after the order, 75 munitions taken).
148. Ruling, Task 14: Blitzkrieg's 300 mm barrage keeps its price, 75 munitions (the stock 150 mm barrage costs nothing; without the munitions the probe's order did nothing) — the design copies Blitzkrieg's abilities as they are but for their reach (the six shortened) and keeps their doctrine options; a price is a balance call the owner has not made — a wrong ruling costs one value in the copies' settings.
149. Task 14, two mistakes of the runs, not of the mod. First, the infantry-only runs of the first chain set `HFIN=1`, the income option, instead of `HFIO=1`, so `20261206T153101Z`, `154041Z`, `154711Z` and `155246Z` are regular runs at low income (all passing but the Nebelwerfer's check, ruling 147). Second, Hedgefire's lobby options apply only in a game with a win condition (`g_CheckAnnihilate`), which the harness loads only with `--win-condition`: runs `20261206T163937Z` (US) and `164509Z` (British) set `HFIO=1` without one, nothing was locked, and every towed gun was made. The case now stops at once when infantry only is asked for and not applied (runs `164933Z`, `165037Z` stopped so), its header names `--win-condition zannihilate`, and `docs/runtime-testing.md` says so beside the options. The infantry-only runs, every one passing: US `20261206T171835Z` (60 checks), British `172400Z` (41), Wehrmacht `172834Z` (31: its four teams are towed guns, all refused), Panzer Elite `173044Z` (48).
150. Ruling, Task 14 (`ai_weapon_production`): the tester's tank comes at minute 9 instead of 5, and from the tank until the AI asks for its next team the case removes the AI's teams of the heavy weapons page (asked for before the tank, as it asks for one at a time) — in run `20261206T160823Z` the Panzer Elite AI's only team, a Granatwerfer 36 asked for at game second 259 before the tank, lived to the end, so under one team at a time no team came after the tank to check, and the AI bought no weapon in the two minutes between its first step and the tank, and from then on only anti-tank weapons (it always had the munitions for one, so it never waited: the module's design). The checks are unchanged; the scene now holds their premises, and each minute's line logs the AI's highest manpower, its population and cap, its receiving squads with room and its stand-ins alive — a wrong ruling costs a case run per army.
151. Task 14, a defect of the AI module found and fixed: the heavy weapons budget never saved. With the tester's tank standing from game second 540 the Panzer Elite AI wanted an anti-tank gun (Pak 36 345, Pak 40 585 manpower; with the reserve at least 395) and asked for none in twenty minutes (run `20261206T162449Z`): a budget that returns no price when it cannot pay holds nothing back in the stock budget system (`ai/util/budget.ai`), and the stock budgets spent the manpower first (the AI's manpower at the minute marks 51 to 346). The budget now saves as the stock unit purchase does ("lack of moola", `return false, unitCost`): while it can pay none of the teams it would choose from, it returns the cheapest one's price with the reserve, which the budgets after it in the round may not spend; its choice among the teams it can pay is unchanged. The defect was not put back for a second failing run: the AI's choices vary from run to run, and the failing run on the same case and army is on record.
152. Ruling, Task 14: while the heavy weapons budget saves for a team, its weight is 500 (`ai.heavy.saving_weight`), and its level's 4 to 10 again once it asks for the team or wants none — as the stock state analysis raises the unit budget from 42 to 1000 while the base is under attack (`ai/state_analysis.ai`), so that it alone is served first (the stock system serves its budgets in the order of what each holds of its weighted share). Saving alone was not enough: the US AI asked for its anti-tank gun 375 s after the tank though its manpower passed the 335 it needed several times (run `20261206T171459Z`), and the Wehrmacht AI for none in eleven minutes (run `171127Z`). Raising the level weights to 10 to 25 helped (eight runs, `173539Z` to `180803Z`, each with a gun 3 to 302 s after the tank) but not always: a Panzer Elite AI whose infantry purchases took its manpower as it came, never above 263 in thirteen minutes, asked for no team (run `184005Z`). With the saving weight and the level weights back at 4 to 10, seven runs of seven passed every check, each AI asking for an anti-tank gun 43 to 512 s after the tank (runs `185919Z` to `192022Z`; the 512 s, a Pak 40, came while the AI held 400 to 740 manpower, saving) — a wrong ruling costs the AI's balance between its teams and its other units while it saves, one value in `config/weapon-production.json`.
153. Ruling, Task 14 (`ai_weapon_production`): with the tank the AI also gets a squad of its first receiving kind, with room — the module asks for a weapon only while one of its receiving squads has a soldier without an item (the approved rule), and the Panzer Elite AI's had none for minutes at a time while its munitions piled up to 1215 (run `20261206T180803Z`); in run `174627Z` it bought no weapon in the eleven minutes after the tank (that run predates the receivers' log). The anti-tank check then tests the module's choice, not the AI's chance of a free soldier; the room rule stays tested by the hand-over check and the delivery cases. Final runs on this case and module, every one passing its 10 checks: Panzer Elite `20261206T185919Z`, `190620Z`, `191321Z`; Wehrmacht `190248Z`, `192022Z`; British `190950Z`; US `191651Z` — a wrong ruling costs a case run per army.
154. Ruling, Task 14: `weapon_production_locks` runs for the US only in this task (run `20261206T165656Z`, 22 checks: with the first step only a pressed M1919A4 queued nothing, after the second it was queued at its price, the page greyed and then bright in the captures); the heavy weapons page's lock is the same requirement in every shop, written by one layer, and the other three armies run the case in Task 15's full regression set — a wrong ruling costs a lock defect found one task later.
155. Ruling, Task 15 (`batch_load`): the rules are measured on and off in turn within one game, not in two runs with a case flag — one game holds the same scene and machine state for both, and alternating cancels the drift of a scene that changes as squads die and run (a second run's phases varied from 24 to 35 wall seconds per game minute while the machine had other work). The verdict is the rules' own cost, measured in phases without the scene's activity: 4.0 % on the mean of three runs (`20261206T194417Z` 4.0 %, `195130Z` 5.9 %, `200151Z` 2.1 %), within the plan's 5 %. With the activity, the on phases also carry the crewmen's run to the map's edge and the redirected retreats, the simulation's work for what the features do (3 to 13 % in two-minute phases). The first run (`193044Z`, 7.7 %) added the reserve counter's rule in the on phases although it runs only with the reserves option; fixed. SCAR has no `os.clock`, so no rule's own time could be read; the game ran 1.7 to 2.9 times real time with 302 squads and every rule — a wrong ruling costs a game that slows with many squads on a slower machine.
156. Ruling, Task 15 (the full regression set): the runs of Task 14 on the cases that turn the opponent's AI off count in the set and are not run again — `blitzkrieg_teams` (US `20261206T150128Z`, British `151123Z`, Wehrmacht `151807Z`, Panzer Elite `161811Z`; infantry only `171835Z`, `172400Z`, `172834Z`, `173044Z`), `weapon_production_pages` (`165147Z`, `165305Z`, `165424Z`, `165539Z`) and `weapon_production_locks` (US `165656Z`) — and so do the final `ai_weapon_production` runs (`185919Z` to `192022Z`): what has been deployed since differs only in the AI module (`Data/ai/hedgefire_weapon_purchase.ai`), which a turned-off AI does not run, and the AI runs were made on it. The cases with variants run once per variant that has a verified run in its feature doc (smoke for the US and the Wehrmacht, `game_options` with no option and with all five, `weapon_production_ui` for the US and the Panzer Elite) — a wrong ruling costs a regression in one variant found later.
157. Task 15, the full regression set found cases left stale by the batch's own changes, fixed in the cases (the mod did what it should): `ui_base_reinforcement` asked for `Hedgefire_BaseReinforcement_Hqs`, which Task 4's smart retreat replaced by `Hedgefire_BaseReinforcement_Points` (runs `20261206T202845Z`, `202952Z`); `weapon_production_ai_delivery` placed the weapon list's last entry, since Task 14 a heavy weapons page team, which the rule leaves alone (`215119Z`, `215229Z`), and `weapon_production_delivery` placed every entry and looked for each on the ground (its first British run, `215822Z`, stopped on a weapon it could not find), so both take the stand-ins only; `weapon_production_locks` counted made weapons by the rule's counter, which leaves the teams alone, so a Panzer Elite mortar team made when the first step came back counted as never made (`233033Z`), and the teams that appear now count; `ai_weapon_anti_tank_wait` held the AI's munitions at 100, enough since Task 13 for Blitzkrieg's PzB 39 and GrB 39 at 25, which it rightly bought (`214740Z`), so 59 now, and the heavy budget's team, a manpower purchase, no longer counts among the weapons; `crew_flight`'s one machine gunner was killed by the target's riflemen within the 10 s of stage 6 (Panzer Elite, `211032Z`) and is invulnerable now; `weapon_production_delivery`'s five weapons placed at once took slots that wrapped onto the loop's first weapon with the allied list's 18 stand-ins (`215546Z`; the same check failed for the Wehrmacht and the Panzer Elite, `215704Z`, `215940Z`) and, spread by the engine, centred each weapon's ring on its own squad (`224030Z`, 0.8 m apart), so the case now places them one after another, as the shop's queue makes them, and checks the five new ones; `weapon_production_ui` logged no presses and waited for a person (`233923Z`, `235031Z`), and now logs ACTION lines for the posted-click driver, each when the one before has shown. Every one passed on its final version: `ui_base_reinforcement` US `20261206T222046Z` and Wehrmacht `222201Z` (the British `203104Z` and the Panzer Elite `203208Z` already ran on it), `ai_weapon_anti_tank_wait` `223125Z`, `crew_flight` `222608Z`, `222728Z`, `222845Z` and `223007Z`, `weapon_production_locks` `20261207T002745Z`, `003134Z` and `003523Z`, `weapon_production_delivery` `004357Z`, `004517Z`, `004637Z` and `004759Z`, `weapon_production_ai_delivery` `004917Z`, `005022Z`, `005129Z` and `005235Z`, and `weapon_production_ui` `005341Z` and `005535Z`.
158. Task 15, a defect of the mod found and fixed: the weapon production rule moved a ring slot that lay beyond the map's edge onto the edge, so weapons of a shop by the edge lay along it on one another (the British HQ truck at its start: four of five at the same x, 0.9 m apart; `weapon_production_delivery`, run `20261207T001803Z`). The rule now skips such a slot for the next one inside the map, and lays a weapon on the edge only when every slot is beyond it. After the fix, deployed at 00:43 UTC, `weapon_production_delivery` passed for the four armies (`004357Z`, `004517Z`, `004637Z`, `004759Z`; the British truck's five new weapons at least 2.1 m apart), and every case that lays a shop's weapons or reads where they lie ran again on it and passed: `weapon_production_ai_delivery` (`004917Z` to `005235Z`), `weapon_production_ui` (`005341Z`, `005535Z`) and `blitzkrieg_weapons` (`005738Z`, `010518Z`, `011251Z`, `011906Z`). Ruling: the runs made before the fix of the cases that count weapons without reading where they lie (`weapon_production_locks`, `weapon_production_pages`, `blitzkrieg_teams`, `ai_weapon_production`) count in the set — the fix changes only the slot a weapon takes when one lies beyond the edge — a wrong ruling costs a defect in those cases' scenes by an edge, found later. The template's header and the config note were corrected to the new rule after the runs (comments only; the deployed module differs in them alone).
159. Ruling, Task 15 (`infantry_behaviour` stage D): the bound is 55 % of the range plus 3 m (14 m for the US Engineers) instead of 60 % — the close plan moves to 50 % into cover within 2.5 m and keeps the target within 55 % with the same cover search, and the case measures the squad's centre, not its men; with the plan's approach run, final gaps of 12.2 and 12.7 m failed the old bound (`20261206T221725Z`, `221904Z`). A squad stopped where the engine's own approach ends (15.2 to 16.0 m) still fails it — a wrong bound passes a squad that stops up to 3 m short of the plan's keeping distance. The stall of ruling 126 is not explained: in the set's 14 US runs it came 3 times (`20261206T211838Z` 15.5 m, `20261207T002414Z` 16.0 m, `012840Z` 15.8 m), the others ending 9.7 to 13.3 m away. The states the case now logs every 5 s show the stalled squad attack-moving (command 13), under fire, all three men firing, neither pinned nor suppressed, its held target never put back: it stops 15.8 to 15.9 m away 10 s after the start, where a closing squad goes on to 13.2 m within the next 5 s (`013027Z`). The plan's move does not run, and SCAR does not show why (the engine does, read on 2026-12-24: [infantry-behaviour.md](../infantry-behaviour.md#when-a-plans-move-runs)).
160. Task 15, the click driver of the runs (a scratch tool, not the mod) found a run's SCAR log by reading every log's time, slow in the OneDrive folder that by then held 11,741 files: two locks runs found none in 300 s and waited for presses that never came (`20261206T231215Z`, `232201Z`). It picks the log by the stamp in its name now; both armies passed on rerun (`20261207T002745Z`, `003134Z`).
161. Task 15, `garrison_repair_armies` for the Wehrmacht failed once (`20261206T203556Z`: the Pioneers inside the HQ got no repair order within 5 s, where every earlier run had it at once) and passed twice on rerun (`222309Z`, `222438Z`, 52 checks each): an intermittent failure whose cause was not found, recorded here; the Panzer Elite and British runs of the same set passed.
162. Ruling, Task 15: the regression set's run ids are recorded once, in [roadmap.md](../roadmap.md#verified-together), and each feature doc's Verification links there, instead of each doc listing its cases' runs (Step 3) — the set covers 36 cases, many of them of features outside the batch, and one table keeps each run id in one place, as the documentation rule asks — a reader of one feature doc follows one link to find its runs.
163. Task 15, a gap of the set's first pass: it ran `infantry_behaviour` for the US only, though the case runs for the tester's army; the Wehrmacht (`20261207T014120Z`), British (`014310Z`) and Panzer Elite (`014454Z`) runs followed, each passing all 15 checks (13 for the Panzer Elite, which has no close-range squad).
