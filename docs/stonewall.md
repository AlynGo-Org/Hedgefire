# Stonewall

The Operations mode of Tales of Valor in which one to four players, people or computers, hold a town against waves of
enemies. Hedgefire has a Stonewall of its own on five maps: both armies of a side in one headquarters, 66 units a side,
composed waves with bosses, events and missions, units that grow to level 99, and settings in the lobby. Asked by the owner on
2026-12-25, built on 2026-12-26 in one run, and changed the same day after the
owner's first match (backlog TASK-1).

## Decisions (owner, 2026-12-26)

- **Maps:** Urban Battle, Dawnville, The Castle War (winter) and Central Island ([the maps](#the-maps)), beside
  Boucamps.
- **Health and damage exactly as in this game's normal matches**, "not more and not less", and nothing
  may change them: no factor by the number of players, on either side, and no bonus. The one exception, decided later that day: what a
  unit earns by [its levels](#the-levels).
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

After the first match, the same day:

- **The headquarters' first page sells no unit**, upgrades only; units are bought in submenus with pages to turn. More upgrades there, with ideas
  from the skirmish game.
- **Pictures that say what a button does**, made with Codex for both sides: a submenu, an upgrade and a unit look different.
- **Every unit grows by its own experience, as Assault's heroes do**, but slower and to level 99: by the worth of what it destroys, lost with it; the stars'
  gifts become milestones of the levels; points are spent by hand, by computers for themselves.
- **Computer teammates defend with a plan.** They kept their men in the middle of the town.
- The enemy never shells his own men, the lobby shows both armies of a side, and computers keep their level when the sides change.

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
| Attacks | **Mixed**, Infantry, Armor, Airborne | Infantry allows only foot soldiers and crewed weapons. Other styles adjust class shares ([waves](#the-waves)). |
| Enemies | Few, **Normal**, Many | the wave's budget times 0.7, 1 or 1.4: more squads, never stronger ones |
| Preparation | 1, **2**, 4 minutes | the time before the first wave |
| Base income | Low, **Normal**, High | what every player earns by himself, times 0.6, 1 or 1.5 |
| Extra income | **All**, Buildings, Crates and bounties, None | which of the extra incomes are paid ([economy](#economy)) |
| Events and missions | **On**, Off | event waves and the missions between waves |

**Health and damage are those of a normal match**, on both sides, whatever is chosen and however many play: the maps run on
Hedgefire's own module, the units are the normal game's files, and no script or upgrade of the mode changes health, damage or
accuracy. What the normal game researches does as it does there: the Wehrmacht's veterancy, which comes with the unlocks.

### The headquarters

One building, as in the stock mode: it makes everything, and upgrades open groups of units. Nobody builds a base. The US headquarters sells
British units and the Wehrmacht's the Panzer Elite's, without any separation. Its card has two levels:

- **The first page sells upgrades only.** Cells 1 and 2 open the two menus of units, cells 3 to 11 are nine upgrades with steps, 12 the rally point.
- **Two menus of units, four pages each**, nine units a page. Cell 9 leads back, 11 to the page before, 12 to the page after. The engine has eleven unit
  pages a building; pages 9 and 10 are the two menus' own buttons, because the engine draws a page's button with that page's picture and words
  (`scripts/build-command-card.py`).

| Upgrade | Steps | A step |
| --- | --- | --- |
| Capacity | 12, 8, 6 or 5 with one to four players, 100 to 500 | 10 more places, from a cap of 40, 40, 35 and 35; the manor gives 10 more |
| Supply Line | 5, 100 to 400 | 12 manpower, 4 munitions and 2 fuel more a minute, times the lobby's Base income |
| Infantry Training, Weapons Depot, Motor Pool, Armor Command | 5 each, 75 to 450 | opens the units with its number |
| Arsenal | US 10, Wehrmacht 9, 60 to 175 | one research of the skirmish game's armories: grenades, sticky bombs, the BAR, smoke, rockets, 76 mm guns, ... (`arsenal` in the settings) |
| Drill School | 5, 100 to 450 | units bought from now on begin three [levels](#the-levels) higher |
| Field Services | 3, 100 to 225 | medics beside the headquarters, then mechanics, then both reach twice as far |

- **Pictures** (`scripts/export-stonewall-icons.py`, masters in `design/hedgefire/stonewall/`): a button that opens a page is a steel plate like the stock Back
  button, with an arrow to the right or the page's number and dots; an upgrade is a painted object with the stock blue badge and the number of the step it
  buys; a role is a round badge; a unit has its portrait.
  The engine also uses the marked button's name to find the unit symbol and, for infantry, its portrait.
  The exporter supplies both lookups for the Grw. 36 mortar and Panzer Elite MG42 crews. In `stonewall_display` on
  The Castle War the mortar showed a magenta tile (`20261230T134406Z`). The two selected three-man teams each showed
  the matching crew portrait on a clean installation with only Hedgefire (`T142829Z`, pictures 02 and 03).
- F1 and the headquarters tab select the real HQ. The armory and heavy motor pool tabs stay visible and disabled, including F3 and F5.
  The Operations HQ no longer also counts as a heavy motor pool. The nine squad orders listed in `config/stonewall.json` accept
  their normal support building or the matching Stonewall HQ, so there is no off-map armory for the taskbar to select.
  The selectors were active in `20261230T134406Z` and disabled for both armies in `T140259Z` and `T141011Z`.
  The latter also bought rifle grenades without a Weapons Support Center. The ordinary base control (`T135202Z`) selected both buildings.
- **A role**, chosen once and free before the upgrades appear: Engineer (engineers, support weapons and guns 25 % less, a repair
  tool), Gunner (mortars, guns, self-propelled artillery 25 % less, an artillery strike), Armor (vehicles 15 % less, a fuel
  delivery), Medic (infantry and its reinforcement 25 % less, a replacement squad). A role changes prices and gives a button,
  never health.
- The Wehrmacht's veterancy, which a normal match sells at the Kampfkraft Center, is not sold: the levels give what its ranks give.
- What the normal game gives is here too: garrison repair, reinforcement in the houses and beside the headquarters, the smart
  retreat, weapons picked up, crews at their guns, computer players' orders. The Company Commander trees stay closed, so an
  order or package of a company stays locked, as for a player who chose another company.

A unit's number in brackets is the unlock that opens it (infantry is Infantry Training, support the Weapons Depot, vehicles the Motor Pool, armor the
Armor Command); prices are manpower, or manpower/fuel. What a unit costs lies on its men and vehicles, by a modifier for this mode's players alone; an entity
without a cost of its own cannot carry any (the 60 mm mortar, the machine guns: until 2026-12-26 those teams were sold for a half or a third of their price).

US headquarters:

| Menu, page | Units |
| --- | --- |
| Infantry and Weapons, 1: Soldiers | Engineers 105; Riflemen 30; Infantry Section 40; Sappers 65 (infantry 1); Recon Troop 30 (infantry 1); Sniper 60 (infantry 1); Lieutenant 40 (infantry 2); Canadian Infantry 50 (infantry 2); Repair Engineer Team 60 (vehicles 2) |
| Infantry and Weapons, 2: Elite Infantry | Rangers 75 (infantry 2); Anti-Tank Squad 75 (infantry 2); Airborne 80 (infantry 3); Assault Squad 60 (infantry 3); Combat Engineers 80 (infantry 3); Commando Sten SMG Squad 90 (infantry 4); Commando Lee Enfield Rifle Squad 90 (infantry 4); Royal Engineer Sappers 90 (infantry 4); Commando Anti-Tank Squad 90 (infantry 5) |
| Infantry and Weapons, 3: Machine Guns and Mortars | Heavy Machine Gun Team 30 (support 1); Mortar Team 45 (support 1); .30 cal M1919A4 Heavy Machine Gun Team 40 (support 2); .50 cal M2HB Heavy Machine Gun Team 45 (support 2); 81mm M1 Mortar Team 60 (support 2); Commando .303 cal. Vickers HMG Team 45 (support 3); 4.2-Inch (107mm) Ordnance ML Mortar Team 90 (support 4); Elite Mortar Section 120 (support 5) |
| Infantry and Weapons, 4: Guns and Commanders | 37mm M3 L/57 Anti-Tank Gun 90 (support 1); M1 57mm Anti Tank Gun 150 (support 2); 6 Pounder AT Gun 150 (support 3); 75mm M1A1 L/16 Pack Howitzer 160 (support 3); 76mm M5 L/50 Anti-Tank Gun 210 (support 4); 17 Pounder AT Gun 260 (support 5); Ranger Captain 90 (infantry 5); Commando Captain 90 (infantry 5) |
| Vehicles, 1: Cars, Carriers and Half-tracks | Jeep 50; Armored Jeep with .50 cal. M2 HMG 70 (vehicles 1); Bren Carrier 80 (vehicles 1); M8 Armored Car 100/10 (vehicles 1); M20 Command Car 80 (vehicles 2); M3 Halftrack 70 (vehicles 2); Universal Carrier "Wasp" 90 (vehicles 2); M16 Multiple Gun Motor Carriage 120/10 (vehicles 3); T17E1 Staghound Mk.I Armored Car 130 (vehicles 3) |
| Vehicles, 2: Light Tanks and Tank Destroyers | M3-T48 Gun Motor Carriage (57mm AT) 130 (vehicles 3); Stuart Light Tank 130 (vehicles 3); M24 Chaffee Light Tank 160/10 (vehicles 4); Rocket Launcher Jeep 110/5 (vehicles 4); M10 Tank Destroyer 175/15 (vehicles 4); M18 Hellcat Tank Destroyer 185/15 (vehicles 4); M8 "Scott" Howitzer Motor Carriage 160/15 (vehicles 5); M21 Mortar Carrier (81mm M1 Mortar) 150/15 (armor 1); M36 "Jackson" Tank Destroyer 280/45 (armor 3) |
| Vehicles, 3: Battle Tanks | M4 Sherman 200/25 (vehicles 5); Cromwell 200/25 (vehicles 5); M4A3(76)W Sherman 240/30 (armor 1); Infantry Tank Mk.IV (A22) Churchill Mk.IV 220/25 (armor 1); Sherman Firefly 250/35 (armor 2); M4A3E8(76)W "Easy Eight" Sherman 270/40 (armor 2); M4A3E2 "Jumbo" Sherman 290/50 (armor 3); Cruiser Tank Comet I (A34) 300/55 (armor 4); Infantry Tank Churchill MK VII 310/55 (armor 4) |
| Vehicles, 4: Heavy Armor and Artillery | M4(105) Sherman 270/40 (armor 2); Churchill AVRE 260/40 (armor 3); Sherman Calliope 320/65 (armor 4); M26 Pershing 350/70 (armor 5); Priest Self-Propelled Artillery 330/70 (armor 5) |

Wehrmacht headquarters:

| Menu, page | Units |
| --- | --- |
| Infantry and Weapons, 1: Soldiers | Pioneers 70; Volksgrenadiers 35; Panzer Grenadiers 45; Volkssturm 25 (infantry 1); Aufklaerer 30 (infantry 1); Grenadiers 90 (infantry 1); Sniper 60 (infantry 1); Medics 45 (infantry 2); Panzerjaegers 95 (infantry 2) |
| Infantry and Weapons, 2: Elite Infantry | Light Anti-Tank Squad 65 (infantry 2); Stormtroopers 110 (infantry 3); Urban Assault Squad 110 (infantry 3); Assault Pioneers 100 (infantry 3); Tank Buster Heavy Infantry 72 (infantry 4); Assault Grenadier Heavy Infantry 72 (infantry 4); Panzer Grenadiers 90 (infantry 4); Knight's Cross Holders 120 (infantry 5); Fallschirmjager 100 (infantry 5) |
| Infantry and Weapons, 3: Machine Guns and Mortars | MG42 Heavy Machine Gun 30 (support 1); Gr. 34 8cm Mortar Team 45 (support 1); MG42 Heavy Machine Gun 35 (support 2); Grw.36 5cm Mortar Team 40 (support 2); Sniper 65 (support 3); 120mm s.GrW 42 Heavy Mortar Team 100 (support 4) |
| Infantry and Weapons, 4: Guns and Commanders | 37mm PaK 36 L/46.5 Anti-Tank Gun 95 (support 1); Pak 38 50mm Anti Tank Gun 150 (support 2); 75mm le.IG 18 L/11.2 Light Infantry Gun 160 (support 3); 150mm Nebelwerfer Rocket Battery 175 (support 3); 75mm PaK 40 L/46 Anti-Tank Gun 220 (support 4); 210mm Nebelwerfer 42 Rocket Launcher 260 (support 5); 88mm Pak 43/41 L/71 320 (support 5); Officer 50 (infantry 2); Hauptsturmfuehrer 100 (infantry 5) |
| Vehicles, 1: Cars, Carriers and Half-tracks | Motorcycle 50; Schwimmwagen Type 166 50 (vehicles 1); Scout Car 60 (vehicles 1); Sdkfz 251 Halftrack 75 (vehicles 1); Sdkfz 234 Armored Car 130 (vehicles 1); Armored Car 100 (vehicles 2); Infantry Halftrack 80 (vehicles 2); Sd.Kfz. 251/17 Half-track (20mm FlaK) 110 (vehicles 2); Mortar Halftrack 120 (vehicles 3) |
| Vehicles, 2: Light Tanks and Tank Destroyers | Sd.Kfz. 251/16 Flamethrower Half-track 130 (vehicles 3); Sd.Kfz. 251/9 Half-track (75mm KwK) 140 (vehicles 3); Hotchkiss Light Tank 140/5 (vehicles 3); Marder III Tank Hunter 170/15 (vehicles 4); Sd.Kfz. 234/2 "Puma" Armored Car (50mm Kwk) 180/10 (vehicles 4); Sd.Kfz. 234/4 Armored Car (75mm PaK) 190/15 (vehicles 5); Ostwind Flakpanzer 220/20 (vehicles 5); Hetzer 220/25 (vehicles 5); Sd.Kfz. 251/1-II "Stuka-zu-Fuss" Half-track 240/35 (armor 1) |
| Vehicles, 3: Battle Tanks | Stug IV 200/20 (vehicles 4); Panzer IV Infantry Support Tank 210/20 (vehicles 4); Panzer IV 250/25 (vehicles 5); Pz.Kpfw. IV Ausf. H 270/30 (armor 1); Jagdpanzer IV/70(V) 260/35 (armor 1); Sturmpanzer IV "Stupa" 290/45 (armor 2); Panther 300/55 (armor 3); Pz.Kpfw. V Ausf. G Panther 330/60 (armor 3); Tiger 400/80 (armor 4) |
| Vehicles, 4: Heavy Armor and Artillery | Opel Maultier with Panzerwerfer 42 250/40 (armor 2); Panzerhaubitze II "Wespe" 270/50 (armor 2); Jagdpanther 370/75 (armor 4); Sturmtiger 400/90 (armor 4); Jagdpanzer VI Jagdtiger 460/100 (armor 5); Pz.Kpfw. VI Ausf. B "Koenigstiger" 480/110 (armor 5) |

### The levels

Every unit that the headquarters, a special building or a reward gives grows by its own experience, from level 1 to 99, and loses it with its life.
A shield under its sign shows the level ([below](#the-sign-of-a-level)). A unit of level 1 is exactly the normal game's.

- **Experience** is the engine's own count of what the unit destroyed, by its worth: a soldier 1, a light vehicle 3 to 5, a tank 10. Level *n* + 1 asks for
  3*n* + 0.1*n*² points: 14 for level 5, 35 for 10, 93 for 20, 269 for 40, 525 for 60, 1254 for 99.
- **Every third level gives a point.** While a unit has one, four buttons stand beside its picture; each click spends a point, on every selected unit of
  the kind. For a squad in a building, select the house and click the squad's badge in the bottom panel.
  The same four paths are available for that occupant. The other squads in the building keep their points.
  Each path has ten ranks.

  | Path | A rank |
  | --- | --- |
  | Weapons | 5 % more damage |
  | Armor | 4 % less damage taken |
  | Speed | 3 % faster, 3 % less time to reload |
  | Skill | 4 % more accuracy, 2 % more sight, 5 % less suppression |

- **What the five stars give in a normal match comes at levels 5, 10, 20, 30 and 40**: the same modifiers, and the abilities that ask for a rank. The message above the unit
  says what it got ("Level 20: +50 % damage, +20 % accuracy"), and the shield gains a star. The normal game's marks do not show. A rank that gives nothing by itself (rank 4 of thirteen Panzer Elite units) gives a point more. British
  units and the Aufklaerer have no stars in a normal match; here they take those of a unit of their kind (`models` in the settings).
- **Past the stars**: at 50 a unit mends by itself, at 75 it is harder to hit and to pin down, at 99 it does 25 % more damage and takes 25 % less.
- **Computers** spend at once, by the kind of unit: tanks on Weapons and Armor, guns on Weapons and Skill, engineers on Armor.

How it is built: the copies of the units keep the engine's five ranks, with thresholds the engine never reaches (`hide_ingame_veterancy_art` hides the marks), and the script
raises the rank at its level. A point is an upgrade that a squad has while there is one to spend; the forty ranks ask for it, and each takes it away
(`action/upgrade_action/upgrade_remove`). The buttons are widgets of their own in the bar (`scripts/build-taskbar-screens.js`), and the ranks stand in the panel
`hero_panel`, a name the engine module had to learn for upgrades (`scripts/templates/unit-levels.asm`).

#### The sign of a level

The first version showed the engine's own box for Assault's heroes, a black rectangle with a yellow line beside the unit's sign. The owner did not like it
(2026-12-26) and chose the shield from three designs laid over pictures of a real match, with two wishes: a star for every step that gives an ability, and
its place in the middle.

- **The number** stands in the shield. **A star** over it for each of the levels 5, 10, 20, 30 and 40, so that a unit of level 40 has five.
- **The rim** is steel to level 9, bronze to 19, silver to 39, and gold from there. **The ground** changes with the last star and with each gift after it: green from 40, blue from 50,
  violet from 75, red at 99.
- It stands in the middle under the unit's sign and its health bar, for a vehicle under the bar, 44 pixels of a screen 1080 high. The top of the squad badge
  is 55 pixels below the health bar so the equipped weapon has a separate row. Vehicle badges keep their 13-pixel offset.
  At normal zoom `stonewall_display` reproduced the overlap on a Panzerschreck at level 1 and after switching to an MG42 at level 44
  (`20261230T134406Z`). Both symbols and the five stars were clear in `T140259Z`. A click goes through it.
  The badges above a building and in the selection panel each have a separate layer for the level of that squad.
  The white number at the top right of a panel badge still counts soldiers.

How it is built: one picture a level, `Data/art/ui/ingame/stonewall/level_01` to `level_99`, drawn by `scripts/level_signs.py` from `sign` in the settings (uncompressed, because the
blocks of the stock form smeared the stars). Both screens of decorators have a hidden widget for it, one for squads and one for vehicles (`scripts/lib/level-sign.js`, written by
`scripts/build-veterancy.js`). The mode's script adds 100 to the level it hands the engine (`UI_SetSquadSpecialLevel`), and by that the engine module knows a level of Stonewall's: it
shows the widget with the picture of the level and leaves the stock number away (`scripts/templates/level-sign.asm`).
The small badges use the same picture on the existing button (`scripts/templates/level-badges.asm`).
The button keeps its original click area and the game refreshes the picture from the squad's current
level. On reuse for an ordinary squad it hides that layer. The same `hero_panel` group in
`squad_commands` and `squad_hold_commands` handles upgrades, so there is still only one spending rule.

The `stonewall_house_levels` case on Boucamps put two US Riflemen squads in the Bank
(2026-12-31). Before the change (`T030931Z`), neither level appeared and no point could be
spent inside. In `T032926Z` the click worked, but the buttons cropped the level pictures.
With the shields inside the lower-left corners (`T034102Z`), both displays showed levels 3
and 21, then 4 and 21. The first squad alone spent one point on Weapons and retained the
upgrade outside. An ordinary squad selected afterwards showed no shield. All 12 checks passed.
The images were reviewed at widescreen resolution. The generator also checks the 4:3 layout.

**Assault and Panzerkrieg keep their box.** They read the same screens, so the first form of this, which put the picture into the box itself, gave an Assault hero a
shield too, with stars that mean nothing there (seen with a hero bought from the bunker, 2026-12-26, before it was committed). The stock box is untouched since then.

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

When a wave starts, the announcement plays one original Operations warning for the defending side. The first
approach road gives the compass direction. Its lead squad selects infantry, light vehicles or armour. A boss
wave uses one of the five boss warnings instead. Choosing a sound consumes no simulation random numbers.

On Boucamps, `stonewall_announcer --sound --speed 1` requested no speech in `20261230T073241Z`. In `T142429Z`
the controlled waves 1, 7, 15 and 16 each requested the matching event once. With effects and music off, the
muted game's own meter showed four distinct speech intervals. The silent two-client scene `T143419Z` had
eight matching announcements per client (the opening, six separate boss encounters and the finale), 20 checks
per client, 54 identical log lines and no sync errors. These checks cover event selection and timing. They do
not identify the words in every original voice variant.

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

**Infantry** also limits the special attacks. The bosses are the Assault Battalion, crewed battery and sappers on foot.
The last attack is an assault. The light vehicle rush is excluded. Missions, reinforcements and endless waves obey the same restriction.
Defenders may still deploy vehicles.

**Indirect fire.** The enemy scripts exclude a radius of 32 m around the town centre and 25 m around each original headquarters,
including empty seats. They check the point before and after the random offset. When only protected targets remain the battery waits.
The engine still applies weapon dispersion and blast damage. A shell aimed outside a circle can hurt a unit just inside it.
Player support orders keep their normal targets.

Each battery fires every 32 seconds, in groups of three shells, with a second group at three or four seats.
A rocket event fires two groups at one or two seats and three above that. A mission position fires every 36 seconds.
At one seat the same 96-second test fell from 18 shells to 9, and a rocket event from 12 to 6.
The in-game `stonewall_attacks` case (2026-12-30, failing `T072149Z`, passing `T072940Z`, `T073607Z`, `T073847Z`, `T074059Z`, `T074321Z`)
checked 13,281 planned squads, 320 exposed targets and 2,400 scattered orders on the five maps. Both enemy sides retained team weapons.
In `stonewall_match --part free` on Urban Battle (`20261230T080931Z`), four computer-controlled seats held all 16 waves with no
invulnerability. All 347 enemy entries were on foot or crew-served. All 70 scripted hostile shell orders cleared the circles.
At relief the four headquarters had 94%, 94%, 100% and 93% health. The bank had fallen.
This tests the automated defence on one map. Human balance and other maps may differ.
- **The last wave** is held until a relief column drives in, 200 seconds after it begins or as soon as it is beaten.

### Computer teammates

A computer in a free place of the lobby plays on the players' side. The enemy's numbers count him as 0.6 of a person (`budget.computer` in
`config/stonewall-waves.json`), so that he is a help and no burden. Of the game's own AI only the tactics stay on (throws, shots, setting up, packages) and Hedgefire's own
orders (ambush, firing positions, ...); `hedgefire_stonewall_defence.scar` leads his squads and `hedgefire_stonewall_ally.scar` spends his income:

- **The front.** The roads of the coming wave are shared out among the computers, by what comes over each and by who stands near, those first that no person watches. The line
  against a road stands 40 metres before the first building the road comes near. (The maps' roads lead on into the middle of the town. A line at their end had the church and the
  bank before it, and those fell first.)
- **The posts.** Behind a line every kind of unit has its places: infantry in cover, machine guns and snipers in a house where one stands, guns facing the road, tanks beside
  them, mortars and howitzers far behind. If an engineer, tank or tank hunter has moved less than 3 m between consecutive orders to the same
  post, it tries another point within 13 m of that post. The alternatives have a fixed order on every computer. A change of post or a long
  interruption starts with the assigned location again. Repair and emergency orders still take priority.
  Urban Battle runs `20261229T211102Z` and `20261229T211410Z` passed the return after repairs and the return after the alarm, with the original
  60 and 100 second limits. The alarm check allows one survivor still on duty. The human squads did not move.
- **The alarm.** Where a building, a headquarters (a person's too) or a line is attacked harder than it is held, the nearest free squads of all computers go, and return to their
  posts afterwards. Armor counts apart: against a tank only tanks, tank hunters, guns and infantry with launchers hold a place, and only they are called.
- **The strike.** Tanks, cars and infantry go out for mortars, launchers and guns that stand off, for what shoots at a building, for a boss who shells the town from his camp, and on
  a mission where no person plays: together or not at all, half as strong again as what stands there; for what is left of a wave only when they are twice as strong, because a line in
  cover loses less than one that goes out. They gather out of its reach, attack, and are back before the next wave. At most five strikes at a time and less than half the
  computers' squads.
- **The shells.** A squad that is hit and sees no enemy steps 17 metres aside.
- **The wounded.** A squad at half its men or below 40 % of its health goes back to the nearest headquarters or converted building that no enemy is near, fills up and returns; one
  that has lost fewer fills up where it stands, if men can be had there. Each man costs what a person pays and takes five seconds. A vehicle below 45 % of its health waits at home,
  where the engineers mend it; they also mend other vehicles near them, the buildings of the town and the headquarters.
- **The purse.** Units by what the next wave brings: guns and tank hunters against armor, machine guns and mortars against infantry; something against tanks for everyone, more of it
  with every wave. The first step of the Armor Command comes with the third wave. Once the defenders outweigh what comes 1.7 times: the lines of his role, the supply line early, the drill school, the field services and the arsenal, and capacity when he runs out of places. A squad that fills up comes
  before a new one. He uses his role's tool, sooner when munitions pile up.
- **The level chosen in the lobby** is how often he looks at a squad and how often he buys: every 6 and 8 seconds on Easy, 4 and 5 on Normal, 3 on Hard, 2 on Expert.

A person's squads and orders are never touched.

**A person whose connection ends** becomes such a teammate (`SW.WatchPeople`), with the squads, the role, the unlocks and the resources he has.

## Files

| File | Holds |
| --- | --- |
| `config/stonewall.json` | what the headquarters sell, unlocks, prices, capacity, roles |
| `config/stonewall-levels.json` | the levels: the curve, the paths, the ranks' levels, the gifts, the models |
| `config/stonewall-icons.json` | the pictures of the headquarters and the paths |
| `config/stonewall-waves.json` | the enemy: squads, costs, bosses, styles, the defenders' gifts |
| `config/stonewall-texts.json` | every text, the buttons, the special buildings |
| `config/stonewall-maps.json` | the maps: town, headquarters' places, buildings, roads |
| `config/game-options.json` (`stonewall`) | the lobby's eight rows |
| `scripts/build-stonewall.js` | writes the two headquarters, 132 units, the upgrades, roles and buttons, the levels (`scripts/lib/stonewall-levels.js`), the researches' copies for those units, the special buildings, strings, the scripts' tables (`hedgefire_stonewall_data.scar`) and the Operations module's AI files |
| `scripts/build-stonewall-maps.py` | writes the maps from their sources, their scripts, settings, lobby pictures and weather |
| `scripts/build-command-card.py`, `scripts/build-taskbar-screens.js`, `scripts/export-stonewall-icons.py` | the card's menus and pages; the four buttons of a unit's paths; the pictures |
| `Data/scar/hedgefire_stonewall.scar` and `_waves`, `_enemy`, `_town`, `_defence`, `_ally`, `_levels` | the mode, by hand: set-up and economy; waves, bosses, events; what an enemy squad does; buildings, rewards, missions; what the teammates' squads do; what teammates buy; levels |
| `scripts/level_signs.py`, `scripts/lib/level-sign.js` | the sign of a level: its 99 pictures, its place in the two screens |
| `scripts/draw-stonewall-track.py` | draws a match of the test case from above, moment by moment, to see why a line holds or breaks |

After a build that changes a squad the headquarters sell, `build-stonewall.js --write` copies it again; it runs before the builds that
list the mod's squads (crew flight, smart retreat, game options). `--check` of both builds fails when something is out of date.

**A new map:** put its files under `local/downloads/stonewall-maps/source/<id>/`, add an entry to `config/stonewall-maps.json` (places are metres on
the map's own grid, x east and z north) and its two texts, then run both builds. The build refuses a map with a house the game never
finished, and `--check` drives a car and a tank over the map's own path record (`reach`): every road to its end, out of every headquarters, to every
special building. Then, in the game, `stonewall_seats` for the places and the roads; where units still stop short, `probe_stonewall_ground` puts a man on
every place of a grid and tells which ground the game itself keeps closed.

## Tests

- **Without the game:** `python tests/scripts/stonewall_headless.py` plays twelve whole matches of the scripts against a stand-in of the engine
  (`tests/headless/stonewall/`): both sides, one to four players, every style, up to 46 waves, in one to two minutes. A call with
  a wrong argument fails it, as it would end the game; so does an order to a squad that is gone, a shell on the enemy's own men, and a unit whose points do not add up to its level.
- **In the game** (`scripts/run-runtime-test.py`, which fills an Operations map's places as its lobby does and passes the description):
  `stonewall_panel` (income, a role, the first step of every upgrade, the menus' pages, prices, by clicks), `stonewall_levels` (experience, points by clicks, ranks, gifts, a computer's
  choice), `stonewall_signs` (ten levels side by side, for the eye), `stonewall_voices` and `stonewall_warnings` ([unit-voices.md](unit-voices.md)), `stonewall_units` (every unit sold, with the soldiers and hit points of the normal game's), `stonewall_events`
  (every event, boss, reward, mission, the finale), `stonewall_normal_game`
  (repair from inside, reinforcement, retreat, crates), `stonewall_seats` (every headquarters' place and every road of a map),
  `stonewall_match` (a whole match with teammates), `stonewall_end` (the match's real end, won or lost, which the other cases keep away).
- **Between two copies of the game** ([runtime-testing.md](runtime-testing.md#the-lan-match)): `--lan plain --stonewall` (everything the mode has) and
  `--stonewall leave` (the guest's game is closed in the middle of the match); `--stonewall lobby` only changes the sides there and back, for pictures of both.

### Runs of 2026-12-26

After the owner's first match (backlog TASK-1), on the files as they are now:

| What | Case | Runs |
| --- | --- | --- |
| The first page without a unit, the nine upgrades and their prices, the menus' eight pages turned by clicks, a locked unit's upgrade in its text, Back, the first page anew | `stonewall_panel` | US `T141016Z`, Wehrmacht `T132537Z` |
| All 66 units of a side, with the soldiers and hit points of the normal game and every step bought | `stonewall_units` | US `T155303Z`, Wehrmacht `T155429Z` |
| Experience by the worth of what falls, levels, points by clicks, ranks, gifts, a computer's choice | `stonewall_levels` | Wehrmacht `T135613Z`, US `T160535Z` |
| The sign of a level: ten levels side by side, on brown ground and on snow, as pictures | `stonewall_signs` | Wehrmacht `T214909Z` and US `T221036Z` (also three squads in one house) on Boucamps; with the first form US on Boucamps `T210116Z`, Wehrmacht on The Castle War `T210220Z`; red before them `T205134Z` (the pictures' name was wrong) |
| Assault's heroes and Panzerkrieg's tanks keep the stock box | the real lobby, a hero bought from the bunker, a Sherman chosen, as pictures | on the final module; red before it: the hero had a shield |
| Every event, boss, reward and mission and the finale; the enemy's shells never on his own men | `stonewall_events` | Wehrmacht `T160102Z`, US `T163537Z` |
| A computer teammate: his lines and posts, the wounded filled up in 20 seconds, a tank mended in 70, help where a place is attacked, a person's squads left alone | `stonewall_allies` | `T171444Z`; red before it `T144833Z` |
| Every headquarters' place and every road | `stonewall_seats` | Dawnville, Wehrmacht `T160825Z` |
| Leaving a match while soldiers who drop their weapon stand in houses; those who fall in the open still leave it | `stonewall_leave` | Wehrmacht `T154757Z`, `T173037Z`, US `T154945Z`; red before them `T154339Z` |
| All 66 units of a side answer, none without a voice | `stonewall_voices` | US on Boucamps `T171645Z`, Wehrmacht on Dawnville `T171934Z` ([unit-voices.md](unit-voices.md#proof)) |
| **A whole match without a hand in it**, headquarters that can fall, four computers on Dawnville: held in wave 16 after 37 minutes, 295 enemies fallen, 42 squads lost before the last wave, 3 of 4 missions, one headquarters lost to the Spearhead, all four special buildings standing | `stonewall_match --part free` | `T164011Z` |
| Four computers for six waves on the other maps, enemies fallen to squads lost, every building standing: Central Island 94 to 4, Boucamps 93 to 17, The Castle War 95 to 13 (all four buildings taken before the first wave; in the run before, `T170253Z`, a rush by a road nobody watched took the manor, and the church's guard sat in the tower beside it) | `stonewall_match --part 7t` | `T170757Z`, `T171133Z`, `T173151Z` |
| Two local clients and one AI | `--lan plain --stonewall` | whole `T161328Z` (in step, 8.0 of 8 frames a second, points spent by clicks on both), with the sound on `T175832Z`, with the shields `T215732Z`, a person leaving `T162623Z`, the sides changed in the lobby `T165449Z` |

`T163537Z` and `T164011Z` each had one fault besides: the game missed a small picture over a unit being helped (`mini_icons`), which the mod brings since; no later run misses any.

**Four computers alone on Urban Battle**, waves meant for 2.4 people, no event but those of chance (`stonewall_match --part 13`):

| At wave 13 | Enemies fallen | Own squads lost | Own squads left | Special buildings standing |
| --- | --- | --- | --- | --- |
| The game's AI leads them (`T071036Z`, the version of the owner's first match) | 160 at wave 12 | not counted | 18 | one of four |
| A plan of their own, lines at the roads' ends (`T140050Z`) | 181 | not counted | 8 | none |
| Lines before the houses (`T142547Z`) | 202 | 76 | 49 | three |
| With strikes, before the wounded filled up (`T143943Z`, bosses and events of a harder order) | 205 | 124 | 36 | two |
| The wounded fill up, tanks are mended, armor counts apart, the way to tanks first, no purchase of the game's AI (`T152845Z`) | 210 | 54 | 45 | all four, none below 85 % |

What a match brings differs by chance, so that one match alone proves little; the last version also did all three missions by itself.

The whole match of `T164011Z`, as each wave began:

| Wave | Boss or event | Minute | Enemies fallen | Squads lost | Squads standing | Worth, own : enemy's and the next wave's | The worst special building | Headquarters |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | - | 1:01 | 0 | 0 | 17 | 32 : 15 | 100 % | 4 |
| 2 | - | 2:43 | 8 | 0 | 24 | 44 : 20 | 100 % | 4 |
| 3 | paratroopers | 4:32 | 24 | 0 | 32 | 51 : 34 | 100 % | 4 |
| 4 | boss: assault | 6:21 | 46 | 2 | 38 | 61 : 23 | 100 % | 4 |
| 5 | rockets | 8:49 | 59 | 2 | 47 | 83 : 27 | 100 % | 4 |
| 6 | - | 10:59 | 76 | 8 | 43 | 65 : 30 | 100 % | 4 |
| 7 | - | 13:27 | 94 | 11 | 44 | 68 : 36 | 100 % | 4 |
| 8 | boss: command | 15:39 | 116 | 13 | 47 | 75 : 38 | 88 % | 4 |
| 9 | night | 18:07 | 136 | 17 | 56 | 104 : 42 | 100 % | 4 |
| 10 | - | 20:15 | 154 | 21 | 54 | 93 : 44 | 100 % | 4 |
| 11 | - | 22:42 | 171 | 22 | 59 | 98 : 56 | 100 % | 4 |
| 12 | boss: spearhead | 25:14 | 194 | 31 | 53 | 86 : 60 | 90 % | 4 |
| 13 | - | 28:18 | 210 | 36 | 61 | 112 : 37 | 100 % | 3 |
| 14 | rush | 30:24 | 235 | 38 | 61 | 120 : 38 | 99 % | 3 |
| 15 | saboteurs | 32:19 | 257 | 40 | 60 | 123 : 35 | 99 % | 3 |
| 16 | boss: ace | 34:38 | 274 | 42 | 59 | 112 : 12 | 98 % | 3 |

Before the owner's first match, on the first version:

| What | Case | Runs |
| --- | --- | --- |
| The income of a minute, the six pages, a price of each, a role's discount, the retreat's one point, no upkeep | `stonewall_panel` | US `T022258Z`, Wehrmacht `T061704Z`, `T062949Z` |
| All 66 units of a side made, with the soldiers and hit points of the normal game and every step bought | `stonewall_units` | US `T061503Z`, Wehrmacht `T061234Z` |
| Every headquarters' place gives its units, and they reach the middle; every road is driven to its end | `stonewall_seats` | Boucamps `T044152Z`, `T034515Z`; Urban Battle `T043604Z`, `T043859Z`; Dawnville `T044801Z`, `T030652Z`; Castle War `T044504Z`, `T033646Z`; Central Island `T045128Z`, `T031558Z` |
| Events and missions, one by one | `stonewall_events` | `T024504Z`, `T024352Z` |
| Repair from inside, reinforcement, the retreat, crates | `stonewall_normal_game` | `T034917Z` |
| **Two local clients and one AI**: the lobby, every event, boss, reward and mission and the finale, in step, at 7.9 of 8 frames a second | `--lan plain --stonewall` | `T054423Z`, on the final scripts `T090826Z` |
| **A person's game is closed** in the middle of the match: a computer has his place, his role stays, the mode buys for him, the enemy counts him as a computer | `--lan plain --stonewall leave` | `T081007Z`, red before it `T073930Z` |
| The match's real end, held and fallen | `stonewall_end` | `T084805Z`, `T084957Z` |
| Matches with computers | `stonewall_match` | Central Island `T064707Z`, five waves, recorded and played back without a sync error, every number the same (`T065512Z`); The Castle War `T060351Z`, five waves; Urban Battle `T071036Z`, four computers, fifteen waves in 36 minutes of the game without an error, closed by the run's time limit before the sixteenth |
| The lobby by clicks: five maps with their pictures, eight rows, a computer in the fourth place | front end | by hand, 08:24 |
| A friend finds and joins the game under Operations and in the usual LAN list | two copies | `T054423Z`, `T084352Z` |

**Not covered:** a match of several people on several PCs, and the balance as people feel it. Two computers alone lost to the waves meant for two people
(`20261226T035755Z`), which is why a computer counts as 0.6 since. That number is from before the computers defended by a plan: now four of them hold sixteen waves without any
person (`T164011Z`), so that a team with computers has it easier than the number says. How hard it should be is the owner's to say after the next match (`budget.computer`; in the lobby
the Enemies row).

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
- **A script's `Cmd_ReinforceUnit` does nothing for a computer's squad**, inside a house, beside a headquarters or elsewhere; the same order fills a person's. `Cmd_InstantReinforceUnit`
  works for both, anywhere and without a price, so the script has to ask for the place and take the price (`probe_stonewall_wounded`, run `20261226T145548Z`). Until that run the
  teammates' weak squads waited beside their headquarters and went back as weak as they had come.
- The game's AI buys a building's upgrades as add-ons (`COMPONENT_BuildAddOns`, which also buys the squads' packages), not as research: with `COMPONENT_BuildResearch` off it still spent
  the teammates' manpower on random steps of the headquarters (run `20261226T152242Z`). The mode leaves the component on for the packages and takes the headquarters' upgrades from the
  computers' cards (`ITEM_REMOVED`); `Player_CompleteUpgrade` gives them all the same.
- **A computer's level is known to every machine, the computer itself to one.** `AI_IsEnabled` and `AI_GetDifficulty` ask the computer, so on the other machines of a network game the
  first said no and the second ended with an error. The game's setup writes the level into the player on every machine; the engine module's `AI_GetDifficulty` answers with that where
  the computer is another machine's (`scripts/templates/computer-level.asm`). The mode needs it: how often a teammate looks and buys goes by his level, on all machines at once.
- With the strategy of the game's AI switched off its engineers mend nothing by themselves; `Cmd_Ability` with the squad's repair order works, on a vehicle and on a headquarters
  (the same run): one engineer squad brings a Sherman from 30 % to 55 % in half a minute.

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
`local/downloads/stonewall-maps/` (not tracked). They are other people's work: before a public release each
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

The trial's tools are in `local/backups/2026-12-26-stonewall-spike/` (not tracked).

## Read more

- Map files and WorldBuilder: [map-making.md](map-making.md).
- The lobby's option rows and the engine's option table: [game-options.md](game-options.md).
- The in-game harness: [runtime-testing.md](runtime-testing.md).
