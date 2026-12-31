# Game options

New options in the game's lobby, each set on its own and freely combined with Annihilation or Victory
Points: a population cap, low or double income, infantry only, a limited reserve of soldiers, and a
game without Company Commanders; the victory point option gains more values. Requests 2 and 7 of the
owner's batch of 2026-12-05 ([roadmap](roadmap.md#batch-of-2026-12-05)).

Status: **designed and approved by the owner on 2026-12-05** (after the agent's review and the owner's). Built on 2026-12-06: the engine module, the executable, the lobby and the options' effects, each tested in game (below), and every launcher starts the copy; verified with the batch's whole set of cases on 2026-12-07 ([roadmap.md](roadmap.md#verified-together)). Two copies of the game played a LAN match with every option set on 2026-12-27, and its recording back ([Verification](#verification)). Left for the owner's hands: saving and loading, the campaign menu. The plan: plans/2026-12-05-request-batch.md.

## Decisions (owner, 2026-12-05)

- From Blitzkrieg's modes: population caps (150, 200, 250, none), Fun Mode (cap 350 and double
  income), infantry only, fixed victory points. Added at the agent's suggestion: limited reserves and
  low resources.
- Limited reserves: infantry soldiers only; every soldier made or reinforced counts, crews of team
  weapons included; size chosen in the lobby (100, 200 or 300); when the reserve is spent, infantry
  production and reinforcement lock; a counter shows what is left.
- No Company Commanders: a lobby option for every player and the AI.
- All of them are separate lobby options that combine freely; the lobby is redesigned for them, and
  its look and behaviour are tested, LAN included.
- The game's executable may change: "apply the changes carefully and with quality, test obsessively
  so that no negative side effect appears, check visually and behaviourally that everything works,
  and give the change a version that matches it."
- The agent's calls: Fun Mode is the cap 350 with double income, not an option of its own; the fixed
  victory points join the stock victory point option's values; the executable change is made in a
  copy for Hedgefire, which ships ready-made in the release as `HedgefireMod.dll` does, and the
  original executable is never patched for this (the launcher must not write it on players' PCs,
  [hedgefire-design.md](hedgefire-design.md) section 3).
- Hedgefire's executable carries the disconnect-timeout patch, so every Hedgefire player has the 180 s
  grace without the separate `_DisconnectTimeout` tool, which stays for `RelicCOH.exe` (owner,
  2026-12-05, approving the designs).
- Answering the design review: Hedgefire's executable reports **version 2.604** in the menu and to
  the other players on the network, so only players with it share a Hedgefire game (the disconnect
  patch's file reports 2.603, the stock file 2.602). Automated tests may send clicks and mouse moves
  to the test game's own window for the lobby, including the disc prompt and the Relic Online login
  that open over the main menu there ([runtime-testing.md](runtime-testing.md) records the
  permission).

## Decisions (owner, 2026-12-07, after testing from the desktop shortcut)

- **The lobby's new rows do not work:** none of their dropdowns can be chosen, and their items show
  no hover as the stock rows' do, so the options could not be tried in a game. A defect, first in the
  order of work: reproduced, then fixed.
- **The executable:** the changes go into the game's own `RelicCOH.exe`, not into a separate
  `HedgefireCOH.exe` (the owner chose this after being told that the stock game and every other mod
  start from the same file, that a Steam file check restores it, and that the launcher would have to
  write it on other PCs). The untouched original stays beside it as `RelicCOH.exe.original`; the
  stock game and the other installed mods are tested with the patched file. Built on 2026-12-07
  ([The executable](#the-executable)).
- Measured before moving the patch (2026-12-07, scratch probes, the patched executable started with
  other modules): the stock game's and Blitzkrieg's front ends reach their lobbies, which show only
  their stock rows (their screen has no `cboOption3` to `7`), but **starting a skirmish there ends
  the game**: `GAMEINFO -- option out of range`, `UIFrontEnd::StartGame: Mod failed validation: 16`,
  `FATAL EXIT` (stock `WW2Mod.dll`, which does not know Hedgefire's five options, now in the lobby
  session's list). So the patch now puts Hedgefire's options in that list only when the loaded engine
  module has them (executable patch version 3: routine `session_rows` asks the module's
  `DLLSetupInterface` for its option count, slot +0xC0, 12 in Hedgefire's module and 7 in the stock
  one). Measured again: Hedgefire's lobby check still keeps every choice (`20261207T170317Z`), and a
  skirmish started from the stock game's and from Blitzkrieg's lobbies loads to its press-any-key
  screen with none of those errors in the log (scratch probes of 2026-12-07).
- **Releases** are discussed after the current work. Hedgefire's behaviour and file structure must be
  exactly like Blitzkrieg's ([blitzkrieg-architecture.md](blitzkrieg-architecture.md#packaging-and-launch)).

## What exists

- **Blitzkrieg's modes** are win conditions (`Data/scar/winconditions/<name>.scar` and
  `<name>_local.lua`, one entry each in the lobby's victory condition list), short scripts that call
  `Player_SetPopCapOverride`, `Modify_PlayerResourceRate` and, for infantry only, per-army lists in
  `Player_SetSquadProductionAvailability`, `Player_SetEntityProductionAvailability` and
  `Player_SetAbilityAvailability` with `ITEM_LOCKED`.
- **No commanders in the stock game:** the campaign switches the Company Commander off with
  `Modify_PlayerResourceRate(player, RT_Action, 0)` (no command points),
  `UI_EnableResourceTypeKicker(RT_Action, false)` and
  `UI_BindingSetEnabled("company_commander", false)` (`setup.scar`, `__DisableCompanyCommanderTree`).
- **The engine module's options** (`WW2Mod.dll` 2.602, read in the disassembly): a table at
  0x104997E0 of seven 28-byte entries (a four-letter id, the label and help strings, a flag, the
  number of values, the default, a list of value labels): AI difficulty (`AIDF`), starting resources
  (`RSST`: Standard, High Resources), lock teams (`LKTM`), cheats (`CHEA`), starting location
  (`SLOC`), game speed (`GSPD`) and the victory point ticker (`VPTK`: 250, 500, 1000 points). A setter
  at 0x10356470 checks the id and the value and stores it in the game setup at +0x708 to +0x720; the
  setup is written by name (`Option_resStart`, ... at 0x10354CC8); SCAR reads the ticker through
  `Setup_GetVictoryPointTickerOption`. The stock strings hold an unused "Unit cap" label (40504).
- **The option API in full** (read on 2026-12-06 in `WW2Mod.dll` 2.602; every absolute reference
  found through the base relocations): the options belong to class `ModDllSetup` (vtable
  0x1049A7AC; the global instance pointer at 0x105D4478), whose methods the executable calls:

  | Slot | Method | Reads |
  | --- | --- | --- |
  | +0xC0 | 0x10354920 `mov eax, 7` | the option count |
  | +0xC4 | 0x10354900 | the id of option i (`[table + i * 28]`, no bound check) |
  | +0xC8 | 0x10356890 | an option's label (+0x04) |
  | +0xCC | 0x103567D0 | its help (+0x08) |
  | +0xD0 | 0x10356780 | its value count (+0x10) |
  | +0xD4 | 0x10356730 | its default value (+0x0C: cheats 1, game speed 2, ticker 1, the rest 0) |
  | +0xD8 | 0x103566D0 | whether a value is valid for an option |
  | +0xDC | 0x103565A0 | a value's label (+0x18 the list of string ids; +0x14 nonzero would print numbers) |
  | +0xE4 | 0x10356470 | the setter: finds the option, checks it, then `cmp edi, 6; ja` (0x103564C7) and a jump table of seven cases (0x1035657C) storing into the setup at +0x708 to +0x720 (the ticker clamped to 2); any other index logs "MOD -- Unhandled MOD option" |

  Each of the eight id lookups (at 0x10356350 and inside the slots above) walks the table with
  `cmp eax, 0xC4` as its end (0x10356362, 0x1035648E, 0x103565E0, 0x103566EE, 0x1035674E,
  0x1035679E, 0x1035680F, 0x103568CF). The table's 16 code references: 0x1035490D (+0x00 by index),
  0x10356354, 0x10356480, 0x103565D2, 0x103566E0, 0x10356740, 0x10356790, 0x10356801, 0x103568C1
  (+0x00, the lookups), 0x10356639 (+0x14), 0x10356642 and 0x1035667B (+0x18), 0x10356772 (+0x0C),
  0x103567C2 (+0x10), 0x10356843 (+0x08), 0x10356903 (+0x04); the seven value lists sit just before
  the table (0x10499794 to 0x104997DC), each pointer relocated. `ModWorld`'s slot +0x78
  (0x10227AC0) writes the seven values by name into a stream after "ModAlliance" and "WorldFOW"
  (0x10354A70, keys built once from the names at 0x105DA120 to 0x105DA14C); nothing in the module
  reads those keys back. `Setup_GetVictoryPointTickerOption` is registered at 0x10063E3A: the C
  function (0x102A7510), its name, a binder for its signature (0x100203A0 for this one), then the
  registration import ([0x10403244]).
- **The game runs from a copy of its executable:** `RelicCOH.exe.original` copied to
  `HedgefireCOH.exe` in the game root started the mod, passed `smoke` (run `20261206T001757Z`)
  and started 5 times of 5 (`--boots 5`, run `20261206T001849Z`); the copy was removed afterwards.
- **The lobby, seen on 2026-12-06:** Skirmish opens the same "Game lobby" as LAN, whose "Game rules
  and options" panel shows the win condition and three option rows: Victory Point Ticker, Starting
  location, Starting resources (capture of the front end, Hedgefire 2.603). The layouts are data:
  `RelicOnline.sga: art/ui/screens/onlinegamesetup.screen` (rows 0 to 2 and the weather row) for
  this lobby, and `Engine.sga: art/ui/screens/skirmishmissionsetup.screen` (rows 0 to 5 drawn). The
  project already ships a front-end screen of its own (`fe_mm_01.screen`, `scripts/patch-frontend.js`).
- **The executable's lobby, mapped on 2026-12-06** (`RelicCOH.exe` 2.602; every function's callers,
  vtable slots and absolute references checked). One panel class draws the option rows,
  `OnlineOptionsPanel` (0x1E48 bytes, vtable 0x9ECB44), embedded at +0x12F0 in the one
  `GameSetupForm` ("OnlineGameSetup"), which the front end makes once at start-up among its other
  forms (`push 0x6140; call new` at 0x88037D, the only use of that size; the form's last fields are
  +0x6130 to +0x6138, +0x6130 holding the map's match category). The panel's rows: labels (the
  option's name, bound to the widgets `txtOption%u`) at +0x18 (3 x 0xD0), dropdowns (`cboOption%u`)
  at +0x288 (3 x 0x270, each with its list at +0xD0), value texts (`lblOption%u`, under the
  dropdown, for the players other than the host) at +0x9D8 (3 x 0xD0). The screen,
  `onlinegamesetup.screen`, stands them in the order 2, 0, 1 (the ticker right under the win
  condition, rows 0.035 of the screen's height apart), then the weather row. Its constructor (0x8354C0, called only by the form's) makes them with the vector
  constructor (0x5F7D5C) from four imported constructor and destructor pointers; its destructor
  (0x435D50, called only by the form's destructor, the form's two unwinding funclets and the panel's
  own deleting destructor) destroys them before the other members. The functions that touch the rows,
  all the panel's own:

  | Function | Reached from | What it does with the rows |
  | --- | --- | --- |
  | 0x834FA0 | 0x836AB0 | shows or hides every widget: a loop of 3 (`mov [esp+0x10], 3`), labels reached from the texts at -0x9C0 |
  | 0x8351C0 | the form (0x88B2CC) | enables the dropdowns: a loop `cmp edi, 3`, row 0 by itself |
  | 0x835350 | slot +0x08 (0x836F80) | fills each row from the id list (label, values): `cmp eax, 0xC` over the list; the labels' pointer made by `add edi, 0x18`, a 3-byte instruction |
  | 0x835720 | the binder (a dropdown's change) | finds the row of the changed list (`cmp esi, 3`, from +0x358) and sends that row's option from the list |
  | 0x835B10 | slot +0x18 | binds `cboOption%u`, `lblOption%u`, `txtOption%u` (`cmp ebp, 3` at 0x835D2E; labels from texts by `add ebx, -0x9C0`) |
  | 0x836770 | 0x836AB0 | selects each row's current value: `cmp edi, 0xC` over the list; labels by `lea ebp, [esi+0x18]`, a 3-byte instruction; the VPTK row hidden unless the win condition is the first |
  | 0x8368C0 | 0x836AB0 | writes each row's value as text (players other than the host): the list's start and end as immediates (`mov ebp, 0x9DA9E0`, `cmp ebp, 0x9DA9EC`); labels at -0x9C0 |
  | 0x836AB0 | the form (0x88B6C8), 0x836F00 | shows the rows by the match category: 0 and 1 all rows (a loop `mov ebx, 3`), 3 only row 2 (VPTK, by fixed offsets +0x1B8, +0x768, +0xB78), 2, 4 and 5 none |

  The id list at 0x9DA9E0, [SLOC, RSST, VPTK] in `.rdata`, is read at five places (0x8353A2,
  0x8357DC, 0x8367E0, 0x83697A, 0x836A3F); a sixth reference, 0x837183 (`[eax*8+0x9DA9EC]`), reads
  the table that starts where the list ends and is not the list. No other code touches the rows: a
  search of every instruction for the rows' offsets from the form (and from its sub-objects at
  +0x40, +0x44, +0x48) found only other classes. The other module options never show there (the AI
  difficulty is chosen per player). The same source file holds another form's seven-row panel
  (0x834F30, 0x835610, 0x836140; rows at +0x420 and +0x9D0), and `GameRulesAndOptionsPanel` is the
  online game browser's filter (`GameSelectForm`), not a lobby; the function at 0x926050 that binds
  `cboOption%u` without labels has no reference at all. The stock maps' `.options` files hold only
  weather lists, and the stock maps show all rows.

## Design

### The options

| Option (lobby label) | Values | Effect, for every player and the AI |
| --- | --- | --- |
| Population cap | Standard, 150, 200, 250, 350, Unlimited | `Player_SetPopCapOverride` (Unlimited: 999), as Blitzkrieg |
| Income | Normal, Low, Double | `Modify_PlayerResourceRate` x0.5 or x2 for manpower, munitions and fuel |
| Infantry only | Off, On | Every vehicle, emplacement, towed gun (anti-tank guns and howitzers, Blitzkrieg's teams in the production buildings included) and vehicle call-in of each army locked, as Blitzkrieg's lists, built from the stock and Hedgefire data; mortars and machine-gun teams stay, as in Blitzkrieg |
| Reserves | Off, 100, 200, 300 | Below |
| Company Commanders | On, Off | Off leaves the floating XP on a kill visible. Players and computers keep no command points and cannot choose a doctrine or any of its upgrades. |
| Victory Point Ticker (stock) | 250, 500, 750, 1000, 1250, 2500 points | The stock ticker; three values added |

Fun Mode is Population cap 350 with Income Double. Defaults are the stock game: Standard, Normal, Off,
Off, On, 500.

**Reserves.** The rule counts every infantry soldier its player gains from the start of the game,
whatever brought him: production, the Reinforce button, the Replacement Depot's refill, a spotter,
the crew of a team weapon (vehicles not). It counts men, so the weapon shops' stand-in squads, which
exist for a moment before they become ground weapons ([weapon-production.md](weapon-production.md)),
do not count, and neither do fleeing crewmen ([crew-flight.md](crew-flight.md)). While soldiers are left, it
shows the count in the objectives panel as a counter, as stock missions show theirs; when none are
left, it locks the player's infantry squads (`Player_SetSquadProductionAvailability`). That lock also prevents reinforcement.
Squads already queued when the count ends are made and counted below zero. The starting squads do not count.

The production queue is only one source of soldiers. The builder also checks the squad supplied by a finished gun or emplacement,
including completion actions. At zero reserves it blocks 43 construction blueprints that supply crews and 79 abilities whose actions
bring counted soldiers. Target filters and prerequisites alone do not count as deliveries. An empty trench and an HQ truck stay available.
The infantry-only setting also blocks construction of individual guns such as the British Bofors and 25-pounder, even without a nest.

In the combined British AI case, `20261229T170904Z` showed the standalone Bofors. After its construction was covered,
`20261230T014448Z` detected a securement team called outside the queue as well as a queued forward-HQ squad. The test now compares each
new squad by blueprint against an individual entry in the queue at the lock, including squads lost before the end of observation.

### The engine module

`Hedgefire\HedgefireMod.dll` gets ([base-reinforcement.md](base-reinforcement.md#the-engine-patch)
describes the patch section):

- the option table, moved into the patch section and extended with the five new options, and the
  victory point ticker's three new values; every reference and loop bound to the old table follows;
- the new options' values, stored beside the game setup, set and read through the same calls as the
  stock options, and written and read by name (`Option_hfPopCap`, `Option_hfIncome`,
  `Option_hfInfantryOnly`, `Option_hfReserves`, `Option_hfCommanders`) so they reach every peer and
  save with the game as the stock options do;
- a SCAR function `Setup_GetHedgefireOption(name)` that returns an option's value index; the victory
  point getter maps the new values.

Labels and value names are Hedgefire strings in `Locale/English`.

The Stonewall lobby's eight options came beside these on 2026-12-26 ([below](#the-stonewall-rows)); the numbers of this part are those of version 3.

**As built (2026-12-06, engine module version 3).** `scripts/build-engine-dll.py` adds two sections
after `.hfcave`: `.hfdata` (read/write data) with the option table, its twelve value lists, the five
new values, the ticker's six points and the getters' names, all from
[`config/game-options.json`](../config/game-options.json); and `.hfreloc`, the module's base
relocation table rewritten with an entry for each value list pointer, which the data directory now
names. Sites and routines: [`config/engine-patch.json`](../config/engine-patch.json),
[`scripts/templates/game-options.asm`](../scripts/templates/game-options.asm).

- The 16 references to the table point at the moved one (each keeps its relocation); the count
  method returns 12 and the eight lookups end at 0x150.
- The setter's switch sends an index above 6 to `set_option`, which stores options 7 to 11 in the
  data section; the ticker's case stores its value (0 to 5) unclamped.
  `Setup_GetVictoryPointTickerOption` reads its points from the module's list (250, 500, 750,
  1000, 1250, 2500), the tuning bag holding three; its default stays 500.
- The game setup's constructor, which zeroes the stock options, zeroes the five new values too, 0
  being each one's default, so no game inherits another's.
- **Five getters instead of one by name** (a ruling): `Setup_GetHedgefirePopCap`,
  `Setup_GetHedgefireIncome`, `Setup_GetHedgefireInfantryOnly`, `Setup_GetHedgefireReserves` and
  `Setup_GetHedgefireCommanders`, each returning its option's value index as a number. They are
  registered at the end of the `Setup_` registration exactly as the ticker's getter, a no-argument
  number getter, with its binder; a function taking a name would need a binder for that signature,
  which the module was not searched for.
- The new options' ids are `HFPC`, `HFIN`, `HFIO`, `HFRS` and `HFCM`; the front end's
  `SetGameOption` takes them as it takes the stock ones.
- Measured (`probe_engine_options`): with the six options set through the front end, every getter
  returned its value and the ticker 2500 (run `20261206T003837Z`); with none set, every getter
  returned 0 and the ticker 500 (run `20261206T003935Z`). On the stock module the same options
  stopped the front end ("GAMEINFO -- option out of range", the game not started; run
  `20261206T002628Z`).
- The values are not written into `ModWorld`'s stream (0x10354A70), which nothing in the module
  reads back; a saved game keeps their effects in its SCAR state. Whether a replay plays back with
  them is checked with the lobby (Task 10).

### The executable

The game's own `RelicCOH.exe` carries Hedgefire's patch (the owner's decision of 2026-12-07,
[above](#decisions-owner-2026-12-07-after-testing-from-the-desktop-shortcut)); the untouched
original stays beside it as `RelicCOH.exe.original`. `scripts/build-executable.py` builds
`mod/RelicCOH.exe` from that original (sites, routines and the version in
`config/executable-patch.json`), as `HedgefireMod.dll` is built from `WW2Mod.dll`. It carries:

- the disconnect-timeout patch, so Hedgefire games keep the 180 s grace (`_DisconnectTimeout`'s
  documented sites);
- the version 2.604, in the version resource and wherever the disconnect patch sets 2.603;
- the lobby's option panel with eight rows instead of three. The form's allocation grows by the
  eight rows' widget holders (0x2080 bytes, 0x6140 to 0x81C0), which live right after the form: the panel's +0x4E50
  labels, +0x54D0 dropdowns, +0x6850 texts, in the stock order and strides. A routine in the panel's
  constructor makes them after the stock rows, and one in its destructor destroys them before the
  stock rows. Every access in the table above follows (displacements and immediates rewritten in
  place, the two 3-byte instructions through routines), the loops count 8 rows and 0x20 bytes of
  list, and the id list is an eight-entry list in the patch's section: SLOC, RSST, VPTK, then
  HFPC, HFIN, HFIO, HFRS, HFCM (VPTK stays third, the row match category 3 shows by fixed offsets).
  The stock rows stay made and unused, so an access missed would still reach a live widget holder.
  The holders live per form, need no relocation, and would not be shared if the front end ever made
  two forms.

- Hedgefire's options in the lobby session's list only when the loaded engine module has them
  (patch version 3, routine `session_rows`; the decisions above), so the stock game and every other
  mod still start their skirmishes from the same file;
- the loader of the link layer that lets the game play over a RustDesk tunnel (patch version 4,
  2026-12-25, routine `load_net`; [rustdesk-play.md](rustdesk-play.md#loading-it)). A missing or
  blocked `Hedgefire\HedgefireNet.dll` changes nothing else.

Everything starts `RelicCOH.exe`, as Blitzkrieg's launcher does: `Start-Mod.cmd`, the Hedgefire
launcher (developer build and release), the runtime runner (`--stock-executable` starts
`RelicCOH.exe.original`), and the stock game and the other mods as before. `manage.py deploy` keeps
`RelicCOH.exe.original`, which must be the stock file its baseline records (where it is missing and
`RelicCOH.exe` is still stock, it copies it there first; anything else is refused), then installs
the build as `RelicCOH.exe` beside the `Hedgefire*.module` files; `manage.py check` verifies the
build against its report and the kept file against the baseline. A release ships the build in its
payload, and the launcher keeps the player's own file as `RelicCOH.exe.original` before it first
writes `RelicCOH.exe` and judges the installed game by that kept file
([hedgefire-design.md](hedgefire-design.md#102-payload-and-sync)). The build includes the
disconnect patch, so `RelicCOH.exe` keeps the 180 s grace the `_DisconnectTimeout` tool gave it.

**As built (2026-12-06, executable version 1).** `scripts/build-executable.py` wrote
`mod/HedgefireCOH.exe` (since 2026-12-07 `mod/RelicCOH.exe`) from `RelicCOH.exe.original` (or from `RelicCOH.exe` where that is the
stock file), with the helpers it shares with the engine module's build (`scripts/pe_patch.py`).
The disconnect grace (180 s) and the version (13 bytes, 604) are written in place as
`_DisconnectTimeout` writes its own; the lobby's 39 value sites and 4 branches are listed in
[`config/executable-patch.json`](../config/executable-patch.json), the branches' routines in
[`scripts/templates/lobby-rows.asm`](../scripts/templates/lobby-rows.asm), and one new section
(`.hfcave`) holds the routines and, at +0x200, the eight-entry id list. `manage.py deploy` installs
the copy in the game root, and `manage.py check` refuses a copy whose hash is not the build
report's (`reports/executable.json`). The runtime runner starts the copy; `--stock-executable`
starts `RelicCOH.exe` for comparisons.

- Unit tests (`tests/scripts/test_build_executable.py`, 25): the copy differs from the stock file only at
  the listed sites, the headers and the new section; the version resource reads 2.604.0.199; the
  disconnect bytes are the tool's at 180 s; every row access reaches the new rows; no code reads
  the stock list and `0x837183` still reads the table after it. With the row mapping broken on
  purpose, the row test failed.
- Measured: `smoke` on the copy passed (run `20261206T014457Z`), and the running game reports
  version 604 (`started 78028 604` in its log); the copy started cleanly 30 times of 30
  (`--boots 30`, run `20261206T014604Z`), as the stock `RelicCOH.exe` did (`--boots 30
  --stock-executable`, run `20261206T015850Z`).
- The lobby on the copy, with the stock screen (run `20261206T021200Z`, driven by posted clicks):
  the main menu shows 2.604.0; Skirmish opens the lobby (`Activating screen: OnlineGameSetup`)
  with its three stock rows and their values, while rows 3 to 7, which that screen has no widgets
  for, stay unbound without harm (`WidgetProxy::Bind` leaves a proxy unbound when the widget is
  missing; its "Bind failed" message reaches no log); the ticker's list offers its six points
  (the three new labels show as `$19020727` and the like until the strings are written); the
  lobby opens a second time after going back to the menu; Start Skirmish unloads the front end
  (`UIFrontEnd - Unloading Front End`, where the panel's destructor destroys the eight rows) and
  the map loads in 28 s.

**Every launcher on the copy (2026-12-06; replaced on 2026-12-07, below).** The Hedgefire launcher starts `HedgefireCOH.exe -mod
Hedgefire -dev` and counts either executable as the game running (`GameProcess`); a release's
payload carries the copy, and its manifest names it (`executable`), the one file besides the
descriptors that the launcher writes in the game root, never `RelicCOH.exe` (`ManifestReader`,
`scripts/release.py`, [release.md](release.md)). Since Task 7 the payload had held the copy, which the
launcher refused as outside the mod; nothing was released meanwhile. The launcher still judges the
installed game by `RelicCOH.exe` (2.602, or 2.603 with the disconnect patch); the copy is a payload
file, checked by hash on every Play. `Start-Mod.cmd` (`scripts/launch-mod.py`) and the runtime runner
start the copy too.

- Tested: the launcher's tests (90 core, 25 interface) with the release path starting the copy,
  installing it beside an untouched original, and refusing a manifest that names any other
  executable; with those changes undone, seven of them failed. `test-release`, `test-branding`,
  `test-manage` and `test-run-runtime-test` pass.
- The side-effect round on the copy, in game: the stock options still work (`stock_options`:
  Standard resources 410 manpower, 0 munitions, 15 fuel and High 1310, 50, 45 for the US, runs
  `20261206T052447Z`, `052536Z`; fixed starts west, `052628Z`, while unfixed starts fell on either
  side; locked teams start, `052809Z`; the ticker's 250, 500 and 1000, `052901Z` to `053042Z`). A
  game with every new option, recorded and played back with the same case, stayed in step to the
  same end state (`options_replay`, runs `051644Z`, `051839Z`, `052140Z`); with the income option
  left out of the module the playback reported 704 sync errors (`052013Z`), so a replay that loses
  the options shows. A skirmish cannot save itself from SCAR (`probe_save`, `052307Z`), so saving
  and loading a game with the options is checked by hand, as are the LAN lobby (a typed game name)
  and the campaign menu (outside the posted-click permission).

**In the game's own executable (2026-12-07, patch version 3).** The build is written to
`mod/RelicCOH.exe` and deployed over the game's `RelicCOH.exe`; the deploy retires the
`HedgefireCOH.exe` left in the game root (`FORMER_ROOT_FILES`) and its backup
(`local/backups/before-deploy-<time>`) holds that file and the `RelicCOH.exe` the `_DisconnectTimeout` tool
had made. The launcher starts `RelicCOH.exe` and counts only that process as the game; its payload's
manifest names `RelicCOH.exe`; its sync keeps the player's file before writing it, once, and leaves
an executable that is not an accepted game build alone with an error naming its version; it judges
the install by `RelicCOH.exe.original` when that exists. On the development PC Play runs the kit's
preparation without a window and starts the game itself ([hedgefire-design.md](hedgefire-design.md#104-development-pc)).
No release ever carried `HedgefireCOH.exe` (1.0.1 shipped no executable), so no player has one.

- Tested: `test-manage` (33), `test-run-runtime-test`, `test-branding`, `test-release` (12) and the
  launcher's tests (97 core, 25 interface), which cover keeping the player's file, never writing a
  kept file again, refusing a 2.700 executable, judging the kept original (2.604 beside 2.602 is
  valid, 2.604 alone is not) and the windowless preparation, its error and a Python traceback's
  last line; with the keeping, the judging and the preparation undone, nine of them failed.
- Measured: `manage.py check` reports no problem; `smoke` passed on `RelicCOH.exe`; the lobby check
  kept every choice (`20261207T172206Z`); the launcher's own process adapter ran the kit's real
  preparation in 2.6 s with no window (exit 0, "Hedgefire artwork: Loading B / Menu B"); the
  published development launcher's library judges the game folder valid at 2.602.0.199 while
  `RelicCOH.exe` reads 2.604.0.199. Play from the desktop shortcut is the owner's check.

### The lobby layouts

A Hedgefire copy of `onlinegamesetup.screen`, the screen of the Skirmish and LAN lobby, with eight
option rows, in the stock look: the same widgets, art, fonts and spacing, the panel grown to fit and
nothing overlapping. Written by `scripts/build-lobby-screens.js` from the stock file, as
`scripts/patch-frontend.js` writes the main menu. `skirmishmissionsetup.screen` is not this panel's
screen (it has no `lblOption` labels; the unreferenced binder at 0x926050 matches it) and stays stock.

**As built (2026-12-06).** The stock file is extracted from `RelicOnline.sga` into
`local/reference/ui-originals/RelicOnline/` (git-ignored); the mod's `Data` folder comes first in the
descriptor, so its copy wins. Rows 3 to 7 are copies of row 1 (the lowest stock row), renamed and with
art ids of their own, under rows 2, 0 and 1 at the stock spacing. The rules panel sits on the bottom
bar, so it grows upward by them, and the map information above makes the room: the map image at
0.16 of the screen's height (stock 0.233), its two lines, a separating line and the MAP INFO button
beside it instead of below, and the map group's box shortened to match. The build proves the written
screen is the stock one with exactly these edits (both trees compared, the editor's widget list
included) and that nothing overlaps, and writes where each dropdown opens (`reports/lobby-screens.json`)
for the runner's lobby check. The options' labels and values are written into the English UCS by
`scripts/build-game-options.js` from `config/game-options.json`.

- Measured (`--lobby`, run `20261206T024205Z`): the lobby shows the eight rows with their names and
  values, and every dropdown opens and closes with its values: the ticker's six points, Population
  cap Standard to Unlimited, Income, Infantry only, Reserves, Company Commanders, and the stock win
  condition, starting location and starting resources. The run before (`20261206T023919Z`) lost the
  first three dropdowns: the map group kept its stock box, which took the clicks over the rows moved
  up under it; the build now shortens it and checks that no other widget of the column reaches into
  the rules panel.
- **Choosing in a new row did nothing** (the owner, 2026-12-07; the check above only opened and
  closed the lists). A dropdown's choice is sent through the lobby session's option list (0x835720 to
  0x882CD0), which changes an option only if the list already holds it; the list is made by 0x883550
  from a second copy of the three stock ids (0x9DAFA8, read at 0x8835F0 and 0x88360D, size 3 at
  0x8835CF, bound 0xC at 0x88361E), so the new options were never in it and every choice in their
  rows was dropped. Those four sites now give the eight-entry list (`session_list` in
  `config/executable-patch.json`, version 2). The lobby check now chooses a value in every row:
  before the fix the stock rows changed and the five new ones did not (run `20261207T162839Z`), after
  it all eight did (`163702Z`); a skirmish started from the lobby with Population cap 150 and
  Reserves 100 logged `Hedgefire game options: population cap 150, ..., reserves 100` (scratch
  probe of 2026-12-07, the game left at its press-any-key screen).
### The Stonewall rows

The lobby of a Stonewall map ([stonewall.md](stonewall.md#how-a-match-goes)) has eight rows of its own in the places of the ordinary
eight: Waves, Ending, Attacks, Enemies, Preparation, Base income, Extra income, Events and missions (`stonewall` in
`config/game-options.json`). Built on 2026-12-26 beside the ordinary options, which keep their numbers and ids:

- **The engine module (patch version 10):** the option table holds twenty options, the eight after Hedgefire's five
  (`SWWV`, `SWEN`, `SWST`, `SWNE`, `SWPR`, `SWIN`, `SWXI`, `SWEV`); the code section grew to 0x2000 bytes. Not every default is the first value, so
  the setup's constructor writes them (`reset_stonewall`), and eight getters give a value's index to the script
  (`Setup_GetHedgefireStonewallWaves` and so on; `scripts/templates/stonewall-options.asm`).
- **The executable (patch version 5):** sixteen rows of widgets, eight shown at a time. The stock function that shows the rows by the map's
  match category (0x836AB0) hides them all for the Operations; for category 2, Stonewall, `stonewall_rows` then shows rows 8 to 15, and
  `hide_second_rows` hides them again in the ordinary lobby. The ticker's row showed by itself with the first win condition, in two functions;
  `ticker_choice` and `ticker_text` keep it away from a Stonewall map (`scripts/templates/stonewall-rows.asm`).
- **The screen:** rows 8 to 15 are drawn in the same eight places (`scripts/build-lobby-screens.js`).
- Seen in the real lobby on 2026-12-26 by posted clicks: the eight rows with their defaults, values chosen in five of them kept, a computer
  in the fourth place, and the match started from there logged the values chosen (16 waves, armor, few enemies, one minute, buildings).
  A guest sees the eight values as text (two copies, `20261226T084352Z`), and the ordinary lobby's eight rows still change by clicks
  (`--lobby`, `20261226T085242Z`).

#### The lobby's places

In a Stonewall lobby people and computers play side by side against one enemy, which the stock lobby does not know: it takes every computer on a map
whose people keep to one side for the enemy. Hedgefire's executable (patch version 6, 2026-12-26; `scripts/templates/lobby-places.asm`) puts four things right, all of
them only with Hedgefire's engine module where they would change the stock game:

- **A computer keeps its level when the sides change** (`swap_levels`, 0x472D89). `SwapSlots` (0x472BB0) exchanged the places' kinds and left the computers' levels
  where they were, and an open place's level is 0: three teammates on Expert came out as "CPU - Easy". The owner found it on 2026-12-26 ("their menus got mixed up"); the
  match log of that game says the same.
- **A computer beside people has the ordinary row and menu** (`player_row`, `details_row`, `row_menu`, by `person_beside`). The stock code showed it as "Locked Computer
  Player" with "Move team to this side" as its only entry. The enemy's row stays locked.
- **Both armies of a side in one flag and one name** (`merged_side`, `merged_names`): "Americans + British" and "Wehrmacht + Panzer Elite" with the stock game's own
  double flags, for the upper and the lower side. The column headings of rank and name make room for them on a Stonewall map.
- The strings are the feature's own (`team_names` in `config/game-options.json`).

Seen in the real lobby by posted clicks on 2026-12-26: red before (rows locked, menus with one entry), green after (three teammates on Expert, Easy and Hard kept their levels and
full menus through two changes of sides, and the match started from there logged "CPU - Expert", "CPU - Easy", "CPU - Hard").

- The LAN host's lobby is the same form and screen; reaching it takes a typed game name (Create
  Game stays disabled without one). The two-copy match (`--lan`, [runtime-testing.md](runtime-testing.md#the-lan-match)) goes that way by
  posted clicks and characters since 2026-12-25.

### The SCAR module

`hedgefire_game_options`, imported by Hedgefire's copy of `scarutil.scar` (template
`scripts/templates/game-options.scar`): at the start of a Skirmish or LAN game it reads the options
with the engine module's getters and applies them; the reserves rule runs every 0.5 s under `pcall`.
Campaign missions are left alone.

**As built (2026-12-06).** `scripts/build-game-options.js` writes the options' strings into the
English UCS, the module (`Data/scar/hedgefire_game_options.scar`) with every value's effect from
[`config/game-options.json`](../config/game-options.json) and the lists it reads from the stock and
Hedgefire data, the import into `scarutil.scar`, and `reports/game-options-verification.json`. At
init, in a game with a win condition (`g_CheckAnnihilate`, which both stock win conditions set and
a campaign mission does not), the module reads the five getters and applies each option to each
player under its own `pcall`, so one error leaves the rest applied; it keeps the errors
(`Hedgefire_GameOptions.problems`) and prints them to the SCAR log. The locks take every army's
lists for every player, whatever its army: a player may own another army's squads (the Panzer Elite
bunker makes the Wehrmacht's Goliath), and a lock on a blueprint a player cannot make does nothing.

- **Population cap:** `Player_SetPopCapOverride` with 150, 200, 250, 350 or 999. The override goes
  above the stock races' `max_personnel_cap` of 125.
- **Income:** `Modify_PlayerResourceRate` x0.5 or x2 for manpower, munitions and fuel.
- **Infantry only:** per army, the squads with an AI vehicle class (the British HQ trucks, the
  army's base, excepted) or a towed gun (an entity typed `no_vehicle_button`, or typed `team_weapon`
  or carrying `team_weapon_ext` in an army's vehicles folder: the machine guns' props are
  `team_weapon` too and stay; Blitzkrieg types its 300 mm Nebelwerfer a vehicle only), the
  emplacements (`defence_building`, `commonwealth_emplacements`; not the trenches), and every
  ability that names a locked squad: 48 US, 40 British, 74 Wehrmacht and 47 Panzer Elite squads
  since the heavy weapons page's towed guns and the squads that capture them joined (2026-12-06;
  36, 30, 61 and 36 before), 2, 5, 4 and 2 emplacements, 26 abilities. A call-in that brings a vehicle among infantry (the US
  Infantry doctrine's Off-map Combat Group) is locked whole, as is the Armor doctrine's Allied War
  Machine, which names only vehicles: a lock takes a whole ability, and the design locks every
  vehicle. The shops' stand-ins, mortars and machine-gun teams stay, and so do the starting units,
  as in Blitzkrieg, whose locks also take production only: the Panzer Elite's Kettenkrad and the
  two anti-aircraft guns at its HQ.
- **Company Commanders Off** keeps the game's own incoming kill amount so the floating XP retains
  its value, timing and appearance. Blocking the income rate removed that notification even with
  the display enabled. The script blocks gifts, starts each player at zero experience and command
  points, and locks every choice in all three trees per army. It reads the 21 upgrades from the
  race blueprints because the stock list omits the Panzer Elite trees. Each client disables the
  commander's button and keeps the XP display enabled on the first frame.
  At the resource update in `scripts/templates/game-options.asm`, `discard_commander_xp` uses
  the game's completed-tree behaviour for HFCM Off only. It clears both balances before conversion
  to spendable points. Other setups still run the original tree check. This leaves squad veterancy
  and Stonewall's own level progression independent.
  In `commander_kill_xp` on Argentan Crossroads, use `--win-condition zannihilate --game-option SLOC=1 --speed 1`
  with and without `--game-option HFCM=1`. The two Pioneer kills produced no labels with Off before
  the change (2026-12-31, `T025306Z`). Both labels appeared as green +3 xp with Off in `T031734Z`,
  while the highest command point count was zero. With On, `T032441Z` showed the same labels
  and stored 6.6 experience. The separate `game_options` fight with active Wehrmacht AI
  (`T033516Z`) passed all seven checks. After 120 seconds neither side had either resource
  or a commander tree choice.
- **Reserves:** the rule notes every soldier present at init and, every 0.5 s, takes one from the
  player's reserve for each soldier of a counting squad (the armies' infantry and towed-gun squads,
  not the stand-ins) who was not there at the last walk, by entity game ID; a crew's fleeing last
  man and the team weapons inside a squad (42 entity blueprints) do not count. Only the soldiers
  present are remembered, so an id the engine hands out again counts as the new soldier it is. At
  zero or below, every counting squad and the sniper's Spotter upgrade (its button until Revision 2 of
  [sniper-spotter.md](sniper-spotter.md)) are locked: a squad's production lock
  refuses its reinforcement too and greys its Reinforce button, where the reinforce command's own
  lock does neither ([measured](blitzkrieg-architecture.md#measured-in-game)). What was queued is
  made and counted below zero. The Replacement Depot and the AI's spotter ask
  `Hedgefire_GameOptions_CanAddSoldier` first. The local player's count shows as an objective with
  a counter ("94 Infantry soldiers left"). An objective reads its string ids as 32-bit floats, so
  the counter's two strings have even ids and the id between them is left unused.

**Measured (2026-12-06, `game_options`, Annihilation, fixed starts, the opponent's AI on).** Before
the module every block failed (runs `20261206T030015Z` to `030611Z`: caps 30, rates unchanged, no
lists, no reserve, command points earned); the ticker's 750 already held (`030611Z`). On the built
module:

- Each option alone, the US against the Wehrmacht AI: Population cap Unlimited, both caps 999
  (`20261206T042537Z`); Income Double, manpower 9 and fuel 0.167 a second against the control's
  4.5 and 0.083 (`042626Z`), Low 2.25 and 0.042 in the combined runs; Company Commanders Off, no
  experience or command points for either player after a two-minute fight and no commander tree
  choice held, where in three controls the tester earned 10 to 28 experience and a command point,
  and the AI 56 to 58 experience and took three choices (`042841Z`; controls `034002Z`, `040622Z`,
  `042208Z`); Victory Point Ticker 750 (`042946Z`).
- Infantry only: each army's AI, given 3000 manpower, its unlock buildings beside its start and
  room in its vehicle cap, and asked through its own production for a locked squad, made that
  squad and other vehicles in the control (a Pak 38 and StuGs, a 222 and Marders, a Bren carrier, a
  command tank and a Stuart) and none of the locked squads under infantry only in 300 s: the
  Wehrmacht `20261206T045910Z` (control `045340Z`), the Panzer Elite `050037Z` (control `045526Z`),
  the British `050203Z` (control `045725Z`); the lists' checks (the jeep, Sherman, 57 mm, 105 mm,
  6-pounder and Pak 38 locked, Riflemen, mortars, machine guns and stand-ins free, emplacements and
  vehicle call-ins locked, trenches free) pass in each.
- Infantry only and Blitzkrieg's team weapons (2026-12-06, [blitzkrieg-weapons.md](blitzkrieg-weapons.md)):
  on each shop's heavy weapons page every towed gun pressed queued nothing and the mortars and machine
  guns were made and fired (`blitzkrieg_teams` with `HFIO=1` and `--win-condition zannihilate`): US
  `20261206T171835Z`, British `172400Z`, Wehrmacht `172834Z`, Panzer Elite `173044Z`. Without a win
  condition the module applies no option, and the same runs made every towed gun (`163937Z`,
  `164509Z`).
- All five at once, every option applied for every player without an error: the US against the
  Wehrmacht AI (`20261206T050327Z`, 42 checks), the British against the Panzer Elite AI (`050554Z`,
  40), and the Panzer Elite against the British AI with Unlimited, Double and 300 soldiers
  (`050820Z`, 40).
- Reserves 100 (`041302Z`): 100 at the start, a Riflemen squad 94, a man reinforced 93, a stand-in
  93, a mortar team 90 (its three gunners), its fleeing last man 90, sixteen squads more -6 and spent;
  then, with room in the population cap, the Reinforce order beside the HQ added nobody and nothing
  more was counted, and the AI, its reserve spent with 3000 manpower, made only the squad it had
  queued. The counter shows ("94 Infantry soldiers left", then "0"). With the squad lock taken out
  of the module the same case failed those three checks (`20261206T041105Z`).
- `probe_reserve_lock` (`20261206T035256Z`) chose the lock: the squad's production lock refuses
  reinforcement and greys the Reinforce button; the reinforce command's lock does neither.
- The Company Commander button, captured: the control shows one command point and the experience
  ring, Off shows 0 and no ring; whether the button can still be clicked is left to the manual check.

### Version

`config/executable-patch.json` and `config/engine-patch.json` each carry a version, raised with every
change to their sites. The executables and the lobby make the next release 1.1.0 (releases stay on
hold until the owner says otherwise).

### If the executable cannot take more rows

If the game cannot run from a copy of its executable, or the eight-row panels cannot be made safe (for
example, the panel objects' widget holders cannot be moved), the new options become entries in the
victory condition list instead, as Blitzkrieg's modes:
Annihilation and Victory Points, each also without commanders, and the other options as their own
entries. The plan stops there once to tell the owner.

## Approaches considered

| Approach | Verdict |
| --- | --- |
| Lobby options through the engine module and a copy of the executable (chosen) | Every option on its own and combinable, as the owner chose; the option machinery is table-driven in the engine module |
| Entries in the victory condition list, as Blitzkrieg | Data only and safe, but every combination is its own entry; kept as the fallback |
| A settings step at the start of each battle, on the host's HQ | No executable change, but outside the lobby and unusual |

## Verification

- Determinism (Task 15, 2026-12-06): `scripts/templates/game-options.scar` read against the [multiplayer rule](blitzkrieg-architecture.md#rules-for-future-features):
  players by index, squads in the engine's order, tables keyed by game IDs, no random numbers; the reserve counter, which is drawn, alone follows the local player;
  nothing departs.
- Regression set (Task 15, 2026-12-07): this feature's cases passed with every other case on the
  final deployment; the runs are listed once, in [roadmap.md](roadmap.md#verified-together).
- Behaviour: the harness's scripted front end sets each option (`SetGameOption`), and `game_options`
  (new case) checks each effect: the population cap, income measured over 60 s, every vehicle button
  locked and infantry free, the reserve counting down through production and reinforcement and the
  lock at zero, command points staying 0 with the commander button disabled, the ticker's new values;
  the AI under each.
- Side effects, obsessively: every stock option still sets, shows, saves and loads; a saved game
  with new options loads with them; a replay plays back with them; the copy starts as often as the
  original (`--boots 30` against `--boots 30`); the main menu, the skirmish lobby and the LAN lobby
  open, and every row's dropdown opens and closes; the campaign menu still opens missions.
- Cost: with the population cap Unlimited and about 300 squads on the map, the game at speed 8 runs
  as fast with the batch's rules as without them, within 5 % (the runner's timeline gives the wall
  seconds per game minute). Measured on 2026-12-06 (`batch_load`, 302 squads, the US against the
  Wehrmacht, both AIs off, phases with the seven running Hedgefire rules on and off in turn in one game,
  plan Run record 155): the rules alone cost 4.0 % on the mean of three runs (`20261206T194417Z` 4.0 %,
  `195130Z` 5.9 %, `200151Z` 2.1 %; twelve phases of a minute with the rules on, twelve off). With the
  scene's activity (a team weapon cut to one man and a retreat every 5 s), the phases with the rules on
  also carry what the rules make happen, the crewmen running to the map's edge and the retreats sent
  to other points: 3 to 13 % in two-minute phases, too few to say more. The game ran 1.7 to 2.9 times
  real time with all of it (the slowest phases while the machine had other work), so a game at its
  normal speed has the time to spare.
- Look: captures of both lobbies with every option shown and changed, through posted clicks in the
  test game's window (permitted by the owner on 2026-12-05); the menu shows version 2.604.
- LAN (2026-12-27, backlog TASK-5): `run-runtime-test.py --lan plain --options`, two copies of the game on one PC. The host set 750 points, 150 men, double income, infantry only, 100 soldiers and no Company
  Commanders by clicks; the guest's lobby showed the same; both matches had them, with the cap, the reserve and 9.0 manpower a second for each player, and told the same to the end without a sync error (`20261226T230507Z`).
  The host's recording, played back, told the same once more (`20261226T231323Z`).
