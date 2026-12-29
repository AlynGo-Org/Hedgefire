---
id: TASK-12.5
title: Releases are proved on a raw game and made by one tool
status: Done
assignee: []
created_date: '2026-12-27T10:27:34Z'
updated_date: '2026-12-29T00:10:36Z'
labels:
  - release
  - tooling
dependencies: []
documentation:
  - Hedgefire/Source/docs/release.md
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
- [x] #3 What is published equals what was tested, by digest
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 Its own case was seen failing before the change and passing after it, in the game where the game can show it (docs/runtime-testing.md)
- [x] #2 Looked at in the running game, or in the picture it makes, and not only in the code
- [x] #3 The matching page under Hedgefire/Source/docs and the line in CHANGELOG.md are part of the same commit
- [x] #4 Computer players use it too, where it is something a player can use (docs/ai-usage.md)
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

Local prepare at 43dc4b40 with a fresh raw copy. The 1,685,376,222-byte setup SHA-256 is 4e660fc785d04619bbbb3ea5f9ba913479ca93bb34b076793e0a9361ff07f092. It contains the byte-identical full package. All payload files matched. An independent clean checkout and maps-1 gave digest d5ee1f8436b9f4a2b3d8ecf30c2e72cab5ce44c8b12488ad34bbfc29a3954dbc. The public build and comparison remain pending.

The verified candidate is now under local/releases/1.1.0, digest d5ee1f8436b9f4a2b3d8ecf30c2e72cab5ce44c8b12488ad34bbfc29a3954dbc. All 429 reports are present. 418 passed and 11 are reviewed nonfatal failures. Both the installer gate and the release report gate passed.

Compare the full and delta SHA-256 values in the update feed with the actual draft. Recheck local hashes and request fresh GitHub metadata after the game, then download again from the published release. Both new tests failed before the change and all 59 release checks passed afterwards.

The tagged installer matched the tested payload on fresh Windows and again when downloaded here. Angoville run 20261228T235713Z-smoke lasted 86.3 seconds and exited with code 0. All four public downloads matched the draft hashes. Setup SHA-256 235204ec11760304415a8556821fac5ad9b808ac4bf364335e1e0e734c2cb493. The early candidate is superseded. No AI change.
<!-- SECTION:NOTES:END -->
