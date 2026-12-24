# What Blitzkrieg has and Hedgefire does not

A survey of 2026-12-16, made after the owner noticed in the demo that "there still seem to be abilities of Blitzkrieg
that you have not added". Read from `reference/blitzkrieg` (the patch layer first) against the mod source: what each
production building makes and sells, what the stock squads can do and buy, the commander trees. Hedgefire already has
Blitzkrieg's weapons ([blitzkrieg-weapons.md](blitzkrieg-weapons.md)), its crewed team weapons, its vehicles
([blitzkrieg-vehicles.md](blitzkrieg-vehicles.md)) and its Tank Commander ([tank-commander.md](tank-commander.md)).

Status: **all seven groups chosen by the owner on 2026-12-16** ([decisions](#decisions-owner-2026-12-16)); the commander
trees of all four armies are built ([company-commanders.md](company-commanders.md)); groups 1 to 3, the stock tanks, the stock infantry and
the new squads, are built and accepted ([1](#as-built-2026-12-18), [2](#as-built-2026-12-22), [3](#as-built-2026-12-23)); 5 and 6 are built
([5](#as-built-2026-12-23-1), [6](#as-built-2026-12-23-2)) and accepted on their tests, without the scenes (owner, 2026-12-24); 4, the last, is built since 2026-12-24
([officers-and-retreat-points.md](officers-and-retreat-points.md#as-built-2026-12-24)). Nothing of the survey is left ([roadmap](roadmap.md#requests-of-2026-12-16), row 13).

## Decisions (owner, 2026-12-16)

- Every group below is wanted: "take everything that is in Blitzkrieg into account to add, especially the abilities in
  the Company Commander sections."
- **The commander trees too** (group 7). This reverses the decision of 2026-12-09 that Hedgefire's doctrines do not
  change ([blitzkrieg-vehicles.md](blitzkrieg-vehicles.md#decisions-owner-2026-12-09)), said to the owner in the question
  itself; a vehicle's gate then names its own tree node again, not the doctrine that stands for it.
- **Officers and retreat points** (group 4) get a design joined with smart retreat first, for the owner's approval.

Order of work, the agent's call (the owner may change it), after the demo's last scenes:

1. the commander trees, with the squads, call-ins and air strikes their nodes bring (group 7, part of 3): the inventory
   and the open questions are in [company-commanders.md](company-commanders.md) since 2026-12-17;
2. the stock tanks' ammunition and abilities (1), which the copied tanks already have in the mod;
3. the infantry's abilities and packages (2) and the remaining squads (3);
4. the defensive buildings and the research (5, 6);
5. the officers and retreat points (4).

Each group is inventoried, designed and shown to the owner before it is built, as the weapons and vehicles were, on the
stock scale and self-contained.

## 1. Abilities and ammunition of the stock tanks

Blitzkrieg's copied tanks brought theirs; the stock tanks beside them lack them.

| Tank | Blitzkrieg adds |
| --- | --- |
| Sherman, M10, Pershing | armour-piercing and high explosive rounds, HVAP or APCR shots, machine gun suppression, field repairs, direct fire; the M10's bulldozer, smoke and ambush; the Pershing's rapid shots |
| Firefly, Stuart, Cromwell, Churchill | APDS and high explosive rounds, the Firefly's long-range shot and track-link armour, the Cromwell's counter-fire, direct fire |
| Panther, Tiger, Panzer IV, StuG IV, Ostwind | PzGr. 40 and high explosive rounds, smoke, rapid shots, the Tiger's long-range shot and tank shock, the StuG's ambush, armour skirts, the Ostwind's anti-aircraft position |
| Hetzer, Marder III | PzGr. 40, hollow charge and high explosive rounds, the Marder's ambush, machine gun suppression |

**Decided (owner, 2026-12-18), after the inventory of each tank's orders, rounds and upgrades:** Blitzkrieg's orders, rounds and
upgrades go onto the stock tanks, whose own numbers (armour, gun, price, speed) stay Hedgefire's; Blitzkrieg's always-on tank
mechanics come with them (the accuracy penalty on the move, infantry taking cover behind a tank, the auras), so that the stock tanks
match the copied vehicles beside them.

### As built (2026-12-18)

Accepted by the owner, who played the scene with each of the four armies (Wehrmacht, US and British on 2026-12-19, the Panzer Elite's
answer on 2026-12-22).

Per stock tank, what it takes is listed in [config/stock-tank-orders.json](../config/stock-tank-orders.json), which
`scripts/lib/company-commanders.js` joins to the commander trees' additions, so that the vehicles build writes and checks them: the
orders (Blitzkrieg's always-on ones among them), the weapons the orders fire beside the main gun, the round and armour upgrades the
squad sells, the rounds it holds as it comes, Blitzkrieg's unit types it lacks (which Blitzkrieg's abilities pick their targets by)
and the Tiger's reinforcing of infantry (15 m, as its passive order says). The stock
numbers (armour, gun, price, speed) stay Hedgefire's.

- **Where the rounds are bought.** A round's upgrade asks for the ammunition support item, which Blitzkrieg's vehicle buildings give
  every vehicle within 25 m: the US motor pools, the Wehrmacht support buildings, the Panzer Elite kommands, and for the British the
  Royal Commandos' Tetrarch glider alone, as in Blitzkrieg. Hedgefire's stock buildings did not give it, so that the copied vehicles'
  round upgrades could not be bought either; they give it now.
- **Rulings** (each in the config's `rulings`): the stock Hellcat and Hetzer sell or hold the rounds their orders ask for, as
  Blitzkrieg's own squads of them do (its stock squads do not, so the orders were dead in Blitzkrieg too); the Tiger's high explosive
  round is taken from where the file is; the unit types are added, never swapped, so that nothing a stock order picks by them is
  lost; the Churchills take nothing (no call brings them); speeds, crew animations and death effects stay Hedgefire's.
- **Settled 2026-12-22: the orders that pick their targets by one of Blitzkrieg's unit types reached nobody.** The Scorched Earth's munitions
  half-track did not make a Hummel's FES barrage cheaper (100 munitions, not 85, runs `20261218T170417Z`, `20261222T130504Z`), Sturmangriff and
  the Panzer Elite's vehicle auras helped no infantry: the engine knows a unit type only by a file of its name in `type_unit_class`, which
  had not been copied; neither had the timers several orders share (`shared_timers`). Both are now
  ([blitzkrieg-architecture.md](blitzkrieg-architecture.md#measured-in-game), case `infantry_auras`): 85 munitions, and Blitzkrieg's price
  modifier works.
- **Not checked in game:** orders that need a rank or a wound (the Pershing's rapid shots, field repairs, the Firefly's and Tiger's
  long-range shots, the Tiger's smoke and tank shock), cover (ambushes, the StuG's camouflage) or another tree's node (hull down).
- **The AI** gives the new orders through the engine's tactics (classified in `config/ai-usage.json`, direct fire left off as a
  player's own plan): in two watched games (`ai_usage --part rich`, `174431Z`, `175015Z`) the US used 7 of them (the Sherman's rounds and
  suppression, the Pershing's and Hellcat's high explosive rounds, HVAP, field repairs), the Wehrmacht 6 (high explosive and PzGr. 40
  shots, the Panther's rapid fire and smoke), the Panzer Elite 3 (the Hetzer's suppression, the Marder's shots), the British 1 (the
  Stuart's rounds), counted per order, so that one another vehicle carries too (HVAP, field repairs, PzGr. 40) may have come
  from it; the rest were on tanks the AI did not make in those games.
- **Case:** `stock_tank_orders`, one part per army ([plan](plans/2026-12-18-stock-tank-orders.md#run-record)); manual scene
  `--play stock_tank_orders --race <army>`.

## 2. Abilities and packages of the infantry

| Army | Blitzkrieg adds |
| --- | --- |
| Every army | Sprint and Hold Position for the line infantry, smoke and other grenades, thrown mines, Evasive Action |
| US | rifle grenades (high explosive, smoke, hollow charge), suppression fire, the airborne's Thompson, Garand and Johnson packages; the sniper's rapid shots, hold fire and medical kit; the machine gun team's camouflaged ambush |
| British | the Commandos' Gammon bombs, grenade volley and booby traps, the sappers' flamethrower, the officers' binoculars |
| Wehrmacht | the Grenadiers' magnetic mine (HHL3), incendiary and fragmentation grenades, G43, MP44 and MP40 packages; the Volksgrenadiers' Panzerfaust, MG34 and Brandflasche; suppression fire |
| Panzer Elite | the Panzer Grenadiers' flamethrower and target marking, the Tank Busters' magnetic mine, Panzerfaust 100 and Panzerschreck ambush |

**Decided (owner, 2026-12-22), after the inventory of each squad's orders and packages:** they go onto the stock squads, as with the tanks,
whose health, weapons and prices stay Hedgefire's; an order Blitzkrieg only replaced by its own version stays the stock one. Blitzkrieg's three
always-on mechanics come with them (a man standing still sees 20 m farther; squads bunched within 2 m of each other in the open are hit more and
harder and shoot worse; US infantry five seconds in a building is camouflaged). The snipers are Blitzkrieg's exactly: no camouflage button, camouflaged
by themselves after five seconds in cover. This group first, then the new squads (3). The officers, retreat points, forward headquarters
and the HQ glider wait for group 4.

### As built (2026-12-22)

Accepted by the owner on 2026-12-22, who played the scene with each of the four armies.

Per stock squad and soldier, what it takes is listed in [config/stock-infantry-orders.json](../config/stock-infantry-orders.json), joined to the
commander trees' additions as the tanks' is; where each order stands on its squad's card in
[config/command-cards.json](../config/command-cards.json) (`scripts/lib/command-cards.js`).

- **The card.** Cells 5 to 12 hold orders. As in Blitzkrieg, Hold Position takes 5, the build menu moves to 6 (a second menu to 7;
  `scripts/build-command-card.py` writes the stock `game/taskbar.lua` with Blitzkrieg's two changes), Sprint takes 8, and what does not fit stands on
  a second page behind "Special Abilities". The Drop buttons for picked-up weapons stand on the first page; where a card has one cell for
  both, the second shows once the first is dropped. A stock order moves everywhere (`cells`) or for one unit (`variants`, a copy).
- **Two defects of the copied squads went with it** (seen in the captures before): Hold Position covered their build menu, so that the Combat
  Engineers could build nothing; and the copied Wehrmacht squads' Sprint was the stock Panzer Elite order, which waits for six Panzer Elite
  researches (they take Blitzkrieg's now).
- **A retreat ends what holds a squad.** Blitzkrieg's squads end Hold Position (and the snipers' kit, the officers' binoculars, the machine
  guns' ambush) as they retreat; without that a squad holding its position did not retreat at all (run `20261222T121435Z`). The config's
  `stopped_orders` carry it over.
- **Unit types and extensions.** The soldiers take the types Blitzkrieg's vehicles and light machine guns ask for (Grenadiers, Panzer Grenadiers,
  Rangers, mortars) and the camouflage extension, without which the building camouflage and the ambushes ran and hid nobody.
- **Rulings** are in the config's `rulings`. The one that takes something away: the Assault Grenadiers get no weapon packages, for each man
  has an MP44 from the start and no place for a second weapon.
- **Learned:** an order Blitzkrieg holds on the soldier must stay on the soldier (on the squad's list the engine asks none of its conditions);
  `Cmd_Ability` gives a squad an order it has not on its card, so that only a capture shows what a card holds; a package sold without limit
  leaves no upgrade on the squad, so that an order for its weapon asks for the weapon; a man who fights on the move keeps the sight of one who
  stands (`probe_standing_sight`), which is the engine's own reading of Blitzkrieg's condition.
- **Not checked in game:** what needs a rank (the mortars' creeping barrage, Determination), a trench (thrown mines) or a Nebelwerfer
  (the Grenadiers' and Knight's Cross Holders' calls), the bunching penalty's numbers.
- **The AI** (`ai_usage --part rich --win-condition zannihilate`, `145108Z`, `150338Z`) used 19 of the new orders and nine of the packages in two games:
  Hold Position, Sprint, the rifle grenades, the Panzer Elite's and Volksgrenadiers' grenades, the Panzerfaust 100, the officers' binoculars, the machine
  guns' ambush and the sniper's Evasive Action among them. The pinning bursts and the scoped StG44's shot came only after their tactic got a target
  ([ai-usage.md](ai-usage.md)), seen in `ai_infantry_orders`. Without `--win-condition` the page and position rule does not run: the two AI games of
  group 1 and the first two here were played so.
- **Cases:** `infantry_orders`, one part per army; `infantry_camouflage` (US, Wehrmacht, Panzer Elite); `infantry_auras` (Wehrmacht, Panzer Elite); `ai_infantry_orders`, one per army as the opponent; the cards for the eye, `ui_infantry_cards`
  ([plan](plans/2026-12-22-infantry-orders.md#run-record)); manual scene `--play infantry_orders --race <army>`.

## 3. New infantry squads

| Army | Squads Blitzkrieg's buildings make |
| --- | --- |
| US (Barracks) | Recon Troop, Rangers, Anti-Tank Squad, Combat Engineers, Repair Engineer Team, Airborne sniper, Ranger Captain |
| British (HQ and Field Support trucks) | Assault Squad, Boys rifle team, Anti-Tank Squad, Royal Engineer Sappers, Commandos, medics, the Vickers team, the 2-inch mortar, the 6-pounder and the 17-pounder as towed guns |
| Wehrmacht (Quarters, HQ) | Volkssturm, Aufklärer (reconnaissance), Panzerjäger, light anti-tank squad, Stormtroopers, Urban Assault Squad, a propaganda officer |
| Panzer Elite (Kampfgruppe Kompanie) | Assault Pioneers, two snipers, the MG42 team, Hauptsturmführer (officer), Panzer Grenadiers of the Tank Hunters |

Of these the commander trees (2026-12-17 and 18) brought the Rangers, Combat Engineers, Airborne sniper, Royal Engineer Sappers, Commandos,
Volkssturm, Stormtroopers and Urban Assault Squad, the crewed team weapons (2026-12-07) the 2-inch mortar; the officers came with group 4.

### As built (2026-12-23)

Accepted by the owner on 2026-12-23, who played the scene with each of the four armies.

The other sixteen, on the stock scale: each number of a man (price, build time, hit points) is Blitzkrieg's times a stock squad's over
Blitzkrieg's version of it (`references` of [config/blitzkrieg-vehicles.json](../config/blitzkrieg-vehicles.json)); the squads keep Blitzkrieg's
size and its conditions.

| Army | Squad | Men | Manpower, seconds | Made in | Waits for |
| --- | --- | --- | --- | --- | --- |
| US | Recon Troop (unarmed) | 1 | 164, 40 | Barracks | |
| US | Anti-Tank Squad (two bazookas) | 4 | 305, 32 | Barracks | a Motor Pool; at most 2 |
| US | Repair Engineer Team (unarmed) | 3 | 187, 21 | Barracks | a Motor Pool, the Armor Company; at most 2 |
| British | .55 cal. Boys AT Rifle Team | 3 | 313, 23 | HQ truck, second page | at most 2 |
| British | Assault Squad | 5 | 450, 38 | HQ truck, second page | a Lieutenant |
| British | Heavy Machine Gun Team (a Vickers that moves) | 3 | 240, 18 | HQ truck, second page | |
| British | 6-pounder | 3 | 300, 48 | HQ truck, second page | |
| British | 17-pounder | 5 | 483, 75 | HQ truck, second page | a Captain |
| British | Anti-Tank Squad (PIATs) | 4 | 400, 30 | Field Support truck, second page | a Lieutenant; at most 2 |
| Wehrmacht | Aufklärer (unarmed) | 1 | 164, 40 | Quarters | |
| Wehrmacht | Panzerjäger (two Panzerschrecks) | 4 | 450, 34 | Quarters | a Krieg Barracks; at most 2 |
| Wehrmacht | Light Anti-Tank Squad (PzB 39, GrB 39) | 4 | 300, 26 | Quarters | the Blitzkrieg Doctrine; at most 2 |
| Panzer Elite | MG42 team | 3 | 250, 36 | Kampfgruppe Kompanie, second page | |
| Panzer Elite | Assault Pioneers | 6 | 546, 45 | Kampfgruppe Kompanie, second page | Scorched Earth or Luftwaffe; at most 2 |
| Panzer Elite | Panzer Grenadiers of the Tank Hunters | 6 | 510, 51 | Kampfgruppe Kompanie, second page | Tank Destroyers |
| Panzer Elite | Sniper | 1 | 340, 50 | Kampfgruppe Kompanie, second page | Tank Destroyers or Scorched Earth; at most 1 |

**Corrected on 2026-12-24:** until then only the first kind of man of a squad was on the stock scale, not its leader, loaders or second gunners. Five squads changed: the US Anti-Tank
Squad (317 to 305 manpower, its loaders from 80 to 61 hit points), the Panzerjäger (405 to 450), the Light Anti-Tank Squad (255 to 300), the Assault Pioneers (515 to 546, their leader from 75
to 63 hit points) and, of the commander trees, the Volkssturm (251 to 266).

- **Panels.** No button of an accepted panel moved: the new squads take the cells left free (`squad_cells`, `squad_pages`). The British trucks'
  own buttons (set up, move, the Replacement Depot) show on their first page only, which frees two cells of the second; the 17-pounder stands on the HQ
  truck beside the 6-pounder, for the Field Support truck is full; the Kampfgruppe Kompanie got a second page of its own for the four.
- **The 6-pounder** is Blitzkrieg's squad, for the stock one is the Villers-Bocage mission's, with its gunners.
- **Fixed on the way:** three squads of the commander trees (the airborne medics and scouts, the Wehrmacht field medics) could not retreat out of Hold
  Position, in Blitzkrieg too; the walking Vickers and the Panzer Elite's MG42 got Blitzkrieg's armour-piercing rounds, facing and fire modes.
- **The AI** wants each of the sixteen by its own rating and makes it (`infantry_squads` asks it); in two watched games six came by themselves, with
  the Assault Squad's grenades and smoke, the Boys rifle's firing position and the Panzerjäger's ambush.
- **Cases:** `infantry_squads` (made and refused by doctrine, men, fire, reinforcement), `infantry_orders --part <army>-new`,
  `ui_infantry_cards --part new`, the buildings' panels `ui_infantry_panels` ([plan](plans/2026-12-22-infantry-squads.md#run-record)); manual scene `--play infantry_squads --race <army>`.

## 4. Officers and retreat points

Blitzkrieg's officers strengthen the squads around them; they, some half-tracks and the airborne HQ are points a squad
can retreat to, and an officer can set a retreat point anywhere. It meets Hedgefire's smart retreat
([smart-retreat.md](smart-retreat.md)), which already sends a squad to the nearest place that reinforces it, so it
would have to be designed together with it. Proposed on 2026-12-23, with the forward headquarters, approved and built on 2026-12-24: [officers-and-retreat-points.md](officers-and-retreat-points.md#as-built-2026-12-24).

## 5. Defensive buildings

US: the .50 cal nest, the 76 mm anti-tank and 105 mm howitzer emplacements, the slit trench. British: its own
forms of the gun, howitzer, Bofors, mortar and Vickers emplacements. Wehrmacht: the heavy medic and repair bunkers, a stronger
observation post.

The commander trees brought the first and the last of these (2026-12-17 and 18). An inventory of what every builder can build in both games
(2026-12-23) found the rest, below.

**Decided (owner, 2026-12-23), after that inventory:** Blitzkrieg's structures come beside the stock ones, whose prices and strength stay and which
nobody loses; the stock guns (88, 25-pounder, 17-pounder, Bofors, 105 mm, Flakvierling) take Blitzkrieg's orders, as the stock tanks did; the Panzer
Elite's Infantry Support Center, whose researches Hedgefire's buildings sell but for one, does not come: the one, Plane Refueling, does; groups 5
and 6 are built and played together.

### As built (2026-12-23)

Settings: [config/defences-and-research.json](../config/defences-and-research.json), joined to the commander trees' as the tanks' and the infantry's are.

| Army | New structure | Price (manpower, munitions, fuel) | Builder, condition |
| --- | --- | --- | --- |
| US | Machine Gun Emplacement with its team | 200, 15, 0 | 101st Airborne Engineers |
| US | Quad .50 cal. M55, open; in an emplacement | 207, 0, 15; 237, 0, 20 | 101st Airborne Engineers, Airborne Company |
| US | Slit Trench | free | 101st Airborne Engineers, 82nd |
| US | Teller Mines | 0, 45, 0 | Engineers, Combat Engineers: Armor Company, after their research |
| British | Bofors 40 mm, open | 221, 0, 15 | Sappers, with a Field Support Truck |
| British | 25-pounder, open | 375, 0, 43 | Sappers: Royal Canadian Artillery, with an Armor Command Truck |
| British | Road Blocks | free | Sappers: Royal Engineers, their node 32 |
| Wehrmacht | MG42 Emplacement | 308, 0, 0 | Pioneers |
| Wehrmacht | Slit Trench; Triage Center; Stock Mine 43 | free; 180, 0, 0; 0, 15, 0 | Pioneers (the mine not with the Defensive Doctrine, which has the S-mine) |
| Wehrmacht | 20 mm Flak 38, open; in an emplacement | 210, 0, 10; 258, 0, 20 | Pioneers: Defensive Doctrine (the emplacement with the second phase) |
| Wehrmacht | Emplaced Pak 38, Pak 40, Pak 43, le.IG 18 | 210, 0, 15; 233, 0, 20; 311, 0, 50; 272, 0, 15 | the 251 half-track with the PzB 41: a Krieg Barracks; the third phase; that and the Defensive node 31; the second phase |
| Panzer Elite | Slit Trench | free | Panzer Grenadiers, Luftwaffe pioneers, paratroopers, mountain troops, saboteurs |
| Panzer Elite | MG42 Emplacement | 308, 0, 0 | Assault Pioneers |
| Panzer Elite | Stock Mine 43; S-mine | 0, 15, 0 | Assault Pioneers; saboteurs: Scorched Earth |
| Panzer Elite | Flakvierling 38 Emplacement | 360, 0, 35 | Luftwaffe pioneers |
| Panzer Elite | Mines, incendiary trap, road blocks, trench | 0, 15 to 45, 0; free | Bergetiger: Scorched Earth |

- **The stock things have new builders**, as in Blitzkrieg: the 101st's engineers the observation post, wire, sandbags, mine and Triage Center; the Sappers
  the Vickers and mortar emplacements and the Casualty Clearing Station, which the infantry keeps; the SAS the trench, mine and detector; the Assault
  Pioneers wire, sandbags, road blocks and Teller mine; the Panzer Grenadiers sandbags.
- **The menus.** A build menu shows eleven things, and a twelfth is not there
  ([measured](blitzkrieg-architecture.md#measured-in-game)). So the US open howitzer stands in the headquarters menu too, the Combat Engineers have a menu of
  their own (all but the Medic Station), the Sappers a second menu with the 17-pounder, Bofors and 25-pounder emplacements, as in Blitzkrieg, and the Pioneers
  a third, in cell 10, with the machine gun, the guns and their emplacements. Both squads' page button stands in cell 11, for the layout puts the demolitions'
  button in cell 10 whatever a squad's files say, over what stands there; their Drop buttons and the thrown mine went to the second page, over the build menus the
  first page has.
- **Every squad's card is checked now** (`scripts/check-card-cells.js`): no order in a cell the card does not show, over a build menu of the first page, or in the cell of the page
  button, the demolitions or another order that always shows. It found the anti-tank Drop buttons of four builders with two menus over the second (the 101st's
  engineers, both Royal Engineer Sappers, the Luftwaffe pioneers: now cell 12), and ten vehicles, most of them as in Blitzkrieg, with two orders in one cell, so that one was never
  seen: the Marder III's and the Hummel's lockdown, the rapid fire of two Panzer IVs, the smoke of the Tiger aces, the Jagdtiger, the Chaffee and the M20, the Chaffee's
  field repairs (each now has a cell of its own; the Sherman keeps the stock smoke alone, of two).
- **Two defects of the commander trees went with it:** the Infantry Company's .50 cal nest was the twelfth of its menu and could not be built; the 101st's engineers
  had a second menu with nothing in it, and only the M2 mine in the first.
- **The stock guns' orders.** The 88 (Wehrmacht and Panzer Elite): PzGr. 40, high explosive rounds, direct fire, and the Wehrmacht's an artillery salvo; the US
  105 mm: a HEAT round and smoke; the 25-pounder: an aimed salvo at a marked target and direct fire at the ground (Royal Canadian Artillery); the Bofors
  and the Flakvierling: anti-aircraft cover; smoke over the Bofors and the 17-pounder; and the cheaper barrages of the artillery nodes on the howitzers and mortars.
  The Bergetiger builds, lays smoke, throws a smoke screen and follows.
- **An emplacement holds the squad it comes with** only if the squad's hold type is one it takes, and the stock crews have none: beside the 88 mm's and the 105 mm's, the
  Flakvierling's emplacement therefore takes Blitzkrieg's squad and gun (copies, with the stock gun's numbers). Until then its gun stood beside it, manned and firing, so that only
  a picture showed it; the vehicles build refuses such an emplacement now.
- **The AI** puts up each of these, and those of the commander trees, by its own choice (`ai_defences`, all four armies); in a game few of them, as of the stock ones
  ([ai-usage.md](ai-usage.md#design)).
- **Hard to see, as in Blitzkrieg:** the Stock Mine 43 and the Panzer Elite's S-mine lie under a few pebbles, for their owner too.
- **Rulings.** Not twice: Blitzkrieg's M1A1 and Hawkins mines are, on the stock scale, the stock mine; its open 105 mm, 88 mm and Flakvierling the stock guns; its heavy
  MG42 bunker the stock bunker with its MG42. Not reachable in Blitzkrieg either (misspelt menus): the Pioneers' 120 mm mortar bunker, the Volksgrenadiers'
  trench. An emplacement never costs less than its open gun: the 105 mm ones of the trees went from 333 manpower and 35 fuel to the stock 25-pounder emplacement's
  450 and 75, the open German one from 20 fuel to 43. The emplaced le.IG 18 waits for the second phase, which Blitzkrieg asks for in a slot the game does not read.
  The forward Airborne HQ and the HQ glider came with group 4.
- **Cases:** `defences` (each structure built by its builder, refused before its condition, its crew in it, firing; each order; `--part looks` a picture of each), `ai_defences`, `ui_build_menus`
  ([plan](plans/2026-12-23-defences-and-research.md#run-record)); manual scene `--play defences --race <army>`, for both groups.

## 6. Building research

Bigger Wehrmacht squads, healing in the HQ's sector, repair engineers that leave the tank buildings, fuel supply of the
US Supply Yard, sandbags and the turret .50 cal for the Shermans, stronger mines and demolitions.

### As built (2026-12-23)

At Blitzkrieg's prices, in the building Blitzkrieg sells it in where a cell is free, else in another (the HQs and the British command truck are full); no button moved.
Settings: `research_more`, `button_cells`, `submenu_research` and `research_cells` of [config/blitzkrieg-vehicles.json](../config/blitzkrieg-vehicles.json).

| Army | Research | Building, cell | Price (manpower, munitions, fuel) | What it does |
| --- | --- | --- | --- | --- |
| US, Wehrmacht | Medical Supplies for the HQ Sector | Weapons Support Center, Quarters: 10 | 150, 30, 0 | soldiers near the HQ heal |
| US | Weapon Mass Production (Infantry), 101st Weapon Supply (Airborne) | Weapons Support Center: 11 | 100, 80, 0 | cheaper weapon packages, by Blitzkrieg's share of the price |
| US | Sandbags, then Side Sandbags (Armor) | Weapons Support Center: 11 | 300, 0, 20 each | Shermans 10 % stronger; the M4A3s better against shells and slower |
| US | M6A3C Bazooka (Infantry), Teller Mines (Armor), P-47 Armour-Piercing Ammunition (Airborne; forgotten until 2026-12-24) | Supply Yard: 4 | 100, 40, 0; 100, 30, 0; 0, 100, 0 | the Rangers' and anti-tank squads' better bazookas; the mine; a strafing run that pierces armour |
| US | Fuel Supply, Improved Fuel Supply (Armor), Level 3 Production | Supply Yard: 5, 6, 3 | 75, 0, 25; 150, 0, 35; 150, 0, 50 | 5 fuel a minute more each; a third less fuel upkeep |
| US | Repair Engineers | Tank Depot, second page: 8 | 0, 75, 0 | four engineers repair damaged vehicles near it |
| British | Artillery Munition Supply I, II (Royal Canadian Artillery) | Field Support Truck, second page: 10 | 100, 0, 30; 120, 0, 50 | a quarter less munition upkeep each |
| British | Littlejohn Adaptors (Commandos) | Armor Command Truck: 10 | 100, 0, 30 | every 2-pounder Tetrarch has the adaptor |
| Wehrmacht | Demolitions | Quarters: 8 | 100, 30, 0 | Pioneers plant charges on buildings and bridges |
| Wehrmacht | Increased Squad Size I, II (Terror), Fortify the Perimeter (Defensive) | Kampfkraft Centre: 7 | 160, 0, 0 each; 150, 0, 10 | bigger Volkssturm squads; machine guns on the base buildings |
| Wehrmacht | Repair Engineers | Sturm Armory: 9; Panzer Command: 10 | 0, 75, 0 | two engineers, as the US |
| Panzer Elite | Repair Engineers | both tank Kommands, second page: 8 | 0, 75, 0 | the same |
| Panzer Elite | Plane Refueling (Luftwaffe) | Kampfgruppe Kompanie, second page: 4 | 230, 40, 0 | an air strike costs 30 to 40 munitions less and 15 to 20 fuel more, the reconnaissance flight 10 less and 5 more |

- **Running cost (owner, 2026-12-24).** The 74 copied vehicles and guns keep Blitzkrieg's upkeep in fuel or munitions (1 to 13 a minute), which no stock unit has, beside a price on the
  stock scale; so Level 3 Production and the Artillery Munition Supply stay too.
- **Rulings.** The turret .50 cal research does not come: it would only lock what Hedgefire's tanks sell freely. The US mine research opens the Armor Company's Teller mine
  and shows to it alone. Level 3 Production is Blitzkrieg's own: the stock game has a file of that name, which nothing sells.
- **Cases:** `building_research` (refused to another company, bought at its price, its effect before and after), `pioneer_demolitions` (the Pioneers' charge, ordered by posted
  clicks as a player does: planted, paid, set off), `ui_building_research` (the panels).

## 7. The commander trees

Blitzkrieg gives its twelve trees the stock nodes' names and its own content, with its
call-ins: the 82nd and 101st Airborne squads, gliders, air strikes, the ace tanks, mass production, propaganda. The
owner decided on 2026-12-09 that Hedgefire's doctrines do not change, so since then a vehicle that needs one of these nodes
needs only its doctrine; taking the trees, chosen on 2026-12-16, ends that and rebalances every army.
