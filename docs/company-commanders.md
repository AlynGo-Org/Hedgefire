# Company Commander trees

Blitzkrieg's twelve Company Commander trees in Hedgefire: the first group of
[what Blitzkrieg still has](blitzkrieg-remaining.md), chosen by the owner on 2026-12-16 "especially".

Status: **decided on 2026-12-17** ([decisions](#decisions-owner-2026-12-17)); built army by army. The US ([as built](#as-built-us-2026-12-17)), the
British ([as built](#as-built-british-2026-12-17)), the Wehrmacht ([as built](#as-built-wehrmacht-2026-12-18)) and the Panzer Elite
([as built](#as-built-panzer-elite-2026-12-18)) are built and verified in game and wait for the owner's look.

## Measured (read 2026-12-17)

- **Size.** Every Blitzkrieg tree has 16 nodes in four rows and columns, a stock one 6: 192 nodes against 72. Of the
  192, 114 are new to Hedgefire, 47 are the gate of a vehicle Hedgefire already makes (with the doctrine alone, the
  owner's decision of 2026-12-09), and 31 carry the name of a node of the stock tree, often with other content
  ([Inventory](#inventory)).
- **Names.** Blitzkrieg gives its nodes the stock nodes' file names with its own content (`allied_armor_00` is "Research:
  M4A3(76)W Sherman", the stock one "Raid"), so its nodes cannot simply be copied beside the stock ones: the copies
  need paths of their own, and every gate that names a node has to name the copy.
- **The screen needs no change.** A tree names its screen group (`widget_suffix`). Blitzkrieg's twelve all name `4`, the
  stock campaign tree's (`la_fiere_commander_tree`, 15 nodes), which the stock `taskbar.screen` holds; the two games'
  screen files differ in eight bytes that have nothing to do with the trees.
- **Command points.** A whole Blitzkrieg tree costs 30 points, a stock one 11 to 16. Blitzkrieg raises the race's
  limit from 17 to 30 (`racebps`, `resource_max_cap.command`) and the experience each point costs from the stock 60, then 80,
  to 70, then 100, 120, 140 and 160 (`tuning`, `command_point_cost_table`; the stock table stops after 17). Experience
  is earned alike in both.
- **A data error.** The Royal Canadian Artillery's tree names a seventeenth node (`royal_canadian_artillery_34`) that no
  file holds: dropped.
- **The AI.** Blitzkrieg's `ai/strategy_command_tree.ai` differs from the stock one in three places: it counts 16 nodes,
  picks among all three trees, and gives the AI the abilities of the tree it took (`player_abilities.ai`, whose
  tactics a called-in ability needs).
- **The lobby's Company Commanders off** locks the stock trees' nodes by name
  ([game-options.md](game-options.md)): it would have to lock the new ones.

## Decisions (owner, 2026-12-17)

1. **The trees exactly as in Blitzkrieg**, in place of the stock ones: 41 stock nodes go under their present name.
2. **Command points at Blitzkrieg's pace**: the same price per point, a limit of 30. With one wish of the owner's: the
   experience a kill earns is shown on the map ("+10 xp"), and it shall show **always, also once the limit is reached**.
   "If you can do that, the limit need not be raised to 100 and can stay at 30."
3. **A vehicle opens with its own node**, as in Blitzkrieg, not with the doctrine alone.

## Design (2026-12-17)

On the decisions above. The calls marked *ruling* are the agent's; the owner may change them at the manual scene.

1. **The files.** `scripts/build-company-commanders.js` with `config/company-commanders.json` copies, per army, the three
   trees, their 48 nodes and what the nodes open, by the copier the vehicles and the teams use
   (`scripts/lib/blitzkrieg-copy.js`). A tree or node whose path a stock file has is copied under the stock prefix
   (`hedgefire_bk_`), as every such copy; the others keep Blitzkrieg's path. The stock trees and nodes stay in the game
   files, named by no race any more.
2. **The race blueprint** (the stock file, changed in place): the three trees; Blitzkrieg's list of army-wide abilities,
   the stock campaign ones (`sp_*`) kept; the limit of command points. Population caps, starting resources and the
   resource limits Blitzkrieg also changes stay Hedgefire's (*ruling*: the owner asked for the trees and the pace of the
   points, nothing else of the race).
3. **The gates.** A requirement that names a Blitzkrieg node names its copy. Two places change with it:
   - the vehicles (`scripts/build-blitzkrieg-vehicles.js`): for an army whose trees are built, the node itself instead of
     its doctrine (all four armies since 2026-12-18);
   - the stock files that ask for a stock node (the riflemen's field defences, the M2A1 howitzer, the Rangers, the Calliope
     upgrade: 13 for the US) take the requirement of Blitzkrieg's version of the same file.
4. **What a node opens** comes with it, self-contained: the army-wide abilities with the squads they drop, the squads a
   building makes (the Combat Engineers, the Rangers), the emplacements the engineers build (the defensive buildings of
   [group 5](blitzkrieg-remaining.md#5-defensive-buildings) the trees need, so that no node opens nothing).
5. **Numbers.** An ability's price, recharge and range stay Blitzkrieg's (*ruling*: where both games have the ability they
   are close, 320 against 375 manpower for the paratroopers, 125 against 150 munitions for the strafing run). A new
   squad's soldiers and weapons take the stock scale against their stock counterpart, as the teams and the vehicles did.
6. **Command points**: Blitzkrieg's price table (`tuning`) and its limit of 30. The experience of a kill is shown past the
   limit too: measured on the stock engine, where the number came up for five kills after the 17th and last point, also
   past the price of an eighteenth. **Once every node is bought** the stock game stops it (found by the owner,
   2026-12-17): the function that draws the number (`WW2Mod.dll` 0x10187F10) skips the experience of a player who owns every upgrade
   of his tree (0x10242730, which also sets his experience and points to 0). Hedgefire's engine module drops that test
   (`config/engine-patch.json`, `byte_sites`, version 8): two bytes, drawing only, the simulation untouched.
   `experience_at_limit` keeps the check for all three: few points, 30 held, the whole tree bought.
   With [Company Commanders off](game-options.md), kills also show their native XP text.
   The amount is discarded before conversion to command points. The `commander_kill_xp` case
   compares the floating text and balances with the option on and off.
7. **The AI** takes Blitzkrieg's tree strategy (16 nodes, any of the three trees) and the tactics its abilities name
   (`config/ai-scripts.json`), as it did for the vehicles.
8. **Company Commanders off** reads the trees from the race blueprints, so that it locks the new nodes once its build runs
   again; **Infantry only** locks what a node brings in vehicles the same way.

### The US

| Company | New with its tree |
| --- | --- |
| Infantry | the CQB squad and the Ranger truck with its Infiltration Squad, the 155 mm barrage, the 107 mm mortar, 76 mm anti-tank and 105 mm howitzer emplacements, the fortified observation post, the Rangers' ambush and grenades, riflemen who dig in, cheaper infantry |
| Airborne | the 82nd, the 101st's HQ squad and Observation Squad (which calls the mortar barrage, the 57 mm and 76 mm guns, the weapon teams and the supplies), P-47 bombs and rockets, phosphorus grenades |
| Armor | the Combat Engineers, the Pershing Ace and the Super Pershing, the tanks' experience, ammunition and price, light vehicles that capture territory |

### The British

| Company | New with its tree |
| --- | --- |
| Royal Commandos | the Commando glider that makes squads where it lands (Sten and Lee-Enfield from the start, the sniper and the PIATs with Level 1, the mortar, the Vickers and the Captain with Level 2) and lands with the squad the truck's switches say, the HQ glider with the Tetrarchs, the SAS jeep, the 6-pounder, the 75 mm guns and the Bren Carrier, the SAS Paratroopers, the recon Typhoon and its three attacks, Gammon bombs in pairs and grenade volleys, booby traps, the SAS's sabotage, the Commandos' training |
| Royal Engineers | the Royal Engineer Sappers and their glider, two Canadian M4A3(76)W, the Crocodile Ace, the Churchills' training, cheaper, faster built and stronger emplacements |
| Royal Canadian Artillery | the Canadian Infantry, the Artillery Spotter, the heavy 4.5-inch barrage, Conceal Deployment, the airburst salvo of the 25-pounder and the Priest |

*Rulings* (the owner may change them at the manual scene):

- **The three companies' infantry shares one button**, cell 10 of the Field Support Truck's main page, as it shares one in
  Blitzkrieg (its cell 1 is the stock Sappers' here). The two switches of the glider stand on the truck's submenu (cells 6 and 10): its main page
  is full.
- **What the stock game gave freely and Blitzkrieg puts behind a node waits for it**: the Firefly, the Captain's Victor Target, and the
  4.2-inch mortar team, which needs both unlock steps as well and shows to its company only.
- **The stock guns and orders keep their stock numbers**; only the node they wait for changes.
  The Captain gives the mortars' Victor Target too (cell 8), with a timer of its own.
- **Prices.** The Royal Engineer Sappers, six men, are priced against the Infantry Section, not against the stock Sappers, four dear men.

### The Wehrmacht

| Company | New with its tree |
| --- | --- |
| Defensive Doctrine | the 88 mm and 105 mm emplacements, the 105 mm howitzer, the Pantherturm, the Teller mine and the S-mine, the heavy medic and repair bunkers; Pioneers with more health, experience and MP40s; stronger emplacements and observation posts; cheaper bunkers that reinforce and become observation bunkers; the officer's Artillery Feuerleit Barrage, the 150 mm Hummel barrage, the Registered Artillery; cover training for the infantry |
| Blitzkrieg Doctrine | the Infantry Assault Team, Suppression and Demolition Stormtroopers, Combat Support (a Panzer III N with an Urban Assault Squad), the Panther Ausf. G Ace, the Stuka; the Quarters' two Stormtrooper squads; tanks that take points; Stormtrooper training; the HQ's Manpower Blitz and Fuel Supplies; faster tank buildings and cheaper Panzer IVs |
| Terror Doctrine | the Tiger Ace group, the 280 mm rockets, Inspired Assault, Sector Propaganda and the Propaganda War at four strengths, conscription by phase; the Volkssturm of the HQ and the Quarters with their MP40s and Panzerfaust; Tigerphobia; zeal for the weapon crews and Pioneers; the officer's binoculars and his shout |

*Rulings*:

- **One officer for three doctrines.** Blitzkrieg has a Terror officer of its own; here the stock officer takes the orders a node gives
  (`added_orders`): the Defensive Doctrine's Feuerleit Barrage and the Terror Doctrine's binoculars, shout and experience aura, each shown
  once its node is bought. Since 2026-12-24 Blitzkrieg's own Terror officer is here,
  in his place, with these orders ([officers-and-retreat-points.md](officers-and-retreat-points.md#as-built-2026-12-24)).
- **The HQ's orders.** Blitzkrieg moved the Manpower Blitz and the Fuel Supplies from the army's bar to the HQ (cells 8 and 10 here, beside
  the phases and the repair); the AI gives them by the orders rule (`supplies`, [ai-usage.md](ai-usage.md)), as the stock AI reads only the bar.
- **What the stock game gave freely and Blitzkrieg puts behind a node waits for it**: the StuG IV and the Panther, made for the Blitzkrieg
  Doctrine alone (hidden to the other two), as in Blitzkrieg.
- **The stock 88 mm gun stands for Blitzkrieg's single 88**, and waits for 88mm fire support; the 105 mm howitzer, its emplacement and the
  88 mm emplacement are Blitzkrieg's copies.
- **Prices.** A Stormtrooper of the new squads counts one of the population, as a Grenadier (a stock Stormtrooper counts two); the Pantherturm
  has a bunker's health and an emplacement's price; a node that takes so many points off a price takes Blitzkrieg's share of it
  (`scaled_costs`: 100 manpower off a bunker of 550 is 27 off the stock one of 150).
- **Fortify the Perimeter goes with the stock tree**: the machine guns it gave the five buildings are Blitzkrieg's HQ research, which comes
  with the building research ([group 6](blitzkrieg-remaining.md#6-building-research)).

### The Panzer Elite

| Company | New with its tree |
| --- | --- |
| Luftwaffe | Air Reconnaissance, the Me 109 strafing run, the Stuka, the Henschel's anti-tank strike; the FjR 5 Fallschirmjaeger with their heavy weapons drop, the Lehr command squad (its sniper, smoke and retreat point), the Gebirgsjaeger with their le.IG 18 drop, the FPB 3 Luftlande Pioneers, who build the 88 mm emplacement, the Flakvierling and the Tellermine 29; the HQ's butterfly bombs; defensive and veterancy training |
| Scorched Earth | the two captured Shermans, Firestorm, the Sabotage Squad, the 120 mm heavy mortar bunker, the Hummel barrage and its heavy ammunition carrier, Ammunition Supply; the Panzergrenadiers' booby traps, incendiary weapons and mines; Scorched Earth on points |
| Tank Hunter | the tank destroyers and tanks by node (the Jagdpanzer IV/48 to the Jagdtiger and King Tiger, the Beobachtungspanzer, the Wespe); experienced crews and cheaper tank reserves; Panzergrenadiers that mark targets, throw mines and two anti-tank grenades, cost less and arrive trained; combined advance, the light vehicles' indirect fire, the Marder's ambush, the Schwimmwagen's mines |

*Rulings*:

- **Blitzkrieg's own squads come with their calls**: the Luftlande Pioneers the call brings are Blitzkrieg's (`from_blitzkrieg`), who build the
  88 mm emplacement and drop butterfly bombs; the stock Luftwaffe Ground Forces call goes, as in Blitzkrieg. The command squad's leader is
  Blitzkrieg's too.
- **The stock Flakvierling and 88 mm gun stand for Blitzkrieg's** (its Flakvierling 38 and single 88), and wait for their nodes.
- **What a node gives a unit Hedgefire does not field waits for that unit**: the Bergetiger's mines and trench (Blitzkrieg made it a builder),
  the Sturmpioniere's and the Hauptsturmfuehrer's orders, the assault Panzergrenadiers' training and the AT grenadiers' Panzerfaust 100
  and HHL3 (Blitzkrieg's Kampfgruppe and forward HQ squads, which come with the infantry squads: `node_changes.without`).
- **A discount keeps Blitzkrieg's share of the price** (`scaled_costs`, as the Wehrmacht's): Panzer Reserves, the Logistik supply,
  Infantry mobilization (5 manpower off a Panzergrenadier of 56 is 8 off the stock one of 85).
- **The HQ's butterfly bombs** are given by the AI orders rule (`strikes`, [ai-usage.md](ai-usage.md)), as the stock AI reads only the bar.
- **What the stock game gave freely and Blitzkrieg puts behind a node waits for it**,
  the stock research it asked for kept (the incendiary grenade's).

## As built: US, 2026-12-17

Plan and run record: 2026-12-17-company-commanders-us.md.

- **Where.** `config/company-commanders.json` names everything; `scripts/lib/company-commanders.js` changes the stock
  files around the trees; `scripts/build-blitzkrieg-vehicles.js` copies them (one build with the vehicles, whose gates name the
  nodes). A Blitzkrieg file on a stock path that the trees need in Blitzkrieg's version is listed in `from_blitzkrieg`.
- **A squad's own requirements hold for a call too.** The engine drops no squad whose requirements fail, and says nothing. A
  team a shop sells and a node calls names the node in `config/weapon-production.json` (`teams[].or_node`).
- **Every man dropped needs a parachute** (`paradrop_ext` on his entity), or nobody comes.
- **An emplacement's crew needs a hold type** the emplacement takes, and a gun that is not itself constructible.
- **The M10 and the Crocodile wait for a node**, as in Blitzkrieg; the stock Tank Depot made them for anybody.
- **The AI** takes a company within the first minute, buys what its points allow and calls in what its nodes open
  (`ai/hedgefire_company_commanders.ai` names the abilities it uses per company).

Cases: `company_commanders` (the nodes, their prices, the army's calls), `company_commanders_effects` (what the nodes change),
each with `--part allied_infantry | allied_airborne | allied_armor`, as the game gives a player 30 points once;
`company_commanders_looks` (each new squad close up), `company_commanders_ai`, `blitzkrieg_vehicles` (the vehicles by their
nodes). The owner's scene: `--play company_commanders --race allies --enemy-race axis`.

## As built: British, 2026-12-17

Plan and run record: 2026-12-17-company-commanders-british.md. What it adds to the US's way:

- **One Commando glider and one Tetrarch glider of a player's stand at a time**, as in Blitzkrieg: the condition was lost in the copies until 2026-12-24. The Wehrmacht's fire direction counts the emplaced
  howitzer too since then.
- **What choosing a company gives** (`doctrine_grants`): the Royal Commandos start with both glider switches set, as in Blitzkrieg.
- **Orders on stock units** (`added_orders`, `added_weapons`, `order_changes`): the 25-pounder's and the Priest's airburst, the Captain's Victor Target
  for the mortars. An order names the weapon mount it fires from: the mount must hold its weapon, or the engine refuses it in silence.
- **Stock orders and squads that wait for a node** (`node_abilities`, `node_squads`; a team of the shops by `company` and `node` in
  `config/weapon-production.json`).
- **Officers' orders and overwatch need a spot in sight**, the 25-pounder's barrages do not (measured 2026-12-17).
- **British tanks earn no ranks** ([veterancy.md](veterancy.md)), so the experience the Churchills' training gives does nothing; its health and
  reload do. The new infantry keeps Blitzkrieg's ranks, which its training nodes work on.
- **The AI** wants the gliders and drops by `ai/hedgefire_unit_demand.ai` `calls`, as the stock rating sees no squad in them, and flies the recon
  planes of both armies over the enemy's points (`hedgefire_tactics.ai`).

Cases: `company_commanders` and `company_commanders_british`, each with `--part royal_commandos | royal_engineers | royal_canadian_artillery`;
`company_commanders_looks`, `company_commanders_ai`, `blitzkrieg_vehicles`. The owner's scene: `--play company_commanders --race
allies_commonwealth --enemy-race axis`.

## As built: Wehrmacht, 2026-12-18

Plan and run record: 2026-12-17-company-commanders-wehrmacht.md. What it adds to the
British way:

- **Upgrades and actions a node opens on stock units** (`added_upgrades`, `added_actions`): the bunker's Observation Bunker and what it does,
  the Pioneers' MP40s (asked of two men, the stock squad's, where Blitzkrieg's had four).
- **A node's change reaches the copy beside the stock unit** (the Panzer IV and Ostwind of the Sturm Armory, the British Staghound), and a
  stock squad a node lets take points gets Blitzkrieg's extension for it, off until the node: the stock Panzer IV, StuG IV, Panther and
  Ostwind, the British Staghound and SAS jeep (found 2026-12-18; the stock squads had no such extension, so that the node did nothing for them).
- **A call brings no squad dearer than its budget** (`points_total`), and says nothing: the budget grows by the share of the stock scale
  (Combat Support: 500 to 709 for an Urban Assault Squad of 510).
- **A node's changes on units Hedgefire fields nowhere go** (`node_changes.without`), so that nothing is copied for them.
- **The Stuka keeps its bomb's own reach**: scaled to the 500-pound bomb's, it never came within range of what it flew over (found 2026-12-17).

Cases: `company_commanders` and `company_commanders_wehrmacht` (`--race axis --enemy-race axis`), each with `--part axis_defense |
axis_blitzkrieg | axis_propaganda`; `company_commanders_ai` (`--race allies --enemy-race axis --part <company>`), `ai_orders` (the HQ's
supplies), `company_commanders_looks`, `blitzkrieg_vehicles`. The owner's scene: `--play company_commanders --race axis --enemy-race allies`.

## As built: Panzer Elite, 2026-12-18

Plan and run record: 2026-12-18-company-commanders-panzer-elite.md. What it adds to the
Wehrmacht way:

- **A stock requirement Blitzkrieg drops or turns into its doctrine** (`regates` with null or a company): the Luftlande Pioneers' barbed wire
  and sandbags, the roadblock's barbed wire, the tank traps.
- **Construction types**: a copy that names one only Blitzkrieg defines takes its file (`type_construction`), or its builders build nothing of
  it ([the fact](blitzkrieg-architecture.md#measured-in-game)); this also gives the 101st's engineers their M2 mine (not run in game).
- **A building's order the AI gives by the rule** (`strikes`, [ai-usage.md](ai-usage.md)): the HQ's butterfly bombs.
- **A node's change on sixteen vehicles** reaches the copies too, in new entries of its list.

Cases: `company_commanders` and `company_commanders_panzer_elite` (`--race axis_panzer_elite --enemy-race axis_panzer_elite`, the trees' case
`--enemy-race allies`), each with `--part pe_luftwaffe_support | pe_scorched_earth | pe_tank_destroyer`; `company_commanders_ai` (`--race allies
--enemy-race axis_panzer_elite --part <company>`), `ai_orders` (the HQ's strikes), `company_commanders_looks`, `blitzkrieg_vehicles`. The owner's
scene: `--play company_commanders --race axis_panzer_elite --enemy-race allies`.

## Inventory

Per tree, Blitzkrieg's nodes: the command points each costs, the node it needs first, and what Hedgefire has of it. Read
from `local/reference/blitzkrieg` (the patch layer first); each node's content is read again when its army is built.

### US

**Infantry Company**: 30 points for all 16 (stock: 6 nodes, 12 points: Rapid Response, Defensive Operations, Rangers, Off-Map Artillery Support, Off-Map Combat Group, 105mm Howitzer).

| Node | Points | After | In Hedgefire now |
| --- | --- | --- | --- |
| Rapid Response | 1 | - | a stock node of the name |
| Defensive Operations | 1 | - | a stock node of the name |
| Increased Mobilization | 2 | - | new |
| Off-Map Artillery Support | 2 | - | a stock node of the name |
| Research: M10 Wolverine Tank Destroyer | 2 | - | new |
| 107mm (4.2-Inch) M2 Mortar Emplacement | 2 | Fortified Observation Post | new |
| Close-Quarters Battle (CQB) Squad | 2 | - | new |
| M2 105mm Howitzer | 2 | Off-Map Artillery Support | new |
| Research: M4A3(76)W Sherman | 2 | - | its vehicle, with the doctrine alone |
| Fortified Observation Post | 1 | - | new |
| Ranger Truck | 2 | Close-Quarters Battle (CQB) Squad | new |
| 155mm M1 "Long Tom" Artillery Barrage | 2 | M2 105mm Howitzer | new |
| Specialized Armor Support | 3 | Research: M4A3(76)W Sherman | its vehicle, with the doctrine alone |
| 76mm M5 L/50 AT Emplacement | 2 | Fortified Observation Post | new |
| Veterancy Training | 2 | Ranger Truck | new |
| 105mm HMC M7 "Priest" | 2 | 155mm M1 "Long Tom" Artillery Barrage | its vehicle, with the doctrine alone |

**Airborne Company**: 30 points for all 16 (stock: 6 nodes, 12 points: Paratroopers, Air Recon, Paradrop AT Gun, Strafing Run, Supply Drops, Bomber Run).

| Node | Points | After | In Hedgefire now |
| --- | --- | --- | --- |
| Research: M4A3(76)W Sherman | 2 | - | its vehicle, with the doctrine alone |
| Research: M10 and M18 Tank Destroyers | 2 | - | its vehicle, with the doctrine alone |
| 82nd Airborne Ranger Support | 2 | 101st Airborne Ranger Support | new |
| Air Recon | 1 | - | a stock node of the name |
| Advanced Training | 2 | - | new |
| 60mm Mortar Barrage Support | 1 | Advanced Training | new |
| 101st Airborne Ranger Support | 2 | - | new |
| Strafing Run | 2 | Air Recon | a stock node of the name |
| 57mm AT Gun Paradrop | 1 | - | new |
| 76mm M5 L/50 Anti-Tank Gun | 2 | 57mm AT Gun Paradrop | new |
| 101st Airborne HQ-Squad Support | 2 | 101st Airborne Ranger Support | new |
| Bomber Run | 3 | Strafing Run | a stock node of the name |
| Supply Drops | 2 | - | a stock node of the name |
| Weapon Support Teams of 101st Airborne | 1 | - | new |
| Veterancy Training | 2 | 101st Airborne HQ-Squad Support | new |
| P-47 Fighter with Anti-Tank Rockets | 3 | Bomber Run | new |

**Armor Company**: 30 points for all 16 (stock: 6 nodes, 15 points: Fast Deployment, Raid, Field Repairs, Allied War Machine, M26 Pershing Heavy Tank, Calliope Rocket Launcher).

| Node | Points | After | In Hedgefire now |
| --- | --- | --- | --- |
| Research: M4A3(76)W Sherman | 1 | - | its vehicle, with the doctrine alone |
| Research: M18 Hellcat Tank Destroyer | 1 | Research: M4A3(76)W Sherman | its vehicle, with the doctrine alone |
| M36 "Jackson" Tank Destroyer | 2 | Research: M18 Hellcat Tank Destroyer | its vehicle, with the doctrine alone |
| Combat Engineer Training | 1 | - | new |
| Veterancy Bonus | 2 | Research: M4A3(76)W Sherman | new |
| Experienced Tank Crews | 2 | Veterancy Bonus | new |
| Artillery Support | 1 | - | new |
| Sherman Mass Production | 2 | - | new |
| M4A3E2 "Jumbo" Sherman | 2 | Veterancy Bonus | its vehicle, with the doctrine alone |
| Raid | 1 | - | a stock node of the name |
| M4(105) Sherman | 2 | Artillery Support | its vehicle, with the doctrine alone |
| Allied War Machine | 1 | Sherman Mass Production | a stock node of the name |
| Research: M26 Pershing | 3 | M4A3E2 "Jumbo" Sherman | its vehicle, with the doctrine alone |
| Pershing Ace Support | 4 | Research: M26 Pershing | new |
| Calliope Rocket Launcher | 2 | M4(105) Sherman | a stock node of the name |
| Ammunition Reserves | 3 | - | new |

### British

**Royal Commandos**: 30 points for all 16 (stock: 6 nodes, 11 points: Glider-borne Commandos, Radio Triangulation Detectors, Tetrarch Tank, Ultra Decryption, Glider Headquarters, Decoy Artillery).

| Node | Points | After | In Hedgefire now |
| --- | --- | --- | --- |
| Research: M10 Achilles I/C Tank Destroyer | 2 | - | its vehicle, with the doctrine alone |
| Radio Reconnaissance | 1 | - | new |
| Faster Rearming | 2 | Air Recon | new |
| Air Recon | 1 | - | new |
| Basic Training | 1 | Commando Glider Enhancement - Level 1 | new |
| Commando Glider Enhancement - Level 1 | 2 | - | new |
| Sabotage Training | 1 | Commando Glider Enhancement - Level 1 | new |
| Typhoon Fighter-Bomber with fragmentation bombs | 2 | Air Recon | new |
| Weapons Training | 2 | Commando Glider Enhancement - Level 2 | new |
| Commando Glider Enhancement - Level 2 | 2 | Commando Glider Enhancement - Level 1 | new |
| Cover Training | 2 | Commando Glider Enhancement - Level 2 | new |
| Typhoon Fighter-Bomber with Armor-Piercing rockets | 3 | Typhoon Fighter-Bomber with fragmentation bombs | new |
| Offensive Veterancy Training | 2 | Weapons Training | new |
| SAS Paratroopers | 2 | - | new |
| Defensive Veterancy Training | 2 | Cover Training | new |
| Typhoon Fighter-Bomber with incendiary bombs | 3 | Typhoon Fighter-Bomber with Armor-Piercing rockets | new |

**Royal Engineers**: 30 points for all 16 (stock: 6 nodes, 13 points: Improved Emplacements, Churchill Infantry Tank, Hull Down, Churchill AVRE, Improved Command Vehicles, Churchill Crocodile).

| Node | Points | After | In Hedgefire now |
| --- | --- | --- | --- |
| M4A3(76)W Sherman Support | 2 | Research: M10 Achilles I/C Tank Destroyer | new |
| Research: M10 Achilles I/C Tank Destroyer | 2 | - | its vehicle, with the doctrine alone |
| Research: Cruiser Tank Sherman VC Firefly | 2 | Research: M10 Achilles I/C Tank Destroyer | new |
| Research: Cruiser Tank Comet I (A34) | 2 | Research: Cruiser Tank Sherman VC Firefly | its vehicle, with the doctrine alone |
| Infantry Tank Churchill Mk.IV and Mk.VI | 1 | - | its vehicle, with the doctrine alone |
| Churchill AVRE | 2 | Infantry Tank Churchill Mk.IV and Mk.VI | a stock node of the name |
| Infantry Tank Churchill MK VII | 2 | Churchill AVRE | its vehicle, with the doctrine alone |
| Churchill Mk.VII "Crocodile" Ace Support | 2 | Infantry Tank Churchill MK VII | new |
| Hull Down | 2 | Infantry Tank Churchill Mk.IV and Mk.VI | a stock node of the name |
| Research: Infantry Tank Mk.IV (A22) Churchill Mk.V (95mm Howitzer) | 2 | Churchill AVRE | its vehicle, with the doctrine alone |
| Churchill Advanced Combat Training | 2 | Infantry Tank Churchill MK VII | new |
| Special Construction Training | 2 | - | new |
| Improved Command Vehicles | 3 | - | a stock node of the name |
| Emplacement Specialization | 2 | - | new |
| Improved Emplacements | 1 | Emplacement Specialization | a stock node of the name |
| Special Combat Training | 1 | Special Construction Training | new |

**Royal Canadian Artillery**: 30 points for all 16 (stock: 6 nodes, 14 points: Forward Observation Officers, Supercharge Artillery Rounds, Creeping Barrage, Overwatch Artillery, Priest 105mm SPG, Counter Battery).

| Node | Points | After | In Hedgefire now |
| --- | --- | --- | --- |
| M4A3(76)W Sherman Support | 2 | - | new |
| Research: Cruiser Tank Sherman VC Firefly | 2 | M4A3(76)W Sherman Support | new |
| Infantry Tank Churchill Mk.IV and Mk.VI | 3 | - | its vehicle, with the doctrine alone |
| Forward Observation Officers | 1 | Artillery Spotter | a stock node of the name |
| Research: 4.2-Inch (107mm) Ordnance ML Mortar Team | 2 | - | new |
| Supercharge Artillery Rounds | 2 | - | a stock node of the name |
| Air Recon | 1 | Artillery Spotter | new |
| Artillery Spotter | 1 | - | new |
| Priest 105mm SPG | 3 | Research: 4.2-Inch (107mm) Ordnance ML Mortar Team | a stock node of the name |
| Airburst Detonation Salvo | 2 | Supercharge Artillery Rounds | new |
| Victor-Target Ability | 2 | - | new |
| Heavy Artillery Barrage | 3 | Victor-Target Ability | new |
| Overwatch Artillery | 2 | Priest 105mm SPG | a stock node of the name |
| Creeping Barrage | 1 | Airburst Detonation Salvo | a stock node of the name |
| Canadian Infantry Special Training | 1 | - | new |
| Conceal Deployment | 2 | - | new |

### Wehrmacht

**Defensive Doctrine**: 30 points for all 16 (stock: 6 nodes, 12 points: For the Fatherland!, Advanced Warning, Fortify the Perimeter, Registered Artillery, 88mm Flak 36 AT/AA, Rocket Artillery).

| Node | Points | After | In Hedgefire now |
| --- | --- | --- | --- |
| Jagdpanzer IV/48 (Sd.Kfz. 162) | 2 | - | its vehicle, with the doctrine alone |
| Research: Jagdpanzer IV/70 (Sd.Kfz.162/1) | 2 | Jagdpanzer IV/48 (Sd.Kfz. 162) | its vehicle, with the doctrine alone |
| Research: Panzerjaeger III/IV-hybrid "Nashorn" (Sd.Kfz. 164) | 3 | Research: Jagdpanzer IV/70 (Sd.Kfz.162/1) | its vehicle, with the doctrine alone |
| Improved Emplacements | 2 | - | new |
| Pioneer Veterancy Training | 2 | - | new |
| Mine Supplies | 1 | - | new |
| Improved Observation Posts | 1 | Mine Supplies | new |
| 88mm fire support | 2 | Improved Emplacements | new |
| For the Fatherland! | 1 | Pioneer Veterancy Training | a stock node of the name |
| Cover & Combat Training | 2 | For the Fatherland! | new |
| Pantherturm | 2 | Upgraded Bunkers | new |
| Upgraded Bunkers | 2 | 88mm fire support | new |
| 105mm "Field Howitzer" | 2 | - | new |
| Artillery Feuerleit Barrage | 1 | 105mm "Field Howitzer" | new |
| Research: Sturmpanzer 38(t) "Grille" | 2 | Artillery Feuerleit Barrage | its vehicle, with the doctrine alone |
| 150mm Hummel barrage | 3 | Research: Sturmpanzer 38(t) "Grille" | new |

**Blitzkrieg Doctrine**: 30 points for all 16 (stock: 6 nodes, 15 points: Infantry Assault Team, Assault Grenadiers, Urban Assault Support, Blitzkrieg Assault!, Armored Assault Force, Resource Blitz).

| Node | Points | After | In Hedgefire now |
| --- | --- | --- | --- |
| Research: Pz.Kpfw. IV Ausf. H/J (Sd.Kfz. 161/2) | 2 | - | its vehicle, with the doctrine alone |
| Blitzkrieg Assault! | 2 | Research: Pz.Kpfw. IV Ausf. H/J (Sd.Kfz. 161/2) | a stock node of the name |
| Research: Pz.Kpfw. V Panther (Sd.Kfz. 171) | 2 | Blitzkrieg Assault! | its vehicle, with the doctrine alone |
| Panther Ausf. G Ace | 2 | Research: Pz.Kpfw. V Panther (Sd.Kfz. 171) | new |
| Infantry Assault Team | 2 | - | a stock node of the name |
| Stormtrooper Reinforcement | 2 | Infantry Assault Team | its vehicle, with the doctrine alone |
| Resource Blitz | 2 | - | a stock node of the name |
| Tank Hunter StuG | 1 | - | its vehicle, with the doctrine alone |
| Suppression Stormtroopers | 1 | Infantry Assault Team | new |
| Stormtrooper Training | 3 | Stormtrooper Reinforcement | new |
| Fuel Supplies | 2 | Resource Blitz | new |
| Upgraded Production | 1 | - | its vehicle, with the doctrine alone |
| Combat Support | 3 | - | new |
| Assault Howitzers | 1 | Combat Support | its vehicle, with the doctrine alone |
| Stuka Airstrike | 2 | Assault Howitzers | new |
| Pz.Kpfw. IV Mass Production | 2 | Upgraded Production | new |

**Terror Doctrine**: 30 points for all 16 (stock: 6 nodes, 16 points: Zeal, Inspired Assault, Propaganda War, Firestorm, King Tiger, V1 Rocket Attack).

| Node | Points | After | In Hedgefire now |
| --- | --- | --- | --- |
| Tank Hunter StuG | 2 | - | its vehicle, with the doctrine alone |
| Research: Pz.Kpfw. VI Ausf. E Tiger (Sd.Kfz. 181) | 4 | - | its vehicle, with the doctrine alone |
| Tigerphobia | 2 | Research: Pz.Kpfw. VI Ausf. E Tiger (Sd.Kfz. 181) | new |
| Research: Pz.Kpfw. VI Ausf. B "Koenigstiger" (Sd.Kfz. 182) | 4 | Tigerphobia | its vehicle, with the doctrine alone |
| Walking Stuka Half-track | 2 | - | its vehicle, with the doctrine alone |
| Fuel Supplies | 2 | Tiger Ace Support | new |
| Tiger Ace Support | 1 | Tigerphobia | new |
| Sector Propaganda | 2 | Propaganda War | new |
| 380mm Rocketlauncher RW 61 "Sturmtiger" | 2 | Walking Stuka Half-track | its vehicle, with the doctrine alone |
| Inspired Assault | 1 | - | a stock node of the name |
| Zeal | 2 | Inspired Assault | a stock node of the name |
| Propaganda War | 1 | - | a stock node of the name |
| Rocket Artillery | 2 | 380mm Rocketlauncher RW 61 "Sturmtiger" | new |
| MP40 SMG | 1 | Experienced Officers | new |
| Experienced Officers | 1 | - | new |
| Panzerfaust 100 | 1 | Experienced Officers | new |

### Panzer Elite

**Luftwaffe**: 30 points for all 16 (stock: 6 nodes, 13 points: Fallschirmjager Infiltration, Luftwaffe Ground Forces, Butterfly Bombs, Wirblewind Flakpanzer, Henschel Combat Air Patrol, Flak 36 88mm Cannon).

| Node | Points | After | In Hedgefire now |
| --- | --- | --- | --- |
| Air Recon | 1 | - | new |
| Me.109 Straffing Run | 2 | Air Recon | its vehicle, with the doctrine alone |
| Research: Pz.Kpfw. IV Ausf. F2 (Sd.Kfz. 161/1) | 1 | - | its vehicle, with the doctrine alone |
| Research: Pz.Kpfw. V Panther (Sd.Kfz. 171) | 4 | Research: Pz.Kpfw. IV Ausf. F2 (Sd.Kfz. 161/1) | its vehicle, with the doctrine alone |
| Stuka Bomber Plane | 2 | Air Recon | new |
| Sabotage | 1 | FjR 5 Fallschirmjaegers | new |
| FjR 5 Fallschirmjaegers | 2 | - | new |
| Support Equipment | 2 | FjR 5 Fallschirmjaegers | new |
| Henschel Airstrike | 3 | Stuka Bomber Plane | new |
| Special Defensive Training | 2 | Fallshirmjäger-Lehr-Battalion Command Squad | new |
| Fallshirmjäger-Lehr-Battalion Command Squad | 2 | - | new |
| Veterancy Training | 3 | Fallshirmjäger-Lehr-Battalion Command Squad | new |
| Flak 36 88mm Cannon | 2 | Butterfly Bombs | a stock node of the name |
| Butterfly Bombs | 1 | Gebirgsjaegers | a stock node of the name |
| Gebirgsjaegers | 1 | FPB 3 Luftlande Pioneers | new |
| FPB 3 Luftlande Pioneers | 1 | - | new |

**Scorched Earth**: 30 points for all 16 (stock: 6 nodes, 12 points: Booby Trap Building, Roadblocks, Booby Trap Strategic Point, Scorched Earth, Sector Artillery, Hummel Self-Propelled Artillery).

| Node | Points | After | In Hedgefire now |
| --- | --- | --- | --- |
| M4A3 Sherman 76(W) "Beutepanzer" | 2 | Research: Pz.Kpfw. IV Ausf. F2 (Sd.Kfz. 161/1) | new |
| Research: Pz.Kpfw. IV Ausf. F2 (Sd.Kfz. 161/1) | 1 | Research: Jagdpanzer "Hetzer" / Jagdpanzer IV/48 | its vehicle, with the doctrine alone |
| Research: Jagdpanzer "Hetzer" / Jagdpanzer IV/48 | 1 | - | its vehicle, with the doctrine alone |
| Elefant/Nashorn | 4 | Research: Jagdpanzer "Hetzer" / Jagdpanzer IV/48 | its vehicle, with the doctrine alone |
| Minelayer | 1 | - | new |
| Sd.Kfz. 253 Light Observation Half-track | 2 | - | its vehicle, with the doctrine alone |
| Firestorm | 1 | Incendiary Weapons, Sd.Kfz. 253 Light Observation Half-track | new |
| Booby Traps | 2 | - | new |
| 120mm s.GrW 42 Heavy Mortar Bunker | 3 | Minelayer | new |
| Hotchkiss Artillery Support | 2 | Sd.Kfz. 253 Light Observation Half-track | new |
| Incendiary Weapons | 2 | - | its vehicle, with the doctrine alone |
| Sabotage Squad | 2 | Booby Traps | new |
| Heavy Ammunition Carrier | 1 | Hummel Self-Propelled Artillery | new |
| Hummel Self-Propelled Artillery | 2 | Hotchkiss Artillery Support | a stock node of the name |
| Ammunition Supply | 2 | Incendiary Weapons | new |
| Scorched Earth | 2 | Sabotage Squad | a stock node of the name |

**Tank Hunter**: 30 points for all 16 (stock: 6 nodes, 15 points: Teller Mines, Tank Awareness, Hetzer Tank, APCR Rounds, Double Infantry AT Efforts, Jagdpanther Tank Destroyer).

The vehicles in this test are factory purchases. A headquarters alone gave the computer no way to build one despite owning all the nodes.
The Tank Hunter case now supplies a Panzer-Jaeger Kommand and vehicle capacity. The computer must buy the unlock and obtain an actual vehicle.
Run `20261230T015744Z` recorded two Hetzers, at 93 and 336 game seconds, with all 16 nodes bought. Spending munitions cannot satisfy this check.

| Node | Points | After | In Hedgefire now |
| --- | --- | --- | --- |
| Research: Jagdpanzer/ Panzer IV | 3 | - | its vehicle, with the doctrine alone |
| Research: Jagdpanzer IV/70 / Tiger I | 2 | Research: Jagdpanzer/ Panzer IV | its vehicle, with the doctrine alone |
| Research: Jagdpanther / Panther | 3 | Research: Jagdpanzer IV/70 / Tiger I | its vehicle, with the doctrine alone |
| Research: Jagdpanzer VI Jagdtiger / Kingtiger | 4 | Research: Jagdpanther / Panther | its vehicle, with the doctrine alone |
| Panzer Reserves | 2 | - | new |
| Marking Targets | 1 | - | new |
| Infantry-vehicle advance training | 1 | - | new |
| Combined tank advance | 1 | Infantry-vehicle advance training | new |
| Experienced Tank Crews | 2 | Panzer Reserves | new |
| Beobachtungspanzer IV Ausf. J | 1 | Indirect Fire Support For Light Vehicles | its vehicle, with the doctrine alone |
| Improved training | 1 | Infantry mobilization | new |
| Infantry mobilization | 1 | - | new |
| Logistic Kompanie Vehicle Supply | 1 | - | new |
| Indirect Fire Support For Light Vehicles | 2 | Logistic Kompanie Vehicle Supply | new |
| Panzerhaubitze II "Wespe" (Sd.Kfz. 124) | 2 | Indirect Fire Support For Light Vehicles | its vehicle, with the doctrine alone |
| Double Infantry AT Efforts | 3 | - | a stock node of the name |
