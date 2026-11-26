# Hedgefire changes

Everything Hedgefire changes in Company of Heroes: Tales of Valor 2.602, one line per feature: when
it was decided or built, the first release that ships it, and the page that holds its details. A
change updates this list in the same commit (user request, 2026-11-26).

**Release** is the first Hedgefire release with the change; **next** means built on `main` and not
released yet (releases are on hold until the owner says so).

## Gameplay

| Change | Since | Release | Details |
| --- | --- | --- | --- |
| Tank and tank destroyer main guns reach twice as far, anti-tank guns 1.5 times as far; sight unchanged | 2026-11-22 | next | [range-sight.md](range-sight.md) |
| Snipers see and shoot twice as far; machine guns and infantry anti-tank launchers reach 1.5 times as far, and machine-gun crews and launcher carriers see 1.5 times as far | 2026-11-07 | 1.0.0 | [range-sight.md](range-sight.md) |
| Engineers with the Structure Repair Kit (British: Expert Engineer) repair the HQ, bunker, machine-gun nest or converted house they hold; convertible houses take the HQ health settings | 2026-11-07 | 1.0.0 | [garrison-repair.md](garrison-repair.md) |
| US Elite Mortar Section at the Weapons Support Center: six men, 25-pounder shells, triple mortar range | 2026-11-03 | 1.0.0 | [elite-mortar.md](elite-mortar.md) |
| US and Wehrmacht snipers use 1 population instead of 4, campaign variants included | 2026-11-03 | 1.0.0 | [sniper-population.md](sniper-population.md) |

## Interface and presentation

| Change | Since | Release | Details |
| --- | --- | --- | --- |
| The start-up intro is rebuilt around a Normandy field map | 2026-11-22 | next | [intro.md](intro.md) |
| A redesigned Hedgefire title and AlynGame identity, the full Company of Heroes title and a new game icon | 2026-11-22 | next | [branding-runtime-fix.md](branding-runtime-fix.md) |
| The campaign-map artwork is back in the front end | 2026-11-21 | next | [branding-runtime-fix.md](branding-runtime-fix.md) |
| A start-up intro, the AlynGame mark and then the Hedgefire title, in place of the stock logos | 2026-11-14 | 1.0.0 | [intro.md](intro.md) |
| Daylight loading screens and main-menu art, three of each, changing at every launch, and the Hedgefire title | 2026-11-14 | 1.0.0 | [branding-runtime-fix.md](branding-runtime-fix.md) |
| The mouse-wheel zoom reaches 1.5 times further | 2026-11-07 | 1.0.0 | [camera-zoom.md](camera-zoom.md) |

## Distribution

| Change | Since | Release | Details |
| --- | --- | --- | --- |
| The launcher accepts the patched game 2.603.0.199, and its What's new card uses the full height | 2026-11-21 | 1.0.1 | [hedgefire-design.md](hedgefire-design.md), section 10 |
| The Hedgefire launcher: one installer, then updates and Play from one window | 2026-11-14 | 1.0.0 | [hedgefire-design.md](hedgefire-design.md), section 10; [release.md](release.md) |

## Outside the mod

| Change | Since | Details |
| --- | --- | --- |
| A multiplayer player whose connection goes silent gets three minutes to come back instead of about 12 seconds (configurable), and the game reports version 2.603. It patches `RelicCOH.exe`, so it applies to the original game and every mod; a standalone tool beside this kit | 2026-11-21 | `../_DisconnectTimeout/README.md` |

## Decided, not built yet

| Change | Decided | Details |
| --- | --- | --- |
| Five veterancy stars instead of three: each army keeps its own way of earning them (the US by combat, the Wehrmacht by purchase) with two more steps; the mod's range and sight increases move into the stars, from the stock values | 2026-11-26 | design in progress |
| The Elite Mortar Section only with the Infantry Company doctrine, and one at a time | 2026-11-26 | [elite-mortar.md](elite-mortar.md), once built |
| A river multiplayer map | 2026-11-09 | [river-map-design.md](river-map-design.md) |
