---
id: TASK-28.4
title: Resume the setup transfer and verify the source on the second PC
status: In Progress
assignee: []
created_date: '2026-12-30T01:54:16Z'
updated_date: '2027-01-01T14:44:33Z'
labels:
  - network
  - release
dependencies: []
parent_task_id: TASK-28
priority: high
type: chore
ordinal: 74000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Use the supplied English installer and the five official patches from 2.500 to 2.602. Keep credentials and licence data off the board.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Keep the source inventory and digests for verification.
- [ ] #2 Recheck the expected host and resume incomplete files. Match all lengths and SHA-256 digests on the destination before replacing the old installation.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 The card records the result, evidence and any remaining limitations.
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
2027-01-01. The owner restored the second PC and its SSH tunnel for the physical tests. Recheck only the project tunnel, pinned host, machine identity, previous transfer, authenticated file inventory and current disk state. Resume only missing media and verify hashes before any replacement. Confirm the game tunnel separately.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
535 files, 8655701971 bytes. The local digest list reached the second PC. The data stream disconnected. Following the restart the tunnels were absent and the owner confirmed that the second PC is unavailable. Transfer completion is unverified.

The user opened the port. The project's RustDesk session reaches the correct peer but SSH closes before authentication. Three matching channel logs show the peer refused localhost:22. Asked for the existing enable script after reboot and the additional game tunnel. Use only the pinned project host alias and check the machine again. Prepare resumable file verification without modifying the existing game.

All 535 source files rehashed locally, 8,655,701,971 bytes including 5 English patches. Signature checks on the installer executables returned Valid. Excluded product-key and unrelated files. Local transfer plan tested with a 4,000-byte partial, one simulated mismatch and 533 correct files. Awaiting remote SSH listener.

Pinned host key, machine identity, interactive session, administrator scope and D volume checked again. The old manifest exactly matched D24A9337E1E9FDD5F3EDFD67F033E67E53AAA26BC2CF49E33664B470C45FA25D. One complete file and one verified prefix accounted for 1,351,887,761 bytes. Resumed 7,303,814,210 bytes with SFTP. No old game change.
<!-- SECTION:NOTES:END -->
