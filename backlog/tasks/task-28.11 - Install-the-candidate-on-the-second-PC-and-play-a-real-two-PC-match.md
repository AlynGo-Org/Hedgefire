---
id: TASK-28.11
title: Install the candidate on the second PC and play a real two-PC match
status: Done
assignee: []
created_date: '2026-12-30T01:54:24Z'
updated_date: '2027-01-02T10:02:30Z'
labels:
  - network
  - release
dependencies:
  - TASK-28.5
  - TASK-28.7
parent_task_id: TASK-28
priority: high
type: chore
ordinal: 81000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Install the same candidate on the freshly prepared second PC and verify both program patches, settings and version. Exercise the game tunnel, lobby, match start, orders and synchronisation on both machines.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Both PCs run the same verified installer build.
- [x] #2 Record both peers joining, loading, playing and ending a match without a desync or crash. A local two-copy run is separate evidence.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 The card records the result, evidence and any remaining limitations.
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
Review the previous physical test harness and the installed LAN setup. Plan the two-PC proof, including a clean release game, version checks, computer player and weapon handoff, first orders, sound warnings, match end, log comparison and cleanup. Prepare without starting a second test alongside a player's game. Verify the real tunnel and installed copies before play.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Requires the second PC, a clean installation and the candidate. No real two-PC result yet.

The owner restored the second PC and SSH. Keep the physical test before publication. Verify both game payloads against the 1.2.0 candidate, then test on both Windows PCs in a slot separate from the local suite. The game tunnel is a distinct step.

Reviewed the earlier real RustDesk proof, the current LAN runner and the two-PC script. The real game route uses local port 6121 to remote localhost:6112. The release suite uses different ports. Only the previous lobby sequence and game log checks are relevant. The previous working files and their paths are obsolete. Use the actual candidate installer and each PC's own game files. No whole game program or profile transfer, no interruption of the network, and no global input. Separate the real game from the isolated network runs.

Use only the locally verified installer for this second-machine test. Transfer it after the game media. Verify local and remote SHA-256 B2B4C5196F249CCDD80909932E2FB4724BD6F87A548271C1D129E2DE88619463 for the 1,685,820,618-byte installer before starting it. The public workflow builds its own installer independently.

On the first PC use --silent --installto in private staging with both launcher shortcut and Windows registration guards. Compare the installer, application files, approved support resource, payload and a new sync of the campaign test copy. Do not start a match while the main suite is active.

First PC passed a real, silent, isolated installation from the hashed 1.2.0 setup. Both links and original Windows registration unchanged. Verified approved support input. Launcher executable SHA-256 88bdcfed707c73b78ccd0e4c3364de5b4c3a122be045d0b83d4126159fc5d971, DLL 9d1a88266ad9a5aa49a6dd4360a8169308c18910163217421e8a138cc5356442, payload manifest 8c43af54347a22b10b2df8975e38f16cca73c763b7e1364b464658f5a00fc959 match the source build. All 132 sync targets verified.

SFTP transfer completed. Verified the remote candidate is 1,685,820,618 bytes and its full SHA-256 matches B2B4C5196F249CCDD80909932E2FB4724BD6F87A548271C1D129E2DE88619463. Waiting on the five base-game patches and separate RustDesk game tunnel before testing.

Second PC setup succeeded, same candidate build 1.2.0+b117ed2b, EXE, DLL and manifest digests as the first PC. Independently hashed all 130 installed files, both outputs and the unmodified engine module. Verified the retained original, both launcher shortcut targets and repeat sync with 132/132 current. Game executable hashes differ by original edition, see TASK-28.24. Test the normal menu on the second PC first, then the actual match separately from the local LAN suite.

Both RustDesk listeners confirmed locally, with the SSH connection pinned to the same test PC. Owner is preparing licensed media. The physical run will use the actual synced candidate, the game's windowed mode and the existing shared weapon_delivery scene. Copy only the test Lua and Python helpers, protect each PC's own playback and preferences locally and verify both match reports and route. No external input, Wi-Fi changes or profile transfer.

P000014 on 2027-01-02. Two physical Windows PCs, candidate 1.2.0 on both, 6p_montherme with two humans and one Normal computer. Both logs confirm loading, 11/11 checks, 12 identical result lines including delivery at 5.25 and 3.5 s, the local delivery cue for each buyer, and the computer receiving one item with zero drops. Scene complete at 54.375 game seconds on both, exit 0 on both with no fatal or synchronization errors. Restored test files and settings on both. Both addresses matched the other PC's LAN interface. RustDesk links came up, but the game chose direct LAN. Private reports in local/releases/1.2.0/P000014-physical.json. This covers the two-PC case, not an evening with distant friends.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Verified the same installer, two separate Windows installations and a complete network delivery exercise with a computer on a physical LAN. Both reports match and the games closed cleanly.
<!-- SECTION:FINAL_SUMMARY:END -->
