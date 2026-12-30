-- run.lua FOLDER RACE PLAYERS HUMANS WAVES ENDING STYLE ENEMIES EVENTS SEED SKILL : one match of the Stonewall scripts against engine.lua.
-- A player "human" here buys and garrisons by a simple habit, presses his buttons now and then, and holds the middle of the town.
-- Where three or more people play, the connection of the last one ends in the tenth minute: the mode has to switch his computer on and to go on
-- buying for him. Where four play, the headquarters of the second falls in the twentieth: the enemy counts him no more.
local here = string.gsub(arg[0], "[^/\\]*$", "")
dofile(here .. "engine.lua")
local a = arg
Engine.folder = a[1]
local race, players, humans = a[2], tonumber(a[3]), tonumber(a[4])
math.randomseed(tonumber(a[10]))
for i = 1, 5 do math.random(1, 100) end
Engine.optional = "^Setup_GetHedgefireStonewall"
local function player(name, team, human) return {__kind = "player", race = name, team = team, human = human, has = {0, 0, 0, 0}, earned = {0, 0, 0, 0}, upgrades = {}, available = {}, abilities = {}, skill = 1} end
Engine.players, Engine.defending = {}, 0
for i = 1, players do table.insert(Engine.players, player(race, 0, i <= humans)) end
for i = 1, players do Engine.players[i].skill = tonumber(a[11] or "1.3") end
table.insert(Engine.players, player(race == "allies" and "axis" or "allies", 1, false))
HedgefireSW_Override = {waves = tonumber(a[5]), ending = tonumber(a[6]), style = tonumber(a[7]), enemies = tonumber(a[8]), events = tonumber(a[9])}
local function building(name, x, z) local g = EGroup_CreateIfNotFound(name) table.insert(g.list, {__kind = "entity", x = x, z = z, health = 1, town = true}) return g end
function HedgefireSW_MapData()
	return {name = "headless", centre = {0, 0}, radius = 68, control = building("control", 0, 0), night = "data:night.aps", day = "data:day.aps",
		headquarters = {{20, 20}, {-20, 20}, {-20, -20}, {20, -20}},
		clear = building("clear", 5, 5), bridges = building("bridges", 90, 90),
		buildings = {bank = {40, 0, look = {0, 1}}, manor = building("manor", -40, 0), church = building("church", 0, 40), garage = building("garage", 0, -40)},
		ways = {{points = {{180, 0}, {110, 5}, {60, 10}}}, {points = {{120, 170}, {80, 100}, {45, 45}}}, {points = {{-10, 180}, {0, 110}, {5, 60}}}, {points = {{-180, 20}, {-110, 10}, {-60, 0}}}, {points = {{-130, -170}, {-90, -100}, {-45, -45}}}, {points = {{20, -180}, {10, -110}, {0, -60}}}}}
end
Engine.strict = true
import("hedgefire_stonewall.scar")
HedgefireSW_Init()
local SW = HedgefireSW
local pressed = {}
local function press(player_, id, seat)
	if player_.abilities["abilities/hedgefire_sw_" .. id .. "_" .. seat .. ".lua"] then _G["HedgefireSW_Press_" .. id .. "_" .. seat]() pressed[id] = (pressed[id] or 0) + 1 end
end
local function habit(seat)
	local record = SW.players[seat]
	local id = record.id
	if SW.time == 5 + seat then id.upgrades[record.side.roles[({"engineer", "gunner", "armor", "medic"})[math.mod(seat + tonumber(a[10]), 4) + 1]].file] = true end
	if record.role == nil or record.fallen then return end
	if math.mod(SW.time, 4) == 0 then
		local function pay(manpower, fuel) if id.has[1] < manpower or id.has[3] < (fuel or 0) then return false end id.has[1] = id.has[1] - manpower id.has[3] = id.has[3] - (fuel or 0) return true end
		local population = Player_GetCurrentPopulation(id, CT_Personnel)
		local names = {"infantry", "support", "vehicles", "armor"}
		local line = names[math.mod(math.floor(SW.time / 60) + seat, 4) + 1]
		local step = record.steps[line] + 1
		if population > record.cap - 6 and record.capacity < HedgefireSW_Data.capacity.steps[SW.count] then
			if pay(HedgefireSW_Data.capacity.prices[record.capacity + 1]) then id.upgrades[record.side.lines.capacity.files[record.capacity + 1]] = true end
		elseif step <= 5 and math.mod(SW.time, 60) < 30 and SW.wave.number * 1.2 > step * 2 then
			if pay(record.side.lines[line].prices[step]) then id.upgrades[record.side.lines[line].files[step]] = true end
		else
			local open = {}
			for i = 1, table.getn(record.side.units) do local u = record.side.units[i] if (u.line == nil or record.steps[u.line] >= u.step) and population + u.population <= record.cap then table.insert(open, u) end end
			if table.getn(open) > 0 then
				local u = open[math.random(math.max(1, table.getn(open) - 12), table.getn(open))]
				if pay(u.manpower, u.fuel) then local s = Engine.make(id, u.squad, record.home[1], record.home[2]) s.goto_ = World_Pos(math.random(-45, 45), 10, math.random(-45, 45)) s.fights = true end
			end
		end
	end
	if SW.time == 20 + seat * 3 then
		for i = 1, table.getn(SW.town) do local s = Player_GetSquads(id) if s.list[1] ~= nil and SW.town[i].group.list[1] ~= nil and SW.town[i].group.list[1].owner == nil and math.mod(i, SW.count) == math.mod(seat, SW.count) then Cmd_Garrison({__kind = "sgroup", list = {s.list[1]}}, SW.town[i].group) s = nil end end
	end
	for i = 1, table.getn(SW.town) do if SW.time == 30 + i * 10 and SW.town[i].group.list[1] ~= nil and SW.town[i].group.list[1].owner == nil then SW.town[i].group.list[1].owner = id end end
	if math.mod(SW.time, 70) == seat then press(id, "recon", seat) end
	if math.mod(SW.time, 110) == seat then for _, tool in ipairs({"tool_repair", "tool_barrage", "tool_fuel", "tool_squad"}) do press(id, tool, seat) end end
	if record.offer ~= nil and record.offer - SW.time == 40 then press(id, ({"reward_squads", "reward_battery", "reward_repair"})[math.random(1, 3)], seat) end
	-- He spends his units' points now and then.
	if math.mod(SW.time, 12) == seat then
		local list, levels = Player_GetSquads(id).list, HedgefireSW_Data.levels
		for i = 1, table.getn(list) do
			if list[i].upgrades[levels.point] then
				for n = 1, 4 do
					local files = levels.paths[math.mod(n + list[i].id, 4) + 1].files
					local rank = 1
					while files[rank] ~= nil and list[i].upgrades[files[rank]] do rank = rank + 1 end
					if files[rank] ~= nil and list[i].upgrades[levels.point] then Engine.buy(list[i], files[rank]) end
				end
			end
		end
	end
	-- He goes to the mission.
	if SW.mission ~= nil and SW.mission.player == record and math.mod(SW.time, 15) == 0 then
		local list = Player_GetSquads(id).list
		for i = 1, math.min(5, table.getn(list)) do if not list[i].safe then list[i].goto_ = World_Pos(SW.mission.kind == "truck" and 0 or SW.mission.place[1], 10, SW.mission.kind == "truck" and 0 or SW.mission.place[2]) list[i].fights = true end end
	end
end
local limit = tonumber(a[12] or "12000")
local waves, seen = {}, 0
local leaver, before = humans >= 3 and humans or nil, nil
while Engine.time < limit and not SW.over do
	Engine.step()
	if leaver ~= nil and before == nil and SW.time >= 600 then
		before = SW.strength
		Engine.players[leaver].gone = true
	end
	if players == 4 and SW.time == 1200 then EGroup_DestroyAllEntities(SW.players[2].hq) end
	if SW.started then for seat = 1, humans do if before == nil or seat ~= leaver then habit(seat) end end end
	if SW.wave ~= nil and SW.wave.number ~= seen then
		seen = SW.wave.number
		table.insert(waves, {number = seen, at = Engine.time, squads = SW.wave.squads, boss = SW.wave.boss, event = SW.wave.event, own = table.getn(SW.defence)})
	end
	if seen >= 46 then break end
end
for i = 1, 8 do Engine.step() end
local out = print_real
local minutes = Engine.time / 60
out(string.format("%s x%d (%d people) waves %s style %s enemies %s events %s: %s in wave %d after %.0f min, %d errors, %d fatal, most squads %d", race, players, humans, a[5], a[7], a[8], a[9], SW.over and (SW.result and "HELD" or "FALLEN") or "still on", SW.wave.number, minutes, SW.errors, table.getn(Engine.fatals), Engine.most))
local line, earned = "", ""
for i = 1, table.getn(waves) do local w = waves[i] line = line .. string.format(" %d:%d%s%s@%d(%d)", w.number, w.squads, w.boss and "B" .. string.sub(w.boss, 1, 2) or "", w.event and "e" .. string.sub(w.event, 1, 2) or "", w.at, w.own) end
for i = 1, players do local p = Engine.players[i] earned = earned .. string.format(" seat %d: %.0f/%.0f/%.0f, steps %d%d%d%d, cap %d;", i, p.earned[1], p.earned[2], p.earned[3], SW.players[i].steps.infantry, SW.players[i].steps.support, SW.players[i].steps.vehicles, SW.players[i].steps.armor, SW.players[i].cap) end
-- The levels: of all that fought for the town, the best and the middle one; every record adds up.
local grown, spent = {}, 0
for _, record in pairs(SW.grown) do
	table.insert(grown, record.level)
	local sum = record.points for path = 1, 4 do sum = sum + record.have[path] end
	spent = spent + sum - record.points
	local due = math.floor(record.level / 3) for n = 1, record.rank do if record.unit.gifts[n] == 0 then due = due + 1 end end
	if sum ~= due then Engine.fatals[table.getn(Engine.fatals) + 1] = "a unit of level " .. record.level .. " has " .. sum .. " points, not " .. due end
end
table.sort(grown)
if a[13] == "long" then
	out(string.format("  teammates: %s alarms answered, %s squads sent back in time, %s men filled up", tostring(SW.alarms), tostring(SW.saved), tostring(Engine.filled)))
	out(string.format("  levels at the end: %d units, best %s, middle %s; %d points spent; %d messages", table.getn(grown), tostring(grown[table.getn(grown)]), tostring(grown[math.max(1, math.floor(table.getn(grown) / 2))]), spent, Engine.kickers or 0))
	out("  waves (squads, boss, event, second, own squads):" .. line)
	out("  earned:" .. earned)
	local casts = {} for name, n in pairs(Engine.casts) do table.insert(casts, string.gsub(name, "abilities/", "") .. " " .. n) end table.sort(casts)
	out("  casts: " .. table.concat(casts, ", "))
	local p = {} for name, n in pairs(pressed) do table.insert(p, name .. " " .. n) end table.sort(p)
	out(string.format("  pressed: %s; missions done %s; charges blown %s; converted %s; orders to nobody %s; sight left %s", table.concat(p, ", "), tostring(SW.missions_done), tostring(Engine.blown), tostring(Engine.converted), tostring(Engine.empty), tostring(Engine.sight)))
end
if SW.last_error ~= nil then out("  last error: " .. SW.last_error) end
local left_alone = false
if before ~= nil then
	local one = SW.players[leaver]
	left_alone = one.human or SW.strength >= before or (one.units or 0) == 0
	out(string.format("  seat %d left in the tenth minute: %s, %d units bought for him since, the enemy counts %.1f people after %.1f", leaver, left_alone and "NOBODY TOOK HIS PLACE" or "a teammate now", one.units or 0, SW.strength, before))
end
if not SW.over then
	local squads = Player_GetSquads(SW.enemy)
	for i = 1, math.min(6, SGroup_CountSpawned(squads)) do local s = squads.list[i] local r = SW.force[s.id] or {} out(string.format("  left: %s %s step %s at %.0f, %.0f, wave age %d", s.file, tostring(r.role), tostring(r.step), s.x, s.z, SW.time - (r.born or 0))) end
end
for i = 1, math.min(3, table.getn(Engine.fatals)) do out("  fatal: " .. string.sub(Engine.fatals[i], 1, 500)) end
if a[13] == "log" then for i = 1, table.getn(Engine.log) do out(Engine.log[i]) end end
local people = 0
for i = 1, players do local one = SW.players[i] if not one.fallen then people = people + (one.human and 1 or HedgefireSW_Data.waves.budget.computer) end end
local miscounted = math.abs(SW.strength - math.max(1, people)) > 0.001
if miscounted then out(string.format("  THE ENEMY COUNTS %.1f people, %.1f are left", SW.strength, people)) end
if Engine.own_shells ~= nil then out("  SHELLS ON THEIR OWN MEN: " .. Engine.own_shells .. string.sub(Engine.own_shells_of, 1, 200)) end
local calls = Engine.announcements or 0
if calls ~= SW.wave.number then out(string.format("  %d announcements for %d waves", calls, SW.wave.number)) end
if SW.errors > 0 or table.getn(Engine.fatals) > 0 or left_alone or miscounted or Engine.own_shells ~= nil or calls ~= SW.wave.number then os.exit(1) end
