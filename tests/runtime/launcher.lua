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
-- Empty unless the run has an AI teammate (--ally-race): then the first other player is that
-- teammate on the tester's team, and every other player an AI opponent on the other team.
local ally_race = "%ALLY_RACE%"
-- An Operations map (Stonewall): eight places, the players' side in the first four and one enemy in the fifth, as its lobby fills them, with
-- fixed starts; `allies` places hold AI teammates and the others stay empty.
local operation = %OPERATION%
local allies = %ALLIES%
-- Lobby options of the run (--game-option ID=VALUE): SetGameOption takes the engine module's
-- four-letter option id and a whole number (RelicCOH.exe 2.602, 0x822e40), for example SLOC 1 for
-- fixed starting locations.
local game_options = {%GAME_OPTIONS%}
-- Empty unless the run loads a win condition (--win-condition): AddWinCondition takes its name and
-- may be called only in SCRIPT_Before (RelicCOH.exe 2.602, 0x823550). Without it the game loads no
-- win condition, which a lobby always does.
local win_condition = "%WIN_CONDITION%"
-- Empty unless the run plays a recorded game back (--playback NAME): SetGamePlayback takes the
-- recording's data path, playback:NAME.rec (the profile's playback folder), and the recording brings
-- its own map, players and options.
local playback = "%PLAYBACK%"
local run_id = "%RUN_ID%"

local function log(text)
	print("Hedgefire-TEST|" .. run_id .. "|launcher|" .. text)
end

log("loaded")

SCRIPT_Before = function()
	if playback ~= "" then
		-- The data path: the name alone, or with .rec, is "unable to find playback file" (run 20261206T051839Z).
		local ok, problem = pcall(SetGamePlayback, "playback:" .. playback .. ".rec")
		log("playback|" .. playback .. "|" .. (ok and "started" or tostring(problem)))
		return ok
	end
	-- The map of that very name, else the first whose name holds it: "4p_autry" is one map and the beginning of two more.
	local chosen, near = nil, nil
	local names = {}
	for i = 0, GetMPScenarioCount() do
		local ok, name = pcall(GetMPScenarioName, i)
		if ok and name ~= nil then
			table.insert(names, tostring(name))
			local own = string.lower(tostring(name))
			if own == wanted_map then
				chosen = name
			elseif near == nil and string.find(own, wanted_map, 1, true) then
				near = name
			end
		end
	end
	chosen = chosen or near
	if chosen == nil then
		log("map-not-found|" .. wanted_map .. "|" .. table.concat(names, ","))
		return false
	end
	log("map|" .. tostring(chosen))
	SetGameSkirmishMP(chosen)
	if win_condition ~= "" then
		local ok, problem = pcall(AddWinCondition, win_condition)
		log("wincondition|" .. win_condition .. "|" .. (ok and "added" or tostring(problem)))
	end
	return true
end

SCRIPT_Connect = function()
	if playback ~= "" then return end
	for _, option in ipairs(game_options) do
		local ok, problem = pcall(SetGameOption, option[1], option[2])
		log("option|" .. option[1] .. "|" .. tostring(option[2]) .. "|" .. (ok and "set" or tostring(problem)))
	end
	local me = GetPlayerLocalIndex()
	local teams = {}
	local allyGiven = false
	if operation then
		pcall(SetGameOption, "SLOC", 1)
		for i = 0, GetPlayerCount() - 1 do
			local seat = i < GetPlayerCount() / 2 and i or nil
			if i == me or (seat ~= nil and seat <= allies) or i == GetPlayerCount() / 2 then
				if i ~= me then SetPlayerToAI(i) end
				SetPlayerName(i, i == me and "Tester" or (seat ~= nil and "Friend " .. seat or "Enemy"))
				SetPlayerRace(i, i == me and local_race or (seat ~= nil and ally_race or enemy_race))
				SetPlayerTeam(i, seat ~= nil and 0 or 1)
				SetPlayerReady(i)
				table.insert(teams, tostring(i) .. ":" .. (seat ~= nil and "0" or "1"))
			end
		end
		log("teams|" .. table.concat(teams, ","))
		return
	end
	-- The game takes four teams at most ("Too many teams requested by the front-end"): on a larger map each side has half of the places, as in the lobby.
	local half = GetPlayerCount() > 4 and GetPlayerCount() / 2 or nil
	for i = 0, GetPlayerCount() - 1 do
		local team = i
		if i == me then
			SetPlayerName(i, "Tester")
			SetPlayerRace(i, local_race)
			if ally_race ~= "" then team = 0 end
		elseif half ~= nil then
			SetPlayerToAI(i)
			SetPlayerName(i, i < half and "Ally" or "Target")
			SetPlayerRace(i, i < half and (ally_race ~= "" and ally_race or local_race) or enemy_race)
		elseif ally_race ~= "" and not allyGiven then
			allyGiven = true
			SetPlayerToAI(i)
			SetPlayerName(i, "Ally")
			SetPlayerRace(i, ally_race)
			team = 0
		else
			SetPlayerToAI(i)
			SetPlayerName(i, "Target")
			SetPlayerRace(i, enemy_race)
			if ally_race ~= "" then team = 1 end
		end
		if half ~= nil then team = i < half and 0 or 1 end
		SetPlayerTeam(i, team)
		SetPlayerReady(i)
		table.insert(teams, tostring(i) .. ":" .. tostring(team))
	end
	log("players|" .. tostring(GetPlayerCount()) .. "|local|" .. tostring(me))
	log("teams|" .. table.concat(teams, ","))
end

SCRIPT_After = function()
	log("after")
	return false
end
