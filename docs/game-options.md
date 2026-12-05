# Game options

New options in the game's lobby, each set on its own and freely combined with Annihilation or Victory
Points: a population cap, low or double income, infantry only, a limited reserve of soldiers, and a
game without Company Commanders; the victory point option gains more values. Requests 2 and 7 of the
owner's batch of 2026-12-05 ([roadmap](roadmap.md#batch-of-2026-12-05)).

Status: **designed and approved by the owner on 2026-12-05** (after the agent's review and the owner's). Not built yet; the plan: [plans/2026-12-05-request-batch.md](plans/2026-12-05-request-batch.md).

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
- **The executable's lobby** (`RelicCOH.exe` 2.602): both option panels bind exactly three option
  rows by name (`cboOption%u`, `txtOption%u`, `lblOption%u`; `cmp ebp, 3` at 0x835D2E and 0x926208),
  their widgets held inside the panel object. The layouts are data: `Engine.sga:
  art/ui/screens/skirmishmissionsetup.screen` (rows 0 to 5 drawn) and `RelicOnline.sga:
  art/ui/screens/onlinegamesetup.screen` (rows 0 to 2 and the weather row). The project already ships
  a front-end screen of its own (`fe_mm_01.screen`, `scripts/patch-frontend.js`).

## Design

### The options

| Option (lobby label) | Values | Effect, for every player and the AI |
| --- | --- | --- |
| Population cap | Standard, 150, 200, 250, 350, Unlimited | `Player_SetPopCapOverride` (Unlimited: 999), as Blitzkrieg |
| Income | Normal, Low, Double | `Modify_PlayerResourceRate` x0.5 or x2 for manpower, munitions and fuel |
| Infantry only | Off, On | Every vehicle, emplacement, towed gun (anti-tank guns and howitzers, those of the shops' heavy weapons page included) and vehicle call-in of each army locked, as Blitzkrieg's lists, built from the stock and Hedgefire data; mortars and machine-gun teams stay, as in Blitzkrieg |
| Reserves | Off, 100, 200, 300 | Below |
| Company Commanders | On, Off | Off: the stock campaign's three calls for every player, and every commander tree choice locked (`Player_SetUpgradeAvailability`, the `UPG.COMMANDER_TREE` upgrades of `luaconsts.scar`), so no player, the AI included, can take a doctrine whose choice gives something by itself |
| Victory Point Ticker (stock) | 250, 500, 750, 1000, 1250, 2500 points | The stock ticker; three values added |

Fun Mode is Population cap 350 with Income Double. Defaults are the stock game: Standard, Normal, Off,
Off, On, 500.

**Reserves.** The rule counts every infantry soldier its player gains from the start of the game,
whatever brought him: production, the Reinforce button, the Replacement Depot's refill, a spotter,
the crew of a team weapon (vehicles not). It counts men, so the weapon shops' stand-in squads, which
exist for a moment before they become ground weapons ([weapon-production.md](weapon-production.md)),
do not count, and neither do fleeing crewmen ([crew-flight.md](crew-flight.md)). While soldiers are left, it
shows the count in the objectives panel as a counter, as stock missions show theirs; when none are
left, it locks the player's infantry squads (`Player_SetSquadProductionAvailability`) and refuses
reinforcement (`Player_SetCommandAvailability` for reinforcement). Squads already queued when the
count ends are made and counted below zero, so the lock falls at once rather than in the middle of a
production. The starting squads do not count.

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

### The executable

`HedgefireCOH.exe` in the game root, a patched copy of `RelicCOH.exe.original` built by
`scripts/build-executable.py` (sites, routines and the version in `config/executable-patch.json`),
as `HedgefireMod.dll` is built from `WW2Mod.dll`. It carries:

- the disconnect-timeout patch, so Hedgefire games keep the 180 s grace (`_DisconnectTimeout`'s
  documented sites);
- the version 2.604, in the version resource and wherever the disconnect patch sets 2.603;
- both option panels with eight option rows instead of three: their widget holders moved out of the
  panel objects into storage of the patch, every access and loop bound following.

`RelicCOH.exe` keeps only the disconnect patch. Everything that starts the game moves to the copy:
`Start-Mod.cmd`, the Hedgefire launcher (developer build and release), and the runtime runner, whose
scripted front end must reach the new options. `manage.py deploy` installs the copy in the game root
beside the `Hedgefire*.module` files and `manage.py check` verifies it against its build; the
release ships it ready-made beside `HedgefireMod.dll` (`docs/release.md`); the game root's
`AGENTS.md` names it as it names the engine module. The `_DisconnectTimeout` tool keeps patching
`RelicCOH.exe` only. If the game cannot run from a copy, the options fall back to the victory
condition list (below); the original executable is not patched.

### The lobby layouts

Hedgefire copies of `skirmishmissionsetup.screen` and `onlinegamesetup.screen` with eight option rows,
in the stock look: the same widgets, art, fonts and spacing, the panel grown to fit and nothing
overlapping. Written by `scripts/build-lobby-screens.js` from the stock files, as
`scripts/patch-frontend.js` writes the main menu.

### The SCAR module

`hedgefire_game_options`, imported by Hedgefire's copy of `scarutil.scar` (template
`scripts/templates/game-options.scar`): at the start of a Skirmish or LAN game it reads the options
with `Setup_GetHedgefireOption` and applies them; the reserves rule runs every 0.5 s under `pcall`.
Campaign missions are left alone.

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
  seconds per game minute).
- Look: captures of both lobbies with every option shown and changed, through posted clicks in the
  test game's window (permitted by the owner on 2026-12-05); the menu shows version 2.604.
- LAN: by hand, two machines, at the end.
