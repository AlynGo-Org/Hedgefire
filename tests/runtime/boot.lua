-- Scripted front end for runtime tests: the start-up check (scripts/run-runtime-test.py --boots).
-- The game loads all attribute data and the building panel files before it runs this front end;
-- returning false from SCRIPT_Before then quits the application (exit code 3) without a game.
-- A start-up crash ends the process before this point. See docs/runtime-testing.md.
SCRIPT_Before = function()
	return false
end
