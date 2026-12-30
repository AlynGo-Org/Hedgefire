---
id: TASK-34.4
title: Pair actual frame times with process-only sound in the intro probe
status: Done
assignee: []
created_date: '2026-12-30T07:56:43Z'
updated_date: '2026-12-30T14:00:20Z'
labels:
  - testing
  - sound
  - intro
dependencies: []
parent_task_id: TASK-34
priority: high
type: chore
ordinal: 94000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The current frontend check forces -nosound and labels captures with requested times. TASK-8 requires actual timing for an audible run.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Preserve silent defaults. An isolated movie probe records the requested and actual times and supports --sound.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 The card records the result, evidence and any remaining limitations.
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
Pass the sound flag into the frontend test, log wall-clock timestamps bracketing each window capture, compare against the authorised process-only loopback. Keep the samples local.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
20261230T085640Z-frontend launched with both movies and sound. Captures stored requested seconds and time brackets. Verified late captures under load and matched the first transition to ~2.8 s of film, but silence after the application mixer prevents an audio alignment verdict. Keep TASK-8 open.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Frontend supports sound on request and records actual frame times. Silent default preserved. Evidence stored locally.
<!-- SECTION:FINAL_SUMMARY:END -->
