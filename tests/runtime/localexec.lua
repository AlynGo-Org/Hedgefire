-- Hedgefire runtime test bootstrap.
-- scripts/run-runtime-test.py copies this file to the game folder as localexec.lua for one run
-- and deletes it afterwards. In dev mode the game runs localexec.lua from its working directory
-- at every mission start, in the console environment. The runner puts the harness and the case
-- into the mod's profile data folder (My Games\Company of Heroes\Hedgefire\Data), which the
-- game mounts; Scar_DoFile reads only such data paths (data:...), not file-system paths.
-- The files stay inert unless the game was started with -hedgefire_test. See docs/runtime-testing.md.
Scar_DoFile("data:scar/hedgefire_runtime/harness.scar")
Scar_DoFile("data:scar/hedgefire_runtime/case.scar")
