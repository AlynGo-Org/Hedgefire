---
id: TASK-12.1
title: Stale data is gone and the history holds no program of the game
status: Done
assignee: []
created_date: '2026-12-27T10:27:31Z'
updated_date: '2026-12-27T15:48:14Z'
labels:
  - tooling
dependencies: []
documentation:
  - Hedgefire/Source/docs/plans/2026-12-27-one-repository-and-setup.md
parent_task_id: TASK-12
priority: critical
type: chore
ordinal: 34000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Tasks 1 and 2 of the plan: a verified bundle, three paths out of the unpushed commits, 76 GB of old pictures, copies and build outputs.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 The history is bundled and none of the three paths is in it any more; the pushed commits keep their hashes
- [x] #2 What was deleted is listed with its size, and what Git lacked is kept in one packed file
- [x] #3 scripts/clean.py keeps it so by rule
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
Verify the moved paths, kept archives, checks and repeatable cleanup rules.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Verified the pre-move bundle and the ZIP of 5,322 intermediate files. The pushed tip aaaec983 is still an ancestor. No full program remains among the three historical paths. The original cleanup ledger totals 76.43 GB, including 66.59 GB of run pictures and films, 0.09 GB previews, 4.93 GB deploy copies and snapshots, 3.72 GB old builds, 0.47 GB drafts and downloads, 0.63 GB test logs. Nine runs were kept whole. The clean.py temporary-kit test passed with the open-card exception.
<!-- SECTION:NOTES:END -->
