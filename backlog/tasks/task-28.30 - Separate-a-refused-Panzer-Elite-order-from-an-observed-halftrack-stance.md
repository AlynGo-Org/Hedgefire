---
id: TASK-28.30
title: Separate a refused Panzer Elite order from an observed halftrack stance
status: In Progress
assignee: []
created_date: '2027-01-02T05:09:59Z'
updated_date: '2027-01-02T10:16:08Z'
labels:
  - ai
  - testing
  - gameplay
dependencies: []
parent_task_id: TASK-28
priority: high
type: bug
ordinal: 127000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The Panzer Elite command report counted one less assertion on the second attempt. An engine-refused request cannot demonstrate that the medical halftrack took its position. The other intermittent cases concern the quad gun resuming ground fire and a short-barrel Panzer IV leaving its position.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Show whether each action is available on the test units and why the halftrack sometimes stays mobile or has a refused request. Document the relevant rule and check the gun and tank movement independently.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 The card records the result, evidence and any remaining limitations.
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
Read the behavior rule, original request conditions and checks on the two run reports. Preserve unsupported and refused observations separately from proof of the stance. Verify the corrected case in the packed game.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
20270102T100214Z-ai_orders reproduced an actual refusal with friendly infantry 11.3 m away (limit 25 m). The mounted AA gun hit the jeep at 0 m displacement and the tank moved 12 m. The production ability requires both pe_tank_destroyer and pe_tank_destroyer_21, each min_completed=1. The test only granted the doctrine. Grant both as infantry_auras already does. Require an actual activation for this halftrack even on the full run. Test the same isolated trio and complete PE orders.

Use the existing checked private game from the campaign and physical test as isolated slot 2. Verify the digest and absence of the temporary peer files before the two new runs. Keep the primary raw installation for the ongoing weapon trace. At most two test slots, no additional game installation, no user game and no change to the release ledger.

20270102T100917Z-ai_orders passed 15/15 with exit 0. With the same friendly squad 11.3 m away the speed buff actually activated, and movement reached 13 m. The gun hit the jeep with no displacement and the tank left its stance and moved 12 m. The full PE run follows on this installation.
<!-- SECTION:NOTES:END -->
