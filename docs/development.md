# Working on Hedgefire

**Company of Heroes: Hedgefire** is a mod for the installed **Tales of Valor 2.602**. Its base is the original game; it copies what it takes from the Blitzkrieg team's mod and needs no other mod installed.

## Where things lie

The repository is the folder `Source` in the game's `Hedgefire` folder. Around it lies the installed mod, the same files as on a player's PC:

```text
Company Of Heroes - Tales Of Valor\
├─ Hedgefire\            the installed mod, written by scripts\manage.py deploy
│  └─ Source\            this repository
├─ Hedgefire*.module     what the game reads first; they have to be here
└─ RelicCOH.exe          the game's program with Hedgefire's changes, the player's own kept as RelicCOH.exe.original
```

To set it up on another PC: `git clone https://github.com/AlynGo-Org/Hedgefire "<game>\Hedgefire\Source"`, then the tools below.

| Folder | Holds |
| --- | --- |
| `mod/` | The mod's source, laid out as in the game folder: descriptors, `Hedgefire/DataAttrib` (units, squads, weapons, abilities), `Hedgefire/Data` (art, sound, scripts, screens), `Hedgefire/Locale`, films, menu art |
| `launcher/` | The launcher (C#, Avalonia, Velopack): `src/` with a core that knows no window, `tests/` |
| `net/` | The C sources of the link layer for playing over RustDesk ([rustdesk-play.md](rustdesk-play.md)) |
| `scripts/` | Everything that builds, checks, tests and releases. The first word says what a script does: `build-` writes files of the mod from `config/`, `export-` makes pictures from `design/`, `check-` and `verify-` complain, `inspect-` and `list-` show. `lib/` and `templates/` serve them |
| `config/` | What the builds are told: units, prices, rules |
| `tests/` | `runtime/` the cases, probes and scenes for the game ([runtime-testing.md](runtime-testing.md)), `scripts/` the scripts' own tests, `headless/` Stonewall without the game, `net/` |
| `design/` | Masters of the art and how they were made |
| `reports/` | What builds and downloads left as proof: hashes, sources, verifications |
| `patches/` | Our corrections to a bundled tool |
| `backlog/` | The cards of [the board](board.md) |
| `local/` | This PC only, never tracked: `tools`, `reference` (files of the game and of Blitzkrieg for reading), `downloads`, `backups`, `releases`, `runs` (what each test of the game left), `play` (a game folder with the last release) |

Scripts take these places from `scripts/places.py` and `scripts/lib/places.js`.

## The everyday work

Run `python scripts/manage.py hooks` once in this checkout. The local pre-push hook checks the outgoing objects, including files deleted later, commit messages, names and tags.
The extra terms come from the local launcher settings and stay on this PC. `python scripts/check-identity.py --push` checks HEAD and all tags without pushing. A finding
identifies an object and a term number. Zero means a private network address. A friend's name counts as a word of its own (also `NameWord`, `name_7`), not inside a longer word; IDs and the terms of `.secrets` count anywhere. Do not copy the term into a report. A separate or existing custom hook is left alone.

`python scripts/clean.py` lists old run pictures and deploy backups with their sizes. It keeps seven days of pictures, runs mentioned on open cards, results and the five newest
deploy backups. With `--log-folder PATH` it also lists game logs identical to saved test logs. Review the list before adding `--apply`. The history bundle and the ZIP of
intermediate deployed files are outside these rules.

From this repository's folder:

```powershell
.\rgd.cmd to-text .\local\reference\vanilla\Data\attrib\sbps\races\allies\soldiers\rifleman_squad.rgd -o .\local\rifleman.rgd.txt   # read a file of the game
python .\scripts\manage.py deploy                      # put mod\ into the game folder
python .\scripts\manage.py check                       # compare both, and look at the game's own files
python .\scripts\run-runtime-test.py garrison_repair   # try a change in the game, without a person
python .\scripts\check-all.py veterancy                # the headless checks whose name holds a word; without a word all of them
python .\tests\scripts\run.py manage                   # the scripts' own tests, by word or all
```

- Features follow the stock game: attribute data for mechanics, SCAR where it is the game's own way. Rules for every session: [`AGENTS.md`](../AGENTS.md).
- A build writes its files from `config/` and the game's originals, and its `--check` makes them again and compares. Files that a build owns are not edited by hand.
- `deploy` refuses while the game runs, keeps what it replaces in `local/backups`, and takes away what the source no longer has. The game's own files are compared with `reports/original-baseline.json`; `RelicCOH.exe` alone may
  differ, while the untouched one lies beside it.
- Corsix's Mod Studio opens the installed `Hedgefire.module`. What it saves in the game's `Hedgefire` folder has to be copied back into `mod/`.
- Every finished change adds its line to [CHANGELOG.md](../CHANGELOG.md) in the same commit.

## Starting the game

On the development PC, as for players, the game starts through the launcher. The desktop shortcut opens one built from this source (`scripts/create-desktop-shortcut.ps1`, again after a change of the launcher). It knows the
repository by its `.git` and never writes to this game folder: Play has the kit prepare the mod (`scripts/launch-mod.py --prepare-only`) and starts `RelicCOH.exe -mod Hedgefire -dev`. `Start-Mod.cmd` does the same without the launcher.
The game shows its own prompt for the disc at the start; **Continue** passes it.

## The tools

| Tool | For | Where it comes from |
| --- | --- | --- |
| Python 3.14, Node.js, Git, .NET SDK 10 | everything | installed on the PC |
| `local/tools/rgd-suite` | reading and writing the game's RGD files (`rgd.cmd`) | [rgd-suite](https://github.com/CannibalToast/rgd-suite) 1.9.8, commit in `reports/rgd-suite-provenance.json`. It needs both files of `patches/`: without them it loses a negative zero and writes panel data the game cannot read. `scripts/verify-toolchain.js` then rebuilds every stock file byte for byte |
| `local/tools/engine-venv` | the builds of the game's two programs | `python -m venv local\tools\engine-venv`, then `pip install pefile==2024.8.26 keystone-engine==0.9.2` |
| `local/tools/art-venv` | pictures | a virtual environment with Pillow and numpy |
| `local/tools/zig` | the link layer | Zig 0.17.1, `reports/zig-provenance.json` |
| `local/tools/ffmpeg`, `local/tools/resvg` | films, vector art | `reports/ffmpeg-provenance.json`, `reports/resvg-provenance.json` |
| `local/tools/CorsixModStudio` | looking at the mod by hand (`Start-Corsix.cmd`) | [0.5.8](https://github.com/jbelford/CorsixsModStudio/releases/tag/v0.5.8), `reports/corsix-provenance.json` |
| the game's WorldBuilder | maps | [map-making.md](map-making.md) |

`local/reference/vanilla` holds the 5,268 attribute files of the game, `local/reference/blitzkrieg` those of Blitzkrieg 5.3.6; both are extracted with `rgd.cmd extract-sga`.

## What a check cannot tell

That files parse and compare says nothing about the engine. Every change of play passes a case in the game before it is called working; Campaign, Skirmish and network play are proved apart.
