# Squad weapons implementation plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use `running-a-plan` to implement this plan. Run every
> task to the end in one go; the Execution protocol below is the complete list of stops. Steps use
> checkbox (`- [ ]`) syntax for tracking. Do NOT use superpowers:executing-plans or
> superpowers:subagent-driven-development — both are banned (global rules §9, §10).

**Goal:** every infantry squad of the four armies holds one special weapon per man of its full
squad, buys its weapon packages again until full, and drops a chosen weapon type on the ground with
one button per type, as approved by the user on 2026-12-01.

**Spec:** [`../squad-weapons.md`](../squad-weapons.md) (approved, corrected by measurement and the
user's capacity decision the same day). The spec wins over this plan; its "How the stock game holds
weapons" table holds every engine fact this plan relies on.

**Architecture:** attribute data does the capacity and the purchases: `scripts/build-squad-weapons.js`
gives every weapon item one slot and every tool none, lifts the package caps, keeps the British
one-of-three choices with requirements, adds three companion upgrades, and writes the Drop
abilities, their order marks and hidden removal abilities; the squad layer
`scripts/lib/squad-weapons.js` (item slots = full strength, the Drop buttons, the companions) is
applied by every build that writes a squad. One SCAR rule (`scripts/templates/squad-weapons.scar`)
turns an order mark into a removal and ground weapons. Ten Codex icons, exported to RGT by
`scripts/export-drop-icons.py`.

**Tech stack:** Node.js with the bundled RGD Suite (`scripts/lib/rgd-edit.js`), SCAR (Lua 5.0), the
runtime harness (`docs/runtime-testing.md`), Python 3.14 with Pillow in `tools/art-venv`, the
`codex-imagegen` skill.

## Execution protocol

Run every task and every step to the end without stopping. Do not report between tasks and do not ask
whether to continue. None: no step needs a person, and no gated action is planned (no push, no
release, no merge; `_Modding` commits go on `main` by the user's decision of 2026-11-07). Run the
whole plan, then report.

Everything else is a ruling: decide it with the spec as the authority, record it in the spec's
"Calls made here" or in the final report as `Ruling: <what> — <why> — <what it costs if wrong>`, keep
going.

## Global constraints

- Base: stock Tales of Valor 2.602; every original file stays untouched (`manage.py check`).
- English in every file; the user is answered in Persian.
- Never touch the concurrent Codex session's `xvidff.*` files; stage files by name, never `git add -A`.
- Before each commit: `python scripts/check-identity.py --tracked --git` exits 0.
- Every gameplay behaviour passes an in-game case before it is reported (`docs/runtime-testing.md`):
  report the case, the army, the checks and the run id. Never start the game while the user's own
  game runs.
- A SCAR rule never raises: its body runs under `pcall`, an error is printed and stops that rule only.
- `docs/changes.md` gets its line in the commit that builds the change.
- Squad files are written only by builds that apply every squad layer: veterancy first, then squad
  weapons. Item and package files belong to `build-squad-weapons.js` alone (no other build writes
  `slot_item/` stock files or `upgrade/*/items/`).
- Decisions to keep: full strength includes veterancy's extra soldier; a partly fitting package is
  sold and gives what fits (engine); tools take no slot, one minesweeper per squad; no button for
  weapons without a ground entity; US Riflemen keep the player-wide packages; the AI is unchanged.

## File structure

| File | Responsibility |
| --- | --- |
| `config/squad-weapons.json` | Capacity rule, tools, companions, one-of groups, drop types, cells, templates, icons, SCAR |
| `scripts/lib/squad-weapons.js` | The squad layer (`inScope`, `fullStrength`, `cellsFor`, `apply`, `strip`) and the file names |
| `scripts/build-squad-weapons.js` | `--write` / `--check`: items, packages, companions, marks, abilities, squads no other build writes, strings, SCAR, report |
| `scripts/templates/squad-weapons.scar` | The drop rule |
| `config/scarutil.json`, `scripts/lib/localization.js` | The rule's import; the `squad-weapons` string range 19020400-19020499 |
| `scripts/build-veterancy.js`, `scripts/build-garrison-repair.js`, `scripts/build-elite-mortar.js` | Apply the squad layer to the squads they write |
| `scripts/rgt_icons.py`, `scripts/export-upgrade-icons.py` | `fitted()` and `badge_layer()` move into the shared module |
| `scripts/export-drop-icons.py`, `design/hedgefire/squad-weapons/` | Codex masters to the ten 64 x 64 Drop icons |
| `tests/runtime/cases/squad_weapons_drop.scar` | Every type's Drop, spares, an enemy picking up, a held squad |
| `tests/runtime/cases/squad_weapons_capacity.scar` | Pick-up and purchases to full strength, companions, one role, one of three, engineers |
| `tests/runtime/cases/ui_squad_weapons.scar` | Captures of the cards |
| `tests/runtime/cases/ai_squad_weapons.scar` | An AI-against-AI skirmish, recorded |

---

### Task 1: Record the research

**Files:**
- Commit: `docs/squad-weapons.md`, this plan, `tests/runtime/cases/probe_weapon_slots.scar`,
  `probe_squad_weapons_engine.scar`, `probe_squad_weapons_queue.scar`, `probe_squad_weapons_fit.scar`,
  `probe_squad_weapons_remove.scar`, `reports/ui-asset-index.json` (the extracted weapon icons)
- Modify: `docs/blitzkrieg-architecture.md` ("Measured in game"), `docs/runtime-testing.md`
  ("Arguments measured in game")

- [x] **Step 1: Add the measured facts to the architecture table**, as rows pointing to the spec:

```markdown
| Weapons belong to the squad: pick-up and purchase are limited by the item slots only (`num_slots` against each item's `slot_size`); spare weapons beyond the men alive stay with the squad, through deaths too, and the men who join take them; `Squad_GiveSlotItem` alone gives only to a soldier without an item; a tool (minesweeper) takes no man. A package whose item does not fit is refused and its button leaves the panel; one that partly fits is sold and gives what fits | the probes in [`squad-weapons.md`](squad-weapons.md#how-the-stock-game-holds-weapons-measured) |
| `upgrade_action/slot_item_remove` in a squad ability's own start actions, run with `Cmd_Ability` (the ability need not be owned), removes one item of its kind at once; with `fire_and_forget` false the item returns when the ability ends, with `true` it is gone for good; inside a `requirement_action` it runs one tick later. `ability_action/upgrade_add` of a marker upgrade shows to `Squad_HasUpgrade`, `Squad_RemoveUpgrade` takes it away | `probe_squad_weapons_remove` (runs `20261201T123613Z`, `20261201T123903Z`) |
| `GE_AbilityExecuted` registered on a squad (`Rule_AddSquadEvent`) fires for a targeted ability run with `Cmd_Ability` (grenade), not for a timed one without a target (medical kit, the stock drop ability); `Squad_IsDoingAbility` reports the running timed ability | `probe_squad_weapons_engine`, `probe_squad_weapons_queue` (runs `20261201T121330Z`, `20261201T121917Z`) |
```

- [x] **Step 2: Add to "Arguments measured in game"** in `docs/runtime-testing.md`, after the
  sentence on `Cmd_InstantReinforceUnit`:

```markdown
  Measured on 2026-12-01 (`probe_squad_weapons_*`): `Squad_GetGameID(squad)` returns a number;
  `SGroup_ContainsSquad` takes a squad id as its second argument and refuses a squad;
  `Squad_GetSlotItemAt(squad, i)` returns numbers that are not equal to `BP_GetSlotItemBlueprint`
  values, so count a kind with `Squad_GetNumSlotItem(squad, item)`; `Squad_RemoveUpgrade(squad,
  upgrade)` removes a squad upgrade; `SCMD_SlotItemRemove` empties a squad within the
  `Command_Squad` call.
```

- [x] **Step 3: Identity check.** Run: `python scripts/check-identity.py --tracked --git`. Expected: exit 0.
- [x] **Step 4: Commit**

```powershell
git add docs/squad-weapons.md docs/plans/2026-12-01-squad-weapons.md docs/blitzkrieg-architecture.md docs/runtime-testing.md reports/ui-asset-index.json tests/runtime/cases/probe_weapon_slots.scar tests/runtime/cases/probe_squad_weapons_engine.scar tests/runtime/cases/probe_squad_weapons_queue.scar tests/runtime/cases/probe_squad_weapons_fit.scar tests/runtime/cases/probe_squad_weapons_remove.scar
git commit -m "docs: squad weapons design, plan and the probes behind it"
```

### Task 2: The in-game cases, written first

**Files:**
- Create: `tests/runtime/cases/squad_weapons_drop.scar`, `tests/runtime/cases/squad_weapons_capacity.scar`

The cases name the squads' cells and full strengths from the spec's rules; Task 3's report must
agree (Task 3, Step 8). Line squads: US Riflemen (cells 9 and 12, full strength 7), Grenadiers
(7 and 12, 5), Panzer Grenadiers (9 and 7, 5), Tommies (9 and 12, 5).

- [x] **Step 1: Write `tests/runtime/cases/squad_weapons_drop.scar`**

```lua
-- Case: the Drop buttons (docs/squad-weapons.md, "Verification"). Run once per tester race:
--   python scripts/run-runtime-test.py squad_weapons_drop --race allies|axis|axis_panzer_elite|allies_commonwealth
-- For each drop type, the race's line squad first loses men (none holds an item yet, so nothing can
-- fall to the ground with them), then picks up three of the type and one weapon of the other role
-- lying beside it (pick-up is limited by the slots only, so it holds spares); its Drop button runs
-- (Cmd_Ability, as a click). Checks: the type is gone, the other weapon stays, three ground weapons
-- of the type lie within 6 m, the order mark is gone. The first type's three are then picked up by
-- an enemy squad. Last, a squad inside a house presses Drop and keeps its weapon.
if TZ_CASE_LOADED or not TZ_HARNESS_LOADED then return end
TZ_CASE_LOADED = true
TZ_WATCHDOG_SECONDS = 900

local me = Game_GetLocalPlayer()
local race = Player_GetRaceName(me)
local LINE = {
	allies = {squad = "sbps/races/allies/soldiers/rifleman_squad.lua", anti_tank = 9, machine_gun = 12, die = 3},
	axis = {squad = "sbps/races/axis/soldiers/grenadier_squad.lua", anti_tank = 7, machine_gun = 12, die = 2},
	axis_panzer_elite = {squad = "sbps/races/axis_panzer_elite/soldiers/panzer_grenadier_squad.lua", anti_tank = 9, machine_gun = 7, die = 2},
	allies_commonwealth = {squad = "sbps/races/allies_commonwealth/soldiers/tommy_squad.lua", anti_tank = 9, machine_gun = 12, die = 2},
}
-- id, role, first slot item, its ground entity (docs/squad-weapons.md, "Weapon types").
local TYPES = {
	{"bazooka", "anti_tank", "allies_m9bazooka", "allied_m9bazooka_item"},
	{"recoilless_rifle", "anti_tank", "allies_m18_recoilless_rifle", "allied_m18_recoilless_rifle_item"},
	{"panzerschreck", "anti_tank", "axis_panzerschreck", "axis_panzerschreck_item"},
	{"piat", "anti_tank", "commonwealth_piat", "commonwealth_piat_item"},
	{"boys_rifle", "anti_tank", "commonwealth_boys_at_rifle", "allied_boys_at_rifle_item"},
	{"bar", "machine_gun", "allies_m1918_bar", "allied_m1918_bar_item"},
	{"m1919", "machine_gun", "allies_m1919_lmg_item", "allied_m1919_lmg_item"},
	{"cal50", "machine_gun", "allies_50cal_hmg_squad_item", "allied_50cal_hmg_squad_item"},
	{"mg42", "machine_gun", "axis_mg42", "axis_mg42_item"},
	{"bren", "machine_gun", "commonwealth_bren_mark_2", "commonwealth_bren_item"},
}
local line = LINE[race]
local BAR = BP_GetSlotItemBlueprint("slot_item/allies_m1918_bar.lua")
local BAR_GROUND = BP_GetEntityBlueprint("ebps/gameplay/props/allied_m1918_bar_item.lua")
local BAZOOKA = BP_GetSlotItemBlueprint("slot_item/allies_m9bazooka.lua")
local BAZOOKA_GROUND = BP_GetEntityBlueprint("ebps/gameplay/props/allied_m9bazooka_item.lua")
local HOUSE = "ebps/environment/art_ambient/buildings/holland/buildings/plaster_2x1_01/plaster_2x1_01.lua"
local steps = {}
local enemy = nil
local enemyGround = EGroup_Create("tz_swd_enemy_ground")

local function squadOf(sg) if SGroup_CountSpawned(sg) == 0 then return nil end return SGroup_GetSpawnedSquadAt(sg, 1) end
local function dropOf(id, role) return BP_GetAbilityBlueprint("abilities/hedgefire_drop_" .. id .. "_" .. line[role] .. ".lua") end
local function markOf(id) return BP_GetUpgradeBlueprint("upgrade/hedgefire_drop_order_" .. id .. ".lua") end
local function groundNear(position, blueprint, into)
	local found = EGroup_CreateIfNotFound("tz_swd_scan")
	EGroup_Clear(found)
	World_GetEntitiesNearPoint(me, found, position, 6, OT_Neutral)
	local count = 0
	EGroup_ForEach(found, function(gid, idx, entity)
		if Entity_GetBlueprint(entity) == blueprint then
			count = count + 1
			if into ~= nil then EGroup_Add(into, entity) end
		end
	end)
	return count
end

TZ_Append(steps, {
	{name = "setup", run = function()
		for i = 1, World_GetPlayerCount() do
			local player = World_GetPlayerAt(i)
			if player ~= me then AI_Enable(player, false) enemy = player end
		end
		FOW_RevealAll()
		TZ_Check("line squad for " .. race, line ~= nil, race)
	end},
})

for t = 1, table.getn(TYPES) do
	local id, role, itemName, groundName = TYPES[t][1], TYPES[t][2], TYPES[t][3], TYPES[t][4]
	local ITEM = BP_GetSlotItemBlueprint("slot_item/" .. itemName .. ".lua")
	local GROUND = BP_GetEntityBlueprint("ebps/gameplay/props/" .. groundName .. ".lua")
	local OTHER, OTHER_GROUND = BAR, BAR_GROUND
	if role == "machine_gun" then OTHER, OTHER_GROUND = BAZOOKA, BAZOOKA_GROUND end
	local sg = SGroup_Create("tz_swd_" .. id)
	local lying = EGroup_Create("tz_swd_lying_" .. id)
	local spot = TZ_NearStart(30, -45 + 9 * t)
	local position = nil
	TZ_Append(steps, {
		{name = id .. ": squad", wait = 1, run = function()
			Util_CreateSquads(me, sg, BP_GetSquadBlueprint(line.squad), spot)
		end},
		{name = id .. ": men lost, weapons laid", wait = 1, run = function()
			local squad = squadOf(sg)
			for i = 1, line.die do Entity_Kill(Squad_EntityAt(squad, 0)) end
			for i = 1, 3 do Util_CreateEntities(nil, lying, GROUND, TZ_NearStart(33 + i, -45 + 9 * t), 1) end
			Util_CreateEntities(nil, lying, OTHER_GROUND, TZ_NearStart(37, -45 + 9 * t), 1)
		end},
		{name = id .. ": pick up", wait = 1, run = function()
			EGroup_ForEach(lying, function(gid, idx, entity)
				local single = EGroup_CreateIfNotFound("tz_swd_single")
				EGroup_Clear(single)
				EGroup_Add(single, entity)
				Command_SquadEntity(me, sg, SCMD_PickUpSlotItem, single, true)
			end)
		end},
		{name = id .. ": holding", poll = function()
			local squad = squadOf(sg)
			return Squad_GetNumSlotItem(squad, ITEM) == 3 and Squad_GetNumSlotItem(squad, OTHER) == 1
		end, timeout = 30},
		{name = id .. ": drop", wait = 1, run = function()
			local squad = squadOf(sg)
			TZ_Check(id .. ": holds three and the other weapon, with spares", Squad_GetNumSlotItem(squad, ITEM) == 3 and Squad_GetNumSlotItem(squad, OTHER) == 1 and Squad_Count(squad) < 4,
				Squad_Count(squad) .. " men, " .. Squad_GetNumSlotItem(squad, ITEM) .. " of the type, " .. Squad_GetNumSlotItem(squad, OTHER) .. " other")
			position = Squad_GetPosition(squad)
			Cmd_Ability(sg, dropOf(id, role))
		end},
		{name = id .. ": dropped", wait = 1.5, run = function()
			local squad = squadOf(sg)
			TZ_Check(id .. ": type gone", Squad_GetNumSlotItem(squad, ITEM) == 0, Squad_GetNumSlotItem(squad, ITEM))
			TZ_Check(id .. ": other weapon kept", Squad_GetNumSlotItem(squad, OTHER) == 1, Squad_GetNumSlotItem(squad, OTHER))
			local into = nil
			if t == 1 then into = enemyGround end
			local count = groundNear(Squad_GetPosition(squad), GROUND, into)
			TZ_Check(id .. ": three on the ground", count == 3, count)
			TZ_Check(id .. ": order mark gone", not Squad_HasUpgrade(squad, markOf(id)), tostring(Squad_HasUpgrade(squad, markOf(id))))
			TZ_Capture("drop-" .. race .. "-" .. id)
		end},
	})
	if t == 1 then
		local esg = SGroup_Create("tz_swd_enemy")
		TZ_Append(steps, {
			{name = "enemy comes", wait = 1, run = function()
				Util_CreateSquads(enemy, esg, BP_GetSquadBlueprint("sbps/races/allies/soldiers/rifleman_squad.lua"), position)
			end},
			{name = "enemy picks up", wait = 1, run = function()
				EGroup_ForEach(enemyGround, function(gid, idx, entity)
					local single = EGroup_CreateIfNotFound("tz_swd_single")
					EGroup_Clear(single)
					EGroup_Add(single, entity)
					Command_SquadEntity(enemy, esg, SCMD_PickUpSlotItem, single, true)
				end)
			end},
			{name = "enemy holds them", poll = function() return Squad_GetNumSlotItem(squadOf(esg), ITEM) == 3 end, timeout = 25},
		})
	end
	TZ_Append(steps, {
		{name = id .. ": clear", wait = 1, run = function()
			SGroup_DestroyAllSquads(sg)
			local found = EGroup_CreateIfNotFound("tz_swd_clear")
			EGroup_Clear(found)
			groundNear(position, GROUND, found)
			EGroup_DestroyAllEntities(found)
		end},
	})
end

local house = EGroup_Create("tz_swd_house")
local inside = SGroup_Create("tz_swd_inside")
TZ_Append(steps, {
	{name = "hold: house", wait = 1, run = function() Util_CreateEntities(me, house, BP_GetEntityBlueprint(HOUSE), TZ_NearStart(70, -30), 1) end},
	{name = "hold: squad", wait = 1, run = function()
		Util_CreateSquads(me, inside, BP_GetSquadBlueprint(line.squad), TZ_NearStart(58, -30))
	end},
	{name = "hold: enter", wait = 1, run = function()
		Squad_GiveSlotItem(squadOf(inside), BAZOOKA)
		Cmd_Garrison(inside, house, false, false, true)
	end},
	{name = "hold: inside", poll = function() return Squad_IsInHoldEntity(squadOf(inside)) end, timeout = 20, required = true},
	{name = "hold: drop", wait = 1, run = function() Cmd_Ability(inside, dropOf("bazooka", "anti_tank")) end},
	{name = "hold: kept", wait = 1.5, run = function()
		TZ_Check("hold: Drop does nothing inside", Squad_GetNumSlotItem(squadOf(inside), BAZOOKA) == 1, Squad_GetNumSlotItem(squadOf(inside), BAZOOKA))
	end},
})
TZ_Run(steps)
```

- [x] **Step 2: Write `tests/runtime/cases/squad_weapons_capacity.scar`**

```lua
-- Case: one special weapon per man of the full squad (docs/squad-weapons.md, "Verification").
-- Run once per tester race:
--   python scripts/run-runtime-test.py squad_weapons_capacity --race allies|axis|axis_panzer_elite|allies_commonwealth --timeout 900
-- Per race: (1) the line squad picks up weapons lying beside it, two more than its full strength;
-- (2) a squad buys its weapon package again and again until refused (Cmd_Upgrade checks the
-- requirements and the fit, as the button does); (3) the race's extra rule: US Engineers and
-- Wehrmacht Pioneers buy a minesweeper and flamethrowers (a second minesweeper is refused), Panzer
-- Grenadiers cannot buy MP44s after Panzerschrecks, Tommies cannot buy rifle grenades after Brens
-- and their sharpshooter's companion leaves their sight as one purchase left it.
if TZ_CASE_LOADED or not TZ_HARNESS_LOADED then return end
TZ_CASE_LOADED = true
TZ_WATCHDOG_SECONDS = 900

local me = Game_GetLocalPlayer()
local race = Player_GetRaceName(me)
local steps = {}
local SB = function(p) return BP_GetSquadBlueprint(p) end
local SI = function(name) return BP_GetSlotItemBlueprint("slot_item/" .. name .. ".lua") end
local UP = function(p) return BP_GetUpgradeBlueprint(p) end
local GE = function(name) return BP_GetEntityBlueprint("ebps/gameplay/props/" .. name .. ".lua") end
-- Full strengths from docs/squad-weapons.md, "Capacity" (and reports/squad-weapons-verification.json).
local RACES = {
	allies = {
		pickup = {squad = "sbps/races/allies/soldiers/rifleman_squad.lua", item = "allies_m9bazooka", ground = "allied_m9bazooka_item", full = 7},
		buy = {squad = "sbps/races/allies/soldiers/airborne_infantry.lua", package = "upgrade/allies/items/allies_paratrooper_anti_tank_package.lua", item = "allies_m18_recoilless_rifle", full = 7},
		tech = {},
	},
	axis = {
		pickup = {squad = "sbps/races/axis/soldiers/grenadier_squad.lua", item = "axis_panzerschreck", ground = "axis_panzerschreck_item", full = 5},
		buy = {squad = "sbps/races/axis/soldiers/grenadier_squad.lua", package = "upgrade/axis/items/axis_squad_item_panzerschreck.lua", item = "axis_panzerschreck", full = 5},
		tech = {"upgrade/axis/research/phase_2.lua", "upgrade/axis/research/phase_3.lua"},
	},
	axis_panzer_elite = {
		pickup = {squad = "sbps/races/axis_panzer_elite/soldiers/panzer_grenadier_squad.lua", item = "panzer_elite_panzerschreck_dropped", ground = "axis_pe_panzerschreck_item_dropped", full = 5},
		buy = {squad = "sbps/races/axis_panzer_elite/soldiers/panzer_grenadier_squad.lua", package = "upgrade/axis_pe/items/panzer_elite_squad_anti_tank_package.lua", item = "panzer_elite_panzerschreck", full = 5},
		tech = {"upgrade/axis_pe/struktur_armaments_upgrade.lua"},
	},
	allies_commonwealth = {
		pickup = {squad = "sbps/races/allies_commonwealth/soldiers/tommy_squad.lua", item = "commonwealth_piat", ground = "commonwealth_piat_item", full = 5},
		buy = {squad = "sbps/races/allies_commonwealth/soldiers/tommy_squad.lua", package = "upgrade/allies_cw/items/commonwealth_sgt_bren_package.lua", item = "commonwealth_bren_mark_2", full = 5},
		tech = {},
	},
}
local plan = RACES[race]

local function squadOf(sg) if SGroup_CountSpawned(sg) == 0 then return nil end return SGroup_GetSpawnedSquadAt(sg, 1) end
-- A step that buys `package` for `sg` until a purchase is refused (no munitions spent within 2 s),
-- waiting for each bought one to arrive. `result` gets bought and refused.
local function buyUntilRefused(name, sg, package, result, tries)
	local state = {phase = "buy", tries = 0}
	result.bought = 0
	result.refused = false
	return {name = name, timeout = 60 * tries, poll = function()
		local squad = squadOf(sg)
		local now = World_GetGameTime()
		if state.phase == "buy" then
			if state.tries >= tries then return true end
			state.munitions = Player_GetResource(me, RT_Munition)
			state.manpower = Player_GetResource(me, RT_Manpower)
			state.items = Squad_GetSlotItemCount(squad)
			Cmd_Upgrade(sg, package, 1, false)
			state.tries = state.tries + 1
			state.since = now
			state.phase = "paid"
		elseif state.phase == "paid" then
			if now - state.since < 2 then return false end
			if Player_GetResource(me, RT_Munition) >= state.munitions and Player_GetResource(me, RT_Manpower) >= state.manpower then
				result.refused = true
				return true
			end
			state.phase = "arriving"
		elseif Squad_GetSlotItemCount(squad) > state.items then
			result.bought = result.bought + 1
			state.phase = "buy"
		end
		return false
	end}
end
local function refusedOnce(name, sg, package)
	local state = {}
	return {
		{name = name .. ": order", wait = 1, run = function()
			state.munitions = Player_GetResource(me, RT_Munition)
			Cmd_Upgrade(sg, package, 1, false)
		end},
		{name = name .. ": refused", wait = 3, run = function()
			TZ_Check(name, Player_GetResource(me, RT_Munition) >= state.munitions, state.munitions .. " -> " .. Player_GetResource(me, RT_Munition))
		end},
	}
end

TZ_Append(steps, {
	{name = "setup", run = function()
		for i = 1, World_GetPlayerCount() do
			local player = World_GetPlayerAt(i)
			if player ~= me then AI_Enable(player, false) end
		end
		FOW_RevealAll()
		for i = 1, table.getn(plan.tech) do Cmd_InstantUpgrade(me, UP(plan.tech[i])) end
		Player_SetResource(me, RT_Munition, 5000)
		Player_SetResource(me, RT_Manpower, 5000)
		Player_SetResource(me, RT_Fuel, 1000)
	end},
})

-- (1) Pick-up.
local picker = SGroup_Create("tz_swc_picker")
local lying = EGroup_Create("tz_swc_lying")
TZ_Append(steps, {
	{name = "pickup: squad and weapons", wait = 1, run = function()
		Util_CreateSquads(me, picker, SB(plan.pickup.squad), TZ_NearStart(30, -20))
		for i = 1, plan.pickup.full + 2 do Util_CreateEntities(nil, lying, GE(plan.pickup.ground), TZ_NearStart(32 + math.mod(i, 4), -24 + 2 * i), 1) end
	end},
	{name = "pickup: order", wait = 2, run = function()
		EGroup_ForEach(lying, function(gid, idx, entity)
			local single = EGroup_CreateIfNotFound("tz_swc_single")
			EGroup_Clear(single)
			EGroup_Add(single, entity)
			Command_SquadEntity(me, picker, SCMD_PickUpSlotItem, single, true)
		end)
	end},
	{name = "pickup: result", wait = 30, run = function()
		local held = Squad_GetNumSlotItem(squadOf(picker), SI(plan.pickup.item))
		TZ_Check("pickup: full strength", held == plan.pickup.full, held .. " held, " .. EGroup_CountSpawned(lying) .. " left on the ground")
		TZ_Check("pickup: the rest stays on the ground", EGroup_CountSpawned(lying) == 2, EGroup_CountSpawned(lying))
	end},
})

-- (2) Purchases until the squad is full.
local buyer = SGroup_Create("tz_swc_buyer")
local bought = {}
TZ_Append(steps, {
	{name = "buy: squad", wait = 1, run = function() Util_CreateSquads(me, buyer, SB(plan.buy.squad), TZ_NearStart(30, 12)) end},
	buyUntilRefused("buy: until refused", buyer, UP(plan.buy.package), bought, 8),
	{name = "buy: result", wait = 1, run = function()
		local held = Squad_GetNumSlotItem(squadOf(buyer), SI(plan.buy.item))
		TZ_Check("buy: full strength", held == plan.buy.full, held .. " after " .. bought.bought .. " purchases")
		TZ_Check("buy: refused once full", bought.refused, tostring(bought.refused))
	end},
})

-- (3) The race's extra rule.
if race == "allies" or race == "axis" then
	local ENGINEERS = {allies = "sbps/races/allies/soldiers/engineer_infantry.lua", axis = "sbps/races/axis/soldiers/pioneer_squad.lua"}
	local SWEEPER = {allies = "upgrade/allies/items/allies_squad_item_minesweeper.lua", axis = "upgrade/axis/items/axis_squad_item_minesweeper.lua"}
	local FLAMER = {allies = "upgrade/allies/items/allies_m2_flamethrower.lua", axis = "upgrade/axis/items/axis_flammenwerfer42_flamethrower.lua"}
	local FLAMER_MORE = {allies = "upgrade/allies/items/hedgefire_allies_m2_flamethrower_more.lua", axis = FLAMER.axis}
	local FLAMER_ITEM = {allies = "allies_m2_flamethrower_item", axis = "axis_flammenwerfer_42_item"}
	local FULL = {allies = 4, axis = 4}
	local engineers = SGroup_Create("tz_swc_engineers")
	local first = {}
	local more = {}
	TZ_Append(steps, {
		{name = "engineers: squad", wait = 1, run = function() Util_CreateSquads(me, engineers, SB(ENGINEERS[race]), TZ_NearStart(30, 36)) end},
		buyUntilRefused("engineers: minesweeper", engineers, UP(SWEEPER[race]), first, 1),
		buyUntilRefused("engineers: first flamethrower", engineers, UP(FLAMER[race]), first, 1),
		buyUntilRefused("engineers: more flamethrowers", engineers, UP(FLAMER_MORE[race]), more, 6),
		{name = "engineers: result", wait = 1, run = function()
			local squad = squadOf(engineers)
			local flamers = Squad_GetNumSlotItem(squad, SI(FLAMER_ITEM[race]))
			TZ_Check("engineers: minesweeper and flamethrowers together", Squad_GetNumSlotItem(squad, SI("minesweeper")) == 1 and flamers == FULL[race],
				"minesweepers " .. Squad_GetNumSlotItem(squad, SI("minesweeper")) .. ", flamethrowers " .. flamers)
		end},
	})
	TZ_Append(steps, refusedOnce("engineers: second minesweeper refused", engineers, UP(SWEEPER[race])))
elseif race == "axis_panzer_elite" then
	TZ_Append(steps, refusedOnce("panzer grenadiers: no MP44s after Panzerschrecks", buyer, UP("upgrade/axis_pe/items/panzer_elite_squad_mp44_package.lua")))
else
	TZ_Append(steps, refusedOnce("tommies: no rifle grenades after Brens", buyer, UP("upgrade/allies_cw/items/commonwealth_sgt_rifle_grenade.lua")))
	local recon = SGroup_Create("tz_swc_recon")
	local sight = {}
	local first = {}
	local more = {}
	TZ_Append(steps, {
		{name = "recon: squad", wait = 1, run = function() Util_CreateSquads(me, recon, SB("sbps/races/allies_commonwealth/soldiers/tommy_squad.lua"), TZ_NearStart(30, 36)) end},
		buyUntilRefused("recon: sharpshooter", recon, UP("upgrade/allies_cw/items/commonwealth_sgt_recon_team.lua"), first, 1),
		{name = "recon: sight after one", wait = 1, run = function() sight.one = Entity_GetSightOuterRadius(Squad_EntityAt(squadOf(recon), 0)) end},
		buyUntilRefused("recon: companion", recon, UP("upgrade/allies_cw/items/hedgefire_commonwealth_sgt_recon_team_more.lua"), more, 1),
		{name = "recon: result", wait = 1, run = function()
			local squad = squadOf(recon)
			local after = Entity_GetSightOuterRadius(Squad_EntityAt(squad, 0))
			TZ_Check("recon: companion gave a rifle", Squad_GetNumSlotItem(squad, SI("commonwealth_sharpshooter_rifle")) == 2, Squad_GetNumSlotItem(squad, SI("commonwealth_sharpshooter_rifle")))
			TZ_Check("recon: sight as after one purchase", math.abs(after - sight.one) < 0.01, sight.one .. " -> " .. after)
		end},
	})
end
TZ_Run(steps)
```

- [x] **Step 3: Run both against the current deployment.** Run:
  `python scripts/run-runtime-test.py squad_weapons_drop --race allies` and
  `python scripts/run-runtime-test.py squad_weapons_capacity --race axis --timeout 900`.
  Expected: FAIL. The drop case raises at its first Drop (the abilities do not exist); the capacity
  case fails "pickup: full strength" (4 slots hold two Panzerschrecks) and "buy: full strength".

### Task 3: Settings, the squad layer and the build

**Files:**
- Create: `config/squad-weapons.json`, `scripts/lib/squad-weapons.js`, `scripts/build-squad-weapons.js`,
  `scripts/templates/squad-weapons.scar`
- Modify: `scripts/lib/localization.js` (range), `config/scarutil.json` (import)

- [x] **Step 1: Write `config/squad-weapons.json`**

```json
{
  "note": "Squad weapons (docs/squad-weapons.md): one special weapon per man of the full squad, repeatable weapon packages, a Drop button per weapon type. Built by scripts/build-squad-weapons.js; the squad change is scripts/lib/squad-weapons.js.",
  "design": "docs/squad-weapons.md",
  "expect": {"squads": 79},
  "capacity": {
    "rule": "num_slots = the sum of max over the loadout rows that name a soldier, plus 1 where veterancy rank 5 adds a soldier; every weapon item takes 1 slot and every tool 0",
    "veterancy_soldier": true,
    "weapon_slot_size": 1,
    "tool_slot_size": 0
  },
  "tools": ["slot_item/minesweeper.rgd", "slot_item/commonwealth_demo_charges.rgd", "slot_item/commonwealth_expert_wrench.rgd"],
  "one_per_squad": ["upgrade/axis/items/axis_squad_item_minesweeper.rgd"],
  "companions": [
    "upgrade/allies/items/allies_m2_flamethrower.rgd",
    "upgrade/allies_cw/items/commonwealth_sgt_piat_package.rgd",
    "upgrade/allies_cw/items/commonwealth_sgt_recon_team.rgd"
  ],
  "one_of": [
    ["upgrade/allies_cw/items/commonwealth_sgt_bren_package.rgd", "upgrade/allies_cw/items/commonwealth_sgt_rifle_grenade.rgd", "upgrade/allies_cw/items/commonwealth_sgt_recon_team.rgd"],
    ["upgrade/allies_cw/items/commonwealth_sgt_expert_engineer.rgd", "upgrade/allies_cw/items/commonwealth_sgt_piat_package.rgd", "upgrade/allies_cw/items/commonwealth_sgt_demolitions.rgd"]
  ],
  "types": [
    {"id": "bazooka", "role": "anti_tank", "plural": "Bazookas", "noun": "bazooka", "items": ["slot_item/allies_m9bazooka.rgd"], "render": "upgrades/icon_package_anti_tank"},
    {"id": "recoilless_rifle", "role": "anti_tank", "plural": "Recoilless Rifles", "noun": "recoilless rifle", "items": ["slot_item/allies_m18_recoilless_rifle.rgd", "slot_item/la_fiere_allies_m18_recoilless_rifle.rgd"], "render": "upgrades/icon_package_recoil"},
    {"id": "panzerschreck", "role": "anti_tank", "plural": "Panzerschrecks", "noun": "Panzerschreck", "items": ["slot_item/axis_panzerschreck.rgd", "slot_item/axis_panzerschreck_knights_cross.rgd", "slot_item/trun_axis_panzerschreck.rgd", "slot_item/panzer_elite_panzerschreck.rgd", "slot_item/panzer_elite_panzerschreck_dropped.rgd", "slot_item/panzer_elite_panzerschreck_no_slot.rgd"], "render": "upgrades/package_panzerschrek"},
    {"id": "piat", "role": "anti_tank", "plural": "PIATs", "noun": "PIAT", "items": ["slot_item/commonwealth_piat.rgd", "slot_item/villers_bocage_piat.rgd"], "render": "upgrades/icon_upgrade_cmnw_piat"},
    {"id": "boys_rifle", "role": "anti_tank", "plural": "Boys Rifles", "noun": "Boys anti-tank rifle", "items": ["slot_item/commonwealth_boys_at_rifle.rgd"], "render": null},
    {"id": "bar", "role": "machine_gun", "plural": "BARs", "noun": "BAR", "items": ["slot_item/allies_m1918_bar.rgd"], "render": "upgrades/icon_upgrade_allied_bar"},
    {"id": "m1919", "role": "machine_gun", "plural": "M1919 Machine Guns", "noun": "M1919 machine gun", "items": ["slot_item/allies_m1919_lmg_item.rgd"], "render": null},
    {"id": "cal50", "role": "machine_gun", "plural": ".50 cal Machine Guns", "noun": ".50 cal machine gun", "items": ["slot_item/allies_50cal_hmg_squad_item.rgd"], "render": null},
    {"id": "mg42", "role": "machine_gun", "plural": "MG42s", "noun": "MG42", "items": ["slot_item/axis_mg42.rgd", "slot_item/axis_mg42_hmg_item.rgd"], "render": "upgrades/package_mg42"},
    {"id": "bren", "role": "machine_gun", "plural": "Bren Guns", "noun": "Bren gun", "items": ["slot_item/commonwealth_bren_mark_2.rgd"], "render": "upgrades/icon_upgrade_cmnw_bren"}
  ],
  "cells": {"fixed": [1, 2, 3, 4, 5, 6], "demolitions": 10, "anti_tank": [9, 7, 11, 12], "machine_gun": [12, 7, 11, 10]},
  "ability_template": "abilities/sp/villers_bocage_drop_weapons.rgd",
  "mark_template": "upgrade/ability_lock_out.rgd",
  "icons": {
    "masters": "design/hedgefire/squad-weapons",
    "template": "abilities/ability_axis_squad_drop_weapon",
    "badge": {"source": "abilities/ability_axis_squad_drop_weapon", "boxes": [[36, 0, 59, 30]]},
    "subject_box": [2, 6, 62, 62]
  },
  "scar": {"template": "scripts/templates/squad-weapons.scar", "module": "Data/scar/hedgefire_squad_weapons.scar", "interval": 0.25, "rings": [2, 4]}
}
```

- [x] **Step 2: Add the string range** in `scripts/lib/localization.js` `RANGES`, after `base-reinforcement`:

```js
  'squad-weapons': [19020400, 19020499],
```

- [x] **Step 3: Add the import** to `config/scarutil.json` `imports`, after the base reinforcement line:
  `"import(\"hedgefire_squad_weapons.scar\")"`.

- [x] **Step 4: Write `scripts/lib/squad-weapons.js`**

```js
'use strict';
// Squad weapons: the squad layer. Design: docs/squad-weapons.md; settings: config/squad-weapons.json.
//
// `apply(relative, data)` changes one infantry squad that can pick items up: its item slots become
// its full strength (one weapon per man; build-squad-weapons.js gives every weapon one slot and
// every tool none); it lists the Drop ability of every weapon type in the squad's anti-tank or
// machine-gun cell; it lists the companion of each listed package that has one; and a squad that
// offers a British one-of-three group stops counting its upgrades (the group's requirements keep the
// choice). Every build that writes a squad file applies it after the veterancy layer:
// build-veterancy.js, build-garrison-repair.js and build-elite-mortar.js to theirs,
// build-squad-weapons.js to the others; `build-squad-weapons.js --check` verifies every squad file.
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const lib = require('./rgd-edit');
const veterancy = require('./veterancy');

const config = lib.readConfig('squad-weapons.json');
const toRef = relative => relative.replace(/\.rgd$/, '.lua').replaceAll('/', '\\');
const toRelative = ref => ref.replaceAll('\\', '/').replace(/\.lua$/, '.rgd');
const optional = (table, name) => table?.entries?.find(entry => entry.name === name)?.value;
const tables = table => (table?.entries ?? []).filter(entry => entry.value?.entries);
const slotNumber = name => Number(/_(\d+)$/.exec(name ?? '')?.[1]);
const abilityRelative = (type, cell) => `abilities/hedgefire_drop_${type}_${cell}.rgd`;
const removalRelative = item => `abilities/hedgefire_drop_remove_${path.basename(item, '.rgd')}.rgd`;
const markRelative = type => `upgrade/hedgefire_drop_order_${type}.rgd`;
const companionRelative = pkg => pkg.replace(/([^/]+)\.rgd$/, 'hedgefire_$1_more.rgd');
const DROP = /^abilities\\hedgefire_drop_[a-z0-9_]+_\d+\.lua$/;
const COMPANION = /\\hedgefire_[a-z0-9_]+_more\.lua$/;
const GROUPED = new Set(config.one_of.flat().map(toRef));

// Attribute data by attribute-relative path: the mod source's file when there is one, else stock.
function fileData(relative) {
  const own = path.join(lib.source, relative);
  if (fs.existsSync(own)) return lib.parse(fs.readFileSync(own)).gameData;
  return fs.existsSync(path.join(lib.vanilla, relative)) ? lib.parse(lib.readVanilla(relative)).gameData : null;
}

function inScope(data) {
  const slots = optional(data, 'squad_item_slot_ext');
  return optional(slots, 'can_pick_up') === true && optional(slots, 'num_slots') > 0;
}

// The men of the full squad: the max of the loadout rows that name a soldier, plus the soldier
// veterancy adds at rank 5 where it adds one (its rank 5 carries a max_squad_size modifier).
function fullStrength(relative, data) {
  const rows = tables(lib.fieldAt(data, ['squad_loadout_ext', 'unit_list']).value).map(entry => entry.value);
  const men = rows.filter(row => optional(optional(row, 'type'), 'type')).reduce((sum, row) => sum + optional(row, 'max'), 0);
  assert(men > 0, `${relative}: no soldier in its loadout`);
  if (!config.capacity.veterancy_soldier) return men;
  const planned = veterancy.plan(relative, veterancy.strip(data));
  return men + (planned?.rank5.modifiers.some(modifier => /max_squad_size/.test(modifier.name)) ? 1 : 0);
}

// The command-card cells the squad's own shown buttons take: the fixed squad controls, plant
// demolitions where the squad can, and the positions of its abilities that are not always on.
function takenCells(data) {
  const taken = new Set(config.cells.fixed);
  if (optional(data, 'squad_plant_demolition_ext')) taken.add(config.cells.demolitions);
  for (const entry of optional(optional(data, 'squad_ability_ext'), 'abilities')?.entries ?? []) {
    if (typeof entry.value !== 'string' || !entry.value.endsWith('.lua') || DROP.test(entry.value)) continue;
    const bag = optional(fileData(toRelative(entry.value)), 'ability_bag');
    const position = optional(bag, 'ui_group_position');
    if (position > 0 && optional(bag, 'activation') !== 'always_on') taken.add(position);
  }
  return taken;
}

function cellsFor(relative, data) {
  const taken = takenCells(data);
  const antiTank = config.cells.anti_tank.find(cell => !taken.has(cell));
  assert(antiTank, `${relative}: no free cell for the anti-tank Drop buttons`);
  const machineGun = config.cells.machine_gun.find(cell => !taken.has(cell) && cell !== antiTank);
  assert(machineGun, `${relative}: no free cell for the machine-gun Drop buttons`);
  return {anti_tank: antiTank, machine_gun: machineGun};
}

function firstFree(table, prefix, relative) {
  const free = table.entries.filter(entry => entry.name?.startsWith(prefix) && entry.value === '').sort((a, b) => slotNumber(a.name) - slotNumber(b.name))[0];
  assert(free, `${relative}: no free ${prefix} slot`);
  return free;
}

// The layer, in place. Returns the report entry, or null for a squad out of scope.
function apply(relative, data) {
  if (!inScope(data)) return null;
  const slots = lib.field(data, 'squad_item_slot_ext').value;
  const before = optional(slots, 'num_slots');
  const strength = fullStrength(relative, data);
  lib.setField(slots, 'num_slots', strength);
  const cells = cellsFor(relative, data);
  const abilities = lib.fieldAt(data, ['squad_ability_ext', 'abilities']).value;
  for (const type of config.types) firstFree(abilities, 'ability_', relative).value = toRef(abilityRelative(type.id, cells[type.role]));
  const ext = optional(data, 'squad_upgrade_ext');
  const upgrades = optional(ext, 'upgrades');
  const listed = (upgrades?.entries ?? []).map(entry => entry.value);
  const companions = config.companions.filter(pkg => listed.includes(toRef(pkg)));
  for (const pkg of companions) firstFree(upgrades, 'upgrade_', relative).value = toRef(companionRelative(pkg));
  const grouped = listed.some(ref => GROUPED.has(ref));
  if (grouped) lib.setField(ext, 'number_of_slots', -1);
  return {relative, num_slots: [before, strength], cells, companions, upgrade_count_unlimited: grouped};
}

// The squad's data without the layer's lists (`apply` sets the counts again from the loadout).
function strip(data) {
  const copy = structuredClone(data);
  for (const entry of optional(optional(copy, 'squad_ability_ext'), 'abilities')?.entries ?? []) if (DROP.test(String(entry.value))) entry.value = '';
  for (const entry of optional(optional(copy, 'squad_upgrade_ext'), 'upgrades')?.entries ?? []) if (COMPANION.test(String(entry.value))) entry.value = '';
  return copy;
}

module.exports = {config, toRef, toRelative, fileData, inScope, fullStrength, cellsFor, apply, strip, abilityRelative, removalRelative, markRelative, companionRelative};
```

- [x] **Step 5: Write `scripts/templates/squad-weapons.scar`**

```lua
----------------------------------------------------------------------------------------------------
-- Squad weapons: the drop rule (docs/squad-weapons.md).
--
-- Generated by scripts/build-squad-weapons.js from scripts/templates/squad-weapons.scar and
-- config/squad-weapons.json. Edit the template, not the copy in the mod's Data\scar folder.
-- Imported by the mod's copy of the stock scarutil.scar (scripts/lib/scarutil.js), so it runs in
-- every mission, skirmish and multiplayer game, in step on every peer.
--
-- A Drop button gives its squad the type's order mark and does nothing else. Every pass, for each
-- squad that holds an item and carries a mark: count the type's slot items, run each held item's
-- hidden removal ability (six fire_and_forget removals, at once) until none is left, place one
-- ground weapon per removed item at fixed offsets around the squad (no random numbers, so every
-- peer places them alike), and take the mark away once the type is gone. What is not removed is not
-- placed; the mark stays for the next pass. Measured: probe_squad_weapons_remove.
-- An error stops this rule only and is reported in the SCAR log (Hedgefire_SquadWeapons_Tick).
----------------------------------------------------------------------------------------------------

Hedgefire_SquadWeapons = {
--@DATA@--
}

-- Place `count` ground weapons of `ground` around `centre`, from offset number `next` on; returns
-- the next free offset number.
function Hedgefire_SquadWeapons_Place(centre, ground, count, next)
	local offsets = Hedgefire_SquadWeapons.offsets
	local group = EGroup_CreateIfNotFound("hedgefire_squad_weapons_ground")
	for n = 1, count do
		local offset = offsets[math.mod(next - 1, table.getn(offsets)) + 1]
		EGroup_Clear(group)
		Util_CreateEntities(nil, group, ground, World_Pos(centre.x + offset[1], centre.y, centre.z + offset[2]), 1)
		next = next + 1
	end
	return next
end

function Hedgefire_SquadWeapons_Drop(squad, kind)
	local group = SGroup_CreateIfNotFound("hedgefire_squad_weapons_squad")
	SGroup_Clear(group)
	SGroup_Add(group, squad)
	local centre = Squad_GetPosition(squad)
	local next = 1
	local left = 0
	for i = 1, table.getn(kind.items) do
		local entry = kind.items[i]
		local held = Squad_GetNumSlotItem(squad, entry.item)
		local runs = 0
		while Squad_GetNumSlotItem(squad, entry.item) > 0 and runs < 4 do
			Cmd_Ability(group, entry.remove)
			runs = runs + 1
		end
		local remaining = Squad_GetNumSlotItem(squad, entry.item)
		next = Hedgefire_SquadWeapons_Place(centre, entry.ground, held - remaining, next)
		left = left + remaining
	end
	if left == 0 then Squad_RemoveUpgrade(squad, kind.mark) end
end

function Hedgefire_SquadWeapons_Step()
	local kinds = Hedgefire_SquadWeapons.types
	for p = 1, World_GetPlayerCount() do
		SGroup_ForEach(Player_GetSquads(World_GetPlayerAt(p)), function(gid, idx, squad)
			if Squad_GetSlotItemCount(squad) > 0 then
				for t = 1, table.getn(kinds) do
					if Squad_HasUpgrade(squad, kinds[t].mark) then Hedgefire_SquadWeapons_Drop(squad, kinds[t]) end
				end
			end
		end)
	end
end

-- A SCAR error in a rule pauses every script of the game, so an error here is reported in the
-- SCAR log once and stops this rule only.
function Hedgefire_SquadWeapons_Tick()
	local ok, problem = pcall(Hedgefire_SquadWeapons_Step)
	if not ok then
		print("Hedgefire squad weapons: the SCAR rule stopped after an error: " .. tostring(problem))
		Rule_Remove(Hedgefire_SquadWeapons_Tick)
	end
end

function Hedgefire_SquadWeapons_Init()
	if not Rule_Exists(Hedgefire_SquadWeapons_Tick) then
		Rule_AddInterval(Hedgefire_SquadWeapons_Tick, Hedgefire_SquadWeapons.interval)
	end
end

Scar_AddInit(Hedgefire_SquadWeapons_Init)
```

- [x] **Step 6: Write `scripts/build-squad-weapons.js`**

```js
'use strict';
// Squad weapons (docs/squad-weapons.md): one special weapon per man of the full squad, repeatable
// weapon packages and a Drop button per weapon type. Settings: config/squad-weapons.json; the squad
// change: scripts/lib/squad-weapons.js. In-game tests: tests/runtime/cases/squad_weapons_drop.scar,
// squad_weapons_capacity.scar.
//
//   node scripts/build-squad-weapons.js --write   build items, packages, abilities, marks, squads, strings, SCAR
//   node scripts/build-squad-weapons.js --check   verify the mod source matches the plan
//
// Writes:
// - every weapon slot item of a drop type or of an in-scope squad's weapon package with slot_size 1,
//   and every tool with 0;
// - every weapon package of an in-scope squad without its stock caps (local_max_limit 0; the
//   free-slot and owned-count requirements become required_none), the tool packages one per squad,
//   the British one-of-three groups as "the others absent" requirements, a companion upgrade for
//   each listed package (the stock one then hides itself once bought);
// - the order marks (copies of upgrade/ability_lock_out), the Drop abilities per type and cell, and
//   the hidden removal abilities per slot item of a drop type;
// - every in-scope squad that no other build writes: the stock file with the veterancy and squad
//   weapons layers (squads another build writes take the layer there; --check verifies all);
// - the `squad-weapons` strings, Data/scar/hedgefire_squad_weapons.scar from
//   scripts/templates/squad-weapons.scar, the mod's scarutil.scar, and
//   reports/squad-weapons-verification.json (with --write).
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const lib = require('./lib/rgd-edit');
const localization = require('./lib/localization');
const scarutil = require('./lib/scarutil');
const veterancy = require('./lib/veterancy');
const layer = require('./lib/squad-weapons');

const args = process.argv.slice(2);
assert(args.length === 1 && ['--write', '--check'].includes(args[0]), 'Use --write or --check');
const write = args[0] === '--write';
const config = layer.config;
const {toRef, toRelative} = layer;
const get = (table, name) => table?.entries?.find(entry => entry.name === name)?.value;
const tables = table => (table?.entries ?? []).filter(entry => entry.value?.entries);
const refs = table => (table?.entries ?? []).filter(e => typeof e.value === 'string' && e.value.endsWith('.lua')).map(e => e.value);
const bare = value => toRelative(value ?? '').replace(/\.rgd$/, '');
const luaPath = relative => relative.replace(/\.rgd$/, '.lua');
const slotNumber = name => Number(/_(\d+)$/.exec(name ?? '')?.[1]);
const walk = folder => fs.readdirSync(folder, {withFileTypes: true}).flatMap(entry =>
  entry.isDirectory() ? walk(path.join(folder, entry.name)) : entry.name.endsWith('.rgd') ? [path.join(folder, entry.name)] : []);
const vanillaData = relative => lib.parse(lib.readVanilla(relative)).gameData;
const NO_ACTION = 'action\\upgrade_action\\no_action.lua';
const SLOT_ITEM_ADD = 'action\\upgrade_action\\slot_item_add.lua';
const SLOT_ITEM_REMOVE = 'action\\upgrade_action\\slot_item_remove.lua';
const UPGRADE_ADD = 'action\\ability_action\\upgrade_add.lua';
const REQUIRED_NONE = 'requirements\\required_none.lua';
const SLOT_SIZE = 'requirements\\required_slot_item_size.lua';
const SLOT_ITEM = 'requirements\\required_slot_item.lua';
const SQUAD_UPGRADE = 'requirements\\required_squad_upgrade.lua';
const BINARY = 'requirements\\required_binary_expr.lua';
const firstId = localization.firstId('squad-weapons');
const STRINGS_PER_TYPE = 3;
const tools = new Set(config.tools);
const dropItems = new Set(config.types.flatMap(type => type.items));

// --- Squads in scope -----------------------------------------------------------------------
const vanillaSquads = walk(path.join(lib.vanilla, 'sbps')).map(f => path.relative(lib.vanilla, f).replaceAll('\\', '/'));
const modSquads = walk(path.join(lib.source, 'sbps')).map(f => path.relative(lib.source, f).replaceAll('\\', '/')).filter(r => !fs.existsSync(path.join(lib.vanilla, r)));
const squads = [...vanillaSquads, ...modSquads].sort().map(relative => ({relative, data: layer.fileData(relative)})).filter(squad => layer.inScope(squad.data));
assert.equal(squads.filter(s => !modSquads.includes(s.relative)).length, config.expect.squads, `${config.expect.squads} item-carrying stock squads`);

// --- Packages ------------------------------------------------------------------------------
const isWeapon = item => !tools.has(item) && (dropItems.has(item) || Boolean(get(get(get(vanillaData(item), 'slot_item_bag'), 'weapon'), 'weapon')));
const addedItems = bag => tables(get(bag, 'actions')).map(e => e.value).filter(node => node.reference === SLOT_ITEM_ADD).map(node => toRelative(get(node, 'slot_item')));
const packages = new Map();
for (const squad of squads) {
  for (const ref of refs(get(get(squad.data, 'squad_upgrade_ext'), 'upgrades'))) {
    const relative = toRelative(ref);
    if (!fs.existsSync(path.join(lib.vanilla, relative))) continue;
    const items = addedItems(lib.field(vanillaData(relative), 'upgrade_bag').value);
    if (!items.length) continue;
    const kind = items.some(isWeapon) ? 'weapon' : items.every(item => tools.has(item)) ? 'tool' : 'other';
    if (!packages.has(relative)) packages.set(relative, {relative, items, kind, squads: []});
    packages.get(relative).squads.push(squad.relative);
  }
}
for (const pkg of config.companions) assert.equal(packages.get(pkg)?.kind, 'weapon', `${pkg}: a companion needs a weapon package`);
for (const pkg of config.one_per_squad) assert.equal(packages.get(pkg)?.kind, 'tool', `${pkg}: not a tool package`);
for (const pkg of config.one_of.flat()) assert(packages.has(pkg), `${pkg}: no in-scope squad offers it`);

function squadUpgrade(relative, present) {
  const node = lib.instance(SQUAD_UPGRADE);
  lib.setField(node, 'upgrade_name', toRef(relative));
  lib.setField(node, 'is_present', present);
  lib.setField(node, 'reason', 'usage_and_display');
  return node;
}
function putRequirement(requirements, node, relative) {
  const free = tables(requirements).filter(e => e.value.reference === REQUIRED_NONE).sort((a, b) => slotNumber(a.name) - slotNumber(b.name))[0];
  assert(free, `${relative}: no free requirement slot`);
  lib.replaceNode(requirements, free.name, node);
}
const hasSquadUpgrade = (requirements, relative, present) => tables(requirements).some(e =>
  e.value.reference === SQUAD_UPGRADE && bare(get(e.value, 'upgrade_name')) === bare(relative) && get(e.value, 'is_present') === present);

// The package's data with this feature's changes, before the stock file hides itself.
function packageData(relative) {
  const data = structuredClone(vanillaData(relative));
  const bag = lib.field(data, 'upgrade_bag').value;
  const requirements = lib.field(bag, 'requirements').value;
  const entry = packages.get(relative);
  if (entry?.kind === 'weapon') {
    lib.setField(bag, 'local_max_limit', config.companions.includes(relative) ? 1 : 0);
    for (const e of tables(requirements)) {
      const slots = e.value.reference === SLOT_SIZE;
      const owned = e.value.reference === SLOT_ITEM && entry.items.includes(toRelative(get(e.value, 'slot_item') ?? ''));
      if (slots || owned) lib.replaceNode(requirements, e.name, lib.instance(REQUIRED_NONE));
    }
  }
  if (config.one_per_squad.includes(relative)) lib.setField(bag, 'local_max_limit', 1);
  for (const other of config.one_of.find(group => group.includes(relative))?.filter(item => item !== relative) ?? []) {
    if (!hasSquadUpgrade(requirements, other, false)) putRequirement(requirements, squadUpgrade(other, false), relative);
  }
  return data;
}
const packageFiles = [];
const companionFiles = [];
const packagePaths = [...new Set([...[...packages.values()].filter(p => p.kind === 'weapon').map(p => p.relative), ...config.one_per_squad, ...config.one_of.flat()])].sort();
for (const relative of packagePaths) {
  const base = packageData(relative);
  const stock = structuredClone(base);
  if (config.companions.includes(relative)) {
    putRequirement(lib.field(lib.field(stock, 'upgrade_bag').value, 'requirements').value, squadUpgrade(relative, false), relative);
    const companion = structuredClone(base);
    const bag = lib.field(companion, 'upgrade_bag').value;
    lib.setField(bag, 'local_max_limit', 0);
    const actions = lib.field(bag, 'actions').value;
    for (const e of tables(actions)) if (![SLOT_ITEM_ADD, NO_ACTION].includes(e.value.reference)) lib.replaceNode(actions, e.name, lib.instance(NO_ACTION));
    putRequirement(lib.field(bag, 'requirements').value, squadUpgrade(relative, true), relative);
    companionFiles.push({relative: layer.companionRelative(relative), candidate: lib.rebuild(lib.readVanilla(relative), companion)});
  }
  packageFiles.push({relative, candidate: lib.rebuild(lib.readVanilla(relative), stock)});
}

// --- Items -----------------------------------------------------------------------------------
const weaponItems = new Set([...dropItems, ...[...packages.values()].filter(p => p.kind === 'weapon').flatMap(p => p.items.filter(item => !tools.has(item)))]);
const itemFiles = [];
for (const relative of [...weaponItems, ...tools].sort()) {
  const data = structuredClone(vanillaData(relative));
  const bag = lib.field(data, 'slot_item_bag').value;
  assert.equal(get(bag, 'owner_type'), 'squad', `${relative}: not a squad item`);
  const size = tools.has(relative) ? config.capacity.tool_slot_size : config.capacity.weapon_slot_size;
  if (get(bag, 'slot_size') === size) continue;
  const from = get(bag, 'slot_size');
  lib.setField(bag, 'slot_size', size);
  itemFiles.push({relative, from, to: size, candidate: lib.rebuild(lib.readVanilla(relative), data)});
}
const groundOf = item => {
  const ground = get(lib.field(vanillaData(item), 'slot_item_bag').value, 'drop_item_entity');
  assert(ground, `${item}: no ground entity`);
  return toRelative(ground);
};

// --- Squads written here, and the layer of every squad ----------------------------------------
const reportPath = path.join(lib.kit, 'reports/squad-weapons-verification.json');
const previousReport = fs.existsSync(reportPath) ? JSON.parse(fs.readFileSync(reportPath, 'utf8')) : null;
const previousFiles = new Map((previousReport?.files ?? []).map(item => [item.file, item.sha256]));
const garrisonSquads = new Set(JSON.parse(fs.readFileSync(path.join(lib.kit, 'reports/garrison-repair-verification.json'), 'utf8')).squads.map(s => s.file));
function ownership(relative) {
  if (garrisonSquads.has(relative) || !fs.existsSync(path.join(lib.vanilla, relative))) return 'external';
  const filename = path.join(lib.source, relative);
  if (!fs.existsSync(filename)) return 'own';
  const current = fs.readFileSync(filename);
  return current.equals(lib.readVanilla(relative)) || previousFiles.get(relative) === lib.sha(current) ? 'own' : 'external';
}
const squadFiles = [];
const squadEntries = squads.map(({relative}) => {
  if (ownership(relative) === 'own') {
    const original = lib.readVanilla(relative);
    const data = structuredClone(lib.parse(original).gameData);
    veterancy.apply(relative, data);
    const entry = layer.apply(relative, data);
    squadFiles.push({relative, candidate: lib.rebuild(original, data)});
    return {...entry, written_by: 'build-squad-weapons.js'};
  }
  const filename = path.join(lib.source, relative);
  assert(fs.existsSync(filename), `${relative}: written by another build; run that build first`);
  return {...layer.apply(relative, layer.strip(lib.parse(fs.readFileSync(filename)).gameData)), written_by: 'another build (it applies scripts/lib/squad-weapons.js)'};
});

// --- Marks and abilities ----------------------------------------------------------------------
const markFiles = config.types.map(type => ({relative: layer.markRelative(type.id), candidate: lib.readVanilla(config.mark_template)}));
const stringId = (index, field) => firstId + index * STRINGS_PER_TYPE + field;
function slotItemRequirement(item) {
  const node = lib.instance(SLOT_ITEM);
  lib.setField(node, 'slot_item', toRef(item));
  lib.setField(node, 'min_owned', 1);
  lib.setField(node, 'display_requirement', true);
  lib.setField(node, 'reason', 'usage_and_display');
  return node;
}
function anyOf(items) {
  if (items.length === 1) return slotItemRequirement(items[0]);
  const node = lib.instance(BINARY);
  lib.setField(node, 'operation', 'or');
  lib.setField(node, 'reason', 'usage_and_display');
  lib.replaceNode(lib.field(node, 'requirement_table_1').value, 'required_1', slotItemRequirement(items[0]));
  lib.replaceNode(lib.field(node, 'requirement_table_2').value, 'required_1', anyOf(items.slice(1)));
  return node;
}
function abilityBase() {
  const data = structuredClone(vanillaData(config.ability_template));
  const bag = lib.field(data, 'ability_bag').value;
  for (const list of tables(get(bag, 'action_list'))) {
    assert(tables(list.value).every(e => e.value.reference === 'action\\ability_action\\no_action.lua'), `${config.ability_template}: ${list.name} must be empty`);
  }
  return {data, bag};
}
const cellsUsed = new Map(config.types.map(type => [type.id, new Set()]));
for (const entry of squadEntries) for (const type of config.types) cellsUsed.get(type.id).add(entry.cells[type.role]);
const abilityFiles = [];
config.types.forEach((type, index) => {
  for (const cell of [...cellsUsed.get(type.id)].sort((a, b) => a - b)) {
    const {data, bag} = abilityBase();
    lib.setField(bag, 'ui_group_position', cell);
    lib.setField(bag, 'enable_in_hold', false);
    const ui = lib.field(bag, 'ui_info').value;
    lib.setField(ui, 'icon_name', `abilities\\hedgefire_drop_${type.id}`);
    lib.setField(ui, 'hotkey_name', '');
    lib.setField(ui, 'screen_name', stringId(index, 0));
    lib.setField(ui, 'help_text', stringId(index, 1));
    lib.setField(ui, 'extra_text', stringId(index, 2));
    lib.replaceNode(lib.field(bag, 'requirements').value, 'required_1', anyOf(type.items));
    const add = lib.replaceNode(lib.fieldAt(bag, ['action_list', 'start_self_actions']).value, 'action_01', lib.instance(UPGRADE_ADD));
    lib.setField(add, 'upgrade', toRef(layer.markRelative(type.id)));
    abilityFiles.push({relative: layer.abilityRelative(type.id, cell), candidate: lib.rebuild(lib.readVanilla(config.ability_template), data)});
  }
});
for (const item of [...dropItems].sort()) {
  const {data, bag} = abilityBase();
  lib.setField(bag, 'ui_group_position', 0);
  lib.setField(bag, 'enable_in_hold', true);
  const ui = lib.field(bag, 'ui_info').value;
  for (const field of ['icon_name', 'hotkey_name']) lib.setField(ui, field, '');
  for (const field of ['screen_name', 'help_text', 'extra_text']) lib.setField(ui, field, 0);
  lib.replaceNode(lib.field(bag, 'requirements').value, 'required_1', lib.instance(REQUIRED_NONE));
  const start = lib.fieldAt(bag, ['action_list', 'start_self_actions']).value;
  for (const slot of tables(start).map(e => e.name)) {
    const node = lib.replaceNode(start, slot, lib.instance(SLOT_ITEM_REMOVE));
    lib.setField(node, 'slot_item', toRef(item));
    lib.setField(node, 'fire_and_forget', true);
  }
  abilityFiles.push({relative: layer.removalRelative(item), candidate: lib.rebuild(lib.readVanilla(config.ability_template), data)});
}

// --- Strings and SCAR --------------------------------------------------------------------------
const strings = config.types.flatMap(type => [`Drop ${type.plural}`,
  `Puts every ${type.noun} the squad holds on the ground beside it.`, 'Any squad, own or enemy, can pick it up.']);
const offsets = config.scar.rings.flatMap(radius => [0, 1, 2, 3, 4, 5, 6, 7].map(step =>
  [Math.cos(step * Math.PI / 4), Math.sin(step * Math.PI / 4)].map(value => Number((value * radius).toFixed(4)))));
const scarData = [
  `\tinterval = ${config.scar.interval},`,
  `\toffsets = {${offsets.map(([x, z]) => `{${x}, ${z}}`).join(', ')}},`,
  '\ttypes = {',
  ...config.types.map(type => `\t\t{id = "${type.id}", mark = BP_GetUpgradeBlueprint("${luaPath(layer.markRelative(type.id))}"), items = {\n` +
    type.items.map(item => `\t\t\t{item = BP_GetSlotItemBlueprint("${luaPath(item)}"), ground = BP_GetEntityBlueprint("${luaPath(groundOf(item))}"), remove = BP_GetAbilityBlueprint("${luaPath(layer.removalRelative(item))}")},`).join('\n') +
    '\n\t\t}},'),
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

// --- Write or verify ---------------------------------------------------------------------------
const files = [...itemFiles, ...packageFiles, ...companionFiles, ...markFiles, ...abilityFiles, ...squadFiles];
const otherReports = ['reports/garrison-repair-verification.json', 'reports/base-reinforcement-verification.json']
  .map(file => path.join(lib.kit, file)).filter(file => fs.existsSync(file)).map(file => JSON.parse(fs.readFileSync(file, 'utf8')));
const knownData = new Set([...otherReports.flatMap(r => r.data_files ?? []), ...(previousReport?.data_files ?? [])].map(item => `${item.file}|${item.sha256}`));
if (write) {
  for (const file of files) {
    const filename = path.join(lib.source, file.relative);
    const earlier = fs.existsSync(filename) && lib.sha(fs.readFileSync(filename)) === previousFiles.get(file.relative) ? [fs.readFileSync(filename)] : [];
    lib.writeSource(file.relative, file.candidate, earlier);
  }
  localization.writeFeatureStrings('squad-weapons', strings, previousReport?.strings ? [previousReport.strings] : []);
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
for (const {relative} of squads) {
  const filename = path.join(lib.source, relative);
  if (!fs.existsSync(filename)) { failures.push(`${relative}: not in the mod source`); continue; }
  const current = lib.parse(fs.readFileSync(filename)).gameData;
  const again = layer.strip(current);
  layer.apply(relative, again);
  verify(JSON.stringify(lib.canonical(again)) === JSON.stringify(lib.canonical(current)), `${relative} lacks the squad weapons layer: rebuild the feature that writes it`);
}
try { localization.checkFeatureStrings('squad-weapons', strings); } catch (error) { failures.push(error.message); }
for (const {relative, text} of dataFiles) {
  verify(fs.existsSync(dataPath(relative)) && fs.readFileSync(dataPath(relative), 'latin1') === text, `${relative} differs from the plan`);
}

if (write && !failures.length) {
  const report = {
    ok: true, design: 'docs/squad-weapons.md', base: 'Original Tales of Valor 2.602',
    items: itemFiles.map(({relative, from, to}) => ({file: relative, slot_size: [from, to]})),
    packages: [...packages.values()].map(p => ({file: p.relative, kind: p.kind, gives: p.items, squads: p.squads.length,
      written: packagePaths.includes(p.relative), companion: config.companions.includes(p.relative) ? layer.companionRelative(p.relative) : null})),
    squads: squadEntries,
    abilities: abilityFiles.map(file => file.relative),
    scar: {module: config.scar.module, import: importLine, interval: config.scar.interval},
    files: files.map(({relative, candidate}) => ({file: relative, sha256: lib.sha(candidate)})),
    data_files: dataFiles.map(({relative, text}) => ({file: relative, sha256: lib.sha(Buffer.from(text, 'latin1'))})),
    strings: localization.featureEntries('squad-weapons'),
    runtime_tests: ['python scripts/run-runtime-test.py squad_weapons_drop --race <race>', 'python scripts/run-runtime-test.py squad_weapons_capacity --race <race> --timeout 900'],
  };
  fs.writeFileSync(reportPath, JSON.stringify(report, null, 2) + '\n');
}
if (failures.length) {
  console.error(failures.map(failure => `FAIL ${failure}`).join('\n'));
  process.exit(1);
}
console.log(JSON.stringify({ok: true, mode: write ? 'source written' : 'source verified', items: itemFiles.length,
  packages: packageFiles.length, companions: companionFiles.length, abilities: abilityFiles.length,
  squads: {in_scope: squads.length, written_here: squadFiles.length}}, null, 2));
```

- [x] **Step 7: Build.** Run: `node scripts/build-squad-weapons.js --write`. Expected: `"ok": true`,
  companions 3, marks 10 among the files, the squads written here are the British infantry and the
  other squads no other build writes. If an assertion stops it, fix the cause it names (a free cell,
  a free requirement slot, a missing ground entity) by ruling against the spec, and run again.

- [x] **Step 8: Read the report against the cases.** In `reports/squad-weapons-verification.json`,
  `squads[].cells` and `num_slots` for `rifleman_squad`, `airborne_infantry`, `engineer_infantry`,
  `grenadier_squad`, `pioneer_squad`, `panzer_grenadier_squad` and `tommy_squad` must equal the
  tables of Task 2's cases (cells 9/12, 7/12, 9/7, 9/12; full strengths 7, 7, 4, 5, 4, 5, 5). Correct
  the cases where the report differs, and record the ruling.

- [x] **Step 9: Check.** Run: `node scripts/build-squad-weapons.js --check`. Expected: FAIL only with
  `lacks the squad weapons layer` lines for squads written by the veterancy, garrison repair and
  elite mortar builds (Task 4 adds the layer to them).

- [x] **Step 10: Commit**

```powershell
python scripts/check-identity.py --tracked --git
git add config/squad-weapons.json config/scarutil.json scripts/lib/squad-weapons.js scripts/lib/localization.js scripts/build-squad-weapons.js scripts/templates/squad-weapons.scar tests/runtime/cases/squad_weapons_drop.scar tests/runtime/cases/squad_weapons_capacity.scar reports/squad-weapons-verification.json workspace/Hedgefire/DataAttrib/attrib workspace/Hedgefire/Data/scar workspace/Hedgefire/Locale/English/Hedgefire.ucs
git commit -m "feat: squad weapons build: one weapon per man, repeatable packages, Drop buttons"
```

### Task 4: Every squad build applies the layer

**Files:**
- Modify: `scripts/build-veterancy.js`, `scripts/build-garrison-repair.js`, `scripts/build-elite-mortar.js`
- Regenerated: their squad files and reports

- [x] **Step 1: `scripts/build-veterancy.js`.** Require the layer next to the veterancy one
  (`const squadWeapons = require('./lib/squad-weapons');`), and in the squad loop's own branch,
  right after `if (!entry) continue;`, add:

```js
    // The squad weapons layer (scripts/lib/squad-weapons.js; build-squad-weapons.js --check verifies it).
    squadWeapons.apply(relative, data);
```

  Extend the header's last paragraph: "Every squad it writes also takes the squad weapons layer
  (scripts/lib/squad-weapons.js)."

- [x] **Step 2: `scripts/build-garrison-repair.js`.** Require it next to `veterancy`; after
  `veterancy.apply(relative, squad);` in `squadFiles` add `squadWeapons.apply(relative, squad);` with
  the comment "These squads carry the squad weapons layer too (scripts/lib/squad-weapons.js;
  build-squad-weapons.js --check verifies it)." In the simulation loop, read the squad's abilities
  without that layer:

```js
  const built = squadAbilities(squadWeapons.strip(lib.parse(lib.readSource(relative)).gameData));
```

- [x] **Step 3: `scripts/build-elite-mortar.js`.** Require it; after the `veterancy.apply(...)` line add
  `squadWeapons.apply(files.squad, squad.data);` (a mortar team holds no items: the layer returns null
  and changes nothing).

- [x] **Step 4: Rebuild and check everything.**

```powershell
node scripts/build-veterancy.js --write
node scripts/build-garrison-repair.js --write
node scripts/build-elite-mortar.js --write
node scripts/build-base-reinforcement.js --write
node scripts/build-squad-weapons.js --write
node scripts/build-veterancy.js --check
node scripts/build-garrison-repair.js --check
node scripts/build-elite-mortar.js --check
node scripts/build-base-reinforcement.js --check
node scripts/build-squad-weapons.js --check
node scripts/verify-toolchain.js
```

  Expected: every build `"ok": true`; the toolchain rebuilds every stock file byte for byte.

- [x] **Step 5: Deploy and the start-up check.**

```powershell
python scripts/manage.py deploy
python scripts/manage.py check
python scripts/run-runtime-test.py --boots 5
```

  Expected: deployed, `"ok": true`, no start-up crash.

- [x] **Step 6: Run the drop case for all four armies.**

```powershell
python scripts/run-runtime-test.py squad_weapons_drop --race allies
python scripts/run-runtime-test.py squad_weapons_drop --race axis
python scripts/run-runtime-test.py squad_weapons_drop --race axis_panzer_elite
python scripts/run-runtime-test.py squad_weapons_drop --race allies_commonwealth
```

  Expected: `failures=0` each. Look at the `drop-*` screenshots: the ground weapons lie around the
  squad. If "hold: Drop does nothing inside" fails, `Cmd_Ability` passes the hold rule that the button
  keeps: rule on it (the UI case shows whether the held squad's panel offers the button), and record
  it in the spec's measured table.

- [x] **Step 7: Run the capacity case for all four armies** (`--timeout 900`, the four races).
  Expected: `failures=0` each.

- [x] **Step 8: Put the defect back once.** Set `"veterancy_soldier": false` and `"weapon_slot_size": 2`
  in the configuration, rebuild (`build-squad-weapons.js --write`, then the three other squad builds),
  deploy, and run the capacity case for `axis`: "pickup: full strength" must fail. Restore both values,
  rebuild and deploy again, and run the case once more: `failures=0`.

- [x] **Step 9: Regression.** Run the cases of the features whose squads changed:
  `veterancy_five_ranks`, `garrison_repair`, `garrison_repair_armies` (axis, axis_panzer_elite,
  allies_commonwealth), `base_reinforcement_hold` and `base_reinforcement_hq` (allies). Expected:
  `failures=0` each.

- [x] **Step 10: Commit**

```powershell
python scripts/check-identity.py --tracked --git
git add scripts/build-veterancy.js scripts/build-garrison-repair.js scripts/build-elite-mortar.js reports/veterancy-build.json reports/garrison-repair-verification.json reports/elite-mortar-verification.json reports/base-reinforcement-verification.json reports/squad-weapons-verification.json workspace/Hedgefire/DataAttrib/attrib workspace/Hedgefire/Data/scar
git commit -m "feat: every squad build applies the squad weapons layer"
```

  (Stage only the report files that exist and changed: `git status --short` lists them.)

### Task 5: The Drop icons

**Files:**
- Modify: `scripts/rgt_icons.py` (receives `fitted()` and `badge_layer()`), `scripts/export-upgrade-icons.py`
- Create: `scripts/export-drop-icons.py`, `design/hedgefire/squad-weapons/hedgefire_drop_<id>.png` and
  `.json` (ten), `workspace/Hedgefire/Data/art/ui/ingame/abilities/hedgefire_drop_<id>.rgt` (ten),
  `reports/drop-icons.json`
- Modify: `design/hedgefire/README.md` (the masters' row)

- [x] **Step 1: Move the helpers.** In `scripts/rgt_icons.py` add (with `from PIL import Image`):

```python
def badge_layer(stock_root: Path, spec: dict) -> Image.Image:
    """A transparent layer holding the pixels of `spec['boxes']` of the stock icon `spec['source']`."""
    source = reader['decode'](stock_root / f"{spec['source']}.rgt").convert('RGBA')
    layer = Image.new('RGBA', source.size, (0, 0, 0, 0))
    for box in spec['boxes']:
        layer.paste(source.crop(tuple(box)), tuple(box[:2]))
    return layer


def fitted(master: Image.Image, box: list[int], size: int = 64, scale: int = 16, alpha_floor: int = 8) -> Image.Image:
    """The master's subject fitted into `box` of a size x size icon, anchored bottom left."""
    master = master.convert('RGBA')
    subject_box = master.getchannel('A').point(lambda v: 255 if v > alpha_floor else 0).getbbox()
    if subject_box is None:
        raise ValueError('the master is empty')
    subject = master.crop(subject_box)
    left, top, right, bottom = (value * scale for value in box)
    factor = min((right - left) / subject.width, (bottom - top) / subject.height)
    resized = (max(1, round(subject.width * factor)), max(1, round(subject.height * factor)))
    canvas = Image.new('RGBA', (size * scale, size * scale), (0, 0, 0, 0))
    canvas.alpha_composite(subject.resize(resized, Image.Resampling.LANCZOS), (left, bottom - resized[1]))
    return from_master(canvas, (size, size))
```

  In `scripts/export-upgrade-icons.py` delete its two copies, import them
  (`from rgt_icons import badge_layer, encode, fitted, reader`) and call `badge_layer(STOCK, icons['badge'])`.
  Run: `tools\art-venv\Scripts\python.exe scripts\export-upgrade-icons.py --check`. Expected:
  `"ok": true`, icons 4 (nothing changed).

- [x] **Step 2: The reference renders.** For each type with a `render`, and for the stock drop icon,
  decode the stock texture to a PNG in the scratchpad:
  `tools\art-venv\Scripts\python.exe scripts\preview-rgt.py reference\ui-originals\WW2Art\art\ui\ingame\<render>.rgt <scratchpad>\<id>-reference.png`
  (extract a missing one first with `python scripts\inspect-ui-assets.py --extract --pattern <path>`).

- [x] **Step 3: Ten Codex masters** with the `codex-imagegen` skill, one per type, saved as
  `design/hedgefire/squad-weapons/hedgefire_drop_<id>.png`, the prompt and the review in the `.json`
  beside it (the Replacement Depot form). Prompt, with `<weapon>` the type's noun and its army:

```text
Use case: stylized-concept
Asset type: master for a 64 x 64 game ability icon (Company of Heroes command card)
Primary request: Redraw the <weapon> of Image 1 alone, the same weapon at the same angle and in the same painted 3D render finish and colours, lying diagonally from the upper left to the lower right.
Input images: Image 1: the stock icon of this weapon (copy only the weapon; leave out its blue round badge and any fire, glow or background). Image 2: the stock drop icon of the same family (match its render style, lighting, outline and how much of the square the weapon fills).
Scene/backdrop: fully transparent background.
Composition: square, the weapon large and centred low; the top right quarter empty.
Constraints: no background, no glow, no badge, no text, no frame, no shadow plate, no hands.
```

  For the Boys rifle, the M1919 and the .50 cal (no stock render), Image 1 is the stock drop icon and
  the request describes the weapon: "a British Boys Mk I anti-tank rifle with its long barrel, muzzle
  brake and top magazine", "an American Browning M1919A4 machine gun on its low tripod", "an American
  Browning M2 .50 calibre heavy machine gun with its spade grips". Check each result at full size:
  the right weapon, the angle, the empty top right, no stray text; redo what fails (at most four
  tries each), and note the review in the `.json`.

- [x] **Step 4: Write `scripts/export-drop-icons.py`**

```python
"""Export the Drop icons from their Codex masters (docs/squad-weapons.md, "Icons and strings").

One master per drop type in design/hedgefire/squad-weapons/ (`hedgefire_drop_<id>.png`, its prompt and
review in the `.json` beside it). Settings: config/squad-weapons.json (`types`, `icons`). For each type
the master's subject is fitted into `icons.subject_box` (scripts/rgt_icons.py `fitted`), the stock drop
badge (`icons.badge`, the tan badge on its dark plate of the stock drop icon) is laid over it pixel for
pixel, and the stock drop icon is the RGT template, so size, DXT form and chunks stay stock.

    tools\\art-venv\\Scripts\\python.exe scripts\\export-drop-icons.py            export and verify
    tools\\art-venv\\Scripts\\python.exe scripts\\export-drop-icons.py --check    verify only
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys

from PIL import Image

from rgt_icons import badge_layer, encode, fitted, reader

KIT = Path(__file__).resolve().parents[1]
CONFIG = KIT / 'config/squad-weapons.json'
STOCK = KIT / 'reference/ui-originals/WW2Art/art/ui/ingame'
TARGET = KIT / 'workspace/Hedgefire/Data/art/ui/ingame/abilities'
REPORT = KIT / 'reports/drop-icons.json'


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def build(config: dict) -> list[dict]:
    icons = config['icons']
    badge = badge_layer(STOCK, icons['badge'])
    template = STOCK / f"{icons['template']}.rgt"
    built = []
    for kind in config['types']:
        name = f"hedgefire_drop_{kind['id']}"
        master = KIT / icons['masters'] / f'{name}.png'
        image = fitted(Image.open(master), icons['subject_box'])
        image.alpha_composite(badge)
        encoded, expected = encode(image, template)
        built.append({'type': kind['id'], 'master': master, 'template': template,
                      'target': TARGET / f'{name}.rgt', 'encoded': encoded, 'expected': expected})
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
    report = {
        'ok': not failures, 'design': 'docs/squad-weapons.md', 'settings': 'config/squad-weapons.json (icons)',
        'icons': [{'type': item['type'], 'master': item['master'].relative_to(KIT).as_posix(),
                   'master_sha256': sha(item['master'].read_bytes()),
                   'template': item['template'].relative_to(KIT).as_posix(),
                   'texture': item['target'].relative_to(KIT).as_posix(), 'texture_sha256': sha(item['encoded'])}
                  for item in built],
        'failures': failures,
    }
    if not args.check:
        REPORT.write_text(json.dumps(report, indent=1) + '\n', encoding='utf-8')
    print(json.dumps({'ok': report['ok'], 'icons': len(built), 'failures': failures}, indent=1))
    return 0 if not failures else 1


if __name__ == '__main__':
    sys.exit(main())
```

- [x] **Step 5: Export and look.** Run `tools\art-venv\Scripts\python.exe scripts\export-drop-icons.py`
  (expected `"ok": true`, icons 10), then decode the ten RGT files with `preview-rgt.py`, lay them
  beside the stock drop icon at 3x on one sheet and look: the badge whole and in place, no weapon
  under it, each weapon recognisable at 64 px. Fix a master or `subject_box` and export again until
  they read as one family. Add the row to `design/hedgefire/README.md`.

- [x] **Step 6: Deploy and commit**

```powershell
python scripts/manage.py deploy
python scripts/check-identity.py --tracked --git
git add scripts/rgt_icons.py scripts/export-upgrade-icons.py scripts/export-drop-icons.py design/hedgefire/squad-weapons design/hedgefire/README.md workspace/Hedgefire/Data/art/ui/ingame/abilities reports/drop-icons.json
git commit -m "feat: Drop icons in the stock drop icon's family"
```

### Task 6: The cards, and the AI watched

**Files:**
- Create: `tests/runtime/cases/ui_squad_weapons.scar`, `tests/runtime/cases/ai_squad_weapons.scar`

- [x] **Step 1: Write `tests/runtime/cases/ui_squad_weapons.scar`**

```lua
-- Case: what the player sees (docs/squad-weapons.md, "Verification", UI). Per tester race, one squad
-- at a time (the one before is destroyed, so the selection holds only the new one), selected, and
-- its panel captured: (a) the line squad holding an anti-tank and a machine-gun weapon (two Drop
-- buttons with their icons); (b) the same holding two anti-tank types (which one the shared cell
-- shows); (c) the squad's package bought to full strength (its button gone); for the British also
-- (d) Tommies after the sharpshooter (the companion in its place, Brens and rifle grenades gone).
-- Run: python scripts/run-runtime-test.py ui_squad_weapons --race <race>
if TZ_CASE_LOADED or not TZ_HARNESS_LOADED then return end
TZ_CASE_LOADED = true

local me = Game_GetLocalPlayer()
local race = Player_GetRaceName(me)
local LINE = {
	allies = {"sbps/races/allies/soldiers/rifleman_squad.lua", "upgrade/allies/items/allies_paratrooper_anti_tank_package.lua", "sbps/races/allies/soldiers/airborne_infantry.lua"},
	axis = {"sbps/races/axis/soldiers/grenadier_squad.lua", "upgrade/axis/items/axis_squad_item_panzerschreck.lua", "sbps/races/axis/soldiers/grenadier_squad.lua"},
	axis_panzer_elite = {"sbps/races/axis_panzer_elite/soldiers/panzer_grenadier_squad.lua", "upgrade/axis_pe/items/panzer_elite_squad_anti_tank_package.lua", "sbps/races/axis_panzer_elite/soldiers/panzer_grenadier_squad.lua"},
	allies_commonwealth = {"sbps/races/allies_commonwealth/soldiers/tommy_squad.lua", "upgrade/allies_cw/items/commonwealth_sgt_bren_package.lua", "sbps/races/allies_commonwealth/soldiers/tommy_squad.lua"},
}
local TECH = {axis = {"upgrade/axis/research/phase_2.lua", "upgrade/axis/research/phase_3.lua"}, axis_panzer_elite = {"upgrade/axis_pe/struktur_armaments_upgrade.lua"}}
local SI = function(name) return BP_GetSlotItemBlueprint("slot_item/" .. name .. ".lua") end
local line = LINE[race]
local sg = SGroup_Create("tz_swu_squad")
local steps = {}

local function squadOf() if SGroup_CountSpawned(sg) == 0 then return nil end return SGroup_GetSpawnedSquadAt(sg, 1) end
local function scene(name, blueprint, prepare)
	TZ_Append(steps, {
		{name = name .. ": spawn", wait = 1, run = function()
			SGroup_DestroyAllSquads(sg)
			Util_CreateSquads(me, sg, BP_GetSquadBlueprint(blueprint), TZ_NearStart(30, 0))
		end},
		{name = name .. ": prepare", wait = 1, run = function() prepare(squadOf()) end},
		{name = name .. ": select", wait = 2, run = function()
			Camera_FocusOnPosition(Squad_GetPosition(squadOf()), false)
			Misc_SelectSquad(squadOf(), true)
		end},
		{name = name .. ": capture", wait = 2, run = function() TZ_Capture(race .. "-" .. name) end},
	})
end

TZ_Append(steps, {
	{name = "setup", run = function()
		for i = 1, World_GetPlayerCount() do
			local player = World_GetPlayerAt(i)
			if player ~= me then AI_Enable(player, false) end
		end
		FOW_RevealAll()
		for _, upgrade in ipairs(TECH[race] or {}) do Cmd_InstantUpgrade(me, BP_GetUpgradeBlueprint(upgrade)) end
		Player_SetResource(me, RT_Munition, 5000)
		Player_SetResource(me, RT_Manpower, 5000)
	end},
})
scene("two-roles", line[1], function(squad) Squad_GiveSlotItem(squad, SI("allies_m9bazooka")) Squad_GiveSlotItem(squad, SI("axis_mg42")) end)
scene("two-anti-tank-types", line[1], function(squad) Squad_GiveSlotItem(squad, SI("allies_m9bazooka")) Squad_GiveSlotItem(squad, SI("axis_panzerschreck")) end)
scene("full", line[3], function(squad)
	for i = 1, 8 do Cmd_InstantUpgrade(sg, BP_GetUpgradeBlueprint(line[2])) end
end)
if race == "allies_commonwealth" then
	scene("companion", "sbps/races/allies_commonwealth/soldiers/tommy_squad.lua", function(squad)
		Cmd_InstantUpgrade(sg, BP_GetUpgradeBlueprint("upgrade/allies_cw/items/commonwealth_sgt_recon_team.lua"))
	end)
end
TZ_Append(steps, {{name = "end", wait = 2, run = function() TZ_Check("captures taken", true, "see the screens") end}})
TZ_Run(steps)
```

- [x] **Step 2: Run it for the four armies and look at every capture.** Expected: in "two-roles" a
  Drop button in each of the squad's two cells with the right icon; in "two-anti-tank-types" one
  anti-tank Drop button (record which type it shows: the spec's measurement 2); in "full" the
  package's button is gone; in "companion" the sharpshooter's button stands where it was and the Bren
  and rifle grenade buttons are gone (measurement 1). Record what was seen in the spec's measured
  table; a capture that shows a defect goes back to the task that owns it.

- [x] **Step 3: Write `tests/runtime/cases/ai_squad_weapons.scar`**

```lua
-- Case: the skirmish AI with lifted weapon limits (docs/squad-weapons.md, decision "unchanged, one
-- game watched"). The tester's side is handed to the AI (AI_Enable, logged whether it takes it) and
-- both AIs play for twelve game minutes; every minute each player's squads that hold items are
-- logged (blueprint, men, items). Nothing is checked but that the game ran; the log is the record.
-- Run: python scripts/run-runtime-test.py ai_squad_weapons --timeout 1200
if TZ_CASE_LOADED or not TZ_HARNESS_LOADED then return end
TZ_CASE_LOADED = true
TZ_WATCHDOG_SECONDS = 900

local me = Game_GetLocalPlayer()
local steps = {}
local function record(minute)
	for p = 1, World_GetPlayerCount() do
		local player = World_GetPlayerAt(p)
		local lines = {}
		SGroup_ForEach(Player_GetSquads(player), function(gid, idx, squad)
			local items = Squad_GetSlotItemCount(squad)
			if items > 0 then
				local blueprint = BP_GetName(Squad_GetBlueprint(squad))
				table.insert(lines, tostring(blueprint) .. " " .. Squad_Count(squad) .. "/" .. items)
			end
		end)
		TZ_Log("info", "minute " .. minute .. ", player " .. p .. " (" .. Player_GetRaceName(player) .. "): " .. table.concat(lines, "; "))
	end
end
TZ_Append(steps, {
	{name = "setup", run = function()
		local ok, problem = pcall(AI_Enable, me, true)
		TZ_Log("info", "AI_Enable(tester) " .. (ok and "called" or ("raised " .. tostring(problem))))
	end},
})
for minute = 1, 12 do
	table.insert(steps, {name = "minute " .. minute, wait = 60, run = function() record(minute) end})
end
TZ_Append(steps, {{name = "end", wait = 1, run = function() TZ_Check("the AI game ran", true, "see the info lines") end}})
TZ_Run(steps)
```

- [x] **Step 4: Run it once** (`--race axis --enemy-race allies --timeout 1200`). Read the log: what
  each AI bought and held; if `BP_GetName` or `Squad_GetBlueprint` raise, log the squad's game id
  instead and run again. Record a short summary in the spec ("Verified"): purchases far beyond the
  stock (for example every Grenadier with a Panzerschreck) are what the user asked to watch.

- [x] **Step 5: Commit**

```powershell
python scripts/check-identity.py --tracked --git
git add tests/runtime/cases/ui_squad_weapons.scar tests/runtime/cases/ai_squad_weapons.scar docs/squad-weapons.md
git commit -m "test: squad weapons cards and an AI game"
```

### Task 7: Documentation and the final checks

**Files:**
- Modify: `docs/squad-weapons.md` (status, "Verified (2026-12-01)"), `docs/changes.md`, `README.md`,
  `docs/blitzkrieg-architecture.md` (audit row), `docs/hedgefire-design.md` if it lists the features

- [x] **Step 1: `docs/changes.md`**, the first row of "Gameplay":

```markdown
| One special weapon per man of the full squad (picked up or bought) for all four armies' infantry; weapon packages can be bought again until the squad is full; a Drop button for each weapon type a squad holds puts those weapons on the ground for any squad to pick up | 2026-12-01 | next | [squad-weapons.md](squad-weapons.md) |
```

- [x] **Step 2: `README.md`**, after the base reinforcement paragraph: "Infantry squads hold one
  special weapon per man of the full squad, picked up or bought; weapon packages can be bought again
  until the squad is full, and a Drop button per weapon type puts those weapons on the ground for any
  squad to pick up. See `docs/squad-weapons.md`." Add `scripts/lib/squad-weapons.js` to the list of
  shared helpers ("the squad weapons layer, which every build that writes a squad file applies").

- [x] **Step 3: The architecture audit row** in `docs/blitzkrieg-architecture.md`:

```markdown
| Squad weapons (`docs/squad-weapons.md`) | Item slots and sizes, packages without their caps, one-of-three requirements, companion upgrades (data); Drop buttons that add a marker upgrade, hidden removal abilities, and one SCAR rule in `scarutil.scar` that places the ground weapons as the stock Villers-Bocage drop does | 1, 2 and 3 | Aligned; passed in game with all four armies |
```

- [x] **Step 4: The spec.** Status: "built and verified on 2026-12-01". Add "## Verified (2026-12-01)"
  with every case, army, check count and run id, the measurements of the UI case, and the AI summary.

- [ ] **Step 5: The whole set, once.**

```powershell
node scripts/build-veterancy.js --check
node scripts/build-garrison-repair.js --check
node scripts/build-elite-mortar.js --check
node scripts/build-base-reinforcement.js --check
node scripts/build-squad-weapons.js --check
tools\art-venv\Scripts\python.exe scripts\export-upgrade-icons.py --check
tools\art-venv\Scripts\python.exe scripts\export-drop-icons.py --check
node scripts/verify-toolchain.js
cd scripts; python -m unittest test-manage; cd ..
python scripts/manage.py check
python scripts/run-runtime-test.py --boots 20
```

  Expected: every check `"ok": true`, the unit tests pass, 20 starts without a crash.

  Run on 2026-12-01: every build and icon check `"ok": true`, the toolchain rebuilt every stock file,
  the engine module tests and the 14 `test-manage` tests passed, `manage.py check` ok. The 20 starts
  are still to run: when this step came, a copy of the game not started by the harness was open
  (`RelicCOH.exe -dev`), and the harness never runs beside the owner's game. The 5 starts of
  Task 4 (`20261201T130954Z`) had no crash; this feature changes no building file.

- [x] **Step 6: Commit**

```powershell
python scripts/check-identity.py --tracked --git
git add docs/squad-weapons.md docs/changes.md README.md docs/blitzkrieg-architecture.md docs/plans/2026-12-01-squad-weapons.md
git commit -m "docs: squad weapons built and verified"
```

## Self-review notes

- Spec coverage: capacity (Task 3 items and layer, Task 4 builds), repeat purchases with caps lifted,
  companions, one-of-three and one minesweeper (Task 3), Drop buttons, marks, removal and the rule
  (Task 3), cells (layer), icons (Task 5), strings (Task 3), every verification line (Tasks 4 and 6),
  the AI decision (Task 6), docs (Task 7).
- Names used across tasks: `layer.apply/strip/inScope/fullStrength/cellsFor/fileData`,
  `abilityRelative(type, cell)` = `abilities/hedgefire_drop_<type>_<cell>.rgd`,
  `removalRelative(item)` = `abilities/hedgefire_drop_remove_<item>.rgd`,
  `markRelative(type)` = `upgrade/hedgefire_drop_order_<type>.rgd`,
  `companionRelative(pkg)` = `<folder>/hedgefire_<package>_more.rgd`; the cases use the same paths.
