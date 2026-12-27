---
id: TASK-1.2
title: Soldiers speak and warnings sound in every Hedgefire match
status: Blocked
assignee:
  - '@claude'
created_date: '2026-12-26T10:19:00Z'
updated_date: '2026-12-26T20:10:41Z'
labels:
  - stonewall
  - sound
dependencies: []
parent_task_id: TASK-1
priority: critical
type: bug
ordinal: 3000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
In the owner's match only the sounds of weapons and explosions were heard: no soldier spoke when selected, ordered or under fire, and no warning or announcement came. The original Stonewall has them.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 A squad bought at the headquarters answers when it is selected and when it is ordered, in both armies of each side
- [x] #2 The commander's warnings are heard (a squad or the headquarters under attack, a unit ready, a squad lost)
- [x] #3 The sound log of a match names no speech file that could not be opened for a unit the mode sells
- [ ] #4 The same is true on every one of the five maps and in a match between two machines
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
**Cause found on 2026-12-26, and it is wider than Stonewall:** no match of Hedgefire has had voices since the mod has a name of its own. The module file names `SpeechManagerHedgefire.cache` as the list of the game's voices (`scripts/manage.py` renamed the stock module's `SpeechManagerCoH.cache` with the rest of the names), and no such file exists. The stock list lies in `WW2SoundSpeechEnglish.sga` (479,404 bytes).

**Seen in the logs of the owner's PC:** the voices load in 0.14 to 0.31 seconds in every match of the stock game and in 0.002 to 0.005 seconds in every match of Hedgefire from 2026-11-07 on, with sound or without. In the owner's Stonewall match the queue of voices then ran full 201 times. The released 1.0.0 and 1.0.1 have the fault too.

**Proof.** Every unit answers when it is selected: stonewall_voices, US 20261226T171645Z (Boucamps), Wehrmacht T171934Z (Dawnville): 66 units each with the sound on, none without a voice. What is said was recorded from the game itself and turned into text (stonewall_warnings, music and effects off): US on Urban Battle T174240Z and T174615Z: "Build it or blow it, it's all the same to us" as the bought engineers come out, "Engineer unit lost", "Got hostiles in the compound. Base is under attack"; Wehrmacht on Central Island T174925Z: "Ready, Pioneers", "Base is taking fire". The whole case is green for both sides (T181248Z on Urban Battle, T181755Z on The Castle War). Two machines with the sound on: 20261226T175832Z, no unit without its voice on either.

**Definition of done:** red 20261226T121509Z (codes without a voice, the sound flat). docs/unit-voices.md.

**Blocked, and why:** the answer to an order (criterion 1, and with it 4) is played by the case since the evening, but nobody could record it: Windows' sound service on this PC stopped at 20:00 for every program, probably through my recorder, and starting it anew needs the owner's consent as administrator. Then: stonewall_warnings for both sides once more, with scripts/record-game-sound.cs, seven minutes.

**The owner, 2026-12-26, on the sound service:** leave it for now. The last recording waits until the PC has been started anew.
<!-- SECTION:NOTES:END -->
