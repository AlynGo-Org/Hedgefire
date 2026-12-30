---
id: TASK-34.2
title: Exercise building tabs with clicks and stock shortcuts in isolated tests
status: Done
assignee: []
created_date: '2026-12-30T07:51:47Z'
updated_date: '2026-12-30T14:11:07Z'
labels:
  - testing
  - stonewall
dependencies: []
parent_task_id: TASK-34
priority: high
type: chore
ordinal: 92000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
TASK-29.8 needs the same control in Stonewall and ordinary play. Limit key messages to F1, F3 and F5 on the isolated test window only.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Show the controls work in an ordinary game. Verify the two unavailable tabs stay disabled while the headquarters remains accessible in Stonewall.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 The card records the result, evidence and any remaining limitations.
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
Use the existing test-only post_key helper and screenshots. Do not send global input. Check script selection state when available.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
T080559Z and T085221Z both found that Misc_ClearSelection is absent. Use the existing guarded call for squad selection and a posted ground click in the tab test. Re-run both cases.

Ordinary WSC and heavy motor pool selectors in 20261230T135202Z matched both the clicks and F3/F5 pressed in the isolated game. HQ click worked. Allow three more seconds for the last screenshot before the case closes.

T140259Z, Axis headquarters only. Both F3 and F5 and their clicks left both disabled selectors dark, and the headquarters was still selectable. Ordinary support and heavy motor pool remained active by click and keyboard in T135202Z.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Verified the two layouts in live game captures. Three shortcuts are posted to the game window only.
<!-- SECTION:FINAL_SUMMARY:END -->
