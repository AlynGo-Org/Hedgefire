---
id: TASK-28.8
title: Run the full release suite on a clean installation
status: Blocked
assignee: []
created_date: '2026-12-30T01:54:22Z'
updated_date: '2026-12-30T07:14:30Z'
labels:
  - release
  - maps
dependencies:
  - TASK-28.7
parent_task_id: TASK-28
priority: high
type: chore
ordinal: 78000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Use the release driver for the full gameplay matrix, maps, startup repetitions, skirmishes and lobby checks with a clean game. Recheck every previously failing case on the candidate.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Record the manifest digest, exact totals and logs from the current payload.
- [ ] #2 Explain and resolve any new failures. The previous version’s failure review cannot stand in for proof.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 The card records the result, evidence and any remaining limitations.
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Paused at the owner's request on 2026-12-30. The preparation driver stopped during identity checking, before packaging. Only highlights.md was written in the 1.1.1 release folder. No candidate exists. Keep prior test evidence separate from any future build.
<!-- SECTION:NOTES:END -->
