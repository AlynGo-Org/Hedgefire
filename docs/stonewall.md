# Stonewall

The Operations mode of Tales of Valor in which one to four players hold a town against waves of
enemies. The owner wants it improved: more waves and more kinds of them, varied incomes, four new
maps, and the health of soldiers and vehicles as in a normal game.

Status (2026-12-26): **researched, design open.** Nothing is built. The owner has decided what is
listed below and asked to bring more ideas of their own before the design is closed; the agent's ideas
are put to them as a list. Next: their ideas, then the design here, then a plan.

## Decisions (owner, 2026-12-26)

- **Maps:** Urban Battle, Dawnville, The Castle War (winter) and Central Island ([the maps](#the-maps)).
- **Health and damage exactly as in this game's normal matches**, "not more and not less", and nothing
  may change them. So no factor by the number of players, on either side, and no bonus.
- **Settings in the lobby.** How many waves, how the game ends and which incomes there are is chosen
  while the game is set up, as the style of that game.
- **No munitions or fuel points to capture** in this mode. The other incomes proposed were liked: one
  income per special building of the town, crates by parachute after a boss, a bounty for heavy vehicles
  and for a wave without losses.
- Beside these, still to be settled: the owner's further ideas and the agent's.

## What the stock mode is

One map, `Data\scenarios\mp\ops\stonewall\stonewall_boucamps` in `CoH\OPS\Archives\OPSData.sga`, with its
script of 7,739 lines, and 7,468 attribute files of its own in `OPSAttribArchive.sga`. Only the US and
the Wehrmacht are handled, as players and as the enemy.

| Part | Stock value |
| --- | --- |
| Preparation | 90 s |
| Waves | 16, a boss in 4, 7 (paratroopers for the US enemy), 10, 13 and 16; every other wave has one to five compositions, one drawn at random; as many groups as players |
| Ways in | six, drawn at random from the second wave on |
| Enemy units | 17 kinds and 18 roles (the scripted behaviours: flanker, sniper, mortar, escort, ...) |
| Income | manpower at 30 % (57 a minute alone), less per player with more players; no munitions or fuel |
| A kill | alone 30 manpower and 4 munitions for infantry, 46 and 12 for a vehicle; divided among the players |
| A wave survived | 50 manpower divided among the players, 50 munitions, and 50 fuel for the US |
| Town buildings | church (heals), garage (repairs), bank (+30 manpower while garrisoned), manor (population) |
| Abilities won | at waves 5, 8, 11 and 14 |

The number of waves is not fixed anywhere: the script counts its table `t_CreepWaveInfo` and the text
is "Wave 1/16" built from that count.

### Why soldiers die faster there

The hit points are those of the normal game for every unit but three (57 mm gun 300 instead of 390,
Puma 350 instead of 310, Grenadier 100 instead of 80). What differs:

- **A penalty for playing together**, read in the script (lines 1025 to 1192), not measured: the
  players' units get a received accuracy **and** a received damage factor, so both multiply, while the
  enemy takes less damage.

  | Players | US infantry | US vehicles | Wehrmacht infantry | Wehrmacht vehicles | Enemy of the US / of the Wehrmacht takes |
  | --- | --- | --- | --- | --- | --- |
  | 1 | 1 | 1 | 1 | 1 | 100 % / 100 % |
  | 2 | up to 1.44 | 1.21 | 1.96 | 1.44 | 90 % / 85 % |
  | 3 | 1.69 | 1.32 | 2.10 | 1.50 | 80 % / 72 % |
  | 4 | 1.82 | 1.38 | 2.25 | 1.56 | 73 % / 65 % |

- **Smaller squads:** five riflemen instead of six; the machine gun team has 465 hit points in all
  instead of 555, the mortar team 265 instead of 465, the 57 mm team 510 instead of 600.
- **Weak buildings:** the bank and the manor have 150 hit points, a plain house of the same model 500
  (church and garage 650).

## Hedgefire and the Operations module

- **Stonewall does not start under Hedgefire today:** the game loads and stays black. Reproduced
  (runs `20261225T105459Z` and `T105043Z`), and the same start on the stock module works
  (`T105905Z`). Hedgefire's AI scripts do not load inside the Operations module (`Error loading script file
  'DATA:AI/default.ai'`, once per AI), and in dev mode that pauses the simulation at frame 0. With the
  three stock AI files that Hedgefire replaces laid into the module's own data folder the game starts and
  its waves come (`T112330Z`, `T113853Z`). Why the scripts fail there is not read yet. Panzerkrieg
  and Assault run in the same module and are not tested.
- `HedgefireOps.module` is a child of Hedgefire: the game mounts it for a scenario it holds
  ("Using Mod 'HedgefireOps'"). Its data folder is `CoH\Ops\Data`, so a file under
  `My Games\Company of Heroes\CoH\Ops\Data\` is laid over it, which the trials used.
- 857 of Hedgefire's 3,791 attribute files have a copy of the same path in the Operations archive, which
  wins there: the Operations archive is an older balance of the whole game (3,421 of its files differ
  from the base game's), not only extra units. So "as in a normal match" needs those files to be ours.
- The lobby: Operations, Host Game, "Operation: Stonewall", then a list of maps. A map joins the list by
  its `.options` file (`operation_map_type = stonewall`). The option rows are hidden in this
  lobby: the executable shows them by the map's match category
  ([game-options.md](game-options.md#what-exists), function 0x836AB0), and the panel under the map
  is empty there, so rows of its own fit. Not built or tried yet.
- An Operations map waits on its description screen until a key is pressed
  (`show_description_on_load`), and the scripted front end must fill the slots as a lobby does: one
  player and one AI enemy, the rest empty. Allied AIs make the script take one of them for the enemy.

## The maps

From about 45 maps of the GameReplays forum "CoH Worldbuilder Custom Maps" (its attachments download
without a login) and the four in the owner's `britainops.zip`. That mod's page promises Stonewall maps, but
the file holds none: four ordinary maps and 15 attribute files that put a few existing units into
production menus.

| Map | Size (m) | Source, and who opened its topic | Why |
| --- | --- | --- | --- |
| Urban Battle | 384 x 384 | topic 297425, dogger321 (`Urbanfight.zip`) | a dense town with a square, roads in from every side |
| Dawnville | 288 x 288 | topic 602096, chief (`Dawnville.rar`) | a village with a ruined church, four roads |
| The Castle War, winter | 704 x 384 | topic 418219, Wolves-69 (`Castle_Wars.zip`) | two walled castles in the snow, a moat, six bridges |
| Central Island | 544 x 544 | `britainops.zip` (salvadorc17); author unknown | an island village with four bridges |

None of the four places an entity the base game lacks. The files are kept with their hashes in
`downloads/stonewall-maps/` (not tracked). They are other people's work: before a public release each
needs its author's permission or at least their name. On the two maps with bridges a destroyed bridge would
cut a way in, so bridges must not fall.

**An ordinary map becomes a Stonewall map without WorldBuilder** (trial of 2026-12-25, Urban Battle,
runs `20261225T113552Z` and `T114413Z`): listed in the lobby beside Boucamps, loaded by Hedgefire,
the headquarters and the four buildings placed, and the stock script's first wave entering by a road. The
records, all in `SCEN/GEWD`, written with `scripts/relic_chunky.py`:

| Record | Holds |
| --- | --- |
| `SMEG/EBPT` | the blueprint names; a building becomes a special one by pointing at `coho_invasion_...` |
| `SMEG/ENTL/ENTY` and `SMEG/EALS/EART` | an entity's record and its second record, both by id |
| `SMEG/PLLS/PLYR/EGRP` | what each of the eight players owns: one `starting_position_sp` (no headquarters appears) and one `map_entry_point` |
| `SMKR`: `SMKI`, `SMKF/SMKD` | the count and the script markers: id, name, kind, position, 0, 255, 255, 1, 0, width, height, rotation, 0 |
| `WAYS`: `DATA`, `SIMP/DATA` | the count and the named paths: name, count, x and z of each point |
| `GMGR/EGMP`: `EMSZ`, `ESGP` | the count and the entity groups: id and name, count and entity ids |

The trial's tools are in `backups/2026-12-26-stonewall-spike/` (not tracked).

## Read more

- Map files and WorldBuilder: [map-making.md](map-making.md).
- The lobby's option rows and the engine's option table: [game-options.md](game-options.md).
- The in-game harness: [runtime-testing.md](runtime-testing.md).
