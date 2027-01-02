---
id: TASK-28.20
title: Verify the Wehrmacht Pantherturm construction failure on the release build
status: In Progress
assignee: []
created_date: '2027-01-01T21:01:51Z'
updated_date: '2027-01-02T10:17:15Z'
labels:
  - release
  - computer-players
dependencies: []
parent_task_id: TASK-28
priority: high
type: bug
ordinal: 117000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Both attempts of company_commanders_wehrmacht on axis_defense reported pantherturm: built at spot 12 as failed.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Identify why construction failed and verify the correct behavior in a repeatable game case.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 The card records the result, evidence and any remaining limitations.
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
Review the case, both results, logs, images and game data. Correct the actual fault and rerun the affected tests.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Both runs had 11 planned sites in supply. Spot 12 was outside the array. Eight sites were already used, three were rejected. A site with no coordinates ended the order poll as successful without a construction command. The 1.1.1 case had 13 sites and the gun built at 10. Add unused in-supply alternatives when the first grid runs out, keep the same building, crew, supply and 100% completion assertions, and require an actual site. Prove with a forced 11-site starting side and the official line on the packed release.

20270102T040027Z and 20270102T050808Z passed 63/63 on the 13-site start plus 3 reserve sites, building the gun at site 10. Run another test from the constrained side before closing.

20270102T053601Z checked the fixed start. It provided 13 sites and 3 reserves and again completed the gun at site 10. The extra exercise on the 11-site side remains queued. No gameplay or packaging change.
<!-- SECTION:NOTES:END -->
