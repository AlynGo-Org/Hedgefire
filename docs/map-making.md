# Multiplayer map making

Status (2026-11-08): the WorldBuilder pipeline works end to end. A map saved by
WorldBuilder into Hedgefire was played in Skirmish by the user with no problems.
LAN and Campaign were not tested. No original map of our own has been built yet.

Map rules (vanilla base, no scripts except the generated `_id.scar`) are in
[`../../AGENTS.md`](../../AGENTS.md).

## One-time setup on this PC

1. **Microsoft Visual C++ 2005 SP1 redistributable (x86).** WorldBuilder needs
   `Microsoft.VC80.MFC 8.0.50727.762`; without it Windows reports a side-by-side
   configuration error. Installed on 2026-11-08 from the Microsoft Download Center
   (package ID 26347, signature checked).
2. **Editor attribute folder `CoH\DataPreview\Attrib\`.** Every module points
   `[preview:common]` at `CoH\DataPreview`, which no install ships. WorldBuilder
   started with `-attrpreview` reads blueprints from there and crashes with
   "No races found" when it is missing. It was filled with the 5,268 vanilla RGD
   files from `local/reference/vanilla/Data/attrib/`. It is tool-only (134 MB); deleting it
   only stops `-attrpreview` from working. Do not put Hedgefire overrides there.

Start WorldBuilder from the game root: `WorldBuilder.exe -attrpreview`.

## Map files

| File | Made by | Purpose |
| --- | --- | --- |
| `<map>.sgb` | WorldBuilder | Terrain, entities, ownership, pathfinding (Relic Chunky v3) |
| `<map>.info` | WorldBuilder | Lua header: name, description, players, size, `modname` |
| `<map>.options` | copied | Atmosphere presets |
| `<map>_ID.scar` | WorldBuilder | Marker declarations; allowed, never edited |
| `<map>_mm.tga`, `<map>_tml.tga` | WorldBuilder | Minimap and tactical-map layers |
| `<map>_map.tga`, `_map_base.tga`, `_map_slots.tga`, `_ss.tga`, `_tty.tga` | copied or drawn | Lobby and preview images |
| `<map>.tga` | optional | Loading image; without it the mod's branded default is used |

Maps live in `Hedgefire\Data\scenarios\mp\`. Saving there makes WorldBuilder record
`modname = "Hedgefire"`. Stock maps are in `WW2\Archives\WW2Data.sga` under
`scenarios/mp/`; `scripts/sga.py` is the SGA reader.

## Workflow that works

1. Copy a stock vanilla map's `.sgb`, `.info` and `.options` into
   `Hedgefire\Data\scenarios\mp\` under the new map name.
2. Open it in WorldBuilder (`-attrpreview`). Starting positions keep their owners.
3. Edit: import a height map, place or delete entities, set Scenario Properties.
4. Save. WorldBuilder validates the map, regenerates pathfinding and writes the
   `.info`, `_ID.scar`, `_mm` and `_tml` files.
5. Copy the stock lobby images under the new name, then check the result with
   `python scripts/inspect-sgb.py <map>.sgb`.
6. Test in a fresh Skirmish through `Start-Mod.cmd`.

A brand-new blank map ("New Multiplayer Map") did not work: placed
`starting_position` objects became visual-only objects with no owner, so the
validator refused to save ("2 or more starting positions owned by different
players"). The cause was not found. Use the stock-map template instead.

## Facts and limits

- **Height map import:** 32-bit TGA, one pixel per metre plus one (257 x 257 for a
  256 m map), grey 0-255 mapped between the dialog's Min and Max height. 256 grey
  levels only. Verified: an import reported the expected 19.2 m maximum.
  Export Height Map writes an all-black image on this build; do not rely on it.
- **Entities:** in a `.sgb`, `SMEG/ENTL/ENTY/DATAENTI` is 56 bytes per entity
  (ID, blueprint index into `DATAEBPT`, 3 x 3 rotation, position). Ownership is a
  per-player list of entity IDs in `SMEG/PLLS/PLYR/DATAEGRP`. A real entity shows
  `ebps\...`, Owner and ID in Selection Information; a visual-only object shows only
  an `art\...` path.
- **Scenario Properties:** the description is capped at 32 characters.
- **Saving a .sgb that does not exist yet** fails with "File is ReadOnly"; create
  an empty file first. The template workflow avoids this.

Stock layouts, for reference (medians over the 52 stock multiplayer maps):

| Players | Smallest to largest by area (m) | Plain points | Munitions | Fuel | Victory points | Entities |
| --- | --- | --- | --- | --- | --- | --- |
| 2 | 192 x 320 to 384 x 448 | 5 | 7 | 6 | 3 | ~1,240 |
| 4 | 288 x 288 to 384 x 448 | 6 | 9 | 6 | 3 | ~2,070 |
| 6 | 320 x 320 to 480 x 480 | 8.5 | 9 | 6 | 3 | ~2,340 |
| 8 | 352 x 320 to 512 x 512 | 10 | 9 | 6 | 3 | ~2,470 |

Plain points are `ebps\gameplay\no_resource_point` and `manpower_resource_point*`.

## Driving WorldBuilder without physical input

`scripts/worldbuilder.ps1` holds the helpers (dot-source it). It posts menu
commands (`$WbCommand`), clicks dialog buttons, sets edit and combo values, finds
tree items, zooms the camera and captures the screen. Placing an object is a
posted right-click on the viewport; selecting is a posted left-click. The 3D view
only appears in a screen capture, so WorldBuilder must be visible on screen.
The helpers were ported from the tested 2026-11-08 session code; the ported file
itself has only been load-tested.

Not yet tried: terrain texture painting, splats, territory painting, decoration.

## Maps by others

The importer reads the 86 scenarios listed in [maps.json](../config/maps.json) from Blitzkrieg.
Use `python scripts/import-maps.py --check` to verify the archives. Rebuilding with `--write` needs
the four source folders in that file. A fresh checkout can use `python scripts/content.py fetch`
once the corresponding content pack is available.

The art and prop for the MG42 mount on Lyon and the smoke object come from the supplied Blitzkrieg archives.
The map copies also refer to scenery missing from both supplied installations. The `scenery` table lists
each replacement. The importer changes only whole length-prefixed names in the matching scenario tables.
It leaves heights, positions, paths, starting places, resource points and game scripts alone.

- Dubna and Kiev use grass and temperate trees, bushes and reeds. The original winter art was unavailable.
- Dubna, Prokhorovka and Voronezh use stock wrecks and props where Soviet scenery was missing.
- Drekplaats, Anapa and Tali-Ihantala use the available windmill, flagpole and civilian vehicles.

On a stock installation check the starting picture, terrain warnings in the art log and empty entity
definitions in the design log. A valid model can still show a yellow box if its object definition is missing.
The original winter assets and wrecks would be needed for a closer visual match.
