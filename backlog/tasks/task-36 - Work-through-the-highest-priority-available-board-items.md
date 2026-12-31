---
id: TASK-36
title: Work through the highest-priority available board items
status: Done
assignee: []
created_date: '2026-12-30T20:30:02Z'
updated_date: '2026-12-31T13:13:26Z'
labels:
  - launcher
  - tooling
dependencies: []
priority: high
type: chore
ordinal: 103000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The owner requested work in priority order, with open questions raised directly. Keep the existing hold on installers and publication. Leave blocked audio and remote work on their own cards.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Review outstanding critical and high items, including the Stonewall parent, record their disposition and handle eligible launcher work first.
- [x] #2 Verify changes with focused tests and update the individual cards. Keep private details out of Git and do not package or publish a release.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 The card records the result, evidence and any remaining limitations.
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
Review the existing Stonewall feedback and blockers. Inspect update delivery under TASK-33 and resolve support UI choices on TASK-17. Use separate cards for new outcomes. Keep binary packaging and remote work paused.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Critical speech verification still requires a physical peer and audible playback. The release and installer hold remains in force. TASK-1 awaits owner feedback. TASK-33 and its HTTP checks are complete in 78820abf. TASK-17 has a verified opt-in panel in c48edde9 with no destination in the default build. It remains in Clarifying. Now working on the next available playtest items, beginning with TASK-29.1.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Checked the critical blockers, verified direct update downloads and the hidden-by-default support panel, and delivered the tested camera-independent changes in 5b81c80f. T031734Z and T032441Z verified both commander settings. T033516Z verified the AI fight. T034102Z verified the two-occupant display and purchase. See TASK-36.3 for deployment. Remaining choices and unsupported conditions stay on TASK-17, TASK-29.6, TASK-29.7 and the physical test cards. No public artifacts.
<!-- SECTION:FINAL_SUMMARY:END -->
