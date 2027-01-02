---
id: TASK-28.12
title: Finish the remote test and remove temporary support material
status: Blocked
assignee: []
created_date: '2026-12-30T01:54:25Z'
updated_date: '2027-01-02T05:09:43Z'
labels:
  - network
  - release
dependencies:
  - TASK-28.11
parent_task_id: TASK-28
priority: high
type: chore
ordinal: 82000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Keep the player installation and profiles intact. Close only test-owned processes, remove temporary transfer and test files and restore the agreed support access state.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Confirm the installed game remains usable. Check temporary artifacts and account for the owner-controlled tunnels and temporary support access.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 The card records the result, evidence and any remaining limitations.
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
The second machine is currently unavailable. Verify cleanup directly when access returns.

Cleanup inventory now includes the temporary on-demand setup task, installer-state script, UI probe JSON and blank installer view under the transfer folder. The read-only probe task was unregistered after use. Remove only test material after validating the installed game. The backup stays private on the second PC.

Include only the named Hedgefire-Patch-120-0 through Hedgefire-Patch-120-4 on-demand tasks for the verified patches. Check the program path and completion before unregistering each. No changes to player tasks or remote access settings.

In the absence of a game process, retire only the 13 completed, verified on-demand setup, patch, initial launch and observation tasks. Confirm exact action executable, arguments, state and no triggers before unregistering each. Preserve the installer staging, local backups and remaining materials until the playable launch and physical match are proved. The second launch ended at the interactive task time limit while waiting for the original game disc.

Verified each of 13 tasks was idle, was an exact test task with its expected executable and arguments, and had no triggers. Unregistered all 13. Zero matching tasks remain. No test game is running. Keep the saved-game backup, original retail executable, and profile copies on that PC.
<!-- SECTION:NOTES:END -->
