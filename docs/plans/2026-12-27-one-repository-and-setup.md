# One folder, one repository, one setup: implementation plan

> **For agentic workers:** execute with the `running-a-plan` skill, one agent, one run (global rules, sections 9 and 10; never a sub-agent per task). Steps use checkbox (`- [ ]`) syntax.

**Goal:** Friends install Hedgefire on a raw game with one file and stay up to date by themselves, out of one tidy public repository that releases itself from a tag.

**Architecture:** The kit moves into `Hedgefire\Source` and names its places in one module. A release is a payload of archives, maps and two patches, built the same here and on GitHub; the launcher
finds the game, installs the payload, patches the player's own two binaries, updates and removes itself. GitHub builds a draft from a tag; this PC proves it on a raw game and publishes it.

**Tech stack:** Python 3.14, Node, C# on .NET 10 with Avalonia 12 and Velopack 1.2.161, GitHub Actions.

**Spec:** [2026-12-27-one-repository-and-setup-design.md](2026-12-27-one-repository-and-setup-design.md)

## Execution protocol

Run every task to the end without stopping. Approved by the owner on 2026-12-27 for this run: everything in the spec's section 11 (deletions, the move, uninstalling 1.0.0, taking three paths out of the unpushed commits, making the
source public, renaming the repositories and replacing the public `main`, every push, `maps-1`, 1.1.0 after its tests, deleting the old private repository at the end). There is one checkpoint: **a serious failure in the release tests** (the
spec's section 9 names them) stops the publication and is reported. Everything else is a ruling: decide it, write it on the card, go on. A defect of the mod itself becomes a card for another session.

## Global constraints

- Only `Hedgefire*.module`, `RelicCOH.exe`, `RelicCOH.exe.original`, `AGENTS.md` and `backlog.config.yml` of ours lie in the game's root. `WW2Mod.dll` and every other stock file stay untouched.
- No whole `RelicCOH.exe`, `HedgefireCOH.exe` or `HedgefireMod.dll` in Git or in any release asset. No friend's name, RustDesk ID, server or private address in a tracked file.
- The launcher deletes nothing in a mod folder with a `.git` within two levels. Development install: `Hedgefire\Source\.git`.
- Numbers from the spec, as corrected on the way: 86 maps; walk four levels deep, at most 20 seconds; pictures older than seven days; the last five deploy copies; at most eight highlights of about 40 characters; assets under 2 GB.
- Texts of the launcher are English, in `Strings.resx`. Project files are English. `mod/**` is stored with `-text`.
- C: has 9 GB free: temporary files of packing and installing go to E: (`TEMP`, `TMP`, `--installto`).
- The game is never started or closed while the owner plays. No mouse, keyboard or clipboard.

## Review focus

1. A friend whose game folder already holds a hand-made `Hedgefire` with its own 2.604 executable and no `.original`: told in words what to do, nothing half written. (Task 10)
2. The game lies under Program Files: one question by Windows, then updates and removal without another. (Task 11)
3. The internet breaks in the middle of an update of 1.8 GB, or the update cannot be applied: Play works, and the next start does not go in circles. (Task 12)
4. Two game folders on one PC, or a folder that was moved: the right one is chosen or can be changed, and the old one is cleaned. (Tasks 9, 13)
5. A checkout with other line ends, or another Python, gives another payload than the one tested: the digest stops it. (Tasks 4, 16)

---

### Task 1: The history is safe and holds no program of the game

- [ ] Bundle everything: `git bundle create backups/history/hedgefire-before-one-repository-2026-12-27.bundle --all`, verify; the same for `_DisconnectTimeout` (`disconnect-timeout-2026-12-27.bundle`).
- [ ] In a clone on E: run `git filter-repo --invert-paths` for the three paths of the spec's section 5 over `main` and the tags. Expected: `aaaec983` (origin/main), `v1.0.0`, `v1.0.1` keep their hashes; the same number of commits; the tree of `main` differs from today's in those files only.
- [ ] Take the rewritten `main` into the kit without touching the working tree (the two binaries stay on disk, now ignored), write old and new hashes into `backups/history/commit-map.txt`, and replace commit hashes named in tracked documents.
- [ ] Prove it: no path of the three in `git rev-list --objects main --tags`.

### Task 2: Stale data is gone

- [ ] Copy eight to ten good pictures for the public page into the scratch folder first (Stonewall in summer and winter, vehicles, a doctrine, the lobby, the launcher).
- [ ] Write `scripts/clean.py` with `plan(kit, now) -> list[Item]` (path, bytes, rule) and `--apply`; rules of the spec's section 5. Test first (`test_clean.py`, a temporary kit): a picture of eight days goes, `result.json` stays, a run named by a card that is not Done keeps its pictures, the sixth deploy copy goes, `history`, `river-map`,
  `original-descriptors` and `registry` never.
- [ ] Pack the in-between versions Git lacks (known from the comparison of 2026-12-27) into `backups/deploy-copies-not-in-git.zip`, test the archive, then delete the copies and snapshots.
- [ ] Apply the rules once with no age limit, delete the rest the spec lists, and the logs of test runs in the profile (a log is a test's when it names `Hedgefire-TEST`, or carries the time stamp of one that does). Record the gigabytes on the card.

### Task 3: The kit lies in `Hedgefire\Source`

- [ ] Keep a copy of the installed 1.0.0 on E: for Task 19, then uninstall it with its own uninstaller; its two shortcuts are gone, the player's settings and the development launcher stay.
- [ ] Stop the board's server, move `_Modding` to `Hedgefire\Source` by renaming; where a handle holds a folder, move the rest and copy that one.
- [ ] `DevInstall.IsDevInstall` and `GameProcess.CreateDevKitPrepareInfo` use `Hedgefire\Source`; `SyncPlanner` skips that folder and refuses deletions under the `.git` rule. Tests first.
- [ ] The game's root: `AGENTS.md` becomes a pointer (an import line and a sentence for other agents) with the owner's rules of communication; `backlog.config.yml` points to `Hedgefire/Source/backlog`; `.playwright-cli` and `_DisconnectTimeout` go.
- [ ] Build the development launcher anew; `python scripts/manage.py check` ok; the board opens.

### Task 4: One place for places, and standard names

**Produces:** `scripts/places.py` (`KIT, GAME, MOD, SOURCE, LOCAL, TOOLS, REFERENCE, DOWNLOADS, BACKUPS, RELEASES, RUNS, PLAY`; `GAME` from `HEDGEFIRE_GAME`, else two folders above the kit) and `scripts/lib/places.js` with the same names in lower case.

- [ ] Rename `workspace` to `mod`; move `tools`, `reference`, `downloads`, `backups`, `releases` into `local`, `reports/runtime` to `local/runs`; every script takes its places from the module.
- [ ] `scripts/test-*.py` to `tests/scripts/test_*.py` with `tests/scripts/kit.py` (puts `scripts` on the path, `load('release')` for names with a hyphen); `probe_*.scar` to `tests/runtime/probes`, the runner looks in both; `.gitignore`, `.gitattributes` (`mod/** -text`, renormalised), C# tests' paths.
- [ ] Prove it: `python -m unittest discover -s tests/scripts`; every builder's `--check`; `manage.py deploy` and `check`; `dotnet test`; the runtime cases `smoke`, `garrison_repair`, `stonewall_units`.

### Task 5: The documents and the rules

- [ ] `CHANGELOG.md` from `docs/changes.md` and `release-notes/`: *Unreleased* with Highlights, Added, Changed, Fixed, then 1.0.1 and 1.0.0. Both old places go.
- [ ] `docs/README.md` as index; finished plans leave the tree (the river map's stays), links to them become plain text; every path in documents follows the new names; `docs/release.md` is written anew for this process.
- [ ] `AGENTS.md` in the repository: the project's rules, the layout, the changelog rule, the release rule of the spec's section 9. The memory files of this project follow.

### Task 6: Archives without the game's tool

**Produces:** `sga.write(target: Path, name: str, alias: str, root: Path, files: list[str], modified: int) -> None`; `archives.pack(payload, mod_name, settings, generated) -> dict` as before, without `run`.

- [ ] Tests first: an archive of the writer is read back whole by `Sga`; its tables equal those of `Archive.exe` for the same files (names, order, sizes, flags; the packed bytes may differ); two runs give the same bytes; an empty file and one that does not shrink are stored; more than 65,535 files or a name over 255 bytes is refused.
- [ ] Implement, replace `Archive.exe` in `archives.py`, drop its junctions; pack the whole mod and compare every file.

### Task 7: Two patches instead of two binaries

**Produces:** `scripts/game_patch.py`: `make(target: str, base: str, stock: bytes, output: bytes, also: list[bytes]) -> dict`, `apply(patch: dict, data: bytes) -> bytes` (raises `PatchError` naming the place). File form (`mod/patches/RelicCOH.json`, `mod/patches/HedgefireMod.json`): `format` 1, `target`,
`base`, `keep` (bytes of the base that stay), `places` as `[offset, [accepted CRC-32, ...], new bytes in base64]`, `append` (zlib, base64), `result_size`, `result_sha256`, `known_bases` (SHA-256). A place whose list is empty is not compared: the header's checksum and the entry of the signature.

- [ ] Tests first: from the stock file and from 2.603 the output is today's build bit for bit; one changed byte at a compared place, a short file and an unknown format are refused; a change outside the places passes and gives a file that differs there only.
- [ ] `build-executable.py` and `build-engine-dll.py` write and check the patches; `manage.py deploy` and `check` make the two files from the patches; `reports/executable.json` keeps the hash.

### Task 8: The maps

- [ ] `scripts/import-maps.py --write|--check` with `config/maps.json` (86 entries: archive, source, title, whether it is packed anew): the eight with another mod's `modname` get `RelicCOH` in their `.info`, the two titles lose their prefix, everything else is copied as it is. Test: titles, `modname`, 43 maps, none twice.
- [ ] `Hedgefire.module` names them first among the archives of `[data:common:03]`, before `WW2\Maps`; `Credits.txt` names their makers.
- [ ] `scripts/content.py pack|fetch|check`: one zip of the 86 archives and the 25 Stonewall files, its hash in `config/content.json`, fetched from the release `maps-1` where files are missing.
- [ ] In the game: the lobby lists them, and one of the eight, `6p_lyon` and `6p_trun_conversion` load.

### Task 9: The launcher finds the game

**Produces:** `Core/Game/GameHints.cs` (pure functions from registry values, firewall rules and shortcuts to folders), `Core/Game/DriveSearch.cs` (`Find(IEnumerable<string> roots, int depth, TimeSpan limit, CancellationToken)`), `GameLocator.Discover()` over all of them in the spec's order.

- [ ] Tests first with recorded values of this PC (paths replaced by `D:\Games\...`): each source gives the folder; blanks, duplicates and dead paths fall out; the walk stops at depth, time and Windows' own folders, and does not follow links; of two valid folders the one used last wins, then the source higher in the order.
- [ ] Implement; `--headless find --result FILE` lists what each source gave. Prove it here: with the saved folder and the common names left out, every one of the four records leads to the game.

### Task 10: The launcher installs what cannot be shipped whole

**Produces:** `Core/Payload/GamePatch.cs` (`Read(string file)`, `byte[] Apply(byte[] data)`), manifest fields `patched` (`path`, `base`, `kept`, `patch`) and `extras` (files that stay in the payload, with hashes); `SyncPlan.Patch`.

- [ ] Tests first with the same data as Task 7 (`tests/data/patches`): the same bytes as Python; foreign and damaged files leave the folder untouched; an executable that is Hedgefire's own without `.original` is accepted when it is today's build and refused with words when it is another; a second run changes nothing; a file changed later is mended.
- [ ] Planner, executor, validator and the headless sync use them; the old rule "copy `RelicCOH.exe`" goes.

### Task 11: Installing at once

- [ ] Tests first: after a first start with a found game the files are there without a press of Play; a running game, a foreign `Hedgefire` folder and too little room stop it with their own words; a protected folder asks once, the elevated run gives the account the right to write (`Core/Payload/FolderRights.cs`, by SID), and the next sync needs none.
- [ ] `LauncherFlow` installs after locating and after an update; states and texts; the game starts with `__COMPAT_LAYER=HIGHDPIAWARE`.

### Task 12: Updating by itself

- [ ] Tests first: an offer is downloaded and applied without a press; **Not now** stops the download and Play works; a failed download leaves Play and a Retry; an attempt is written into the settings (`last_update_attempt`: version, time) before it is applied, and the same version is not tried again by itself at the next start; a newer one is.
- [ ] Implement in the flow, the window and the settings.

### Task 13: Removal

- [ ] Tests first: `Core/Payload/ModRemover.cs` takes away the mod folder it owns, the five module files and gives the executable back; it leaves a foreign folder, a development install and a running game alone and logs why; choosing another folder cleans the old one.
- [ ] Velopack's hook calls it, within its 30 seconds.

### Task 14: RustDesk and the development PC's second button

- [ ] `config/release.json`: `prerequisites` with name, address, SHA-256 `24102101febd3cecd44a31b015c36221bb21bd5369a580435252b43353888cd9` for `rustdesk-1.5.5-x86_64.exe`; the licence and the source's address in `licenses/`.
- [ ] Tests first: missing RustDesk offers **Install RustDesk**; the installer's hash is checked, it runs with `--silent-install` through Windows' question only after the press; a refusal is no error; the page explains the server line. It is never run on this PC.
- [ ] In a development install with `local\play\release-game.json` the window has a second button, **PLAY 1.1.0**, which starts that folder's game; without it, none.

### Task 15: What the player sees

- [ ] Render every new state headless and look at each picture; splash picture and bar colour for the setup (`design/hedgefire`); the asset's name `Hedgefire-Setup.exe`.

### Task 16: The raw game and the release tool

**Produces:** `release_game.make(folder, *, raw=True)`; `release.py status|prepare|test|publish`; `changelog.py` (`section(version)`, `highlights(version)`, `next_version()`, `close(version, date)`); `tests/runtime/release-set.json` (the case, army and option sets that passed last, without probes).

- [ ] `release_game.py`: a raw folder has no `WW2\Maps`, no `WW2\Data`; the launcher itself installs into it (`--headless sync`); `--with-test-maps` for the release set.
- [ ] `release.py`: tests with every command faked; `test` keeps its results in `local/releases/<version>/tests.json` and goes on where it stopped; hotfix branches; the size limit; the digest over path and hash of every payload file, in `config/release.json` (`tested`).
- [ ] The end-to-end update test with a small payload (no art, no maps), its installs on E:.

### Task 17: The release set starts

- [ ] Payload of 1.1.0; the raw folder and the folder with test maps. Start the eleven hours in the background and go on with Tasks 9 to 19 beside it. From here the payload's content does not change; if it must, the tests of what changed run again.

### Task 18: The public page

- [ ] README (players, then developers), `LICENSE.md`, issue forms, `docs/images/`, the text a maker can use to have something taken out.

### Task 19: One repository on GitHub

- [ ] `scripts/check-identity.py --push` with private addresses and the friends of this PC's settings, installed as `pre-push` by `manage.py hooks`. Test first. Run it over the whole history.
- [ ] Rename `Hedgefire` to `Hedgefire-old`, `Hedgefire-Releases` to `Hedgefire`; the kept 1.0.0 launcher still finds 1.0.1 through the old address.
- [ ] Push `main` and the two tags; description, topics, website, features, rules for `main` and `v*`; `maps-1` as a pre-release.
- [ ] `ci.yml` green. `release.yml` by hand (rehearsal): the digest equals the local one, the setup installs on the fresh Windows, the picture shows the launcher, the removal leaves nothing.

### Task 20: 1.1.0

- [ ] The raw game: 20 starts, a skirmish with each army on a stock map, Stonewall, a match between two copies, a campaign mission, the 86 maps. The release set is read; failures are mended if they are ours here, cards otherwise.
- [ ] `release.py publish`; the draft's setup on the raw folder; publish; the public download compared; the old address offers 1.1.0 to the kept 1.0.0.
- [ ] `local\play` is made; `Hedgefire-old` is deleted after its bundle is verified; cards, `docs/release.md`, the memory; this plan and the spec leave the tree once their content has its place.
