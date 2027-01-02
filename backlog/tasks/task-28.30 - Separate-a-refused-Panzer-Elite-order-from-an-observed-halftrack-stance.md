---
id: TASK-28.30
title: Separate a refused Panzer Elite order from an observed halftrack stance
status: In Progress
assignee: []
created_date: '2027-01-02T05:09:59Z'
updated_date: '2027-01-02T10:29:13Z'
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

Full run 20270102T101524Z has a separate observation. Squad 21 remained moving at 45 s, with no refused order and no stance observed. The rule only requests a stance on a stopped vehicle and may follow active infantry. Arrange the half-track and infantry with more separation, halt both at setup, verify the stationary condition and the nearby squad, then let the AI order it. Keep the 45 s deadline, require the toggle and a separate movement check. Repeat the strict trio and the full line on one slot.

The full run also missed the mounted quad's ground hit. Compared both stored game captures. Random starts mirror the 95 m and 125 m sites onto very different terrain. The western start had two successful strict runs. Use that same physical lane for these three fixtures whichever player spawns there, preserve both ranges and record the selected start. The other units and the separate follow exercise keep their own setup.

101524Z ended with normal process exit and exactly three missed observations. A fresh fixed-start test followed by the full suite line is running with the same payload. The three observations have mandatory positive checks on both runs. See the separate pe-lane reports under diagnostics-120.
<!-- SECTION:NOTES:END -->
