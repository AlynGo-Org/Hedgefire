# Stonewall

The Operations mode of Tales of Valor in which one to four players, people or computers, hold a town against waves of
enemies. Hedgefire has a Stonewall of its own on five maps: both armies of a side in one headquarters, 66 units a side,
composed waves with bosses, events and missions, and settings in the lobby. Asked by the owner on 2026-12-25, built on
2026-12-26 in one run ([the plan and its rulings](plans/2026-12-26-stonewall.md)).

## Decisions (owner, 2026-12-26)

- **Maps:** Urban Battle, Dawnville, The Castle War (winter) and Central Island ([the maps](#the-maps)), beside
  Boucamps.
- **Health and damage exactly as in this game's normal matches**, "not more and not less", and nothing
  may change them: no factor by the number of players, on either side, and no bonus.
- **The headquarters stays what it is:** one building that makes everything, groups of units opened by upgrades.
  No base building by engineers. It only grows: more upgrades, more steps of capacity, at least three times
  as many units.
- **The armies are merged.** The US headquarters sells the British units too, without any separation, and the
  Wehrmacht's the Panzer Elite's; the enemy attacks with both armies of his side.
- **An AI teammate** can take a free place in the lobby.
- **Settings in the lobby**, chosen while the game is set up.
- **No munitions or fuel points to capture.** Liked: an income per special building of the town, crates by
  parachute after a boss, a bounty for heavy vehicles and for a wave without losses.
- **All of the agent's ideas:** an enemy who learns, bosses that differ, a choice of reward after a boss, missions
  between waves, event waves, a reconnaissance flight, a role for each player, a relief column at the end.
- The capabilities of the normal game (garrison repair, reinforcement inside, five stars, picked up weapons, ...).
- The Company Commander tree stays closed. Only the four special buildings are headquarters houses; no other
  house can be converted.
- Everything in one delivery, built fast: whole blocks, checks without the game, few runs with many checks each.

## How a match goes

Operations, Host Game, "Operation: Stonewall", then one of five maps ([the maps](#the-maps)). Friends find the game under Operations or in
the usual LAN list and join it there. Free places take people or computers. After the preparation the waves come over the roads;
between two of them there is a pause of 12 or 25 seconds, and a wave that is not beaten when its time runs out is followed by the next one at
once. The town is lost when no player has a headquarters and no special building is left; it is held when the last wave is. When a person's
connection ends, the game waits three minutes for him; then [a computer has his place](#computer-teammates).

**The lobby's settings** (eight rows in the place of the ordinary ones; [game-options.md](game-options.md#the-stonewall-rows)):

| Row | Values (default in bold) | What it does |
| --- | --- | --- |
| Waves | 16, **24**, 30, 40 | how many waves; with 16 a match takes about half an hour, with 40 about an hour and a half |
| Ending | **Victory**, Endless | endless waves go on until the town falls |
| Attacks | **Mixed**, Infantry, Armor, Airborne | the share of each class of enemy ([waves](#the-waves)) |
| Enemies | Few, **Normal**, Many | the wave's budget times 0.7, 1 or 1.4: more squads, never stronger ones |
| Preparation | 1, **2**, 4 minutes | the time before the first wave |
| Base income | Low, **Normal**, High | what every player earns by himself, times 0.6, 1 or 1.5 |
| Extra income | **All**, Buildings, Crates and bounties, None | which of the extra incomes are paid ([economy](#economy)) |
| Events and missions | **On**, Off | event waves and the missions between waves |

**Health and damage are those of a normal match**, on both sides, whatever is chosen and however many play: the maps run on
Hedgefire's own module, the units are the normal game's files, and no script or upgrade of the mode changes health, damage or
accuracy. What the normal game researches does as it does there: the Wehrmacht's veterancy, which comes with the unlocks.

### The headquarters

One building, as in the stock mode: it makes everything, and upgrades open groups of units. Nobody builds a base. Its card has
six pages of eleven units, four lines of five unlocks (Infantry, Support, Vehicles, Armor), twelve steps of capacity (+10 each)
and the rally point. The US headquarters sells British units and the Wehrmacht's the Panzer Elite's, without any separation.
A unit's number in brackets is the unlock that opens it; prices are manpower, or manpower/fuel.

US headquarters:

| Page | Units |
| --- | --- |
| Soldiers | Engineers 105; Riflemen 30; Infantry Section 40; Heavy Machine Gun Team 30 (support 1); Mortar Team 45 (support 1); Sniper 60 (infantry 1); Sappers 65 (infantry 1); Recon Troop 30 (infantry 1); Lieutenant 40 (infantry 2); Repair Engineer Team 60 (vehicles 2); Canadian Infantry 50 (infantry 2) |
| Vehicles | Jeep 50; M1 57mm Anti Tank Gun 150 (vehicles 2); M8 Armored Car 100/10 (vehicles 1); M3 Halftrack 70 (vehicles 2); M10 Tank Destroyer 175/15 (vehicles 4); M18 Hellcat Tank Destroyer 185/15 (vehicles 4); M4 Sherman 200/25 (vehicles 5); Cromwell 200/25 (vehicles 5); M4A3(76)W Sherman 240/30 (armor 1); Sherman Firefly 250/35 (armor 2); M26 Pershing 350/70 (armor 5) |
| Elite Infantry | Rangers 75 (infantry 2); Airborne 80 (infantry 3); Anti-Tank Squad 75 (infantry 2); Assault Squad 60 (infantry 3); Combat Engineers 80 (infantry 3); Commando Sten SMG Squad 90 (infantry 4); Commando Lee Enfield Rifle Squad 90 (infantry 4); Royal Engineer Sappers 90 (infantry 4); Commando Anti-Tank Squad 90 (infantry 5); Ranger Captain 90 (infantry 5); Commando Captain 90 (infantry 5) |
| Support Weapons | 37mm M3 L/57 Anti-Tank Gun 90 (support 1); .30 cal M1919A4 Heavy Machine Gun Team 40 (support 2); .50 cal M2HB Heavy Machine Gun Team 45 (support 2); 81mm M1 Mortar Team 60 (support 2); Commando .303 cal. Vickers HMG Team 45 (support 3); 6 Pounder AT Gun 150 (support 3); 75mm M1A1 L/16 Pack Howitzer 160 (support 3); 4.2-Inch (107mm) Ordnance ML Mortar Team 90 (support 4); 76mm M5 L/50 Anti-Tank Gun 210 (support 4); Elite Mortar Section 120 (support 5); 17 Pounder AT Gun 260 (support 5) |
| Light Vehicles | Armored Jeep with .50 cal. M2 HMG 70 (vehicles 1); Bren Carrier 80 (vehicles 1); Universal Carrier "Wasp" 90 (vehicles 2); M20 Command Car 80 (vehicles 2); M16 Multiple Gun Motor Carriage 120/10 (vehicles 3); M3-T48 Gun Motor Carriage (57mm AT) 130 (vehicles 3); T17E1 Staghound Mk.I Armored Car 130 (vehicles 3); Stuart Light Tank 130 (vehicles 3); Rocket Launcher Jeep 110/5 (vehicles 4); M24 Chaffee Light Tank 160/10 (vehicles 4); M8 "Scott" Howitzer Motor Carriage 160/15 (vehicles 5) |
| Heavy Armor and Artillery | Infantry Tank Mk.IV (A22) Churchill Mk.IV 220/25 (armor 1); M21 Mortar Carrier (81mm M1 Mortar) 150/15 (armor 1); M4A3E8(76)W "Easy Eight" Sherman 270/40 (armor 2); M4(105) Sherman 270/40 (armor 2); M4A3E2 "Jumbo" Sherman 290/50 (armor 3); M36 "Jackson" Tank Destroyer 280/45 (armor 3); Churchill AVRE 260/40 (armor 3); Infantry Tank Churchill MK VII 310/55 (armor 4); Cruiser Tank Comet I (A34) 300/55 (armor 4); Sherman Calliope 320/65 (armor 4); Priest Self-Propelled Artillery 330/70 (armor 5) |

Wehrmacht headquarters:

| Page | Units |
| --- | --- |
| Soldiers | Pioneers 70; Volksgrenadiers 35; Panzer Grenadiers 45; MG42 Heavy Machine Gun 30 (support 1); Gr. 34 8cm Mortar Team 45 (support 1); Sniper 60 (infantry 1); Grenadiers 90 (infantry 1); Volkssturm 25 (infantry 1); Aufklaerer 30 (infantry 1); Officer 50 (infantry 2); Medics 45 (infantry 2) |
| Vehicles | Motorcycle 50; Sdkfz 251 Halftrack 75 (vehicles 1); Sdkfz 234 Armored Car 130 (vehicles 1); Marder III Tank Hunter 170/15 (vehicles 4); Stug IV 200/20 (vehicles 4); Panzer IV Infantry Support Tank 210/20 (vehicles 4); Panzer IV 250/25 (vehicles 5); Ostwind Flakpanzer 220/20 (vehicles 5); Hetzer 220/25 (vehicles 5); Panther 300/55 (armor 3); Tiger 400/80 (armor 4) |
| Elite Infantry | Panzerjaegers 95 (infantry 2); Light Anti-Tank Squad 65 (infantry 2); Stormtroopers 110 (infantry 3); Urban Assault Squad 110 (infantry 3); Assault Pioneers 100 (infantry 3); Tank Buster Heavy Infantry 72 (infantry 4); Assault Grenadier Heavy Infantry 72 (infantry 4); Panzer Grenadiers 90 (infantry 4); Knight's Cross Holders 120 (infantry 5); Hauptsturmfuehrer 100 (infantry 5); Fallschirmjager 100 (infantry 5) |
| Support Weapons | 37mm PaK 36 L/46.5 Anti-Tank Gun 95 (support 1); Pak 38 50mm Anti Tank Gun 150 (support 2); MG42 Heavy Machine Gun 35 (support 2); Grw.36 5cm Mortar Team 40 (support 2); 75mm le.IG 18 L/11.2 Light Infantry Gun 160 (support 3); 150mm Nebelwerfer Rocket Battery 175 (support 3); Sniper 65 (support 3); 120mm s.GrW 42 Heavy Mortar Team 100 (support 4); 75mm PaK 40 L/46 Anti-Tank Gun 220 (support 4); 210mm Nebelwerfer 42 Rocket Launcher 260 (support 5); 88mm Pak 43/41 L/71 320 (support 5) |
| Light Vehicles | Schwimmwagen Type 166 50 (vehicles 1); Scout Car 60 (vehicles 1); Armored Car 100 (vehicles 2); Infantry Halftrack 80 (vehicles 2); Sd.Kfz. 251/17 Half-track (20mm FlaK) 110 (vehicles 2); Mortar Halftrack 120 (vehicles 3); Sd.Kfz. 251/16 Flamethrower Half-track 130 (vehicles 3); Sd.Kfz. 251/9 Half-track (75mm KwK) 140 (vehicles 3); Hotchkiss Light Tank 140/5 (vehicles 3); Sd.Kfz. 234/2 "Puma" Armored Car (50mm Kwk) 180/10 (vehicles 4); Sd.Kfz. 234/4 Armored Car (75mm PaK) 190/15 (vehicles 5) |
| Heavy Armor and Artillery | Pz.Kpfw. IV Ausf. H 270/30 (armor 1); Jagdpanzer IV/70(V) 260/35 (armor 1); Sd.Kfz. 251/1-II "Stuka-zu-Fuss" Half-track 240/35 (armor 1); Sturmpanzer IV "Stupa" 290/45 (armor 2); Opel Maultier with Panzerwerfer 42 250/40 (armor 2); Panzerhaubitze II "Wespe" 270/50 (armor 2); Pz.Kpfw. V Ausf. G Panther 330/60 (armor 3); Jagdpanther 370/75 (armor 4); Sturmtiger 400/90 (armor 4); Jagdpanzer VI Jagdtiger 460/100 (armor 5); Pz.Kpfw. VI Ausf. B "Koenigstiger" 480/110 (armor 5) |

- A step of a line costs 75 to 450 manpower, a step of capacity 100 to 500. With one, two, three and four players there are
  12, 8, 6 and 5 steps, from a cap of 40, 40, 35 and 35; the manor gives 10 more.
- An unlock also brings what the normal game researches elsewhere: grenades, sticky bombs, BARs, the Wehrmacht's veterancy
  one to five (each line its own class) and the researches its units ask for (`research` in the settings).
- A purchase or an order that asks for a base building (the US rifle grenades for the Weapons Support Center) works: every player
  owns that building outside the world.
- **A role**, chosen once and free before the unlocks appear: Engineer (engineers, support weapons and guns 25 % less, a repair
  tool), Gunner (mortars, guns, self-propelled artillery 25 % less, an artillery strike), Armor (vehicles 15 % less, a fuel
  delivery), Medic (infantry and its reinforcement 25 % less, a replacement squad). A role changes prices and gives a button,
  never health.
- What the normal game gives is here too: garrison repair, reinforcement in the houses and beside the headquarters, the smart
  retreat, five stars, weapons picked up, crews at their guns, computer players' orders. The Company Commander trees stay closed, so an
  order or package of a company stays locked, as for a player who chose another company.

### The town

Four special buildings: the bank, the manor, the church and the garage. A squad inside makes one the player's: it is converted at
once and free, sells Riflemen and Rangers (Volksgrenadiers and Grenadiers), reinforces, and can be repaired from inside. Each
pays every player ([economy](#economy)); the church heals and the garage repairs what stands beside it, the manor gives ten more
places. No other house can be converted and no point can be captured: the whole town is the players' and supplied from the start.

### Economy

| Income | Manpower | Munitions | Fuel |
| --- | --- | --- | --- |
| At the start | 300 | 100 | 40 |
| A minute | 60 | 10 | 5 |
| A wave survived | 50 | 40 | 15 |
| An enemy squad destroyed, divided among the players | 30 to 80 | 4 to 18 | 0 to 8 |
| A medium or heavy vehicle on top (bounty) | | 20 | 10 |
| A wave in which a player lost no squad | | 30 | |
| Bank, manor, garage, each 30 seconds, to every player | 8 | 4 | 3 |
| Crates dropped over the town after a boss | what lies in them | | |
| A mission done | 0 to 40 | 30 to 75 | 0 to 30 |

A minute's income is a rate of the engine, so the panel shows it ("+60").

### The waves

A wave is composed, not listed: a budget is spent on squads of both enemy armies. The budget starts at 4, grows by 1.25 a wave
(0.9 after the sixteenth), with the number of players (a computer counts 0.6, one whose headquarters has fallen no more) to the power 0.92 and with the
lobby's Enemies row. Each squad has a cost
(Volksgrenadiers 1, Panther 7, Jagdtiger 12), a first and a last wave, a class and a part in the fight. The style sets the share of the classes.
**The enemy learns:** many vehicles on the players' side bring more anti-tank squads, many soldiers more machine guns and
artillery, many guns and garrisons more engineers and mortars. He comes over one to four roads, later over the one that is watched least.

- **A boss every fourth wave**, and in the last: the Assault Battalion (elite infantry behind smoke), the Tank Ace (one ace tank that calls an escort
  when it is half beaten), the Rocket Battery (shells the town until its launchers fall), the Spearhead (tanks that drive past everything to one
  building), the Sappers (charges on the buildings) and the Command Tank (calls squads as long as it stands).
- **An event** in about half of the other waves from the third on: a night attack, paratroopers, saboteurs, a rocket strike, a rush of light
  vehicles, or attacks from every road.
- **A mission** after waves 2, 6, 10 and so on: free an encircled squad, bring a supply truck in, or destroy a position that shells the town.
- **After a boss** crates fall over the town and every player chooses one of three rewards: a squad, a battery that shells the next three
  waves' assembly areas, or repaired buildings.
- **The reconnaissance flight** (a button, 40 munitions) tells what the next wave brings and shows its roads.
- **The last wave** is held until a relief column drives in, 200 seconds after it begins or as soon as it is beaten.

### Computer teammates

A computer in a free place of the lobby plays on the players' side. The game's own AI leads his squads and gives Hedgefire's orders (ambush,
firing positions, ...); the mode buys for him from the same lists, at the same prices, from his own income, opens his lines by his role, puts squads into free
special buildings, uses his role's tool and brings back those who leave the town. The enemy's numbers count him as 0.6 of a person
(`budget.computer` in `config/stonewall-waves.json`), so that he is a help and no burden.

**A person whose connection ends** becomes such a teammate (`SW.WatchPeople`), with the squads, the role, the unlocks and the resources he has.

## Files

| File | Holds |
| --- | --- |
| `config/stonewall.json` | what the headquarters sell, unlocks, prices, capacity, roles |
| `config/stonewall-waves.json` | the enemy: squads, costs, bosses, styles, the defenders' gifts |
| `config/stonewall-texts.json` | every text, the buttons, the special buildings |
| `config/stonewall-maps.json` | the maps: town, headquarters' places, buildings, roads |
| `config/game-options.json` (`stonewall`) | the lobby's eight rows |
| `scripts/build-stonewall.js` | writes the two headquarters, 132 units, the unlocks, roles and buttons, 24 researches' copies for those units, the special buildings, strings, icons, the scripts' tables (`hedgefire_stonewall_data.scar`) and the Operations module's AI files |
| `scripts/build-stonewall-maps.py` | writes the maps from their sources, their scripts, settings, lobby pictures and weather |
| `Data/scar/hedgefire_stonewall.scar` and `_waves`, `_enemy`, `_town`, `_ally` | the mode, by hand: set-up and economy; waves, bosses, events; what an enemy squad does; buildings, rewards, missions; teammates |

After a build that changes a squad the headquarters sell, `build-stonewall.js --write` copies it again; it runs before the builds that
list the mod's squads (crew flight, smart retreat, game options). `--check` of both builds fails when something is out of date.

**A new map:** put its files under `downloads/stonewall-maps/source/<id>/`, add an entry to `config/stonewall-maps.json` (places are metres on
the map's own grid, x east and z north) and its two texts, then run both builds. The build refuses a map with a house the game never
finished, and `--check` drives a car and a tank over the map's own path record (`reach`): every road to its end, out of every headquarters, to every
special building. Then, in the game, `stonewall_seats` for the places and the roads; where units still stop short, `probe_stonewall_ground` puts a man on
every place of a grid and tells which ground the game itself keeps closed.

## Tests

- **Without the game:** `python scripts/test-stonewall.py` plays twelve whole matches of the scripts against a stand-in of the engine
  (`tests/headless/stonewall/`): both sides, one to four players, every style, up to 46 waves, in one to two minutes. A call with
  a wrong argument fails it, as it would end the game.
- **In the game** (`scripts/run-runtime-test.py`, which fills an Operations map's places as its lobby does and passes the description):
  `stonewall_panel` (income, pages, prices), `stonewall_units` (every unit sold, with the soldiers and hit points of the normal game's), `stonewall_events`
  (every event, boss, reward, mission, the finale), `stonewall_normal_game`
  (repair from inside, reinforcement, retreat, crates), `stonewall_seats` (every headquarters' place and every road of a map),
  `stonewall_match` (a whole match with teammates), `stonewall_end` (the match's real end, won or lost, which the other cases keep away).
- **Between two copies of the game** ([runtime-testing.md](runtime-testing.md#the-lan-match)): `--lan plain --stonewall` (everything the mode has) and
  `--stonewall leave` (the guest's game is closed in the middle of the match).

### Runs of 2026-12-26

| What | Case | Runs |
| --- | --- | --- |
| The income of a minute, the six pages, a price of each, a role's discount, the retreat's one point, no upkeep | `stonewall_panel` | US `T022258Z`, Wehrmacht `T061704Z`, `T062949Z` |
| All 66 units of a side made, with the soldiers and hit points of the normal game and every step bought | `stonewall_units` | US `T061503Z`, Wehrmacht `T061234Z` |
| Every headquarters' place gives its units, and they reach the middle; every road is driven to its end | `stonewall_seats` | Boucamps `T044152Z`, `T034515Z`; Urban Battle `T043604Z`, `T043859Z`; Dawnville `T044801Z`, `T030652Z`; Castle War `T044504Z`, `T033646Z`; Central Island `T045128Z`, `T031558Z` |
| Events and missions, one by one | `stonewall_events` | `T024504Z`, `T024352Z` |
| Repair from inside, reinforcement, the retreat, crates | `stonewall_normal_game` | `T034917Z` |
| **Two machines and a computer**: the lobby, every event, boss, reward and mission and the finale, in step, at 7.9 of 8 frames a second | `--lan plain --stonewall` | `T054423Z`, on the final scripts `T090826Z` |
| **A person's game is closed** in the middle of the match: a computer has his place, his role stays, the mode buys for him, the enemy counts him as a computer | `--lan plain --stonewall leave` | `T081007Z`, red before it `T073930Z` |
| The match's real end, held and fallen | `stonewall_end` | `T084805Z`, `T084957Z` |
| Matches with computers | `stonewall_match` | Central Island `T064707Z`, five waves, recorded and played back without a sync error, every number the same (`T065512Z`); The Castle War `T060351Z`, five waves; Urban Battle `T071036Z`, four computers, fifteen waves in 36 minutes of the game without an error, closed by the run's time limit before the sixteenth |
| The lobby by clicks: five maps with their pictures, eight rows, a computer in the fourth place | front end | by hand, 08:24 |
| A friend finds and joins the game under Operations and in the usual LAN list | two copies | `T054423Z`, `T084352Z` |

**Not covered:** a match of several people on several PCs, and the balance as people feel it. Two computers alone lost to the waves meant for two people
(`20261226T035755Z`), which is why a computer counts as 0.6 since. Four computers without any person held Urban Battle well until the eighth wave and lost ground
from the ninth on, three special buildings by the thirteenth (`T071036Z`; the headquarters cannot fall in that case): they help people, they do not replace them.

## Learned from the engine

- **A research can name the squads it is for** (a filter's `squad_type`): the Wehrmacht's veterancy, the BAR, the Rangers' rockets, the Panzer Elite's
  sergeants and repairs. It passes over the mode's copies of those squads, so each of the 24 has a copy for them, completed right after it. Without
  them a Volksgrenadier squad with every step bought had 300 hit points, the normal game's 360 (`stonewall_units`, `20261226T060131Z`).
- **A headquarters' units come out on its left**, on both sides' models: `SW.PutHeadquarters` turns the building a quarter to the right of the point its
  door shall face. A door that opens on a wall is paid for and never gives the unit.
- **A house without its physics file closes the map.** The game's archives hold a few houses that were never finished (`plaster01_1x2_wdg_01`: a model without
  `.rpb` and `.rgo`). The engine gives such a one a box of 200 metres, in which nobody can stand or be made, while the map's own path record knows nothing of
  it. One of them closed half of Urban Battle (run `20261226T042926Z`: 197 of 576 places closed, none once the house was gone, `T043341Z`).
- **The path record** of a map file (`SMEG/WRLD/WLDI/PFDR/PRMP`) has four layers of a byte a square metre, the room for movement (0, 1, 3, 5, 7): the second for
  those who crush nothing (infantry, cars), the fourth for heavy tanks. Things the script takes away open their ground at once.
- A map in Hedgefire's own data whose `.options` says `operation_map_type = stonewall` joins the lobby's list and runs on Hedgefire itself, unless the
  Operations archive holds a map of the same name: then the engine mounts the Operations module, with its older balance of the whole game (run
  `20261226T030202Z`). So Boucamps has a file name of its own (`stonewall_boucamps_town`), and the stock one is taken off the list by an `.info`
  laid over it with the kind of a campaign map and an `.options` without the kind of operation. The second is needed: a new game of the lobby begins with the
  first map whose `.options` names its kind of operation, whatever the list shows. With the stock map still among them the list showed Hedgefire's
  Boucamps, the game was the stock one, it could not be started without choosing a map, and a guest was refused ("Incompatible map",
  "different mod version"; LAN match `20261226T052914Z`, right since `T053702Z`).
- The lobby's picture of an Operations map is `<map>_map_slots.tga`; without it a photograph shows.
- Nothing may be taken out of a map's file: its territory, pathfinding and walls name entities by number ("Invalid entity ID in LoadEntity").
  The script clears the ground when the match begins.
- A string id in Lua is a 32-bit float: an odd id above 2^24 becomes its even neighbour, so every text of the scripts has an even id.
- A resource rate is paid eight times a second: the army's own plus what `MUT_Addition` adds, times the factors, so a factor of 0 takes the addition too.
- A despawned building still answers `required_structure`.
- `Rule_AddPlayerEvent` refuses `GE_SquadKilled`, `World_GetRand` takes whole numbers only, and no function takes a player's ability back: its
  availability hides it. An engine call with a wrong argument ends the match even inside `pcall`.
- **A person whose connection has ended** stays a person for the scripts of an Operations game, and his army stands still. The engine makes a computer for
  him on one of the machines that are left ("station takeover" in the warnings log), as for every computer his machine had led. In an ordinary match that
  computer starts by itself a second later (`20261226T085550Z`); in an Operations game it stays switched off: `Player_IsHuman` still says yes and
  `AI_IsEnabled` no (`T075916Z`, nothing for 25 seconds). After `AI_Enable(player, true)` it tells all machines in one frame ("set to AI Type: Remote Human
  Takeover"), and `Player_IsHuman` says no. No event tells a script of it: `Rule_AddPlayerEvent` takes only eight kinds, and `GE_PlayerDropped` is none of them.
- Only squads with `squad_paradrop_ext` and soldiers with `paradrop_ext` can be dropped (`Util_Paradrop`).
- Computer players' orders and the smart retreat run only in games with a win condition; the mode switches them on for itself.

## The Operations module

Hedgefire's AI scripts do not load inside the stock Operations module (`HedgefireOps.module`), which paused every one of its maps at the first
moment (a black screen, runs `20261225T105459Z` and `T105043Z`). The module now has a data folder of its own, `Hedgefire\Ops\Data`, with the three stock AI
files that Hedgefire replaces. Panzerkrieg and Assault run in that module, and both start again (sessions of the front end, 2026-12-26: Panzerkrieg to its
choice of a tank, Assault to its bunker); neither was played further.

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
