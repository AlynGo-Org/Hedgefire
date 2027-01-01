---
id: TASK-28.11
title: Install the candidate on the second PC and play a real two-PC match
status: In Progress
assignee: []
created_date: '2026-12-30T01:54:24Z'
updated_date: '2027-01-01T14:27:07Z'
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
- [ ] #1 Both PCs run the same verified installer build.
- [ ] #2 Record both peers joining, loading, playing and ending a match without a desync or crash. A local two-copy run is separate evidence.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 The card records the result, evidence and any remaining limitations.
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
<!-- SECTION:NOTES:END -->
