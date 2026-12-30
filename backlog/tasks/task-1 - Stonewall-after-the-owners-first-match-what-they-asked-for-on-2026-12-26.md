---
id: TASK-1
title: 'Stonewall after the owner''s first match: what they asked for on 2026-12-26'
status: Clarifying
assignee:
  - '@claude'
created_date: '2026-12-26T10:18:59Z'
updated_date: '2026-12-30T20:40:09Z'
labels:
  - stonewall
dependencies: []
documentation:
  - Hedgefire/Source/docs/stonewall.md
priority: high
type: enhancement
ordinal: 1000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The owner played the new Stonewall for 22 minutes on 2026-12-26 (Boucamps, Wehrmacht, many enemies, high income, three computer teammates, up to the boss of wave 8) and found it good on the whole. This card holds what they asked to have changed; every point of the message is a child of its own.

**Order.** The bugs first, then the headquarters' card with its icons, which belong together, then the lobby's names and flags. The upgrades by experience after the manner of Assault wait for the owner's decision on the proposal.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Every child card is done, or what is left of it is a card of its own with the reason
- [x] #2 The two-copy match (--lan plain --stonewall) passes on the final version
- [ ] #3 The owner has played it again and said what they think
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 Its own case was seen failing before the change and passing after it, in the game where the game can show it (docs/runtime-testing.md)
- [x] #2 Looked at in the running game, or in the picture it makes, and not only in the code
- [x] #3 The matching page under Hedgefire/Source/docs and the line in CHANGELOG.md are part of the same commit
- [x] #4 Computer players use it too, where it is something a player can use (docs/ai-usage.md)
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Every child but TASK-1.2 is done; that one waits for this PC's sound. The match between two copies of the game on the final files: 20261226T175832Z. **Left:** the owner plays again and says what they think (criterion 3), also of how hard it is: four computers alone hold sixteen waves now, while the enemy still counts each as 0.6 of a person.

The sole outstanding child TASK-1.2 records the physical two-PC requirement and why it is blocked. The owner's subsequent Stonewall screenshots and playtest feedback are on TASK-29 and TASK-31. The latest two-copy session T143419Z passed 20 checks per client. Do not infer the owner's verdict on the later balance changes.
<!-- SECTION:NOTES:END -->
