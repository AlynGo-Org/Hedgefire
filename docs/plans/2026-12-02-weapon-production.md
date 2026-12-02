# Weapon production implementation plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use `running-a-plan` to implement this plan. Run every
> task to the end in one go; the Execution protocol below is the complete list of stops. Steps use
> checkbox (`- [ ]`) syntax for tracking. Do NOT use superpowers:executing-plans or
> superpowers:subagent-driven-development — both are banned (global rules §9, §10).

**Goal:** the US Supply Yard, the Wehrmacht Kampfkraft Centre, the Panzer Elite Logistik Kompanie and
the British HQ trucks make hand-held infantry weapons like units, on two submenu pages, and each
finished weapon lies on the ground in front of the building, as approved by the owner on 2026-12-02.

**Spec:** [`../weapon-production.md`](../weapon-production.md). The spec wins over this plan. Its
"What exists" section holds the stock and Blitzkrieg facts this plan relies on; its "Measured before
the build relies on it" list is settled by Task 8.

**Architecture:** attribute data makes the shop. `scripts/build-weapon-production.js` writes two page
marks, the page toggles, one stand-in squad and entity per weapon and army, the new ground versions,
the shop buildings and own buttons no other build writes, the strings and the SCAR module. The layer
`scripts/lib/weapon-production.js` puts the toggles and stand-ins on a shop building and hides a
shop's own buttons while a page is open. Every build that writes one of those files applies it. One
SCAR rule (`scripts/templates/weapon-production.scar`) turns each stand-in into its ground weapon on
a ring at the building's exit. `scripts/export-weapon-icons.py` makes the lit page buttons and four
weapon icons.

**Tech stack:** Node.js with the bundled RGD Suite (`scripts/lib/rgd-edit.js`, the suite's `hash`),
SCAR (Lua 5.0), the runtime harness (`docs/runtime-testing.md`), Python 3.14 with Pillow in
`tools/art-venv` (`scripts/rgt_icons.py`).

**Execution record (2026-12-02).** Run end to end. What the measurements changed against the text
below, each recorded as a ruling in the spec's "Calls made here" (9 to 16):

- No script call makes a building produce (`probe_build_squad_call`), so `TZ_BuildSquad` was
  removed, the making case became `weapon_production_delivery` (stand-ins placed with
  `Util_CreateSquads`), and the production itself is checked by hand.
- The rule's anchor became one rule (the stand-in's spot, pushed out of the building), not "exit" or
  "front" (`scar.front_margin` 5).
- Page gates: `usage_and_display` for abilities (a display-only gate did not hide one).
- The US Supply Yard got the stock ability extension; the British truck's infantry page skips cell 5;
  the rule and `TZ_FindOwnEntity` search the player's squads for the British truck.
- No soldier's weapon model shows on the ground, so every new ground version takes a stock prop (the
  MP44 for sub-machine guns, the BAR for rifles and flamethrowers), and the stock Boys ground
  version, whose model is missing, takes the BAR prop (`ground_fixes`).
- The AI case found both AIs making stand-ins (17 weapons, run `20261202T123916Z`): the build had
  never zeroed the AI ratings the spec named. The stand-ins now have class rating 0 and no weapon
  (`config standin.ai`).
- Owner's request mid-run: the page buttons show a right arrow while closed and the stock back
  button while open (`config icons.enter_badge`, `icons.back_icon`), replacing the lit copies.
- Owner's request mid-run: faster tests. The harness runs cases at 8 times real time through the
  console's `setsimrate` (`docs/runtime-testing.md`, "Speed").

## Execution protocol

Run every task and every step to the end without stopping. Do not report between tasks and do not ask
whether to continue. None: no step needs a person, and no gated action is planned (no push, no
release, no merge; `_Modding` commits go on `main` by the owner's decision of 2026-11-07). Run the
whole plan, then report.

Everything else is a ruling: decide it with the spec as the authority, record it in the spec's
"Calls made here" or in the final report as `Ruling: <what> — <why> — <what it costs if wrong>`, keep
going.

## Global constraints

- Base: stock Tales of Valor 2.602; every original file stays untouched (`manage.py check`).
- English in every file; the owner is answered in Persian.
- Never touch the concurrent Codex session's `xvidff.*` files; stage files by name, never `git add -A`.
- Before each commit: `python scripts/check-identity.py --tracked --git` prints `clean`.
- Every gameplay behaviour passes an in-game case before it is reported (`docs/runtime-testing.md`):
  report the case, the army, the checks and the run id. Never start the game while the owner's own
  game runs (`Get-Process RelicCOH` first).
- A SCAR rule never raises: its body runs under `pcall`; an error is printed and stops that rule only.
- Building files are rebuilt only with the patched RGD writer (`node scripts/verify-toolchain.js`);
  building files change here, so the start-up check (`--boots 20`) runs before the report.
- `docs/changes.md` gets its line in the commit that builds the change.
- Build order (each build applies every layer to the files it writes):
  `build-veterancy.js`, `build-garrison-repair.js`, `build-elite-mortar.js`,
  `build-base-reinforcement.js`, `build-squad-weapons.js`, then `build-weapon-production.js`.
- Owner decisions to keep: the four shops and their lists; all weapons, with new ground versions;
  production like units; prices and times by the stated rules.

## File structure

| File | Responsibility |
| --- | --- |
| `config/weapon-production.json` | Pages, shops (buildings, cells, own buttons), stand-in templates, weapons (items, packages, prices, times, grounds, icons), icons, SCAR |
| `scripts/lib/weapon-production.js` | The layer: `apply`, `strip`, file names, `weaponsOf`, requirement helpers |
| `scripts/build-weapon-production.js` | `--write` / `--check`: marks, toggles, stand-ins, grounds, shop and own files nobody else writes, strings, SCAR, report |
| `scripts/templates/weapon-production.scar` | The delivery rule |
| `scripts/export-weapon-icons.py` | Lit page buttons and the four master weapon icons |
| `config/scarutil.json`, `scripts/lib/localization.js` | The rule's import; the `weapon-production` string range 19020500-19020599 |
| `config/veterancy.json`, `scripts/lib/veterancy.js` | The veterancy scope leaves out the stand-ins' folder |
| `scripts/build-veterancy.js`, `build-squad-weapons.js`, `build-base-reinforcement.js`, `build-garrison-repair.js`, `build-elite-mortar.js` | Apply the layer to the files they write |
| `tests/runtime/harness.scar` | `TZ_BuildSquad`, `TZ_FindOwnEntity` |
| `tests/runtime/cases/probe_weapon_production.scar` | The measurements |
| `tests/runtime/cases/weapon_production_pages.scar` | Pages, marks, captures, the packed British truck |
| `tests/runtime/cases/weapon_production_make.scar` | Every weapon: price, time, ground; five in one queue; cancel; rally point; pick-up |
| `tests/runtime/cases/ai_weapon_production.scar` | An AI-against-AI game, recorded |
| `tests/runtime/play/weapon_production.scar` | The owner's manual scene |

---

### Task 1: Record the research

**Files:**
- Commit: `docs/weapon-production.md` (corrections found while planning: squads ask for cells; the
  British page buttons always show; the icons; Measured 1, 4 and 5), this plan.

- [ ] **Step 1: Identity check.** Run: `python scripts/check-identity.py --tracked --git`.
  Expected: `clean`.
- [ ] **Step 2: Commit.**

```powershell
git add -- docs/weapon-production.md docs/plans/2026-12-02-weapon-production.md
git commit -m "docs: weapon production plan, and design corrections found while planning"
```

### Task 2: The in-game cases, written first

**Files:**
- Modify: `tests/runtime/harness.scar` (two helpers before the last line)
- Create: `tests/runtime/cases/probe_weapon_production.scar`, `weapon_production_pages.scar`,
  `weapon_production_make.scar`, `ai_weapon_production.scar`, `tests/runtime/play/weapon_production.scar`

Every case reads its weapons from the deployed rule's data (`Hedgefire_WeaponProduction.armies`),
so the lists live in the configuration only.

- [ ] **Step 1: Harness helpers.** Insert before `TZ_Log("info", "harness loaded")`:

```lua
-- Order one squad of `blueprint` at the building in `egroup`, as its production button does. The call
-- was measured by probe_weapon_production (docs/weapon-production.md).
function TZ_BuildSquad(egroup, blueprint)
	Command_EntityExt(Game_GetLocalPlayer(), egroup, CMD_BuildSquad, blueprint, false)
end

-- The first entity of the local player within `radius` m of `position` whose blueprint is in
-- `blueprints`, or nil.
function TZ_FindOwnEntity(position, radius, blueprints)
	local found = EGroup_CreateIfNotFound("tz_find_own_entity")
	EGroup_Clear(found)
	World_GetEntitiesNearPoint(Game_GetLocalPlayer(), found, position, radius, OT_Player)
	local result = nil
	EGroup_ForEach(found, function(gid, idx, entity)
		for i = 1, table.getn(blueprints) do
			if result == nil and Entity_GetBlueprint(entity) == blueprints[i] then result = entity end
		end
	end)
	return result
end
```

- [ ] **Step 2: The probe.** Create `tests/runtime/cases/probe_weapon_production.scar`:

```lua
-- Probe (docs/weapon-production.md, "Measured before the build relies on it"), for the army of the
-- run (--race): the shop's main mode and both pages (captures), the call that orders a squad at a
-- building, where a stand-in appears against the building's facing, the population, whether
-- Squad_Destroy removes a squad without GE_SquadKilled, five weapons from one queue, and every
-- weapon's ground version (captures) picked up. Info lines carry the measurements; a check fails only
-- when a fact cannot be measured.
-- Run: python scripts/run-runtime-test.py probe_weapon_production --race <race> --timeout 900
if TZ_CASE_LOADED or not TZ_HARNESS_LOADED then return end
TZ_CASE_LOADED = true
TZ_WATCHDOG_SECONDS = 800

local me = Game_GetLocalPlayer()
local race = Player_GetRaceName(me)
local data = Hedgefire_WeaponProduction
local army = nil
if data ~= nil then army = data.armies[race] end
-- Read when the steps are built, before "rule loaded" can stop a case without the rule.
local firstSeconds = 30
if army ~= nil then firstSeconds = army.weapons[1].seconds end
local LINE = {allies = "sbps/races/allies/soldiers/rifleman_squad.lua", axis = "sbps/races/axis/soldiers/grenadier_squad.lua",
	axis_panzer_elite = "sbps/races/axis_panzer_elite/soldiers/panzer_grenadier_squad.lua",
	allies_commonwealth = "sbps/races/allies_commonwealth/soldiers/tommy_squad.lua"}
local shopGroup = EGroup_Create("tz_pwp_shop")
local shop = nil
local five = nil
local killed = 0
local orderCall = nil
local queueBefore = 0
local population = nil
local standin = nil
local spot = nil
local madeBefore = 0
local count = 0
local pickers = {}
local function newGroup(label) count = count + 1 return SGroup_Create("tz_pwp_" .. label .. "_" .. count) end
local function f(value) return string.format("%.2f", value) end
local function standins(weapon)
	local list = {}
	SGroup_ForEach(Player_GetSquads(me), function(gid, idx, squad)
		if Squad_GetBlueprint(squad) == weapon.squad then table.insert(list, squad) end
	end)
	return list
end
local function grounds(position, radius, blueprint)
	local found = EGroup_CreateIfNotFound("tz_pwp_found")
	EGroup_Clear(found)
	World_GetEntitiesNearPoint(me, found, position, radius, OT_Neutral)
	local list = {}
	EGroup_ForEach(found, function(gid, idx, entity) if Entity_GetBlueprint(entity) == blueprint then table.insert(list, entity) end end)
	return list
end
local function closest(list)
	local best = nil
	for i = 1, table.getn(list) do
		for j = i + 1, table.getn(list) do
			local d = World_DistancePointToPoint(Entity_GetPosition(list[i]), Entity_GetPosition(list[j]))
			if best == nil or d < best then best = d end
		end
	end
	return best or 0
end
local function populationNow()
	local ok, value = pcall(Player_GetCurrentPopulation, me, CT_Personnel)
	if ok then return value end
	return nil
end
function TZ_PWP_Killed() killed = killed + 1 end
local function show(name)
	Camera_FocusOnPosition(Entity_GetPosition(shop), false)
	Misc_SelectEntity(shop)
	TZ_Capture(race .. "-" .. name)
end

-- Candidate calls for "the building makes this squad", tried in turn until one queues or makes it.
local ORDERS = {
	{name = "Command_EntityExt(player, egroup, CMD_BuildSquad, blueprint, false)", run = function(bp) Command_EntityExt(me, shopGroup, CMD_BuildSquad, bp, false) end},
	{name = "Command_EntityExt(player, egroup, CMD_BuildSquad, blueprint)", run = function(bp) Command_EntityExt(me, shopGroup, CMD_BuildSquad, bp) end},
	{name = "Command_EntityExt(player, egroup, CMD_InstantBuildSquad, blueprint, false)", run = function(bp) Command_EntityExt(me, shopGroup, CMD_InstantBuildSquad, bp, false) end},
}

local steps = {
	{name = "rule loaded", poll = function() return army ~= nil and Rule_Exists(Hedgefire_WeaponProduction_Tick) end, timeout = 1, required = true},
	{name = "setup", run = function()
		for i = 1, World_GetPlayerCount() do
			local player = World_GetPlayerAt(i)
			if player ~= me then AI_Enable(player, false) end
		end
		FOW_RevealAll()
		Player_SetResource(me, RT_Manpower, 3000)
		Player_SetResource(me, RT_Munition, 5000)
		Player_SetResource(me, RT_Fuel, 1000)
		if race == "allies_commonwealth" then
			shop = TZ_FindOwnEntity(Player_GetStartingPosition(me), 40, army.shops)
		else
			Util_CreateEntities(me, shopGroup, army.shops[1], TZ_NearStart(45, 15), 1)
			shop = EGroup_GetSpawnedEntityAt(shopGroup, 1)
		end
		EGroup_Clear(shopGroup)
		EGroup_Add(shopGroup, shop)
		local position, heading = Entity_GetPosition(shop), Entity_GetHeading(shop)
		TZ_Log("info", "shop at " .. f(position.x) .. "," .. f(position.z) .. " heading " .. f(heading.x) .. "," .. f(heading.z) .. " radius " .. f(Entity_GetRadius(shop)))
		-- The raw stand-in is measured first, so the rule waits until the measurements are taken.
		Rule_Remove(Hedgefire_WeaponProduction_Tick)
		local ok, problem = pcall(Rule_AddPlayerEvent, TZ_PWP_Killed, me, GE_SquadKilled)
		TZ_Log("info", "Rule_AddPlayerEvent(GE_SquadKilled) " .. (ok and "registered" or ("raised " .. tostring(problem))))
	end},
	{name = "main mode", wait = 2, run = function() show("1-main") end},
	{name = "anti-tank page", wait = 2, run = function() Cmd_Ability(shopGroup, army.toggles.anti_tank) end},
	{name = "anti-tank page shown", wait = 2, run = function()
		TZ_Check("anti-tank mark", Entity_HasUpgrade(shop, data.marks.anti_tank) and not Entity_HasUpgrade(shop, data.marks.infantry), "")
		show("2-anti-tank")
	end},
	{name = "infantry page", wait = 2, run = function()
		Cmd_Ability(shopGroup, army.toggles.anti_tank)
		Cmd_Ability(shopGroup, army.toggles.infantry)
	end},
	{name = "infantry page shown", wait = 2, run = function()
		TZ_Check("infantry mark", Entity_HasUpgrade(shop, data.marks.infantry) and not Entity_HasUpgrade(shop, data.marks.anti_tank), "")
		show("3-infantry")
	end},
	{name = "main again", wait = 2, run = function() Cmd_Ability(shopGroup, army.toggles.infantry) end},
	{name = "main again shown", wait = 2, run = function()
		TZ_Check("no mark", not Entity_HasUpgrade(shop, data.marks.anti_tank) and not Entity_HasUpgrade(shop, data.marks.infantry), "")
		show("4-main-again")
		population = populationNow()
	end},
}
for i = 1, table.getn(ORDERS) do
	TZ_Append(steps, {
		{name = "order call " .. i, wait = 1, run = function()
			if orderCall ~= nil then return end
			queueBefore = Entity_GetProductionQueueSize(shop)
			local ok, problem = pcall(ORDERS[i].run, army.weapons[1].squad)
			TZ_Log("info", ORDERS[i].name .. (ok and " accepted" or (" raised " .. tostring(problem))))
		end},
		{name = "order call " .. i .. " result", wait = 2, run = function()
			if orderCall ~= nil then return end
			local queued = Entity_GetProductionQueueSize(shop)
			local made = table.getn(standins(army.weapons[1]))
			TZ_Log("info", ORDERS[i].name .. ": queue " .. queueBefore .. " -> " .. queued .. ", stand-ins " .. made)
			if queued > queueBefore or made > 0 then orderCall = i end
		end},
	})
end
TZ_Append(steps, {
	{name = "an order call works", run = function()
		TZ_Check("an order call works", orderCall ~= nil, orderCall and ORDERS[orderCall].name or "none of the candidates")
	end},
	{name = "stand-in appears", poll = function() return table.getn(standins(army.weapons[1])) > 0 end, timeout = firstSeconds + 20, required = true},
	{name = "stand-in measured", run = function()
		standin = standins(army.weapons[1])[1]
		spot = Squad_GetPosition(standin)
		local position, heading = Entity_GetPosition(shop), Entity_GetHeading(shop)
		local dx, dz = spot.x - position.x, spot.z - position.z
		local distance = World_DistancePointToPoint(spot, position)
		local facing = 0
		if distance > 0 then facing = (dx * heading.x + dz * heading.z) / distance end
		TZ_Log("info", "stand-in " .. f(distance) .. " m from the shop's centre, cosine to its facing " .. f(facing) .. ", men " .. Squad_Count(standin))
		TZ_Log("info", "population " .. tostring(population) .. " -> " .. tostring(populationNow()))
		show("5-standin")
	end},
	{name = "remove the stand-in", wait = 2, run = function()
		Squad_Destroy(standin)
	end},
	{name = "removed without a death", wait = 2, run = function()
		TZ_Check("stand-in gone", table.getn(standins(army.weapons[1])) == 0, "")
		TZ_Log("info", "GE_SquadKilled after Squad_Destroy: " .. killed)
		Rule_AddInterval(Hedgefire_WeaponProduction_Tick, data.interval)
		madeBefore = data.made
		for i = 1, table.getn(army.weapons) do
			if five == nil and army.weapons[i].page == "infantry" then five = army.weapons[i] end
		end
		for n = 1, 5 do ORDERS[orderCall].run(five.squad) end
	end},
	{name = "five made", poll = function() return data.made >= madeBefore + 5 end, timeout = 5 * 45 + 30},
	{name = "five on the ground", wait = 2, run = function()
		local list = grounds(spot, 10, five.ground)
		TZ_Check("five separate weapons", table.getn(list) == 5 and closest(list) > 1, table.getn(list) .. " lying, closest pair " .. f(closest(list)) .. " m")
		show("6-five")
	end},
	{name = "every ground version", wait = 2, run = function()
		local row = EGroup_Create("tz_pwp_row")
		for i = 1, table.getn(army.weapons) do
			Util_CreateEntities(nil, row, army.weapons[i].ground, TZ_NearStart(20 + 3 * i, 40), 1)
		end
		Camera_FocusOnPosition(TZ_NearStart(20 + 1.5 * table.getn(army.weapons), 40), false)
	end},
	{name = "ground capture", wait = 2, run = function() TZ_Capture(race .. "-7-grounds") end},
	{name = "pick up each", wait = 3, run = function()
		for i = 1, table.getn(army.weapons) do
			local weapon = army.weapons[i]
			local sg = newGroup("picker")
			Util_CreateSquads(me, sg, BP_GetSquadBlueprint(LINE[race]), TZ_NearStart(20 + 3 * i, 46))
			local single = EGroup_Create("tz_pwp_single_" .. i)
			local list = grounds(TZ_NearStart(20 + 3 * i, 40), 1.5, weapon.ground)
			if list[1] ~= nil then
				EGroup_Add(single, list[1])
				Command_SquadEntity(me, sg, SCMD_PickUpSlotItem, single, true)
			end
			pickers[i] = sg
		end
	end},
	{name = "picked up", wait = 20, run = function()
		for i = 1, table.getn(army.weapons) do
			local weapon = army.weapons[i]
			local held = Squad_GetNumSlotItem(SGroup_GetSpawnedSquadAt(pickers[i], 1), weapon.item)
			TZ_Check("pick up " .. weapon.id, held == 1, held .. " held")
		end
	end},
})
TZ_Run(steps)
```

- [ ] **Step 3: The pages case.** Create `tests/runtime/cases/weapon_production_pages.scar`:

```lua
-- Weapon production: the pages (docs/weapon-production.md, "Verification"), for the army of the run
-- (--race). Checks: each page button sets its own mark and clears it again, and only one mark is set
-- at a time; captures of the main mode and both pages for reading (the own buttons hidden, the
-- weapons in their cells, the page's button lit). British only: packed up, the truck makes no
-- weapon, and a page still opens and closes.
-- Run: python scripts/run-runtime-test.py weapon_production_pages --race <race>
if TZ_CASE_LOADED or not TZ_HARNESS_LOADED then return end
TZ_CASE_LOADED = true

local me = Game_GetLocalPlayer()
local race = Player_GetRaceName(me)
local data = Hedgefire_WeaponProduction
local army = nil
if data ~= nil then army = data.armies[race] end
local shopGroup = EGroup_Create("tz_wpp_shop")
local shop = nil
local function marks()
	local a, i = Entity_HasUpgrade(shop, data.marks.anti_tank), Entity_HasUpgrade(shop, data.marks.infantry)
	return (a and "anti-tank" or "-") .. "/" .. (i and "infantry" or "-")
end
local function show(name)
	Camera_FocusOnPosition(Entity_GetPosition(shop), false)
	Misc_SelectEntity(shop)
	TZ_Capture(race .. "-" .. name)
end
local queued = 0
local steps = {
	{name = "rule loaded", poll = function() return army ~= nil end, timeout = 1, required = true},
	{name = "setup", run = function()
		for i = 1, World_GetPlayerCount() do
			local player = World_GetPlayerAt(i)
			if player ~= me then AI_Enable(player, false) end
		end
		FOW_RevealAll()
		Player_SetResource(me, RT_Munition, 3000)
		Player_SetResource(me, RT_Manpower, 3000)
		if race == "allies_commonwealth" then
			shop = TZ_FindOwnEntity(Player_GetStartingPosition(me), 40, army.shops)
		else
			Util_CreateEntities(me, shopGroup, army.shops[1], TZ_NearStart(45, 15), 1)
			shop = EGroup_GetSpawnedEntityAt(shopGroup, 1)
		end
		EGroup_Clear(shopGroup)
		EGroup_Add(shopGroup, shop)
	end},
	{name = "main mode", wait = 2, run = function() TZ_Check("main: no mark", marks() == "-/-", marks()) show("1-main") end},
	{name = "open anti-tank", wait = 2, run = function() Cmd_Ability(shopGroup, army.toggles.anti_tank) end},
	{name = "anti-tank page", wait = 2, run = function() TZ_Check("anti-tank page: its mark only", marks() == "anti-tank/-", marks()) show("2-anti-tank") end},
	{name = "close anti-tank", wait = 2, run = function() Cmd_Ability(shopGroup, army.toggles.anti_tank) end},
	{name = "closed", wait = 2, run = function() TZ_Check("closed: no mark", marks() == "-/-", marks()) end},
	{name = "open infantry", wait = 1, run = function() Cmd_Ability(shopGroup, army.toggles.infantry) end},
	{name = "infantry page", wait = 2, run = function() TZ_Check("infantry page: its mark only", marks() == "-/infantry", marks()) show("3-infantry") end},
	{name = "close infantry", wait = 2, run = function() Cmd_Ability(shopGroup, army.toggles.infantry) end},
	{name = "main again", wait = 2, run = function() TZ_Check("main again: no mark", marks() == "-/-", marks()) show("4-main-again") end},
}
if race == "allies_commonwealth" then
	TZ_Append(steps, {
		{name = "pack up", run = function()
			Cmd_InstantUpgrade(shopGroup, BP_GetUpgradeBlueprint("upgrade/allies_cw/commonwealth_building_enable_mobile.lua"))
		end},
		{name = "order while packed", wait = 3, run = function()
			queued = Entity_GetProductionQueueSize(shop)
			TZ_BuildSquad(shopGroup, army.weapons[1].squad)
		end},
		{name = "nothing queued while packed", wait = 2, run = function()
			TZ_Check("packed: no weapon queued", Entity_GetProductionQueueSize(shop) == queued, queued .. " -> " .. Entity_GetProductionQueueSize(shop))
			Cmd_Ability(shopGroup, army.toggles.anti_tank)
		end},
		{name = "page opens while packed", wait = 2, run = function()
			TZ_Check("packed: page opens", marks() == "anti-tank/-", marks())
			show("5-packed-page")
			Cmd_Ability(shopGroup, army.toggles.anti_tank)
		end},
		{name = "page closes while packed", wait = 2, run = function() TZ_Check("packed: page closes", marks() == "-/-", marks()) end},
	})
end
TZ_Run(steps)
```

- [ ] **Step 4: The making case.** Create `tests/runtime/cases/weapon_production_make.scar`:

```lua
-- Weapon production: making (docs/weapon-production.md, "Verification"), for the army of the run
-- (--race). For every weapon of the army: its price is taken when it is ordered, and its ground
-- version lies near the building within its time plus three seconds. Then: five of one weapon from
-- one queue lie apart; a cancelled weapon is refunded and never made; with the rally point set far
-- away the weapon still lies at the building; a line squad picks weapons up to one per man; an enemy
-- squad picks one up. Resources keep coming in while the case runs, so a charge is the drop over
-- one second within ten of the price, and a refund the rise over two seconds of at least the price.
-- Run: python scripts/run-runtime-test.py weapon_production_make --race <race> --timeout 1500
if TZ_CASE_LOADED or not TZ_HARNESS_LOADED then return end
TZ_CASE_LOADED = true
TZ_WATCHDOG_SECONDS = 1200

local me = Game_GetLocalPlayer()
local race = Player_GetRaceName(me)
local data = Hedgefire_WeaponProduction
local army = nil
if data ~= nil then army = data.armies[race] end
-- Read when the steps are built, before "rule loaded" can stop a case without the rule.
local firstSeconds = 30
if army ~= nil then firstSeconds = army.weapons[1].seconds end
local line = nil
local enemyLine = nil
local mid = nil
local LINE = {allies = "sbps/races/allies/soldiers/rifleman_squad.lua", axis = "sbps/races/axis/soldiers/grenadier_squad.lua",
	axis_panzer_elite = "sbps/races/axis_panzer_elite/soldiers/panzer_grenadier_squad.lua",
	allies_commonwealth = "sbps/races/allies_commonwealth/soldiers/tommy_squad.lua"}
local shopGroup = EGroup_Create("tz_wpm_shop")
local shop = nil
local enemy = nil
local spot = nil
local before = {}
local started = 0
local made = 0
local function f(value) return string.format("%.1f", value) end
local function resources() return {manpower = Player_GetResource(me, RT_Manpower), munition = Player_GetResource(me, RT_Munition)} end
local function grounds(position, radius, blueprint)
	local found = EGroup_CreateIfNotFound("tz_wpm_found")
	EGroup_Clear(found)
	World_GetEntitiesNearPoint(me, found, position, radius, OT_Neutral)
	local list = {}
	EGroup_ForEach(found, function(gid, idx, entity)
		if blueprint == nil or Entity_GetBlueprint(entity) == blueprint then table.insert(list, entity) end
	end)
	return list
end
local function closest(list)
	local best = nil
	for i = 1, table.getn(list) do
		for j = i + 1, table.getn(list) do
			local d = World_DistancePointToPoint(Entity_GetPosition(list[i]), Entity_GetPosition(list[j]))
			if best == nil or d < best then best = d end
		end
	end
	return best or 0
end
-- How many weapons of `blueprint` lie within 25 m of the shop.
local function lying(blueprint) return table.getn(grounds(Entity_GetPosition(shop), 25, blueprint)) end

local steps = {
	{name = "rule loaded", poll = function() return army ~= nil end, timeout = 1, required = true},
	{name = "setup", run = function()
		for i = 1, World_GetPlayerCount() do
			local player = World_GetPlayerAt(i)
			if player ~= me then AI_Enable(player, false) enemy = player end
		end
		FOW_RevealAll()
		Player_SetResource(me, RT_Manpower, 5000)
		Player_SetResource(me, RT_Munition, 9000)
		if race == "allies_commonwealth" then
			shop = TZ_FindOwnEntity(Player_GetStartingPosition(me), 40, army.shops)
		else
			Util_CreateEntities(me, shopGroup, army.shops[1], TZ_NearStart(45, 15), 1)
			shop = EGroup_GetSpawnedEntityAt(shopGroup, 1)
		end
		EGroup_Clear(shopGroup)
		EGroup_Add(shopGroup, shop)
	end},
}
for i = 1, table.getn(army and army.weapons or {}) do
	local weapon = army.weapons[i]
	local count = 0
	TZ_Append(steps, {
		{name = "order " .. weapon.id, wait = 1, run = function()
			before = resources()
			count = lying(weapon.ground)
			made = data.made
			started = World_GetGameTime()
			TZ_BuildSquad(shopGroup, weapon.squad)
		end},
		{name = "charged " .. weapon.id, wait = 1, run = function()
			local now = resources()
			local munition, manpower = before.munition - now.munition, before.manpower - now.manpower
			local charged = munition >= weapon.munition - 10 and munition <= weapon.munition + 0.5
			if weapon.manpower > 0 then charged = charged and manpower >= weapon.manpower - 10 and manpower <= weapon.manpower + 0.5 end
			TZ_Check("price of " .. weapon.id, charged, "munitions " .. f(munition) .. " of " .. weapon.munition .. ", manpower " .. f(manpower) .. " of " .. weapon.manpower)
		end},
		{name = "made " .. weapon.id, poll = function() return data.made > made end, timeout = weapon.seconds + 20},
		{name = "lying " .. weapon.id, wait = 1, run = function()
			local took = World_GetGameTime() - 1 - started
			TZ_Check("time of " .. weapon.id, took >= weapon.seconds - 1 and took <= weapon.seconds + 3, f(took) .. " s of " .. weapon.seconds)
			TZ_Check("ground " .. weapon.id, lying(weapon.ground) == count + 1, count .. " -> " .. lying(weapon.ground))
			if spot == nil then spot = Entity_GetPosition(grounds(Entity_GetPosition(shop), 25, weapon.ground)[1]) end
		end},
	})
end
TZ_Append(steps, {
	{name = "five ordered", wait = 1, run = function()
		made = data.made
		for n = 1, 5 do TZ_BuildSquad(shopGroup, army.weapons[1].squad) end
	end},
	{name = "five made", poll = function() return data.made >= made + 5 end, timeout = 5 * firstSeconds + 30},
	{name = "five apart", wait = 2, run = function()
		-- One of the first weapon was made in the loop above, so six lie by the building.
		local list = grounds(Entity_GetPosition(shop), 25, army.weapons[1].ground)
		TZ_Check("five apart", table.getn(list) >= 6 and closest(list) > 1, table.getn(list) .. " lying, closest pair " .. f(closest(list)) .. " m")
	end},
	{name = "cancel ordered", wait = 1, run = function()
		made = data.made
		TZ_BuildSquad(shopGroup, army.weapons[1].squad)
	end},
	{name = "cancel", wait = 2, run = function()
		mid = resources()
		Command_Entity(me, shopGroup, CMD_CancelProduction)
	end},
	{name = "refunded", wait = 2, run = function()
		local now = resources()
		TZ_Check("cancel refunds", now.munition - mid.munition >= army.weapons[1].munition - 0.5, f(mid.munition) .. " -> " .. f(now.munition))
	end},
	{name = "never made", wait = firstSeconds + 5, run = function()
		TZ_Check("cancel makes nothing", data.made == made and Entity_GetProductionQueueSize(shop) == 0, "made " .. data.made - made)
	end},
	{name = "rally point far away", run = function()
		Command_EntityPos(me, shopGroup, CMD_RallyPoint, TZ_NearStart(90, 70))
		made = data.made
		TZ_BuildSquad(shopGroup, army.weapons[1].squad)
	end},
	{name = "made with a rally point", poll = function() return data.made > made end, timeout = firstSeconds + 20},
	{name = "at the building, not at the rally point", wait = 1, run = function()
		local far = grounds(TZ_NearStart(90, 70), 10, nil)
		TZ_Check("rally point: weapon at the building", table.getn(far) == 0, table.getn(far) .. " weapons at the rally point")
	end},
	{name = "line squad picks up", run = function()
		line = SGroup_Create("tz_wpm_line")
		Util_CreateSquads(me, line, BP_GetSquadBlueprint(LINE[race]), spot)
		local list = grounds(Entity_GetPosition(shop), 25, nil)
		for i = 1, table.getn(list) do
			local single = EGroup_Create("tz_wpm_single_" .. i)
			EGroup_Add(single, list[i])
			Command_SquadEntity(me, line, SCMD_PickUpSlotItem, single, true)
		end
	end},
	{name = "line squad holds one per man", wait = 45, run = function()
		local squad = SGroup_GetSpawnedSquadAt(line, 1)
		TZ_Check("one per man", Squad_GetSlotItemCount(squad) == Squad_Count(squad), Squad_GetSlotItemCount(squad) .. " items, " .. Squad_Count(squad) .. " men")
	end},
	{name = "enemy picks up", run = function()
		local list = grounds(Entity_GetPosition(shop), 25, nil)
		enemyLine = SGroup_Create("tz_wpm_enemy")
		Util_CreateSquads(enemy, enemyLine, BP_GetSquadBlueprint(LINE[Player_GetRaceName(enemy)]), Entity_GetPosition(list[1]))
		local single = EGroup_Create("tz_wpm_enemy_single")
		EGroup_Add(single, list[1])
		Command_SquadEntity(enemy, enemyLine, SCMD_PickUpSlotItem, single, true)
	end},
	{name = "enemy holds it", wait = 15, run = function()
		local held = Squad_GetSlotItemCount(SGroup_GetSpawnedSquadAt(enemyLine, 1))
		TZ_Check("enemy picks up", held >= 1, held .. " items")
	end},
})
TZ_Run(steps)
```

- [ ] **Step 5: The AI case.** Create `tests/runtime/cases/ai_weapon_production.scar`:

```lua
-- Case: the skirmish AI and the weapon shops (docs/weapon-production.md, "Verification": no AI makes a
-- stand-in). The tester's side is handed to the AI and both AIs play for twelve game minutes; every
-- minute each player's shop buildings and queued items, and the rule's count of weapons made, are
-- logged. Checked at the end: no weapon was made.
-- Run: python scripts/run-runtime-test.py ai_weapon_production --timeout 1200
if TZ_CASE_LOADED or not TZ_HARNESS_LOADED then return end
TZ_CASE_LOADED = true
TZ_WATCHDOG_SECONDS = 900

local me = Game_GetLocalPlayer()
local data = Hedgefire_WeaponProduction
local steps = {
	{name = "rule loaded", poll = function() return data ~= nil end, timeout = 1, required = true},
	{name = "setup", run = function()
		local ok, problem = pcall(AI_Enable, me, true)
		TZ_Log("info", "AI_Enable(tester) " .. (ok and "called" or ("raised " .. tostring(problem))))
	end},
}
local function record(minute)
	for p = 1, World_GetPlayerCount() do
		local player = World_GetPlayerAt(p)
		local army = data.armies[Player_GetRaceName(player)]
		local shops, queued = 0, 0
		if army ~= nil then
			local found = EGroup_CreateIfNotFound("tz_awp_found")
			EGroup_Clear(found)
			World_GetEntitiesNearPoint(player, found, Player_GetStartingPosition(player), 200, OT_Player)
			EGroup_ForEach(found, function(gid, idx, entity)
				for s = 1, table.getn(army.shops) do
					if Entity_GetBlueprint(entity) == army.shops[s] then
						shops = shops + 1
						queued = queued + Entity_GetProductionQueueSize(entity)
					end
				end
			end)
		end
		TZ_Log("info", "minute " .. minute .. ", player " .. p .. " (" .. Player_GetRaceName(player) .. "): shops " .. shops .. ", queued " .. queued .. ", made so far " .. data.made)
	end
end
for minute = 1, 12 do
	table.insert(steps, {name = "minute " .. minute, wait = 60, run = function() record(minute) end})
end
TZ_Append(steps, {{name = "end", wait = 1, run = function() TZ_Check("no AI made a weapon", data.made == 0, data.made .. " made") end}})
TZ_Run(steps)
```

- [ ] **Step 6: The manual scene.** Create `tests/runtime/play/weapon_production.scar`:

```lua
-- Manual test scene for weapon production (docs/weapon-production.md), for the player to play with
-- any of the four armies:
--   python scripts/run-runtime-test.py --play weapon_production --race allies --enemy-race axis
--   python scripts/run-runtime-test.py --play weapon_production --race axis --enemy-race allies
--   python scripts/run-runtime-test.py --play weapon_production --race axis_panzer_elite --enemy-race allies
--   python scripts/run-runtime-test.py --play weapon_production --race allies_commonwealth --enemy-race axis
-- A few seconds after the mission starts: plenty of resources, the map revealed, the opponent's AI
-- off, the army's shop beside the HQ (the British use their HQ truck) with the camera on it, and two
-- line squads in front of it to pick the weapons up.
-- Nothing quits: the player closes the game, and the runner then removes its temporary files.
if TZ_CASE_LOADED or not TZ_HARNESS_LOADED then return end
TZ_CASE_LOADED = true

local me = Game_GetLocalPlayer()
local race = Player_GetRaceName(me)
local LINE = {allies = "sbps/races/allies/soldiers/rifleman_squad.lua", axis = "sbps/races/axis/soldiers/grenadier_squad.lua",
	axis_panzer_elite = "sbps/races/axis_panzer_elite/soldiers/panzer_grenadier_squad.lua",
	allies_commonwealth = "sbps/races/allies_commonwealth/soldiers/tommy_squad.lua"}
local stage = 0
ready = false
function TZ_PlayWeaponProduction()
	local data = Hedgefire_WeaponProduction
	if data == nil then return end
	local army = data.armies[race]
	stage = stage + 1
	if stage == 1 then
		for i = 1, World_GetPlayerCount() do
			local player = World_GetPlayerAt(i)
			if player ~= me then AI_Enable(player, false) end
		end
		FOW_RevealAll()
		Player_SetResource(me, RT_Manpower, 3000)
		Player_SetResource(me, RT_Munition, 3000)
		Player_SetResource(me, RT_Fuel, 1000)
	elseif stage == 2 then
		local shop = nil
		if race == "allies_commonwealth" then
			shop = TZ_FindOwnEntity(Player_GetStartingPosition(me), 40, army.shops)
		else
			local group = EGroup_Create("tz_play_wp_shop")
			Util_CreateEntities(me, group, army.shops[1], TZ_NearStart(45, 15), 1)
			shop = EGroup_GetSpawnedEntityAt(group, 1)
		end
		for n = 1, 2 do
			Util_CreateSquads(me, SGroup_Create("tz_play_wp_line_" .. n), BP_GetSquadBlueprint(LINE[race]), TZ_NearStart(35 + 6 * n, 30))
		end
		Camera_FocusOnPosition(Entity_GetPosition(shop), false)
		Misc_SelectEntity(shop)
		ready = true
		TZ_Log("info", "play scene ready")
		Rule_Remove(TZ_PlayWeaponProduction)
	end
end
Rule_AddInterval(TZ_PlayWeaponProduction, 2)
```

- [ ] **Step 7: Watch one fail.** With the game closed (`Get-Process RelicCOH` returns nothing), run:
  `python scripts/run-runtime-test.py weapon_production_pages --race allies`.
  Expected: FAIL, `rule loaded` timed out (no `Hedgefire_WeaponProduction` yet).
- [ ] **Step 8: Commit.**

```powershell
python scripts/check-identity.py --tracked --git
git add -- tests/runtime/harness.scar tests/runtime/cases/probe_weapon_production.scar tests/runtime/cases/weapon_production_pages.scar tests/runtime/cases/weapon_production_make.scar tests/runtime/cases/ai_weapon_production.scar tests/runtime/play/weapon_production.scar
git commit -m "test: weapon production cases and manual scene, written before the build"
```

### Task 3: Settings, the string range, the import and the veterancy scope

**Files:**
- Create: `config/weapon-production.json`
- Modify: `scripts/lib/localization.js` (`RANGES`), `config/scarutil.json` (`imports`),
  `config/veterancy.json` (`scope.except`), `scripts/lib/veterancy.js` (`inScopePath`)

- [ ] **Step 1: The settings.** Create `config/weapon-production.json`:

```json
{
  "note": "Weapon production (docs/weapon-production.md): four shop buildings make hand-held infantry weapons like units, on two submenu pages, and a SCAR rule puts each finished weapon on the ground in front of the building. Built by scripts/build-weapon-production.js; the layer is scripts/lib/weapon-production.js; icons by scripts/export-weapon-icons.py.",
  "design": "docs/weapon-production.md",
  "rules": {
    "price": "the dearest stock price per weapon among the listed packages (the cost divided by the weapons the package gives), rounded to 5",
    "time": "10 s plus 1 s per 5 munitions, rounded to 5 s, at most 45 s"
  },
  "pages": {
    "anti_tank": {"name": "Anti-tank Weapons", "help": "Shows the anti-tank weapons this building makes. Press again to return."},
    "infantry": {"name": "Infantry Weapons", "help": "Shows the infantry weapons this building makes. Press again to return."}
  },
  "page_icons": {
    "allied": {"anti_tank": "upgrades\\icon_package_anti_tank", "infantry": "upgrades\\icon_package_anti_infantry"},
    "axis": {"anti_tank": "upgrades\\package_panzerschrek", "infantry": "upgrades\\package_mp44_smg"}
  },
  "icons": {
    "lit_gain": [1.2, 1.2, 1.08],
    "lit_note": "The mean gain of the stock lit build-menu buttons over their plain ones (icon_command_build_basic, _advanced: red 1.19 to 1.21, green 1.17 to 1.19, blue 1.08), measured 2026-12-02.",
    "weapon_template": "abilities/ability_axis_squad_drop_weapon",
    "subject_box": [2, 2, 62, 62]
  },
  "mark_template": "upgrade/ability_lock_out.rgd",
  "toggle_template": "abilities/repair_ability.rgd",
  "toggle_note": "The fields of garrison repair's structure toggle (build-garrison-repair.js, buildToggle), which shows on structures in game.",
  "standin": {
    "folder": "hedgefire_weapons",
    "templates": {
      "allies": {"squad": "sbps/races/allies/soldiers/sniper_squad.rgd", "entity": "ebps/races/allies/soldiers/sniper.rgd"},
      "allies_commonwealth": {"squad": "sbps/races/allies_commonwealth/soldiers/lieutenant.rgd", "entity": "ebps/races/allies_commonwealth/soldiers/officer_lieutenant.rgd"},
      "axis": {"squad": "sbps/races/axis/soldiers/sniper.rgd", "entity": "ebps/races/axis/soldiers/sniper.rgd"},
      "axis_panzer_elite": {"squad": "sbps/races/axis_panzer_elite/soldiers/panzer_grenadier_squad.rgd", "entity": "ebps/races/axis_panzer_elite/soldiers/panzer_grenadier.rgd"}
    }
  },
  "ground_template": "ebps/gameplay/props/allied_m1918_bar_item.rgd",
  "shops": [
    {"army": "allies", "list": "allied", "buildings": ["ebps/races/allies/buildings/quarter_master.rgd"],
     "cells": {"anti_tank": 10, "infantry": 11},
     "own": ["upgrade/allies/allies_resource_upgrade.rgd", "upgrade/allies/allies_resource_upgrade_advanced.rgd"]},
    {"army": "allies_commonwealth", "list": "allied",
     "buildings": ["ebps/races/allies_commonwealth/vehicles/hq.rgd", "ebps/races/allies_commonwealth/vehicles/hq_reinforcement.rgd"],
     "cells": {"anti_tank": 10, "infantry": 11},
     "weapon_requirement": "upgrade/allies_cw/commonwealth_building_enable_spawning.rgd",
     "own": ["abilities/commonwealth_truck_hq_setup.rgd",
       "sbps/races/allies_commonwealth/soldiers/lieutenant.rgd", "sbps/races/allies_commonwealth/soldiers/tommy_squad.rgd", "sbps/races/allies_commonwealth/soldiers/tommy_squad_canadian.rgd",
       "sbps/races/allies_commonwealth/vehicles/armoured_hq_squad.rgd", "sbps/races/allies_commonwealth/vehicles/bren_carrier_squad.rgd", "sbps/races/allies_commonwealth/vehicles/eselschreck_squad.rgd", "sbps/races/allies_commonwealth/vehicles/soldiers_hq_squad.rgd",
       "upgrade/allies_cw/commonwealth_building_enable_mobile.rgd", "upgrade/allies_cw/commonwealth_building_enable_spawning.rgd", "upgrade/allies_cw/hedgefire_replacement_depot.rgd"]},
    {"army": "axis", "list": "axis", "buildings": ["ebps/races/axis/buildings/quarter_master.rgd"],
     "cells": {"anti_tank": 10, "infantry": 11},
     "own": ["upgrade/axis/hedgefire_veteran_infantry_4.rgd", "upgrade/axis/hedgefire_veteran_infantry_5.rgd", "upgrade/axis/hedgefire_veteran_support_4.rgd", "upgrade/axis/hedgefire_veteran_support_5.rgd",
       "upgrade/axis/hedgefire_veteran_tank_4.rgd", "upgrade/axis/hedgefire_veteran_tank_5.rgd", "upgrade/axis/hedgefire_veteran_vehicle_4.rgd", "upgrade/axis/hedgefire_veteran_vehicle_5.rgd",
       "upgrade/axis/veteran_infantry_1.rgd", "upgrade/axis/veteran_infantry_2.rgd", "upgrade/axis/veteran_infantry_3.rgd", "upgrade/axis/veteran_support_1.rgd", "upgrade/axis/veteran_support_2.rgd", "upgrade/axis/veteran_support_3.rgd",
       "upgrade/axis/veteran_tank_1.rgd", "upgrade/axis/veteran_tank_2.rgd", "upgrade/axis/veteran_tank_3.rgd", "upgrade/axis/veteran_vehicle_1.rgd", "upgrade/axis/veteran_vehicle_2.rgd", "upgrade/axis/veteran_vehicle_3.rgd"]},
    {"army": "axis_panzer_elite", "list": "axis", "buildings": ["ebps/races/axis_panzer_elite/buildings/logistik_kompanie.rgd"],
     "cells": {"anti_tank": 8, "infantry": 11},
     "own": ["abilities/axis_off_map_defensive_bombardment.rgd",
       "sbps/races/axis_panzer_elite/vehicles/221_armoured_car_squad.rgd", "sbps/races/axis_panzer_elite/vehicles/250_vampire_halftrack_squad.rgd", "sbps/races/axis_panzer_elite/vehicles/251_heavy_halftrack_squad.rgd",
       "upgrade/axis_pe/upgrade_at_grenade.rgd", "upgrade/axis_pe/upgrade_squad_size.rgd"]}
  ],
  "weapons": [
    {"id": "bazooka", "list": "allied", "page": "anti_tank", "name": "M9 Bazooka", "items": ["slot_item/allies_m9bazooka.rgd"],
     "packages": ["upgrade/allies/items/allies_rifle_squad_anti_tank_package.rgd", "upgrade/allies_cw/items/commonwealth_anti_tank_package.rgd"],
     "ground": "ebps/gameplay/props/allied_m9bazooka_item.rgd", "manpower": 30, "munition": 45, "seconds": 20},
    {"id": "recoilless_rifle", "list": "allied", "page": "anti_tank", "name": "M18 Recoilless Rifle", "items": ["slot_item/allies_m18_recoilless_rifle.rgd"],
     "packages": ["upgrade/allies/items/allies_paratrooper_anti_tank_package.rgd"],
     "ground": "ebps/gameplay/props/allied_m18_recoilless_rifle_item.rgd", "munition": 65, "seconds": 25},
    {"id": "piat", "list": "allied", "page": "anti_tank", "name": "PIAT", "items": ["slot_item/commonwealth_piat.rgd"],
     "packages": ["upgrade/allies_cw/items/commonwealth_sgt_piat_package.rgd"],
     "ground": "ebps/gameplay/props/commonwealth_piat_item.rgd", "munition": 40, "seconds": 20},
    {"id": "boys_rifle", "list": "allied", "page": "anti_tank", "name": "Boys Anti-tank Rifle", "items": ["slot_item/commonwealth_boys_at_rifle.rgd"],
     "packages": ["upgrade/allies_cw/items/commonwealth_boys_at_rifle.rgd"],
     "ground": "ebps/gameplay/props/allied_boys_at_rifle_item.rgd", "munition": 35, "seconds": 15,
     "icon": "abilities\\hedgefire_weapon_boys_rifle", "master": "design/hedgefire/squad-weapons/hedgefire_drop_boys_rifle.png"},
    {"id": "bar", "list": "allied", "page": "infantry", "name": "BAR", "items": ["slot_item/allies_m1918_bar.rgd"],
     "packages": ["upgrade/allies/items/allies_rifle_squad_suppression_package.rgd"],
     "ground": "ebps/gameplay/props/allied_m1918_bar_item.rgd", "munition": 45, "seconds": 20},
    {"id": "m1919", "list": "allied", "page": "infantry", "name": "M1919 Machine Gun", "items": ["slot_item/allies_m1919_lmg_item.rgd"],
     "packages": ["upgrade/allies/items/allies_squad_item_m1919_lmg.rgd"],
     "ground": "ebps/gameplay/props/allied_m1919_lmg_item.rgd", "munition": 100, "seconds": 30,
     "icon": "abilities\\hedgefire_weapon_m1919", "master": "design/hedgefire/squad-weapons/hedgefire_drop_m1919.png"},
    {"id": "cal50", "list": "allied", "page": "infantry", "name": ".50 cal Machine Gun", "items": ["slot_item/allies_50cal_hmg_squad_item.rgd"],
     "packages": ["upgrade/allies/items/allies_50cal_hmg_squad.rgd"],
     "ground": "ebps/gameplay/props/allied_50cal_hmg_squad_item.rgd", "munition": 100, "seconds": 30,
     "icon": "abilities\\hedgefire_weapon_cal50", "master": "design/hedgefire/squad-weapons/hedgefire_drop_cal50.png"},
    {"id": "bren", "list": "allied", "page": "infantry", "name": "Bren Gun", "items": ["slot_item/commonwealth_bren_mark_2.rgd"],
     "packages": ["upgrade/allies_cw/items/commonwealth_sgt_bren_package.rgd"],
     "ground": "ebps/gameplay/props/commonwealth_bren_item.rgd", "munition": 40, "seconds": 20},
    {"id": "thompson", "list": "allied", "page": "infantry", "name": "Thompson", "items": ["slot_item/allies_thompson_smg.rgd"],
     "packages": ["upgrade/allies/items/allies_rifle_squad_anti_infantry_package.rgd"],
     "new_ground": {"template": "ebps/gameplay/props/allied_m1_thompson_item.rgd", "animator": "Races\\Allies\\Soldiers\\Weapons\\M1A1_Thompson"},
     "munition": 25, "seconds": 15},
    {"id": "m2_flamethrower", "list": "allied", "page": "infantry", "name": "M2 Flamethrower", "items": ["slot_item/allies_m2_flamethrower_item.rgd"],
     "packages": ["upgrade/allies/items/allies_m2_flamethrower.rgd"],
     "new_ground": {"animator": "Races\\Allies\\Soldiers\\Weapons\\Flamethrower"},
     "munition": 50, "seconds": 20},
    {"id": "sharpshooter_rifle", "list": "allied", "page": "infantry", "name": "Sharpshooter Rifle", "items": ["slot_item/commonwealth_sharpshooter_rifle.rgd"],
     "packages": ["upgrade/allies_cw/items/commonwealth_sgt_recon_team.rgd"],
     "new_ground": {"animator": "Races\\Commonwealth\\Soldiers\\Weapons\\Lee_Enfield_Mk1"},
     "munition": 35, "seconds": 15},
    {"id": "rifle_grenade", "list": "allied", "page": "infantry", "name": "Rifle Grenade Launcher", "items": ["slot_item/commonwealth_rifle_grenade.rgd"],
     "packages": ["upgrade/allies_cw/items/commonwealth_sgt_rifle_grenade.rgd"],
     "new_ground": {"animator": "Races\\Commonwealth\\Soldiers\\Weapons\\Lee_Enfield_Mk1"},
     "munition": 40, "seconds": 20},
    {"id": "panzerschreck", "list": "axis", "armies": ["axis"], "page": "anti_tank", "name": "Panzerschreck", "items": ["slot_item/axis_panzerschreck.rgd"],
     "packages": ["upgrade/axis/items/axis_squad_item_panzerschreck.rgd"],
     "ground": "ebps/gameplay/props/axis_panzerschreck_item.rgd", "munition": 75, "seconds": 25},
    {"id": "panzerschreck_pe", "list": "axis", "armies": ["axis_panzer_elite"], "page": "anti_tank", "name": "Panzerschreck",
     "items": ["slot_item/panzer_elite_panzerschreck.rgd", "slot_item/panzer_elite_panzerschreck_dropped.rgd"],
     "packages": ["upgrade/axis_pe/items/panzer_elite_squad_anti_tank_package.rgd"],
     "ground": "ebps/gameplay/props/axis_pe_panzerschreck_item_dropped.rgd", "munition": 75, "seconds": 25},
    {"id": "mg42", "list": "axis", "page": "infantry", "name": "MG42", "items": ["slot_item/axis_mg42.rgd"],
     "packages": ["upgrade/axis/items/axis_squad_item_mg42.rgd"],
     "ground": "ebps/gameplay/props/axis_mg42_item.rgd", "munition": 75, "seconds": 25},
    {"id": "mg42_hmg", "list": "axis", "page": "infantry", "name": "MG42 Heavy Machine Gun", "items": ["slot_item/axis_mg42_hmg_item.rgd"],
     "packages": ["upgrade/axis/items/axis_squad_item_mg42_hmg.rgd"],
     "ground": "ebps/gameplay/props/axis_mg42_hmg_item.rgd", "munition": 200, "seconds": 45,
     "icon": "abilities\\hedgefire_weapon_mg42_hmg", "master": "design/hedgefire/squad-weapons/hedgefire_drop_mg42.png"},
    {"id": "mp40", "list": "axis", "page": "infantry", "name": "MP40", "items": ["slot_item/axis_mp40_smg.rgd"],
     "packages": ["upgrade/axis/items/axis_squad_item_volksgrenadier_smg.rgd"],
     "new_ground": {"animator": "Races\\Axis\\Soldiers\\Weapons\\MP40"},
     "munition": 10, "seconds": 10},
    {"id": "mp44", "list": "axis", "page": "infantry", "name": "MP44", "items": ["slot_item/axis_mp44.rgd", "slot_item/panzer_elite_mp44.rgd"],
     "packages": ["upgrade/axis/items/axis_squad_item_mp44.rgd", "upgrade/axis_pe/items/panzer_elite_squad_mp44_package.rgd"],
     "ground": "ebps/gameplay/props/axis_mp44_item.rgd", "munition": 40, "seconds": 20},
    {"id": "g43", "list": "axis", "page": "infantry", "name": "G43", "items": ["slot_item/panzer_elite_g43.rgd"],
     "packages": ["upgrade/axis_pe/items/panzer_elite_squad_g43_package.rgd"],
     "new_ground": {"animator": "Races\\Axis\\Soldiers\\Weapons\\G43 Sniper Rifle"},
     "munition": 25, "seconds": 15},
    {"id": "fg42", "list": "axis", "page": "infantry", "name": "FG42", "items": ["slot_item/panzer_elite_falschirmjager_fg42.rgd"],
     "packages": ["upgrade/axis_pe/items/panzer_elite_falschirmjager_fg42_package.rgd"],
     "new_ground": {"animator": "Gameplay\\Props\\Axis_MP44"},
     "munition": 20, "seconds": 15},
    {"id": "flammenwerfer", "list": "axis", "page": "infantry", "name": "Flammenwerfer 42", "items": ["slot_item/axis_flammenwerfer_42_item.rgd"],
     "packages": ["upgrade/axis/items/axis_flammenwerfer42_flamethrower.rgd"],
     "new_ground": {"animator": "Races\\Axis\\Soldiers\\Weapons\\Flamethrower"},
     "munition": 50, "seconds": 20}
  ],
  "scar": {
    "template": "scripts/templates/weapon-production.scar",
    "module": "Data/scar/hedgefire_weapon_production.scar",
    "interval": 0.25,
    "anchor": "exit",
    "anchor_note": "exit: the weapon lies where the stand-in appeared; front: at the building's position plus its facing times its radius and front_margin. Settled by probe_weapon_production.",
    "front_margin": 3,
    "rings": [{"radius": 2, "slots": 8}, {"radius": 4, "slots": 12}]
  }
}
```

- [ ] **Step 2: The string range.** In `scripts/lib/localization.js`, add to `RANGES` after
  `'squad-weapons'`: `'weapon-production': [19020500, 19020599],`.
- [ ] **Step 3: The import.** In `config/scarutil.json`, append `"import(\"hedgefire_weapon_production.scar\")"`
  to `imports`.
- [ ] **Step 4: The veterancy scope.** In `config/veterancy.json`, add to `scope`:
  `"except": "/hedgefire_weapons/"` and to its `rule` text `", except weapon production's stand-ins
  (their hedgefire_weapons folder)"`. In `scripts/lib/veterancy.js`, make `inScopePath` start with:

```js
  if (config.scope.except && relative.includes(config.scope.except)) return false;
```

- [ ] **Step 5: The veterancy build is unchanged.** Run: `node scripts/build-veterancy.js --check`.
  Expected: `"ok": true` (no squad path contains the folder yet).

### Task 4: The layer

**Files:**
- Create: `scripts/lib/weapon-production.js`

- [ ] **Step 1: Write the layer.**

```js
'use strict';
// Weapon production: the shop layer. Design: docs/weapon-production.md; settings:
// config/weapon-production.json.
//
// `apply(relative, data)` changes one file in place and returns what it did, or null for a file the
// feature does not touch:
// - a shop building (`shops[].buildings`): its two page toggles go into free `ability_ext.abilities`
//   slots and its stand-ins into `spawner_ext.squad_table`, in new `squad_NN` entries past the stock
//   ten where needed (Blitzkrieg's Krieg Barracks lists nineteen);
// - a button the shop offers itself (`shops[].own`): two requirements, each page mark absent, reason
//   display, hide it while a page is open (Blitzkrieg pattern 2, as its building submenu gates squads).
// Every build that writes one of these files applies it before encoding: build-veterancy.js,
// build-squad-weapons.js, build-base-reinforcement.js, build-garrison-repair.js and
// build-elite-mortar.js to theirs, build-weapon-production.js to the rest; its `--check` verifies
// every one in the mod source.
const assert = require('node:assert/strict');
const path = require('node:path');
const lib = require('./rgd-edit');
const {hash} = require(path.join(lib.kit, 'tools/rgd-suite/bundled/rgd-tools/dist/hash'));

const config = lib.readConfig('weapon-production.json');
const PAGES = ['anti_tank', 'infantry'];
const ENTITY_UPGRADE = 'requirements\\required_entity_upgrade.lua';
const REQUIRED_NONE = 'requirements\\required_none.lua';
const toRef = relative => relative.replace(/\.rgd$/, '.lua').replaceAll('/', '\\');
const toRelative = ref => ref.replaceAll('\\', '/').replace(/\.lua$/, '.rgd');
const tables = table => (table?.entries ?? []).filter(entry => entry.value?.entries);
const slotNumber = name => Number(/_(\d+)$/.exec(name ?? '')?.[1]);

const markRelative = page => `upgrade/hedgefire_weapons_page_${page}.rgd`;
const toggleRelative = (list, page, cell) => `abilities/hedgefire_weapons_page_${page}_${list}_${cell}.rgd`;
const standinSquad = (army, id) => `sbps/races/${army}/${config.standin.folder}/hedgefire_weapon_${id}.rgd`;
const standinEntity = (army, id) => `ebps/races/${army}/${config.standin.folder}/hedgefire_weapon_${id}.rgd`;
const groundRelative = weapon => weapon.ground ?? `ebps/gameplay/props/hedgefire_${weapon.id}_item.rgd`;
const MARK_REFS = new Set(PAGES.map(page => toRef(markRelative(page))));
const TOGGLE = /^abilities\\hedgefire_weapons_page_[a-z_]+_\d+\.lua$/;
const STANDIN = new RegExp(`\\\\${config.standin.folder}\\\\hedgefire_weapon_[a-z0-9_]+\\.lua$`);

const shopOf = relative => config.shops.find(shop => shop.buildings.includes(relative)) ?? null;
const ownerOf = relative => config.shops.find(shop => shop.own.includes(relative)) ?? null;
// Every file the layer touches: shop buildings and own buttons.
const layerFiles = () => [...new Set(config.shops.flatMap(shop => [...shop.buildings, ...shop.own]))].sort();

// The weapons a shop sells, page by page in the settings' order, each with the cell it asks for.
function weaponsOf(shop) {
  const sold = config.weapons.filter(w => w.list === shop.list && (!w.armies || w.armies.includes(shop.army)));
  return PAGES.flatMap(page => sold.filter(w => w.page === page).map((weapon, i) => ({...weapon, cell: i + 1})));
}

function entityUpgrade(relative, present, reason) {
  const node = lib.instance(ENTITY_UPGRADE);
  lib.setField(node, 'upgrade_name', toRef(relative));
  lib.setField(node, 'is_present', present);
  lib.setField(node, 'reason', reason);
  return node;
}

// Put `node` in the first required_none slot of a requirement table.
function putRequirement(requirements, node, relative) {
  const free = tables(requirements).filter(e => e.value.reference === REQUIRED_NONE).sort((a, b) => slotNumber(a.name) - slotNumber(b.name))[0];
  assert(free, `${relative}: no free requirement slot`);
  lib.replaceNode(requirements, free.name, node);
}

function requirementsOf(relative, data) {
  if (relative.startsWith('sbps/')) return lib.fieldAt(data, ['squad_requirement_ext', 'requirement_table']).value;
  if (relative.startsWith('upgrade/')) return lib.fieldAt(data, ['upgrade_bag', 'requirements']).value;
  if (relative.startsWith('abilities/')) return lib.fieldAt(data, ['ability_bag', 'requirements']).value;
  throw new Error(`${relative}: no requirement table known for this kind of file`);
}

// Put a string in the first empty `<prefix>NN` entry, or in a new one after the last.
function putString(table, prefix, value, relative) {
  const named = table.entries.filter(entry => entry.name?.startsWith(prefix) && slotNumber(entry.name));
  const free = named.filter(entry => entry.value === '').sort((a, b) => slotNumber(a.name) - slotNumber(b.name))[0];
  if (free) { free.value = value; return free.name; }
  assert(named.length, `${relative}: no ${prefix} entry to follow`);
  const name = `${prefix}${String(Math.max(...named.map(entry => slotNumber(entry.name))) + 1).padStart(2, '0')}`;
  table.entries.push({name, hash: hash(name), type: named[0].type, value});
  return name;
}

// The building's ability table. A building without one (the US Supply Yard) first gets the stock
// ability extension, as Blitzkrieg gave the US Motor Pool one for its submenu toggle.
function abilityTable(data) {
  if (!data.entries.some(entry => entry.name === 'ability_ext')) {
    data.entries.push({name: 'ability_ext', hash: hash('ability_ext'), type: 100, value: lib.instance('ebpextensions\\ability_ext.lua')});
  }
  return lib.fieldAt(data, ['ability_ext', 'abilities']).value;
}

function applyShop(relative, data) {
  const shop = shopOf(relative);
  const abilities = abilityTable(data);
  const toggles = PAGES.map(page => putString(abilities, 'ability_', toRef(toggleRelative(shop.list, page, shop.cells[page])), relative));
  const squads = lib.fieldAt(data, ['spawner_ext', 'squad_table']).value;
  const standins = weaponsOf(shop).map(weapon => putString(squads, 'squad_', toRef(standinSquad(shop.army, weapon.id)), relative));
  return {relative, kind: 'shop', toggles, standins};
}

function applyGate(relative, data) {
  const requirements = requirementsOf(relative, data);
  for (const page of PAGES) putRequirement(requirements, entityUpgrade(markRelative(page), false, 'display'), relative);
  return {relative, kind: 'own button'};
}

function apply(relative, data) {
  if (shopOf(relative)) return applyShop(relative, data);
  if (ownerOf(relative)) return applyGate(relative, data);
  return null;
}

// The data without this layer: its strings emptied, its requirements back to required_none.
function strip(data) {
  const copy = structuredClone(data);
  const walk = table => {
    for (const entry of table.entries ?? []) {
      if (typeof entry.value === 'string' && (TOGGLE.test(entry.value) || STANDIN.test(entry.value))) entry.value = '';
      if (entry.value?.entries) {
        if (entry.value.reference === ENTITY_UPGRADE && MARK_REFS.has(entry.value.entries.find(e => e.name === 'upgrade_name')?.value)) {
          entry.value = lib.instance(REQUIRED_NONE);
        } else walk(entry.value);
      }
    }
  };
  walk(copy);
  return copy;
}

module.exports = {config, PAGES, toRef, toRelative, markRelative, toggleRelative, standinSquad, standinEntity, groundRelative,
  shopOf, ownerOf, layerFiles, weaponsOf, entityUpgrade, putRequirement, requirementsOf, apply, strip};
```

- [ ] **Step 2: Check the table extension and the strip.** Run:

```powershell
node -e "const lib=require('./scripts/lib/rgd-edit');const l=require('./scripts/lib/weapon-production');const r='ebps/races/allies/buildings/quarter_master.rgd';const o=lib.readVanilla(r);const d=structuredClone(lib.parse(o).gameData);console.log(JSON.stringify(l.apply(r,d)));const back=lib.parse(lib.rebuild(o,d)).gameData;const t=lib.fieldAt(back,['spawner_ext','squad_table']).value.entries.filter(e=>/^squad_/.test(e.name)).map(e=>e.name+'='+e.value.split('\\').pop());console.log(t.join(' '));const again=l.strip(back);l.apply(r,again);console.log(JSON.stringify(lib.canonical(again))===JSON.stringify(lib.canonical(back)))"
```

  Expected: twelve stand-ins in `squad_01` to `squad_12` after a round trip through the writer, and
  `true` (strip then apply gives the same file).

### Task 5: The build and the SCAR rule

**Files:**
- Create: `scripts/templates/weapon-production.scar`, `scripts/build-weapon-production.js`

- [ ] **Step 1: The rule template.** Create `scripts/templates/weapon-production.scar` (LF line endings):

```lua
----------------------------------------------------------------------------------------------------
-- Weapon production: the delivery rule (docs/weapon-production.md).
--
-- Generated by scripts/build-weapon-production.js from scripts/templates/weapon-production.scar and
-- config/weapon-production.json. Edit the template, not the copy in the mod's Data\scar folder.
-- Imported by the mod's copy of the stock scarutil.scar (scripts/lib/scarutil.js), so it runs in
-- every mission, skirmish and multiplayer game, in step on every peer.
--
-- A shop building makes each weapon as a stand-in squad. Every pass, each stand-in is taken out of
-- the game with Squad_Destroy (no death; measured by probe_weapon_production) and its weapon's ground
-- entity is placed on the next slot of a ring at the stand-in's spot, the building's exit, at fixed
-- offsets with no random numbers, so every peer places alike. The ground entity belongs to the
-- world, so any squad can pick it up. `made` counts the weapons placed (read by the tests).
-- An error stops this rule only and is reported in the SCAR log (Hedgefire_WeaponProduction_Tick).
----------------------------------------------------------------------------------------------------

Hedgefire_WeaponProduction = {
--@DATA@--
}
Hedgefire_WeaponProduction.next = {}
Hedgefire_WeaponProduction.made = 0

-- The weapon that `squad` stands in for, among `army`'s weapons, or nil.
function Hedgefire_WeaponProduction_Weapon(army, squad)
	local blueprint = Squad_GetBlueprint(squad)
	for i = 1, table.getn(army.weapons) do
		if army.weapons[i].squad == blueprint then return army.weapons[i] end
	end
	return nil
end

-- The player's shop building nearest to `position` within 40 m, or nil.
function Hedgefire_WeaponProduction_Shop(player, army, position)
	local found = EGroup_CreateIfNotFound("hedgefire_weapon_production_near")
	EGroup_Clear(found)
	World_GetEntitiesNearPoint(player, found, position, 40, OT_Player)
	local best, bestDistance = nil, nil
	EGroup_ForEach(found, function(gid, idx, entity)
		local blueprint = Entity_GetBlueprint(entity)
		for s = 1, table.getn(army.shops) do
			if army.shops[s] == blueprint then
				local distance = World_DistancePointToPoint(Entity_GetPosition(entity), position)
				if bestDistance == nil or distance < bestDistance then best, bestDistance = entity, distance end
			end
		end
	end)
	return best
end

-- Where a building's weapons lie: the stand-in's spot, or in front of the building (anchor "front").
function Hedgefire_WeaponProduction_Anchor(shop, squad)
	local data = Hedgefire_WeaponProduction
	if data.anchor == "front" and shop ~= nil then
		local position = Entity_GetPosition(shop)
		local heading = Entity_GetHeading(shop)
		local reach = Entity_GetRadius(shop) + data.front_margin
		return World_Pos(position.x + heading.x * reach, position.y, position.z + heading.z * reach)
	end
	return Squad_GetPosition(squad)
end

function Hedgefire_WeaponProduction_Deliver(player, army, squad, weapon)
	local data = Hedgefire_WeaponProduction
	local shop = Hedgefire_WeaponProduction_Shop(player, army, Squad_GetPosition(squad))
	local anchor = Hedgefire_WeaponProduction_Anchor(shop, squad)
	local key = 0
	if shop ~= nil then key = Entity_GetGameID(shop) end
	local slot = data.next[key] or 1
	data.next[key] = math.mod(slot, table.getn(data.offsets)) + 1
	local offset = data.offsets[slot]
	local group = EGroup_CreateIfNotFound("hedgefire_weapon_production_ground")
	EGroup_Clear(group)
	Util_CreateEntities(nil, group, weapon.ground, World_Pos(anchor.x + offset[1], anchor.y, anchor.z + offset[2]), 1)
	Squad_Destroy(squad)
	data.made = data.made + 1
end

function Hedgefire_WeaponProduction_Step()
	local data = Hedgefire_WeaponProduction
	for p = 1, World_GetPlayerCount() do
		local player = World_GetPlayerAt(p)
		local army = data.armies[Player_GetRaceName(player)]
		if army ~= nil then
			local found = {}
			SGroup_ForEach(Player_GetSquads(player), function(gid, idx, squad)
				local weapon = Hedgefire_WeaponProduction_Weapon(army, squad)
				if weapon ~= nil then table.insert(found, {squad = squad, weapon = weapon}) end
			end)
			for i = 1, table.getn(found) do
				Hedgefire_WeaponProduction_Deliver(player, army, found[i].squad, found[i].weapon)
			end
		end
	end
end

-- A SCAR error in a rule pauses every script of the game, so an error here is reported in the
-- SCAR log once and stops this rule only.
function Hedgefire_WeaponProduction_Tick()
	local ok, problem = pcall(Hedgefire_WeaponProduction_Step)
	if not ok then
		print("Hedgefire weapon production: the SCAR rule stopped after an error: " .. tostring(problem))
		Rule_Remove(Hedgefire_WeaponProduction_Tick)
	end
end

function Hedgefire_WeaponProduction_Init()
	if not Rule_Exists(Hedgefire_WeaponProduction_Tick) then
		Rule_AddInterval(Hedgefire_WeaponProduction_Tick, Hedgefire_WeaponProduction.interval)
	end
end

Scar_AddInit(Hedgefire_WeaponProduction_Init)
```

- [ ] **Step 2: The build.** Create `scripts/build-weapon-production.js`:

```js
'use strict';
// Weapon production (docs/weapon-production.md): four shop buildings make hand-held infantry weapons
// like units, on two submenu pages; a SCAR rule turns each finished stand-in into its weapon on the
// ground in front of the building. Settings: config/weapon-production.json; the layer:
// scripts/lib/weapon-production.js. In-game tests: tests/runtime/cases/weapon_production_*.scar.
//
//   node scripts/build-weapon-production.js --write   build marks, toggles, stand-ins, grounds, shops, own buttons, strings, SCAR
//   node scripts/build-weapon-production.js --check   verify the mod source matches the plan
//
// Writes:
// - the two page marks (copies of upgrade/ability_lock_out) and the page toggles, one per side,
//   page and cell (garrison repair's structure toggle fields on abilities/repair_ability);
// - per shop army and weapon, a stand-in squad and entity: invisible, silent, no population, the
//   weapon's price and time, shown on its page in its cell;
// - the new ground versions (a stock ground weapon with another model, pick-up item and name);
// - every shop building and own button that no other build writes, each the stock file with the
//   layer (the others carry it from their own builds; --check verifies all);
// - the `weapon-production` strings, Data/scar/hedgefire_weapon_production.scar from
//   scripts/templates/weapon-production.scar, the mod's scarutil.scar, and
//   reports/weapon-production-verification.json (with --write).
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const lib = require('./lib/rgd-edit');
const localization = require('./lib/localization');
const scarutil = require('./lib/scarutil');
const squadWeapons = require('./lib/squad-weapons');
const veterancy = require('./lib/veterancy');
const layer = require('./lib/weapon-production');

const args = process.argv.slice(2);
assert(args.length === 1 && ['--write', '--check'].includes(args[0]), 'Use --write or --check');
const write = args[0] === '--write';
const {config, PAGES, toRef, toRelative} = layer;
const get = (table, name) => table?.entries?.find(entry => entry.name === name)?.value;
const tables = table => (table?.entries ?? []).filter(entry => entry.value?.entries);
const strings = table => (table?.entries ?? []).filter(e => e.name !== '$REF' && typeof e.value === 'string');
const vanillaData = relative => lib.parse(lib.readVanilla(relative)).gameData;
const sourceOrVanilla = relative => fs.existsSync(path.join(lib.source, relative)) ? lib.parse(lib.readSource(relative)).gameData : vanillaData(relative);
const luaPath = relative => relative.replace(/\.rgd$/, '.lua');
const round5 = value => Math.round(value / 5) * 5;
const NO_ABILITY_ACTION = 'action\\ability_action\\no_action.lua';
const UPGRADE_ADD = 'action\\ability_action\\upgrade_add.lua';
const UPGRADE_REMOVE = 'action\\ability_action\\upgrade_remove.lua';
const REQUIRED_NONE = 'requirements\\required_none.lua';
const SLOT_ITEM_ADD = 'action\\upgrade_action\\slot_item_add.lua';
const SLOT_ITEM_REPLACE = 'action\\upgrade_action\\slot_item_replace.lua';
const firstId = localization.firstId('weapon-production');

// --- Strings: name and help per weapon, then name and help per page -----------------------------
const texts = [
  ...config.weapons.flatMap(w => [w.name, `Makes one ${w.name}. It is placed on the ground in front of the building, where any infantry squad with room can pick it up.`]),
  ...PAGES.flatMap(page => [config.pages[page].name, config.pages[page].help]),
];
const weaponString = (weapon, field) => firstId + config.weapons.findIndex(w => w.id === weapon.id) * 2 + field;
const pageString = (page, field) => firstId + config.weapons.length * 2 + PAGES.indexOf(page) * 2 + field;

// --- The price and time rules ---------------------------------------------------------------------
for (const weapon of config.weapons) {
  const perWeapon = weapon.packages.map(pkg => {
    const bag = lib.field(vanillaData(pkg), 'upgrade_bag').value;
    const gives = tables(lib.field(bag, 'actions').value).map(e => e.value).filter(node =>
      (node.reference === SLOT_ITEM_ADD && weapon.items.includes(toRelative(get(node, 'slot_item') ?? ''))) ||
      (node.reference === SLOT_ITEM_REPLACE && weapon.items.includes(toRelative(get(node, 'new_slot_item') ?? '')))).length;
    assert(gives > 0, `${pkg}: gives no ${weapon.id}`);
    const cost = lib.fieldAt(bag, ['time_cost', 'cost']).value;
    return {manpower: get(cost, 'manpower') / gives, munition: get(cost, 'munition') / gives};
  });
  assert.equal(weapon.manpower ?? 0, round5(Math.max(...perWeapon.map(p => p.manpower))), `${weapon.id}: manpower breaks the price rule`);
  assert.equal(weapon.munition, round5(Math.max(...perWeapon.map(p => p.munition))), `${weapon.id}: munitions break the price rule`);
  assert.equal(weapon.seconds, Math.min(45, round5(10 + weapon.munition / 5)), `${weapon.id}: time breaks the time rule`);
}

// --- Icons: the package's own icon, or the exported one ---------------------------------------------
const iconOf = weapon => weapon.icon ?? get(get(lib.field(vanillaData(weapon.packages[0]), 'upgrade_bag').value, 'ui_info'), 'icon_name');
for (const weapon of config.weapons) assert(iconOf(weapon), `${weapon.id}: no icon`);
const litIcon = (list, page) => `abilities\\hedgefire_weapons_page_${list}_${page}_on`;

// --- Marks and toggles ---------------------------------------------------------------------------
const markFiles = PAGES.map(page => ({relative: layer.markRelative(page), candidate: lib.readVanilla(config.mark_template)}));
function clearActions(bag) {
  const list = lib.field(bag, 'action_list').value;
  for (const group of tables(list)) for (const action of tables(group.value)) lib.replaceNode(group.value, action.name, lib.instance(NO_ABILITY_ACTION));
  return list;
}
function onlyRequirements(requirements, nodes, relative) {
  for (const slot of tables(requirements)) lib.replaceNode(requirements, slot.name, lib.instance(REQUIRED_NONE));
  for (const node of nodes) layer.putRequirement(requirements, node, relative);
}
const toggleFiles = [];
for (const shop of config.shops) {
  for (const page of PAGES) {
    const relative = layer.toggleRelative(shop.list, page, shop.cells[page]);
    if (toggleFiles.some(file => file.relative === relative)) continue;
    const original = lib.readVanilla(config.toggle_template);
    const data = structuredClone(lib.parse(original).gameData);
    const bag = lib.field(data, 'ability_bag').value;
    for (const [name, value] of Object.entries({
      activation: 'toggle', enable_in_hold: true, casters_can_evacuate: false, garrison_target: false,
      squad_caster: 'one_entity', target: 'tp_any', range: 0, range_ignore: true, chase_target: false,
      is_default_action: false, disable_combat: false, duration_time: -1, ui_usage_txt: 0,
      validate_actions: false, has_speech_code: false, recharge_time: 0,
      toggled_recharge_time_on: 1, toggled_recharge_time_off: 1, ui_group: 'command_panel',
      ui_group_position: shop.cells[page], ui_alternate_icon: config.page_icons[shop.list][page],
    })) lib.setField(bag, name, value);
    const cost = lib.field(bag, 'cost').value;
    for (const entry of cost.entries.filter(e => e.name !== '$REF')) lib.setField(cost, entry.name, 0);
    const other = PAGES.find(p => p !== page);
    onlyRequirements(lib.field(bag, 'requirements').value, [layer.entityUpgrade(layer.markRelative(other), false, 'display')], relative);
    const list = clearActions(bag);
    lib.setField(lib.replaceNode(lib.field(list, 'start_self_actions').value, 'action_01', lib.instance(UPGRADE_ADD)), 'upgrade', toRef(layer.markRelative(page)));
    lib.setField(lib.replaceNode(lib.field(list, 'end_self_actions').value, 'action_01', lib.instance(UPGRADE_REMOVE)), 'upgrade', toRef(layer.markRelative(page)));
    const ui = lib.field(bag, 'ui_info').value;
    lib.setField(ui, 'icon_name', litIcon(shop.list, page));
    lib.setField(ui, 'hotkey_name', '');
    lib.setField(ui, 'screen_name', pageString(page, 0));
    lib.setField(ui, 'help_text', pageString(page, 1));
    lib.setField(ui, 'extra_text', 0);
    toggleFiles.push({relative, candidate: lib.rebuild(original, data)});
  }
}
for (const shop of config.shops) {
  const cells = layer.weaponsOf(shop).map(weapon => weapon.cell);
  for (const page of PAGES) assert(!cells.includes(shop.cells[page]) && shop.cells[page] !== 12, `${shop.army}: the ${page} button's cell ${shop.cells[page]} is taken`);
}

// --- Grounds ---------------------------------------------------------------------------------------
const pickupOf = data => {
  const action = lib.fieldAt(data, ['slotitem_ext', 'on_pickup_actions', 'action_01']).value;
  assert.equal(action.reference, SLOT_ITEM_ADD, 'A ground weapon gives its item with its first pick-up action');
  return toRelative(get(action, 'slot_item'));
};
const groundFiles = [];
for (const weapon of config.weapons.filter(w => w.new_ground)) {
  const template = weapon.new_ground.template ?? config.ground_template;
  const original = lib.readVanilla(template);
  const data = structuredClone(lib.parse(original).gameData);
  lib.setField(lib.field(data, 'entity_blueprint_ext').value, 'animator', weapon.new_ground.animator);
  lib.setField(lib.fieldAt(data, ['slotitem_ext', 'on_pickup_actions', 'action_01']).value, 'slot_item', toRef(weapon.items[0]));
  lib.setField(lib.field(data, 'ui_ext').value, 'screen_name', weaponString(weapon, 0));
  groundFiles.push({relative: layer.groundRelative(weapon), weapon: weapon.id, candidate: lib.rebuild(original, data), data});
}
const groundData = weapon => groundFiles.find(file => file.weapon === weapon.id)?.data ?? vanillaData(layer.groundRelative(weapon));
for (const weapon of config.weapons) {
  const item = pickupOf(groundData(weapon));
  assert(weapon.items.includes(item), `${weapon.id}: its ground gives ${item}`);
  // Every weapon a shop sells takes one item slot (docs/squad-weapons.md, "Capacity").
  const size = get(lib.field(sourceOrVanilla(item), 'slot_item_bag').value, 'slot_size');
  assert.equal(size, squadWeapons.config.capacity.weapon_slot_size, `${item}: slot size ${size}; build-squad-weapons.js must give it one slot`);
}

// --- Stand-ins -------------------------------------------------------------------------------------
const standinFiles = [];
for (const shop of config.shops) {
  const template = config.standin.templates[shop.army];
  for (const weapon of layer.weaponsOf(shop)) {
    const entityRelative = layer.standinEntity(shop.army, weapon.id);
    const entityOriginal = lib.readVanilla(template.entity);
    const entity = structuredClone(lib.parse(entityOriginal).gameData);
    lib.setField(lib.field(entity, 'entity_blueprint_ext').value, 'is_visible_in_game', false);
    const ui = lib.field(entity, 'ui_ext').value;
    for (const [name, value] of Object.entries({speech_directory: '', minimap_enable: false, sloppy_selectable: false,
      obb_selectable: false, screen_name: weaponString(weapon, 0)})) lib.setField(ui, name, value);
    lib.setField(lib.field(entity, 'population_ext').value, 'personnel_pop', 0);
    const timeCost = lib.fieldAt(entity, ['cost_ext', 'time_cost']).value;
    lib.setField(timeCost, 'time_seconds', weapon.seconds);
    const cost = lib.field(timeCost, 'cost').value;
    for (const entry of cost.entries.filter(e => e.name !== '$REF')) lib.setField(cost, entry.name, 0);
    lib.setField(cost, 'manpower', weapon.manpower ?? 0);
    lib.setField(cost, 'munition', weapon.munition);
    lib.setField(lib.fieldAt(entity, ['sight_ext', 'sight_package']).value, 'outer_radius', 0);
    for (const entry of strings(lib.fieldAt(entity, ['ability_ext', 'abilities']).value)) entry.value = '';
    standinFiles.push({relative: entityRelative, candidate: lib.rebuild(entityOriginal, entity)});

    const squadRelative = layer.standinSquad(shop.army, weapon.id);
    const squadOriginal = lib.readVanilla(template.squad);
    const squad = structuredClone(lib.parse(squadOriginal).gameData);
    for (const row of tables(lib.fieldAt(squad, ['squad_loadout_ext', 'unit_list']).value)) {
      const type = lib.field(row.value, 'type').value;
      if (row.name !== 'unit_01') { assert.equal(get(type, 'type'), '', `${template.squad}: ${row.name} must be empty`); continue; }
      lib.setField(type, 'type', toRef(entityRelative));
      lib.setField(row.value, 'num', 1);
      lib.setField(row.value, 'max', 1);
    }
    const squadUi = lib.field(squad, 'squad_ui_ext').value;
    for (const [name, value] of Object.entries({icon_name: iconOf(weapon), screen_name: weaponString(weapon, 0), help_text: weaponString(weapon, 1),
      extra_text: 0, hotkey_name: '', ui_group_position: weapon.cell, has_speech_code: false})) lib.setField(squadUi, name, value);
    const nodes = [layer.entityUpgrade(layer.markRelative(weapon.page), true, 'display')];
    if (shop.weapon_requirement) nodes.push(layer.entityUpgrade(shop.weapon_requirement, true, 'usage'));
    onlyRequirements(lib.fieldAt(squad, ['squad_requirement_ext', 'requirement_table']).value, nodes, squadRelative);
    for (const route of [['squad_ability_ext', 'abilities'], ['squad_upgrade_ext', 'upgrades']]) {
      for (const entry of strings(get(get(squad, route[0]), route[1]))) entry.value = '';
    }
    const slots = lib.field(squad, 'squad_item_slot_ext').value;
    lib.setField(slots, 'can_pick_up', false);
    lib.setField(slots, 'num_slots', 0);
    assert(!squadWeapons.inScope(squad) && !veterancy.inScopePath(squadRelative), `${squadRelative}: a squad layer would take it`);
    standinFiles.push({relative: squadRelative, candidate: lib.rebuild(squadOriginal, squad)});
  }
}

// --- Shop buildings and own buttons ------------------------------------------------------------------
// The buttons a shop offers itself, from its file without this layer: its squads, its command-panel
// upgrades and its abilities with a cell. The settings list them; this keeps the list true.
function ownButtons(building) {
  const data = layer.strip(sourceOrVanilla(building));
  const refs = table => strings(table).filter(e => e.value.endsWith('.lua')).map(e => toRelative(e.value));
  const squads = refs(get(get(data, 'spawner_ext'), 'squad_table'));
  const upgrades = refs(get(get(data, 'upgrade_ext'), 'standard_upgrades')).filter(u => get(get(sourceOrVanilla(u), 'upgrade_bag'), 'ui_group') === 'command_panel');
  const abilities = refs(get(get(data, 'ability_ext'), 'abilities')).filter(a => {
    const bag = get(sourceOrVanilla(a), 'ability_bag');
    return get(bag, 'ui_group_position') > 0 && get(bag, 'activation') !== 'always_on';
  });
  return [...squads, ...upgrades, ...abilities].sort();
}
for (const shop of config.shops) for (const building of shop.buildings) {
  assert.deepEqual(ownButtons(building), [...shop.own].sort(), `${building}: its own buttons differ from the settings`);
}
const reportPath = path.join(lib.kit, 'reports/weapon-production-verification.json');
const previousReport = fs.existsSync(reportPath) ? JSON.parse(fs.readFileSync(reportPath, 'utf8')) : null;
const previousFiles = new Map((previousReport?.files ?? []).map(item => [item.file, item.sha256]));
// A layer file is this build's when the mod source holds no file for it, the stock bytes, or this
// build's earlier output; any other file belongs to the build that wrote it, which applies the layer.
function writtenHere(relative) {
  if (!fs.existsSync(path.join(lib.vanilla, relative))) return false;
  const filename = path.join(lib.source, relative);
  if (!fs.existsSync(filename)) return true;
  const current = fs.readFileSync(filename);
  return current.equals(lib.readVanilla(relative)) || previousFiles.get(relative) === lib.sha(current);
}
const layerFiles = layer.layerFiles();
const shopFiles = layerFiles.filter(writtenHere).map(relative => {
  const original = lib.readVanilla(relative);
  const data = structuredClone(lib.parse(original).gameData);
  if (relative.startsWith('sbps/')) assert(!squadWeapons.inScope(data) && !veterancy.plan(relative, data), `${relative}: a squad layer applies, so its build must write it`);
  layer.apply(relative, data);
  return {relative, candidate: lib.rebuild(original, data)};
});

// --- SCAR ------------------------------------------------------------------------------------------
const offsets = config.scar.rings.flatMap(({radius, slots}) => Array.from({length: slots}, (_, step) =>
  [Math.cos(2 * Math.PI * step / slots), Math.sin(2 * Math.PI * step / slots)].map(value => Number((value * radius).toFixed(4)))));
const pickupRelative = weapon => pickupOf(groundData(weapon));
const scarData = [
  `\tinterval = ${config.scar.interval},`,
  `\tanchor = "${config.scar.anchor}",`,
  `\tfront_margin = ${config.scar.front_margin},`,
  `\toffsets = {${offsets.map(([x, z]) => `{${x}, ${z}}`).join(', ')}},`,
  '\tmarks = {',
  ...PAGES.map(page => `\t\t${page} = BP_GetUpgradeBlueprint("${luaPath(layer.markRelative(page))}"),`),
  '\t},',
  '\t-- Per army (Player_GetRaceName): its shop buildings, page toggles and weapons.',
  '\tarmies = {',
  ...config.shops.map(shop => [
    `\t\t${shop.army} = {`,
    `\t\t\tshops = {${shop.buildings.map(b => `BP_GetEntityBlueprint("${luaPath(b)}")`).join(', ')}},`,
    `\t\t\ttoggles = {${PAGES.map(page => `${page} = BP_GetAbilityBlueprint("${luaPath(layer.toggleRelative(shop.list, page, shop.cells[page]))}")`).join(', ')}},`,
    '\t\t\tweapons = {',
    ...layer.weaponsOf(shop).map(w => `\t\t\t\t{id = "${w.id}", page = "${w.page}", cell = ${w.cell}, manpower = ${w.manpower ?? 0}, munition = ${w.munition}, seconds = ${w.seconds}, ` +
      `squad = BP_GetSquadBlueprint("${luaPath(layer.standinSquad(shop.army, w.id))}"), ground = BP_GetEntityBlueprint("${luaPath(layer.groundRelative(w))}"), ` +
      `item = BP_GetSlotItemBlueprint("${luaPath(pickupRelative(w))}")},`),
    '\t\t\t},',
    '\t\t},',
  ].join('\n')),
  '\t},',
].join('\n') + '\n';
const DATA_MARK = '--@DATA@--\n';
const scarTemplate = fs.readFileSync(path.join(lib.kit, config.scar.template), 'latin1');
assert.equal(scarTemplate.split(DATA_MARK).length, 2, `${config.scar.template}: one ${DATA_MARK.trim()} line`);
assert(!scarTemplate.includes('\r'), `${config.scar.template}: LF line endings`);
const importLine = `import("${path.basename(config.scar.module)}")`;
assert(scarutil.imports(importLine), `config/scarutil.json lacks ${importLine}`);
const dataFiles = [{relative: config.scar.module, text: scarTemplate.replace(DATA_MARK, scarData)}, {relative: scarutil.path, text: scarutil.build()}];
const dataPath = relative => path.join(lib.kit, 'workspace/Hedgefire', relative);

// --- Write or verify ---------------------------------------------------------------------------------
const files = [...markFiles, ...toggleFiles, ...groundFiles, ...standinFiles, ...shopFiles];
const otherReports = ['garrison-repair-verification.json', 'base-reinforcement-verification.json', 'squad-weapons-verification.json']
  .map(file => path.join(lib.kit, 'reports', file)).filter(file => fs.existsSync(file)).map(file => JSON.parse(fs.readFileSync(file, 'utf8')));
const knownData = new Set([...otherReports.flatMap(r => r.data_files ?? []), ...(previousReport?.data_files ?? [])].map(item => `${item.file}|${item.sha256}`));
if (write) {
  for (const file of files) {
    const filename = path.join(lib.source, file.relative);
    const earlier = fs.existsSync(filename) && lib.sha(fs.readFileSync(filename)) === previousFiles.get(file.relative) ? [fs.readFileSync(filename)] : [];
    lib.writeSource(file.relative, file.candidate, earlier);
  }
  const planned = new Set(files.map(file => file.relative));
  for (const [relative, sha] of previousFiles) {
    const filename = path.join(lib.source, relative);
    if (planned.has(relative) || !fs.existsSync(filename) || lib.sha(fs.readFileSync(filename)) !== sha) continue;
    fs.unlinkSync(filename);
  }
  localization.writeFeatureStrings('weapon-production', texts, previousReport?.strings ? [previousReport.strings] : []);
  for (const {relative, text} of dataFiles) {
    const filename = dataPath(relative);
    if (fs.existsSync(filename)) {
      const current = fs.readFileSync(filename);
      assert(current.toString('latin1') === text || knownData.has(`${relative}|${lib.sha(current)}`), `Review independently modified ${relative}`);
    }
    fs.mkdirSync(path.dirname(filename), {recursive: true});
    fs.writeFileSync(filename, text, 'latin1');
  }
}

const failures = [];
const verify = (ok, message) => { if (!ok) failures.push(message); };
for (const file of files) {
  const filename = path.join(lib.source, file.relative);
  verify(fs.existsSync(filename) && fs.readFileSync(filename).equals(file.candidate), `Source differs from the plan: ${file.relative}`);
}
// Every layer file in the mod source carries the layer, whoever wrote it.
for (const relative of layerFiles) {
  const filename = path.join(lib.source, relative);
  if (!fs.existsSync(filename)) { failures.push(`${relative}: not in the mod source`); continue; }
  const current = lib.parse(fs.readFileSync(filename)).gameData;
  const again = layer.strip(current);
  layer.apply(relative, again);
  verify(JSON.stringify(lib.canonical(again)) === JSON.stringify(lib.canonical(current)), `${relative} lacks the weapon production layer: rebuild the feature that writes it`);
}
try { localization.checkFeatureStrings('weapon-production', texts); } catch (error) { failures.push(error.message); }
for (const {relative, text} of dataFiles) {
  verify(fs.existsSync(dataPath(relative)) && fs.readFileSync(dataPath(relative), 'latin1') === text, `${relative} differs from the plan`);
}
for (const shop of config.shops) for (const page of PAGES) {
  for (const icon of [config.page_icons[shop.list][page], litIcon(shop.list, page)]) {
    const own = path.join(lib.kit, 'workspace/Hedgefire/Data/art/ui/ingame', `${icon.replaceAll('\\', '/')}.rgt`);
    verify(icon.startsWith('upgrades\\') || fs.existsSync(own), `${icon}: run scripts/export-weapon-icons.py`);
  }
}
for (const weapon of config.weapons.filter(w => w.master)) {
  verify(fs.existsSync(path.join(lib.kit, 'workspace/Hedgefire/Data/art/ui/ingame', `${weapon.icon.replaceAll('\\', '/')}.rgt`)), `${weapon.icon}: run scripts/export-weapon-icons.py`);
}

if (write && !failures.length) {
  const report = {
    ok: true, design: 'docs/weapon-production.md', base: 'Original Tales of Valor 2.602',
    shops: config.shops.map(shop => ({army: shop.army, buildings: shop.buildings, cells: shop.cells,
      weapons: layer.weaponsOf(shop).map(w => `${w.page} ${w.cell}: ${w.id}`),
      written_here: shop.buildings.filter(b => shopFiles.some(file => file.relative === b))})),
    weapons: config.weapons.map(w => ({id: w.id, manpower: w.manpower ?? 0, munition: w.munition, seconds: w.seconds,
      ground: layer.groundRelative(w), gives: pickupRelative(w), icon: iconOf(w)})),
    own_buttons: layerFiles.filter(relative => layer.ownerOf(relative)).map(relative => ({file: relative,
      written_by: shopFiles.some(file => file.relative === relative) ? 'build-weapon-production.js' : 'another build (it applies scripts/lib/weapon-production.js)'})),
    scar: {module: config.scar.module, import: importLine, interval: config.scar.interval, anchor: config.scar.anchor},
    files: files.map(({relative, candidate}) => ({file: relative, sha256: lib.sha(candidate)})),
    data_files: dataFiles.map(({relative, text}) => ({file: relative, sha256: lib.sha(Buffer.from(text, 'latin1'))})),
    strings: localization.featureEntries('weapon-production'),
    runtime_tests: ['python scripts/run-runtime-test.py weapon_production_pages --race <race>',
      'python scripts/run-runtime-test.py weapon_production_make --race <race> --timeout 1500'],
  };
  fs.writeFileSync(reportPath, JSON.stringify(report, null, 2) + '\n');
}
if (failures.length) {
  console.error(failures.map(failure => `FAIL ${failure}`).join('\n'));
  process.exit(1);
}
console.log(JSON.stringify({ok: true, mode: write ? 'source written' : 'source verified', marks: markFiles.length,
  toggles: toggleFiles.length, grounds: groundFiles.length, standins: standinFiles.length / 2,
  layer_files: {total: layerFiles.length, written_here: shopFiles.map(file => file.relative)}, data_files: dataFiles.length}, null, 2));
```

- [ ] **Step 3: Dry run.** Run: `node scripts/build-weapon-production.js --check`.
  Expected: it reaches the verification and FAILs with `Source differs from the plan` (nothing
  written yet) and the icon lines; an assertion before that (a missing field, a price, a
  stock own-button list) is fixed first. A field that the toggle template lacks is removed from
  the toggle's field list and recorded as a ruling.

### Task 6: The other builds apply the layer

**Files:**
- Modify: `scripts/build-veterancy.js`, `scripts/build-squad-weapons.js`,
  `scripts/build-base-reinforcement.js`, `scripts/build-garrison-repair.js`, `scripts/build-elite-mortar.js`

Each takes `const weaponProduction = require('./lib/weapon-production');` beside its other layer
requires, and applies it to every file it writes, right after its other layers:

- [ ] **Step 1: Veterancy.** In the squad loop, after `squadWeapons.apply(relative, data);` add
  `weaponProduction.apply(relative, data);` with the comment `// The weapon production layer
  (scripts/lib/weapon-production.js; build-weapon-production.js --check verifies it).` For each
  purchase, between `const relative = ...;` and `purchaseFiles.push(...)` add
  `weaponProduction.apply(relative, data);`. In the `building` function, before its `return` add
  `weaponProduction.apply(relative, data);`.
- [ ] **Step 2: Squad weapons.** In `squadEntries`, after `const entry = layer.apply(relative, data);`
  add `weaponProduction.apply(relative, data);`.
- [ ] **Step 3: Base reinforcement.** In `hqFiles`, after `const slot = layer.applyHq(relative, data);`
  add `weaponProduction.apply(relative, data);`. In `upgradeFiles`, before the `return`, add
  `weaponProduction.apply(spec.upgrade, data);`.
- [ ] **Step 4: Garrison repair.** After `squadWeapons.apply(relative, squad);` add
  `weaponProduction.apply(relative, squad);`; after `baseReinforcement.applyHq(relative, data);` add
  `weaponProduction.apply(relative, data);` (both change nothing today: no file garrison repair
  writes is a shop or own button; they keep it so if that changes).
- [ ] **Step 5: Elite mortar.** After `squadWeapons.apply(files.squad, squad.data);` add
  `weaponProduction.apply(files.squad, squad.data);` (a mortar section is neither; it changes nothing).

### Task 7: The icons

**Files:**
- Create: `scripts/export-weapon-icons.py`

- [ ] **Step 1: Write the export.**

```python
"""Export weapon production's icons (docs/weapon-production.md, "Buttons and strings").

- The lit page buttons: each side's stock package icon (config `page_icons`) with red, green and blue
  multiplied by `icons.lit_gain`, the gain of the stock lit build-menu buttons over their plain ones;
  the stock icon is its own RGT template.
- The four weapon icons the stock game lacks: the squad weapons Drop masters (config `master`) fitted
  into `icons.subject_box` without the badge, on the stock drop icon's template (as
  scripts/export-drop-icons.py, without its badge).
Stock textures come from the game's WW2Art.sga; copies land in reference/ui-originals as the other
exports keep them.

    tools\\art-venv\\Scripts\\python.exe scripts\\export-weapon-icons.py            export and verify
    tools\\art-venv\\Scripts\\python.exe scripts\\export-weapon-icons.py --check    verify only
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import runpy
import sys
import zlib

from PIL import Image

from rgt_icons import encode, fitted, reader

KIT = Path(__file__).resolve().parents[1]
GAME = KIT.parent
CONFIG = KIT / 'config/weapon-production.json'
STOCK = KIT / 'reference/ui-originals/WW2Art/art/ui/ingame'
TARGET = KIT / 'workspace/Hedgefire/Data/art/ui/ingame'
REPORT = KIT / 'reports/weapon-production-icons.json'


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def stock_texture(icon: str) -> Path:
    """The stock RGT of `icon` (for example upgrades\\icon_package_anti_tank), copied from WW2Art.sga once."""
    relative = icon.replace('\\', '/') + '.rgt'
    path = STOCK / relative
    if path.is_file():
        return path
    sga = runpy.run_path(str(KIT / 'scripts/inspect-ui-assets.py'))['Sga'](GAME / 'WW2/Archives/WW2Art.sga')
    wanted = f'art/ui/ingame/{relative}'.lower()
    for entry in sga.entries:
        if entry['path'].lower().replace('\\', '/') == wanted:
            with sga.path.open('rb') as stream:
                stream.seek(sga.offset + entry['offset'])
                data = stream.read(entry['compressed'])
            if entry['compressed'] != entry['size']:
                data = zlib.decompress(data)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
            return path
    raise SystemExit(f'{icon}: not in WW2Art.sga')


def lit(image: Image.Image, gain: list[float]) -> Image.Image:
    red, green, blue, alpha = image.convert('RGBA').split()
    channels = [channel.point(lambda value, g=g: min(255, round(value * g))) for channel, g in zip((red, green, blue), gain)]
    return Image.merge('RGBA', (*channels, alpha))


def build(config: dict) -> list[dict]:
    icons = config['icons']
    built = []
    for side, pages in config['page_icons'].items():
        for page, icon in pages.items():
            template = stock_texture(icon)
            encoded, expected = encode(lit(reader['decode'](template), icons['lit_gain']), template)
            built.append({'name': f'page {side} {page}', 'source': template, 'target': TARGET / f'abilities/hedgefire_weapons_page_{side}_{page}_on.rgt',
                          'encoded': encoded, 'expected': expected})
    template = stock_texture(icons['weapon_template'])
    for weapon in [w for w in config['weapons'] if w.get('master')]:
        master = KIT / weapon['master']
        encoded, expected = encode(fitted(Image.open(master), icons['subject_box']), template)
        built.append({'name': f"weapon {weapon['id']}", 'source': master, 'target': TARGET / f"{weapon['icon'].replace(chr(92), '/')}.rgt",
                      'encoded': encoded, 'expected': expected})
    return built


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--check', action='store_true', help='verify only')
    args = parser.parse_args(argv)
    built = build(json.loads(CONFIG.read_text(encoding='utf-8')))
    failures = []
    for item in built:
        target = item['target']
        if not args.check:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(item['encoded'])
        if not target.is_file() or target.read_bytes() != item['encoded']:
            failures.append(f"{target.relative_to(KIT)} differs from the export")
            continue
        if reader['decode'](target).convert('RGBA').tobytes() != item['expected'].tobytes():
            failures.append(f"{target.relative_to(KIT)} does not decode to the exported pixels")
    report = {'ok': not failures, 'design': 'docs/weapon-production.md', 'settings': 'config/weapon-production.json (page_icons, icons, weapons[].master)',
              'icons': [{'name': item['name'], 'source': item['source'].relative_to(KIT).as_posix(), 'source_sha256': sha(item['source'].read_bytes()),
                         'texture': item['target'].relative_to(KIT).as_posix(), 'texture_sha256': sha(item['encoded'])} for item in built],
              'failures': failures}
    if not args.check:
        REPORT.write_text(json.dumps(report, indent=1) + '\n', encoding='utf-8')
    print(json.dumps({'ok': report['ok'], 'icons': len(built), 'failures': failures}, indent=1))
    return 0 if not failures else 1


if __name__ == '__main__':
    sys.exit(main())
```

- [ ] **Step 2: Export.** Run: `tools\art-venv\Scripts\python.exe scripts\export-weapon-icons.py`.
  Expected: `"ok": true`, 8 icons. Render the eight with `scripts/preview-rgt.py` into the scratchpad
  and look at them: the lit buttons brighter and warmer than the plain ones, the weapon icons whole
  and centred. Fix before going on.

### Task 8: Build, deploy and measure

**Files:** the mod source written by the builds; `reports/*`; probe runs.

- [ ] **Step 1: Build in order.**

```powershell
node scripts/build-veterancy.js --write
node scripts/build-garrison-repair.js --write
node scripts/build-elite-mortar.js --write
node scripts/build-base-reinforcement.js --write
node scripts/build-squad-weapons.js --write
node scripts/build-weapon-production.js --write
node scripts/build-veterancy.js --check
node scripts/build-garrison-repair.js --check
node scripts/build-elite-mortar.js --check
node scripts/build-base-reinforcement.js --check
node scripts/build-squad-weapons.js --check
node scripts/build-weapon-production.js --check
node scripts/verify-toolchain.js
```

  Expected: every build `"ok": true`; the weapon production build lists as written here the Supply
  Yard, the Logistik Kompanie and the own buttons that no other build writes; `verify-toolchain`
  rebuilds every stock file byte for byte.
- [ ] **Step 2: Deploy.** Run: `python scripts/manage.py deploy` then `python scripts/manage.py check`.
  Expected: check ok.
- [ ] **Step 3: Probe, four armies.** With the game closed, run for each of `allies`,
  `allies_commonwealth`, `axis`, `axis_panzer_elite`:
  `python scripts/run-runtime-test.py probe_weapon_production --race <race> --timeout 900`.
  Read every run's info lines and screenshots (`reports/runtime/<run>/screens/`, cropped and
  enlarged on the command panel).
- [ ] **Step 4: Rule on the measurements.** Each with a ruling recorded in the spec's "Calls made
  here":
  1. **Order call.** If the first candidate is not the one that queued, change `TZ_BuildSquad` in
     `tests/runtime/harness.scar` to the one that did. If only `CMD_InstantBuildSquad` worked, the
     making case orders instantly and checks the time with the stand-in's `cost_ext` time only (the
     owner's manual test then covers the real queue); record it.
  2. **Anchor.** If the stand-in appeared with a cosine to the building's facing below 0.5 on any
     shop, or more than 25 m from its centre, set `scar.anchor` to `"front"`.
  3. **Removal.** If `GE_SquadKilled` fired after `Squad_Destroy`, replace `Squad_Destroy(squad)` in
     the template with `Squad_DeSpawn(squad)` then `Squad_Destroy(squad)` and probe one army again.
  4. **Cells.** If a capture shows a page button or weapon missing, or two buttons sharing a cell,
     move the colliding page button to a free cell in `shops[].cells` (never 2, 3, 5, 6 or 12 on a
     building that shows a fixed control there).
  5. **Models.** A new ground version that lies upright, floats or sinks takes the nearest stock
     prop: `"animator": "Gameplay\\Props\\Axis_MP44"` for sub-machine guns and rifles,
     `"Gameplay\\Props\\Allied_BAR"` for the flamethrowers; the Thompson falls back to the stock
     `allied_m1_thompson_item` (its `ground` set to it, `new_ground` removed).
  6. **Population.** The stand-in entity's `population_ext.personnel_pop` is already 0. If the
     population still rose while the stand-in existed, list the template squad's population fields
     (`node scripts/inspect-attrib.js <template squad> --match pop`), set the one that counts to 0 in
     the stand-in build, and probe again.
  Rebuild (`node scripts/build-weapon-production.js --write`, the build that owns a changed file
  first), deploy, `manage.py check`.
- [ ] **Step 5: Commit.**

```powershell
python scripts/check-identity.py --tracked --git
git add -- config/weapon-production.json config/scarutil.json config/veterancy.json scripts/lib/weapon-production.js scripts/lib/localization.js scripts/lib/veterancy.js scripts/build-weapon-production.js scripts/templates/weapon-production.scar scripts/export-weapon-icons.py scripts/build-veterancy.js scripts/build-squad-weapons.js scripts/build-base-reinforcement.js scripts/build-garrison-repair.js scripts/build-elite-mortar.js tests/runtime/harness.scar
git add -- workspace/Hedgefire reports/weapon-production-verification.json reports/weapon-production-icons.json reports/veterancy-build.json reports/squad-weapons-verification.json reports/base-reinforcement-verification.json reports/garrison-repair-verification.json reports/deployment.json docs/weapon-production.md
git status --short
git commit -m "feat: weapon production at the shop buildings (built, probed)"
```

  `git status --short` must list no `xvidff.*` file as staged; `workspace/Hedgefire` holds only this
  build's outputs and the other builds' rewritten files.

### Task 9: The cases, four armies

- [ ] **Step 1: Pages.** For each army: `python scripts/run-runtime-test.py weapon_production_pages --race <race>`.
  Expected: PASS. Read the captures: in main mode the building's own buttons and the two page
  buttons; on a page its weapons in cells 1 to N with their icons, its own button lit and nothing
  else of the building; the British packed truck's page.
- [ ] **Step 2: Making.** For each army:
  `python scripts/run-runtime-test.py weapon_production_make --race <race> --timeout 1500`.
  Expected: PASS: every weapon's price and time, ground; five apart; cancel; rally point; one per man;
  the enemy's pick-up.
- [ ] **Step 3: Fix and repeat.** A failure is reproduced by its case first, fixed at its cause,
  rebuilt, redeployed, and the case run again until it passes; record each fix in the spec's
  "Verified" section with the failing and the passing run ids.
- [ ] **Step 4: Commit** the fixes with their files and the runs' record.

### Task 10: The AI, the start-up check, the regressions

- [ ] **Step 1: AI.** `python scripts/run-runtime-test.py ai_weapon_production --timeout 1200`.
  Expected: PASS (`no AI made a weapon`); the minutes' lines say whether any AI built a shop. If an
  AI made a weapon, record it and rule (for example: AI ratings of the stand-ins, or gating the
  stand-ins on the human player through the AI's own build tables).
- [ ] **Step 2: Start-up.** `python scripts/run-runtime-test.py --boots 20`. Expected: 20 clean
  starts.
- [ ] **Step 3: Regressions.** Run and expect PASS:
  `veterancy_five_ranks --race axis` (the Kampfkraft purchases still sell, with the gate),
  `base_reinforcement_hq --race allies_commonwealth --timeout 500` (the British truck),
  `squad_weapons_capacity --race allies --timeout 900` and `squad_weapons_drop --race axis`.

### Task 11: Documentation and the final checks

**Files:**
- Modify: `docs/weapon-production.md`, `docs/changes.md`, `README.md`, `docs/blitzkrieg-architecture.md`,
  `docs/runtime-testing.md`

- [ ] **Step 1: The spec.** Status: built and verified in Skirmish (date, plan); a "Verified" section
  with every run id (probe, pages, make for four armies, AI, boots, regressions) and the screenshots
  read; the measured facts in "What exists" or a new "Measured" table; the rulings in "Calls made
  here"; a "Manual test scene" section with the four `--play weapon_production` commands.
- [ ] **Step 2: Changes.** Add a line to `docs/changes.md`: "Four buildings make infantry weapons
  like units on two submenu pages and put them on the ground in front of themselves: the Supply
  Yard, the British HQ truck, the Kampfkraft Centre, the Logistik Kompanie | 2026-12-02 | next |
  [weapon-production.md](weapon-production.md)".
- [ ] **Step 3: README.** A paragraph after the squad weapons one: what the shops do, the link.
- [ ] **Step 4: Blitzkrieg architecture.** An audit row for weapon production (patterns 1, 2 and 3;
  the building submenu; SCAR for delivery); the measured facts as rows of "Measured in game" (the
  order call, `Squad_Destroy`, where a building puts a squad, more than ten squads in a building's
  table, a hidden button freeing its cell).
- [ ] **Step 5: Runtime testing.** The engine facts the cases rely on (`TZ_BuildSquad`'s call,
  `TZ_FindOwnEntity`, `Command_Entity(..., CMD_CancelProduction)`, `CMD_RallyPoint`).
- [ ] **Step 6: Final checks.** Run every build's `--check` in the build order,
  `node scripts/verify-toolchain.js`, `tools\art-venv\Scripts\python.exe scripts\export-weapon-icons.py --check`,
  `python scripts/manage.py check`. Expected: all ok.
- [ ] **Step 7: Commit.**

```powershell
python scripts/check-identity.py --tracked --git
git add -- docs/weapon-production.md docs/changes.md README.md docs/blitzkrieg-architecture.md docs/runtime-testing.md docs/plans/2026-12-02-weapon-production.md
git commit -m "docs: weapon production verified in Skirmish"
```

## Self-review notes

- Spec coverage: shops and lists (Task 3 settings, Task 5 stand-ins); pages and hiding (Tasks 4, 5,
  6); prices and times with their rules asserted (Task 5); making like units and delivery (Tasks 5,
  8); new ground versions (Tasks 3, 5, 8); icons (Task 7); measurements (Task 8); verification
  (Tasks 9, 10); manual scene (Task 2); documentation (Task 11).
- Names used across tasks: `markRelative`, `toggleRelative`, `standinSquad`, `standinEntity`,
  `groundRelative`, `weaponsOf`, `layerFiles`, `apply`, `strip` (layer); `Hedgefire_WeaponProduction`
  with `armies[race].shops / toggles / weapons`, `marks`, `made`, `interval` (rule, read by every
  case); `TZ_BuildSquad`, `TZ_FindOwnEntity` (harness).
- Unknowns are measured, not guessed: the order call, the stand-in's spot, removal without a death,
  the cells, the models, the population (Task 8, Step 4).
