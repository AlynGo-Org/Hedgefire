# River map: test checklist 1 (greybox)

Map: **Hedgefire River Crossing** (`8p_hedgefire_river_crossing`), 8 players.
Plan: [`../../../docs/plans/2026-11-09-river-map-build.md`](../../../docs/plans/2026-11-09-river-map-build.md), checkpoint 1.

This is the greybox: terrain, river, water, crossings, bases, points and territory are in place.
**Expected and not a defect yet:** the ground still shows the template's old painted paths, there is no
decoration, and the lobby preview images belong to the template (Route N13). Those come in Tasks 8-9.

## Setup

1. Close WorldBuilder if it is open.
2. Start the game with `Hedgefire\Source\Start-Mod.cmd` (or the Hedgefire desktop shortcut).
3. Skirmish, map **Hedgefire River Crossing**, 8 slots: you plus 3 AI allies against 4 AI.
   Use an Allied faction that has jeeps and tanks early (US is fine). Resources: high, if offered.

## Checks (screenshot each result)

| # | Check | Expected |
| --- | --- | --- |
| 1 | Map loads; your HQ is at your starting base; the other 7 bases are occupied | Yes |
| 2 | Walk infantry over a large side bridge, an island bridge and a footbridge | All three cross |
| 3 | Drive a **jeep** and a **tank** over a large side bridge and over an island bridge | Both cross |
| 4 | Drive a **jeep** and a **tank** onto a **footbridge** | Both are refused (infantry only) |
| 5 | Walk infantry through a **ford** (the shallow water at the far left or right edge of the river) | Infantry crosses |
| 6 | Drive a **jeep** and a **tank** into a **ford** | Report what happens: cross or refused |
| 7 | Destroy one bridge (artillery or demolition), then rebuild it with engineers | It breaks, then can be rebuilt and used |
| 8 | Watch the AI for 15-20 minutes | AI crosses the river; note which crossings it uses |
| 9 | Capture a few points on both banks and the island victory point | Each point has its own territory; resources flow |
| 10 | Anything odd: units stuck, holes, points that cannot be captured | Note where (a screenshot helps most) |

If the game crashes or the map does not load, the log is
`Documents\My Games\Company of Heroes\warnings.log`.

## What the results decide

- Row 6: if a vehicle crosses a ford, both fords become footbridges (decided in the design).
- Row 4: if a vehicle crosses a footbridge, vehicle obstacles are added at its ends.
- Row 8: if the AI avoids a crossing or gets stuck, its chokepoint markers are moved.
