---
id: TASK-37
title: >-
  A new intro film: the siege of a town, of the family of the game's own
  pictures
status: Done
assignee: []
created_date: '2026-12-30T20:39:50Z'
updated_date: '2026-12-30T23:16:19Z'
labels:
  - art
  - sound
dependencies:
  - TASK-35
references:
  - https://higgsfield.ai/blog/happy-wan-prompt-guide
documentation:
  - Hedgefire/Source/docs/intro.md
  - Hedgefire/Source/docs/hedgefire-design.md
priority: high
type: feature
ordinal: 106000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The owner finds the 15-second hedgerow film of 2026-11-27 poor and faulty (hardly any movement, yellow blobs, a soldier with a green face), and its bright daylight does not match the menu, loading and launcher pictures. Asked on 2026-12-30: a new 15-second film, made with Higgsfield, in which infantry, tanks and other arms besiege a town and enter it; of the family of the pictures made for the game; the scenario strengthened and cinematic; the quality chosen for what the game plays; the prompts so complete that a shot need not be made twice.

Decided by the owner on 2026-12-30:
- Six separate shots of 4 to 5 s in 720p, at most 100 Higgsfield credits in all. Going past that needs a new approval.
- The model is Happy Wan. If the account's plan does not open it, go on within the same limit with the best model that is open: Muse Video 2.0, then Kling 4.5.
- The Americans attack, the Germans defend.
- The owner sees and approves the opening picture of every shot before any credit is spent. The pictures are made with Codex, which costs no credits.

The film, 15 s, with the broken church spire in every shot and nearer each time:
1. 0-3.0 s: black smoke and embers under the AlynGame mark; the smoke opens on the besieged town.
2. 3.0-5.2 s: a row of howitzers fires at the town one after the other, fighters pass over.
3. 5.2-7.4 s: a Sherman breaks through the town wall, infantry behind it.
4. 7.4-9.8 s: the squad goes up a burning street beside the tank, tracers tear at the walls.
5. 9.8-12.0 s: a Tiger comes out of the smoke, turns its gun on the camera and fires; the picture goes white.
6. 12.0-15.0 s: out of the white, men and tanks enter the church square; the game's title lands in the sky.
A new orchestral score and the shots' own sounds, no dialogue. The mark and the title come from their exact PNGs.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 The owner has approved the opening picture of each of the six shots before any credit is spent
- [x] #2 No more than 100 Higgsfield credits are spent, and the card names the spending
- [x] #3 Every shot is looked at frame by frame and shows no stray blob, no wrong insignia or lettering and no part of a tank or man that changes shape in a way a viewer notices
- [x] #4 The film is 15 s at 1280x720, opens on the AlynGame mark and ends on the game's title, both from their exact PNGs, with score and sounds and no dialogue
- [x] #5 The game plays the film from its first shot to the title at a start in a window, without a decoder fault and without a stock logo
- [x] #6 The owner has seen the finished film and accepts it
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 Its own case was seen failing before the change and passing after it, in the game where the game can show it (docs/runtime-testing.md)
- [x] #2 Looked at in the running game, or in the picture it makes, and not only in the code
- [x] #3 The matching page under _Modding/docs and the line in docs/changes.md are part of the same commit
- [x] #4 Computer players use it too, where it is something a player can use (docs/ai-usage.md)
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
Working files lie in `local/intro-siege/` (this PC only) until the film is accepted; then the sources go to `design/hedgefire/intro/siege/` through `scripts/import-art.py` and the working folder goes.

1. Opening pictures with Codex. First the town (last picture of shot 1): it fixes the broken church tower, the light and the colours for all others. Then the wall (it fixes the Sherman), then the rest with those two and the launcher's pictures as references. Each is looked at in full size.
2. CHECKPOINT: the owner sees all pictures and approves them. Nothing is uploaded and no credit is spent before that.
3. Upload the approved pictures. The first request is shot 1 with Happy Wan in 720p, from a first to a last picture; it also shows whether the plan opens the model. If it is refused, Muse Video 2.0, then Kling 4.5, within the same limit.
4. The other five shots, each from its picture, with a prompt after the model's guide: one camera move, physics as cause and effect, counts and screen direction fixed, sounds named. Every clip is looked at as a sheet of frames; only a faulty shot is made again. Each spending is written on this card.
5. The edit: `film_intro.py` learns the white flash between shots 5 and 6 and the time of the studio mark (tests first), `intro.json` names the new shots, a new score is laid under them.
6. Build, a start of the game in a window with the films on, pictures of every shot, then the pages `docs/intro.md` and `docs/hedgefire-design.md`, the art guide and the changelog.
7. CHECKPOINT: the owner sees the finished film.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Opening pictures made with Codex on 2026-12-30: smoke, town (chosen from two), wall, Tiger; looked at in full size, tower, light and colours agree. The guns were drawn with long barrels and muzzle brakes, which the American M2A1 105 mm howitzer does not have, and have to be corrected. Still to make: the corrected guns, the street, the square. Codex refused further pictures until 2026-12-31 02:09 (usage limit) and the house image server was off, so the owner is asked how to go on. The motion prompts of all six shots are written (`local/intro-siege/prompts/`). No credit spent.

2026-12-30, the owner approved the opening pictures of shots 1, 3 and 5 and had their clips started, and had the three missing pictures made with GPT Image 2.6 on Higgsfield (about 4 credits, within the limit of 100) because Codex was at its limit. Shots 2, 4 and 6 still need the approval of their pictures.

The plan opens Happy Wan: the first request was accepted. Spent so far, 2026-12-30: shot 1 (5 s, from the smoke to the town) 10 credits, shot 3 (4 s) 8, shot 5 (4 s) 8, the three pictures with GPT Image 2.6 in high quality and 2k 2 each. Together 32 of 100.

Clips of shots 1, 3 and 5 arrived (1280x720, 24 fps, with sound) and were looked at four frames a second, the falling wall at eight: no blob, no change of shape, no wrong sign; the sounds show the events at their times and no music or voice. The first tries are kept.

Pictures of shots 2 and 6 are right (short-barrelled M2A1 howitzers; the title fits the sky of the square). The street picture had the tank facing the camera and was corrected with one edit (2 credits): it now drives up the street with the squad. Spent: 34 of 100. The prompts of shots 2, 4 and 6 were matched to what the pictures show (four soldiers in the street, nine in the square).

The owner approved the pictures of shots 2, 4 and 6 and kept the clips of 1, 3 and 5. All six clips are first tries; looked at three to five frames a second, no fault found. Score: two cues by Sonilo (12 s of siege at 100 beats a minute, 6 s with the final chord). A cue by Seed Audio was refused and its 3.1 credits came back. Spent in all: 59.13 of 100 (clips 50, pictures 8, music 1.13).

The edit: cuts at 3.6, 5.4, 7.8, 9.6 and 12.0 s, all on the score's beat; the wall falls on the beat of 6.0 s; the score stops before the Tiger fires and the last chord comes with the title. The film now runs at 24 fps, as the clips and as the stock films of the campaign (WW2/Movies/CXP2_*.avi), where the old one repeated every fourth frame at 29.97.

Found and mended in `film_intro.py`: the automatic levelling followed the sound and lifted the first two seconds by 14 dB, the rest by 5 and the cannon shot by 2, measured on the draft. The mix is now levelled by one gain. New tests, each seen failing first: 24 fps, white flash between two shots, times of the studio mark, a shot's sound ringing on, levelling, reading the new keys.

In the game (a separate game folder of the 1.1.0 package with the new film in it, in a window, silent). Run 20261230T221123Z-frontend: the film played from its first shot to the title in its 15 s, clean, no stock logo; the Tiger's flash came 12 s after the first picture. But the lowest eight or nine rows stopped being renewed at 5.7 s. The old film shows the same (20261230T194019Z-frontend, an orange strip under the grass), so it is the player's doing. Every frame now has 16 black rows at the top and at the bottom (1.85:1); the test for them was seen failing first. Run 20261230T221924Z-frontend: in all 38 pictures of the film the lowest rows are pure black, everything else as before.

All 360 frames were also searched for strongly green, yellow-green, blue or violet patches: none; the same search finds 169 frames of the old film. All 13 tests of `test_build_intro.py` pass. The sources with a record each (28 files, 69 MB; the old film's were 71) lie ready in `local/intro-siege/sources`, the new text of `docs/intro.md` in `local/intro-siege/docs`. Not judged: how the music sounds, which needs ears. Waiting for the owner's word on the finished film; nothing is in `mod/` or committed yet.

The owner saw the finished film on 2026-12-31 and accepted it. Its sources lie in `design/hedgefire/intro/siege/`, the edit list in `design/hedgefire/intro/intro.json`; the 26 files of the hedgerow film are gone from `design/` and stay in the history.

Built again from there, the film, its sound and the blank clip came out byte for byte as the files the game had played (2026-12-31). All 13 tests of `test_build_intro.py` pass on the final state. Before the deployment `manage.py check` named the film's three files and nothing else; what they replaced lies in `local/backups/before-deploy-20261230T230021417744Z`.

In the installed game, after the deployment (in a window, silent), run 20261230T231316Z-frontend: the mark, all six shots, the title and then the loading screen, from 92.7 s to 107 s after the start; no stock logo, the lowest rows black in all 22 pictures of the film. Two runs before it (20261230T230140Z-frontend, 20261230T230414Z-frontend) gave no picture, because other work kept every core busy and the window opened after the last request. The checks of the film should wait for the window instead: TASK-38.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
The new intro film is in the game: the siege of a Norman town in six shots, 15 s, in the colours of the menu, loading and launcher pictures. The owner accepted it on 2026-12-31. It replaces the hedgerow film, whose sources stay in the history.

- Spent: 59.13 of the approved 100 Higgsfield credits. All six clips are first tries.
- Sources, prompts and models: `design/hedgefire/intro/siege/`; how it is made and what the game's player accepts: `docs/intro.md`.
- `scripts/film_intro.py` runs at 24 fps, can join two shots with a white flash, lets a shot's sound ring on, levels by one gain, and keeps 16 black rows at the top and at the bottom because the game's player stops renewing the lowest ones. 13 tests, the new ones seen failing first.
- Played in the game from the mark to the title, in a separate game folder and in the installed one.

Computer players: does not apply to a film.

Open: whether sound and picture agree at a normal start needs the owner's ears (TASK-8). The film check should wait for the game's window (TASK-38). The highlights of the next release hold their eight lines already; to name the film there, one of them has to go.
<!-- SECTION:FINAL_SUMMARY:END -->
