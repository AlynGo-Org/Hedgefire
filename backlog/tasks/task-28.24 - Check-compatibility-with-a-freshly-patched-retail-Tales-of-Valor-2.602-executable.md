---
id: TASK-28.24
title: >-
  Check compatibility with a freshly patched retail Tales of Valor 2.602
  executable
status: In Progress
assignee: []
created_date: '2027-01-01T21:37:05Z'
updated_date: '2027-01-02T05:18:56Z'
labels:
  - release
  - launcher
  - compatibility
dependencies: []
parent_task_id: TASK-28
priority: critical
type: bug
ordinal: 121000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The official English upgrade sequence on the second PC produced a 2.602.0.199 program with an unfamiliar SHA-256. A stock game must remain intact and usable. Determine supported inputs and safe recovery before installing the candidate.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Preserve the newly installed program and verify the edition, actual compatibility and release behavior without disabling verification or modifying licensing.
- [ ] #2 Verify installation on a supported local input and document the limitation if the fresh edition cannot be used.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 The card records the result, evidence and any remaining limitations.
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
Read the launcher patch rules, known versions and documentation. Verify the fresh and previously installed files locally on the second PC using hashes, signatures and metadata only. Keep both backups and do not send a commercial program between PCs. Ask about any edition selection if required.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Both 2.602.0.199 files are 9,268,104 bytes. The fresh executable has a valid vendor signature, while the older kept copy reports a signature mismatch. The list known_bases only controls an additional whole-output check. GamePatch.Apply validates the actual changed positions on other versions of the same edition. The earlier full-hash restriction came from our preflight, not a launcher error. Pin the verified new signed input in this test, back it up separately, then use the real installer and unchanged launcher with the original validation rules. Stop if that launcher refuses the input. No substitution of older files.

Verified the fresh signed 2.602.0.199 input twice, including a separate, hash-matched private backup. The real 1.2.0 installer exited 0. Sync copied 130, built 2 and deleted 0. The installed EXE has version 2.604.0.199 and SHA-256 b5486e47ae5898167fff739e4ad1d47790782a9918d73bce22f8adb6d78b86e3, distinct from the alternate build. Repeat sync validated 132 with no modifications, and the original SHA-256 stayed unchanged. Retain the different hashes and verify the actual start and network match before claiming compatibility.

The signed 2.602.0.199 installation launched after real sync and reached the original-disc prompt. The second launch showed its English text. The 2.604 file later changed externally to the old 2.602 hash before the physical match. The fresh original and its independent backup still matched. Wait for the owner's licensed media and coordination before touching the changed game.
<!-- SECTION:NOTES:END -->
