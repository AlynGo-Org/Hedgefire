---
id: TASK-12.5
title: Releases are proved on a raw game and made by one tool
status: In Progress
assignee: []
created_date: '2026-12-27T10:27:34Z'
updated_date: '2026-12-27T16:01:03Z'
labels:
  - release
  - tooling
dependencies: []
documentation:
  - Hedgefire/Source/docs/plans/2026-12-27-one-repository-and-setup.md
parent_task_id: TASK-12
priority: high
type: chore
ordinal: 38000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Tasks 16 and 17: the raw game folder, release.py in four steps, the release set, the end-to-end update test.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 The launcher itself installs into a folder that holds nothing but the raw game, and the mod runs there
- [x] #2 The release set can be interrupted and goes on
- [ ] #3 What is published equals what was tested, by digest
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 Its own case was seen failing before the change and passing after it, in the game where the game can show it (docs/runtime-testing.md)
- [ ] #2 Looked at in the running game, or in the picture it makes, and not only in the code
- [ ] #3 The matching page under Hedgefire/Source/docs and the line in CHANGELOG.md are part of the same commit
- [ ] #4 Computer players use it too, where it is something a player can use (docs/ai-usage.md)
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
Check the runner and digest, exercise sync on a raw folder and implement the four release commands. Never publish without the required evidence.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
The local setup embeds the verified full package. The real launcher installed 130 files and rebuilt two binaries in the raw game folder. The 429 runs now include each army on a stock map. A byte comparison found only the Gazala archive and optional RustDesk installer changed. All 53 previous passes were on 2, 6 or 8 seats and are retained with the reason and initial results. No failed run was carried over.

20261227T153143Z-boots started twenty times with twenty clean exits and no crashes. The launcher-installed raw build passed two ordinary skirmishes on Angoville Farms in 20261227T154347Z-smoke and 20261227T154556Z-smoke.

A clean clone of 8577e12b, with 111 inputs read back from maps-1, delivered the same 9,143 source files and an identical manifest. SHA-256 over the payload was 30ce6ae91fbfc21a7abf4bf9b452ada370201797001f55e62d9b4abdd0e9923e. A retried crash cannot qualify. Documented art or AI warnings stay visible and need the actual run log and card before the notes can mention them.
<!-- SECTION:NOTES:END -->
