# River Map Build Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: use `running-a-plan` (the user's rule; never
> `superpowers:subagent-driven-development` or `superpowers:executing-plans`). Steps use checkbox
> (`- [ ]`) syntax for tracking.

**Goal:** build the approved 8-player river map `8p_hedgefire_river_crossing` into Hedgefire.

**Architecture:** one JSON layout file is the single source of truth for every coordinate. Python
expands it into point-symmetric placements, generates the height map and checks saved maps.
WorldBuilder does what only it can (import terrain, create entities, water, territory, painting,
pathfinding); entities are placed roughly with posted clicks and then moved to exact coordinates by
patching their fixed-size `.sgb` records, followed by a WorldBuilder re-save.

**Tech Stack:** Python 3.14 (`unittest`, Pillow from `tools/art-venv` only for images), PowerShell 7
helpers in `scripts/worldbuilder.ps1`, WorldBuilder.exe `-attrpreview`.

**Spec:** [`../river-map-design.md`](../river-map-design.md); method and limits:
[`../map-making.md`](../map-making.md).

## Execution protocol

Run every task and every step to the end without stopping. Do not report between tasks and do not
ask whether to continue. These are the only checkpoints:

1. **After Task 7 (greybox)**: the user runs checklist 1 in Skirmish (crossings, a vehicle at a ford
   and a footbridge, AI crossing, destroying and rebuilding a bridge) and sends screenshots. The
   result can change the river (fords to footbridges), so nothing visual starts before it.
2. **After Task 10 (complete)**: the user runs checklist 2 and gives play feedback.
3. **Conditional stops** (spec): territory cannot be created by automation; water cannot be created;
   not even a uniform ground texture can be painted; a footbridge passes vehicles and no stock
   data-only obstacle stops them. Each one stops the run with a report.

Everything else is a ruling: decide it, record it in the plan's Rulings section, keep going.

## Resuming after the rename (2026-11-14)

The mod became Hedgefire (`docs/hedgefire-design.md`). The map's saved files still carry the
retired name inside and in their file names, so they were moved out of the mod into
`backups/river-map/` (git-ignored) and the map is excluded from releases. To resume: copy the
`.sgb` and its companion files from there into `Hedgefire\Data\scenarios\mp\`, open the map in
WorldBuilder and save it as `8p_hedgefire_river_crossing`, which rewrites every file under the new
name; then delete the copies under the old name and continue with the open tasks below.

## Global Constraints

- Vanilla Tales of Valor 2.602 data only; no Blitzkrieg or Improved content.
- No scripts except the `_ID.scar` WorldBuilder generates; never edit it.
- Data only; in-game text English. Map name "Hedgefire River Crossing"; description at most 32
  characters.
- 512 x 512 m, 8 starting positions, players 0-3 north (z > 0), 4-7 south.
- Point symmetry: every item at `(x, z, heading)` has a twin at `(-x, -z, heading + 180)` with the
  same blueprint; tolerance 0.5 m and 1 degree.
- Map files: `Hedgefire\Data\scenarios\mp\8p_hedgefire_river_crossing.*`, copied to
  `workspace/Hedgefire/Data/scenarios/mp/` and committed on `main` (project decision: main only).
- WorldBuilder runs with `-attrpreview`, driven only by window messages (`scripts/worldbuilder.ps1`).
  Running it is approved with this plan; it appears on screen. Never start `RelicCOH.exe`.
- No personal or machine paths in tracked files.
- Template: stock `8p_king_of_the_hill` from `WW2\Archives\WW2Data.sga`.

## Review Focus

1. **A base without flat build space**: the HQ and first buildings need flat ground. Height varies
   less than 0.5 m within 40 m of every base (Task 2 test `test_bases_are_flat`).
2. **A point in water or on a bank**: every point except the island VP is at least
   `width/2 + 15` m from the river centre line (Task 1 test `test_points_clear_of_river`).
3. **A bridge whose ends do not meet the banks**: units cannot get on. Every bridge end is passable
   for Land and Heavy Crusher in WorldBuilder's impass overlay (Task 6, screenshot per bridge).
4. **A ford deep enough to block infantry**: ford cells are passable for Land in the impass overlay;
   the river elsewhere is impassable for all pass types (Task 5).
5. **Asymmetric territory**: sectors come out symmetric because the points are; checked visually with
   the territory overlay rotated 180 degrees against itself (Task 7).

## Rulings

(Filled in during the run, one line each: `Ruling: <decision> — <why> — <cost if wrong>`.)

- Ruling (plan): resource points use the base tiers `fuel_point` and `munition_point` everywhere —
  the spec leaves tiers to the builder and the base tier keeps income close to stock 8-player maps —
  a wrong tier only shifts income and is a one-blueprint change.
- Ruling (plan): terrain levels: banks and plains 12 m, river bed 6 m, water surface 9.5 m, ford bed
  8.8 m (0.7 m of water), island top 12 m, bridge entity height 8 m (stock: bank minus 4 m),
  import maximum 32 m — taken from stock river maps' heights — wrong levels only need a re-import.

- Ruling (Task 1): plain point (60, 55) moved to (60, 62), and its twin with it — it was 26 m from the
  river centre line, under the 31 m the plan's test requires; the spec allows moves up to 15 m — none.
- Ruling (Task 1): 4 vehicle bridge entities (2 `bridge_35_01`, 2 island `bridge_25_01`) plus 2
  footbridges; the plan's "6 bridges incl. 2 island arms" counted footbridges — the spec says two side
  bridges and two island arms — none.
- Ruling (Task 1): base twins keep the template's blueprints (`starting_position` north,
  `starting_position_2` south), so the symmetry check pairs bases by player (p and p + 4) instead of
  blueprint — matches stock 8-player maps — none.
- Ruling (Task 1): a crossing's twin may have the same heading or heading + 180 (a bridge is the same
  end to end); chokepoint headings are ignored — only positions matter for markers — none.
- Ruling (Task 1): moving one item yields two asymmetry messages (it and its former twin), so the test
  asserts the moved item is named — same guard, exact count is not meaningful — none.

- Ruling (Task 3): `check_entities(placed, layout)` holds the logic and `check_map` wraps it, so the
  checker is tested without a WorldBuilder-made file; the map check compares positions only (headings
  of points are cosmetic and bridge headings are set by `snap`) — a wrongly rotated bridge shows on
  screen, not in `check` — Task 6's bridge screenshots cover it.
- Ruling (Task 3): `snap` matches bases by owner instead of distance — the template's starting
  positions sit far from the new bases — none.
- Ruling (Task 4): template switched from `8p_king_of_the_hill` to `8p_route_n13` (also 512 x 512, 8
  owned starts) — King of the Hill holds 8 player-owned `ebps\props\mg42_hmg` props that Blueprint
  List does not show and posted selection could not isolate; Route N13 has no props — none.
- Ruling (Task 4): Route N13 gives even players `starting_position` and odd players
  `starting_position_2`; the layout follows it, so twins (p, p + 4) share a blueprint — none.
- Ruling (Task 4): the template's 8 owned `map_entry_point` entities are kept and snapped like bases
  (WorldBuilder warns that every active player needs one; the design had missed them) — none.
- Ruling (Task 4): the height grid is 769 x 769 at 1 m, covering 768 m (the 512 m playable area plus a
  128 m border); `layout.json` records `terrain_m: 768` and the generator spans it — a wrong extent
  would misplace the river, caught by the orientation probe.
- Ruling (Task 4): 3D views are captured with WorldBuilder's own Take Screenshot (`Save-WbRender`),
  which works while the window is covered; screen captures are not used because the user's screen
  is in use — none.
- Ruling (Task 4): 4 rubble splats (`stone_broken_01/02`, `rubble_collapse`, `rubble_stone`) resist
  Delete Selected; they are removed or covered in Task 8 if visible — a few rubble decals at worst.
- Ruling (Task 5): the orientation probe is a plane (8 m east, 4 m north) read back through entities
  placed after the import (WorldBuilder does not re-seat existing entities on import); the heights
  matched the unflipped mapping to 0.03 m, so `--flip-z` is not used — none.
- Ruling (Task 5): screen positions come from a ground-plane homography fitted to entities placed at
  known pixels (5 points, then a check point that landed 0.8 m from its target); the camera must not
  move after calibration — a moved camera only misplaces entities, which `snap` and `check` catch.
- Ruling (Task 5): water is made with the water tool by a right click on the river bed with Default
  Water Depth 3.5 m (bed 6 m to surface 9.5 m); it floods the whole connected channel — none.
- Ruling (Task 5): passability is verified from `DATAIMPS` (16-byte header, then four 256 x 256 layers
  of 2-byte cells at 2 m, rows south to north; bit 0x80 water, 0x20 impassable) because WorldBuilder's
  screenshots omit overlays. Deep river: 1,286 of 1,287 samples impassable; fords: passable water in
  all four layers, so vehicles probably cross them; checkpoint 1 decides — none.
- Ruling (Task 6): the river was too wide for its bridges. Stock bridges sit 4 m below the bank, so the
  deck is at bank level and must rest on the bank tops; the river is now 24 m of water with 4 m quay
  walls (32 m gap under 35 m bridges), pinched to 15 m at the 25 m footbridges, island arms 15 m, ford
  ramps 12 m. The test `test_bridge_ends_meet_terrain` pins it — the in-game test confirms.
- Ruling (Task 6): bridges are verified in `DATAIMPS` layers 0-1 (bank, continuous deck, bank for all
  8 crossings) instead of low-camera screenshots, which need camera control not yet automated; layers
  2-3 use a registration not decoded, so vehicles on bridges are left to checkpoint 1 — a vehicle
  problem would show there.
- Ruling (Task 6): leftover calibration entities are removed by selecting them at their calibrated
  screen positions; `check` reports any extra entity — none.
- Ruling (Task 7): territory comes from WorldBuilder's "Calculate Voronoi" plus the two null
  conversions; symmetry is measured on `FOLDTCEL/DATACELL` (256 x 256 sector bytes at 2 m) instead of
  an overlay screenshot: 32 sectors, 100% of cells paired one-to-one with their 180-degree twin, and the
  save no longer warns about shared sectors — none.
- Ruling (Task 7): the template's 37 SCAR markers remain (they only produce `Marker_FromName` lines in
  the generated `_ID.scar`, used by no multiplayer script); removed in Task 8's clean-up if the marker
  tool can be driven — inert either way.
---

### Task 1: Layout source of truth

**Files:**
- Create: `design/maps/river-crossing/layout.json`
- Create: `scripts/river_map.py`
- Test: `scripts/test-river-map.py` (unittest, same style as `scripts/test-branding.py`)

**Interfaces:**
- Produces: `Placement(kind: str, blueprint: str, x: float, z: float, heading: float, player: int | None)`
  (namedtuple); `load_layout(path: Path) -> dict`; `river_z(x: float, layout: dict) -> float`;
  `expand(layout: dict) -> list[Placement]`; `find_asymmetries(placements: list[Placement],
  tol_m: float = 0.5, tol_deg: float = 1.0) -> list[str]`.
- `layout.json` holds the spec's numbers: `river` (amplitude 40, width 32, the plan's levels),
  `island` (half-length 34, half-width 22), `crossings` (island arms at x 0, `bridge_35_01` at
  x 160, `foot_bridge_25_01` at x 80, fords at x 225; west twins come from `expand`), `bases`
  (north players 0-3 at the spec's positions), `points` (north lists), `centre` (VP at 0, 0),
  `blueprints` (full `ebps\...` paths), and an empty `decor` list filled in Task 8.
- `expand` adds two `ai_military_chokepoint` placements per crossing, on the crossing axis 10 m
  beyond each bank (island arms count as two crossings: 16 markers), and gives bridges the heading
  perpendicular to the river tangent.

- [x] **Step 1: Write the failing tests** in `scripts/test-river-map.py`:
  `test_counts` (8 bases, 3 VP, 6 fuel, 8 munitions, 10 plain, 6 bridges incl. 2 island arms,
  2 footbridges, 2 fords, 16 chokepoints); `test_players` (players 0-3 have z > 0, twin of player
  p is p + 4 at (-x, -z)); `test_point_symmetry` (`find_asymmetries(expand(layout)) == []`);
  `test_asymmetry_detected` (moving one placement 2 m yields one message naming its kind and
  position); `test_points_clear_of_river` (every point except the centre VP is at least
  `32 / 2 + 15` m from `river_z`); `test_island_vp_at_centre`.
- [x] **Step 2: Run** `python -m unittest test-river-map` from `scripts`; expected: import error.
- [x] **Step 3: Write `layout.json` and implement the five interfaces** in `scripts/river_map.py`.
- [x] **Step 4: Run** the tests; expected: all pass.
- [x] **Step 5: Commit** `layout.json`, `river_map.py`, `test-river-map.py`.

### Task 2: Height map generator

**Files:**
- Modify: `scripts/river_map.py`, `scripts/test-river-map.py`

**Interfaces:**
- Consumes: Task 1.
- Produces: `height_at(x: float, z: float, layout: dict) -> float` (metres);
  `heightmap_pixels(layout: dict, size_px: int, max_height_m: float, flip_z: bool) -> bytes`
  (row-major grey, one byte per pixel, row 0 = image bottom); `write_tga(path: Path,
  pixels: bytes, size_px: int) -> None` (32-bit BGRA, image type 2, descriptor 0x08, the format
  WorldBuilder exports); CLI `python scripts/river_map.py heightmap --layout L --size N
  --max-height 32 [--flip-z] --out F` and `probe --size N --out F` (flat 12 m with one 20 m bump
  centred on world (+128, +128)).
- Terrain: plain 12 m with a symmetric undulation of at most 2 m that fades to 0 within 60 m of
  bases and banks; channel walls slope over 6 m; island raised to 12 m inside the river split; ford
  strips 14 m wide along each ford's crossing axis.

- [x] **Step 1: Failing tests**: `test_heightmap_point_symmetric` (pixel (i, j) equals pixel
  (N-1-i, N-1-j) for N = 513); `test_bases_are_flat` (max minus min of `height_at` sampled every
  2 m within 40 m of each base < 0.5); `test_river_levels` (bed 6.0 at the river centre away from
  island and fords; ford bed 8.8; island centre 12.0); `test_tga_header` (written file is
  18 + N*N*4 bytes, width and height N, 32 bpp, descriptor 0x08).
- [x] **Step 2: Run**; expected: failures for the missing functions.
- [x] **Step 3: Implement** the interfaces.
- [x] **Step 4: Run** the tests; expected: all pass.
- [x] **Step 5: Commit.**

### Task 3: Scenario library and map checker

**Files:**
- Create: `scripts/sgb.py` (the parsing now in `inspect-sgb.py`, made importable)
- Modify: `scripts/inspect-sgb.py` (thin CLI over `sgb.py`, same output)
- Modify: `scripts/river_map.py` (subcommands `check` and `snap`)
- Test: `scripts/test-sgb.py`; `scripts/test-river-map.py`

**Interfaces:**
- Produces in `sgb.py`: `Scenario(data: bytes, chunks: dict)`; `load(path: Path) -> Scenario`;
  `Entity(blueprint: str, position: tuple, rotation: tuple, owner: int | None, offset: int)`;
  `entities(sc: Scenario) -> dict[int, Entity]` (`offset` is the record's start in `data`);
  `terrain_grid(sc: Scenario) -> tuple[int, int]` (the first two u32 of `TERR/DATAINFO`);
  `patch_transforms(sc: Scenario, updates: dict[int, tuple[tuple, tuple]]) -> bytes` (rewrites only
  rotation and position of the given records).
- Produces in `river_map.py`: `snap_targets(placed: dict[int, Entity], targets: list[Placement],
  layout: dict, radius_m: float = 60.0) -> dict[int, tuple]` (nearest same-blueprint entity per
  target; position y from `height_at`, bridges at the bridge height; raises `SnapError` for a target
  with no candidate or a candidate claimed twice); `check_map(sc: Scenario, layout: dict) -> list[str]`
  (missing, extra or misplaced gameplay entities, wrong owners, asymmetries).
- The tests extract stock `2p_angoville farms.sgb` from `WW2Data.sga` with the reader in
  `scripts/inspect-ui-assets.py` into a temporary directory, and skip if the archive is absent.

- [x] **Step 1: Failing tests**: `test_stock_entities` (701 entities; entity 133980 owner 0,
  133992 owner 1); `test_terrain_grid_stock` (`(513, 513)` for Angoville, the first
  two u32 of its `TERR/DATAINFO`);
  `test_patch_roundtrip` (patch 133980 to (1, 2, 3); reload; position equal, file length unchanged,
  bytes outside the 48 patched bytes identical); `test_snap_moves_nearest` and
  `test_snap_rejects_missing` (synthetic entities); `test_check_reports_wrong_owner`.
- [x] **Step 2: Run** both test files; expected: failures.
- [x] **Step 3: Implement** `sgb.py`, slim `inspect-sgb.py`, add `snap_targets`, `check_map` and the
  CLI subcommands.
- [x] **Step 4: Run** both test files and `python scripts/inspect-sgb.py` on the stock map; expected:
  tests pass and output is unchanged from before the refactor.
- [x] **Step 5: Commit.**

### Task 4: Template and clean slate

**Files:**
- Create (game folder): `Hedgefire\Data\scenarios\mp\8p_hedgefire_river_crossing.sgb|.info|.options`

**Interfaces:**
- Consumes: Task 3 (`entities`, `terrain_grid`); `scripts/worldbuilder.ps1`.

- [x] **Step 1:** Extract `8p_king_of_the_hill` `.sgb/.info/.options` under the new name. Run
  `inspect-sgb.py` on it; expected: 8 starting positions, owners 0-7.
- [x] **Step 2:** Start WorldBuilder with `-attrpreview`, open the map, set Scenario Properties name
  "Hedgefire River Crossing" and description "4v4 river battle, island VP".
- [x] **Step 3:** In Blueprint List, select every blueprint except `starting_position` and
  `starting_position_2`, then Delete Selected; clear splats in Splat List the same way. Save.
- [x] **Step 4: Verify** with `inspect-sgb.py`: exactly 8 entities, all starting positions, owners
  0-7. Record `terrain_grid` of the template in the Rulings; it is the height map size from here on.

### Task 5: Terrain and water

**Files:**
- Create: `design/maps/river-crossing/heightmap.tga` (generated; not committed, rebuilt by CLI)

- [x] **Step 1: Orientation probe.** Generate `probe` at the template grid size, import it (min 0,
  max 32), place a temporary entity on the bump, read X and Z in Selection Information. If the bump
  is at (+128, -128) the image is flipped in z: use `--flip-z` from now on (record the ruling).
  Undo the probe import (re-import a flat map is acceptable if Undo does not cover it).
- [x] **Step 2:** Generate and import the real height map (the CLI prints the map's maximum height).
  Expected: the Export dialog's "current maximum height" equals that value within 0.2 m (8-bit steps
  of 32 / 255 m).
- [x] **Step 3:** Create water at 9.5 m over the river with WorldBuilder's water editor. If no water
  can be made, stop (checkpoint 3).
- [x] **Step 4: Verify** with Draw Impass Map for each pass type (Land, Light, Medium, Heavy
  Crusher): river impassable for all; ford strips passable for Land. Screenshot each. If a ford is
  passable for any crusher type, record it: vehicles may cross (the in-game test decides).
- [x] **Step 5:** Save; `inspect-sgb.py` still lists the 8 starting positions with owners 0-7.

### Task 6: Gameplay entities

- [x] **Step 1:** Place every gameplay placement from `expand(layout)` (bases excepted) with the
  Object Placement tool: real blueprint clicked in the tree, screen position estimated from the
  camera's top view to within the 60 m snap radius, no two same-blueprint entities closer than
  that. Player assignment stays World.
- [x] **Step 2:** Save, run `python scripts/river_map.py snap --layout L --sgb S --out S`, reopen in
  WorldBuilder and save again (regenerates pathfinding). The starting positions are snapped by the
  same command to the bases table.
- [x] **Step 3: Verify** `python scripts/river_map.py check --layout L --sgb S`; expected: no
  messages. Selected entities show `ebps\...`, Owner and ID (real entities, not Viz).
- [x] **Step 4: Verify bridges:** impass overlay screenshot at each bridge end, passable for Land and
  Heavy Crusher; a screenshot from low camera showing deck meeting both banks. A bridge that does
  not meet: adjust the bridge height ruling, re-snap, recheck.

### Task 7: Territory, greybox delivery, checkpoint 1

**Files:**
- Create: `design/maps/river-crossing/test-checklist-1.md`

- [x] **Step 1:** Generate territory with WorldBuilder's territory tool ("Add territory under new
  Points"; convert empty and isolated territory to null). If it cannot be automated, stop
  (checkpoint 3).
- [x] **Step 2: Verify** symmetry: Toggle Show Territory, top-down screenshot, compare it with itself
  rotated 180 degrees; sector borders match within one sector cell. One sector per point and base.
- [x] **Step 3:** Copy lobby images from the template under the new name as placeholders (replaced
  in Task 9). Run `python scripts/manage.py check`.
- [x] **Step 4:** Write `test-checklist-1.md`: start through `Start-Mod.cmd`; 4v4 Skirmish with
  AI; drive a jeep and a tank to a ford and onto a footbridge; destroy one bridge with artillery
  and rebuild it with engineers; watch whether AI crosses at each crossing type; screenshots of
  each result. Commit the checklist and the Rulings so far.
- [ ] **Step 5: Checkpoint 1.** Apply the result:
  - fords that pass any vehicle become footbridges in `layout.json` (`kind`, blueprint); raise the
    ford strips to river depth (Task 5 Steps 2-4), place the new footbridges (Task 6 Steps 1-4);
  - a footbridge that passes any vehicle gets a stock vehicle obstacle at both ends, chosen from
    `ebps\gameplay` and `ebps\environment` blueprints whose `impass_ext` blocks crushers but not
    Land, added to `layout.json` and placed as in Task 6; none exists: stop (checkpoint 3);
  - AI that does not cross: add chokepoint markers or move them, per the screenshots.
  Re-run `check` and send the user checklist 1 again only for what changed.

### Task 8: Ground texture and decoration

**Files:**
- Modify: `design/maps/river-crossing/layout.json` (`decor`, north half only)

- [ ] **Step 1:** Paint ground with WorldBuilder's tile painter: grass base, mud on banks and fords,
  dirt roads from each base to its nearest crossings. Fallback order (spec): uniform grass plus
  banks; uniform grass only; stop (checkpoint 3).
- [ ] **Step 2:** Add decoration to `decor` from stock Normandy blueprints (hedges, tree groups,
  farm buildings, bridge quay walls `bridge_wall_02`): cover near points and crossings, none within
  40 m of a base or on a road. Re-run Task 1 tests (symmetry covers decor).
- [ ] **Step 3:** Place, snap and re-save as in Task 6; `check` reports nothing; low-camera
  screenshots show no floating or buried objects.
- [ ] **Step 4:** Commit `layout.json` and the Rulings.

### Task 9: Lobby images

**Files:**
- Modify: `scripts/river_map.py` (subcommand `lobby-images`)
- Test: `scripts/test-river-map.py`

**Interfaces:**
- Produces: `render_overview(layout: dict, size: tuple[int, int]) -> PIL.Image` and the CLI writing
  `_map.tga`, `_map_base.tga`, `_map_slots.tga` with the template's exact dimensions and TGA
  header layout (read from the template files), `_map_slots` adding slot numbers 1-8 at the bases.

- [ ] **Step 1: Failing test** `test_lobby_images_match_template_format` (dimensions, bits per
  pixel and descriptor equal the template's for all three files).
- [ ] **Step 2: Run**; expected: failure.
- [ ] **Step 3: Implement** with Pillow from `tools/art-venv`.
- [ ] **Step 4: Run** tests; view the three images; expected: river, bridges and bases recognisable,
  north at the top as in the game's minimap (`_mm.tga`).
- [ ] **Step 5: Commit.**

### Task 10: Delivery and checkpoint 2

**Files:**
- Create: `workspace/Hedgefire/Data/scenarios/mp/8p_hedgefire_river_crossing.*`
- Create: `design/maps/river-crossing/test-checklist-2.md`
- Modify: `docs/map-making.md` (what this build learned), `docs/river-map-design.md` (status),
  `README.md` (feature line)

- [ ] **Step 1:** Final WorldBuilder save; `check` reports nothing; `inspect-sgb.py` lists 8 owned
  starting positions; `manage.py check` passes.
- [ ] **Step 2:** Copy the map files into the workspace; run `python scripts/manage.py deploy`
  (it must report the files unchanged against the game folder).
- [ ] **Step 3:** Write `test-checklist-2.md`: full 4v4 and 3v3 games with AI, VP and Annihilate;
  lobby slot positions; no visible template leftovers; play feedback.
- [ ] **Step 4:** Update the docs; commit everything.
- [ ] **Step 5: Checkpoint 2**, then report once: what was built, test numbers, every ruling, what
  is open (LAN test deferred).
