---
id: TASK-4.6
title: A release holds archives and not nine thousand loose files, as Blitzkrieg does
status: Done
assignee:
  - '@claude'
created_date: '2026-12-27T00:56:09Z'
updated_date: '2026-12-27T02:52:05Z'
labels:
  - release
  - tooling
dependencies: []
documentation:
  - Hedgefire/Source/docs/release.md
parent_task_id: TASK-4
priority: medium
type: feature
ordinal: 30000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The owner's decision, 2026-12-27, after that of 2026-12-07 (laid out exactly like Blitzkrieg). Today the package holds 9,050 loose files, 915 MB. Blitzkrieg has archives by kind, attributes, data, art, sound, and one for each map, with loose folders over them for fixes.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 The release's builder packs the mod into archives of those kinds with the game's own tool or its format, one for each map, and the module files name them
- [x] #2 What the launcher rewrites at every start (loading pictures, menus) and the texts and films stay loose over them
- [x] #3 The game starts from the packed form as from the loose one: the start-up check, a skirmish, Stonewall and a network match, and no file is missing
- [x] #4 The launcher takes a player from the loose 1.0.1 to the archives, and the old files go
- [x] #5 The development copy stays loose; docs/release.md says how the two are kept alike
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
**Built, 2026-12-27.** `scripts/archives.py` packs the release's payload with the game's own `Archive.exe` into nine archives after Blitzkrieg's (HFAttrib, HFArt, HFSound, HFData, one for each Stonewall map), 9,020 files, 887 MB to 506 MB, in a minute; what goes where is `archives` in `config/release.json`. Every archive is read back byte for byte. The same files make the same archive, so an update carries only what changed. Loose stay the texts, the films, the libraries, `Ops`, and the pictures the launcher chooses. 11 tests with the real packer.

Found on the way: `Archive.exe` ends without a word at a path over 259 characters (in 2026-11 that was taken for the number of files). A release is run in a game folder of its own now, stock game and release alone (`scripts/release_game.py`, runner option `--game`): my first way, putting the packed mod in the deployed one's place, left it there when a run was stopped.

**In the game, packed (2026-12-27):** five starts `20261227T015530Z-boots`; all five Stonewall maps with every unit of a side, `stonewall_units` `T020055Z`, `T020216Z`, `T020402Z`, `T020538Z`, `T020700Z`; `garrison_repair` `T020822Z`; the lobby with every option `T022019Z-lobby`. The logs complain of nothing the loose copy's do not, and the module's fingerprint is the loose copy's (`d3274794`).

**The network match** from the packed form: `20261227T022253Z-lan-plain`, 8.1 of 8 frames a second on both sides, no sync error. **The vehicles:** `T022802Z-blitzkrieg_vehicles`, 355 of 356; the one is the case's own building spot, mended since.

**From the loose 1.0.1 to the archives:** in the end-to-end test the game folder held the published 1.0.1 (463 files); the new launcher took 434 of them away, wrote 40 and left no empty folder. The next update with one changed script was 242 KB and moved one file. A whole package is 608 MB, the installer 616 MB.
<!-- SECTION:NOTES:END -->
