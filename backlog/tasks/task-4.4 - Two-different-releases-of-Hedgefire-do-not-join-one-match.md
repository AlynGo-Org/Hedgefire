---
id: TASK-4.4
title: Two different releases of Hedgefire do not join one match
status: Done
assignee:
  - '@claude'
created_date: '2026-12-27T00:56:09Z'
updated_date: '2026-12-27T01:23:30Z'
labels:
  - release
  - network
dependencies: []
documentation:
  - Hedgefire/Source/docs/release.md
parent_task_id: TASK-4
priority: high
type: bug
ordinal: 28000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The module files say `ModVersion = 0.1` whatever the release, and the engine turns a guest away only when his mod has another version (`JoinEvent::R_ModVersionMismatch`). So a friend who has not updated may join and the two games fall out of step. Blitzkrieg writes its own version (5.3.6). Found on 2026-12-27 while the release was laid beside Blitzkrieg's.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Two copies of the game whose mods have different versions do not get into one match, and two with the same do (network test)
- [x] #2 The fingerprint a host compares holds the scripts and the engine module as well as the attributes, and maps of a player's own do not change it
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
**The description is wrong in its reason, right in its fear** (2026-12-27, read in the disassembly; docs/release.md, "Who may join whom"). The game never compares ModVersion: it sends the build number of the executable. It does compare a fingerprint the engine module works out, and that holds every attribute, but the scripts only with -archiveOnly on the command line, and never the module itself. So two releases that differ in attributes are kept apart already; two that differ in scripts or in the engine module alone are not. The module file's version stays as it is.

**Plan:** the engine module takes the scripts into its fingerprint always, and a stamp of its own build. First the hole seen in the game: two copies in the network test, the guest with one script more.

**Built:** version 16 of the engine module (scripts/templates/own-release.asm): the scripts are part of the fingerprint always, of the scenarios the mod's own maps alone, and a stamp of the module's own build, four bytes of its SHA-256.

**Seen in the game:** the network test --other-release, the guest with one script more. Before: 20261227T010027Z, both b3f49f94, he joined. After: 20261227T011159Z, 75a2d121 and 8c4a5224, he does not get in; his list says "0 games listed, 1 filtered". Two equal copies: 20261227T011418Z, 8.0 of 8 frames a second, no sync error. A map of a player's own: the same fingerprint at the main menu without it and with it (d3274794). It takes a tenth of a second. 45 tests of the engine module, 101 of the runner and the network test.

**On the way:** a dead copy's ports were held by Windows for good, so the network test takes the next hundred then.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
A game of another release of Hedgefire is no longer in a friend's list, whatever the two differ in: attributes, scripts or the engine module. Equal copies, and players with maps of their own, play as before.
<!-- SECTION:FINAL_SUMMARY:END -->
