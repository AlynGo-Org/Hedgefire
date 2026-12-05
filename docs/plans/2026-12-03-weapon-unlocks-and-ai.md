# Weapon unlocks and AI weapon purchases implementation plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use `running-a-plan` to implement this plan. Run every
> task to the end in one go; the Execution protocol below is the complete list of stops. Steps use
> checkbox (`- [ ]`) syntax for tracking. Do NOT use superpowers:executing-plans or
> superpowers:subagent-driven-development — both are banned (global rules §9, §10).

**Goal:** each army's shop weapons unlock in two steps (the infantry page with the first, the
anti-tank page with both), and the skirmish AI buys weapons through the shop's own queue like an
ordinary player and hands each to one of its squads, as approved by the owner on 2026-12-03.

**Spec:** [`../weapon-production.md`](../weapon-production.md), section "Unlocks and the AI (designed
2026-12-03)", commit `873b833`. The spec wins over this plan.

**Architecture:** the locks are attribute data: each stand-in squad gets its page's unlock as a
requirement with reason `usage` (`scripts/lib/weapon-production.js`, written by
`scripts/build-weapon-production.js`). The AI's purchases are a new AI module,
`Data/ai/hedgefire_weapon_purchase.ai` (from the template `scripts/templates/weapon-purchase.ai`),
registered as a munitions budget by Hedgefire's copy of the stock `ai/default.ai`; the steering is
Hedgefire's copy of `ai/rules_tech_purchase.ai`. Both copies are the stock files with edits listed in
`config/ai-scripts.json`, applied by `scripts/lib/ai-scripts.js` (the pattern of
`scripts/lib/scarutil.js`). The SCAR delivery rule hands an AI player's weapon to one of its squads.

**Tech stack:** Node.js with the bundled RGD Suite (`scripts/lib/rgd-edit.js`, its `SgaArchive`),
SCAR and the AI's Lua (both Lua 5.0: `table.getn`, `math.mod`, no `#`), the runtime harness
(`docs/runtime-testing.md`), the `windows-ui` tools for posted input to the test game's window.

## Execution protocol

Run every task and every step to the end without stopping. Do not report between tasks and do not ask
whether to continue. None: no step needs a person, and no gated action is planned (no push, no
release, no merge; `_Modding` commits go on `main` by the owner's decision of 2026-11-07). The posted
clicks and mouse moves go only to the test game's window, under the owner's permission for weapon
production of 2026-12-02. Run the whole plan, then report.

Everything else is a ruling: decide it with the spec as the authority, record it in the spec's "Calls
made here" (numbered on from 28) or in the final report as
`Ruling: <what> — <why> — <what it costs if wrong>`, keep going.

## Global constraints

- Base: stock Tales of Valor 2.602; every original file stays untouched (`python scripts/manage.py check`).
- English in every file; the owner is answered in Persian.
- Never touch the concurrent Codex session's `xvidff.*` files; stage files by name, never `git add -A`.
- Before each commit: `python scripts/check-identity.py --tracked --git` prints `clean`.
- Every gameplay behaviour passes an in-game case before it is reported (`docs/runtime-testing.md`):
  report the case, the army, the checks and the run id. Never start the game while the owner's own game
  runs: `Get-Process RelicCOH -ErrorAction SilentlyContinue` must print nothing first.
- Do not change `workspace/` while a run is going.
- A SCAR rule never raises (its body under `pcall`). The AI module never raises into the stock AI:
  its budget function and its set-up run under `pcall`, and an error stops that budget only.
- Building and squad files are written only by the patched RGD writer (`node scripts/verify-toolchain.js`);
  squad files change here, so the start-up check (`--boots 20`) runs before the report.
- `docs/changes.md` gets its line in the commit that builds the change.
- Owner decisions to keep (spec, "Wanted"): the steps table of section 7; the anti-tank page needs both
  steps; the AI buys like an ordinary player through the shop's own queue; mild steering of the
  Wehrmacht AI only.

## Facts this plan relies on (read 2026-12-03 while planning)

- **The AI scripts** are plain Lua in `WW2Data.sga` (`Data\ai\*.ai`, CRLF), readable with the bundled
  `SgaArchive` as `scripts/lib/scarutil.js` reads `scarutil.scar`. The module's data folder
  `Hedgefire\Data` is mounted before `WW2Data.sga` (`[data:common:01]`), so `Data/ai/default.ai` in the
  mod replaces the stock file. Blitzkrieg ships its changed AI scripts in `BKData.sga`.
- **Budgets** (`ai/default.ai`, `ai/util/budget.ai`): `ai_budget:add(name, function, weight,
  munitions_only, max)` in `InitializeStrategies` (run at start and by `Reset`); munitions budgets run
  every 5.75 s once the build order phase is over, in the order of their totals; a purchase function
  gets the resources left after the tasks already requested and returns `true, cost` after a request,
  or `false[, wanted]`. `s_budget_info[MUNITION_BUDGET_TYPE].defs` lists `{budget, task group}` pairs
  whose requests that never started are killed and refunded each round.
- **The stock add-on purchase** (`ai/strategy_addon_purchase.ai`) is the precedent: candidates from the
  production list, `Task_CountPBG`, `ResourceAmount_Has`, `Request_Production(s_selfplayer, group,
  priority, item type, pbg, DEFAULT_HERO_ID)`. **The stock unit purchase** asks
  `AIProduction_CanProduce(s_selfplayer, PITEM_Spawn, pbg, id)` with the id of
  `AIProduction_GetProductionItemIDAt`, prices squads with `SquadStats_GetCost(s_self_modplayer, pbg,
  DEFAULT_HERO_ID)` and requests with `Request_Production(..., PITEM_Spawn, pbg, 0)`. That path made 17
  stand-ins in the first build (run `20261202T123916Z`) while every page was closed: a page's
  `display` gate does not stop the AI.
- **Counting:** `UtilPBG_CountTotal(pbg)` = squads alive or being made plus every request
  (`ai/util/count_util.ai`). **Enemy vehicles:** `ArmyEval_TotalEnemyRatings()` returns class ratings
  indexed by `k_light_vehicle_classID`, `k_medium_classID`, `k_tank_classID` (1-based,
  `ai/util/demand.ai`). The British HQ trucks have class rating 0, so they never count.
- **Difficulty:** `AIPlayer_GetDifficultyLevel(s_selfplayer)` against `AD_Easy`, `AD_Standard`,
  `AD_Hard`, `AD_Hardest`; `default.ai` caches it in `s_diffLevel` at start and in `Reset`.
  `Axis_SpecialTechBuildingRules` returns 0 at once on Easy ("no rules for easy"), so the Kampfkraft
  Centre's dice roll exists at Standard and above only.
- **The AI writes no log a run collects:** no `print` or `aitrace` line of the AI is in any log of the
  AI runs of 2026-12-02. SCAR (`WW2Mod.dll`) has `AI_DoString`, `AI_IsEnabled`, `AI_IsAIPlayer`,
  `AI_GetDifficulty`, `AI_SetDifficulty`; the front end has `SetPlayerAIDifficulty`. Their behaviour is
  measured in Task 2.
- **Requirements:** every requirement kind has `ui_name` and `reason`. The stock data names the unlock
  blueprints with `required_player_upgrade` (Level 1 and 2 Production, the Kampfgruppe Kompanie
  Upgrade), `required_structure` (Krieg Barracks, Sturm Armory) and `required_entity` (the Armor
  Command Truck); the Panzer Elite Kommands need either company through `required_binary_expr`
  `or` over two `required_entity`. `ui_name` is set on 32 of 758 stock `required_player_upgrade`, 1 of
  75 `required_structure` and 0 of 97 `required_binary_expr` nodes, so the engine names the rest itself.
- **Hand-over:** `Squad_GiveSlotItem` gives only to a soldier without an item
  ([squad-weapons.md](../squad-weapons.md#how-the-stock-game-holds-weapons-measured)).
- **Cases:** `Cmd_InstantUpgrade(player, upgrade)` completes a player upgrade; `Util_CreateEntities` and
  `Util_CreateSquads` place buildings and trucks; `Entity_Kill` destroys them; posted clicks press
  command cells at x = 2026, 2128, 2230, 2332 and y = 1197, 1298, 1395 (cells 1 to 12 row by row).

## File structure

| File | Responsibility |
| --- | --- |
| `config/weapon-production.json` | `shops[].unlocks` (the two steps), `ai` (budget, levels, preferences, receivers) |
| `scripts/lib/weapon-production.js` | `unlockNode`, `unlockNodes`: a step as a requirement node |
| `scripts/build-weapon-production.js` | Unlocks on the stand-ins and their read-back check; the SCAR receivers; the AI module and the AI copies as data files |
| `config/ai-scripts.json`, `scripts/lib/ai-scripts.js` | Hedgefire's copies of stock AI scripts: stock text plus listed edits |
| `scripts/templates/weapon-purchase.ai` | The AI module's code |
| `scripts/templates/weapon-production.scar` | The delivery rule, now with the hand-over to AI squads |
| `tests/runtime/harness.scar` | `TZ_WEAPON_UNLOCKS`, `TZ_GrantWeaponUnlock`, `TZ_OwnsAny`, `TZ_HasWeaponUnlock`, `TZ_PageUnlocked`, `TZ_CellXY` |
| `tests/runtime/cases/probe_ai_state.scar` | What the AI's script state can do, measured through what it makes |
| `tests/runtime/cases/weapon_production_locks.scar` | The locks through posted clicks, all four armies |
| `tests/runtime/cases/weapon_production_ai_delivery.scar` | An AI player's weapon goes to its squads |
| `tests/runtime/cases/ai_weapon_production.scar` | Rewritten: AI against AI, the AI buys behind its locks |
| `tests/runtime/cases/ai_kampfkraft_centre.scar` | The Wehrmacht AI builds its Kampfkraft Centre at Standard |
| `tests/runtime/cases/weapon_production_ui.scar`, `tests/runtime/play/weapon_production.scar` | Give or prepare the unlocks |

---

### Task 1: Record the planning corrections and the plan

**Files:**
- Modify: `docs/weapon-production.md`
- Create: `docs/plans/2026-12-03-weapon-unlocks-and-ai.md` (this plan)

- [x] **Step 1: Correct the steering's Easy.** In the "Settled after the builder check" bullet
  "Mild steering of the AI", replace "on the stock conditions that remain; Easy keeps the roll." with
  "on the stock conditions that remain. Easy is unchanged: the stock Axis building rules skip Easy
  entirely (`rules_tech_purchase.ai`, \"no rules for easy\"), so it has no roll (found while planning)."
  In section 8's **Steering** paragraph, replace "and Easy keeps the roll." with "and Easy, whose
  stock rules skip the Kampfkraft rule altogether, is unchanged."
- [x] **Step 2: Correct the candidate check.** In section 8, step 1 "Candidates", replace
  "(`AIProduction_CanProduceNow`: the shop stands, the page is unlocked, the shop is in supply where it
  must be)" with "(`AIProduction_CanProduce` with the production list's id, the check the stock unit
  purchase makes and the one that made the first build's stand-ins: the shop stands, the page is
  unlocked)".
- [x] **Step 3: The calls settled while planning.** Append to "### Calls made here (the owner may
  change them)" of the extension:

```markdown
Settled while planning (2026-12-03, `plans/2026-12-03-weapon-unlocks-and-ai.md`):

23. **Receivers.** An AI's weapon goes to line infantry first (US Riflemen, Airborne, Rangers;
    Volksgrenadiers, Grenadiers, Stormtroopers, Knight's Cross Holders; Infantry Sections, Canadian
    Infantry, Commandos, PIAT Commandos; Panzer Grenadiers, Fallschirmjäger, both Heavy Infantry
    squads, the Panzer Elite's Volksgrenadiers and Luftwaffe Squad), then to engineers (US Engineers,
    Pioneers, Sappers), the nearest to the shop first; never to officers, snipers or team weapons
    (`config ai.receivers`). If wrong: the lists.
24. **Levels.** Per difficulty, the budget weight, the munitions kept for the AI's own upgrades and
    the seconds between two requests: Easy 2, 150, 240; Standard 4, 100, 150; Hard 5, 75, 90; Hardest
    6, 50, 60 (`config ai.levels`). Preferences per weapon in `config ai.preference`, less 10 for each
    of the kind already bought, so an AI varies its weapons.
25. **Mission designers keep control.** The weapon budget stops when a mission switches off the AI's
    unit building (`COMPONENT_BuildUnits`), as the stock unit purchase does. A campaign AI that owns a
    shop and its unlock may buy weapons. If wrong: a campaign switch.
26. **The stock AI is protected.** An error in the weapon module stops its budget only; the stock AI
    plays on. The module writes no log (the AI has none a run collects).
27. **Requirement text.** The unlock requirements carry no text of their own (`ui_name` 0), as nearly
    all stock requirements of these kinds; the engine names the building or upgrade. If the hover in
    `weapon_production_locks` shows no readable text, Hedgefire strings are added.
```

- [x] **Step 4: Identity check.** Run: `python scripts/check-identity.py --tracked --git`.
  Expected: `clean`.
- [x] **Step 5: Commit.**

```powershell
git add -- docs/weapon-production.md docs/plans/2026-12-03-weapon-unlocks-and-ai.md
git commit -m "Plan weapon unlocks and AI weapon purchases; correct the design where planning found errors"
```

(Every commit message of this plan ends with the line `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`, after a blank line.)

### Task 2: Measure the AI's script state

**Files:**
- Create: `tests/runtime/cases/probe_ai_state.scar`
- Modify: `docs/blitzkrieg-architecture.md` ("Measured in game"), `docs/weapon-production.md` (new
  "## Measured (2026-12-03)" section before "## Verification")

Run before anything is built: the stand-ins then carry only their page's display gate, and every page
is closed.

- [x] **Step 1: Write the probe.**

```lua
-- Probe: what the skirmish AI's script state can do, measured through what it makes
-- (docs/weapon-production.md, "Measured (2026-12-03)"). The AI writes no log that a run collects, so
-- each question is a condition run in an AI player's script state with AI_DoString: when it holds,
-- the AI asks its shop for one weapon stand-in, a different weapon per question, and the case records
-- which weapons the shop makes. Questions to the opponent (the Wehrmacht, its Kampfkraft Centre placed
-- by its start), then to the tester's own side handed to the AI (the US, its Supply Yard placed). Run
-- before the unlocks exist: the stand-ins carry only their page's display gate, and every page is
-- closed. Info lines; the probe fails only when a control went wrong (the true question made nothing,
-- or the false one made something). It can be run again with other questions to look into the AI.
-- Run: python scripts/run-runtime-test.py probe_ai_state --race allies --enemy-race axis --timeout 600
if TZ_CASE_LOADED or not TZ_HARNESS_LOADED then return end
TZ_CASE_LOADED = true
TZ_WATCHDOG_SECONDS = 700

local me = Game_GetLocalPlayer()
local data = Hedgefire_WeaponProduction
local target = nil
for i = 1, World_GetPlayerCount() do
	if World_GetPlayerAt(i) ~= me then target = World_GetPlayerAt(i) end
end
local AXIS = "sbps/races/axis/hedgefire_weapons/hedgefire_weapon_"
local US = "sbps/races/allies/hedgefire_weapons/hedgefire_weapon_"
-- AI code: ask the AI's shop for the stand-in `path`, in task group 13, which the stock AI does not use.
local function ask(path)
	return 'Request_Production(s_selfplayer, 13, 90, PITEM_Spawn, BP_GetSquadBlueprint("' .. path .. '.lua"), 0)'
end
local TARGET_QUESTIONS = {
	{weapon = "g43", condition = "true",
	 fact = "control: AI_DoString runs code in the AI's state, and a stand-in it asks for while its page is closed is made"},
	{weapon = "mp40", condition = 'type(Squad_GetSlotItemCount) == "function" and type(Squad_Count) == "function" and type(Squad_GetBlueprint) == "function" and type(Player_GetSquads) == "function" and type(SGroup_ForEach) == "function" and type(BP_GetID) == "function"',
	 fact = "the AI's state has the squad, slot item and group functions"},
	{weapon = "fg42", condition = 'AIProduction_CanProduce(s_selfplayer, PITEM_Spawn, BP_GetSquadBlueprint("' .. AXIS .. 'fg42.lua"), 0) == true',
	 fact = "AIProduction_CanProduce, asked with id 0, is true for a stand-in whose page is closed"},
	{weapon = "mp44", condition = "s_diffLevel == AD_Hard",
	 fact = "AI_SetDifficulty (to Hard, 3 s earlier) reaches the opponent's script state (s_diffLevel)"},
	{weapon = "mg42", condition = 'type(ArmyEval_TotalEnemyRatings) == "function" and type(UtilPBG_CountTotal) == "function" and type(SquadStats_GetCost) == "function" and type(ResourceAmount_Has) == "function" and type(AIProduction_GetProductionItemIDAt) == "function" and k_tank_classID ~= nil and k_light_vehicle_classID ~= nil and DEFAULT_HERO_ID ~= nil and COMPONENT_BuildUnits ~= nil',
	 fact = "the stock AI libraries the purchase uses are global"},
	{weapon = "flammenwerfer", condition = "false", fact = "control: a false condition makes nothing"},
}
local TESTER_QUESTIONS = {
	{weapon = "bar", condition = "true", fact = "control: AI_DoString reaches the tester's side once handed to the AI"},
	{weapon = "thompson", condition = "s_diffLevel == AD_Standard",
	 fact = "AI_SetDifficulty (to Standard) before AI_Enable reaches the tester's script state (s_diffLevel)"},
}
local function nearStart(player, d)
	local start = Player_GetStartingPosition(player)
	local sx, sz = 1, 1
	if start.x > 0 then sx = -1 end
	if start.z > 0 then sz = -1 end
	return World_Pos(start.x + sx * d, start.y, start.z + sz * d * 0.3)
end
local function show(label, ok, result)
	TZ_Log("info", label .. ": " .. (ok and tostring(result) or ("raised " .. tostring(result))))
end
local function aiDo(player, code)
	local ok, problem = pcall(AI_DoString, player, code)
	if ok then return "ran (player)" end
	local okId, problemId = pcall(AI_DoString, Player_GetID(player), code)
	if okId then return "ran (player id)" end
	return "refused: " .. tostring(problem) .. " / " .. tostring(problemId)
end
local seen = {}
local function record(shop, weapons)
	local found = EGroup_CreateIfNotFound("tz_pas_found")
	EGroup_Clear(found)
	World_GetEntitiesNearPoint(me, found, Entity_GetPosition(shop), 25, OT_Neutral)
	EGroup_ForEach(found, function(gid, idx, entity)
		for w = 1, table.getn(weapons) do
			local id = weapons[w].id
			if Entity_GetBlueprint(entity) == weapons[w].ground and seen[id] == nil then
				seen[id] = World_GetGameTime()
				TZ_Log("info", "made: " .. id .. " at game second " .. string.format("%.1f", seen[id]))
			end
		end
	end)
end
local targetShop, myShop, asked = nil, nil, 0
TZ_Run({
	{name = "rule loaded", poll = function() return data ~= nil and target ~= nil end, timeout = 1, required = true},
	{name = "setup", run = function()
		FOW_RevealAll()
		local group = EGroup_Create("tz_pas_target_shop")
		Util_CreateEntities(target, group, data.armies.axis.shops[1], nearStart(target, 45), 1)
		targetShop = EGroup_GetSpawnedEntityAt(group, 1)
		local mine = EGroup_Create("tz_pas_my_shop")
		Util_CreateEntities(me, mine, data.armies.allies.shops[1], TZ_NearStart(45, 15), 1)
		myShop = EGroup_GetSpawnedEntityAt(mine, 1)
		Player_SetResource(target, RT_Munition, 500)
		TZ_Log("info", "AD_Easy " .. tostring(AD_Easy) .. ", AD_Standard " .. tostring(AD_Standard) .. ", AD_Hard " .. tostring(AD_Hard) .. ", AD_Hardest " .. tostring(AD_Hardest))
		show("AI_GetDifficulty(opponent), as the launcher set it", pcall(AI_GetDifficulty, target))
		show("AI_IsAIPlayer(tester)", pcall(AI_IsAIPlayer, me))
		show("AI_IsEnabled(tester)", pcall(AI_IsEnabled, me))
		show("AI_IsAIPlayer(opponent)", pcall(AI_IsAIPlayer, target))
		show("AI_IsEnabled(opponent)", pcall(AI_IsEnabled, target))
	end},
	{name = "difficulty", wait = 2, run = function()
		show("AI_SetDifficulty(opponent, AD_Hard)", pcall(AI_SetDifficulty, target, AD_Hard))
		show("AI_GetDifficulty(opponent) after", pcall(AI_GetDifficulty, target))
	end},
	{name = "ask the opponent", wait = 3, run = function()
		for i = 1, table.getn(TARGET_QUESTIONS) do
			local q = TARGET_QUESTIONS[i]
			TZ_Log("info", "question " .. q.weapon .. ": " .. aiDo(target, "if " .. q.condition .. " then " .. ask(AXIS .. q.weapon) .. " end"))
		end
		TZ_Log("info", "question Scar_DoString: " .. aiDo(target, 'if type(Scar_DoString) == "function" then Scar_DoString("TZ_Log(\'info\', \'the AI state reached SCAR through Scar_DoString\')") end'))
		asked = World_GetGameTime()
	end},
	{name = "the opponent's shop makes", poll = function()
		record(targetShop, data.armies.axis.weapons)
		return World_GetGameTime() - asked >= 240
	end, timeout = 260},
	{name = "hand the tester's side to the AI", run = function()
		show("AI_SetDifficulty(tester, AD_Standard)", pcall(AI_SetDifficulty, me, AD_Standard))
		show("AI_Enable(tester, true)", pcall(AI_Enable, me, true))
		show("AI_IsEnabled(tester) after", pcall(AI_IsEnabled, me))
		show("AI_IsAIPlayer(tester) after", pcall(AI_IsAIPlayer, me))
		show("AI_GetDifficulty(tester) after", pcall(AI_GetDifficulty, me))
		Player_SetResource(me, RT_Munition, 300)
	end},
	{name = "ask the tester's side", wait = 3, run = function()
		for i = 1, table.getn(TESTER_QUESTIONS) do
			local q = TESTER_QUESTIONS[i]
			TZ_Log("info", "question " .. q.weapon .. ": " .. aiDo(me, "if " .. q.condition .. " then " .. ask(US .. q.weapon) .. " end"))
		end
		asked = World_GetGameTime()
	end},
	{name = "the tester's shop makes", poll = function()
		record(myShop, data.armies.allies.weapons)
		return World_GetGameTime() - asked >= 150
	end, timeout = 170},
	{name = "facts", run = function()
		local all = {}
		for i = 1, table.getn(TARGET_QUESTIONS) do table.insert(all, TARGET_QUESTIONS[i]) end
		for i = 1, table.getn(TESTER_QUESTIONS) do table.insert(all, TESTER_QUESTIONS[i]) end
		for i = 1, table.getn(all) do
			TZ_Log("info", "FACT " .. (seen[all[i].weapon] and "yes" or "no") .. ": " .. all[i].fact .. " (" .. all[i].weapon .. ")")
		end
		TZ_Check("control: the true question made its weapon", seen.g43 ~= nil, tostring(seen.g43))
		TZ_Check("control: the false question made nothing", seen.flammenwerfer == nil, tostring(seen.flammenwerfer))
	end},
})
```

- [x] **Step 2: Run it.** `Get-Process RelicCOH -ErrorAction SilentlyContinue` (nothing), then
  `python scripts/run-runtime-test.py probe_ai_state --race allies --enemy-race axis --timeout 600`.
  Expected: exit 0, and `FACT yes|no` lines for all eight questions in `result.json`.
- [x] **Step 3: Rule on the results.** Each is a ruling recorded in the final report:
  - control true not made: `AI_DoString` does not reach the AI. The AI facts stay unmeasured; the
    module is written defensively already (Task 6), and the AI cases judge it by its effects.
  - `mp40` no: the AI lacks the slot functions; the module's room check then treats every receiving
    squad as having room (its `pcall`), and SCAR still hands a weapon only to a soldier without one.
  - `mg42` no: name the missing global in a second probe run (one question per name), then define it in
    the module from its stock source.
  - `thompson` yes: Task 7's case runs as written (the Wehrmacht is the tester's side, handed to the AI
    at Standard). `thompson` no and `mp44` yes: Task 7 Step 2's variant B. Both no: variant C.
- [x] **Step 4: Record the facts.** In `docs/weapon-production.md`, insert before "## Verification" a
  section "## Measured (2026-12-03)" with a table `| Fact | Run |`: one row per question (yes or no),
  the `AD_*` values, the opponent's default difficulty, the four `AI_Is*` values before and after
  `AI_Enable`, and whether the `Scar_DoString` line came. In `docs/blitzkrieg-architecture.md`, add rows
  to "Measured in game": "The skirmish AI writes nothing to any log a run collects; `AI_DoString(<as
  measured>, code)` runs Lua in an AI player's script state, and an AI's question can be answered
  through a stand-in it asks for" (with the run id), and one row for each other fact measured (the
  display gate does not stop the AI's request; `AI_SetDifficulty` reaching `s_diffLevel` or not;
  `AI_IsEnabled` of a side handed to the AI).
- [x] **Step 5: Commit.**

```powershell
python scripts/check-identity.py --tracked --git
git add -- tests/runtime/cases/probe_ai_state.scar docs/weapon-production.md docs/blitzkrieg-architecture.md
git commit -m "Measure what the skirmish AI's script state can do, through what it makes"
```

### Task 3: The locks case, failing first

**Files:**
- Modify: `tests/runtime/harness.scar` (helpers before the last line, `TZ_Log("info", "harness loaded")`)
- Create: `tests/runtime/cases/weapon_production_locks.scar`

- [x] **Step 1: Harness helpers.** Insert before `TZ_Log("info", "harness loaded")`:

```lua
-- Weapon production's unlock steps (config/weapon-production.json, shops[].unlocks), as the cases give
-- them: `upgrade` is completed for the player, or the `squad` (a truck) or `entity` (a building) is
-- placed. `holders` are the entities whose presence is the step. The anti-tank page needs both steps.
TZ_WEAPON_UNLOCKS = {
	allies = {
		infantry = {upgrade = "upgrade/allies/allies_resource_upgrade.lua"},
		anti_tank = {upgrade = "upgrade/allies/allies_resource_upgrade_advanced.lua"},
	},
	allies_commonwealth = {
		infantry = {squad = "sbps/races/allies_commonwealth/vehicles/soldiers_hq_squad.lua", holders = {"ebps/races/allies_commonwealth/vehicles/soldiers_hq.lua"}},
		anti_tank = {squad = "sbps/races/allies_commonwealth/vehicles/armoured_hq_squad.lua", holders = {"ebps/races/allies_commonwealth/vehicles/armoured_hq.lua"}},
	},
	axis = {
		infantry = {entity = "ebps/races/axis/buildings/platoon_support_building.lua", holders = {"ebps/races/axis/buildings/platoon_support_building.lua"}},
		anti_tank = {entity = "ebps/races/axis/buildings/company_support_building.lua", holders = {"ebps/races/axis/buildings/company_support_building.lua"}},
	},
	axis_panzer_elite = {
		infantry = {entity = "ebps/races/axis_panzer_elite/buildings/panzerjager_kommand.lua",
			holders = {"ebps/races/axis_panzer_elite/buildings/panzerjager_kommand.lua", "ebps/races/axis_panzer_elite/buildings/panzer_artillerie_kommand.lua"}},
		anti_tank = {upgrade = "upgrade/axis_pe/struktur_armaments_upgrade.lua"},
	},
}
TZ_UNLOCKS_PLACED = 0

-- Give `player` the step of `page` (infantry: the first, anti_tank: the second), placed at
-- `position`. Returns the placed squad or entity, nil for an upgrade.
function TZ_GrantWeaponUnlock(player, page, position)
	local step = TZ_WEAPON_UNLOCKS[Player_GetRaceName(player)][page]
	if step.upgrade ~= nil then
		Cmd_InstantUpgrade(player, BP_GetUpgradeBlueprint(step.upgrade))
		return nil
	end
	TZ_UNLOCKS_PLACED = TZ_UNLOCKS_PLACED + 1
	local name = "tz_unlock_" .. TZ_UNLOCKS_PLACED
	if step.squad ~= nil then
		local group = SGroup_CreateIfNotFound(name)
		Util_CreateSquads(player, group, BP_GetSquadBlueprint(step.squad), position)
		return SGroup_GetSpawnedSquadAt(group, 1)
	end
	local group = EGroup_CreateIfNotFound(name)
	Util_CreateEntities(player, group, BP_GetEntityBlueprint(step.entity), position, 1)
	return EGroup_GetSpawnedEntityAt(group, 1)
end

-- True when `player` owns an entity of one of `blueprints` (paths) anywhere on the map: a building,
-- or a vehicle squad's entity, which an entity search does not return.
function TZ_OwnsAny(player, blueprints)
	local wanted = {}
	for i = 1, table.getn(blueprints) do wanted[i] = BP_GetEntityBlueprint(blueprints[i]) end
	local found = false
	local function consider(entity)
		for i = 1, table.getn(wanted) do
			if Entity_GetBlueprint(entity) == wanted[i] then found = true end
		end
	end
	local group = EGroup_CreateIfNotFound("tz_owns_any")
	EGroup_Clear(group)
	World_GetEntitiesNearPoint(player, group, World_Pos(0, 0, 0), 600, OT_Player)
	EGroup_ForEach(group, function(gid, idx, entity) consider(entity) end)
	SGroup_ForEach(Player_GetSquads(player), function(gid, idx, squad)
		if Squad_Count(squad) > 0 then consider(Squad_EntityAt(squad, 0)) end
	end)
	return found
end

-- True when `player` holds the step of `page` (one step; the anti-tank page's lock is TZ_PageUnlocked).
function TZ_HasWeaponUnlock(player, page)
	local step = TZ_WEAPON_UNLOCKS[Player_GetRaceName(player)][page]
	if step.upgrade ~= nil then return Player_HasUpgrade(player, BP_GetUpgradeBlueprint(step.upgrade)) end
	return TZ_OwnsAny(player, step.holders)
end

-- True when `player` may make the weapons of `page`: infantry after the first step, anti-tank after both.
function TZ_PageUnlocked(player, page)
	if not TZ_HasWeaponUnlock(player, "infantry") then return false end
	return page == "infantry" or TZ_HasWeaponUnlock(player, "anti_tank")
end

-- Window coordinates of command panel cell `n` (1 to 12, row by row) in this machine's 2560 by 1421
-- client area (docs/runtime-testing.md, "Interactive cases").
function TZ_CellXY(n)
	local xs, ys = {2026, 2128, 2230, 2332}, {1197, 1298, 1395}
	return xs[math.mod(n - 1, 4) + 1], ys[math.floor((n - 1) / 4) + 1]
end
```

- [x] **Step 2: Write the case.**

```lua
-- Case (interactive): the weapons unlock in two steps per army (docs/weapon-production.md, "7. Locks"),
-- for the army of the run. The buttons are pressed by posted clicks in the test game's window (owner's
-- permission for weapon production, 2026-12-02), as in weapon_production_ui: the case runs at real
-- time, sets each stage, logs what to press as "ACTION" info lines with window coordinates, and judges
-- from the shop's queue, the resources and the page marks.
-- 1. The infantry page open, nothing unlocked: its first weapon is pressed and the page closed; nothing
--    may be queued (the case ends there when something was).
-- 2. The first step given (TZ_GrantWeaponUnlock): the first infantry weapon is pressed; it is queued
--    at its price.
-- 3. The anti-tank page open, the first step only: its first weapon is pressed and the page closed;
--    nothing may be queued.
-- 4. The second step given: the first anti-tank weapon is pressed; it is queued at its price.
-- 5. Wehrmacht, British and Panzer Elite: the first step's building or truck is destroyed while that
--    weapon may still be queued. What becomes of it is logged (made, or gone with or without its
--    price); it must leave the queue within 60 s. Then each page's first weapon is pressed again, and
--    nothing may be queued.
-- Captures of every stage are read: a locked weapon greyed, an unlocked one bright.
-- Run: python scripts/run-runtime-test.py weapon_production_locks --race <race> --speed 1 --timeout 1500
if TZ_CASE_LOADED or not TZ_HARNESS_LOADED then return end
TZ_CASE_LOADED = true
TZ_MAX_SPEED = 1
TZ_WATCHDOG_SECONDS = 1400
local ACT = 180

local me = Game_GetLocalPlayer()
local race = Player_GetRaceName(me)
local data = Hedgefire_WeaponProduction
local army = nil
if data ~= nil then army = data.armies[race] end
-- The page buttons' cells (config/weapon-production.json, shops[].cells).
local PAGE_CELL = {allies = {anti_tank = 10, infantry = 11}, allies_commonwealth = {anti_tank = 10, infantry = 11},
	axis = {anti_tank = 10, infantry = 11}, axis_panzer_elite = {anti_tank = 8, infantry = 11}}
local shopGroup = EGroup_Create("tz_wpl_shop")
local shop, holder, fate = nil, nil, nil
local entries, last, stageStart = {}, nil, 0

local function f(value) return string.format("%.1f", value) end
local function near(value, expected, tolerance) return math.abs(value - expected) <= tolerance end
local function marks()
	local a, i = Entity_HasUpgrade(shop, data.marks.anti_tank), Entity_HasUpgrade(shop, data.marks.infantry)
	return (a and "anti-tank" or "-") .. "/" .. (i and "infantry" or "-")
end
-- The shop's queue as counts per weapon id.
local function counts()
	local result = {}
	local items = TZ_ProductionQueue(shop)
	for i = 1, table.getn(items) do
		for w = 1, table.getn(army.weapons) do
			if army.weapons[w].squad == items[i] then result[army.weapons[w].id] = (result[army.weapons[w].id] or 0) + 1 end
		end
	end
	return result
end
-- How many weapons of `page` the shop has queued.
local function queued(page)
	local all, n = counts(), 0
	for w = 1, table.getn(army.weapons) do
		if army.weapons[w].page == page then n = n + (all[army.weapons[w].id] or 0) end
	end
	return n
end
-- Every 0.25 s: each weapon that entered the queue, with what the resources did at that moment.
local function observe()
	local now = World_GetGameTime()
	local current = {counts = counts(), mp = Player_GetResource(me, RT_Manpower), mu = Player_GetResource(me, RT_Munition)}
	if last ~= nil then
		for w = 1, table.getn(army.weapons) do
			local weapon = army.weapons[w]
			for n = 1, (current.counts[weapon.id] or 0) - (last.counts[weapon.id] or 0) do
				table.insert(entries, {time = now, weapon = weapon, dmp = last.mp - current.mp, dmu = last.mu - current.mu})
				TZ_Log("info", "queued " .. weapon.id .. " (" .. weapon.page .. ") at " .. f(now) .. ": took " .. f(last.mp - current.mp) .. " MP, " .. f(last.mu - current.mu) .. " MU")
			end
		end
	end
	last = current
end
local function observeRule()
	local ok, problem = pcall(observe)
	if not ok then TZ_Log("info", "observer: " .. tostring(problem)) end
end
-- The weapons of `page` that entered the queue since the stage began.
local function entered(page)
	local list = {}
	for i = 1, table.getn(entries) do
		if entries[i].time >= stageStart and entries[i].weapon.page == page then table.insert(list, entries[i]) end
	end
	return list
end
local function priced(page)
	local e = entered(page)[1]
	if e == nil then return false, "nothing queued" end
	return near(e.dmu, e.weapon.munition, 2) and near(e.dmp, e.weapon.manpower or 0, 6),
		e.weapon.id .. ": took " .. f(e.dmp) .. " MP, " .. f(e.dmu) .. " MU; price " .. (e.weapon.manpower or 0) .. " MP, " .. e.weapon.munition .. " MU"
end
local function open(page) Cmd_Ability(shopGroup, army.toggles[page]) end
local function stage() stageStart = World_GetGameTime() end
local function cell(n)
	local x, y = TZ_CellXY(n)
	return "cell " .. n .. " (" .. x .. "," .. y .. ")"
end
local function action(text) TZ_Log("info", "ACTION " .. text) end
local function show(name)
	Camera_FocusOnPosition(Entity_GetPosition(shop), false)
	Misc_SelectEntity(shop)
	TZ_Capture(race .. "-" .. name)
end

local steps = {
	{name = "rule loaded", poll = function() return army ~= nil end, timeout = 1, required = true},
	{name = "setup", run = function()
		for i = 1, World_GetPlayerCount() do
			local player = World_GetPlayerAt(i)
			if player ~= me then AI_Enable(player, false) end
		end
		FOW_RevealAll()
		Player_SetResource(me, RT_Manpower, 3000)
		Player_SetResource(me, RT_Munition, 3000)
		Player_SetResource(me, RT_Fuel, 1000)
		if race == "allies_commonwealth" then
			shop = TZ_FindOwnEntity(Player_GetStartingPosition(me), 40, army.shops)
		else
			Util_CreateEntities(me, shopGroup, army.shops[1], TZ_NearStart(45, 15), 1)
			shop = EGroup_GetSpawnedEntityAt(shopGroup, 1)
		end
		EGroup_Clear(shopGroup)
		EGroup_Add(shopGroup, shop)
		Rule_AddInterval(observeRule, 0.25)
		TZ_Log("info", "steps held at the start: " .. tostring(TZ_HasWeaponUnlock(me, "infantry")) .. "/" .. tostring(TZ_HasWeaponUnlock(me, "anti_tank")))
	end},
	{name = "1: open the infantry page", wait = 2, run = function() open("infantry") stage() end},
	{name = "1: show", wait = 2, run = function()
		show("1-infantry-locked")
		action("1: hover " .. cell(1) .. " for 2 s and capture the window, then click " .. cell(1) .. ", then click " .. cell(PAGE_CELL[race].infantry))
	end},
	{name = "1: the infantry page closed", poll = function() return marks() == "-/-" end, timeout = ACT, required = true},
	{name = "1: a locked infantry weapon is not queued", wait = 1, run = function()
		local n = table.getn(entered("infantry"))
		if not TZ_Check("infantry page locked: nothing queued", n == 0, n .. " queued") then TZ_Finish() end
	end},
	{name = "2: the first step", run = function()
		holder = TZ_GrantWeaponUnlock(me, "infantry", TZ_NearStart(20, 45))
		TZ_Log("info", "first step given")
	end},
	{name = "2: open the infantry page", wait = 3, run = function() open("infantry") stage() end},
	{name = "2: show", wait = 2, run = function() show("2-infantry-open") action("2: click " .. cell(1)) end},
	{name = "2: an infantry weapon is queued", poll = function() return table.getn(entered("infantry")) > 0 end, timeout = ACT, required = true},
	{name = "2: at its price", run = function() TZ_Check("infantry page unlocked: queued at its price", priced("infantry")) end},
	{name = "3: close the infantry page", wait = 1, run = function() open("infantry") end},
	{name = "3: open the anti-tank page", wait = 2, run = function() open("anti_tank") stage() end},
	{name = "3: show", wait = 2, run = function()
		show("3-anti-tank-locked")
		action("3: click " .. cell(1) .. ", then click " .. cell(PAGE_CELL[race].anti_tank))
	end},
	{name = "3: the anti-tank page closed", poll = function() return marks() == "-/-" end, timeout = ACT, required = true},
	{name = "3: a locked anti-tank weapon is not queued", wait = 1, run = function()
		local n = table.getn(entered("anti_tank"))
		TZ_Check("anti-tank page locked with the first step only: nothing queued", n == 0, n .. " queued")
	end},
	{name = "4: the second step", run = function()
		TZ_GrantWeaponUnlock(me, "anti_tank", TZ_NearStart(60, 45))
		TZ_Log("info", "second step given")
	end},
	{name = "4: open the anti-tank page", wait = 3, run = function() open("anti_tank") stage() end},
	{name = "4: show", wait = 2, run = function() show("4-anti-tank-open") action("4: click " .. cell(1)) end},
	{name = "4: an anti-tank weapon is queued", poll = function() return table.getn(entered("anti_tank")) > 0 end, timeout = ACT, required = true},
	{name = "4: at its price", run = function() TZ_Check("anti-tank page unlocked: queued at its price", priced("anti_tank")) end},
}
if race ~= "allies" then
	TZ_Append(steps, {
		{name = "5: the first step destroyed", run = function()
			fate = {queued = queued("anti_tank"), made = data.made, mu = Player_GetResource(me, RT_Munition), time = World_GetGameTime()}
			if race == "allies_commonwealth" then Entity_Kill(Squad_EntityAt(holder, 0)) else Entity_Kill(holder) end
			TZ_Log("info", "first step destroyed; anti-tank weapons in the queue: " .. fate.queued)
		end},
		{name = "5: the queued weapon leaves the queue", poll = function() return queued("anti_tank") == 0 end, timeout = 60},
		{name = "5: what became of it", run = function()
			TZ_Log("info", "MEASURED after the first step fell: queued " .. fate.queued .. ", made since " .. (data.made - fate.made) ..
				", munitions " .. f(Player_GetResource(me, RT_Munition) - fate.mu) .. " in " .. f(World_GetGameTime() - fate.time) .. " s, still queued " .. queued("anti_tank"))
		end},
		{name = "5: show the anti-tank page", wait = 1, run = function()
			stage()
			show("5-anti-tank-relocked")
			action("5: click " .. cell(1) .. ", then click " .. cell(PAGE_CELL[race].anti_tank))
		end},
		{name = "5: the anti-tank page closed", poll = function() return marks() == "-/-" end, timeout = ACT, required = true},
		{name = "5: the anti-tank weapon is locked again", wait = 1, run = function()
			local n = table.getn(entered("anti_tank"))
			TZ_Check("first step gone: the anti-tank weapon is not queued", n == 0, n .. " queued")
			open("infantry")
			stage()
		end},
		{name = "5: show the infantry page", wait = 2, run = function()
			show("6-infantry-relocked")
			action("6: click " .. cell(1) .. ", then click " .. cell(PAGE_CELL[race].infantry))
		end},
		{name = "5: the infantry page closed", poll = function() return marks() == "-/-" end, timeout = ACT, required = true},
		{name = "5: the infantry weapon is locked again", wait = 1, run = function()
			local n = table.getn(entered("infantry"))
			TZ_Check("first step gone: the infantry weapon is not queued", n == 0, n .. " queued")
		end},
	})
end
TZ_Run(steps)
```

- [x] **Step 3: How to drive an interactive run** (used here and in Task 4). Load the window tools
  once: ToolSearch `select:mcp__windows-ui__list_windows,mcp__windows-ui__capture_window,mcp__windows-ui__click_window,mcp__windows-ui__move_mouse_in_window`.
  Start the run in the background (Bash `run_in_background`). Watch the newest scarlog for the last
  ACTION line:

```powershell
$log = Get-ChildItem "$([Environment]::GetFolderPath('MyDocuments'))\My Games\Company of Heroes\LogFiles\scarlog.*.txt" | Sort-Object LastWriteTime -Descending | Select-Object -First 1
Select-String -Path $log.FullName -Pattern '\|info\|ACTION' | Select-Object -Last 1 | ForEach-Object { $_.Line }
```

  Find the game window with `list_windows` (title "Company of Heroes"). Do each ACTION as written, a
  second between clicks: `click_window` at the logged coordinates; "hover": `move_mouse_in_window` to
  the cell, wait 2 s, `capture_window`, and read the tooltip in the capture (what it says, or that none
  showed). Wait for the next ACTION line. After the run, read `result.json` and the PNGs in
  `reports/runtime/<run>/screens/`.
- [x] **Step 4: Watch it fail.** `Get-Process RelicCOH -ErrorAction SilentlyContinue` (nothing), then
  run `python scripts/run-runtime-test.py weapon_production_locks --race allies --speed 1 --timeout 1500`
  and do ACTION 1. Expected: exit 1, `fail|infantry page locked: nothing queued|1 queued`: the shop
  has no lock yet. Record the hover's result (the stock tooltip of a weapon without a lock).
- [x] **Step 5: Commit.**

```powershell
python scripts/check-identity.py --tracked --git
git add -- tests/runtime/harness.scar tests/runtime/cases/weapon_production_locks.scar
git commit -m "Add the weapon unlocks' in-game case and harness helpers; it fails before the locks exist"
```

### Task 4: The locks in the data

**Files:**
- Modify: `config/weapon-production.json`, `scripts/lib/weapon-production.js`,
  `scripts/build-weapon-production.js`, `tests/runtime/cases/weapon_production_ui.scar`,
  `tests/runtime/play/weapon_production.scar`, `docs/weapon-production.md`, `docs/changes.md`
- Written by the build: the 40 stand-in squads under `workspace/Hedgefire/DataAttrib/attrib/sbps/races/*/hedgefire_weapons/`,
  `reports/weapon-production-verification.json`

- [x] **Step 1: The steps in the configuration.** Add to every shop object of `config/weapon-production.json`,
  after its `"cells"`:

```json
     "unlocks": {"infantry": {"requirement": "player_upgrade", "upgrade": "upgrade/allies/allies_resource_upgrade.rgd"},
                 "anti_tank": {"requirement": "player_upgrade", "upgrade": "upgrade/allies/allies_resource_upgrade_advanced.rgd"}},
```

  (US). British:

```json
     "unlocks": {"infantry": {"requirement": "entity", "entities": ["ebps/races/allies_commonwealth/vehicles/soldiers_hq.rgd"]},
                 "anti_tank": {"requirement": "entity", "entities": ["ebps/races/allies_commonwealth/vehicles/armoured_hq.rgd"]}},
```

  Wehrmacht:

```json
     "unlocks": {"infantry": {"requirement": "structure", "structure": "ebps/races/axis/buildings/platoon_support_building.rgd"},
                 "anti_tank": {"requirement": "structure", "structure": "ebps/races/axis/buildings/company_support_building.rgd"}},
```

  Panzer Elite:

```json
     "unlocks": {"infantry": {"requirement": "entity", "entities": ["ebps/races/axis_panzer_elite/buildings/panzerjager_kommand.rgd", "ebps/races/axis_panzer_elite/buildings/panzer_artillerie_kommand.rgd"]},
                 "anti_tank": {"requirement": "player_upgrade", "upgrade": "upgrade/axis_pe/struktur_armaments_upgrade.rgd"}},
```

  And after `"toggle_note"` at the top level:

```json
  "unlocks_note": "Each shop's infantry page unlocks with its first step and its anti-tank page with both steps (owner, 2026-12-03; docs/weapon-production.md, section 7). A step is a requirement with reason usage on its pages' stand-ins, so their buttons show greyed out and cannot be queued: player_upgrade (required_player_upgrade), structure (required_structure), entity (required_entity; two entities: either one, required_binary_expr or, as the stock Panzer Elite Kommands need either company).",
```

- [x] **Step 2: Write the read-back check first.** In `scripts/build-weapon-production.js`, after the
  "--- The price and time rules ---" loop, add:

```js
// --- Unlocks (section 7): each shop's two steps ----------------------------------------------------
for (const shop of config.shops) for (const page of PAGES) {
  const step = shop.unlocks?.[page];
  assert(step, `${shop.army}: no ${page} unlock`);
  const named = [step.upgrade, step.structure, ...(step.entities ?? [])].filter(Boolean);
  assert(named.length > 0, `${shop.army}: the ${page} unlock names nothing`);
  for (const relative of named) assert(fs.existsSync(path.join(lib.vanilla, relative)), `${shop.army}: ${relative} does not exist`);
}
const describeStep = step => step.requirement === 'player_upgrade' ? `player upgrade ${toRef(step.upgrade)}`
  : step.requirement === 'structure' ? `structure ${toRef(step.structure)}` : `entity ${step.entities.map(toRef).join(' or ')}`;
// The infantry page needs the first step; the anti-tank page both (owner, 2026-12-03).
const wantedUnlocks = (shop, page) => (page === 'anti_tank' ? [shop.unlocks.infantry, shop.unlocks.anti_tank] : [shop.unlocks.infantry]).map(describeStep).sort();
// What a requirement node unlocks by, in describeStep's words; null for any other node.
function describeNode(node) {
  const value = name => get(node, name);
  if (node.reference === 'requirements\\required_player_upgrade.lua') return `player upgrade ${value('upgrade_name')}`;
  if (node.reference === 'requirements\\required_structure.lua') return `structure ${value('structure_name')}`;
  if (node.reference === 'requirements\\required_entity.lua') return `entity ${value('entity_blueprint_name')}`;
  if (node.reference === 'requirements\\required_binary_expr.lua' && value('operation') === 'or') {
    return `entity ${[1, 2].map(i => get(get(value(`requirement_table_${i}`), 'required_1'), 'entity_blueprint_name')).join(' or ')}`;
  }
  return null;
}
```

  and in the verification part, after the loop that starts `// Every layer file in the mod source
  carries the layer, whoever wrote it.`, add:

```js
// Every stand-in carries exactly its page's unlock, reason usage, read back from the mod source.
for (const shop of config.shops) for (const weapon of layer.weaponsOf(shop)) {
  const relative = layer.standinSquad(shop.army, weapon.id);
  const filename = path.join(lib.source, relative);
  if (!fs.existsSync(filename)) continue;
  const table = lib.fieldAt(lib.parse(fs.readFileSync(filename)).gameData, ['squad_requirement_ext', 'requirement_table']).value;
  const found = tables(table).map(entry => entry.value).filter(node => describeNode(node) !== null);
  const has = found.map(describeNode).sort();
  verify(JSON.stringify(has) === JSON.stringify(wantedUnlocks(shop, weapon.page)) && found.every(node => get(node, 'reason') === 'usage'),
    `${relative} lacks its unlock: has [${has.join('; ')}], wants [${wantedUnlocks(shop, weapon.page).join('; ')}]`);
}
```

- [x] **Step 3: Watch it fail.** Run: `node scripts/build-weapon-production.js --check`.
  Expected: exit 1 with 40 lines `FAIL sbps/races/<army>/hedgefire_weapons/hedgefire_weapon_<id>.rgd lacks its unlock: has [], wants [...]`.
- [x] **Step 4: The requirement nodes.** In `scripts/lib/weapon-production.js`, after `entityUpgrade`, add:

```js
const PLAYER_UPGRADE = 'requirements\\required_player_upgrade.lua';
const STRUCTURE = 'requirements\\required_structure.lua';
const ENTITY = 'requirements\\required_entity.lua';
const EITHER = 'requirements\\required_binary_expr.lua';

// One unlock step (config shops[].unlocks.<page>) as a requirement with reason usage: the stand-in's
// button shows greyed out with the engine's text for the requirement and cannot be queued, as a stock
// unit's button behind its building or research.
function unlockNode(step) {
  const node = kind => {
    const made = lib.instance(kind);
    lib.setField(made, 'reason', 'usage');
    return made;
  };
  if (step.requirement === 'player_upgrade') {
    const made = node(PLAYER_UPGRADE);
    lib.setField(made, 'upgrade_name', toRef(step.upgrade));
    return made;
  }
  if (step.requirement === 'structure') {
    const made = node(STRUCTURE);
    lib.setField(made, 'structure_name', toRef(step.structure));
    return made;
  }
  assert.equal(step.requirement, 'entity', `unknown unlock requirement ${step.requirement}`);
  const entity = relative => {
    const made = node(ENTITY);
    lib.setField(made, 'entity_blueprint_name', toRef(relative));
    return made;
  };
  if (step.entities.length === 1) return entity(step.entities[0]);
  // Either of two, as the stock Panzer Elite Kommands need either company.
  assert.equal(step.entities.length, 2, 'an entity unlock names one entity, or two for either');
  const either = node(EITHER);
  lib.setField(either, 'operation', 'or');
  step.entities.forEach((relative, i) => lib.replaceNode(lib.field(either, `requirement_table_${i + 1}`).value, 'required_1', entity(relative)));
  return either;
}

// The unlock nodes of a stand-in on `page`: the first step, and on the anti-tank page the second too.
function unlockNodes(shop, page) {
  return (page === 'anti_tank' ? [shop.unlocks.infantry, shop.unlocks.anti_tank] : [shop.unlocks.infantry]).map(unlockNode);
}
```

  Export both (`module.exports = {..., unlockNode, unlockNodes, ...}`). In the build's stand-in loop,
  after `if (shop.weapon_requirement) nodes.push(layer.entityUpgrade(shop.weapon_requirement, true, 'usage'));`
  add `nodes.push(...layer.unlockNodes(shop, weapon.page));` (at most four nodes in the seven slots).
  In the report object add `unlocks: config.shops.map(shop => ({army: shop.army, infantry: wantedUnlocks(shop, 'infantry'), anti_tank: wantedUnlocks(shop, 'anti_tank')})),`.
- [x] **Step 5: Build and check.** `python scripts/manage.py snapshot`, then
  `node scripts/build-weapon-production.js --write` and `node scripts/build-weapon-production.js --check`.
  Expected: both print `"ok": true`.
- [x] **Step 6: Put the defect back once.** Change `unlockNodes` to return `[shop.unlocks.infantry].map(unlockNode)`
  for both pages, run `--write` then `--check`. Expected: exit 1 with 10 `lacks its unlock` lines, the
  anti-tank stand-ins (four per Allied army, one per Axis army). Restore the function, `--write`,
  `--check`: ok.
- [x] **Step 7: Deploy.** `python scripts/manage.py deploy`, then `python scripts/manage.py check` (ok).
- [x] **Step 8: The locks in game, all four armies.** For each of
  `--race allies --enemy-race axis`, `--race allies_commonwealth --enemy-race axis`,
  `--race axis --enemy-race allies`, `--race axis_panzer_elite --enemy-race allies`: run
  `python scripts/run-runtime-test.py weapon_production_locks <races> --speed 1 --timeout 1500` and
  drive it (Task 3 Step 3). Expected: exit 0, no failure (US 9 checks, polls included; the others
  14). Read every
  capture: stage 1 the infantry weapons greyed; stage 2 bright; stage 3 the anti-tank weapons greyed;
  stage 4 bright; stages 5 and 6 greyed again. Rulings from what was measured:
  - The hover: if the tooltip names the step (for example "Level 1 Production"), keep `ui_name` 0. If it
    shows no requirement text or an unreadable one, add one string per step in the `weapon-production`
    range ("Requires Level 1 Production", "Requires a Field Support Truck", "Requires a Krieg Barracks",
    "Requires a Panzer-Jaeger Kommand or Panzer Support Kommand", and the second steps alike), set each
    node's `ui_name` to it in `unlockNode` (the step carrying its string id in the configuration), rebuild,
    deploy and run the four armies again. If no tooltip showed at all (posted moves give none), say so:
    the text is left to the owner's check in the manual scene.
  - Stage 5: if "the queued weapon leaves the queue" timed out (a weapon stuck in the queue), record it
    as a defect in the report with the measured line, and add a check-and-cancel only after the owner
    decides; a weapon made or refunded is the engine's rule and stays.
- [x] **Step 9: The other cases give the steps.** In `tests/runtime/cases/weapon_production_ui.scar`,
  setup, after `EGroup_Add(shopGroup, shop)`, add:

```lua
		-- Both unlock steps (docs/weapon-production.md, "7. Locks"), so every weapon can be queued.
		TZ_GrantWeaponUnlock(me, "infantry", TZ_NearStart(20, 45))
		TZ_GrantWeaponUnlock(me, "anti_tank", TZ_NearStart(60, 45))
```

  and add to its header after "the opponent's AI off.": " Both unlock steps are given." Run it once for
  the US: `python scripts/run-runtime-test.py weapon_production_ui --race allies --speed 1 --timeout 900`,
  pressing the buttons as its header says (Task 3 Step 3 for the tools). Expected: exit 0, 7 checks.
- [x] **Step 10: The manual scene prepares the steps.** In `tests/runtime/play/weapon_production.scar`,
  replace the header lines from "A few seconds after the mission starts" to "to pick the weapons up."
  with:

```lua
-- A few seconds after the mission starts: plenty of resources, the map revealed, the opponent's AI
-- off, the army's shop beside the HQ (the British use their HQ truck) with the camera on it, and two
-- line squads in front of it to pick the weapons up. The weapons are locked (docs/weapon-production.md,
-- "7. Locks"): take the army's two steps as in a game. The scene gives what the steps themselves need:
-- the Wehrmacht's Skirmish and Assault Phases and a Pioneer squad to build, and the British officers'
-- upgrades for the trucks; the US research Level 1 and 2 Production at the Supply Yard, and the Panzer
-- Elite build their Kommand and Kampfgruppe Kompanie with their Panzer Grenadiers.
```

  after the `LINE` table add:

```lua
-- What each army's unlock steps need besides resources (the upgrades the steps require, a builder).
local PREPARE = {
	axis = {upgrades = {"upgrade/axis/research/phase_2.lua", "upgrade/axis/research/phase_3.lua"}, builder = "sbps/races/axis/soldiers/pioneer_squad.lua"},
	allies_commonwealth = {upgrades = {"upgrade/allies_cw/commonwealth_building_lieutenant_upgrade.lua", "upgrade/allies_cw/commonwealth_building_captain_upgrade.lua"}},
}
```

  and in stage 2, before `Camera_FocusOnPosition`:

```lua
		local prepare = PREPARE[race]
		if prepare ~= nil then
			for i = 1, table.getn(prepare.upgrades) do Cmd_InstantUpgrade(me, BP_GetUpgradeBlueprint(prepare.upgrades[i])) end
			if prepare.builder ~= nil then
				Util_CreateSquads(me, SGroup_Create("tz_play_wp_builder"), BP_GetSquadBlueprint(prepare.builder), TZ_NearStart(30, 40))
			end
		end
```

  The scene is for the owner; it is not started here (`--play` needs the owner's go-ahead).
- [x] **Step 11: Docs.** In `docs/weapon-production.md`, "Manual test scene": replace the paragraph
  that begins "Plenty of resources, the map revealed" with "Plenty of resources, the map revealed, the
  opponent's AI off, the army's shop beside the HQ (the British use their HQ truck) with the camera on
  it, and two line squads in front of it. The weapons start locked: take the army's two steps as in a
  game. The scene gives what the steps themselves need: the Wehrmacht's Skirmish and Assault Phases
  and a Pioneer squad to build, and the British officers' upgrades for the trucks; the US research
  Level 1 and 2 Production at the Supply Yard, and the Panzer Elite build with their Panzer Grenadiers.
  To try: hover a locked weapon and read its requirement, take the first step and buy an infantry
  weapon, take the second and buy an anti-tank one, destroy the first step's building or truck and see
  both pages lock again; then the production itself as before (several of one weapon, a cancel, a rally
  point far away; the weapons still lie at the building)." Add "## Verified (2026-12-03)" after "## Verified (2026-12-02)"
  with a **Locks** item: the four runs (ids, checks), what the captures showed, the hover's result,
  and stage 5's measured fate per army; mark section 7's "Measured first" items answered. In
  `docs/changes.md`, add at the top of the Gameplay table:

```markdown
| The weapon shops' weapons unlock in two steps per army: the infantry weapons with the first (US Level 1 Production, British Field Support Truck, Wehrmacht Krieg Barracks, Panzer Elite Panzer-Jäger or Panzer Support Kommand) and the anti-tank weapons with the second as well (Level 2 Production, Armor Command Truck, Sturm Armory, Kampfgruppe Kompanie Upgrade). A locked weapon shows greyed out; a building or truck that falls locks its weapons again | 2026-12-03 | next | [weapon-production.md](weapon-production.md#7-locks) |
```

- [x] **Step 12: Commit.**

```powershell
python scripts/check-identity.py --tracked --git
git add -- config/weapon-production.json scripts/lib/weapon-production.js scripts/build-weapon-production.js reports/weapon-production-verification.json tests/runtime/cases/weapon_production_ui.scar tests/runtime/play/weapon_production.scar docs/weapon-production.md docs/changes.md
git add -- workspace/Hedgefire/DataAttrib/attrib/sbps/races/allies/hedgefire_weapons workspace/Hedgefire/DataAttrib/attrib/sbps/races/allies_commonwealth/hedgefire_weapons workspace/Hedgefire/DataAttrib/attrib/sbps/races/axis/hedgefire_weapons workspace/Hedgefire/DataAttrib/attrib/sbps/races/axis_panzer_elite/hedgefire_weapons
git commit -m "Unlock the shop weapons in two steps per army"
```

### Task 5: An AI player's weapon goes to its squads

**Files:**
- Create: `tests/runtime/cases/weapon_production_ai_delivery.scar`
- Modify: `config/weapon-production.json` (`ai.receivers`), `scripts/build-weapon-production.js`
  (SCAR receivers), `scripts/templates/weapon-production.scar` (the hand-over),
  `docs/weapon-production.md`
- Written by the build: `workspace/Hedgefire/Data/scar/hedgefire_weapon_production.scar`

- [x] **Step 1: Write the case.**

```lua
-- Case: a weapon made for a side the AI plays goes to one of its squads (docs/weapon-production.md,
-- "8. The AI", Delivery), for the opponent's army (--enemy-race). The opponent's AI plays; all its
-- squads but its shop are removed and its resources held at zero so that it makes none, and only the
-- case's squads can take a weapon. Stand-ins are placed with Util_CreateSquads (no script call makes a
-- building produce), 40 m from the opponent's start. Checked from the squads' items and the ground:
-- 1. a first-choice squad (line infantry) takes the weapon before a second-choice squad (engineers)
--    that stands nearer;
-- 2. with the first-choice squad full, the second-choice squad takes the next one (the Panzer Elite
--    have no second choice: skipped);
-- 3. with every squad full, the next one lies on the ground;
-- 4. a weapon of the tester, a person, lies on the ground.
-- Run: python scripts/run-runtime-test.py weapon_production_ai_delivery --race allies --enemy-race <race>
--      (a US opponent: --race axis --enemy-race allies)
if TZ_CASE_LOADED or not TZ_HARNESS_LOADED then return end
TZ_CASE_LOADED = true

local me = Game_GetLocalPlayer()
local data = Hedgefire_WeaponProduction
local enemy = nil
for i = 1, World_GetPlayerCount() do
	if World_GetPlayerAt(i) ~= me then enemy = World_GetPlayerAt(i) end
end
-- One squad of each choice per army (config ai.receivers holds the full lists).
local FIRST = {allies = "sbps/races/allies/soldiers/rifleman_squad.lua", axis = "sbps/races/axis/soldiers/volksgrenadier_squad.lua",
	allies_commonwealth = "sbps/races/allies_commonwealth/soldiers/tommy_squad.lua", axis_panzer_elite = "sbps/races/axis_panzer_elite/soldiers/panzer_grenadier_squad.lua"}
local SECOND = {allies = "sbps/races/allies/soldiers/engineer_infantry.lua", axis = "sbps/races/axis/soldiers/pioneer_squad.lua",
	allies_commonwealth = "sbps/races/allies_commonwealth/soldiers/sapper_squad.lua"}
local race = Player_GetRaceName(enemy)
local army, mine = nil, nil
if data ~= nil then army, mine = data.armies[race], data.armies[Player_GetRaceName(me)] end
local first, second, spot, weapon = nil, nil, nil, nil
local testerSpot, testerBefore = nil, 0
local placed = 0
local before = {}

local function nearStart(player, d, side)
	local start = Player_GetStartingPosition(player)
	local sx, sz = 1, 1
	if start.x > 0 then sx = -1 end
	if start.z > 0 then sz = -1 end
	return World_Pos(start.x + sx * d, start.y, start.z + sz * side)
end
local function create(player, blueprint, position)
	placed = placed + 1
	local group = SGroup_CreateIfNotFound("tz_wpad_" .. placed)
	Util_CreateSquads(player, group, blueprint, position)
	return SGroup_GetSpawnedSquadAt(group, 1)
end
local function items(squad)
	if squad == nil then return 0 end
	return Squad_GetSlotItemCount(squad)
end
local function fill(squad)
	for n = 1, 10 do
		if Squad_GetSlotItemCount(squad) < Squad_Count(squad) then pcall(Squad_GiveSlotItem, squad, weapon.item) end
	end
end
-- Ground weapons of `kind` within 12 m of `position`.
local function lying(kind, position)
	local found = EGroup_CreateIfNotFound("tz_wpad_found")
	EGroup_Clear(found)
	World_GetEntitiesNearPoint(me, found, position, 12, OT_Neutral)
	local n = 0
	EGroup_ForEach(found, function(gid, idx, entity)
		if Entity_GetBlueprint(entity) == kind.ground then n = n + 1 end
	end)
	return n
end
local function snapshot() before = {first = items(first), second = items(second), ground = lying(weapon, spot)} end
local function state()
	return "first " .. before.first .. " -> " .. items(first) .. ", second " .. before.second .. " -> " .. items(second) ..
		", ground " .. before.ground .. " -> " .. lying(weapon, spot)
end
local function pin()
	Player_SetResource(enemy, RT_Manpower, 0)
	Player_SetResource(enemy, RT_Fuel, 0)
	Player_SetResource(enemy, RT_Munition, 0)
end

local steps = {
	{name = "rule loaded", poll = function() return army ~= nil and enemy ~= nil end, timeout = 1, required = true},
	{name = "setup", run = function()
		FOW_RevealAll()
		Rule_AddInterval(pin, 0.25)
		local doomed = {}
		SGroup_ForEach(Player_GetSquads(enemy), function(gid, idx, squad)
			local keep = false
			if Squad_Count(squad) > 0 then
				for s = 1, table.getn(army.shops) do
					if Entity_GetBlueprint(Squad_EntityAt(squad, 0)) == army.shops[s] then keep = true end
				end
			end
			if not keep then table.insert(doomed, squad) end
		end)
		for i = 1, table.getn(doomed) do Squad_Destroy(doomed[i]) end
		spot = nearStart(enemy, 40, 0)
		weapon = army.weapons[table.getn(army.weapons)]
		first = create(enemy, BP_GetSquadBlueprint(FIRST[race]), nearStart(enemy, 40, 12))
		if SECOND[race] ~= nil then second = create(enemy, BP_GetSquadBlueprint(SECOND[race]), nearStart(enemy, 40, 4)) end
		TZ_Log("info", "opponent " .. race .. ": AI enabled " .. tostring(AI_IsEnabled(enemy)) .. ", removed " .. table.getn(doomed) .. " squad(s), weapon " .. weapon.id)
	end},
	{name = "1: a weapon for the AI", wait = 2, run = function() snapshot() create(enemy, weapon.squad, spot) end},
	{name = "1: the first-choice squad took it", wait = 1, run = function()
		TZ_Check("1: first choice before a nearer second choice", items(first) == before.first + 1 and items(second) == before.second and lying(weapon, spot) == before.ground, state())
		fill(first)
	end},
}
if SECOND[race] ~= nil then
	TZ_Append(steps, {
		{name = "2: a weapon with the first choice full", wait = 1, run = function() snapshot() create(enemy, weapon.squad, spot) end},
		{name = "2: the second-choice squad took it", wait = 1, run = function()
			TZ_Check("2: second choice when the first is full", items(second) == before.second + 1 and items(first) == before.first and lying(weapon, spot) == before.ground, state())
			fill(second)
		end},
	})
end
TZ_Append(steps, {
	{name = "3: a weapon with every squad full", wait = 1, run = function() snapshot() create(enemy, weapon.squad, spot) end},
	{name = "3: it lies on the ground", wait = 1, run = function()
		TZ_Check("3: on the ground when no squad can take it", lying(weapon, spot) == before.ground + 1 and items(first) == before.first and items(second) == before.second, state())
	end},
	{name = "4: a weapon for the tester", run = function()
		testerSpot = TZ_NearStart(40, 15)
		testerBefore = lying(mine.weapons[1], testerSpot)
		create(me, mine.weapons[1].squad, testerSpot)
	end},
	{name = "4: it lies on the ground", wait = 1, run = function()
		TZ_Check("4: a person's weapon on the ground", lying(mine.weapons[1], testerSpot) == testerBefore + 1, testerBefore .. " -> " .. lying(mine.weapons[1], testerSpot))
		if data.by_player ~= nil then
			local tally = data.by_player[Player_GetID(enemy)]
			TZ_Log("info", "rule counters, opponent: " .. (tally and (tally.made .. " made, " .. tally.handed .. " handed, " .. tally.laid .. " laid") or "none"))
		end
	end},
})
TZ_Run(steps)
```

- [x] **Step 2: Watch it fail.** `python scripts/manage.py check`, then
  `python scripts/run-runtime-test.py weapon_production_ai_delivery --race allies --enemy-race axis`.
  Expected: exit 1, `fail|1: first choice before a nearer second choice|first 0 -> 0, ..., ground 0 -> 1`:
  today every weapon lies on the ground.
- [x] **Step 3: The receivers.** Add to `config/weapon-production.json`, after `"scar"`:

```json
  "ai": {
    "note": "The skirmish AI and the shops (docs/weapon-production.md, section 8). receivers: the squads a weapon made for an AI player is handed to by the SCAR rule, first choice before second, the nearest to the shop first; the AI module asks for a weapon only while one of them has a soldier without an item.",
    "receivers": {
      "allies": {"first": ["sbps/races/allies/soldiers/rifleman_squad.rgd", "sbps/races/allies/soldiers/airborne_infantry.rgd", "sbps/races/allies/soldiers/ranger_team.rgd"],
                 "second": ["sbps/races/allies/soldiers/engineer_infantry.rgd"]},
      "allies_commonwealth": {"first": ["sbps/races/allies_commonwealth/soldiers/tommy_squad.rgd", "sbps/races/allies_commonwealth/soldiers/tommy_squad_canadian.rgd", "sbps/races/allies_commonwealth/soldiers/commando_squad.rgd", "sbps/races/allies_commonwealth/soldiers/commando_piat_squad.rgd"],
                              "second": ["sbps/races/allies_commonwealth/soldiers/sapper_squad.rgd"]},
      "axis": {"first": ["sbps/races/axis/soldiers/volksgrenadier_squad.rgd", "sbps/races/axis/soldiers/grenadier_squad.rgd", "sbps/races/axis/soldiers/stormtrooper_squad.rgd", "sbps/races/axis/soldiers/knights_cross_holder.rgd"],
               "second": ["sbps/races/axis/soldiers/pioneer_squad.rgd"]},
      "axis_panzer_elite": {"first": ["sbps/races/axis_panzer_elite/soldiers/panzer_grenadier_squad.rgd", "sbps/races/axis_panzer_elite/soldiers/panzer_falschirmjager.rgd", "sbps/races/axis_panzer_elite/soldiers/tankbuster_anti_infantry_squad.rgd", "sbps/races/axis_panzer_elite/soldiers/tankbuster_anti_tank_squad.rgd", "sbps/races/axis_panzer_elite/soldiers/volksgrenadier_squad.rgd", "sbps/races/axis_panzer_elite/soldiers/luftwaffe_squad.rgd"],
                            "second": []}
    }
  }
```

  In the build, before "--- SCAR ---", add:

```js
// --- Receivers (section 8): the squads a weapon made for an AI player is handed to ------------------
for (const shop of config.shops) for (const tier of ['first', 'second']) {
  for (const squad of config.ai.receivers[shop.army][tier]) assert(fs.existsSync(path.join(lib.vanilla, squad)), `${squad}: no such squad`);
}
const receiverTiers = shop => ['first', 'second'].map(tier => `{${config.ai.receivers[shop.army][tier].map(squad => `BP_GetSquadBlueprint("${luaPath(squad)}")`).join(', ')}}`).join(', ');
```

  and in `scarData`, after the `toggles = {...}` line of each army:

```js
    `\t\t\treceivers = {${receiverTiers(shop)}},`,
```

- [x] **Step 4: The hand-over in the rule.** In `scripts/templates/weapon-production.scar`: replace the
  header's paragraph from "A shop building makes each weapon" to "`made` counts the weapons placed (read
  by the tests)." with:

```lua
-- A shop building makes each weapon as a stand-in squad. Every pass, each stand-in is taken out of
-- the game with Squad_Destroy, at once and with no death to see (it is invisible). The script event
-- GE_SquadKilled fires once for it (probe_weapon_production; despawning first changes nothing), and
-- no stock skirmish or multiplayer script listens to that event.
-- A weapon made for a player the AI plays (AI_IsEnabled, also an AI that took over a dropped player)
-- goes straight to one of its receiving squads (Hedgefire_WeaponProduction_Hand): the AI moves its
-- squads by its own tactics and seldom brings one back to its base. Any other weapon, and one that no
-- receiving squad can take, is placed as its ground entity on the next slot of a ring at fixed offsets
-- with no random numbers, so every peer places alike. The ring's centre is the stand-in's spot, where
-- the building puts out what it makes; a spot closer to the building's centre than its radius plus
-- `front_margin` is pushed out to that distance, so no slot of the ring lies inside the building. The
-- ground entity belongs to the world, so any squad can pick it up. `made` counts the weapons made;
-- `by_player`, per player id, the weapons made, handed over and laid (read by the tests).
```

  After `Hedgefire_WeaponProduction.made = 0` add `Hedgefire_WeaponProduction.by_player = {}`. Replace
  the function `Hedgefire_WeaponProduction_Deliver` with:

```lua
-- True when `blueprint` is in `list`.
function Hedgefire_WeaponProduction_Listed(list, blueprint)
	for i = 1, table.getn(list) do
		if list[i] == blueprint then return true end
	end
	return false
end

-- The counters of `player`.
function Hedgefire_WeaponProduction_Tally(player)
	local data = Hedgefire_WeaponProduction
	local id = Player_GetID(player)
	if data.by_player[id] == nil then data.by_player[id] = {made = 0, handed = 0, laid = 0} end
	return data.by_player[id]
end

-- Give `weapon` to one of `player`'s receiving squads (config ai.receivers): first choice before second,
-- then the nearest to `anchor`, the lower game id on a tie. Squad_GiveSlotItem gives only to a soldier
-- without an item (docs/squad-weapons.md), so only squads with such a soldier are tried, and a give
-- counts only when the squad's items grew. True when a squad took the weapon.
function Hedgefire_WeaponProduction_Hand(player, army, anchor, weapon)
	for tier = 1, table.getn(army.receivers) do
		local list = {}
		SGroup_ForEach(Player_GetSquads(player), function(gid, idx, squad)
			local men = Squad_Count(squad)
			if men > 0 and Squad_GetSlotItemCount(squad) < men and Hedgefire_WeaponProduction_Listed(army.receivers[tier], Squad_GetBlueprint(squad)) then
				table.insert(list, {squad = squad, distance = World_DistancePointToPoint(Squad_GetPosition(squad), anchor), id = Squad_GetGameID(squad)})
			end
		end)
		table.sort(list, function(a, b)
			if a.distance ~= b.distance then return a.distance < b.distance end
			return a.id < b.id
		end)
		for i = 1, table.getn(list) do
			local held = Squad_GetSlotItemCount(list[i].squad)
			local given = pcall(Squad_GiveSlotItem, list[i].squad, weapon.item)
			if given and Squad_GetSlotItemCount(list[i].squad) > held then return true end
		end
	end
	return false
end

function Hedgefire_WeaponProduction_Deliver(player, army, squad, weapon)
	local data = Hedgefire_WeaponProduction
	local shop = Hedgefire_WeaponProduction_Shop(player, army, Squad_GetPosition(squad))
	local anchor = Hedgefire_WeaponProduction_Anchor(shop, squad)
	local tally = Hedgefire_WeaponProduction_Tally(player)
	if AI_IsEnabled(player) and Hedgefire_WeaponProduction_Hand(player, army, anchor, weapon) then
		tally.handed = tally.handed + 1
	else
		local key = 0
		if shop ~= nil then key = Entity_GetGameID(shop) end
		local slot = data.next[key] or 1
		data.next[key] = math.mod(slot, table.getn(data.offsets)) + 1
		local offset = data.offsets[slot]
		local group = EGroup_CreateIfNotFound("hedgefire_weapon_production_ground")
		EGroup_Clear(group)
		Util_CreateEntities(nil, group, weapon.ground, World_Pos(anchor.x + offset[1], anchor.y, anchor.z + offset[2]), 1)
		tally.laid = tally.laid + 1
	end
	Squad_Destroy(squad)
	data.made = data.made + 1
	tally.made = tally.made + 1
end
```

- [x] **Step 5: Build, check, deploy.** `node scripts/build-weapon-production.js --write`, `--check`
  (ok), `python scripts/manage.py deploy`, `python scripts/manage.py check` (ok).
- [x] **Step 6: The case passes, four armies.** Run `weapon_production_ai_delivery` with
  `--race allies --enemy-race axis`, `--race allies --enemy-race allies_commonwealth`,
  `--race allies --enemy-race axis_panzer_elite` and `--race axis --enemy-race allies`. Expected:
  exit 0 each, no failure (5 checks, the first poll included; Panzer Elite 4), the counters line
  showing handed and laid.
- [x] **Step 7: A person's weapons are unchanged.** `python scripts/run-runtime-test.py weapon_production_delivery --race allies`.
  Expected: exit 0, 29 checks.
- [x] **Step 8: Docs and commit.** In `docs/weapon-production.md`, "Verified (2026-12-03)" gets a
  **Hand-over** item (the five runs). Then:

```powershell
python scripts/check-identity.py --tracked --git
git add -- config/weapon-production.json scripts/build-weapon-production.js scripts/templates/weapon-production.scar workspace/Hedgefire/Data/scar/hedgefire_weapon_production.scar reports/weapon-production-verification.json tests/runtime/cases/weapon_production_ai_delivery.scar docs/weapon-production.md
git commit -m "Hand a weapon made for an AI player to one of its squads"
```

### Task 6: The AI buys weapons

**Files:**
- Modify: `tests/runtime/cases/ai_weapon_production.scar` (rewritten), `config/weapon-production.json`
  (`ai`: budget, levels, preferences, module), `scripts/build-weapon-production.js`,
  `docs/weapon-production.md`, `docs/changes.md`
- Create: `config/ai-scripts.json`, `scripts/lib/ai-scripts.js`, `scripts/templates/weapon-purchase.ai`
- Written by the build: `workspace/Hedgefire/Data/ai/hedgefire_weapon_purchase.ai`, `workspace/Hedgefire/Data/ai/default.ai`

- [x] **Step 1: Rewrite the AI case.**

```lua
-- Case: the skirmish AI makes weapons at its shops (docs/weapon-production.md, "8. The AI" and
-- "Verification of the extension"), for the armies of --race and --enemy-race. Both sides are played
-- by the AI (the tester's side is handed over); each player gets its army's shop beside its start (the
-- British have theirs, the HQ truck) and 800 munitions. At minute 3 each player that lacks its first
-- step is given it, at minute 7 its second (TZ_GrantWeaponUnlock; an AI may take a step itself).
-- Fourteen game minutes. Every 0.5 s the case reads each player's shop queues, and records each weapon
-- that enters one with the player's steps at that moment. Checked:
-- - every weapon entered a queue behind its lock: infantry after the first step, anti-tank after both;
-- - no player ever had two weapons queued or being made at once;
-- - each player made a weapon;
-- - every weapon made went to one of the player's squads or, when none could take it, lay by the shop
--   (the rule's counters: handed plus laid equals made), and at least one was handed over.
-- Logged every minute: shops, queue, made, handed, laid, munitions, difficulty, steps.
-- Earlier versions: the first build's AIs made 17 stand-ins (run 20261202T123916Z); with AI rating 0
-- they made none (runs 20261202T133834Z, 134102Z), the behaviour this case now reverses.
-- Run: python scripts/run-runtime-test.py ai_weapon_production --timeout 1200
--      python scripts/run-runtime-test.py ai_weapon_production --race allies_commonwealth --enemy-race axis_panzer_elite --timeout 1200
if TZ_CASE_LOADED or not TZ_HARNESS_LOADED then return end
TZ_CASE_LOADED = true
TZ_WATCHDOG_SECONDS = 1000
local MINUTES, FIRST_STEP, SECOND_STEP = 14, 3, 7

local me = Game_GetLocalPlayer()
local data = Hedgefire_WeaponProduction
local sides = {}

local function nearStart(player, d, side)
	local start = Player_GetStartingPosition(player)
	local sx, sz = 1, 1
	if start.x > 0 then sx = -1 end
	if start.z > 0 then sz = -1 end
	return World_Pos(start.x + sx * d, start.y, start.z + sz * side)
end
local function f(value) return string.format("%.0f", value) end
-- The player's shops anywhere on the map: buildings, or a vehicle squad's entity (the British HQ truck).
local function shopsOf(side)
	local list = {}
	local function consider(entity)
		for s = 1, table.getn(side.army.shops) do
			if Entity_GetBlueprint(entity) == side.army.shops[s] then table.insert(list, entity) end
		end
	end
	local found = EGroup_CreateIfNotFound("tz_awp_found")
	EGroup_Clear(found)
	World_GetEntitiesNearPoint(side.player, found, World_Pos(0, 0, 0), 600, OT_Player)
	EGroup_ForEach(found, function(gid, idx, entity) consider(entity) end)
	SGroup_ForEach(Player_GetSquads(side.player), function(gid, idx, squad)
		if Squad_Count(squad) > 0 then consider(Squad_EntityAt(squad, 0)) end
	end)
	return list
end
-- The weapons queued at the side's shops, per weapon id, their total, and the number of shops.
local function queuedAt(side)
	local counts, total = {}, 0
	local shops = shopsOf(side)
	for s = 1, table.getn(shops) do
		local items = TZ_ProductionQueue(shops[s])
		for i = 1, table.getn(items) do
			for w = 1, table.getn(side.army.weapons) do
				local weapon = side.army.weapons[w]
				if weapon.squad == items[i] then
					counts[weapon.id] = (counts[weapon.id] or 0) + 1
					total = total + 1
				end
			end
		end
	end
	return counts, total, table.getn(shops)
end
local function sample()
	for i = 1, table.getn(sides) do
		local side = sides[i]
		local counts, total = queuedAt(side)
		if total > side.busiest then side.busiest = total end
		for w = 1, table.getn(side.army.weapons) do
			local weapon = side.army.weapons[w]
			for n = 1, (counts[weapon.id] or 0) - (side.counts[weapon.id] or 0) do
				local unlocked = TZ_PageUnlocked(side.player, weapon.page)
				side.entered = side.entered + 1
				if not unlocked then side.violations = side.violations + 1 end
				TZ_Log("info", side.name .. " queued " .. weapon.id .. " (" .. weapon.page .. ") at game second " .. f(World_GetGameTime()) ..
					(unlocked and "" or " BEFORE ITS LOCK") .. "; munitions " .. f(Player_GetResource(side.player, RT_Munition)))
			end
		end
		side.counts = counts
	end
end
local function sampleRule()
	local ok, problem = pcall(sample)
	if not ok then TZ_Log("info", "sampler: " .. tostring(problem)) end
end
local function grant(page)
	for i = 1, table.getn(sides) do
		local side = sides[i]
		if TZ_HasWeaponUnlock(side.player, page) then
			TZ_Log("info", side.name .. ": the " .. page .. " step was taken by the AI")
		else
			local d = 25
			if page == "anti_tank" then d = 65 end
			TZ_GrantWeaponUnlock(side.player, page, nearStart(side.player, d, 30))
			TZ_Log("info", side.name .. ": the " .. page .. " step given")
		end
	end
end
local function tallyOf(side)
	return data.by_player[Player_GetID(side.player)] or {made = 0, handed = 0, laid = 0}
end
local function record(minute)
	for i = 1, table.getn(sides) do
		local side = sides[i]
		local counts, total, shops = queuedAt(side)
		local tally = tallyOf(side)
		local known, level = pcall(AI_GetDifficulty, side.player)
		TZ_Log("info", "minute " .. minute .. ", " .. side.name .. ": shops " .. shops .. ", queued " .. total .. ", made " .. tally.made ..
			", handed " .. tally.handed .. ", laid " .. tally.laid .. ", munitions " .. f(Player_GetResource(side.player, RT_Munition)) ..
			", difficulty " .. tostring(level) .. ", steps " .. tostring(TZ_HasWeaponUnlock(side.player, "infantry")) .. "/" .. tostring(TZ_HasWeaponUnlock(side.player, "anti_tank")))
	end
end

local steps = {
	{name = "rule loaded", poll = function() return data ~= nil and data.by_player ~= nil end, timeout = 1, required = true},
	{name = "setup", run = function()
		local ok, problem = pcall(AI_Enable, me, true)
		TZ_Log("info", "AI_Enable(tester) " .. (ok and "called" or ("raised " .. tostring(problem))))
		for p = 1, World_GetPlayerCount() do
			local player = World_GetPlayerAt(p)
			local race = Player_GetRaceName(player)
			local side = {player = player, army = data.armies[race], name = "player " .. p .. " (" .. race .. ")",
				counts = {}, busiest = 0, entered = 0, violations = 0}
			table.insert(sides, side)
			if race ~= "allies_commonwealth" then
				Util_CreateEntities(player, EGroup_Create("tz_awp_shop_" .. p), side.army.shops[1], nearStart(player, 45, 13), 1)
			end
			Player_SetResource(player, RT_Munition, 800)
		end
		Rule_AddInterval(sampleRule, 0.5)
	end},
}
for minute = 1, MINUTES do
	table.insert(steps, {name = "minute " .. minute, wait = 60, run = function()
		record(minute)
		if minute == FIRST_STEP then grant("infantry") end
		if minute == SECOND_STEP then grant("anti_tank") end
	end})
end
TZ_Append(steps, {{name = "end", wait = 1, run = function()
	for i = 1, table.getn(sides) do
		local side = sides[i]
		local tally = tallyOf(side)
		TZ_Check(side.name .. ": every weapon behind its lock", side.violations == 0, side.violations .. " of " .. side.entered .. " before their lock")
		TZ_Check(side.name .. ": one weapon at a time", side.busiest <= 1, "at most " .. side.busiest .. " queued at once")
		TZ_Check(side.name .. ": made a weapon", tally.made >= 1, tally.made .. " made")
		TZ_Check(side.name .. ": each weapon handed over or laid", tally.handed + tally.laid == tally.made and tally.handed >= 1,
			tally.made .. " made, " .. tally.handed .. " handed, " .. tally.laid .. " laid")
	end
end}})
TZ_Run(steps)
```

- [x] **Step 2: Watch it fail.** `python scripts/run-runtime-test.py ai_weapon_production --timeout 1200`.
  Expected: exit 1, both players `fail|... made a weapon|0 made` (no AI buys weapons yet).
- [x] **Step 3: The AI copies' library.** Create `scripts/lib/ai-scripts.js`:

```js
'use strict';
// Hedgefire's copies of stock AI scripts (ai/*.ai in the game's data archive), each the stock file with
// the edits of config/ai-scripts.json, as Blitzkrieg ships its own changed AI scripts (BKData.sga). The
// mod's Data folder is read before the archive, so a copy replaces the stock file. Every build that owns
// an AI module writes these same texts, so each file has one source.
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const lib = require('./rgd-edit');

const config = JSON.parse(fs.readFileSync(path.join(lib.kit, 'config/ai-scripts.json'), 'utf8'));

// The stock text of `file` (an entry of config.files), from the game's data archive.
function stock(file) {
  const {SgaArchive} = require(path.join(lib.kit, 'tools/rgd-suite/bundled/rgd-tools/dist/sga'));
  return new SgaArchive(path.resolve(lib.kit, '..', config.stock_archive)).extractFile(file.stock_path).toString('latin1');
}

// `text` with one edit, its lines ending in `eol`: `lines` inserted after the whole line `after`, or
// `with` in place of the whole lines `replace`. What an edit names must occur exactly once.
function applyEdit(text, edit, eol, name) {
  const block = lines => lines.map(line => line + eol).join('');
  const find = (wanted, what) => {
    const at = text.indexOf(wanted);
    assert(at >= 0 && text.indexOf(wanted, at + 1) < 0, `${name}: ${what} must occur exactly once`);
    return at;
  };
  if (edit.after !== undefined) {
    const anchor = eol + edit.after + eol;
    const at = find(anchor, `the line ${JSON.stringify(edit.after)}`);
    return text.slice(0, at + anchor.length) + block(edit.lines) + text.slice(at + anchor.length);
  }
  const old = eol + block(edit.replace);
  const at = find(old, `the lines from ${JSON.stringify(edit.replace[0])}`);
  return text.slice(0, at + eol.length) + block(edit.with) + text.slice(at + old.length);
}

// The mod's copies, as [{relative, text}].
function build() {
  return config.files.map(file => {
    const original = stock(file);
    const eol = original.includes('\r\n') ? '\r\n' : '\n';
    return {relative: file.path, text: file.edits.reduce((text, edit) => applyEdit(text, edit, eol, file.path), original)};
  });
}

// True when an edit inserts the line `line`.
const imports = line => config.files.some(file => file.edits.some(edit => (edit.lines ?? []).includes(line)));

module.exports = {config, stock, applyEdit, build, imports};
```

  Create `config/ai-scripts.json`:

```json
{
  "note": "Hedgefire's copies of stock AI scripts (ai/*.ai in WW2Data.sga): each is the stock file with these edits, written by scripts/lib/ai-scripts.js for every build that owns an AI module (scripts/build-weapon-production.js). Blitzkrieg ships its own changed AI scripts the same way (BKData.sga). Each edit's line or lines must occur exactly once in the stock text.",
  "stock_archive": "WW2/Archives/WW2Data.sga",
  "files": [
    {
      "path": "Data/ai/default.ai",
      "stock_path": "Data\\ai\\default.ai",
      "edits": [
        {"why": "Weapon production's AI purchases (docs/weapon-production.md, section 8): their module, after the stock imports.",
         "after": "import( 'ai-view.ai' )",
         "lines": ["import( 'hedgefire_weapon_purchase.ai' )"]},
        {"why": "Their munitions budget beside the stock budgets, wherever InitializeStrategies runs (at the start and in Reset).",
         "after": "\tai_budget:add( \"BUDGET_SquadAbility\", ability_money_cache, 5, true, 1 )",
         "lines": ["\thedgefire_weapon_purchase.register()"]}
      ]
    }
  ]
}
```

- [x] **Step 4: The AI module.** Create `scripts/templates/weapon-purchase.ai` (LF line endings):

```lua
----------------------------------------------------------------------------------------------------
-- Weapon production: the skirmish AI's weapon purchases (docs/weapon-production.md, "8. The AI").
--
-- Generated by scripts/build-weapon-production.js from scripts/templates/weapon-purchase.ai and
-- config/weapon-production.json. Edit the template, not the copy in the mod's Data\ai folder.
-- Imported by Hedgefire's copy of the stock ai/default.ai (config/ai-scripts.json), whose
-- InitializeStrategies calls hedgefire_weapon_purchase.register(): a munitions budget beside the stock
-- add-on budget, with its task group in the munitions budget list, so the stock budget system refunds
-- and kills its requests that never started, as it does the add-ons'.
--
-- In a munitions round the AI asks one of its shops for one weapon, as a player's click does
-- (Request_Production with PITEM_Spawn); the engine then applies the queue, the price, the time and
-- the locks. It asks only when
-- - the mission lets the AI build units (COMPONENT_BuildUnits), as the stock unit purchase asks;
-- - no weapon of its own is requested, queued, being made or waiting to be handed over;
-- - its level's interval has passed since its last request;
-- - one of its receiving squads (config ai.receivers) has a soldier without an item, the soldier the
--   SCAR rule hands the weapon to (Squad_GiveSlotItem gives only to such a soldier);
-- - the engine lets it make the weapon (AIProduction_CanProduce on its production list, the stock
--   unit purchase's check: the shop stands, the page is unlocked), and its munitions after the price
--   stay at or above its level's reserve, kept for its own upgrades.
-- Anti-tank weapons come first once an enemy has vehicles, by the AI's own army analysis; otherwise
-- only infantry weapons. Among those, the highest preference less 10 per weapon of the kind already
-- bought; the list order breaks ties. No random numbers. A round without a purchase locks nothing, so
-- the other budgets keep their munitions. Any error stops this budget only (`stopped`); the stock AI
-- plays on.
----------------------------------------------------------------------------------------------------

hedgefire_weapon_purchase = {
--@DATA@--
}
hedgefire_weapon_purchase.next_time = 0
hedgefire_weapon_purchase.bought = {}

-- Resolve this AI's army and level names, and its blueprints (at set-up, when the engine's constants
-- and blueprints are certain to exist).
function hedgefire_weapon_purchase.prepare()
	local data = hedgefire_weapon_purchase
	local races = {[TRACE_ALLIES] = "allies", [TRACE_AXIS] = "axis", [TRACE_ALLIES_COMMONWEALTH] = "allies_commonwealth", [TRACE_AXIS_PANZER_ELITE] = "axis_panzer_elite"}
	data.level_names = {[AD_Easy] = "easy", [AD_Standard] = "standard", [AD_Hard] = "hard", [AD_Hardest] = "hardest"}
	data.army = data.armies[races[s_current_race]]
	if data.army == nil or data.army.by_id ~= nil then return end
	data.army.by_id = {}
	data.army.receiving = {}
	for i = 1, table.getn(data.army.weapons) do
		local weapon = data.army.weapons[i]
		weapon.squad = BP_GetSquadBlueprint(weapon.path)
		data.army.by_id[BP_GetID(weapon.squad)] = weapon
	end
	for i = 1, table.getn(data.army.receivers) do
		data.army.receiving[BP_GetID(BP_GetSquadBlueprint(data.army.receivers[i]))] = true
	end
end

-- The settings of this AI's difficulty, read every time (a mission may change it).
function hedgefire_weapon_purchase.level()
	local data = hedgefire_weapon_purchase
	return data.levels[data.level_names[AIPlayer_GetDifficultyLevel(s_selfplayer)] or "standard"]
end

-- True while a weapon of this AI is requested, queued, being made or not yet handed over.
function hedgefire_weapon_purchase.busy()
	local weapons = hedgefire_weapon_purchase.army.weapons
	for i = 1, table.getn(weapons) do
		if UtilPBG_CountTotal(weapons[i].squad) > 0 then return true end
	end
	return false
end

-- True when one of this AI's receiving squads has a soldier without an item. Without the slot item
-- functions in the AI's state, every receiving squad counts as having room.
function hedgefire_weapon_purchase.room()
	local receiving = hedgefire_weapon_purchase.army.receiving
	local found = false
	SGroup_ForEach(Player_GetSquads(s_self_modplayer), function(gid, idx, squad)
		if not found and receiving[BP_GetID(Squad_GetBlueprint(squad))] then
			local known, items = pcall(Squad_GetSlotItemCount, squad)
			if not known or Squad_Count(squad) > items then found = true end
		end
	end)
	return found
end

-- The stand-ins this AI may make now, by weapon id: those in its production list that the engine lets
-- it make (the stock unit purchase's check, which holds the locks).
function hedgefire_weapon_purchase.producible()
	local army = hedgefire_weapon_purchase.army
	local result = {}
	for i = 0, AIProduction_GetProductionItemCount(s_selfplayer, PITEM_Spawn) - 1 do
		local pbg = AIProduction_GetProductionItemPBGAt(s_selfplayer, PITEM_Spawn, i)
		local weapon = army.by_id[BP_GetID(pbg)]
		if weapon ~= nil and AIProduction_CanProduce(s_selfplayer, PITEM_Spawn, pbg, AIProduction_GetProductionItemIDAt(s_selfplayer, PITEM_Spawn, i)) then
			result[weapon.id] = true
		end
	end
	return result
end

-- True once an enemy has vehicles, by the AI's own army analysis (ai/util/army_eval.ai).
function hedgefire_weapon_purchase.enemy_vehicles()
	local classes = ArmyEval_TotalEnemyRatings()
	return (classes[k_light_vehicle_classID] or 0) + (classes[k_medium_classID] or 0) + (classes[k_tank_classID] or 0) > 0
end

-- The weapon to ask for and its price, or nil.
function hedgefire_weapon_purchase.choose(available, reserve)
	local data = hedgefire_weapon_purchase
	local producible = data.producible()
	local pages = {"infantry"}
	if data.enemy_vehicles() then pages = {"anti_tank", "infantry"} end
	for p = 1, table.getn(pages) do
		local best, bestScore, bestCost = nil, nil, nil
		for i = 1, table.getn(data.army.weapons) do
			local weapon = data.army.weapons[i]
			if weapon.page == pages[p] and producible[weapon.id] then
				local cost = SquadStats_GetCost(s_self_modplayer, weapon.squad, DEFAULT_HERO_ID)
				if ResourceAmount_Has(available, cost) and available.munition - cost.munition >= reserve then
					local score = weapon.preference - 10 * (data.bought[weapon.id] or 0)
					if bestScore == nil or score > bestScore then best, bestScore, bestCost = weapon, score, cost end
				end
			end
		end
		if best ~= nil then return best, bestCost end
	end
	return nil, nil
end

-- One purchase round: true and the price after a request, false otherwise.
function hedgefire_weapon_purchase.try(available)
	local data = hedgefire_weapon_purchase
	if s_components[COMPONENT_BuildUnits] == false then return false end
	if World_GetGameTime() < data.next_time or data.busy() or not data.room() then return false end
	local level = data.level()
	local weapon, cost = data.choose(available, level.reserve)
	if weapon == nil then return false end
	Request_Production(s_selfplayer, data.group, data.priority, PITEM_Spawn, weapon.squad, 0)
	data.bought[weapon.id] = (data.bought[weapon.id] or 0) + 1
	data.next_time = World_GetGameTime() + level.interval
	return true, cost
end

-- The budget's purchase function (ai/util/budget.ai).
function hedgefire_weapon_purchase.do_purchase(available)
	local data = hedgefire_weapon_purchase
	if data.stopped ~= nil then return false end
	local ok, bought, cost = pcall(data.try, available)
	if ok then return bought, cost end
	data.stopped = tostring(bought)
	return false
end

-- Called by InitializeStrategies in Hedgefire's ai/default.ai, after the stock budgets.
function hedgefire_weapon_purchase.register()
	local data = hedgefire_weapon_purchase
	local ok, problem = pcall(data.prepare)
	if not ok then
		data.stopped = tostring(problem)
		return
	end
	if data.army == nil then return end
	ai_budget:add(data.budget, data.do_purchase, data.level().weight, true)
	local defs = s_budget_info[MUNITION_BUDGET_TYPE].defs
	for i = 1, table.getn(defs) do
		if defs[i][1] == data.budget then return end
	end
	table.insert(defs, {data.budget, data.group})
end
```

- [x] **Step 5: The rest of `ai` in the configuration.** In `config/weapon-production.json`'s `"ai"`,
  before `"receivers"`, add:

```json
    "module": "Data/ai/hedgefire_weapon_purchase.ai",
    "template": "scripts/templates/weapon-purchase.ai",
    "budget": "BUDGET_HedgefireWeapons",
    "group": 13,
    "priority": 90,
    "group_note": "The weapon requests' task group: the stock AI uses 0, 2 to 12 and 100 (ai/default.ai).",
    "levels": {"easy": {"weight": 2, "reserve": 150, "interval": 240}, "standard": {"weight": 4, "reserve": 100, "interval": 150},
               "hard": {"weight": 5, "reserve": 75, "interval": 90}, "hardest": {"weight": 6, "reserve": 50, "interval": 60}},
    "levels_note": "Per AI difficulty: the budget's weight beside the stock munitions budgets (add-ons 6, player and squad abilities 5 each), the munitions kept for the AI's own upgrades after a weapon's price, and the seconds between two requests (owner: harder AIs buy more).",
    "preference": {"bazooka": 60, "recoilless_rifle": 50, "piat": 55, "boys_rifle": 40, "bar": 60, "m1919": 45, "cal50": 40, "bren": 60,
                   "thompson": 50, "m2_flamethrower": 35, "sharpshooter_rifle": 30, "rifle_grenade": 45, "panzerschreck": 60, "panzerschreck_pe": 60,
                   "mg42": 60, "mg42_hmg": 40, "mp40": 45, "mp44": 55, "g43": 40, "fg42": 50, "flammenwerfer": 35},
```

- [x] **Step 6: The build writes the module and the copies.** In `scripts/build-weapon-production.js`:
  add `const aiScripts = require('./lib/ai-scripts');` after `const layer = require('./lib/weapon-production');`.
  After the line `assert(scarutil.imports(importLine), ...)` add:

```js
// --- The AI's weapon purchases (section 8): the module and Hedgefire's copies of the stock AI scripts --
const LEVELS = ['easy', 'standard', 'hard', 'hardest'];
for (const level of LEVELS) for (const key of ['weight', 'reserve', 'interval']) {
  assert(Number.isFinite(config.ai.levels[level]?.[key]) && config.ai.levels[level][key] > 0, `config ai.levels.${level}.${key}`);
}
for (const weapon of config.weapons) assert(Number.isFinite(config.ai.preference[weapon.id]), `config ai.preference lacks ${weapon.id}`);
const aiData = [
  `\tbudget = "${config.ai.budget}",`,
  `\tgroup = ${config.ai.group},`,
  `\tpriority = ${config.ai.priority},`,
  '\t-- Per difficulty: budget weight, munitions kept after a price, seconds between two requests.',
  '\tlevels = {',
  ...LEVELS.map(level => `\t\t${level} = {weight = ${config.ai.levels[level].weight}, reserve = ${config.ai.levels[level].reserve}, interval = ${config.ai.levels[level].interval}},`),
  '\t},',
  '\t-- Per army: the stand-ins its shops make, and the squads its weapons are handed to.',
  '\tarmies = {',
  ...config.shops.map(shop => [
    `\t\t${shop.army} = {`,
    '\t\t\tweapons = {',
    ...layer.weaponsOf(shop).map(w => `\t\t\t\t{id = "${w.id}", page = "${w.page}", preference = ${config.ai.preference[w.id]}, path = "${luaPath(layer.standinSquad(shop.army, w.id))}"},`),
    '\t\t\t},',
    `\t\t\treceivers = {${[...config.ai.receivers[shop.army].first, ...config.ai.receivers[shop.army].second].map(squad => `"${luaPath(squad)}"`).join(', ')}},`,
    '\t\t},',
  ].join('\n')),
  '\t},',
].join('\n') + '\n';
const aiTemplate = fs.readFileSync(path.join(lib.kit, config.ai.template), 'latin1');
assert.equal(aiTemplate.split(DATA_MARK).length, 2, `${config.ai.template}: one ${DATA_MARK.trim()} line`);
assert(!aiTemplate.includes('\r'), `${config.ai.template}: LF line endings`);
const aiImport = `import( '${path.basename(config.ai.module)}' )`;
assert(aiScripts.imports(aiImport), `config/ai-scripts.json lacks ${aiImport}`);
```

  Replace the `dataFiles` line with:

```js
const dataFiles = [{relative: config.scar.module, text: scarTemplate.replace(DATA_MARK, scarData)}, {relative: scarutil.path, text: scarutil.build()},
  {relative: config.ai.module, text: aiTemplate.replace(DATA_MARK, aiData)}, ...aiScripts.build()];
```

  In the report add `ai: {module: config.ai.module, copies: aiScripts.config.files.map(file => file.path), levels: config.ai.levels, receivers: config.ai.receivers},`
  and, in `runtime_tests`, replace the `ai_weapon_production` line with
  `'python scripts/run-runtime-test.py ai_weapon_production --race <race> --enemy-race <race> --timeout 1200'`
  and add `'python scripts/run-runtime-test.py weapon_production_locks --race <race> --speed 1 --timeout 1500 (posted clicks)'`,
  `'python scripts/run-runtime-test.py weapon_production_ai_delivery --race allies --enemy-race <race>'`.
- [x] **Step 7: Build and check.** `node scripts/build-weapon-production.js --write`, then `--check`.
  Expected: ok, `data_files` 4 (the SCAR module, `scarutil.scar`, the AI module, `default.ai`). Then `Select-String -Path workspace\Hedgefire\Data\ai\default.ai -Pattern "hedgefire_weapon_purchase"`
  prints exactly two lines (the import and the register call).
- [x] **Step 8: Put a defect back once.** In `config/ai-scripts.json` change `"after": "import( 'ai-view.ai' )"`
  to `"after": "import( 'ai-viewX.ai' )"`; `--check` must fail with `the line "import( 'ai-viewX.ai' )" must occur exactly once`.
  Restore it; `--check` ok.
- [x] **Step 9: Deploy and run the AI games.** `python scripts/manage.py deploy`, `check`; then
  `python scripts/run-runtime-test.py ai_weapon_production --timeout 1200` and
  `python scripts/run-runtime-test.py ai_weapon_production --race allies_commonwealth --enemy-race axis_panzer_elite --timeout 1200`.
  Expected: exit 0 each, 9 checks (the first poll and four per side). Read every minute line: weapons made after the steps, handed over,
  the shops still buying their own upgrades and units between weapons. If a side made none: run
  `probe_ai_state` with questions on that side's AI (copy the probe's pattern: `hedgefire_weapon_purchase.stopped == nil`,
  `hedgefire_weapon_purchase.army ~= nil`, `not hedgefire_weapon_purchase.busy()`, `hedgefire_weapon_purchase.room()`,
  `next(hedgefire_weapon_purchase.producible()) ~= nil`, `s_buildorder_phase == false`), each asking for
  another stand-in, find the failing link, fix it, and run the game again.
- [x] **Step 10: Docs and commit.** `docs/weapon-production.md`: "Verified (2026-12-03)" gets an
  **AI** item (both runs: weapons made per side, handed over, laid, the first weapon's minute); the
  Non-goals line "The AI does not use the shops. (Until the extension of 2026-12-03, section 8.)"
  becomes "None of the AI's own tactics change: it only buys weapons (section 8)." `docs/changes.md`:
  in the 2026-12-02 weapon production line, delete "; the skirmish AI does not make them", and add at
  the top of the table:

```markdown
| The skirmish AI buys shop weapons too, through the shop's own queue at the same price and time, one at a time, behind the same locks, keeping munitions for its own upgrades and preferring anti-tank weapons once its enemy has vehicles (harder AIs buy more often); each weapon it makes goes straight to one of its infantry squads | 2026-12-03 | next | [weapon-production.md](weapon-production.md#8-the-ai) |
```

```powershell
python scripts/check-identity.py --tracked --git
git add -- config/weapon-production.json config/ai-scripts.json scripts/lib/ai-scripts.js scripts/templates/weapon-purchase.ai scripts/build-weapon-production.js reports/weapon-production-verification.json workspace/Hedgefire/Data/ai/hedgefire_weapon_purchase.ai workspace/Hedgefire/Data/ai/default.ai tests/runtime/cases/ai_weapon_production.scar docs/weapon-production.md docs/changes.md
git commit -m "Let the skirmish AI buy shop weapons through the shop's own queue"
```

### Task 7: The Wehrmacht AI builds its weapon shop

**Files:**
- Create: `tests/runtime/cases/ai_kampfkraft_centre.scar`
- Modify: `config/ai-scripts.json`, `docs/weapon-production.md`, `docs/changes.md`
- Written by the build: `workspace/Hedgefire/Data/ai/rules_tech_purchase.ai`

- [x] **Step 1: Write the case** (variant A; Task 2 decides it).

```lua
-- Case: at Standard difficulty the Wehrmacht AI builds its Kampfkraft Centre by itself
-- (docs/weapon-production.md, "8. The AI", Steering; the stock rule rolled dice once a game). The
-- tester's Wehrmacht side (--race axis) is handed to the AI at Standard (probe_ai_state measured that
-- AI_SetDifficulty before AI_Enable reaches the AI's script state); the US opponent plays as the
-- launcher set it. Nothing is placed or given. Twenty game minutes; every minute the Wehrmacht's
-- buildings and resources are logged. Checked: a Kampfkraft Centre of the Wehrmacht stood (built or
-- being built) by the end.
-- Run: python scripts/run-runtime-test.py ai_kampfkraft_centre --race axis --enemy-race allies --timeout 900
if TZ_CASE_LOADED or not TZ_HARNESS_LOADED then return end
TZ_CASE_LOADED = true
TZ_WATCHDOG_SECONDS = 1400
local MINUTES = 20

local wehrmacht = Game_GetLocalPlayer()
local BUILDINGS = {
	{name = "Wehrmacht Quarters", path = "ebps/races/axis/buildings/basic_support.lua"},
	{name = "Krieg Barracks", path = "ebps/races/axis/buildings/platoon_support_building.lua"},
	{name = "Sturm Armory", path = "ebps/races/axis/buildings/company_support_building.lua"},
	{name = "Panzer Command", path = "ebps/races/axis/buildings/battalion_support_building.lua"},
	{name = "Kampfkraft Centre", path = "ebps/races/axis/buildings/quarter_master.lua", shop = true},
}
local builtAt = nil
local steps = {
	{name = "the tester's side is the Wehrmacht", poll = function() return Player_GetRaceName(wehrmacht) == "axis" end, timeout = 1, required = true},
	{name = "hand the Wehrmacht to the AI at Standard", run = function()
		local okSet = pcall(AI_SetDifficulty, wehrmacht, AD_Standard)
		local okEnable = pcall(AI_Enable, wehrmacht, true)
		local known, level = pcall(AI_GetDifficulty, wehrmacht)
		TZ_Log("info", "AI_SetDifficulty " .. tostring(okSet) .. ", AI_Enable " .. tostring(okEnable) .. ", AI_GetDifficulty " .. tostring(level) .. " (AD_Standard " .. tostring(AD_Standard) .. ")")
	end},
}
for minute = 1, MINUTES do
	table.insert(steps, {name = "minute " .. minute, wait = 60, run = function()
		local parts = {}
		for i = 1, table.getn(BUILDINGS) do
			local owned = TZ_OwnsAny(wehrmacht, {BUILDINGS[i].path})
			table.insert(parts, BUILDINGS[i].name .. " " .. (owned and "yes" or "no"))
			if owned and BUILDINGS[i].shop and builtAt == nil then builtAt = minute end
		end
		TZ_Log("info", "minute " .. minute .. ": " .. table.concat(parts, ", ") .. "; fuel " .. string.format("%.0f", Player_GetResource(wehrmacht, RT_Fuel)) ..
			", munitions " .. string.format("%.0f", Player_GetResource(wehrmacht, RT_Munition)))
	end})
end
TZ_Append(steps, {{name = "end", wait = 1, run = function()
	TZ_Check("the Wehrmacht AI built its Kampfkraft Centre", builtAt ~= nil, builtAt and ("minute " .. builtAt) or ("not in " .. MINUTES .. " minutes"))
end}})
TZ_Run(steps)
```

- [x] **Step 2: The variant Task 2 chose.** Variant A (the `thompson` question yes): as written.
  Variant B (`thompson` no, `mp44` yes): the Wehrmacht is the opponent; replace
  `local wehrmacht = Game_GetLocalPlayer()` by the loop that takes the other player
  (`for i = 1, World_GetPlayerCount() do if World_GetPlayerAt(i) ~= Game_GetLocalPlayer() then wehrmacht = World_GetPlayerAt(i) end end`),
  hand the tester's US side to the AI with `AI_Enable(Game_GetLocalPlayer(), true)` instead of the
  Wehrmacht, keep `AI_SetDifficulty(wehrmacht, AD_Standard)`, and run with `--race allies --enemy-race axis`.
  Variant C (both no): give the runner `--ai-difficulty {easy,standard,hard,hardest}`, which writes
  `SetPlayerAIDifficulty(i, <the measured AD_* value>)` after `SetPlayerToAI(i)` in
  `tests/runtime/launcher.lua` (a `%AI_DIFFICULTY%` field, empty for none, and a unit test in
  `scripts/test-run-runtime-test.py` that the rendered launcher carries the call), and use variant B with
  `--ai-difficulty standard` and no `AI_SetDifficulty`. Record the variant as a ruling.
- [x] **Step 3: The edit.** Append to `config/ai-scripts.json`'s `"files"`:

```json
    {
      "path": "Data/ai/rules_tech_purchase.ai",
      "stock_path": "Data\\ai\\rules_tech_purchase.ai",
      "edits": [
        {"why": "The Wehrmacht AI builds its Kampfkraft Centre, its weapon shop, without the once-a-game dice roll (owner, 2026-12-03; docs/weapon-production.md, section 8, Steering). These rules skip Easy entirely, so Easy is unchanged; the conditions after the roll stay.",
         "replace": ["\t\t\tif (s_RANDOM_RULES_PURCHASE1 > s_personality.axis_quarter_master_chance) then",
                     "\t\t\t\tstrategy_tech_purchase.trace(\"     IGNORING: axis veteran building - by random dice roll\")",
                     "\t\t\t\treturn DEMAND_NeverBuild",
                     "\t\t\tend"],
         "with": ["\t\t\t-- Hedgefire: no dice roll here; the Kampfkraft Centre is the Wehrmacht's weapon shop",
                  "\t\t\t-- (docs/weapon-production.md, section 8). The stock conditions below still apply."]}
      ]
    }
```

- [x] **Step 4: Build and check.** `node scripts/build-weapon-production.js --write`, `--check` (ok,
  `data_files` 5). `Select-String -Path workspace\Hedgefire\Data\ai\rules_tech_purchase.ai -Pattern "random dice roll|s_RANDOM_RULES_PURCHASE1 > s_personality.axis_quarter_master_chance"`
  prints nothing; `-Pattern "Hedgefire: no dice roll"` prints one line.
- [x] **Step 5: Deploy and run.** `python scripts/manage.py deploy`, `check`; run the case in its
  variant. Expected: exit 0, the Kampfkraft Centre built at some minute. If it was not, read the minute
  lines: fewer than two production buildings or a weak fuel income are the stock conditions that remain
  (spec); run it once more before concluding, and report both runs.
- [x] **Step 6: Docs and commit.** `docs/weapon-production.md`: "Verified (2026-12-03)" gets a
  **Steering** item. `docs/changes.md`: extend the AI line of Task 6 with "; at Standard difficulty and
  above the Wehrmacht AI builds its Kampfkraft Centre without the stock dice roll".

```powershell
python scripts/check-identity.py --tracked --git
git add -- config/ai-scripts.json workspace/Hedgefire/Data/ai/rules_tech_purchase.ai reports/weapon-production-verification.json tests/runtime/cases/ai_kampfkraft_centre.scar docs/weapon-production.md docs/changes.md
git commit -m "Let the Wehrmacht AI build its Kampfkraft Centre without the dice roll"
```

  (Variant C also stages `scripts/run-runtime-test.py`, `tests/runtime/launcher.lua`,
  `scripts/test-run-runtime-test.py` and `docs/runtime-testing.md`.)

### Task 8: Regressions, the start-up check, the documentation

**Files:**
- Modify: `README.md`, `docs/runtime-testing.md`, `docs/blitzkrieg-architecture.md`,
  `docs/weapon-production.md`, the memory file `coh-project-state.md`

- [x] **Step 1: Data checks.** Each must print ok: `node scripts/build-veterancy.js --check`,
  `node scripts/build-garrison-repair.js --check`, `node scripts/build-elite-mortar.js --check`,
  `node scripts/build-base-reinforcement.js --check`, `node scripts/build-squad-weapons.js --check`,
  `node scripts/build-weapon-production.js --check`, `node scripts/verify-toolchain.js`,
  `python scripts/manage.py check`.
- [x] **Step 2: Regression cases** (speed 8, each exit 0 with the checks named):
  `weapon_production_pages` for `allies` (6), `allies_commonwealth` (8), `axis` (6),
  `axis_panzer_elite` (6); `weapon_production_delivery` for the same four (29, 29, 21, 21);
  `veterancy_five_ranks --race axis` (65); `base_reinforcement_hq --race allies_commonwealth` (27);
  `squad_weapons_capacity --race allies` (10); `squad_weapons_drop --race axis` (64). Read the pages
  captures: the weapons now show greyed (no step given), the pages and the own buttons as before.
- [x] **Step 3: Start-up check.** `python scripts/run-runtime-test.py --boots 20`. Expected: 20 clean
  starts, no crash.
- [x] **Step 4: Documentation.**
  - `docs/weapon-production.md`: the status line says the extension was built and verified on
    2026-12-03 with this plan; "Verified (2026-12-03)" gets the regression and start-up runs; the
    extension's "Verification" list is ticked against what ran; calls 19 to 27 confirmed or changed by
    what was measured, and every ruling of the run added from 28 on.
  - `README.md`: after "and a finished weapon lies on the ground in front of the building for any
    squad to pick up." add "Each army unlocks the infantry weapons with one step and the anti-tank
    weapons with a second (Level 1 and 2 Production, the Field Support and Armor Command Trucks, the
    Krieg Barracks and Sturm Armory, a Kommand and the Kampfgruppe Kompanie Upgrade), and the skirmish
    AI buys them too, through Hedgefire's copies of two stock AI scripts (`config/ai-scripts.json`)."
    In "Shared helpers are in `scripts/lib/`", after "the mod's `scarutil.scar` imports" add "and its
    copies of stock AI scripts (`ai-scripts.js`)".
  - `docs/runtime-testing.md`: under "Writing a case", a paragraph "Testing the skirmish AI": the AI
    writes no log a run collects; a question to an AI player's script state is asked with `AI_DoString`
    and answered by a stand-in it asks for (`probe_ai_state`, with what Task 2 measured); `AI_IsEnabled`
    tells a side the AI plays; AI-against-AI cases hand the tester's side over with `AI_Enable(me, true)`;
    the difficulty facts. Under "Interactive cases", the ACTION lines of `weapon_production_locks` and
    whether posted mouse moves showed a tooltip.
  - `docs/blitzkrieg-architecture.md`, "Packaging and launch": a row
    `| AI scripts | Changed `ai/*.ai` in `BKData.sga` | Two stock files with listed edits (`config/ai-scripts.json`) and one module of its own, loose in `Hedgefire\Data\ai` |`;
    "Measured in game": rows for the requirement facts measured in Task 4 (a `usage` requirement greys a
    stand-in's button and refuses the click; what a queued squad does when its requirement falls).
- [x] **Step 5: Memory.** Update `coh-project-state.md` in the auto-memory folder: weapon production
  now unlocks in two steps per army and the AI buys weapons (hand-over to its squads, steering), with
  the date and this plan's path; what is still unconfirmed in game (LAN, campaign, tooltips if not
  measured). Keep its line in `MEMORY.md` current.
- [x] **Step 6: Commit.**

```powershell
python scripts/check-identity.py --tracked --git
git add -- README.md docs/runtime-testing.md docs/blitzkrieg-architecture.md docs/weapon-production.md docs/plans/2026-12-03-weapon-unlocks-and-ai.md
git commit -m "Document the weapon unlocks and the AI's weapon purchases, with their verification"
```

- [x] **Step 7: Report once, in Persian.** What was built (one line per task); every run with its
  checks and id; every ruling; what is left (LAN and campaign by hand; the manual scene, ready for the
  owner: `python scripts/run-runtime-test.py --play weapon_production --race <race> --enemy-race <race>`).

## Run record (2026-12-03)

Rulings made while running, in order (`Ruling: <what> — <why> — <what it costs if wrong>`):

1. Ruling: the probe ran twice; the second run asks its difficulty question after a change to
   Standard and tries `AI_Enable` on the tester at the start — the launcher's AI already plays at Hard
   (2), so the first run's "is it Hard" question proved nothing (runs `20261203T172050Z`, `172352Z`) —
   none: both runs are recorded.
2. Ruling: a person's side cannot be handed to the AI (`AI_Enable(tester, true)` changes nothing, at
   the start or later; `AI_GetDifficulty(tester)` raises "CpuPlayer 1000 not enabled"), so
   `ai_weapon_production` tests the opponent's AI only, one army per run, four runs (Wehrmacht, US,
   British, Panzer Elite) instead of two "AI against AI" games, against a passive tester who places a
   tank at minute 5 so that the AI's anti-tank choice is exercised (an added check) — the measurement
   leaves no other way with this launcher — an AI facing a passive enemy may play otherwise than in
   a real game; its purchases, which the case checks, follow the same rules.
3. Ruling: Task 7 runs variant B: the Wehrmacht is the launcher's AI opponent, set to Standard by
   `AI_SetDifficulty`, which reached its `s_diffLevel` in the probe — measured — none.
4. Ruling: the earlier documents and comments that called those runs "AI against AI" or "both sides
   played by the AI" were corrected (`docs/weapon-production.md`, `docs/runtime-testing.md`,
   `docs/blitzkrieg-architecture.md`, `docs/squad-weapons.md`, `config/weapon-production.json`'s
   `standin.ai_note`, the comments of `ai_squad_weapons.scar` and `probe_sim_rate.scar`); their
   measurements stand — none.
5. Ruling: posted mouse moves show the game's tooltips (Task 3's run `20261203T173019Z`: hovering
   the first infantry weapon showed its name, price, help and "Left-click to begin Deployment"), so the
   requirement text is read from hover captures in `weapon_production_locks` — measured — none.
6. Ruling: after the mutation of Task 4 Step 6 the rebuild refused the ten anti-tank stand-ins the
   mutated build had written ("Existing custom attributes require review": the guard sees its own
   failed output as an independent edit); they were deleted (tracked in Git, and in the snapshot
   `backups/workspace-20261203T173515207943Z`) and rebuilt, `--check` ok — the guard did its job — none.
   The mutation caught exactly the ten anti-tank stand-ins (four per Allied army, one per Axis army).
7. Ruling: the first US run of the locks (`20261203T173905Z`) passed stage 1 and showed the hover text
   "Requires: Level 1 Production" in red on the greyed BAR (so call 27 holds: the engine names the
   step, `ui_name` stays 0), and stage 2's capture showed the infantry weapons bright once Level 1 was
   given; then the game quit at 19:42:34 with exit 0 and no SCAR error, and two copies of the game
   started with `-dev` alone at 19:42:38 and 19:43:39: the owner launched the game, which closed the
   test's. The run is repeated once the owner's game is closed — not a defect of the case — none.
8. Ruling: the hover shows the engine's text for every step ("Requires: Level 1 Production", "Level 2
   Production", "Field Support Truck", "Armor Command Truck", "Krieg Barracks", "Sturm Armory",
   "Panzer-Jager Kommand OR Panzer-Support Kommand", "Kampfgruppe Kompanie Upgrade"), so `ui_name`
   stays 0 and no Hedgefire strings are added (call 27 holds) — measured in the four locks runs —
   none.
9. Ruling: stage 5 timed out in the British run (`20261203T190103Z`): the queued anti-tank weapon
   stayed in the queue, neither made nor refunded. To tell "waits" from "lost" for the owner, the case
   got a stage 7 (the first step given again; the waiting weapon must leave the queue within 90 s)
   before the Wehrmacht and Panzer Elite runs, where the weapon was made within 0.5 s of the step's
   return. Recorded as an open defect in `docs/weapon-production.md` ("Verified (2026-12-03)"); the
   cancel rule is the owner's decision (Step 8), asked in the final report; the British run is not
   repeated for stage 7 (the same engine rule, measured on the other two) — the plan says so — a
   British difference would show in the owner's manual check.
10. Ruling: Task 5's commit adds its own `docs/changes.md` line for the hand-over (the project rule
    puts a change's line in the commit that makes it), and Task 6 merges it into the AI line the plan
    gives there — the project rule wins over the plan's grouping — none.
11. Ruling: the AI files get `-text` in `.gitattributes`, as the SCAR files do: the build checks them
    byte for byte, the copy of `ai/default.ai` keeps the stock CRLF and the module LF, and the
    repository converts line endings on checkout otherwise — not in the plan, found when staging —
    none.
12. Ruling: Task 6 Step 9 ran as ruling 2 set it (four runs, the opponent's AI per army, 6 checks
    each), not the two "AI against AI" games the step names — measured — none.
13. Ruling: `ai_kampfkraft_centre` sets the stock once-a-game roll to 100, its worst, in the AI's state
    (`AI_DoString(wehrmacht, "s_RANDOM_RULES_PURCHASE1 = 100")`, 3 s into the game), so the stock rule
    never builds the Kampfkraft Centre and only a rule without the roll does: the stock chance is 60 %
    (40 % in one build order), so a case relying on the roll would pass on the stock rule more often
    than not — the fail-first run (`20261203T194418Z`) failed and the run with the steering
    (`20261203T194818Z`) passed — none.
14. Ruling: a probe the plan did not name, `probe_ai_weapon_economy`, measured what the AI buys with
    only its own munitions (the AI cases give it 800): at Hard the US AI made 7 weapons in 20 minutes,
    the Wehrmacht AI 1 and 2 in two games. The levels (call 24) stay as approved; the numbers go to
    the owner as call 29 — a case that hands the AI resources cannot show how a real game goes —
    if the owner wants more purchases, lower reserves are a config change.
15. Ruling: the plan's calls list gets calls 28 (the waiting queued weapon, open) and 29 (the AI's
    purchase rate); the rulings about test method stay in this record — calls are what the owner may
    change in the product — none.

After the report (owner's answers, 2026-12-04):

16. Owner: halve the AI's munitions reserves and measure again (Easy 75, Standard 50, Hard 35,
    Hardest 25, `config ai.levels`). Done; the measurements are in `docs/weapon-production.md`.
17. Ruling: the module chooses as the spec says — while an enemy has vehicles and the anti-tank page
    is open, only anti-tank weapons, waiting until it can pay one; else infantry weapons. It used to
    fall back to an infantry weapon whenever no anti-tank one fitted the budget's share, and with the
    halved reserves run `20261204T064718Z` failed the anti-tank check: the Wehrmacht AI bought two
    10-munition MP40s (chosen over the MP44 and FG42, so its share was 45 to 55 munitions while it
    held about 210) — the spec decides — fewer infantry weapons while the enemy has vehicles.
18. Ruling: the tank of `ai_weapon_production` and of `probe_ai_weapon_economy` is invulnerable
    (`SGroup_SetInvulnerable`, as `held_heavy_machine_guns` uses it) and its state is logged each
    minute, so the anti-tank check measures the AI's choice, not whether the tank lived; the AI's army
    analysis counts every enemy squad, seen or not (`PlayerStats_GetTotalSquadClassRating` in
    `ai/util/army_eval.ai`) — measured: all four runs passed with the tank standing — none.
19. Owner: measure whether a waiting weapon holds back the queue, and cancel it only if it does.
    `weapon_production_queue_wait` (new; British `20261204T070405Z`): an Infantry Section queued
    behind a waiting bazooka was made 37 s later. Not held back: no cancel rule.
20. Ruling: two probe runs were not counted. `20261203T214857Z` timed out after 31,497 s of wall
    clock with no check (the machine slept); `20261204T064329Z` (US AI) showed munitions rising from 0
    to 1,112 untouched: the AI never left its build order, and the stock `default.ai` runs every
    purchase budget only after it — the cause in that game is not known (the probe's shop placed by
    the AI's start is suspected) — a stall that recurs would show in later probe runs.
21. Ruling: `probe_ai_purchase_state` (new) looked into the Wehrmacht AI after the economy probe saw
    it buy nothing with munitions to spare (`20261204T071936Z`): in run `20261204T073740Z` every link
    held (the module runs, the budget calls it, it was offered 110 munitions or more, a squad had room,
    it chose from the anti-tank page) and it had bought a Panzerschreck by minute 12. The module is
    left as it is; how often the Wehrmacht AI buys goes to the owner as a choice (call 29) — a
    purchase rate is the owner's to set — the owner may want an infantry weapon after a wait.
22. Owner: an AI that cannot pay an anti-tank weapon takes an infantry weapon after 3 minutes of
    waiting (`config ai.anti_tank_wait`). `ai_weapon_anti_tank_wait` (new) failed before the change
    (`20261204T090127Z`: nothing bought in 20 minutes) and passed after it (`20261204T090609Z`); the
    four `ai_weapon_production` runs passed again, and the Wehrmacht AI with its own munitions made 5
    and 4 weapons in 20 minutes.
