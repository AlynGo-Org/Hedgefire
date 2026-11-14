-- Scripted front end for runtime tests, in the format of WorldBuilder's game launcher
-- ("MELauncher.lua", embedded in WorldBuilder.exe). The game runs it when started with -init:
-- SCRIPT_Before picks the scenario, SCRIPT_Connect sets up the players, and SCRIPT_After
-- returning false quits the application when the game ends.
-- scripts/run-runtime-test.py fills the %...% fields. See docs/runtime-testing.md.
local wanted_map = "%MAP%"
-- SetPlayerRace takes a race name (allies, axis, allies_commonwealth, axis_panzer_elite);
-- an index is read as the name "0" and the front end refuses the setup.
local local_race = "%RACE%"
local enemy_race = "%ENEMY_RACE%"
local run_id = "%RUN_ID%"

local function log(text)
	print("Hedgefire-TEST|" .. run_id .. "|launcher|" .. text)
end

log("loaded")

SCRIPT_Before = function()
	local chosen = nil
	local names = {}
	for i = 0, GetMPScenarioCount() do
		local ok, name = pcall(GetMPScenarioName, i)
		if ok and name ~= nil then
			table.insert(names, tostring(name))
			if chosen == nil and string.find(string.lower(tostring(name)), wanted_map, 1, true) then
				chosen = name
			end
		end
	end
	if chosen == nil then
		log("map-not-found|" .. wanted_map .. "|" .. table.concat(names, ","))
		return false
	end
	log("map|" .. tostring(chosen))
	SetGameSkirmishMP(chosen)
	return true
end

SCRIPT_Connect = function()
	local me = GetPlayerLocalIndex()
	for i = 0, GetPlayerCount() - 1 do
		if i == me then
			SetPlayerName(i, "Tester")
			SetPlayerRace(i, local_race)
		else
			SetPlayerToAI(i)
			SetPlayerName(i, "Target")
			SetPlayerRace(i, enemy_race)
		end
		SetPlayerTeam(i, i)
		SetPlayerReady(i)
	end
	log("players|" .. tostring(GetPlayerCount()) .. "|local|" .. tostring(me))
end

SCRIPT_After = function()
	log("after")
	return false
end
