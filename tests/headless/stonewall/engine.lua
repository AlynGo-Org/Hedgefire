-- A stand-in for the game's engine, enough for the Stonewall scripts (docs/stonewall.md): players with resources and a population cap,
-- squads that walk and fight in a coarse way, buildings that fall, rules, events, objectives. One step is one second.
-- Every function checks the kinds of its arguments as the engine does, where a wrong one ends the match: a wrong call is a failure of
-- the test even inside a pcall (Engine.fatal). Run by run.lua with a Lua 5.0 interpreter (scripts/test-stonewall.py).

Engine = {time = 0, fatals = {}, squads = {}, entities = {}, next_id = 100, rules = {}, events = {}, log = {}, blips = 0, cues = 0, casts = {}, seed = 1}

local function kind(value) return type(value) == "table" and value.__kind or type(value) end
function Engine.fatal(message)
	if table.getn(Engine.fatals) < 40 then table.insert(Engine.fatals, message .. " | " .. string.gsub(debug.traceback("", 3), "\n%s*", " < ")) end
	error(message, 0)
end
local function need(name, position, value, ...)
	for i = 1, table.getn(arg) do
		if kind(value) == arg[i] or (arg[i] == "nil" and value == nil) then return end
	end
	Engine.fatal(name .. ": argument " .. position .. " is a " .. kind(value) .. " (" .. tostring(value) .. "), not " .. table.concat(arg, " or "))
end
local function checked(name, kinds, action)
	_G[name] = function(...)
		if table.getn(arg) > table.getn(kinds) then Engine.fatal(name .. ": " .. table.getn(arg) .. " arguments, takes " .. table.getn(kinds)) end
		for i = 1, table.getn(kinds) do
			local accepted = kinds[i]
			if type(accepted) == "string" then accepted = {accepted} end
			need(name, i, arg[i], unpack(accepted))
		end
		return action(unpack(arg, 1, table.getn(kinds)))
	end
end
local real_unpack = unpack
function unpack(list, first, last)
	if first == nil then return real_unpack(list) end
	local function rest(i) if i > last then return end return list[i], rest(i + 1) end
	return rest(first)
end

-- Constants the scripts use: any other name is an error of the script (see the end).
RT_Manpower, RT_Munition, RT_Fuel, RT_Action = 1, 2, 3, 4
ITEM_REMOVED, ITEM_DEFAULT, ITEM_LOCKED, ITEM_UNLOCKED = 0, 1, 2, 3
MAT_Player, MAT_EntityType, MUT_Addition, MUT_Multiplication = "player", "entity type", "add", "multiply"
OT_Primary, OT_Secondary, COUNT_DOWN, ANY, ALL, CT_Personnel, GE_SquadKilled = 1, 2, 1, false, true, 1, "killed"
BT_AttackHerePing, BT_DefendHerePing, BT_CombatPing, BT_GeneralPing, BT_ObjectivePrimary, BT_UI_Strong_AbilityBtn = 1, 2, 3, 4, 5, 6
CUE = {NORMAL = {}}

-- The mod's own modules the mode speaks to (the smart retreat, the orders for computer players), as empty as it needs them.
Hedgefire_SmartRetreat, Hedgefire_AIOrders = {}, {of = {}}
function Hedgefire_AIOrders_Init(mode) if mode ~= true or Hedgefire_AIOrders.running then Engine.fatal("Hedgefire_AIOrders_Init: " .. tostring(mode)) end Hedgefire_AIOrders.running = true end

local function vehicle(file) return string.find(file, "/vehicles/") ~= nil and not string.find(file, "_at_squad") and not string.find(file, "pak") and not string.find(file, "nebel") and not string.find(file, "howitzer") and not string.find(file, "leig") and not string.find(file, "pounder") end
local function strength(file)
	local cost = HedgefireSW_Data.waves.kinds[file]
	if cost ~= nil then return cost.cost end
	for _, side in pairs(HedgefireSW_Data.sides) do for i = 1, table.getn(side.units) do if side.units[i].squad == file then return math.max(1, side.units[i].manpower / 45) end end end
	return 2
end

-- --- Blueprints, places --------------------------------------------------------------------------------
local function blueprint(name, what)
	checked(name, {"string"}, function(file)
		if string.find(file, "\\") then Engine.fatal(name .. ": " .. file) end
		return {__kind = "blueprint", what = what, name = file}
	end)
end
function World_GetWidth() return 400 end
function World_GetLength() return 400 end
checked("BP_GetID", {"blueprint"}, function(bp) return bp.name end)
blueprint("BP_GetSquadBlueprint", "squad") blueprint("BP_GetEntityBlueprint", "entity") blueprint("BP_GetUpgradeBlueprint", "upgrade") blueprint("BP_GetAbilityBlueprint", "ability")
local function bp(name, value, what) need(name, "blueprint", value, "blueprint") if value.what ~= what then Engine.fatal(name .. ": a blueprint of a " .. value.what .. ", not of a " .. what .. ": " .. value.name) end end
checked("World_GetHeightAt", {"number", "number"}, function() return 10 end)
checked("World_Pos", {"number", "number", "number"}, function(x, y, z)
	if x ~= x or z ~= z or math.abs(x) > 2000 or math.abs(z) > 2000 then Engine.fatal("World_Pos: " .. tostring(x) .. ", " .. tostring(z)) end
	return {__kind = "place", x = x, y = y, z = z}
end)
checked("World_GetRand", {"number", "number"}, function(from, to)
	if from > to or math.floor(from) ~= from or math.floor(to) ~= to then Engine.fatal("World_GetRand: " .. from .. " to " .. to) end
	return math.random(from, to)
end)
checked("World_GetGameTime", {}, function() return Engine.time end)
checked("World_GetPlayerCount", {}, function() return table.getn(Engine.players) end)
checked("World_GetPlayerAt", {"number"}, function(i) return Engine.players[i] end)
checked("World_SetTeamWin", {"number", "string"}, function(team) Engine.winner = team end)

-- --- Players --------------------------------------------------------------------------------------------
checked("Game_GetLocalPlayer", {}, function() return Engine.players[1] end)
checked("Player_IsHuman", {"player"}, function(p) return p.human end)
checked("Player_GetTeam", {"player"}, function(p) return p.team end)
checked("Player_GetRaceName", {"player"}, function(p) return p.race end)
checked("Player_GetResource", {"player", "number"}, function(p, kind_) return p.has[kind_] or 0 end)
checked("Player_SetResource", {"player", "number", "number"}, function(p, kind_, value) p.has[kind_] = value end)
checked("Player_AddResource", {"player", "number", "number"}, function(p, kind_, value)
	p.has[kind_] = (p.has[kind_] or 0) + value
	if value > 0 then p.earned[kind_] = (p.earned[kind_] or 0) + value end
	if p.has[kind_] < -0.01 then Engine.fatal("Player_AddResource: below nothing") end
end)
checked("Player_GetResourceRate", {"player", "number"}, function(p, kind_) return kind_ == RT_Manpower and 4.6 or 0 end)
-- A rate: the engine's own and what is added, times every factor, paid eight times a second (measured in the game, 20261226T023030Z).
function Engine.rate(p) p.rate = p.rate or {[RT_Manpower] = {1.875 / 8, 1}, [RT_Munition] = {0, 1}, [RT_Fuel] = {0, 1}, [RT_Action] = {0, 1}} return p.rate end
checked("Modify_PlayerResourceRate", {"player", "number", "number", {"string", "nil"}}, function(p, kind_, value, how)
	Engine.rate(p)
	if how == MUT_Addition then p.rate[kind_][1] = p.rate[kind_][1] + value else p.rate[kind_][2] = p.rate[kind_][2] * value end
	return {{__kind = "modifier", undo = how == MUT_Addition and function() p.rate[kind_][1] = p.rate[kind_][1] - value end or nil}}
end)
checked("Modify_Upkeep", {"player", "number"}, function() return {{__kind = "modifier"}} end)
checked("Modify_PlayerSightRadius", {"player", "number"}, function() Engine.sight = (Engine.sight or 0) + 1 return {{__kind = "modifier", undo = function() Engine.sight = Engine.sight - 1 end}} end)
checked("Modifier_Create", {"string", "string", "string", "boolean", "number", "string"}, function(a, name, math_, exclusive, value, target)
	if a == MAT_Player then if not string.find(name, "^modifiers\\income_") or target ~= "" then Engine.fatal("Modifier_Create: " .. name .. " " .. target) end return {__kind = "modifier"} end
	if not string.find(target, "^ebps\\") then Engine.fatal("Modifier_Create: " .. target) end
	return {__kind = "modifier", name = name, math_ = math_, value = value, target = target}
end)
checked("Modifier_ApplyToPlayer", {"modifier", "player"}, function(m, p) p.modifiers = (p.modifiers or 0) + 1 return m end)
checked("Modifier_Remove", {"table"}, function(m) if m[1].undo == nil then Engine.fatal("Modifier_Remove: removed twice, or no such modifier") end m[1].undo() m[1].undo = nil end)
checked("Player_SetPopCapOverride", {"player", "number"}, function(p, cap) p.cap = cap end)
checked("Player_GetCurrentPopulation", {"player", "number"}, function(p) local n = 0 for i = 1, table.getn(Engine.squads) do local s = Engine.squads[i] if s.owner == p then n = n + s.population end end return n end)
checked("Player_CompleteUpgrade", {"player", "blueprint"}, function(p, u) bp("Player_CompleteUpgrade", u, "upgrade") p.upgrades[u.name] = true end)
checked("Player_HasUpgrade", {"player", "blueprint"}, function(p, u) bp("Player_HasUpgrade", u, "upgrade") return p.upgrades[u.name] == true end)
checked("Player_SetUpgradeAvailability", {"player", "blueprint", "number"}, function(p, u, how) bp("Player_SetUpgradeAvailability", u, "upgrade") p.available[u.name] = how end)
checked("Player_SetEntityProductionAvailability", {"player", "blueprint", "number"}, function(p, u) bp("Player_SetEntityProductionAvailability", u, "entity") end)
checked("Player_SetSquadProductionAvailability", {"player", "blueprint", "number"}, function(p, s) bp("Player_SetSquadProductionAvailability", s, "squad") end)
checked("Player_SetConstructionMenuAvailability", {"player", "string", "number"}, function() end)
checked("Player_AddAbility", {"player", "blueprint"}, function(p, a) bp("Player_AddAbility", a, "ability") p.abilities[a.name] = true end)
checked("Player_SetAbilityAvailability", {"player", "blueprint", "number"}, function(p, a, how) bp("Player_SetAbilityAvailability", a, "ability") if p.abilities[a.name] == nil then Engine.fatal("Player_SetAbilityAvailability: does not have " .. a.name) end p.abilities[a.name] = how ~= ITEM_REMOVED end)
checked("Player_CanSeePosition", {"player", "place"}, function(p, place) return math.abs(place.x) < 120 and math.abs(place.z) < 120 end)
-- A person has no computer of his own until his connection ends (`gone`); then there is one, switched off, and all machines call him a computer
-- once it is on (the LAN runs of 2026-12-26).
checked("AI_Enable", {"player", "boolean"}, function(p, on)
	if p.human and not p.gone then return end
	p.ai = on
	if on then p.human = false end
end)
checked("AI_IsEnabled", {"player"}, function(p) return p.ai == true end)
checked("Player_GetSquads", {"player"}, function(p)
	local group = {__kind = "sgroup", list = {}}
	for i = 1, table.getn(Engine.squads) do if Engine.squads[i].owner == p then table.insert(group.list, Engine.squads[i]) end end
	return group
end)
checked("Player_OwnsEGroup", {"player", "egroup", "boolean"}, function(p, group) for i = 1, table.getn(group.list) do if group.list[i].owner == p then return true end end return false end)

-- --- Squads and groups -------------------------------------------------------------------------------------
local function new_id() Engine.next_id = Engine.next_id + 1 return Engine.next_id end
function Engine.make(owner, file, x, z)
	local power = strength(file)
	local population = vehicle(file) and 6 or 4
	if owner.team == Engine.defending and not string.find(file, "hedgefire_sw") then power = math.max(power, 2) end
	local squad = {__kind = "squad", id = new_id(), owner = owner, file = file, x = x, z = z, health = 1, power = power, vehicle = vehicle(file), population = population, speed = vehicle(file) and 6 or 3}
	table.insert(Engine.squads, squad)
	if table.getn(Engine.squads) > (Engine.most or 0) then Engine.most = table.getn(Engine.squads) end
	return squad
end
SGroup_CreateIfNotFound = function(name) need("SGroup_CreateIfNotFound", 1, name, "string") Engine.groups = Engine.groups or {} Engine.groups[name] = Engine.groups[name] or {__kind = "sgroup", list = {}} return Engine.groups[name] end
EGroup_CreateIfNotFound = function(name) need("EGroup_CreateIfNotFound", 1, name, "string") Engine.groups = Engine.groups or {} Engine.groups[name] = Engine.groups[name] or {__kind = "egroup", list = {}} return Engine.groups[name] end
local function living(group) for i = table.getn(group.list), 1, -1 do if group.list[i].dead then table.remove(group.list, i) end end return group.list end
checked("SGroup_Clear", {"sgroup"}, function(g) g.list = {} end)
checked("SGroup_Add", {"sgroup", "squad"}, function(g, s) if s.dead then Engine.fatal("SGroup_Add: a dead squad") end table.insert(g.list, s) end)
checked("SGroup_CountSpawned", {"sgroup"}, function(g) return table.getn(living(g)) end)
checked("SGroup_GetSpawnedSquadAt", {"sgroup", "number"}, function(g, i) if g.list[i] == nil then Engine.fatal("SGroup_GetSpawnedSquadAt: " .. i .. " of " .. table.getn(g.list)) end return g.list[i] end)
checked("SGroup_SetSelectable", {"sgroup", "boolean"}, function() end)
checked("SGroup_SetInvulnerable", {"sgroup", {"boolean", "number"}, {"number", "nil"}}, function(g, on) for i = 1, table.getn(living(g)) do g.list[i].safe = on ~= false end end)
checked("SGroup_DestroyAllSquads", {"sgroup"}, function(g) for i = 1, table.getn(g.list) do g.list[i].dead = true end end)
checked("Squad_Destroy", {"squad"}, function(s) s.dead = true end)
checked("Squad_Count", {"squad"}, function(s) return s.dead and 0 or 4 end)
checked("Squad_GetBlueprint", {"squad"}, function(s) return {__kind = "blueprint", name = s.file} end)
checked("Squad_GetGameID", {"squad"}, function(s) return s.id end)
checked("Squad_GetPosition", {"squad"}, function(s) return World_Pos(s.x, 10, s.z) end)
checked("Squad_GetPlayerOwner", {"squad"}, function(s) return s.owner end)
checked("Squad_GetHealthPercentage", {"squad"}, function(s) return s.health end)
checked("Squad_IsRetreating", {"squad"}, function() return false end)
checked("Squad_IsAttacking", {"squad", "number"}, function(s) return s.fighting == true end)
checked("Squad_IsInHoldEntity", {"squad"}, function(s) return s.inside ~= nil end)
checked("Squad_HasTeamWeapon", {"squad"}, function(s) return string.find(s.file, "machine_gun") ~= nil or string.find(s.file, "mortar") ~= nil end)
checked("Squad_EntityAt", {"squad", "number"}, function(s, i) if i ~= 0 then Engine.fatal("Squad_EntityAt: counts from 0") end return {__kind = "entity", squad = s} end)
checked("Entity_IsVehicle", {"entity"}, function(e) return e.squad ~= nil and e.squad.vehicle end)
checked("Entity_SupportsDemolition", {"entity"}, function(e) return e.town == true end)
checked("EGroup_DeSpawn", {"egroup"}, function(g) for i = 1, table.getn(g.list) do g.list[i].outside = true end end)
checked("EGroup_IsEmpty", {"egroup"}, function(g) return table.getn(living(g)) == 0 end)
checked("EGroup_GetPosition", {"egroup"}, function(g) return World_Pos(g.list[1].x, 10, g.list[1].z) end)
checked("EGroup_GetSpawnedEntityAt", {"egroup", "number"}, function(g, i) if g.list[i] == nil then Engine.fatal("EGroup_GetSpawnedEntityAt: " .. i) end return g.list[i] end)
checked("EGroup_GetAvgHealth", {"egroup"}, function(g) return table.getn(living(g)) == 0 and 0 or g.list[1].health end)
checked("EGroup_SetAvgHealth", {"egroup", "number"}, function(g, value) if value < 0 or value > 1 then Engine.fatal("EGroup_SetAvgHealth: " .. value) end for i = 1, table.getn(living(g)) do g.list[i].health = value end end)
checked("EGroup_IsUnderAttack", {"egroup", "boolean", "number"}, function(g) return table.getn(living(g)) > 0 and Engine.time - (g.list[1].hit or -99) < 3 end)
checked("EGroup_InstantCaptureStrategicPoint", {"egroup", "player"}, function() end)
checked("EGroup_SetInvulnerable", {"egroup", "boolean", {"number", "nil"}}, function() end)
checked("EGroup_DestroyAllEntities", {"egroup"}, function(g) for i = 1, table.getn(g.list) do g.list[i].dead = true end end)
checked("Util_CreateEntities", {{"player", "nil"}, "egroup", "blueprint", "place", "number", {"place", "nil"}}, function(p, g, b, place)
	bp("Util_CreateEntities", b, "entity")
	local entity = {__kind = "entity", owner = p, x = place.x, z = place.z, health = 1, toughness = 60, town = true, file = b.name}
	table.insert(Engine.entities, entity) table.insert(g.list, entity)
end)
checked("Util_CreateSquads", {"player", {"sgroup", "nil"}, "blueprint", "place", "nil", "number", "nil", "nil", "nil", "nil", {"place", "nil"}}, function(p, g, b, place, _, count)
	bp("Util_CreateSquads", b, "squad")
	for i = 1, count do local squad = Engine.make(p, b.name, place.x, place.z) if g ~= nil then table.insert(g.list, squad) end end
end)
checked("Util_Paradrop", {"player", "sgroup", "blueprint", "place", "number"}, function(p, g, b, place, count) bp("Util_Paradrop", b, "squad") for i = 1, count do table.insert(g.list, Engine.make(p, b.name, place.x, place.z)) end end)

-- --- Orders ----------------------------------------------------------------------------------------------------
local function order(name, group, action)
	need(name, 1, group, "sgroup")
	local list = living(group)
	if table.getn(list) == 0 then Engine.empty = (Engine.empty or 0) + 1 end
	for i = 1, table.getn(list) do list[i].inside = nil list[i].target = nil action(list[i]) end
end
checked("Cmd_AttackMove", {"sgroup", "place"}, function(g, place) order("Cmd_AttackMove", g, function(s) s.goto_ = place s.fights = true end) end)
checked("Cmd_Move", {"sgroup", "place", {"boolean", "nil"}, "nil", {"place", "nil"}}, function(g, place) order("Cmd_Move", g, function(s) s.goto_ = place s.fights = false end) end)
checked("Cmd_Attack", {"sgroup", "egroup"}, function(g, target) if table.getn(living(target)) == 0 then Engine.fatal("Cmd_Attack: nothing there") end order("Cmd_Attack", g, function(s) s.target = target.list[1] end) end)
checked("Cmd_Garrison", {"sgroup", "egroup"}, function(g, target) order("Cmd_Garrison", g, function(s) s.goto_ = World_Pos(target.list[1].x, 10, target.list[1].z) s.enters = target.list[1] end) end)
checked("Cmd_InstantUpgrade", {"egroup", "blueprint", "number"}, function(g, u) bp("Cmd_InstantUpgrade", u, "upgrade") Engine.converted = (Engine.converted or 0) + 1 end)
checked("Cmd_SetDemolitions", {"sgroup", "egroup", "boolean"}, function(g, target) order("Cmd_SetDemolitions", g, function() end) target.list[1].charges = true end)
checked("Cmd_DetonateDemolitions", {"player", "egroup"}, function(p, target) local e = target.list[1] if e.charges then e.charges = nil e.health = e.health - 0.7 Engine.blown = (Engine.blown or 0) + 1 if e.health <= 0 then e.dead = true end end end)
checked("Cmd_Ability", {{"player", "sgroup"}, "blueprint", {"place", "sgroup", "egroup"}, {"place", "nil"}, {"boolean", "nil"}}, function(user, ability, target)
	bp("Cmd_Ability", ability, "ability")
	Engine.casts[ability.name] = (Engine.casts[ability.name] or 0) + 1
	if kind(target) == "place" then
		local team = kind(user) == "player" and user.team or (living(user)[1] and living(user)[1].owner.team)
		if string.find(ability.name, "single_") or string.find(ability.name, "barrage") then
			for i = 1, table.getn(Engine.squads) do local s = Engine.squads[i] if not s.dead and s.owner.team ~= team and math.abs(s.x - target.x) + math.abs(s.z - target.z) < 10 then Engine.hurt(s, 0.35 / s.power) end end
		end
	end
end)

-- --- What only shows -----------------------------------------------------------------------------------------------
local function shows(name, kinds, count) checked(name, kinds, function() if count then Engine[count] = (Engine[count] or 0) + 1 end return 1 end) end
shows("UI_CreateMinimapBlip", {"place", "number", "number"}, "blips")
checked("UI_FlashAbilityButton", {"blueprint", "boolean", "number"}, function() Engine.flashing = (Engine.flashing or 0) + 1 return Engine.flashing end)
shows("UI_StopFlashing", {"number"}) shows("UI_EnableResourceTypeKicker", {"number", "boolean"})
shows("FOW_RevealArea", {"place", "number", "number"}) shows("Game_FadeToBlack", {"boolean", "number"}) shows("Game_LoadAtmosphere", {"string", "number"}, "weathers")
shows("Util_MissionTitle", {{"number", "text"}}, "titles")
shows("EventCue_Create", {"table", {"number", "text"}, {"number", "text"}, "place", "nil", "nil", "number"}, "cues")
checked("Loc_ConvertNumber", {"number"}, function(value) return {__kind = "text", value = value} end)
Loc_FormatText = function(id, ...) need("Loc_FormatText", 1, id, "number") for i = 1, table.getn(arg) do need("Loc_FormatText", i + 1, arg[i], "number", "text") end return {__kind = "text", id = id} end
checked("Objective_Register", {"table"}, function(o) for _, name in ipairs({"SetupUI", "OnStart", "OnComplete", "OnFail"}) do if type(o[name]) ~= "function" then Engine.fatal("Objective_Register: no " .. name) end end if math.mod(o.Title, 2) ~= 0 or math.mod(o.Description, 2) ~= 0 then Engine.fatal("Objective_Register: an odd string id " .. o.Title) end o.registered = true end)
checked("Objective_Start", {"table", {"boolean", "nil"}}, function(o) if not o.registered then Engine.fatal("Objective_Start: not registered") end o.on = true end)
checked("Objective_Complete", {"table", {"boolean", "nil"}}, function(o) o.on = false end)
checked("Objective_Fail", {"table", {"boolean", "nil"}}, function(o) o.on = false end)
checked("Objective_StartTimer", {"table", "number", "number", {"number", "nil"}}, function(o) if not o.on then Engine.fatal("Objective_StartTimer: not started") end end)
checked("Objective_StopTimer", {"table"}, function() end)

-- --- Rules, events, one second --------------------------------------------------------------------------------------------
checked("Rule_AddOneShot", {"function", "number"}, function(f, delay) table.insert(Engine.rules, {f = f, at = Engine.time + delay, once = true}) end)
checked("Rule_AddInterval", {"function", "number"}, function(f, every) table.insert(Engine.rules, {f = f, at = Engine.time + every, every = every}) end)
checked("Scar_AddInit", {"function"}, function(f) Engine.init = f end)
function Engine.hurt(squad, part)
	if squad.safe and squad.health - part < 0.35 then return end
	squad.health = squad.health - part
	if squad.health <= 0 and not squad.dead then
		squad.dead = true
		local events = squad.owner.events or {}
		for i = 1, table.getn(events) do events[i](squad) end
	end
end
local function near(squad, radius)
	local best, far = nil, radius
	for i = 1, table.getn(Engine.squads) do
		local other = Engine.squads[i]
		if not other.dead and other.owner.team ~= squad.owner.team then
			local d = math.sqrt((other.x - squad.x) * (other.x - squad.x) + (other.z - squad.z) * (other.z - squad.z))
			if d < far then best, far = other, d end
		end
	end
	return best
end
function Engine.step()
	Engine.time = Engine.time + 1
	for i = 1, table.getn(Engine.players) do
		local p = Engine.players[i]
		for kind_, rate in pairs(Engine.rate(p)) do Player_AddResource(p, kind_, rate[1] * rate[2] * 8) end
	end
	for i = table.getn(Engine.rules), 1, -1 do
		local rule = Engine.rules[i]
		if rule.at <= Engine.time then
			if rule.once then table.remove(Engine.rules, i) else rule.at = Engine.time + rule.every end
			rule.f()
		end
	end
	for i = 1, table.getn(Engine.squads) do
		local s = Engine.squads[i]
		if not s.dead then
			-- Each squad looks for an enemy every third second: a match of an hour takes seconds.
			local reach = s.vehicle and 38 or 30
			local foe = s.foe
			if foe ~= nil and (foe.dead or (foe.x - s.x) * (foe.x - s.x) + (foe.z - s.z) * (foe.z - s.z) > reach * reach) then foe = nil end
			if foe == nil and math.mod(Engine.time + s.id, 3) == 0 then foe = near(s, reach) end
			s.foe = foe
			s.fighting = foe ~= nil
			if foe ~= nil then Engine.hurt(foe, 0.035 * s.power * (s.inside and 1.4 or 1) * (s.owner.skill or 1) / foe.power) end
			if s.target ~= nil and s.target.dead then s.target = nil end
			local goal = s.target ~= nil and s.target or s.goto_
			if goal ~= nil and s.inside == nil and not (foe ~= nil and (s.fights or s.owner.human)) then
				local x, z = goal.x - s.x, goal.z - s.z
				local d = math.sqrt(x * x + z * z)
				local stop = s.target ~= nil and 25 or 1
				if d > stop then local step = math.min(s.speed, d) s.x, s.z = s.x + x * step / d, s.z + z * step / d
				elseif s.target ~= nil then s.target.hit = Engine.time s.target.health = s.target.health - 0.0012 * s.power if s.target.health <= 0 then s.target.dead = true end
				elseif s.enters ~= nil then s.inside = s.enters s.enters = nil if s.inside.owner == nil then s.inside.owner = s.owner end end
			end
		end
	end
	for i = table.getn(Engine.squads), 1, -1 do if Engine.squads[i].dead then table.remove(Engine.squads, i) end end
end

print_real = print
print = function(...) local line = "" for i = 1, table.getn(arg) do line = line .. (i > 1 and "\t" or "") .. tostring(arg[i]) end table.insert(Engine.log, "[" .. Engine.time .. "] " .. line) end
import = function(name) local f, problem = loadfile(Engine.folder .. "/" .. name) if f == nil then error(problem, 0) end f() end
-- A name nobody gave is an error, as it is a nil in the game.
setmetatable(_G, {__index = function(_, name) if Engine.optional ~= nil and string.find(name, Engine.optional) then return nil end if Engine.strict then Engine.fatal("no such name: " .. tostring(name)) end return nil end})
