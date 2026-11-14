# River map design (first original multiplayer map)

Status: design, agreed with the user on 2026-11-09. Not built yet.
Build plan: [`plans/2026-11-09-river-map-build.md`](plans/2026-11-09-river-map-build.md).
Working title: **Hedgefire River Crossing** (Claude's call; the user may rename it).
How maps are built, set up and checked: [`map-making.md`](map-making.md).
Project rules (vanilla base, no scripts except the generated `_id.scar`, English
in-game text): [`../../AGENTS.md`](../../AGENTS.md).

## Intent

The user wants large team battles (4v4, also 3v3) on a map shaped by a river,
where the fighting concentrates at the crossings. It is played by a mix of people
on LAN and AI players in Skirmish. A river map also suits the builder's strengths:
it is decided by terrain and placement more than by dense decoration.

## Goals

1. **8 starting positions**, 4 per team on opposite banks. 3v3 uses 3 per side
   and leaves one twin pair empty (see Bases).
2. **Fair by construction:** point symmetry. Every item at `(x, z)` has an
   identical twin at `(-x, -z)` (same blueprint, same rotation + 180 degrees).
3. **Crossings** (user decisions):
   - 3 vehicle crossings: two large side bridges and a central island reached by
     two short bridges;
   - 2 footbridges, infantry only;
   - 2 shallow fords on the flanks for infantry. If testing shows vehicles can
     also use a ford, replace both fords with footbridges (user decision).
4. **All bridges destructible and rebuildable** by engineers (user decision). The
   stock bridge blueprints already do this: 300 hit points, a `_wrecked` entity,
   `can_repair = true`.
5. **AI plays it properly:** an `ebps\gameplay\ai_military_chokepoint` at both
   ends of every crossing (precedent: stock `4p_lyon`, 10 markers for 4 crossings).
6. **Normandy summer** look (user decision), stock vanilla assets only.
7. Works in **Skirmish and LAN**; each verified separately (LAN test deferred
   until a second PC is available).

## Non-goals

- No scripted events or objectives; no Campaign use.
- No new art assets, no unit or balance changes outside the map.
- No content from Blitzkrieg or Improved.

## Anti-goals (a failure even if the map loads)

- One team or one base has an advantage (broken symmetry).
- The AI stands idle or cannot reach the other bank while crossings exist.
- Visible template leftovers: old roads or textures that do not match the new
  terrain, floating or buried objects.
- (Guess, unconfirmed with the user) a crossing nobody uses, or one crossing
  that alone decides the game.

## Layout (agreed)

Map 512 x 512 m, coordinates -256..256, north is +z. The sketch the user approved
is reproduced by these numbers.

**River:** centre line `z = 40 * sin(pi * x / 256)` (point-symmetric S-curve),
about 32 m wide, deep enough to be impassable except at fords. It splits around
the central island.

**Crossings** (x positions; the river's z follows from the centre line):

| Crossing | x | Blueprint (stock) |
| --- | --- | --- |
| Central island, north and south arm | 0 | `bridge_25_01` on each arm |
| Side bridges | -160, +160 | `bridge_35_01` |
| Footbridges | -80, +80 | `foot_bridge_25_01` (start intact; Claude's call) |
| Shallow fords | -225, +225 | terrain only |

Blueprints live under `ebps\environment\art_ambient\bridges\`. Stock evidence for
bank height: on `6p_seine_river_docks` bridge entities sit at 6.1 m with banks near
10 m, on `4p_lyon` at 9.0 m with banks near 13 m. Banks should be about 4 m above
the bridge entity's height; confirm in WorldBuilder that both ends meet the bank.
Stock maps line river banks at bridges with `bridge_wall_0x` quay walls.

**Bases** (north team; south twins at `(-x, -z)`):

| Player | North position | Twin player | South position |
| --- | --- | --- | --- |
| 0 | (-180, 215) | 4 | (180, -215) |
| 1 | (-60, 222) | 5 | (60, -222) |
| 2 | (60, 222) | 6 | (-60, -222) |
| 3 | (180, 215) | 7 | (-180, -215) |

Stock 8-player maps put players 0-3 on one side and 4-7 on the other
(`8p_king_of_the_hill`, `8p_montargis region`). With that pattern, 3v3 leaves
players 3 and 7 empty, which are twins, so 3v3 stays symmetric. Confirm the slot
order in a real lobby.

**Points** (north list; each has a south twin at `(-x, -z)`), plus one centre VP:

| Kind | North positions | Total |
| --- | --- | --- |
| Victory point | (-150, 25); centre island (0, 0) | 3 |
| Fuel | (-100, 62), (200, 72), (-225, 120) | 6 |
| Munitions | (-210, 165), (0, 125), (115, 105), (-40, 45) | 8 |
| Plain (`no_resource_point`) | (-120, 160), (125, 168), (232, 140), (-240, 45), (60, 55) | 10 |

27 points; stock 8-player median is 28. Positions are sketch-accurate; the
builder may move a point up to about 15 m to fit terrain, keeping its twin exact.

## Constraints and method

- Template route from `map-making.md`: start from a stock 8-player 512 x 512 map
  whose 8 starting positions are already owned. Recommended template:
  `8p_king_of_the_hill` (about 2,470 entities to clear, against 4,815 on
  `8p_montargis region`). Move the starting positions; keep their owners as in
  the Bases table.
- Terrain from a generated 8-bit height map. At 1 m spacing a 512 m map needs
  513 x 513 pixels; only the 256 m case (257 x 257) is verified, so check the
  template's spacing first (`map-making.md`).
- Territory: one sector per point and per base, generated by WorldBuilder's
  territory tool and then checked for symmetry.
- Map files go to `Hedgefire\Data\scenarios\mp\`; copy them into
  `workspace/Hedgefire/` and commit, per the README rule for files saved in the
  game folder.

## User decisions after the builder check (2026-11-09)

- **Automation fallback:** try texture painting, territory and decoration through
  WorldBuilder automation first. Where decoration or painting cannot be automated,
  simplify it; no manual WorldBuilder work for the user. Territory is the
  exception: if it cannot be automated, stop and ask the user, since the map does
  not work without it.
- **In-game tests are run by the user** with Claude's checklist, at two
  checkpoints: after the greybox (crossings, fords with a vehicle, AI crossing,
  bridge destruction and rebuild) and after completion. About 20-30 minutes each,
  with screenshots. Claude does not start the game.
- **LAN test is deferred:** there is no second PC now. The map is delivered on
  the Skirmish tests; the LAN test stays open and is recorded as unverified.

## Calls made by Claude after the builder check

- **"Vehicle"** means every wheeled or tracked vehicle, jeeps and motorcycles
  included. Footbridges and fords must stop all of them.
- **If a footbridge lets vehicles through**, block both ends with stock vehicle
  obstacles that infantry can pass. If no stock data-only obstacle does that,
  stop and report to the user before changing the crossing plan.
- **If the lobby does not give slots fixed positions** (3v3 not symmetric),
  accept it as the stock 8-player maps do; no separate 6-player version.
- **Territory is required, not optional:** points without sectors give no
  resources.
- **Order:** greybox first (terrain, river, crossings, bases, points, territory),
  then an in-game test of crossings and fords, and only then texture painting and
  decoration, because the ford result can change the river's shape.

## Left to the builder

Exact terrain shaping and river depth, roads (a guess: dirt roads from bases to
the crossings), hedges, trees and buildings for cover, texture painting, resource
blueprint tiers (`_medium`, `_high`; twins identical), atmosphere preset, lobby
images, and the order of work.

## Verification

1. `scripts/inspect-sgb.py`: 8 starting positions owned by players 0-7 at the
   table positions; every entity has a twin (a symmetry check script is part of
   the build).
2. Skirmish 4v4 with AI, then 3v3: AI crosses at every crossing type; a bridge
   can be destroyed and rebuilt; fords tested with a vehicle (apply the
   footbridge rule if it crosses).
3. LAN game between two PCs with identical mod files (deferred; see above).
4. The user's playtest feedback, then adjustments.

## Known risks

- Texture painting and decoration have not been tested through automation yet.
- Footbridges being infantry-only is assumed from stock use (`2p_lyon`,
  `4p_lyon`); no data field enforces it. Test it.
- If fords are replaced by footbridges and every crossing is destroyed, units are
  cut off until engineers rebuild one (accepted by the user).
