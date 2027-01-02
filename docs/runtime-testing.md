# Runtime testing

For [camera controls](camera-zoom.md#panning-in-a-match), run
`python scripts/run-runtime-test.py camera_pan --race allies --enemy-race axis --game-option SLOC=1 --speed 1 --timeout 1200`.
The isolated skirmish uses arrow keys as directional controls for the measurements,
tests all four Alt combinations, and cancels a chat draft without sending it.

For the release procedure and evidence see [release.md](release.md#the-tests). Four-seat skirmishes use two teams as in the lobby. Some maps refuse four separate teams
before the first frame. A launch reaching `Starting mission` is insufficient. The case must complete its simulation checks. On an inactive Windows desktop even a stock map
could load and then stay at its first tick until timeout. Keep that result separate from a missing map or a script error.

An isolated run with `--game DIR --apart 1` reuses its test executable. The LAN harness removes the shared
`HedgefireLanShim.dll` during cleanup. The next isolated run rebuilds the test pair if the library is absent.
Otherwise the process can exit with `0xc0000135` before it writes a log or loads a map.

## Emplacement fire

Run `defences --race axis --enemy-race allies --part pak` for the three Wehrmacht gun nests and their target pictures, then repeat without
`--part` to cover the full building order. A site that fits a small nest can push a larger emplacement to a fallback behind a wall or hedge.
Start each anti-tank gun on the large clear site. Keep the checks for the crew, actual fire and damage to the Sherman within the original time limit.

## Campaign check

Use the real front end on a raw copy prepared by `release_game.from_launcher` with its own profile, as for the lobby. Keep the campaign's
screenshots and logs in the test run folder. Choose **Tiger Ace → Select Mission → Villers-Bocage → Play Mission**. Continue after loading.
When the first objective appears, select the tank and order it to move. Confirm the change in position in two captures and the changing convoy count in
`scarlog`. The process must still be running when the check ends and the logs must pass the same fatal-error scan as a skirmish.

Run `20261227T160222Z-campaign` on 1.1.0 reached **Stop Vehicle Convoy**. Captures 23 and 30 show the move. The convoy count fell from 13 to 10.
This tests the opening engagement. It does not cover mission completion, saved games or later missions. The campaign evidence in the version's
`campaign.json` includes the run ID, the payload digest, the scope and the individual checks. Keep front-end screenshots private because they can show the account name.

## How the tests work

How this project tests gameplay changes inside the running game, without user input. Built and
first used on 2026-11-09 (garrison repair, revision 7). The rules below are binding for every
gameplay change; the game root's `AGENTS.md` points here.

Data checks (`build-*.js --check`, `manage.py check`) prove that the files are what the build
planned. They do not prove that the engine does what the design assumed: garrison repair
revisions 5 and 6, and the first build of revision 7, passed every data check and still failed in
game. The runtime harness closes that gap for everything the simulation can observe.

## Rules

1. **Every gameplay change passes an in-game case before it is reported as working.** Write or
   extend a case in `tests/runtime/cases/` that checks each link of the behaviour, deploy, and run
   it. Report what ran: the case, the race, the number of checks, the run id. Only the change's own case, in one
   army unless the change differs by army: the other features' cases (the regressions) run once, before a
   release (user decision, 2026-12-16, for the speed of development).
2. **Standing permission** (user decision, 2026-11-09): automated runs may start the game windowed
   through this harness at any time, without mouse, keyboard or clipboard. Never while the
   player's own copy runs (the runner refuses), never close the player's game, and close only the
   crash reporters that this harness's own crashes opened (the runner does both).
3. **A verdict needs the deployed source.** The runner refuses to start unless `manage.py check`
   passes. It runs that comparison once and takes it as read while no file of the source, the deployment or the
   game's originals changed since (name, size and time, 0.6 s instead of up to nine minutes on a busy computer; since
   2026-12-24). `--no-deployment-check` exists only for bisection experiments that change the deployed
   mod on purpose; such a run is never a verdict.
4. **A start-up crash fails the run.** Before a release the mod also passes the start-up check
   (`--boots 20`, no crash): one case run sees a start-up crash only when it happens to hit it.
   See [Crashes](#crashes).
5. **Look at what the player sees.** The checks read the simulation; for buttons, icons and
   effects, a case asks for screenshots (`TZ_Capture`) and the agent looks at them before reporting
   ([Screenshots](#screenshots)). Say what was not looked at ([Limits](#limits)).

## Running a case

From `Hedgefire/Source`, with the change built and deployed:

```powershell
python .\scripts\manage.py deploy
python .\scripts\run-runtime-test.py garrison_repair
python .\scripts\run-runtime-test.py smoke --race axis --enemy-race allies
python .\scripts\run-runtime-test.py --boots 20
```

| Option | Default | Meaning |
| --- | --- | --- |
| `case` | | File name in `tests/runtime/cases/` without `.scar` |
| `--boots N` | | Instead of a case, the start-up check: start the game N times with a front end that quits at once, and count start-up crashes; a crashed start is not retried |
| `--play SCENE` | | Instead of a case, a prepared skirmish for a person to test by hand (`tests/runtime/play/SCENE.scar`, for example `garrison_repair_us`): the player's own settings, but [in a window, never full screen](#the-window-of-a-scene); nothing quits on its own, and the temporary files go when the game closes |
| `--frontend-screens SECONDS` | | Instead of a case, the front-end check: start the game's own front end (no scripted launcher), capture its window at these seconds after the start (for example `22,30`), then close the game the check started. The window is not capturable for roughly the first 20 s; the start-up loading screen shows until about 35 s; after that the installed game opens its disc prompt and the Relic Online login over the main menu, which only input dismisses (the lobby check's first posted click, `--lobby`) |
| `--movies` | off | With `--frontend-screens`, play the intro movies and capture only the game's window. Add `--sound` for the audio comparison. |
| `--frontend-screens auto --movies` | | [Check the Hedgefire intro](intro.md#checking-it). Wait up to `--timeout` seconds for the window, then follow the film through its title. In the result, `second` starts with the window, `before` and `after` with the process, and `film_second` identifies the nearest matching movie frame or is null. |
| `--mod NAME` | `Hedgefire` | With `--frontend-screens`: another installed mod, or `stock` for the original game; everything starts from the executable Hedgefire patches. `result.json` lists what the link layer logged (`links`) |
| `--lan plain --stonewall` | | The LAN match in Hedgefire's Stonewall: the host makes that kind of game and puts a computer on a free place, and both copies run the scene `tests/runtime/lan/stonewall.scar` (every event, boss, reward and mission, and the finale, in ten minutes), which acts by the game's clock and the players' seats; what one person does goes through clicks posted into his window. It passes when no sync error came, the scene's checks passed and both copies told the same. `--stonewall leave` is a short one (`stonewall_leave.scar`): once both say that they are ready the guest's game is closed, and the host's, which waits 180 s for him and goes on with a computer in his place, is judged alone. `--stonewall lobby` stays in the lobby: two people and two computers change sides, one computer gets another level, and all change back, with pictures of both machines |
| `--lan plain --options` | | The LAN match of an ordinary game with every one of [Hedgefire's options](game-options.md) set: the host chooses them by clicks in the lobby (pictures of what each of the two sees of them), both copies run the case `lobby_options_match` (what the options do, a weapon page opened, left and watched by another, two snipers each, a fight), each person by clicks into his own window, and the host's recording is played back through the same case (`--part playback`). It passes when both copies and the playback told the same and no log holds a sync error. The case runs alone too, one person against a computer that does nothing |
| `--lan plain --weapon-delivery` | | Two local clients buy a rifle in turn through their shops. Each sees both weapons delivered, receives the effect for its own order only and reports the same game state. Then a computer, which lives on one of the two machines alone, is given a weapon, and both must hand it to its squad. The default silent run checks calls, without judging audible speech. |
| `--lan plain --other-release` | | The host's game against a guest who has one script more, as another release would: the two must have different fingerprints ([release.md](release.md#who-may-join-whom)) and he must not get in; it ends in the lists, after two minutes, with pictures of what each sees |
| `--lan tunnel`, `--lan plain` | | Instead of a case, a LAN match between two copies of the game on this PC: through the link layer and a stand-in for a RustDesk tunnel, or without one, as on a network ([below](#the-lan-match)) |
| `--lobby` | | Instead of a case, the lobby check: start the real front end and drive it by clicks posted into the test game's window (`scripts/window_input.py`; the disc prompt's Continue once the game's log says that the menu is ready, then Skirmish), capture the lobby, open every option row's dropdown with a capture of the open list, choose one of its items that is not the row's default (the win condition's list is only closed: another one hides the ticker's row), then close the game. It fails unless every chosen row's value changed: at least 50 pixels of the value's box, from the lobby's first capture to the capture after the choice, moved by more than 80 in a colour value (`changed_pixels`; stock rows 126 to 784, an unchanged row 0 to 5). The dropdowns' arrows come from the lobby screen's build (`reports/lobby-screens.json`, [game-options.md](game-options.md#the-lobby-layouts)); `result.json` lists each row under `choices`, and the captures are looked at too |
| `--map` | `2p_argentan_crossroads`, or `4p_bedum` with `--ally-race` | Multiplayer scenario name |
| `--race`, `--enemy-race` | `allies`, `axis` | `allies`, `axis`, `allies_commonwealth`, `axis_panzer_elite` |
| `--ally-race` | none | An AI teammate of this race on the tester's team, the other players AI opponents (`--enemy-race`) on the other team; the map needs four starts. The launcher logs `teams|<index>:<team>,...` |
| `--allies N` | 1 | With `--ally-race` on an [Operations map](#operations-maps): one to three AI teammates |
| `--game-option ID=VALUE` | none | A lobby option, repeatable: the launcher calls `SetGameOption` with the engine module's four-letter id and the value, and logs `option|ID|VALUE|set`. `SLOC=1` fixes the starting locations: the tester then always takes the western start of `2p_argentan_crossroads`. Hedgefire's options are `HFPC`, `HFIN`, `HFIO`, `HFRS` and `HFCM` ([game-options.md](game-options.md#the-engine-module)); its module applies them only in a game with a win condition, so a run that needs one takes `--win-condition` too (without it, `HFIO=1` read as set and nothing was locked: `blitzkrieg_teams`, run `20261206T163937Z`). A value beyond an option's values still logs `set`, then the front end writes "GAMEINFO -- option out of range" to the warnings log and the game does not start |
| `--part NAME` | none | The part of a case that runs in parts (`TZ_PART`; the case names them): `company_commanders --part allied_armor` buys one commander tree, as a player earns command points once per game |
| `--win-condition NAME` | none | A win condition, loaded as a lobby loads the one chosen: the launcher calls `AddWinCondition(NAME)` in `SCRIPT_Before` (`zannihilate`, `vptickerwin-annihilate`) and logs `wincondition|NAME|added`. Without it the game loads none, so `g_CheckAnnihilate` is nil and a rule that runs only in a lobby's game (smart retreat) stays off |
| `--timeout` | 300 | Wall-clock seconds before the game is closed |
| `--speed` | 8 | With a case: game seconds per real second, 1 to 16; 1 is real time. Screenshots are taken at real time ([Speed](#speed)) |
| `--no-deployment-check` | off | Bisection only (rule 3) |
| `--game DIR` | the game folder | Any run in a release's own game folder ([the packed form](#the-packed-form)); the deployed mod has no part in it and is not compared |
| `--sound` | off | With a case: the game's sound on. A case runs silent (`-nosound`), and a silent game opens no sound file, so its sound log never names one it could not open: a case that forbids a sound's name (`TZ_ForbidLog`) runs with it (`blitzkrieg_effects`). With `--lan`: both games' sound on, and the match fails when a unit that speaks has no voice |
| `--stock-executable` | off | Start the untouched original, `RelicCOH.exe.original`, instead of Hedgefire's build in `RelicCOH.exe`, to compare the two (for example `--boots 30` on each) |
| `--record NAME` | none | With a case: when the run passes, keep the game's recording (the profile's `playback/temp.rec`, which the next game overwrites) as `playback/NAME.rec` |
| `--playback NAME` | none | With a case: play `playback/NAME.rec` back instead of a new game (the front end's `SetGamePlayback("playback:NAME.rec")`), running the same case, which must therefore act the same in both (players by index, not the local player: `options_replay`). The recording brings its map, players, options and win condition, so no `--game-option` or `--win-condition` goes with it. The run fails unless the logs say the playback began (`GAME -- Beginning playback`) and hold no sync error (`REC -- SyncCmd Checksum Error`, `simulation is out of sync`); `result.json` lists them under `playback`. A real match that fell out of step is looked into with `probe_recording`, which only watches: copy the player's `playback/temp.rec` before the next game writes over it, and play it back in a game folder of the same release (`--game`). It names the frame at which this copy parts from the recorded one |

A case run takes about 45 s before the case starts (start-up and map, [Speed](#speed)) plus the
case's game time divided by the speed; a boot about 25 s. The runner prints the result and exits
with 0 (passed), 1 (failed) or 2 (not run, with the reason). Each run leaves
`local/runs/<UTC stamp>-<case or boots>/` (git-ignored): `result.json` (status, exit codes,
attempts, start-up crashes, the speed, the fatal error that ended the run if one did, every check line,
and the `timeline`: each line with the wall second after the game's start at which the runner first
saw it) and, for a case, the launcher it used and the session's log files.

The runner's own checks run without the game: `python -m unittest test-run-runtime-test
test-play-window` from `scripts`.

Never stop the runner from outside (`timeout`, a killed background task): Git Bash ends the game with it, half-way, and its crash handler then stands behind a box, "Unable to create the
error report". Such a game keeps its files and its ports, and the next start says that the game already runs. The runner answers that box before a run (`free_ended_games`, 2026-12-27).

### The packed form

A release holds the mod in archives ([release.md](release.md#the-archives)), and the development copy lies loose. What a player gets is run in a game folder of its own, in which there is the stock
game and the release alone: no Blitzkrieg, nothing this PC has besides. It is made in two seconds, of hard links, and the deployed mod is not touched:

```powershell
python .\scripts\release.py 1.1.0 --payload-only                  # or the payload a release has left in local/releases/<version>/publish
python .\scripts\release_game.py local/releases/1.1.0/publish/payload   # makes local/releases/1.1.0/game
python .\scripts\run-runtime-test.py --boots 20 --game local/releases/1.1.0/game
```

`release_game.py` puts the files where the launcher's sync puts them, and adds what the launcher makes before every start, the chosen pictures and the English texts with the mod's title. The first try put the packed
mod in the deployed one's place and changed the two back afterwards; a run that was stopped left it there, and its game held the files (2026-12-27).

### Operations maps

A map whose name starts with `stonewall_` ([stonewall.md](stonewall.md)) is started as its lobby starts it: eight places, the tester and `--allies N` (1 to 3,
with `--ally-race`) AI teammates in the first four, one enemy in the fifth, the rest empty, and fixed starts. Such a map waits on its description until a key
is pressed: the watcher posts Enter to the test game's window eight seconds after the harness has loaded, and again every twelve until the case logs
something, so a case for such a map logs `info|start` in its first step. The lobby's settings go through `--game-option` (`SWWV=0`: 16 waves), and a case keeps the
match open for its last checks with `HedgefireSW_Override = {stay = true}`. A map the game cannot load ends the run at once ("GAME -- Load failed" in the
warnings log).

### The window of a scene

A scene (`--play`) never takes the whole screen or the mouse (owner, 2026-12-16): it opens in a window of
85 % of the primary screen in the middle of the work area (2176 by 1224 on the 2560 by 1440 screen),
`scripts/play_window.py`.

- The game reads its window size from the player's `configuration.lua` only (`width`, `height`); the
  executable has no option for it. The runner writes the size there for the one game and puts the player's
  values back when the game has closed, leaving everything else the player changed. A resolution chosen
  in the options menu during a scene is therefore not kept. The player's values wait in
  `local/runs/display-settings.json`; if the runner was killed, its next run restores them.
- `-window` leaves the mouse free: in a window the engine confines it only with its own `-lockMouse`
  option (`Platform.dll`). Measured in the scene: the mouse's range is the whole desktop.
- `-forceactive`: without it the engine draws nothing in a window that does not have the focus, and a scene
  opened behind another window is black.

### The LAN match

`--lan` starts the deployed game twice, drives both copies through the LAN lobby and plays a match between them
(`scripts/lan_match.py`; four to six minutes). It passes when the guest came the way it should, both
copies keep 7.5 of 8 simulation frames a second and neither log holds a sync error; `tunnel` also cuts the line for
20 seconds after a minute and plays on.

- **Two copies on one PC.** The game's own `-multiple_instances` lets the second start. Each copy has ports and a
  documents folder of its own from a test-only library, `HedgefireLanShim.dll` (`tests/net/shim.c`), which stands first
  in the imports of a copy of the deployed executable, `HedgefireLanTest.exe` (`scripts/lan_test_executable.py`).
  Everything of Hedgefire's own is the deployed file, the link layer too. Both files and the harness's `localexec.lua`
  stand in the game folder for the run only; while they run, nothing else deploys, starts or changes artwork.
- **The documents folders** lie under the user's temporary folder, `hf-lan\host` and `hf-lan\guest`, and go with the run.
  Each gets the player's settings, name and `Cache` folder (without it the game locks Multiplayer) and nothing else.
  Their path must stay short: a data path longer than 260 characters overflows a buffer of the stock engine.
- **Ports from 20901 (the next hundred when one of these is held: Windows once never let go of a dead copy's, 2026-12-27), addresses `127.0.0.2` and `127.0.0.3`.** The player's own RustDesk may hold 6112 and 6121 to 6127 with
  a real tunnel to a friend, so the tests never use those. On local addresses nothing goes out to the real network, and
  Windows' firewall has nothing to ask about.
- **`tunnel`:** the copies hear each other only through the stand-in (`scripts/tunnel_standin.py`: 71 ms each way, as
  measured through the owner's server).
- **`plain`** is a network of two inside this PC: the copies use one UDP port, and the shim hands every broadcast to both.
  By itself the game does not let two copies on one address meet: the second cannot open the port for broadcasts and
  then sends none. The PC's real network adapters are not covered.
- **Pictures** are the games' own, by their Print Screen key: Windows can show such a copy's window black while the game draws and plays
  (2026-12-26, whatever the executable, the graphics card and the scaling, once its name is not `RelicCOH.exe`).
- **Input.** Clicks and characters are posted into the two windows, never by mouse or keyboard (standing permission of
  the owner for this test, 2026-12-25). A step waits for the game's own line in the log and is repeated until it comes.
- **The pace** comes from `tests/runtime/lan/pace.scar`, which prints the game's time once a second in each copy.
- **A recording** is whole only when its game closes by itself: a copy the runner closes writes none. `lobby_options_match` therefore ends both games itself, `TZ_QUIT_AFTER` seconds after its
  summary, for the first to close would else leave the other without its last steps; the runner copies the host's `playback/temp.rec` before the copies' folders go.
- **What one person does** (a selection, a click) runs on his machine alone and never in a playback, where the recording brings his commands; what the case itself does to the game
  runs in both copies and in the playback at the same second. A line that differs by machine is of the kind `own`, which nobody compares.
- `result.json` holds the steps with their seconds, the checks, the pings and the link layer's lines; `logs/` both
  copies' logs, `screens/` pictures of the list, the lobby and the match, and `*-broadcasts.txt` the first bytes of every
  broadcast each copy sent.

Its checks without the game: `python -m unittest test-lan-match test-net-dll` from `scripts`, and
`..\tools\engine-venv\Scripts\python -m unittest test-lan-test-executable`.

## How it works

| Piece | Location | Role |
| --- | --- | --- |
| Runner | `scripts/run-runtime-test.py` | Checks preconditions, writes the per-run files, starts the game, takes requested screenshots, collects the logs, writes the verdict |
| Screenshots | `scripts/window_capture.py` | Captures the game window's client area to PNG (`PrintWindow`, so other windows may cover it; no input, no focus change), in the screen's own pixels on a scaled display too (at 125 % captures lacked the command card until 2026-12-23) |
| A scene's window | `scripts/play_window.py` | The size and place of the window of `--play`, and the player's own size back afterwards ([below](#the-window-of-a-scene)) |
| Launcher | `tests/runtime/launcher.lua` | Scripted front end (`-init`): opens a skirmish on the map with the tester and one AI opponent, and quits the application when the game ends |
| Start-up front end | `tests/runtime/boot.lua` | Quits before any game (`--boots`) |
| Bootstrap | `tests/runtime/localexec.lua` | Loads the harness and the case at mission start |
| Harness | `tests/runtime/harness.scar` | Step runner, checks, result lines, quit |
| Cases | `tests/runtime/cases/*.scar` | One scenario each: set up, act, check |

The runner starts the game's executable, which carries Hedgefire's patch
(`RelicCOH.exe`, [game-options.md](game-options.md#the-executable); `--stock-executable` starts the
untouched `RelicCOH.exe.original` instead):
`RelicCOH.exe -mod Hedgefire -dev -window -nomovies -forceactive -nosound -init hedgefire_launch.lua -hedgefire_test <token>`.
For the run only, it writes `hedgefire_launch.lua` and `localexec.lua` into the game folder and
the harness and case into the mod's profile data folder
(`Documents\My Games\Company of Heroes\Hedgefire\Data\scar\hedgefire_runtime\`). It removes all
of them afterwards, also when the run fails, and refuses to overwrite a `localexec.lua` it did not
write. Nothing is deployed with the mod. The harness stays inert unless the game was started with
`-hedgefire_test`, so files left behind by a killed run cannot affect a normal game.

In game, the case prints result lines `Hedgefire-TEST|<token>|<kind>|<text>` (kinds `info`, `pass`,
`fail`, `done`, `capture`, `forbid`) and calls `Game_QuitApp()`. A run passes when the game exited by
itself, the case reached `done`, no check failed (the runner's own checks included: [fatal
errors](#fatal-errors), forbidden texts, and "no model or picture missing": the engine drew its default, a "Missing
RGM" box or a "BAD UI" picture, for nothing but the stock game's own gaps) and the start did not crash.

What SCAR cannot see, the game's own logs of the session may say: an action, effect or sound the
engine could not load (the art log's `dca::ActionDatabase : unable to load action [weapons\...]`, the
sound log's `Failed to open 'sound\weapons\...'`, `cannot load fx file`). `TZ_ForbidLog(text)`
forbids a text there: after the game ends the runner adds a check per forbidden text, which fails
with the lines of the collected logs (the scarlogs aside) that hold it, in any case, and passes when
none does (`blitzkrieg_effects`, 2026-12-07). Forbid the names the change is about, not a whole
kind of message: the stock game's own content logs missing names of its own (`[trail]`,
`deflect_grenade_wood`). A sound's name needs the game's sound on (`--sound`): the red runs of
2026-12-08 ran silent and never named the missing sounds the owner's own log named. A forbidden name
also proves nothing unless the case makes the thing happen: an ability that takes a unit
(`tp_entity_and_squad_entity`, the 37 mm canister shot) ignores an order at a position, and the gun
fired its main round instead, so the case checks what it can (a toggle's munitions spent).
A texture the engine could not load, missing or in a form it does not read, shows in the art log as
`Using default texture for <name>`: after copying art, compare those lines with the day's earlier runs. They
are the ground truth the art copier's `missing` list only approximates (the Wehrmacht vehicles' eleven,
2026-12-10, among them a DXT map of 1024 x 533 pixels that the copier had copied).

### Fatal errors

Three errors stop the game's scripts while the game itself goes on running, so that before 2026-12-10 (the third:
2026-12-26) nothing but the timeout ended such a run:

| Error | Where the runner reads it | What stops |
| --- | --- | --- |
| A SCAR error | the scarlog: a line starting `*FATAL SCAR ERROR` (often followed by `FATAL Scar Error while running rules - Execution has been paused.`) | every SCAR rule, the harness's too: the case logs nothing more. The four runs that met one ended by timeout (`garrison_repair` `20261111T202635Z`, `crew_flight` `20261205T194822Z`, `smart_retreat` `20261205T211923Z`, `base_reinforcement_bunker` `20261207T175413Z`) |
| An AI error | the AI log (`ailog.<stamp>.txt`, which the game writes only from its first line): a line starting `ERROR`, such as `ERROR - Player 1001 AITactic AIPickUpTactic failed to call filter TacticFilter_TrivialReject` | that AI player, with "Fatal AI Error - Execution Paused" on screen; the case logged nothing after it (`blitzkrieg_vehicles` `20261209T224054Z`: its last line 72 s after the start, the game closed by hand at 759 s) |
| A map that does not load | the warnings log: `GAME -- Load failed` | the game is back in its front end and no script runs (`20261226T014431Z`) |

The AI log's other lines are notes, not errors (`Player 1000 is not an AI player`, when a case calls
an AI function for the tester). While the game runs, the runner follows the session's scarlog and AI
log (the AI log by the session's stamp, which every log of a session carries: a search of the log
folder, about 14,000 files, takes 60 ms). At the first fatal line it waits 2 s, so that what the game
writes with it (a SCAR error's stack trace) reaches the log, closes the game and ends the run with the
status `fatal_error`; `result.json` names the line under `fatal_error` (the log, the wall second after
the start, the line). The same AI error as above then ended its run 2.5 s after it was written
(`blitzkrieg_vehicles`, run `20261209T230253Z`: seen at 86.4 s, the run over at 88.9 s).

After every case run the runner also checks the collected scarlog and AI log for such lines ("no
fatal SCAR or AI error", one check of every case run, failing with the lines), which also fails a run
whose error came as its case was ending. A case therefore needs no `TZ_ForbidLog` for these errors.

### Engine facts the harness relies on

Found in the game's own files and confirmed in game on 2026-11-09:

- `-init <file>` runs a scripted front end in the format of WorldBuilder's game launcher
  (`Script-MELaunch.lua`, embedded in `WorldBuilder.exe`): `SCRIPT_Before` picks the scenario
  (`SetGameSkirmishMP`, only allowed there), `SCRIPT_Connect` sets up the players,
  `SCRIPT_After` returning false quits the application when the game ends. The path is relative
  to the game folder and must not contain spaces: the command line is split on them.
- `SetPlayerRace` takes a race name. With an index the front end refuses the setup ("game not
  setup correctly after call to 'SCRIPT_Connect'"). Scenario names come from
  `GetMPScenarioName(i)`. A front end's `print` goes to the warnings log as
  `SFE -- (script error) <text>`.
- In dev mode the game runs `localexec.lua` from its working folder at every mission start, in the
  console environment, whose `print` is not logged. `autoexec.lua` did not run there, and `-exec`
  is not a command-line option.
- `Scar_DoFile` reads only data paths (`data:scar/...`), not file-system paths. The mod's profile
  folder `My Games\Company of Heroes\Hedgefire\Data\` is mounted into that file system.
- SCAR `print` goes to `My Games\Company of Heroes\LogFiles\scarlog.<YYYY-MM-DD.HH-MM-SS>.txt`;
  warnings to `warnings.<stamp>.txt` in the same folder.
- `Game_QuitApp()` ends the process with exit code 0; a front end that quits in `SCRIPT_Before`
  with exit code 3.
- `Misc_IsCommandLineOptionSet` and `Misc_GetCommandLineString` read custom options such as
  `-hedgefire_test <token>`.
- A Lua error in a SCAR rule (`FATAL SCAR ERROR ... Execution has been paused` in the scarlog)
  pauses every script of the game, the harness's too: the case stops logging, and the runner ends the
  run at once ([Fatal errors](#fatal-errors)); the error and its stack trace are in the run's
  `logs/scarlog.*.txt`. `pcall` catches such errors,
  including those of engine functions called with the wrong number of arguments, but not an engine
  function given a wrong argument type ("Invalid parameter 1 (type expected=int, received=nil)"),
  which pauses everything even inside `pcall` (`crew_flight`, run `20261205T194822Z`): check
  arguments before such a call. Engine constants such as `MAT_Entity` and `MUT_Addition` are not
  defined yet while the mod's SCAR modules load; read them when they are used. A rule that walks
  every squad of a game meets squads without an active command (all their men despawned):
  `Squad_GetActiveCommand` on one is fatal as well ("No Squad state Active", `smart_retreat`, run
  `20261205T211923Z`), so ask `Squad_HasActiveCommand` first, as the stock `Squad_IsRetreating` does.
  A squad a building makes is such a squad for its first tick (`gun_crew_production`), one a case makes by
  script never is: a rule that reads squads needs a case whose building makes one, through the AI's
  production (`TZ_AI_REQUEST_GROUP`).
- The scripted front end loads no win condition unless it calls `AddWinCondition(name)` in
  `SCRIPT_Before` (`RelicCOH.exe` 2.602 at 0x823550, a name as `SetGameSkirmishMP` takes one):
  without it `g_CheckAnnihilate`, which both stock win conditions set as they load, stayed nil; with
  `zannihilate` it was true (`probe_retreat_states`, runs `20261205T205541Z`, `210004Z`).
- `Scar_DebugConsoleExecute(text)` runs a console command from SCAR (dev mode). The console has its
  own commands, registered in `RelicCOH.exe` beside `Scar_DoString`: `setsimrate`, `getsimrate`,
  `setsimframecap`, `setsimpause`, `abortgame` and others. `Scar_DoString` brings a value back:
  `Scar_DebugConsoleExecute("Scar_DoString('TZ_Log(\"info\", \"' .. tostring(getsimrate()) .. '\")')")`
  logged `getsimrate 8` (`probe_sim_rate`, run `20261202T130726Z`).

## Writing a case

Start from `tests/runtime/cases/smoke.scar`. A case is a list of steps for `TZ_Run`:

```lua
if TZ_CASE_LOADED or not TZ_HARNESS_LOADED then return end
TZ_CASE_LOADED = true

TZ_Run({
	{name = "setup", run = function() ... end},
	{name = "squad inside", poll = function() return Squad_IsInHoldEntity(squad()) end, timeout = 10, required = true},
	{name = "repair while on", wait = 10, run = function() TZ_Check("repair while on", gained > 1, "gained " .. gained) end},
})
```

- A step has `run` (one call) or `poll` (called every 0.25 game seconds until it returns true; a timeout is a
  failed check, and `required = true` ends the case there). `wait` delays a step by game seconds.
  An error inside a step fails the case and ends it. A watchdog ends a case after 600 game seconds.
- `TZ_Check(name, ok, detail)` records a check; `TZ_Log("info", text)` records a measurement.
- `TZ_GameOption(id)` is the value of a lobby option the run set (`--game-option`), or nil: the
  runner passes them on the game's command line too (`-hedgefire_options SLOC=1,RSST=1`), because the
  front end that sets them is out of the mission's reach and SCAR has no getter for most stock ones
  (`stock_options`).
- `TZ_NearStart(dx, dz)` gives a point `dx`, `dz` metres from the tester's start, towards the map
  centre. Starts are assigned at random; offsets that pointed off the map made area searches miss
  objects on one start only. On `2p_argentan_crossroads` (288 by 288 m) the starts are near
  x = ±140. A case whose numbers differ between the starts (the damage of a fight: about 100 from
  the east, 60 from the west) runs with `--game-option SLOC=1` and compares numbers from the same
  start (`infantry_behaviour`).
- Set a fight in the tester's own half: squads spawned 70 m from the opponent's start neither
  closed on nor fired at targets in range (`infantry_behaviour`, runs `20261205T182349Z`, `182648Z`).
- No cover query works: the stock `Entity_IsInCover` calls `Entity_GetCoverType`, which this game
  lacks, and `Squad_GetCoverType(squad, index)` raised an error for every man.
- A fight's damage varies widely: a rifle squad's 30 s against a target varied from 58 to 90 at the
  same spot, and a killed target caps it. Heal the target every second and count its losses
  (`SGroup_SetAvgHealth(group, 1.0)`), and sum several trials (`infantry_behaviour`, stage E).
- Disable the AI opponents (`AI_Enable(player, false)`) unless the case needs them, and reveal
  the map (`FOW_RevealAll()`) when objects must be visible.
- Blueprints: `BP_GetSquadBlueprint("sbps/races/allies/soldiers/engineer_infantry.lua")` and the
  matching `BP_Get*Blueprint` functions take the `.lua` path of the attribute file.
- `Cmd_Ability(who, ability, target, direction, skip)`: with `skip` true neither the price nor the conditions are asked, so that a
  second glider landed beside the first (`company_commanders_british`, run `20261224T152946Z`). What a player may do is measured with false.
  Then a call at a place wants it in sight, revealed a step earlier, and a glider open ground as well: refused at one place it lands at another (`probe_glider_conditions`), so that the case
  tries several in turn.
- A package is bought on its player's own ground alone: a squad an earlier step sent after a target stands elsewhere, and the order is refused without a word
  (`probe_package_done`, run `20261224T161322Z`).
- SCAR is Lua 5.0: `table.getn`, `math.mod`, no `#` operator. Its `string.lower` returns the text unchanged (run `20261224T074345Z`): compare names as they are written. Rules are keyed by their function,
  so the harness drives every step from one interval rule; never re-add a rule from inside itself.
- Check each link of the chain separately (garrison repair: inside, marked, ordered, repairing at
  the vanilla rate, stopping, unmarked), so that a failure names the broken link.
- Long shots need a clear line of fire. On `2p_argentan_crossroads` hedges and buildings block
  many lanes, and which ones depends on the start: a gun left alone then does not fire, and an
  ordered one drives closer. Measured on 2026-11-22 (lanes 20 + 10 k m from the start, towards
  the centre, 70 m long): from the western start 70, 90 to 130 and 150 were clear; from the
  eastern start 70 and 100 were clear and 30 to 50 and 110 blocked. A shot that only fails proves
  nothing until the same lane has carried a shot. The range cases and probes that measured this
  were withdrawn with the range change; they are in Git history at commit `d377837`.
- A weapon a squad must pick up is laid beside its own men (a man's position plus under a metre), not a
  few metres from the squad: fences and hedges on `2p_argentan_crossroads` left weapons laid 3 to 7 m
  off out of a squad's reach at some spots and starts, so a pick-up failed there and passed elsewhere
  (`squad_weapons_drop`, runs `20261209T190745Z` to `194944Z`; `squad_weapons_crews`, `183711Z`). A
  lane clear for a shot is not clear for walking: `SLOC=1` is the south-western start, and its lane 70
  runs through a fenced village near 113 m.
- Near the map edge a spawned squad is moved to where it fits, so a distance is what the case
  measures (`World_DistancePointToPoint` of the two positions), not what it asked for: in a lane
  150 m from the start, trucks asked for 60 and 75 m away stood 43 and 57 m away, and soldiers asked
  for 32 and 41 m away stood 27.9 and 34.2 m away (`blitzkrieg_weapons`, run `20261206T104953Z`; that
  case leaves lane 150 out and checks the distance it measured).
- SCAR has no `os.clock` (`os` lacks it), so a rule's processor time cannot be read in game; what rules
  cost is measured as wall seconds per game minute from the runner's timeline, with the rules removed
  (`Rule_Remove`) and added back in turn in one game (`batch_load`, run `20261206T200151Z`).
- Whether a squad fires at a target it was ordered to attack: the harness's `TZ_FireScene(shooter,
  target, heal)`, polled with `watch()` and read with `fired()` and `detail()`: the target's loss of
  health from the order on (its death too), or the shooter attacking at two moments 1.5 s apart, 2 s
  after the order on. A slow gun reads as attacking only in the second of each round (the M21's mortar
  13 to 26 s after the order, then about 12 s apart, run `20261210T000443Z`; the 75 mm howitzer once
  took more than 45 s, run `20261210T011031Z`), so a fire window is 60 s.
- A vehicle a case destroys (`SGroup_DestroyAllSquads`) leaves its hulk where it stood. A lane that
  several scenes use in turn is cleared by despawning first (`Squad_DeSpawn` on each squad, then the
  destroy): in `blitzkrieg_vehicles` (run `20261209T232005Z`) the M24 held fire for 45 s at a truck
  placed where an earlier scene's truck had been destroyed, and fired at once in a clean lane (run
  `20261209T234013Z`). A weapon on a mount that does not face forward reaches only its own arc, and
  the vehicle does not turn its hull for it (`tracking.normal.max_left` and `max_right` around the
  hardpoint's `heading`; `pivot_only` false): the M15A1's mount faces the rear, so its target stands
  behind it.
- A team weapon a case needs in a given place is spawned there (`Util_CreateSquads`), not moved: a
  towed gun moved by `Squad_SetPosition` took no attack order, and a Nebelwerfer takes none at all, so
  a case fires its barrage at the target's spot (`Cmd_Ability`) with the munitions it costs
  ([measured](blitzkrieg-architecture.md#measured-in-game); `blitzkrieg_teams`).
- Squads move by themselves when they meet the enemy: their squad AI plans
  ([infantry-behaviour.md](infantry-behaviour.md)) take them to cover, toward the enemy or away from
  it. A case that measures a weapon's range from where a man stands sets both sides' retaliation and
  reaction plans to the stock `empty-plan` (`Squad_SetRetaliationPlan(squad, "empty-plan")`,
  `Squad_SetReactionPlan`), as stock `groups.scar` makes a squad "act dumb": with their plans, a
  one-man holder and a one-man target 34 m apart each stepped about 2 m back and stood 36.2 m apart,
  out of a 35 m weapon's range, and neither fired again (`blitzkrieg_weapons`, run
  `20261206T114030Z`). `Squad_GetAttackTargets(squad, group)` fills `group` with the squad's
  current targets, which tells "cannot reach it" (none) from "does not fire at it".
- `Squad_IsAttacking(squad, 1)` also answers for the second before the call: a squad whose target is
  replaced by one beyond its range still reads as attacking just after (`blitzkrieg_weapons`, run
  `20261206T084812Z`: every weapon "engaged" 41 m away right after a fight at 32 m), so a case ignores
  the first 2 s after it sets a scene. A price is read exactly with the tester's income stopped
  (`Modify_PlayerResourceRate(me, RT_Manpower, 0)`, and munitions and fuel): the same run took about
  19 manpower of income between the reading before a click and the one after the queue.
- `SGroup_GetAvgHealth` divides by the squad's full size, its dead men included: a US line squad cut
  to one man at full health read 0.17 (run `20261206T093255Z`). Read each living man's
  `Entity_GetHealthPercentage` instead, and heal with `Entity_SetHealth(entity, 1.0)`. A squad's men
  also stand metres in front of its centre, so a range measured from a squad's position to a whole
  enemy squad is short by that much (an M1941 with the BAR's 35 m hit a squad whose centre stood
  40.8 m away, run `20261206T091117Z`): cut a target squad to one man. On `2p_argentan_crossroads`
  from the western start, a target in lane 70 (`TZ_NearStart(47 to 56, 70)`) lost health while the
  tester's only squad neither fired nor moved, at 32 and 41 m alike (runs `20261206T091117Z`,
  `094430Z`, `101829Z`; the cause was not found): `blitzkrieg_weapons` leaves that lane out.
- Arguments measured in game (2026-11-22): `Squad_IsAttacking(squad, seconds)`;
  `Player_CanSeeSquad(player, squad, all)` needs its third, boolean argument; `Squad_CanSeeSquad`,
  `Entity_CanSeeEntity` and `Entity_CanAttackNow` refused every two- to four-argument list tried.
  `Util_CreateSquads`'s eleventh argument (`spawn_facing`) sets the direction a squad faces, which
  matters for guns with a limited arc. Measured on 2026-11-26: `Squad_IncreaseVeterancyExperience`
  takes four arguments (squad, experience, `false`, `true`) and refuses two or three, and Panzer
  Elite vehicles keep only 90 % of what it gives (`veterancy_five_ranks` measures the share and makes
  up the rest); `Misc_SelectSquad(squad, true)` selects a squad, and refuses the squad alone.
  `Cmd_Upgrade(sgroup, upgrade, 1, false)` buys a squad upgrade with its requirements checked (a
  refused one is not bought), `Cmd_InstantUpgrade(sgroup, upgrade)` buys it at once, and
  `Cmd_InstantReinforceUnit(sgroup, count)` reinforces without cost.
  Measured on 2026-12-01 (`probe_squad_weapons_*`): `Squad_GetGameID(squad)` returns a number;
  `SGroup_ContainsSquad` takes a squad id as its second argument and refuses a squad;
  `Squad_GetSlotItemAt(squad, i)` returns numbers that are not equal to `BP_GetSlotItemBlueprint`
  values, so count a kind with `Squad_GetNumSlotItem(squad, item)`; `Squad_RemoveUpgrade(squad,
  upgrade)` removes a squad upgrade; `SCMD_SlotItemRemove` empties a squad within the
  `Command_Squad` call. Measured on 2026-12-02 (`probe_build_squad_call`, `probe_weapon_production`):
  no script call makes a building produce a squad (`Command_EntityExt` with `CMD_BuildSquad` is
  accepted and queues nothing), so a case that needs a produced squad places it with
  `Util_CreateSquads`; `TZ_FindOwnEntity(position, radius, blueprints)` finds the tester's building or
  vehicle (the British HQ truck is a vehicle squad's entity, which `World_GetEntitiesNearPoint` does
  not return); `GE_SquadKilled` is a squad event (`Rule_AddSquadEvent`), not a player event;
  `Entity_GetHeading(entity)` returns a vector with `x` and `z`; `BP_GetID(blueprint)` returns a number.
  A British truck has two production queues, its squad's (`Squad_GetProductionQueueSize`) and its entity's
  (`Entity_GetProductionQueueSize`), and works on both at once: the HQ truck made weapons in the one (run
  `20261202T141008Z`) and, an AI's first two, in the other (`20261226T233031Z`), which a case that read the
  squad's alone never saw and then counted as never bought. `TZ_ProductionQueue(entity)`
  returns the queued blueprints of a building or of a vehicle squad's entity (`weapon_production_ui`,
  runs `20261202T141008Z` and `142245Z`). A soldier who dies may drop the item he holds (`drop_rate`), so a case that
  needs a squad with more weapons than men takes the men first and lets the squad pick the weapons
  up.

**Probes** (`probe_*.scar`) measure an engine fact a design depends on, with info lines; they fail
only when the fact cannot be measured. Facts measured so far, with their probe, are in
[`blitzkrieg-architecture.md`](blitzkrieg-architecture.md#measured-in-game).

### Testing the skirmish AI

Measured on 2026-12-03 (`probe_ai_state`, runs `20261203T172050Z`, `172352Z`; the facts in
[weapon-production.md](weapon-production.md#measured-2026-12-03)):

- **Only the opponents and a teammate are AIs.** The launcher's opponent is an AI player
  (`AI_IsAIPlayer` and `AI_IsEnabled` true, difficulty 2, Hard); with `--ally-race`, a teammate and two
  opponents are (`probe_ally_reinforcement`, run `20261205T172619Z`). The tester's side cannot be
  handed to the AI:
  `AI_Enable(tester, true)` raises nothing and changes nothing, and `AI_GetDifficulty(tester)` raises
  "CpuPlayer 1000 not enabled". A case about the AI tests the opponent, one army per run
  (`--enemy-race`), against a passive tester.
- **The AI writes no log a run collects.** Its `print` and `aitrace` lines appear in no log file, and
  its state has no `Scar_DoString` that reaches SCAR. A case judges the AI by what it does: its queues,
  resources, squads and buildings. Its errors do reach a log: the AI log (`ailog.*.txt`, which the runner
  collects with the others) names a function its scripts lack, the cause of "Fatal AI Error - Execution
  Paused" on screen, after which that AI does nothing more ("failed to call tactic demand function
  TacticDemand_NearEnemyClump_M21_Mortar_HE", `blitzkrieg_vehicles`, run `20261209T222447Z`). The runner
  ends a run at such an error and fails every run whose AI log holds one ([Fatal errors](#fatal-errors)).
- **Asking the AI a question.** `AI_DoString(player, code)` runs Lua in an AI player's script state.
  The code can answer through something SCAR sees: `probe_ai_state` makes the AI ask its shop for a
  different weapon stand-in per question when the question's condition holds, and records which
  weapons the shop makes. Shorter, for a look by hand: the AI's state has Lua's `io`, so that it writes a file in the game's folder itself
  (`probe_ai_answer`, run `20261223T210954Z`; `AI_DoString` brings no value and no error back). Its scripts explain their choices through `trace`
  functions; one put to a file told why no more defences came:
  `AI_DoString(ai, "strategy_defence_purchase.trace = function(msg) local f = io.open('ai.txt', 'a') f:write(msg .. '\\n') f:close() end")`.
  Remove the file afterwards.
- **Difficulty.** `AI_SetDifficulty(player, AD_Standard)` reaches the AI's own `s_diffLevel` within
  3 s (`AD_Easy` 0 to `AD_Hardest` 3).
- **Steering a chance.** A stock AI rule that rolls dice once a game can be pinned through
  `AI_DoString` so that a case cannot pass by luck: `ai_kampfkraft_centre` sets the roll to its worst
  value, so only a rule without the roll passes.
- **What the AI does with its own munitions.** A case that gives the AI resources shows what it can
  do; `probe_ai_weapon_economy` gives none and shows what it does in a game.
- **A passive tester can lose.** With a win condition loaded (`--win-condition zannihilate`), an AI given
  resources destroyed the tester's HQ, the game ended in its game-over dialog, which waits for a click,
  and the run waited for its timeout (`game_options`, run `20261210T003137Z`). A case that gives the AI
  resources makes the tester's buildings invulnerable from its start
  (`EGroup_SetInvulnerable(Player_GetEntities(tester), true)`, as `game_options` and
  `blitzkrieg_vehicles` do).
- **Making the AI build a given squad.** Its own purchases are not a reliable control: in one of four
  runs the Wehrmacht AI, given 3000 manpower and its unlock buildings, made no vehicle in 300 game
  seconds. Ask it instead (`AI_DoString` with `Request_Production`, as `game_options` does), in the
  harness's task group `TZ_AI_REQUEST_GROUP` (20), at a building beside the AI's own start, with room
  in its caps: a vehicle needs vehicle cap, which starts at 0 for most armies
  (`Player_SetMaxPopulation(player, CT_Vehicle, 20)`; the game holds it at 25, and the personnel cap at
  125). Asked at buildings placed mid-map or without that room, it made nothing
  ([measured](blitzkrieg-architecture.md#measured-in-game)). Measured on 2026-12-10
  (`blitzkrieg_vehicles`, run `20261209T233434Z`): asked in group 13, which Hedgefire's weapon purchases
  use, a request that waited for a busy building was lost, because the stock budget system kills the
  requests of its budgets' groups that have not started; and an AI given 30,000 of each resource filled
  its personnel cap with its own army by game second 660 (124 of 125) and made nothing more. A case
  that asks for many squads therefore turns the AI's own unit purchases off,
  `AI_DoString(player, "EnableComponent(false, COMPONENT_BuildUnits)")` (the stock designers' switch,
  which Hedgefire's weapon purchases obey too), and kills its own requests that are left between
  phases (`Task_KillInactiveTasksInGroup(s_selfplayer, group)`).
- **A case that sets the AI's doctrine** turns its commander tree purchases off first
  (`AI_DoString(player, "s_commandtree_enabled = false; Task_KillInactiveTasksInGroup(s_selfplayer, TGROUP_CommandTree)")`):
  the stock AI asks for a doctrine every 10 s while it holds none, and that request may wait behind the case's
  own; in `blitzkrieg_vehicles` it came 166 s into the phase without a doctrine and the AI made a squad the
  phase refuses (run `20261210T123833Z`). Check the doctrine at the phase's end as well as at its start. So with
  any upgrade a case switches: the Panzer Elite AI bought its light and heavy arms upgrades itself, which the
  phases switched, and made neither Tiger (run `20261210T133124Z`); `blitzkrieg_vehicles` therefore also removes
  the AI's tech and add-on budgets and ends its build order
  (`ai_budget:remove('BUDGET_Tech'); ai_budget:remove('BUDGET_AddOn'); s_buildorder_phase = false`, with their
  task groups' inactive tasks killed).
- **Whether a truck sets itself up depends on the spot**, and what makes a spot good is not established: of two trucks at a tester's start one stayed packed
  (`ui_building_research`, runs `20261223T181644Z`, `204444Z`), and both beside points captured by script (`221543Z`). For a panel alone `TZ_SetUpTruck` does.
- **A British AI's producers are trucks.** Its HQ truck stands set up at its start; a case spawns its Field
  Support and Armoured Command trucks on a spot in its territory (`World_IsInSupply`; the eastern start's
  40 m towards the centre and 30 m aside lies outside it) and sets them up (`TZ_TruckSetupSteps`), and spawns
  its officers, whose upgrades the trucks' vehicles need (the race's start actions hold each while its
  Lieutenant, Captain or Command Tank lives); the AI's production then makes a truck's squads on request
  (`blitzkrieg_vehicles`, run `20261210T075843Z`).

### Screenshots

`TZ_Capture(name)` asks the runner for a screenshot of the game window; give the next step a
`wait` of a few game seconds, because the request travels through the scarlog, which the runner
follows while the game runs. The PNGs land in `local/runs/<run>/screens/`, listed under
`screens` in `result.json`. Before a capture, aim the camera and select what the player would
select, as `ui_garrison_repair.scar` does:

```lua
Camera_FocusOnPosition(Entity_GetPosition(structure()), false)
Misc_SelectEntity(structure())
TZ_Capture("hq-2-repairing")
```

A case that brings the match to its own end cannot go on: the game's dialog ("You are Victorious!") holds the simulation, and no
rule runs any more. `TZ_CloseFromOutside(seconds)` tells the result at once, and the runner takes a last picture ("at the close")
and closes the game that much later (`stonewall_end`).

The full frame is 2560 by 1421 on this machine; the command panel is the bottom right corner.
`Camera_FocusOnPosition` does not put a squad at the frame's centre (a Panzer Grenadiers squad's
badge stood about 100 pixels left of it and 150 above), so find the badge in the full frame first.
Crop and enlarge the area that matters before judging small details (the art environment
`local/tools/art-venv` has Pillow). To tell two textures apart (a lit and a plain button), compare the
mean colour of the button's centre with that of each texture rather than judging by eye
(`probe_toggle_icon`).

A soldier's weapon is in front of him, and an idle soldier turns: a close-up of one facing away
showed no weapon although he held one (`probe_held_weapons`, runs `20261202T160400Z`,
`20261202T180342Z`). Turn him first: `SGroup_SnapFacePosition(group, position)` turns a squad at
once, and a point 10 m along +x and 10 m along -z of him (`Camera_SetOrbit(0)`) shows his front and
right side. A muzzle flash lasts a fraction of a second: capture a burst of a few frames a few tenths
of a game second apart (`held_heavy_machine_guns`).

A capture takes about 0.6 s, and the runner takes them one after another, so requests that come
faster queue up: a frame can show the scene a second or two after its request. In
`probe_toggle_icon`, the last two of 16 captures requested half a second apart were taken after
the next step had switched the toggle off. Give the step after a capture a `wait` of a few
seconds when it changes what the capture must show, and compare the PNG file times with the
step times when a frame looks wrong.

### Speed

A case runs faster than real time: `--speed 8` by default. Measured on 2026-12-02 with
`probe_sim_rate`, from the runner's `timeline` (the wall second at which each line was seen):

| What was set | Game seconds per real second |
| --- | --- |
| Nothing (`getsimrate` reads 8) | 1.0 |
| `Scar_SetSimRate(16)`, `(32)`, `(64)` (run `20261202T125942Z`) | 1.0: accepted, and nothing changes |
| Console `setsimrate(16)`, `(32)`, `(64)` (run `20261202T130726Z`) | 2.0, 4.0, 7.8 |
| Console `setsimrate(64)` with the opponent's AI playing (run `20261202T131729Z`) | 8.0 |

- A rate set while the case loads is lost: `getsimrate` read 8 half a second later, and the first 20
  game seconds ran at real time (run `20261202T131729Z`); an AI game whose rate was set that way ran
  at exactly real time (run `20261202T131158Z`). Set again at game second 20, the rate held, also
  after `AI_Enable` was called for the tester (8 times real time in both phases; that call gives a
  person's side no AI, [Testing the skirmish AI](#testing-the-skirmish-ai)). So the harness asks the
  console for the rate every game second (`TZ_RATE_CHECK`, through `Scar_DoString`) and sets
  `setsimrate` to 8 times the speed (`-hedgefire_speed`, from the runner) whenever it differs; the
  first tick sets it, and the run's last info line says how often it was set. A case that needs real
  time sets `TZ_MAX_SPEED = 1` before `TZ_Run`.
- `TZ_Capture` returns the game to real time, and the steps wait `TZ_CAPTURE_HOLD` (2) game seconds
  before the speed comes back, so the runner, which reads the log every 0.5 s and needs about 0.6 s
  per capture, takes the frame the case asked for. `TZ_Finish` waits for a pending capture. At speed 1
  nothing changes.
- The cases measure game time (waits, polls, timeouts, the watchdog), and the simulation advances in
  the same ticks at any rate, so a check means the same at any speed. A scene with much to simulate
  may not reach the speed asked for; it then runs as fast as the processor allows.
- Checked on 2026-12-02 against real-time runs of the same cases: at speed 8 the regression cases
  passed with the same checks (`veterancy_five_ranks` 65, `base_reinforcement_hq` 27,
  `squad_weapons_capacity` 10, `squad_weapons_drop` 64; runs `20261202T133237Z` to `133706Z`) in
  323 s instead of 847 s. A round of fourteen runs took 15.8 minutes instead of 33.2, and a skirmish
  of twelve game minutes against the AI 139 s instead of 786 s (its twelve minutes in 92 s).
- Where the rest of a run goes (run `20261202T125942Z`, from the times in its warnings log): the
  process writes its first line after 4 s, the engine and graphics set-up take about 22 s (15 s of it
  between the DirectX 10 adapter list and the DirectX 9 device), the front end 1 s, the map and
  mission about 16 s; the case's first line came 43.5 s after the start, and quitting takes under a
  second. These do not depend on the speed.
- Several cases in one game process would skip the process and engine start (about 27 s a run), not
  the map. It was probed on 2026-12-02 (scratch launcher, bootstrap and case, not kept) and is not
  possible without input: a mission ended by script never reaches the launcher's `SCRIPT_After`.
  `Misc_AbortToFE` and the console's `abortgame` end it as a player leaving ("network abort"), and
  the skirmish's own ending (`World_SetPlayerWin`, then `World_SetGameOver`, as `scar/wcutil.scar`
  does) as a normal game over; each opens the game-over dialog, which waits for a click (runs
  `20261202T143617Z`, `144047Z`, `144416Z`). Going on would need the runner to press that dialog
  with posted input, and whether `SCRIPT_After` returning true then starts another game is unknown.
  The owner chose to stop there and keep one case per game at speed 8 (2026-12-02).

### Hearing what the game plays

A picture shows what is drawn. For what is heard, `dotnet run scripts/record-game-sound.cs -- OUT.wav SECONDS` records the sound of the game that starts next, and nothing else that sounds
on this PC (Windows' process loopback). Start it before the runner, which needs `--sound`. Its first line gives the time of day at which the file begins; the warnings log has the one at
which the match began ("GAME -- Starting mission"), so that a place in the file is a second of the match.

- **Speech alone:** a case turns the other kinds down with `Sound_SetVolume("Music", 0, 0)` and `Sound_SetVolume("SFXMaster", 0, 0)`; the engine's kinds are Music, Menu, LoadScreen,
  SFXMaster, Speech and SinglePlayerSpeech. Then whatever sounds is a voice, and a speech recogniser reads it (faster-whisper, large-v3, each stretch of sound by itself):
  `stonewall_warnings` and [unit-voices.md](unit-voices.md#proof).
- **Quietly:** the game may play at 4 % of its volume in Windows' mixer. The recording is taken after that volume, in floating point, and loses nothing. Windows remembers it for the
  game's file, so set it back to 100 % before the run ends (the case waits five seconds after its last line for that).

### A click from the case itself

`TZ_BuildingTabs(steps)` checks the three building selectors with a posted click and then the game's default F3, F5 and F1 shortcuts.
The runner accepts only these three `building-key` values. It addresses the game window directly. Each view starts with a click
on the ground to clear the previous selection. Inspect the panel after each press against an ordinary base with both buildings present.

`TZ_Click(cell)` presses a cell of the command panel (1 to 12) of what is selected: the case logs the request and the runner posts the
click into the test game's window within 0.5 s, as it takes a capture; the physical mouse does not move. For what only the interface can
do and nothing in the case depends on the moment, such as opening a squad's build menu (`ui_build_menus`). The case runs at real time
(`TZ_MAX_SPEED = 1`).

### Interactive cases: buttons pressed by posted clicks

The runner handles the Spotter case's two recorded requests at client position 1921,1248. It sends a
hover to the test process, captures the tooltip, then posts one click. On 2026-12-28 the button took
nothing away from the base. Beside HQ it took 200 manpower once and the second man joined in
10.75 seconds (run `20261228T102054Z`, pictures 2, 4 and 5).

What only a button can do (making a unit or a weapon: no script call makes a building produce) is
checked by an interactive case that runs at real time (`TZ_MAX_SPEED = 1`), sets the scene, and
watches every 0.25 s while the agent presses the buttons with posted clicks in the test game's window
(the `windows-ui` tools: `capture_window`, then `click_window` with the capture's window coordinates;
no physical input, no focus taken). The case judges what happened itself and ends when the scenario
is done (`weapon_production_ui`). Posted clicks need the owner's permission for the feature (given for
base reinforcement on 2026-11-30, weapon production on 2026-12-02, and on 2026-12-05 for the lobby of
[game-options.md](game-options.md), including the disc prompt and the Relic Online login that open
over the main menu, the sniper's Spotter button, which its purchase box button replaced in Revision 2,
and the shops' new pages) and go only to the test game's window.

- Command panel cells in window coordinates on this machine (2560 by 1421 client): columns x = 2026,
  2128, 2230, 2332; rows y = 1197, 1298, 1395 (cells 1 to 12 row by row; 12 is the rally point). The
  production queue's first place is at (1290, 1385), the next ones from (1392, 1400) every 76 pixels;
  a click on a queued item cancels it. A right-click on the ground with a building selected sets its
  rally point.
- Give the panel a moment after a page or menu button before the next click: a click right after it
  pressed the button the main mode still showed (run `20261202T142110Z` queued a British squad).
- Look at the building's production queue before each press (`capture_window`; the first place at
  (1290, 1385) is dark when empty): one posted click once queued the .30 cal team twice, and the second
  team, made during the next team's check, raised the population by twice that team's own
  (`blitzkrieg_teams`, run `20261210T011031Z`; the capture before the next press showed it queued). The
  price, read as the team is queued, was taken once. Seen on 2026-12-10 (`blitzkrieg_teams` British, run
  `20261210T084502Z`): a click on a team button its second unlock step still greyed queued nothing for the
  20 s the case watched, and the team entered the queue at its price as soon as the step came, with no
  further click (the capture showed one in the queue, so the case's next press was skipped). Whether the
  interface keeps the refused order or the simulation does was not separated; the US lock test's .30 cal
  team may have been queued twice so.
- The legacy shop cases send `ACTION` lines. The runner accepts a cell only with its matching panel
  coordinates, and a queue cancellation only in slot two. It posts presses in order to the test process
  and records them on the timeline. Tooltip hints in the text require separate visual inspection.
- The release set uses the playable `stonewall_boucamps_town` operation. The old `stonewall_boucamps`
  starts the unmodified stock script and leaves the test with no Hedgefire data. For the warning case
  the two tanks are ordered to attack the target squad. The Pioneer kit and both of the Captain's
  Victor Targets use their current command pages. The two butterfly bomb orders share a 120-second
  timer, so the case allows it to finish between orders.
- The British team case grants Royal Canadian Artillery and its first node for the 4.2-inch mortar.
  Without those prerequisites the Field Support Truck has an empty cell five. On 2026-12-28 the
  corrected case charged 440 manpower and produced the crew in 61.5 seconds (`20261228T082550Z`).
  The British commander case also checks that the company alone cannot buy the team.
- The US weapon capacity case opens the paratroopers' second command page before buying recoilless
  rifles. In `20261228T114510Z` six men carried six rifles after three purchases. The British side
  in the AI weapon production case supplies a Cromwell as the opposing tank. In `20261228T113951Z`
  the Panzer Elite AI responded with a Pak 36.
- The five US airborne weapon drops share `allied_paradrop_weapons`. A landing in five seconds
  leaves the 20-second gun or 40-second mortar timer running. Waiting between calls left all 36
  checks green in `20261228T113627Z`. The Panzer Elite incendiary grenade uses the second
  command page and 15 munitions (31 checks in `20261228T113622Z`).
- The stationary stock tanks now have 55 m of sight (35 m plus 20 m from `tankmoving_penalties`).
  The original 42 m target and the first 62 m probe were already visible without a commander.
  Keep the tank on its original lane and request a truck 68 m away. All four games placed it at
  66 m. The commander extended sight to 70 m and the truck came into view only when he boarded
  (`20261228T114605Z`, `T114730Z`, `T114849Z`, `T115126Z`).
- The four Sector Propaganda abilities share one 240-second timer per player. Buying the
  next phase leaves that timer running. After allowing it to expire each level charged
  90 munitions and all 52 checks passed (`20261228T121202Z`).
- For Tank Hunter, Mark Target uses the Panzergrenadiers' second page. The two anti-tank
  grenades are on the first. Use the squad's actual page button to return. All 26 checks
  passed in `20261228T173758Z`, including refusal before unlocking both orders.
- In the US AI defence test four phases can last 1,500 simulation seconds each. The watchdog
  now covers every phase plus the transitions. The wall-clock allowance is 2,100 seconds.
  Two runs reached the end and recorded the remaining gameplay failures (TASK-23).
- A building a case places outside the tester's territory makes nothing: every button of its panel
  shows greyed, "Requires: Must be in territory" (the US Motor Pool placed 75 m out along x,
  `blitzkrieg_teams`, run `20261209T083716Z`). `World_IsInSupply(player, position)` tells a spot in
  the player's territory; `blitzkrieg_teams` places its buildings only there and captures each
  building's panel before it is pressed. `blitzkrieg_vehicles` checks each spot so since 2026-12-10, when the
  tester's Wehrmacht Panzer Command, placed 65 m out, showed every button greyed in its captures
  (run `20261210T103224Z`).
- A vehicle that fires only as a player fires it needs the player's step first. The Wehrmacht Möbelwagen's
  37 mm turns to an anti-aircraft mode whenever it moves (its flaps ability), in which no ground target suits
  it: ordered to attack infantry it held the target 60 s without a shot, and fired within 2.5 s once its ground
  fire toggle was ordered (`Cmd_Ability` on the squad, while it stands). The Sturmtiger's rocket searches no target
  and fires by its targeted ability only, at a spot, and that ability may not aim into the fog while the Sturmtiger
  sees 20 m and fires from 35 m on: ordered at a spot in the fog the order was dropped (no munitions spent, its
  cost and prerequisites skipped too), and at a spot revealed in the same step it fired once in five; revealed
  (`FOW_RevealArea(position, radius, seconds)`) 2 s before the order, it fired four times of four (probe runs
  `20261210T104532Z` to `110215Z`).
- `TZ_SetUpTruck` (the setup upgrades alone) makes a British truck a reinforcement point
  (`base_reinforcement_hq`), but a Field Support truck set up so where it was given, beside a
  structure, took a team's price and made nothing (`blitzkrieg_teams`, run `20261209T085822Z`); which
  of the two, the upgrades or the spot, was not separated. A case that needs the truck to produce
  drives it to open ground and orders its own setup ability (`commonwealth_truck_setup_instant`,
  `Cmd_Ability(group, ability, its position, nil, true)`): set up in 6.5 s, a team made in its time
  (run `20261209T095041Z`). The harness's `TZ_TruckSetupSteps(name, group, spot, patience)` returns these
  steps (`blitzkrieg_teams`, `blitzkrieg_vehicles`), and `TZ_TruckSetupBeside(name, group, spot)` a function to call once a second
  beside the steps of a case that goes by the minute (`ai_weapon_production`); a truck that stands unset is ordered again every 15 s for
  `patience` game seconds (30 unless given): an AI's truck is driven by its AI too, which set its Field
  Support truck up 55 m from the spot a case gave it, after the case's first 45 s (`blitzkrieg_vehicles`, runs
  `20261210T074650Z` to `075843Z`; the AI's trucks take 240).

## Diagnosing individual assertions on the 1.2.0 build

- In `company_commanders_wehrmacht --race axis --part axis_defense`, the initial grid can have only eleven
  supplied sites. Eight completed jobs and three rejected placements left no site for the Pantherturm.
  Keep the initial grid in order, then search along the sides of the base and between grid points. Sites must
  be in supply, at least 14 m apart and at least 16 m from the player's buildings. An exhausted list fails
  explicitly. A successful construction still requires the structure and crew.
- `infantry_behaviour --game-option SLOC=1` logs the individual soldier distances and target position
  before and after the close attack. The three US Engineer D2 trials still request a start at 85% of
  their 20 m range and use the same 12 m bound. Actual spawn positions can vary.
- In `officers`, record the position and movement state two seconds after the retreat flag drops.
  For an accepted retreat, wait for the gun crew to stop within the same 45 second deadline. Keep the
  original distance limit. The earlier failed run did not record movement at the time of measurement.
- In an isolated game, `ai_weapon_production --enemy-race allies_commonwealth --part shop_trace --game-option SLOC=1`
  also writes `hf-shop-<run token>.txt` in the test game folder. Read it alongside the minute samples.
  Each line records the AI's available infantry and anti-tank weapons, receiving capacity, production
  activity, desired class, next purchase check and build component. Each line is a sample. It cannot
  establish the exact moment of an order between two samples. Keep the trace with the private report.
  Run `20270102T100412Z` showed zero choices through 180 s and 13 infantry choices at 240 s.
  The queue recorded a BAR at 184 s and a Bren at 274 s. After the opposing tank appeared at 540 s,
  the AI queued a bazooka at 544 s and a PIAT at 1054 s. It handed over three items and placed one.
  The earlier missed purchase showed one receiver with room and one shop, but had no trace of which
  weapons the AI could produce.

## Crashes

A crash in the first seconds ends the process with exit code `0xFFFFFFFD` (4294967293) and opens
the BugSplat reporter (`BsSndRpt.exe`, window "Error Report"); the dump lands in
`%TEMP%\CoH*.dmp`. The runner retries such a start (up to three attempts) so the case still
reports its checks, closes the reporters its crashes opened, records each attempt in `result.json`
and fails the run. The start-up check (`--boots N`) does not retry: it measures the crash rate.

The same exit code minutes into a run, with `DXGI_ERROR_DEVICE_REMOVED` and "Display device has been removed" in the warnings
log, is the graphics driver's reset and no fault of the case: Windows' System log then holds an error of `nvlddmkm` (153), and the
game closes when it next needs a texture, five minutes later in the one seen (`20261226T235734Z`). Run it again.

On the 1.2.0 candidate, four interrupted tests had both that error and a matching Windows event. The original
results and timings are in the private release archives. Each affected test ran again on its own with the same
arguments and payload. The new runs on 2027-01-02 passed on the first attempt at 05:14:25 UTC (Stonewall),
05:20:14 (officers), 05:22:47 (Stonewall seats) and 05:26:03 (a guest leaving Stonewall). In the last run,
the guest closed after 295 seconds and the host finished all five scene checks after 532.6 seconds.
Neither machine reported a sync error. The original fatal exits remain failures. A later successful attempt
on the same result record cannot qualify an interrupted run for release.

`scripts/read-crash-dumps.py` names, for each dump, the faulting module and offset and the data
files on the crashing thread's stack, which usually include the file being loaded (setup of its
git-ignored Python environment in the script's header).

### Leaving a match with soldiers in houses (2026-12-26)

- **Symptom.** A Stonewall match of 29 minutes passed all its checks and then ended with 0xFFFFFFFD (`stonewall_match`, run `20261226T152845Z`): an access violation at
  `SimEngine.dll+0x691d4`, reading through 0.
- **Cause.** As a match is left the engine deletes its houses, and whoever stands in one dies with it. Some soldiers put their weapon on the ground as they die (Volkssturm,
  Panzerjaegers, Stormtroopers, Rangers, Assault Squads, Canadians, ...: `health_ext.death_actions` with `action\ability_action\spawn_entity`, copied from Blitzkrieg). A world that is
  being deleted makes nothing (`EntityManager::CreateEntity` gives 0), and `SpawnEntityAction` (`WW2Mod.dll` 0x101E3510) handed that 0 on. So every kind of match could end that way, for a
  player who quits as for one who has won.
- **Reproduced** by `stonewall_leave`: such a squad in each of four houses, then the end (`20261226T154339Z`).
- **Cure.** Hedgefire's engine module ends the action where nothing was made (`scripts/templates/leaving-world.asm`, module version 13).

### Overrides of buildings with panel data (2026-11-09 to 2026-11-12)

- **Symptom.** With garrison repair's 246 house overrides deployed as loose files, 12 of 30 starts
  crashed within two seconds; the stock game crashed in none of 30. Every dump: access violation
  at `WW2Mod.dll+0x3147d4` while loading a house's panel file
  (`Data:Art\Models\...\<house>.puax`), in seven different houses.
- **Cause, in the engine.** A building panel file lists each panel's neighbours by index, and a
  neighbour of -1 stands for none: 236 of the 254 stock panel files hold such entries (3,012 in
  all, mostly in `Location1`). The loader treats -1 as "no list" where it turns list offsets into
  pointers (`WW2Mod.dll+0x3151e3`), but the function it then calls (`+0x314710`) walks the entries
  of each list without checking for -1, and so reads a value of "panel -1", 32 bytes before the
  start of the panel array (panels are 136 bytes). That read returns garbage harmlessly unless the
  array begins a fresh memory page after an unmapped one; then it faults. The stock data and code
  have the defect; how often it fires depends on the memory layout while the files load.
- **What raises the rate.** Start-up checks of 15 to 30 starts each (2026-11-09 to 2026-11-11; the
  last three rows with the runner's `--boots`, the others with the same procedure from a
  diagnostic script):

  | Deployed | Start-up crashes |
  | --- | --- |
  | Stock game, no mod | 0 of 30 |
  | Mod without any house override | 0 of 15 |
  | Mod, the 246 houses as unchanged stock copies, loose | 1 of 15 |
  | Mod, garrison repair's houses, loose | 12 of 30 |
  | Mod, garrison repair's houses in an attribute archive, file time 0 | 1 of 20, but the houses do not regenerate |
  | Mod, garrison repair's houses in an attribute archive, file time 2026 | 3 of 20 |
  | Mod, revision 8: no houses, 31 HQs and 7 bunkers overridden | 2 of 20, both loading `hq_sp_hells_highway` |
  | Mod, revision 8 without `hq_sp_hells_highway` | 0 of 30 |
  | Mod, first revision 9 draft: 234 houses overridden, each only with an added ability | 1 crash in one case start (dropped before a start-up check; its houses also lost their damage) |
  | Mod, revision 9: no houses, 37 structures and 3 conversion upgrades overridden | 0 of 30 (run `20261111T212101Z-boots`) |
  | Mod, revision 10 experiment: 234 houses with the HQ health settings, written by the fixed RGD writer | 0 of 20 (run `20261111T221844Z-boots`) |
  | Mod, revision 10 (deployed): the same houses, 37 structures, 3 conversion upgrades | 0 of 30 (run `20261111T224905Z-boots`) |

  Every row with crashes above used overrides written by the unpatched RGD writer. The engine
  compares the recorded time of an attribute file in dev mode: with time 0 it kept the stock health
  behaviour of the archived houses (no regeneration, `probe_house_panels`), with a recent time it
  applied the override, as it does for loose files. The decoded attribute data was identical in all
  cases (same blueprint checksums in the session's `datacrc` log); the bytes were not.
- **The trigger, in our tools (found 2026-11-12).** Building files list each panel's vertices in
  tables keyed 1, 2, 3, ..., which the stock files type `table_int` (101). The bundled RGD Suite
  reader reports them as plain tables (100), and its writer typed a table `table_int` only when its
  parent table had numeric keys, so every building file the project rebuilt had panel vertex lists
  of the wrong type. Every rebuilt house took no damage and then collapsed at once, while a
  byte-for-byte copy of a stock house behaved like the stock house. With the writer fixed
  (`patches/rgd-suite-preserve-table-int.patch`; it now rebuilds all 5,268 stock attribute files
  byte for byte, checked by `scripts/verify-toolchain.js`), 234 house overrides started 20 times
  without a crash and took damage as expected. The stock engine defect above is still there; the
  malformed vertex lists most likely exposed it.
- **What was done.** First an attribute archive: `manage.py deploy` packed the house overrides into
  `Hedgefire/Archives/HedgefireAttrib.sga` (the stock game and Blitzkrieg ship houses in
  archives), written by the project's own SGA v4 writer in the layout of the game's `Archive.exe`,
  which crashed (commit `d292d93`; taken for the number of files then, but it is a path of more than 259
  characters that stops it, [release.md](release.md#the-archives)). It lowered the rate to about 1 in 7.
  Then revision 8 of garrison repair dropped every house override (user decision, 2026-11-10, also
  because the regeneration flag made houses invulnerable), and the archive was withdrawn. HQs also
  carry panel data, inside their attribute files; both crashes of the first revision 8 build
  (2 of 20 starts) happened while loading the campaign HQ `hq_sp_hells_highway`, whose data points
  to a church's panel file, so it was excluded. The deployed mod then started 30 times without a
  crash (run `20261111T175226Z-boots`). Revision 10 fixed the writer and overrides the houses again
  (garrison repair gives them the HQ health settings).
- **Not fixed in the engine.** The fault is in the stock DLL, which the project keeps unchanged,
  and the -1 entries are stock data whose meaning (most likely "the ground") other engine code
  relies on. The player saw no start-up crash in normal launches; the rates above come from
  harness starts (windowed, no sound, scripted front end, one start right after another).
- **Open.** The player's own crash of 2026-11-09 19:41 happened during play, at
  `WW2Mod.dll+0x314252`, in the same panel code (`+0x314240`, reading a panel triangle with an
  index far out of range). Its cause is not established.

## Limits

- **Screenshots, not checks.** Button placement, icons and effects are verified by looking at
  screenshots, not by an automatic check; tooltips (they need the mouse) and sounds (`-nosound`)
  are not covered. A short-lived effect such as a kicker shows in some frames only: take a series
  of captures half a second apart (`probe_house_kicker.scar`) before concluding that it is absent.
  The Panzer Elite "choose a path" indicator is lit for about 0.3 s in every 2.5 s
  (`squad_upgrade_flash<n>` in `art/ui/animations/decorators.lua`).
- **Skirmish only**, on one map, but for the [LAN match](#the-lan-match), which tests the way into a match and its
  pace, not the features in it. The campaign has a [separate check through the game's menu](#campaign-check).
- **The squads a case spawns.** `garrison_repair` uses US Engineers; `garrison_repair_armies` runs
  the Wehrmacht's Pioneers, the Panzer Elite's Panzer Grenadiers and the British Royal Engineers
  (`--race axis`, `axis_panzer_elite`, `allies_commonwealth`). Other variants (veteran and campaign
  squads) are covered by data checks and the simulation in the build, not in game.
- **AI players only beside the tester.** The launcher sets up one human tester against one AI, or
  with `--ally-race` an AI teammate and two AI opponents on a four-start map; a case has no second
  person.
- Rates are measured in game seconds over a few seconds, so checks use tolerances (15 % for the
  repair rate).

## Sources

Online research (2026-11-09) found only manual testing through the `-dev` console
(Shift+Ctrl+~, for example `FOW_RevealAll`, `Player_SetResource`; Steam discussion
<https://steamcommunity.com/app/228200/discussions/0/152390014780358357>) and the history of
`-dev` mode (<https://www.corsix.org/content/company-heroes-patch-2300-and-modding>). No automated
harness for this game was found. The pieces above come from the game's own files: the launcher
script inside `WorldBuilder.exe`, and the `localexec.lua` and front-end strings in `RelicCOH.exe`.

Related: [`garrison-repair.md`](garrison-repair.md) (the first feature tested this way),
[`blitzkrieg-architecture.md`](blitzkrieg-architecture.md) (engine behaviour measured with probes).
