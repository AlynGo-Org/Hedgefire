---
id: TASK-41
title: A LAN test leaves its second game open when the first closes slowly
status: Done
assignee: []
created_date: '2027-01-01T00:07:38Z'
updated_date: '2027-01-01T00:08:16Z'
labels:
  - tooling
  - network
dependencies: []
priority: medium
type: bug
ordinal: 110000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
On 2027-01-01 (20261231T235001Z-lan-plain-weapon-delivery, a busy PC) the host took more than 60 s to end. The harness gave up there, never closed the guest, could not remove its files and lost the result, though the match had passed.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Every copy is told to end before the harness waits for any of them; a unit test fails on the old order and passes on the new one
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 Its own case was seen failing before the change and passing after it, in the game where the game can show it (docs/runtime-testing.md)
- [x] #2 Looked at in the running game, or in the picture it makes, and not only in the code
- [x] #3 The matching page under _Modding/docs and the line in docs/changes.md are part of the same commit
- [x] #4 Computer players use it too, where it is something a player can use (docs/ai-usage.md)
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
tests/scripts/test_lan_match.py StopTests: fails on the old order (the guest was never told to end), passes on the new one; 33 tests OK. Each copy now has 180 s to go. The two leftover games and the harness's files of that run were removed; the run's own logs hold 11 passed checks on each side and no sync error.
<!-- SECTION:NOTES:END -->
