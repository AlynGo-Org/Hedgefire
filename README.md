# Hedgefire modding workspace

**Company of Heroes: Hedgefire** is a mod for Tales of Valor by AlynGame
(© 2026 AlynGo Ltd. · alyngo.com), shared with friends through its own launcher. Players install it
from https://github.com/AlynGo-Org/Hedgefire-Releases (public; 1.0.0 published 2026-11-14); this
kit is the private repository `AlynGo-Org/Hedgefire`. Every change the mod makes, with its date and
release: `docs/changes.md`; every open task, on the board that `Open-Board.cmd` opens: `docs/board.md`; the requests before the board: `docs/roadmap.md`.
Identity, launcher and releases: `docs/hedgefire-design.md`; making a
release: `docs/release.md`; the build plan: `docs/plans/`.

The project targets the installed **Company of Heroes: Tales of Valor 2.602**.
The base is the original game, not Blitzkrieg or Improved / Back to Basics.
All project documentation and new in-game text must be English.

The mod carries the Hedgefire identity: randomized daylight loading and main-menu art and the
Hedgefire title in the menus (`docs/branding-runtime-fix.md`), and an AlynGame and Hedgefire
start-up intro in place of the stock logos (`docs/intro.md`).
US and Wehrmacht snipers now use 1 population instead of 4, including their
campaign variants. See `docs/sniper-population.md` for scope and verification. Every weapon a crew
serves takes as much population as it has men (`docs/crew-population.md`).
The AI uses what the mod adds, its squads' orders included (`docs/ai-usage.md`).
A separate six-person US elite mortar section is available from the Weapons
Support Center with the Infantry Company doctrine, one at a time, with 25-pounder shell damage
and triple mortar range. See `docs/elite-mortar.md` for its composition, price and verification
limits. Weapon range and sight are the stock values (the earlier increases were tests, withdrawn
on 2026-11-26; `docs/changes.md`).
Engineer squads that buy the Structure Repair Kit (British: Expert Engineer)
repair the player HQ, bunker, machine-gun nest or converted house they occupy: the structure's own
panel shows a Repair toggle while they are inside, its health rises as an HQ's does, the spinning
repair wrench (on a house, a "Repairing" kicker) shows while it is on, and the toggle switches
itself off at full health. Convertible houses use the HQ health settings, with hit points scaled
to their stock durability; outside Repair is unchanged. See
`docs/garrison-repair.md`. The mouse-wheel zoom range is 1.5x wider; see
`docs/camera-zoom.md`. Features follow the stock game's split: attribute data for mechanics,
SCAR where it is the game's standard way (rule in the game root's `AGENTS.md`).
The patterns new features follow, learned from the Blitzkrieg team's mod, are in
`docs/blitzkrieg-architecture.md`. Multiplayer maps are built with WorldBuilder;
see `docs/map-making.md`. The first map's agreed design is `docs/river-map-design.md`. The Operations
mode Stonewall, Hedgefire's own since 2026-12-26 (five maps, settings in the lobby, both armies of a side in one
headquarters, units that grow to level 99, computer teammates): `docs/stonewall.md`. Every unit speaks with the voice of its
own army: `docs/unit-voices.md`.
Squads earn five veterancy ranks instead of three, each army in its own stock way (combat,
Kampfkraft purchases, Panzer Elite paths, British officers only); ranks 4 and 5 are new and strong.
See `docs/veterancy.md`.
Squads inside a structure or vehicle reinforce with the game's own button wherever they could
outside, up to the hold's capacity, and the new soldiers take their places inside: Hedgefire runs on its own copy of the
engine module, `Hedgefire\HedgefireMod.dll`, which `scripts/build-engine-dll.py` builds from the stock
`WW2Mod.dll`. A new HQ upgrade, Replacement Depot, reinforces short squads on its own at every one
of the player's reinforcement points. See `docs/base-reinforcement.md`.
Infantry squads hold one special weapon per man of the full squad, picked up or bought; weapon
packages can be bought again until the squad is full, and a Drop button per weapon type puts those
weapons on the ground for any squad to pick up. See `docs/squad-weapons.md`.
Four buildings make infantry weapons like units: the US Supply Yard, the British HQ truck, the
Kampfkraft Centre and the Logistik Kompanie each have three submenu pages, anti-tank weapons, rifles and
submachine guns, and machine guns, and a finished weapon lies on the ground in front of the building for
any squad to pick up. Each army unlocks the rifles and machine guns with one step and the anti-tank
weapons with a second (Level 1 and 2 Production, the Field Support and Armor
Command Trucks, the Krieg Barracks and Sturm Armory, a Kommand and the Kampfgruppe Kompanie Upgrade),
and the skirmish AI buys them too, through Hedgefire's copies of two stock AI scripts
(`config/ai-scripts.json`).
See `docs/weapon-production.md`. They also sell eleven of Blitzkrieg's hand-held weapons, and each
army's production buildings make Blitzkrieg's crewed team weapons beside the stock teams of their kind,
after both steps, on the stock scale: copies of the Blitzkrieg
Mod team's weapons, crews, models, sounds and icons, which Hedgefire carries itself, so the game needs no Blitzkrieg installed (`scripts/build-blitzkrieg-weapons.js`,
`scripts/copy-blitzkrieg-art.py`, checked by `scripts/check-blitzkrieg-references.js`):
`docs/blitzkrieg-weapons.md` (its vehicles: `docs/blitzkrieg-vehicles.md`; the Tank Commander who boards them and the stock tanks:
`docs/tank-commander.md`; what else Blitzkrieg has, and its orders on the stock tanks and infantry with the infantry's two-page command card
(`scripts/build-command-card.py`, `config/command-cards.json`, checked by `scripts/check-card-cells.js`; the buildings' panels by
`scripts/check-building-panels.js`): `docs/blitzkrieg-remaining.md`,
its Company Commander trees first: `docs/company-commanders.md`; its officers, retreat points and forward headquarters:
`docs/officers-and-retreat-points.md`). Every weapon they sell shows in the hands of every soldier who holds
it, and a soldier holding a heavy machine gun is animated as a team's gunner (carried on the march,
set up on its tripod to fire) through Hedgefire's copy of the gunners' motion tree:
`docs/held-weapon-models.md`.
Infantry in a fight advance only to where most of their men fire and take cover there, and an idle
squad under fire stays in cover, through Hedgefire's copies of the stock squad AI plans:
`docs/infantry-behaviour.md`. A team weapon's last man, who cannot work it alone, runs off the map
on his own side instead of dying: `docs/crew-flight.md`. A retreating squad runs to the nearest
place where it can be reinforced, its own or a teammate's, and engineers to their HQ: Hedgefire's
engine module chooses it among the points a SCAR rule publishes, so the path leads there from the
first moment: `docs/smart-retreat.md`. A five-star US sniper can call a spotter, who joins his squad and lets him
see and shoot farther and hit more often, and whose Spot shows a far point: `docs/sniper-spotter.md`.
Infantry inside a structure fight and see with their own range and sight, 10 % more of both for the height, and
houses and headquarters hold twice the soldiers: `docs/garrison-occupants.md`. A building left with a
submenu open shows its main page when selected again: `docs/menu-reset.md`.
The Skirmish and LAN lobby offers Hedgefire's options, freely combined: a population cap, low or
double income, infantry only, a limited reserve of infantry soldiers and a game without Company
Commanders, and three more victory point values; Hedgefire's executable and engine module carry them
into the game, and a SCAR rule applies them: `docs/game-options.md`.
Friends play over the internet with RustDesk as the only tool: Hedgefire's link layer,
`Hedgefire\HedgefireNet.dll` (`net/`), which its executable loads, carries the game's network traffic
through RustDesk's tunnels, and the launcher's Friends panel opens them: `docs/rustdesk-play.md`.
Shared helpers are in `scripts/lib/` (RGD editing, the files the game sees (`game-files.js`), the shared English UCS file, the five-star
veterancy squad layer, the squad weapons layer, the infantry behaviour layer, the sniper spotter
layer and the garrison height, which every build that writes a squad file applies, the Replacement Depot HQ layer, which every build that writes an HQ file applies, the
garrison occupants' structure layer, which every build that writes a structure infantry enter applies, the
weapon production layer, which every build that writes a shop building or one of its own buttons
applies, and the mod's `scarutil.scar` imports, and its copies of stock AI scripts (`ai-scripts.js`));
SCAR and AI templates that a build fills in are in `scripts/templates/`.
Campaign, Skirmish, and LAN are intended targets; each needs its own runtime test.
Gameplay changes are tested in game by an automated harness that opens a skirmish, checks the
behaviour through SCAR, takes screenshots on request and quits; every gameplay change must pass
it: `docs/runtime-testing.md`.

## Installed tools

- **Corsix's Mod Studio: Definitive Edition 0.5.8**, portable Windows x64 build.
  Source and release: <https://github.com/jbelford/CorsixsModStudio/releases/tag/v0.5.8>.
  The downloaded ZIP was checked against the publisher's SHA-256 file.
  Run `Start-Corsix.cmd`, then open the game's `Hedgefire.module`.
  The GUI has not been launched or visually verified during preparation.
- **RGD Suite 1.9.8** standalone CLI, pinned to the commit in
  `reports/rgd-suite-provenance.json`. No VS Code or npm install is required.
  Source: <https://github.com/CannibalToast/rgd-suite>.
  Use `rgd.cmd --help`. This tool reads and writes RGD and extracts RGD from SGA.
  The bundled text serializer has a one-line local fix preserving IEEE negative
  zero; see `patches/rgd-suite-preserve-negative-zero.patch`. The binary writer has a
  second local fix: it types integer-keyed tables `table_int` as the stock files do
  (`patches/rgd-suite-preserve-table-int.patch`). Without it every rebuilt building file
  carried malformed panel data, and such houses broke in game. Re-apply both patches
  after reinstalling the suite; `scripts/verify-toolchain.js` must then rebuild every
  stock file byte for byte.
- **resvg 0.49.0** (`tools/resvg/`), the reference SVG renderer, used to render the AlynGo
  mark; the release ZIP was checked against its GitHub asset digest
  (`reports/resvg-provenance.json`). Art import rules: `design/hedgefire/README.md`.
- **ffmpeg 9.0.2** (`tools/ffmpeg/`, the gyan.dev essentials build checked against its published
  SHA-256, `reports/ffmpeg-provenance.json`), used to import clips and build the start-up intro
  (`docs/intro.md`).
- **pefile 2024.8.26** and **keystone-engine 0.9.2** in the git-ignored `tools/engine-venv`
  (`python -m venv tools\engine-venv`, then
  `tools\engine-venv\Scripts\python -m pip install pefile==2024.8.26 keystone-engine==0.9.2`),
  used by `scripts/build-engine-dll.py` and `scripts/build-executable.py` (shared helpers in
  `scripts/pe_patch.py`) to build Hedgefire's engine module (`docs/base-reinforcement.md`) and
  executable (`docs/game-options.md`).
- **Zig 0.17.1** (`tools/zig/`, the portable ZIP checked against ziglang.org's index,
  `reports/zig-provenance.json`), the C compiler of Hedgefire's link layer
  (`scripts/zig_build.py`, `net/README.md`); it brings its own headers and libraries for 32-bit
  Windows. Its first build on a PC fills its cache and takes minutes, the next ones seconds.
- **Python 3.14.3**, **Node.js**, and **Git** were already available on this PC.
- The game's **WorldBuilder.exe** and **Archive.exe** are already installed.
  WorldBuilder runs after a one-time setup and saves maps into the mod; Archive.exe
  has not been started. Setup, the working map workflow and its limits are in
  `docs/map-making.md`; `scripts/worldbuilder.ps1` drives it without physical input
  and `scripts/inspect-sgb.py` reads a saved map.

The RGD Suite upstream license and Corsix credits are preserved in its tool
directory. Corsix includes its own license and resources beside its executable.

## Layout

| Location | Purpose |
| --- | --- |
| `workspace/Hedgefire*.module` | Editable mod and Tales of Valor companion descriptors |
| `workspace/Hedgefire/DataAttrib/attrib/` | Modified unit, squad, ability, upgrade, and weapon RGD files |
| `workspace/Hedgefire/Data/` | Custom art, UI, scripts, and other game data |
| `workspace/Hedgefire/Locale/English/` | New English UCS strings |
| `workspace/Hedgefire/HedgefireMod.dll` | Hedgefire's engine module, built from the stock `WW2Mod.dll` by `scripts/build-engine-dll.py` and named in the descriptors' `DllName` (`docs/base-reinforcement.md`) |
| `workspace/RelicCOH.exe` | Hedgefire's build of the game's executable, made from the stock `RelicCOH.exe` by `scripts/build-executable.py` and deployed over the game's `RelicCOH.exe`, the untouched original kept beside it as `RelicCOH.exe.original`: version 2.604, the disconnect grace, eight lobby option rows (`docs/game-options.md`) |
| `reference/vanilla/Data/attrib/` | 5,268 RGD files extracted from the installed original archive |
| `reference/blitzkrieg/` | Blitzkrieg attribute archives extracted for study (base and patch layers); copies into the mod follow the checklist in `docs/blitzkrieg-architecture.md` |
| `backups/original-descriptors/` | Copies of the pre-existing module and INI files |
| `reports/original-baseline.json` | SHA-256 baseline of original descriptors, executables, and attribute archive |
| `reports/` | Provenance, deployment, verification, and active branding reports |
| `net/` | The C sources of Hedgefire's link layer, `Hedgefire\HedgefireNet.dll`, which lets the game play over a RustDesk tunnel (`docs/rustdesk-play.md`) |
| `tests/runtime/` | In-game test harness: launcher, bootstrap, SCAR harness and cases (`docs/runtime-testing.md`) |
| `tests/net/` | Test-only programs around the link layer: a stand-in for the game and the shim that gives two copies on one PC their own ports |
| `reports/runtime/` | Artifacts of each in-game test run (not tracked) |
| `launcher/` | The Hedgefire launcher (C#, Avalonia, Velopack): `src/` app and UI-free core, `tests/`, and `artifacts/ui/` state renders (not tracked); design in `docs/hedgefire-design.md` section 10 |
| `design/hedgefire/` | Art masters (`design/hedgefire/README.md`) |
| `tools/`, `downloads/` | Portable tools and downloaded packages |

Only modified files belong in the mod source. Keep extracted originals in
`reference/`; the game inherits all other data from its original archives.
Do not edit Blitzkrieg or Improved data for this project.

## Everyday workflow

Run these commands from this `_Modding` directory:

```powershell
# Before an edit, preserve the current editable mod.
python .\scripts\manage.py snapshot

# Inspect or convert an original without changing it.
.\rgd.cmd info .\reference\vanilla\Data\attrib\sbps\races\allies\soldiers\rifleman_squad.rgd
.\rgd.cmd to-text .\reference\vanilla\Data\attrib\sbps\races\allies\soldiers\rifleman_squad.rgd -o .\reports\rifleman.rgd.txt

# Put only approved gameplay edits in workspace\Hedgefire, then deploy.
python .\scripts\manage.py deploy
python .\scripts\manage.py check

# Test a gameplay change in game (starts the game windowed, no input needed).
python .\scripts\run-runtime-test.py garrison_repair

# Verify binary (byte for byte) and text conversions on the actual original RGD corpus.
node .\scripts\verify-toolchain.js
```

Deployment refuses to write while Company of Heroes is running.
It copies only the project's own descriptors and content. It backs up
files it replaces. A file that an earlier deployment installed and that is gone
from source is moved into the same backup; if its deployed copy changed since, the
deployment stops for review. `manage.py check` also compares the original game files with
`reports/original-baseline.json`. `RelicCOH.exe` may differ only because of the owner's
disconnect-timeout patch (`../_DisconnectTimeout`, outside this kit), and then only while the
untouched file sits beside it as `RelicCOH.exe.original`. Tests: `python -m unittest test-manage`
from `scripts`. Do not use `manage.py init`
again: it intentionally refuses to overwrite an existing source workspace.

Use Corsix on the deployed `Hedgefire.module` when desired. If it saves a file
inside the game's `Hedgefire/` directory, copy that change back into
`workspace/Hedgefire/` before the next deployment and record it in Git.

The core data areas are `ebps` (individual entities), `sbps` (squads), `weapon`,
`abilities`, `upgrade`, `racebps`, and `commander_tree`. Adding a recruitable unit
usually also requires a production-building or call-in reference, a free UI
position, English strings, requirements, and appropriate AI support.

## First manual launch

On this PC, as for players, the game starts through the launcher (owner's decision, 2026-11-27). The
desktop shortcut **Company of Heroes - Hedgefire (Dev)** opens the launcher built from this kit's
source, which `scripts/create-desktop-shortcut.ps1` publishes to
`%LocalAppData%\AlynGame\Hedgefire\dev-launcher` (run it again after a launcher change; that build
cannot update itself). Here the launcher runs in developer mode: its Play has the kit prepare the
mod without a window (`scripts/launch-mod.py --prepare-only`) and then starts the game itself
(`docs/hedgefire-design.md`, section 10.4). Friends install the launcher with its `Setup.exe`.

1. Close any running copy of Company of Heroes.
2. Open the desktop shortcut and press Play (or run `Start-Mod.cmd` directly). It selects artwork before launching the game's executable, which carries Hedgefire's patch: `RelicCOH.exe -mod Hedgefire -dev` (`docs/game-options.md`).
3. Confirm the main menu opens, then start a small Skirmish.
4. Separately check the relevant original and Tales of Valor campaigns.
5. For LAN, install identical game and mod versions on every participant's PC
   and test a lobby and match. Do not assume stock multiplayer compatibility.

The Hedgefire start-up loading screen and main menu were checked in game on 2026-11-21
(see `docs/branding-runtime-fix.md`). Campaign availability and LAN connectivity remain
unverified. For campaign changes,
start with a fresh mission rather than assuming an old save will apply them.
For diagnostics, use the game's profile `warnings.log` when it is generated.

To play the original game, use the normal game launcher instead of `Start-Mod.cmd`.
No original game files need restoring for that switch.

## Art and future content

New squad compositions, weapons, stats, abilities, costs, and build menus can be
developed with the installed tools using existing game assets. Entirely new
character meshes, rigs, and animations need an additional compatible art pipeline;
that work is not validated or installed yet. Select those tools when a concrete
asset request establishes the format and animation requirements.

## Verification limits

File parsing and roundtrip checks prove the data tools can process this installed
dataset; they do not prove the engine will accept every future mod change.
The writer rebuilds RGD containers. Check semantic data, version, extra chunks,
and engine behavior before using it for a new type of game asset.

The Git repository in this kit tracks source, scripts, documentation, and compact
reports. Downloaded tools, extracted game content, and backups are excluded.

## Hedgefire art

Masters, their layout rules and how generated images are imported:
`design/hedgefire/README.md`. How the art reaches the front end, the rotation of three loading
and three menu variants per launch, and the checks: `docs/branding-runtime-fix.md`. Versioned,
lossless RGT/TGA exports are in `workspace/Hedgefire/Branding/`; active aliases are generated
only under `../Hedgefire/Data/`, with `reports/branding-state.json` recording the selection.
The game executables, original archives and stock descriptors remain untouched.

```powershell
# Rebuild the exports after an approved art change, then install them.
.\tools\art-venv\Scripts\python.exe .\scripts\export-branding.py
python .\scripts\launch-mod.py --prepare-only
python .\scripts\manage.py check
```

Original UI textures can be inspected without starting the game using
`scripts/inspect-ui-assets.py` and `scripts/preview-rgt.py`. The latter uses Pillow
from the isolated `tools/art-venv/` Python environment. Its native image decoder
supports the raw BGRA/BGR and DXTC texture forms needed for this review; other
RGT variants require separate validation.

## Sniper population

Six US and Wehrmacht entity overrides set `population_ext.personnel_pop` to 1.
The British campaign commando sniper already costs 1 and is inherited unchanged.
Other unit statistics are unchanged. Verify the data without starting the game:

```powershell
node .\scripts\set-sniper-population.js --check
python .\scripts\manage.py check
```

The targets are listed in `config/sniper-population.json`; the float patching it uses, shared
by any feature that patches numbers in the same files, lives in `scripts/lib/rgd-edit.js`.

For the runtime check, start a fresh Skirmish through `Start-Mod.cmd` and recruit
a sniper: used population should rise by 1. Campaign and LAN tests remain separate.
