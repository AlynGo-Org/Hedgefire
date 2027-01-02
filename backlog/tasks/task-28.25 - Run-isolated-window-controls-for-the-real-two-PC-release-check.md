---
id: TASK-28.25
title: Run isolated window controls for the real two-PC release check
status: In Progress
assignee: []
created_date: '2027-01-01T21:46:07Z'
updated_date: '2027-01-02T05:16:05Z'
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
- [ ] #1 Show both installed copies can reach LAN using only window-bound controls. No desktop capture, physical input or session takeover. Verify cleanup of the temporary runner.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 The card records the result, evidence and any remaining limitations.
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
Use the existing project input module and the second PC's Python with the signed-in user and no elevation. Validate test process path, launch time, and window ownership before input. Read only new test status and logs. Confirm the existing window reaches the menu, then close only that game. Keep failures visible and remove scoped helpers after the physical test.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Use a short-lived Python controller on each PC with only its own new Popen PID and game window. Start via an interactive per-user scheduled task on the second PC. Validate the original disc message before continuing. Use the existing LAN scene on the two machines with the same token. Wait for the owner's game to exit and run separately from local LAN batches.

Game tunnel port 6121 is listening under RustDesk in addition to the support tunnel. The new physical peer preflight stopped before starting any game. The active executable on the second PC changed externally from the verified installed 2.604 program to the old 2.602 hash. Kept the protected fresh original and the player's changes in place, and asked for coordination. No click, test bootstrap or game was started.
<!-- SECTION:NOTES:END -->
