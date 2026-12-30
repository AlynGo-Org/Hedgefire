---
id: TASK-28.9
title: Prove campaign play on the release candidate
status: Blocked
assignee: []
created_date: '2026-12-30T01:54:22Z'
updated_date: '2026-12-30T07:14:31Z'
labels:
  - release
dependencies:
  - TASK-28.7
parent_task_id: TASK-28
priority: high
type: chore
ordinal: 79000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Start Tiger Ace through the real menu in an isolated profile, reach Villers-Bocage and verify a movement order and convoy progression.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Record screenshots and logs showing play and no fatal errors on this candidate.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 The card records the result, evidence and any remaining limitations.
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
Prepare the child-process campaign harness from the last successful route. Once the candidate exists, load Tiger Ace on an isolated launcher installation, check Villers-Bocage, tank movement and convoy progress in screenshots and logs, and retain evidence tied to the manifest.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Campaign harness prepared for 1.1.1 with the same process-specific input and isolated profile as the previous run. Run only on a verified candidate. This is preparation, no campaign result yet.

Paused at the owner's request on 2026-12-30. The preparation driver stopped during identity checking, before packaging. Only highlights.md was written in the 1.1.1 release folder. No candidate exists. Keep prior test evidence separate from any future build.
<!-- SECTION:NOTES:END -->
