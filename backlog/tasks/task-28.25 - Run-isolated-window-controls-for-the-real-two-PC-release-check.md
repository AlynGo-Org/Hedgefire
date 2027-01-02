---
id: TASK-28.25
title: Run isolated window controls for the real two-PC release check
status: Done
assignee: []
created_date: '2027-01-01T21:46:07Z'
updated_date: '2027-01-02T10:04:03Z'
labels:
  - network
  - testing
  - release
dependencies: []
parent_task_id: TASK-28
priority: high
type: chore
ordinal: 122000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The second game is running in its interactive desktop. The initial PowerShell on-demand UI probe returned access denied, even for an information-only task. Avoid global input. Use the existing Python game tester against its own windows only.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Show both installed copies can reach LAN using only window-bound controls. No desktop capture, physical input or session takeover. Verify cleanup of the temporary runner.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 The card records the result, evidence and any remaining limitations.
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
Use the existing project input module and the second PC's Python with the signed-in user and no elevation. Validate test process path, launch time, and window ownership before input. Read only new test status and logs. Confirm the existing window reaches the menu, then close only that game. Keep failures visible and remove scoped helpers after the physical test.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Use a short-lived Python controller on each PC with only its own new Popen PID and game window. Start via an interactive per-user scheduled task on the second PC. Validate the original disc message before continuing. Use the existing LAN scene on the two machines with the same token. Wait for the owner's game to exit and run separately from local LAN batches.

Game tunnel port 6121 is listening under RustDesk in addition to the support tunnel. The new physical peer preflight stopped before starting any game. The active executable on the second PC changed externally from the verified installed 2.604 program to the old 2.602 hash. Kept the protected fresh original and the player's changes in place, and asked for coordination. No click, test bootstrap or game was started.

P000012 proved the 1.2.0 menu and LAN lobby on both PCs. Both logs showed the RustDesk link up, but the game chose a direct LAN route. The tunnel-only QA assertion stopped the run before the match. Both controlled games exited 0 with test files removed and profiles restored. Match only the two actual local network interfaces or the precise tunnel endpoints, classify the route separately and repeat the real physical match. Keep all networking and validation unchanged.

P000013 followed a direct LAN path verified against both active interfaces. Both games loaded the same six-player map but the engine recorded 2 Humans, 0 Computers despite a popup opening. The initial assertion caught it. Inspect the host's game-only lobby picture and verify the actual seating and both peers' final checks in a fresh run. Neither this run nor a link-up counts as a computer delivery.

P000014 reached the lobby on both game windows. The host's in-game capture showed Normal Computer Player in the third seat with a ready guest. Both games logged 2 Humans, 1 Computers and 11/11 assertions. A 650 ms gap between opening the seat menu and selecting Normal worked. All three helper tasks were verified idle and removed, both profiles restored and zero remaining game processes.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Verified the two game windows and the complete delivery scene, then removed all on-demand network tasks. Only project-owned temporary materials remain under TASK-28.12.
<!-- SECTION:FINAL_SUMMARY:END -->
