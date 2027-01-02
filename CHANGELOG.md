# Changelog

What Hedgefire changes in Company of Heroes: Tales of Valor 2.602, by release. Every line says since when the change is built and which page holds its details.

- **Numbers** are `MAJOR.MINOR.PATCH`: PATCH for mended bugs alone, MINOR for anything new or changed in play, MAJOR for a new generation of the mod. The launcher and the mod share the number, and only equal
  releases meet in a match.
- **Finished work** adds its line under *Unreleased* in the same commit: *Added*, *Changed*, *Fixed* or *Removed*. *Highlights* are what the launcher and the release page show: at most eight lines of about 40 characters.
- `scripts/release.py` turns *Unreleased* into the next release ([docs/release.md](docs/release.md)).

## Unreleased

### Highlights

### Added

### Changed

### Fixed

### Removed

## 1.2.0 - 2027-01-02

### Highlights

- Pan with WASD, use Alt for orders
- New intro film of a town under siege
- Corrected sight for veteran units
- Injured squads rally at active points
- Upgrade squads inside Stonewall buildings
- Infantry waves exclude enemy vehicles
- Less artillery near Stonewall bases
- Smaller updates across missed releases

### Added

- 2027-01-01: The release build includes the configured support panel and checks its address before publication. [Launcher](docs/release.md#optional-support-panel)

- 2027-01-01: Pan with WASD or the arrow keys. Use Alt with the same letter for existing orders such as Attack and Unload. [Camera controls](docs/camera-zoom.md#panning-in-a-match)

- 2026-12-31: Stonewall shows squad levels in buildings and the bottom panel. Select an occupant to spend its points without leaving. [Levels](docs/stonewall.md#the-levels)

- 2026-12-31: The optional launcher support panel shows the network and a locally generated address QR alongside the copy button. [Launcher](docs/release.md#optional-support-panel)

### Changed

- 2026-12-31: With Company Commanders off, kills show their usual floating XP without granting command points. [Game options](docs/game-options.md)

- 2026-12-31: A new 15-second intro film shows the siege of a Norman town, in the colours of the menu and loading pictures. [Intro](docs/intro.md)

- 2026-12-30: The launcher reuses cached files when skipping releases and asks before falling back to a full download. [Updates](docs/release.md#updating-after-missed-releases)

- 2026-12-30: Infantry attacks use only foot soldiers and team weapons through the final wave, including events, missions and bosses. [Stonewall](docs/stonewall.md)

### Fixed

- 2027-01-02: The Panzer Elite test now unlocks Combined Advance, checks the stopped half-track and uses consistent ground for the gun and tank. [AI orders](docs/ai-usage.md)

- 2027-01-02: Release tests find spare construction sites, wait for retreating crews to stop and record individual attack distances and AI purchase options. [Runtime testing](docs/runtime-testing.md#diagnosing-individual-assertions-on-the-120-build)

- 2027-01-02: The release test checks both Rapid Shots and the last Stonewall rank text after the catalogue grew. [English text](docs/release.md#other-languages)

- 2027-01-02: A successful LAN retry can no longer hide a peer crash or synchronization failure from the release checks. [Release checks](docs/release.md#the-tests)

- 2027-01-01: Draft installer checks preserve the player's uninstall entry in Windows Settings. [Release checks](docs/release.md)

- 2027-01-01: Draft installer checks restore the player's Desktop and Start Menu shortcuts before testing the game. [Release checks](docs/release.md)

- 2027-01-01: The automatic intro check waits for the game window and follows the film through its title, even after a slow start. [Intro](docs/intro.md#checking-it)

- 2027-01-01: A LAN test closes both of its games even when the first takes long to end. [Runtime testing](docs/runtime-testing.md#the-lan-match)

- 2026-12-31: The intro's quiet passages stay quiet, and the lowest rows of its picture no longer freeze while it plays. [Intro](docs/intro.md)

- 2026-12-30: Weapon purchases use a delivery effect and no longer carry the voice codes of the temporary unit. [Weapon production](docs/weapon-production.md)

- 2026-12-30: Isolated tests can start again after a LAN test removes their shared library. [Runtime testing](docs/runtime-testing.md)

- 2026-12-30: Stonewall plays the original spoken warning once when each wave begins. [Stonewall](docs/stonewall.md)

- 2026-12-30: The Grw. 36 mortar and MG42 teams in Stonewall show their own portraits when selected. [Stonewall](docs/stonewall.md)

- 2026-12-30: Stonewall disables the two unavailable building tabs and shortcuts. Rifle grenades still work without a visible support building. [Stonewall](docs/stonewall.md)

- 2026-12-30: Stonewall level badges leave space for the squad's equipped weapon, including at two-digit levels. [Stonewall](docs/stonewall.md)

- 2026-12-30: The intro test now honors the sound option and records actual frame times while the game loads. [Intro](docs/intro.md)

- 2026-12-30: Enemy batteries fire less often and avoid targeting the town centre and the four headquarters areas. [Stonewall](docs/stonewall.md)

- 2026-12-30: The US defence test now checks each finished structure without letting unrelated purchases take up the available sites. [AI defences](docs/ai-usage.md)
- 2026-12-30: Five-star tanks and machine guns keep a fixed 20 m bonus while stationary. Rank bonuses apply to base sight. [Veterancy](docs/veterancy.md)
- 2026-12-30: US sniper sight now rises from 65 m to 66 m at the first star and 70 m at the fifth. A living Spotter extends it to 110 m. [Sniper spotter](docs/sniper-spotter.md)
- 2026-12-30: Corrected the sight checks for troops in houses and half-tracks. Only buildings grant the garrison bonus. [Garrison occupants](docs/garrison-occupants.md)
- 2026-12-30: Computer squads now skip the officer retreat order when a designated retreat point is active. [AI orders](docs/ai-usage.md)
- 2026-12-30: Corrected Panzer Elite tests for the fixed Flakvierling, doctrine requirements for point traps and switching command pages. [AI orders](docs/ai-usage.md)
- 2026-12-30: Infantry Only now blocks direct construction of restricted British guns. Exhausted reserves also stop newly ordered crewed defences and squad call-ins. Existing queue entries can finish. [Game options](docs/game-options.md)
- 2026-12-30: The Tank Hunter test now supplies a factory and checks that the AI buys an unlocked vehicle. [Company commanders](docs/company-commanders.md)
- 2026-12-30: Stonewall engineers and tanks try another approach when they get stuck returning to their posts. [Computer teammates](docs/stonewall.md#computer-teammates)
- 2026-12-30: Restored the local board after the restart and recorded missing release steps and test evidence. [Board workflow](docs/board.md#how-it-is-used-here)
- 2026-12-29: The Wehrmacht emplacement test gives the Pak 38 and Pak 40 a clear firing lane after the smaller nests. Both guns already hit tanks in range. [Runtime testing](docs/runtime-testing.md#emplacement-fire)

### Removed

## 1.1.1 - 2027-01-01

Released on [GitHub](https://github.com/AlynGo-Org/Hedgefire/releases/tag/v1.1.1) with the [installer checksum and test results](docs/release.md#results-for-111).

### Highlights

- Fixed: sync errors with computer players
- Everyone in a match needs 1.1.1

### Added

### Changed

### Fixed

- 2026-12-31: Network matches with computer players no longer end with a sync error when a computer buys a weapon at its shop. [Weapon production](docs/weapon-production.md#8-the-ai)

### Removed

## 1.1.0 - 2026-12-29

Released on [GitHub](https://github.com/AlynGo-Org/Hedgefire/releases/tag/v1.1.0) with the [installer checksum and test results](docs/release.md#results-for-110).
The Windows check now waits for RustDesk startup and confirms sustained removal. The tagged installer remains unchanged.

### Highlights

- Stonewall anew: five maps, 66 units a side
- Tanks, guns and squads of Blitzkrieg
- New commander trees for all four armies
- Five veterancy stars, and levels up to 99
- Buildings make weapons any squad can take
- 86 more maps
- Play with friends through RustDesk
- Finds your game and keeps itself up to date

### Added

- A separate Windows check tests the optional installer and confirms its service is registered before testing removal (2026-12-28, [release](docs/release.md#hosted-build)).
- The fresh Windows check verifies removal of the optional RustDesk executable and service after its own uninstaller exits (2026-12-28, [release](docs/release.md#hosted-build)).
- The publisher checks the update feed against the draft packages and rechecks the local and remote hashes after the skirmish (2026-12-28, [release](docs/release.md)).
- Packaging and cleanup tests now compare resolved Windows temporary paths on the hosted runner (2026-12-28, [release](docs/release.md)).
- The release checks now exercise both Panzergrenadier pages, give the US AI time for all four defence phases and record the outstanding gameplay findings from 429 cases (2026-12-28, [runtime testing](docs/runtime-testing.md), [release](docs/release.md#results-for-110)).
- The Sector Propaganda case now waits for the shared cooldown before calling the next level (2026-12-28, [runtime testing](docs/runtime-testing.md)).
- Release cases now use the airborne weapon timer, the current grenade and rifle pages, a British tank in the AI production test and a target beyond the stationary tank's sight in all four commander tests (2026-12-28, [runtime testing](docs/runtime-testing.md)).
- The Spotter test now checks the purchase next to HQ and away from it. The release checks distinguish the requested Stonewall stop from a crash and verify the exit of the draft game (2026-12-28, [runtime testing](docs/runtime-testing.md), [release](docs/release.md)).
- The release review links the observed AI, gun crew and sight issues to the two original match reports for each case and to player-facing notes (2026-12-28, [release](docs/release.md)).
- The British team test now selects the required artillery doctrine before buying the 4.2-inch mortar (2026-12-28, [runtime testing](docs/runtime-testing.md)).

- Release notes can report a reviewed AI order failure only after both matches finish normally and the saved checks and board entries agree (2026-12-28, [release](docs/release.md)).

- The setup includes the missing Blitzkrieg gun mount and smoke object. Seven maps use stock scenery where the originals were unavailable, including grass in place of snow on Dubna and Kiev (2026-12-27, [map imports](docs/map-making.md#maps-by-others)).

- The release tests now press the shop buttons in the game window, exercise the current command pages and check for missing scenery and ground textures (2026-12-27, [runtime testing](docs/runtime-testing.md)).

- The raw-game campaign check now covers the opening of Villers-Bocage, the first objective and a moving Tiger (2026-12-27, [runtime testing](docs/runtime-testing.md#campaign-check)).

- The release checks now keep crash reports separate from reviewed map warnings, carry known issues into the release notes and require proof of update and removal (2026-12-27, [release](docs/release.md)).

- The Windows installer finds a raw game, prepares it on first launch, offers RustDesk from Friends and restores the original executable on removal. An update can be postponed (2026-12-27, [release](docs/release.md)).
- Resumable release tests now use the actual launcher in disposable game folders. The launcher checks both game patches and the optional installer before use (2026-12-27, [release](docs/release.md)).
- The local cleanup preview and pre-push check cover old test data and personal identifiers in earlier file versions (2026-12-27, [development](docs/development.md)).
- Map imports check for missing overviews. Gazala RR uses the matching Gazala terrain previews and keeps its original scenario. Four-seat test matches now use two teams (2026-12-27, [runtime testing](docs/runtime-testing.md)).

- Stonewall, the Operations mode, anew: five maps (Boucamps, Urban Battle, Dawnville, The Castle War in winter, Central Island), 66 units a side from both armies of the side in one headquarters, waves composed of about 50 kinds of enemy squads, a boss every fourth wave, events, missions, rewards, roles, a reconnaissance flight and a relief column; health and damage exactly as in a normal match, but for what a unit earns by its levels (2026-12-26, [stonewall](docs/stonewall.md))
- The Stonewall headquarters' first page sells upgrades only, nine of them with steps (capacity, supply line, four that open units, arsenal, drill school, field services); units are bought in two menus of four pages, with pictures that tell a menu, an upgrade, a role and a unit apart (2026-12-26, [stonewall](docs/stonewall.md#the-headquarters))
- Every unit in Stonewall grows by its own experience to level 99, a person's and a computer's: a point every third level for Weapons, Armor, Speed or Skill, what the five stars give at levels 5 to 40, and three gifts after them. The level stands in a shield under the unit's sign, with a star for each of those five steps and a rim of steel, bronze, silver or gold (2026-12-26, [stonewall](docs/stonewall.md#the-levels))
- Stonewall's settings stand in the lobby (waves, ending, attacks, enemies, preparation, base and extra income, events and missions), and a computer can take a free place on the players' side, or that of a person whose connection ends; he defends by a plan: posts at the entrances of the coming wave, help where a place is attacked, weak squads back in time, units by what comes (2026-12-26, [stonewall](docs/stonewall.md#how-a-match-goes), [game-options](docs/game-options.md#the-stonewall-rows))
- Blitzkrieg's officers: the US Ranger Captain, the Terror Doctrine's Officer and the Panzer Elite's Hauptsturmführer with their guards, and new powers for the stock Officer, Captain and Lieutenant: stronger infantry within 40 m (more with rank), squads and fire they call, a retreat point they set for 50 munitions (2026-12-24, [officers-and-retreat-points](docs/officers-and-retreat-points.md#as-built-2026-12-24))
- Every infantry squad can gather at its officer, or at the retreat point while one stands, by an order of its own on its card; the Retreat button still leads to the nearest place that reinforces (2026-12-24, [officers-and-retreat-points](docs/officers-and-retreat-points.md#as-built-2026-12-24))
- A converted house makes Blitzkrieg's longer lists on two pages (infantry; guns, jeeps and the Ranger Captain), and the Panzer Elite convert one too, beside their medical house; the 57 mm, the Wehrmacht's mortar and its Pak 38 are back in it, gone since 2026-12-09 (2026-12-24, [officers-and-retreat-points](docs/officers-and-retreat-points.md#as-built-2026-12-24))
- The Airborne Company converts a house to a headquarters of its own and builds the forward Airborne HQ; the British Lieutenant and Captain call an HQ glider that makes squads and guns; all of them reinforce, and draw retreating squads (2026-12-24, [officers-and-retreat-points](docs/officers-and-retreat-points.md#as-built-2026-12-24))
- The AI makes an officer and uses him: he follows a fight, sets a retreat point where his hurt squads gather, and calls his squad (the Riflemen, the Heavy Weapon Squad, the Brandenburgers), the HQ glider and, once he is a veteran, his plane (the Commando Captain's Typhoon, the Luftwaffe command squad's Stuka) (2026-12-24, [ai-usage](docs/ai-usage.md#the-orders-that-were-off))
- The Airborne Company's armour-piercing ammunition for the P-47s (Supply Yard) and the strafing run it opens (2026-12-24, [blitzkrieg-remaining](docs/blitzkrieg-remaining.md#as-built-2026-12-23-2))
- Blitzkrieg's defences beside the stock ones, on the stock scale: the 101st Airborne Engineers' machine gun, quad .50 and trench, the US Teller mine; the British open Bofors, open 25-pounder and road blocks; the Wehrmacht MG42 emplacement, slit trench, Triage Center, Stock Mine, 20 mm flak open and emplaced, and the 251 half-track's emplaced Pak 38, Pak 40, Pak 43 and le.IG 18; the Panzer Elite trenches, MG42 and Flakvierling emplacements, and the Bergetiger as a builder; the Sappers, the SAS and the Assault Pioneers build more of the stock defences (2026-12-23, [blitzkrieg-remaining](docs/blitzkrieg-remaining.md#as-built-2026-12-23-1))
- The stock 88s, 105 mm howitzer, 25-pounder, Bofors, 17-pounder and Flakvierling carry Blitzkrieg's orders: PzGr. 40, high explosive and HEAT rounds, an artillery salvo, aimed and direct fire, smoke, anti-aircraft cover (2026-12-23, [blitzkrieg-remaining](docs/blitzkrieg-remaining.md#as-built-2026-12-23-1))
- Twenty-two of Blitzkrieg's researches in the four armies' buildings: medical supplies for the HQ sector, repair engineers in the tank buildings, the US fuel supply, Level 3 Production, sandbags, M6A3C bazookas and cheaper weapons, the British munition supply and Littlejohn adaptors, the Wehrmacht's demolitions, bigger Volkssturm squads and fortified base, the Panzer Elite's cheaper air strikes (2026-12-23, [blitzkrieg-remaining](docs/blitzkrieg-remaining.md#as-built-2026-12-23-2))
- Sixteen of Blitzkrieg's infantry squads in the four armies' buildings, on the stock scale: the US Recon Troop, Anti-Tank Squad and Repair Engineer Team; the British Boys rifle team, Assault Squad, Anti-Tank Squad, walking Vickers team, 6-pounder and 17-pounder; the Wehrmacht Aufklärer, Panzerjäger and Light Anti-Tank Squad; the Panzer Elite MG42 team, Assault Pioneers, Tank Hunter Panzer Grenadiers and sniper (2026-12-23, [blitzkrieg-remaining](docs/blitzkrieg-remaining.md#as-built-2026-12-23))
- The AI fires the pinning bursts of its squads' machine guns and rifles (BAR, Johnson gun, MG34, MG42) and the scoped StG44's aimed shot (2026-12-22, [ai-usage](docs/ai-usage.md))
- Blitzkrieg's unit types and shared timers are known to the game: Sturmangriff and the Panzer Elite vehicles' auras strengthen the infantry around them, munitions vehicles make the mortars' and the Hummel's barrages cheaper, and orders of one kind (the Nebelwerfer's barrages, the propaganda, the weapon paradrops, the Victor Target calls) recharge together, as in Blitzkrieg (2026-12-22, [blitzkrieg-architecture](docs/blitzkrieg-architecture.md#measured-in-game))
- The stock infantry carries Blitzkrieg's orders, packages and always-on mechanics, with its own health, weapons and prices: Sprint and Hold Position; the US rifle grenades (high explosive, smoke, hollow charge), BAR and Grease Gun packages, the airborne's Garands, Thompsons and Johnson gun with its pinning burst, the Rangers' stun grenade; the British section's hand and rifle grenades, the Sappers' flamethrower, the officers' binoculars; the Wehrmacht's magnetic mine, incendiary and fragmentation grenades, Brandflasche, MP44, G43, MP40 and MG34 packages with their pinning bursts, the Knight's Cross Holders' scoped StG44; the Panzer Elite's grenades, the Tank Busters' magnetic mine, Panzerfaust 100 and ambush; the snipers' rapid shots, hold fire, medical kit and Evasive Action, and camouflage by themselves in cover instead of a button; the machine guns' ambush and fire modes, the mortars' creeping barrage. A man standing still sees 20 m farther, squads bunched in the open are hit harder. The command card has Blitzkrieg's second page ("Special Abilities") and its build menu one cell further. Also: the squads copied from Blitzkrieg can both build and hold their position (Hold Position covered the build menu), and the copied Wehrmacht squads can sprint (the order waited for Panzer Elite research) (2026-12-22, [blitzkrieg-remaining](docs/blitzkrieg-remaining.md#as-built-2026-12-22))
- The stock tanks carry Blitzkrieg's orders, rounds and always-on mechanics, as the copied tanks beside them do, with their own armour, guns, prices and speeds: direct fire on every tank; the US Sherman's high explosive rounds, machine gun suppression and smoke, the M10's HVAP and APHE shots, smoke shell and bulldozer, the Pershing's and Hellcat's high explosive rounds and the Hellcat's stun shot; the British Firefly's APDS and high explosive rounds and track-link armour, the Stuart's high explosive rounds, the Cromwell's anti-infantry fire; the Wehrmacht's PzGr. 40 and high explosive shots, the Panther's smoke and skirts, the StuG's skirts, the Ostwind's high explosive and anti-aircraft fire; the Panzer Elite Hetzer's suppression, hollow charge and PzGr. 40 shots, the Marder's PzGr. 40 and high explosive shots, the Wirbelwind's high explosive and anti-aircraft fire, the Hummel's FES barrage; the accuracy penalty on the move and infantry cover behind a tank; the Tiger reinforces infantry within 15 m. The rounds are bought within 25 m of the army's vehicle buildings (the US motor pools, the Wehrmacht support buildings, the Panzer Elite kommands; for the British the Royal Commandos' Tetrarch glider), which give that support now, so that the copied tanks' round upgrades can be bought too (2026-12-18, [blitzkrieg-remaining](docs/blitzkrieg-remaining.md#as-built-2026-12-18))
- Blitzkrieg's three Panzer Elite Company Commander trees, 16 nodes each, with what they open: the recon plane, the Me 109 strafing run, the Stuka, the Henschel, the FjR 5 Fallschirmjaeger, the Lehr command squad, the Gebirgsjaeger and the Luftlande Pioneers by parachute, who build the 88 mm emplacement, the Flakvierling and their mines, the HQ's and their butterfly bombs; the two captured Shermans, Firestorm, the Sabotage Squad, the Hummel barrage, Ammunition Supply, the 120 mm heavy mortar bunker, the Panzergrenadiers' booby traps, incendiary grenade and flamethrower, the Hotchkiss's incendiary rockets; experienced crews, cheaper tanks and Panzergrenadiers, marked targets, thrown mines and two anti-tank grenades, the Schwimmwagen's mines; the Panzer Elite's vehicles open with their own nodes, as in Blitzkrieg. The AI buys the trees, calls what they bring and drops the HQ's butterfly bombs. Also: Blitzkrieg's construction types come with the copies that name them (the Gebirgsjaeger's and the sabotage squad's mines, the 101st's M2 mine), a node's discount keeps Blitzkrieg's share of the price (2026-12-18, [company-commanders](docs/company-commanders.md#as-built-panzer-elite-2026-12-18))
- Blitzkrieg's three Wehrmacht Company Commander trees, 16 nodes each, with what they open: the 88 mm and 105 mm emplacements, the 105 mm howitzer, the Pantherturm, the Teller mine and the S-mine, the heavy medic and repair bunkers, observation bunkers and cheaper bunkers, Pioneers with MP40s, the officer's Feuerleit barrage, the 150 mm Hummel barrage; the Stormtrooper calls and the Quarters' Stormtroopers, Combat Support, the Panther G Ace, the Stuka, tanks that take points, the HQ's Manpower Blitz and Fuel Supplies; the Tiger Ace group, the 280 mm rockets, Sector Propaganda and the Propaganda War by phase, conscription, the Volkssturm with MP40s and Panzerfaust, the officer's binoculars and shout, Tigerphobia, zeal; the StuG IV and the Panther now wait for their nodes, as in Blitzkrieg. The AI buys the trees, calls what they bring and gives the HQ's supply orders. Also: the stock tanks and the British Staghound and SAS jeep take points after their node (they had no extension for it), a call's budget follows the stock prices, the Stuka's bomb keeps its reach (2026-12-18, [company-commanders](docs/company-commanders.md#as-built-wehrmacht-2026-12-18))
- Blitzkrieg's three British Company Commander trees, 16 nodes each, with what they open: the Commando glider that makes squads where it lands (Sten and Lee-Enfield Commandos, sniper, PIATs, mortar, Vickers, Captain) and the Field Support Truck's switches for what it lands with, the HQ glider's Tetrarchs, SAS jeep and guns, the SAS Paratroopers, the recon Typhoon and its three attacks, the Royal Engineer Sappers and their glider, two Canadian M4A3(76)W, the Crocodile Ace, the Canadian Infantry, the Artillery Spotter, the heavy 4.5-inch barrage, Conceal Deployment, the airburst salvo. The Firefly, the 4.2-inch mortar team and the Captain's Victor Target wait for their node, as in Blitzkrieg (2026-12-17, [company-commanders](docs/company-commanders.md#as-built-british-2026-12-17))
- The AI plays with what Hedgefire adds, in every army: it makes more kinds of units (the US 31 of 52 in a test game of 25 minutes, the British 26 of 50 instead of 10), opens its other production buildings sooner, builds the new emplacements and trenches, and gives its squads the orders neither the stock game nor Blitzkrieg lets an AI give: ambushes, firing and hull-down positions, the new barrages, marks, aimed shots and smoke, drops called by its paratroopers, traps at its points, officers and carriers that follow a squad, Tank Commanders who board a tank. Each order is paid and recharged as a player's. Skirmish and LAN; the campaign's AI keeps its missions (2026-12-17, [ai-usage](docs/ai-usage.md))
- Blitzkrieg's Company Commander trees, the US first: 16 nodes a company instead of 6, 30 command points at Blitzkrieg's pace, with what they open (the CQB squad, the Ranger truck, the 82nd, the 101st's HQ and Observation Squads with their own drops, Combat Engineers, the Pershing Ace, the Super Pershing, P-47 bombs and rockets, the Long Tom barrage, the 76 mm, 105 mm, 107 mm and .50 cal emplacements, slit trenches, the fortified observation post); a vehicle opens with its own node, the M10 and the Crocodile too (2026-12-17, [company-commanders](docs/company-commanders.md))
- Blitzkrieg's Tank Commander: one man (220 manpower, two at most) made in the US Barracks, the British Field Support truck, the Wehrmacht Sturm Armory and the Panzer Elite Kampfgruppe Kompanie, who boards any tank, stock or new: it sees 15 m farther, and as he earns ranks from its kills it reloads faster, aims better and takes less damage; a US tank can call a howitzer strike with him (Armor Company). The Command Tank and the Panzer Elite squads also learn from Blitzkrieg's vehicles as from stock ones (2026-12-16, [tank-commander](docs/tank-commander.md))
- Every weapon the shops sell lies on the ground as itself: the Thompson, M3 and Sten lay alike, the flamethrowers as rifles, the .50 cal as a .30 cal (19 models of their own; the Boys rifle and the heavy MG42 too, also when a dead soldier drops them), and a weapon a shop or a Drop button lays always lies flat instead of standing on its end on uneven ground (2026-12-16, [weapon-production](docs/weapon-production.md#4-new-ground-versions))
- Blitzkrieg's US vehicles are made in the Motor Pool, the Tank Depot and the HQ, where and with the conditions Blitzkrieg makes them (its doctrine gates, its research sold in the same buildings, its reward medals for the M24 and the M36B1, a doctrine standing for each of its commander tree nodes), copied into Hedgefire with their models, crews, effects, sounds and icons on the stock scale: the Calliope, .50 cal, recoilless and armoured jeeps, the WC54 ambulance, the M20 utility and command cars, the M15A1, M16 and M21 half-tracks, the T48 and the Autocar 75 mm, the Stuart, M24 Chaffee and M8 Scott, the M4A3, M4A3E8, M4A3E2 75 mm and 76 mm Jumbos and Sherman 105, the M7 Priest, the M36 and M36B1 Jacksons, the CCKW ammunition truck, and Blitzkrieg's own Pershing and Hellcat; the jeep and the CCKW truck are made in the HQ too, both once a Barracks stands, as in Blitzkrieg. The Motor Pool and the Tank Depot have Blitzkrieg's submenu for what their main page cannot hold (2026-12-09, [blitzkrieg-vehicles](docs/blitzkrieg-vehicles.md#as-built-2026-12-09))
- Blitzkrieg's British vehicles are made in the HQ truck, the Field Support truck and the Armoured Command truck, where and with the conditions Blitzkrieg makes them (its doctrine gates, the officers each needs, its reward medals for the Wasp, the C15TA armoured truck and the Tetrarch CS, a doctrine standing for each of its own commander tree nodes), copied into Hedgefire with their models, crews, effects, sounds and icons on the stock scale: the C15TA ambulance and armoured truck, the Daimler scout and armoured cars, the Wasp and the Royal Engineers' repair carrier, the Stuart recce, the Tetrarch and Tetrarch CS, the British T48, Autocar, M16 and M21, the Crusader AA, the Sherman V, the M10 Achilles, the Comet, the Churchill Mk VI, Mk VII, 95 mm and Blitzkrieg's buildable Churchill, and Blitzkrieg's own Kangaroo, Staghound and AVRE (the stock ones keep their reward and call-in). Each truck has Blitzkrieg's submenu; on the HQ truck it and the weapon shop's pages never show together (2026-12-10, [blitzkrieg-vehicles](docs/blitzkrieg-vehicles.md#as-built-british-2026-12-10))
- Blitzkrieg's Wehrmacht vehicles are made in the HQ, the Krieg Barracks, the Sturm Armory and the Panzer Command, where and with the conditions Blitzkrieg makes them (its Defense, Blitzkrieg and Terror doctrine gates, the stock phases, its heavy tank research sold in the Panzer Command, its reward medals for the 234/3, the Pak 40 half-track, the StuPa IV and the Tiger, a doctrine standing for each of its commander tree nodes), copied into Hedgefire with their models, crews, effects, sounds and icons on the stock scale: the Opel Blitz and the HQ's own motorcycle and Schwimmwagen; the Sd.Kfz. 251 with Flak 38, Pak 36, KwK 37, Pak 40, Panzerbüchse 41, mortar and stormtroopers, the Sd.Kfz. 11, the 250/9, the 234/3 and 234 Puma, the Panzerwerfer 42, the Flakpanzer 38 and Blitzkrieg's flame and Stuka half-tracks and 234; the Panzer III N, the Panzer IV E, H, J and command tank, the StuG III and late StuG IV, the Jagdpanzer IV/48 and IV/70, the Möbelwagen, the Grille, the Nashorn and Blitzkrieg's Panzer IV, Ostwind and StuG IV; the Panther D, the late Tiger, the Sturmtiger, the StuPa IV and Blitzkrieg's Tiger and Tiger aces. The Krieg Barracks keeps Blitzkrieg's submenu, and the Sturm Armory gets one: Blitzkrieg's vehicles on its main page, its stock squads on the second (2026-12-10, [blitzkrieg-vehicles](docs/blitzkrieg-vehicles.md#as-built-wehrmacht-2026-12-10))
- Blitzkrieg's Panzer Elite vehicles are made in the HQ, the Logistik Kompanie, the Panzer Artillerie Kommand and the Panzerjäger Kommand, where and with the conditions Blitzkrieg makes them (its Scorched Earth, Tank Hunter and Luftwaffe doctrine gates, the stock light and heavy arms upgrades, its Logistik Kompanie research sold there, its nine reward medals, a doctrine standing for each of its commander tree nodes), copied into Hedgefire with their models, crews, effects, sounds and icons on the stock scale: the recon motorcycle and the Flak 38 Opel Blitz; the 250 family (the 250/8, 250/9, Blitzkrieg's 250, 250 mortar and 250 Pak half-tracks), the 251 ambulance, the 253 observation half-track, the 221 with the Panzerbüchse 41, the 222, the 234/4 and the Hotchkiss; the Panzer III N, the Panzer IV G, J, observation and Tank Hunter versions, Blitzkrieg's armed Panzer IV and short Panzer IV, the Panthers D and G, the Tiger, the late Tiger and both Tiger aces, the Wirbelwind, the Wespe, the Marder III and the Geschützwagen; the Hetzer and Flammhetzer, the Jagdpanzer IV/48 and IV/70, the Jagdpanther, the Jagdtiger, the Nashorn and the Ferdinand. The Logistik Kompanie keeps the weapon shop's pages beside Blitzkrieg's submenu (never shown together, its own buttons on the main page, its vehicles hidden on a shop page), and both Kommands get a submenu: Blitzkrieg's vehicles on the main page, their stock squads on the second (2026-12-10, [blitzkrieg-vehicles](docs/blitzkrieg-vehicles.md#as-built-panzer-elite-2026-12-10))
- Blitzkrieg's crewed team weapons are made by each army's production buildings (since 2026-12-07; from 2026-12-06 by the weapon shops' heavy weapons page), copied into Hedgefire with their crews, models, sounds and icons, so Blitzkrieg need not be installed: for the US the M1919A4 and M2HB machine guns, the 81 mm mortar, the 37 mm and 76 mm anti-tank guns and the M1A1 pack howitzer; for the British the 2-inch and 4.2-inch mortars, the 75 mm Mle 1897 gun and the M1A1 pack howitzer; for the Wehrmacht the Pak 36, Pak 40 and Pak 43 and the LeIG 18; for the Panzer Elite the 50 mm and 120 mm mortars, the Pak 36 and Pak 40 and the 300 mm Nebelwerfer (Blitzkrieg's Maxson, 107 mm mortar, Flak 38 and Flak 43 are positions their crews cannot move, and stay out). Each costs, takes and needs what its Blitzkrieg squad does, fires on the stock scale (its barrages no farther than its own range; the Nebelwerfer, as the stock one, fires only its barrages, 75 munitions each), loses its gun and flees when one man is left where the gun needs two, is locked under Infantry only when it is a towed gun, and the AI makes one team at a time, an anti-tank gun while its enemy has vehicles (2026-12-06, [blitzkrieg-weapons](docs/blitzkrieg-weapons.md#built-the-team-weapons-2026-12-06))
- The weapon shops sell eleven of Blitzkrieg's hand-held weapons, copied into Hedgefire with their models, sounds and icons, so Blitzkrieg need not be installed: for the US and British the M9 bazooka with M6A3C rockets, the M1919A6 and M1941 Johnson machine guns, the M12 shotgun, the M3 grease gun and the Sten; for the Wehrmacht and Panzer Elite the Panzerbüchse 39 and Granatbüchse 39, the MG34, the StG44 with a ZF4 scope and the G43 with a scope. Each has the range of the stock weapon of its class and Blitzkrieg's differences in damage, accuracy and rate of fire from it; squads pick them up and hold them in their item slots, the six that lie on the ground get Drop buttons, and the AI buys them (2026-12-06, [blitzkrieg-weapons](docs/blitzkrieg-weapons.md#built-the-hand-held-weapons-2026-12-06))
- Blitzkrieg's weapons fire and land with their own effects and sounds: where the 81 mm, 2-inch and 120 mm airburst rounds land (they were silent and invisible), the mortar shells' blast, the 37 mm canister shot and the M5's and Pak 43's firing; and four names Blitzkrieg itself misspells play the sound or effect they meant (the M1919A6's ringout, the 37 mm canister blast, the 81 mm shell's trail) (2026-12-07, [blitzkrieg-weapons](docs/blitzkrieg-weapons.md#built-the-copies-effects-and-sounds-2026-12-07))
- The weapon shops have three pages instead of two: anti-tank weapons, rifles and submachine guns (with the flamethrowers and the rifle grenade), and machine guns (with the BAR); from 2026-12-06 to 2026-12-07 a fourth, heavy weapons, held Blitzkrieg's team weapons. The rifles and machine gun pages open with each army's first unlock step, the anti-tank page with both; the AI chooses among the rifles and machine guns as it did among the infantry weapons (2026-12-06, [weapon-production](docs/weapon-production.md#1-pages))
- The gunners of Blitzkrieg's M1919A4 and M2HB machine gun teams carry their guns, set them up and lie behind them to fire, as in Blitzkrieg; from 2026-12-06 to 2026-12-08 the gun stood alone on its tripod, its gunner beside it, and no gun was carried. The M2HB's gunner also shows the gun he carries, which Blitzkrieg's never did, and both guns show on their tripods after every set-up, which Blitzkrieg's sometimes left hidden (2026-12-08, [blitzkrieg-weapons](docs/blitzkrieg-weapons.md#the-defects-seen-in-the-scene-2026-12-08))
- New Skirmish and LAN lobby options, each on its own and freely combined, for every player and the AI: Population cap (Standard, 150, 200, 250, 350, Unlimited), Income (Normal, Low: half, Double), Infantry only (every vehicle, towed gun, emplacement and vehicle call-in of each army locked; infantry, mortars and machine guns stay), Reserves (100, 200 or 300 infantry soldiers per player for the whole game, a counter in the objectives panel; at zero no infantry is made or reinforced), Company Commanders off (no experience or command points, every doctrine locked); the Victory Point Ticker also offers 750, 1250 and 2500 points (2026-12-06; a choice in the new rows kept since 2026-12-07, [game-options](docs/game-options.md))
- A five-star US sniper can get a spotter: bought in the squad's purchase box while it stands at a reinforcement point of its team (200 manpower; greyed elsewhere), he walks out of that point's building and joins the sniper's squad; if the sniper falls before he arrives, the 200 manpower come back; he can be bought again if he falls. A soldier with binoculars and a carbine, who raises his binoculars while he stands still out of a fight. While he lives the sniper sees 110 m instead of 70, shoots 120 m instead of 100 and hits 25 % more often, and the spotter's Spot shows a point up to 150 m away (from 2026-12-09; 110 m before), in the fog too, for 10 s (recharge 30 s), from where the spotter stands. If the sniper falls, his spotter leaves the battle as a crew's last man does. The AI buys one too (2026-12-06; Revision 2 2026-12-09, [sniper-spotter](docs/sniper-spotter.md))
- A retreating squad runs to the nearest place where it can be reinforced, its own or a teammate's (an HQ, a production building, a British truck while set up, a house converted into a building, a Wehrmacht bunker after the Defensive doctrine's first unlock: since 2026-12-07), instead of always to the HQ, and since 2026-12-07 from the first moment: the path preview and the first steps lead there, with no turn afterwards, and reinforces there (since 2026-12-11 it stops nearer the point, 8 to 16 m from it, inside its radius with room to spare); half-tracks are passed over, and engineers (US Engineers, Pioneers, Royal Engineers) still run to their HQ. Pressing Retreat again keeps the squad going to that point. Skirmish and multiplayer, every army and the AI; campaign missions keep their own retreat points (2026-12-05, [smart-retreat](docs/smart-retreat.md))
- The skirmish AI buys shop weapons too, through the shop's own queue at the same price and time, one at a time, behind the same locks, keeping munitions for its own upgrades and buying anti-tank weapons first while its enemy has vehicles and its anti-tank page is open, an infantry weapon after 3 minutes without one it can pay (harder AIs buy more often); each weapon it makes goes straight to one of its infantry squads with a soldier free to take it (line infantry first, then engineers, the nearest to the shop first), or lies by the shop when none can; at Standard difficulty and above the Wehrmacht AI builds its Kampfkraft Centre without the stock dice roll (2026-12-03, [weapon-production](docs/weapon-production.md#8-the-ai))
- The weapon shops' weapons unlock in two steps per army: the infantry weapons with the first (US Level 1 Production, British Field Support Truck, Wehrmacht Krieg Barracks, Panzer Elite Panzer-Jäger or Panzer Support Kommand) and the anti-tank weapons with the second as well (Level 2 Production, Armor Command Truck, Sturm Armory, Kampfgruppe Kompanie Upgrade). A locked weapon shows greyed out; a building or truck that falls locks its weapons again (2026-12-03, [weapon-production](docs/weapon-production.md#7-locks))
- Four buildings make infantry weapons like units, on two submenu pages (anti-tank and infantry weapons; a button with a right arrow opens a page and the back button returns), and put each finished weapon on the ground in front of themselves for any squad to pick up: the US Supply Yard and the British HQ truck sell the US and British weapons, the Kampfkraft Centre and the Logistik Kompanie the Wehrmacht and Panzer Elite weapons, each at its stock price per weapon (2026-12-02, [weapon-production](docs/weapon-production.md))
- One special weapon per man of the full squad (picked up or bought) for all four armies' infantry; weapon packages can be bought again until the squad is full; a Drop button for each weapon type a squad holds puts those weapons on the ground for any squad to pick up (2026-12-01, [squad-weapons](docs/squad-weapons.md))
- Every squad of men picks weapons up, one per man: the machine gun and mortar crews, the towed guns' crews, the officers and the crews that capture an enemy gun, in all four armies, Blitzkrieg's teams included; a crew keeps serving its gun, carries what it picked up, shows it in its men's hands and has the Drop buttons. A man whose own weapon is a sniper rifle or a flamethrower takes no slot. Not the US sniper squads and the medics (the owner's choice), nor the crews bound to a stationary gun (the British mortar emplacements, the 88 mm Flak, the Bofors and the Flakvierling), who cannot walk to a weapon, nor the campaign's La Fiere paratroopers (2026-12-09, [squad-weapons](docs/squad-weapons.md#as-built-2026-12-09))
- Replacement Depot, a new HQ upgrade for all four armies (150 manpower, 25 fuel, 45 s): squads short of soldiers near the HQ, inside a structure or vehicle too, are reinforced automatically, one soldier at a time, at the normal cost and time (2026-12-01, [base-reinforcement](docs/base-reinforcement.md))
- Squads inside a structure or vehicle can be reinforced wherever they could be reinforced outside, with the game's own Reinforce button, while the hold has room; the new soldiers take their places inside (2026-12-01, [base-reinforcement](docs/base-reinforcement.md))
- Five veterancy ranks instead of three. Each army keeps its way of earning them: the US and the Panzer Elite by combat (the Panzer Elite still choosing a path at each rank), the Wehrmacht by two more Kampfkraft purchases per group, the British only for their Lieutenant and Captain. Ranks 1 to 3 are stock; ranks 4 and 5 are new, harder to reach and strong, and show four and five marks above the heads (Panzer Elite: a fourth and fifth path mark); their buttons show five of the stock diamonds (Kampfkraft) and IV and V in the stock numerals (Panzer Elite paths) (2026-11-26, [veterancy](docs/veterancy.md))
- Every weapon the shops sell shows in the hands of every soldier who holds it: the Lee-Enfield sniper rifle and rifle grenade, the G43, the FG42 and the flamethrowers on every infantry soldier, campaign ones included, and the M1919, .50 cal and MG42 heavy machine guns carried and set up on their tripods, firing with muzzle flash, tracers and sound (stock: these showed only on a few soldiers, and the heavy machine guns vanished once set up and fired unseen) (2026-12-02, [held-weapon-models](docs/held-weapon-models.md))
- A squad holding a Boys anti-tank rifle, an M1919, a .50 cal or an MG42 heavy machine gun shows the weapon's icon in its panel (stock: the Boys rifle showed the BAD UI square in skirmish, the three machine guns none) (2026-12-02, [weapon-production](docs/weapon-production.md#5-buttons-and-strings))
- A soldier holding an M1919, .50 cal or MG42 heavy machine gun is animated as a heavy machine gun team's gunner: he carries it on the march, sets it up, kneels behind it with both hands on it and aims, fires, reloads and idles with the stock gunner's own animations, and lifts it again to move (it stood with the gun at its hip; until 2026-12-03 he knelt beside it, at a right angle, while firing); the gun he sets up is its team weapon's own, on its tripod with its belt (2026-12-02, [held-weapon-models](docs/held-weapon-models.md#the-gunners-motion-tree))
- A 15-second cinematic start-up intro of the hedgerow fighting: the AlynGame mark in embers, P-47s over the bocage, a squad under machine-gun fire, a Sherman breaking through a hedgerow, a Panzer IV firing, and the title over the advancing squad, with an orchestral score (it replaces the unreleased map-to-field intro of 2026-11-22) (2026-11-27, [intro](docs/intro.md))
- Removing the launcher puts the player's own `RelicCOH.exe` back (2026-12-27, [hedgefire-design](docs/hedgefire-design.md#101-install-and-self-update))
- A page of names, in the mod's folder and in the launcher (Settings, Credits): the Blitzkrieg team, the makers of the four Stonewall maps, and what the launcher is built with, whose licences go with it (2026-12-27, [release](docs/release.md#the-names))
- Friends play over the internet with RustDesk as the only tool: the game itself carries its network traffic through RustDesk's tunnels (`Hedgefire\HedgefireNet.dll`, which the game's executable loads), and the launcher's new Friends panel sets them up and opens them. A match on a LAN or over Tailscale goes on as before (2026-12-25, [rustdesk-play](docs/rustdesk-play.md))
- Hedgefire's build of the game's own `RelicCOH.exe`, made from the stock file: version 2.604, the three-minute disconnect grace, and eight option rows in the Skirmish and LAN lobby: the stock three and five for Hedgefire's options (listed only when Hedgefire's engine module is loaded, so the stock game and other mods start as before), in a lobby whose map information is made compact to fit them. The launcher keeps the player's file as `RelicCOH.exe.original`, writes the build and starts it, as `Start-Mod.cmd` does. From 2026-12-06 to 2026-12-07 the build was a separate `HedgefireCOH.exe`, never released (2026-12-06; in `RelicCOH.exe` since 2026-12-07, [game-options](docs/game-options.md#the-executable))
- Hedgefire runs on its own copy of the game's engine module, `Hedgefire\HedgefireMod.dll`, shipped with the mod; the stock `WW2Mod.dll` stays untouched (2026-12-01, [base-reinforcement](docs/base-reinforcement.md))

### Changed

- Two different releases of Hedgefire no longer join one match: a game of another release is not in the list, where before two that differed only in their scripts could meet and fall out of step (2026-12-27, [release](docs/release.md#who-may-join-whom))
- US Engineers, Pioneers and Commandos close to half their weapons' range also when a fight begins within it; at times they stayed 13 to 17 m away, too far for their submachine guns (2026-12-24, [infantry-behaviour](docs/infantry-behaviour.md#when-a-plans-move-runs))
- A weapon its crew serves takes as much of the population cap as it has men: anti-tank guns, howitzers, machine guns, mortars, rocket launchers, flak guns and the emplacements of all four armies, stock and Blitzkrieg's (the 76 mm M5 5 instead of 10, the 75 mm pack howitzer 3 instead of 10, the 88 mm Pak 43 6 instead of 14, the Elite Mortar Section 6 instead of 12) (2026-12-17, [crew-population](docs/crew-population.md))
- A building left with a weapon page or a vehicle submenu open shows its main page when it is selected again; every army (2026-12-16, [menu-reset](docs/menu-reset.md))
- A minesweeper, demolition charges or the expert engineer's wrench takes a man's place as a weapon does: three engineers hold three pieces of gear (2026-12-16, [squad-weapons](docs/squad-weapons.md#1-capacity))
- The weapon shops' buttons are one family in every army: the weapon itself, the upgrade badge on each, no two alike (M1919 and .50 cal, Panzerbüchse and Granatbüchse 39, light and heavy MG42, G43 with and without a sight) (2026-12-16, [weapon-production](docs/weapon-production.md#5-buttons-and-strings))
- No two units a player can make show one icon: the US .50 cal and 81 mm teams and the Elite Mortar Section have drawn ones (calibre or star in the badge), and the US CCKW truck, the British Churchill Mk IV and Mk VI, the Wehrmacht Panzer IV F2 and the Panzer Elite Panther G show their own instead of another vehicle's (2026-12-16, [unit-icons](docs/unit-icons.md))
- Infantry inside a structure (a house, converted or not, an HQ, a bunker, the US machine gun nest, the British slit trench) fight and see with their own range and sight, and 10 % more of both for the height, instead of only as far as the structure itself sees (a house's 50 m cut a five-star sniper's 100 m). Every army; vehicles are not structures (2026-12-16, [garrison-occupants](docs/garrison-occupants.md))
- Every house and every headquarters holds twice the soldiers it did (a house of 6 now takes 12, the US, Wehrmacht and Panzer Elite HQs 24 instead of 12); the number of squads each takes stays (2026-12-16, [garrison-occupants](docs/garrison-occupants.md))
- The US M5 76 mm anti-tank gun reaches 90 m, 1.5 times the stock scale's 60 m, with both its rounds; its sight is unchanged (2026-12-07, [blitzkrieg-weapons](docs/blitzkrieg-weapons.md#built-the-us-76-mm-guns-range-2026-12-07))
- Back is at the bottom-left of every page of every weapon shop, and the British HQ truck shows its Field Support and Armor Command trucks as buttons of their own instead of a build menu, which stayed on its weapon pages (2026-12-07, [weapon-production](docs/weapon-production.md#1-pages))
- The shops make no people: Blitzkrieg's crewed teams are bought in the army's production building of their kind, in their own cells, after both unlock steps and with the building in supply: the US machine guns and 81 mm mortar at the Weapon Support Center, its 37 mm and 76 mm guns and pack howitzer at the Motor Pool; the four British teams at the Field Support truck, set up; the Wehrmacht Paks and LeIG 18 at the Krieg Barracks; the Panzer Elite mortars at the Kampfgruppe Kompanie, Paks at the Panzerjäger Kommand and Nebelwerfer at the Panzer Artillerie Kommand. The AI buys them there (2026-12-07, [blitzkrieg-weapons](docs/blitzkrieg-weapons.md#built-the-teams-in-their-buildings-2026-12-07))
- The Replacement Depot refills short squads at every one of the player's reinforcement points instead of only near the HQ (a Wehrmacht bunker too, after the Defensive doctrine's first unlock: since 2026-12-07), and passes over a team weapon's fleeing last man (2026-12-05, [base-reinforcement](docs/base-reinforcement.md))
- A team weapon's last man is no longer killed when one man cannot work it (mortars, anti-tank guns, howitzers, the Nebelwerfer, the 88, the Bofors and Hedgefire's heavy mortar): he leaves the battle, running under the retreat's protection to the map edge on his own side, where he disappears; his player cannot steer him. A towed gun stays on the field for any squad to crew; a carried mortar is removed, as in the stock game. Every army and the AI (2026-12-05, [crew-flight](docs/crew-flight.md))
- Infantry no longer bound forward in a fight: an attack-move or an attack takes a rifle squad only to where most of its men fire (about 90 % of their range) and into cover nearby, where it holds while the target stays in range; squads armed with submachine guns (US Engineers, Pioneers, Commandos) close to half their weapons' range; an idle squad that is shot at stays where it stands and fires back instead of walking at the shooter (a suppressed one still dives for cover). The AI's squads use the same plans (2026-12-05; idle squads since 2026-12-06, [infantry-behaviour](docs/infantry-behaviour.md))
- An M1919 or .50 cal heavy machine gun held by one soldier sets up in 3 s, as the MG42 and the stock teams' guns (stock items: 1 s and none), keeps its firing direction once set up, and the .50 cal no longer fires on the move (2026-12-02, [held-weapon-models](docs/held-weapon-models.md#calls-made-here-the-owner-may-change-them))
- The Elite Mortar Section is offered only with the Infantry Company doctrine, one section at a time (2026-11-26, [elite-mortar](docs/elite-mortar.md))
- A redesigned Hedgefire title and AlynGame identity, the full Company of Heroes title and a new game icon (2026-11-22, [branding-runtime-fix](docs/branding-runtime-fix.md))
- The campaign-map artwork is back in the front end (2026-11-21, [branding-runtime-fix](docs/branding-runtime-fix.md))
- A release holds the mod in archives, by kind and one for each map, as Blitzkrieg does, instead of nine thousand loose files; the launcher clears away the files and folders of an earlier release (2026-12-27, [release](docs/release.md#the-archives))
- On the development PC the launcher's Play starts the game itself: the kit prepares the mod without a window, and no console window opens (2026-12-07, [hedgefire-design](docs/hedgefire-design.md#104-development-pc))
- The launcher shows another of four pictures at every start, of the family of the menu's and the loading screen's: Americans and a Sherman at a burning hedgerow, British infantry and a Churchill on a canal bridge at dawn, a Wehrmacht sergeant and a Tiger in a burning street, panzergrenadiers and a Panther in an orchard at sunset (2026-12-26 (a single new background 2026-11-27), [hedgefire-design](docs/hedgefire-design.md), section 6)

### Fixed

- Soldiers speak and warnings sound: every Hedgefire match was without a word since 1.0.0, because the mod's module did not name the speech; and a unit speaks with the voice of its own army, also under another army of its side (2026-12-26, [unit-voices](docs/unit-voices.md))
- Engineers with the repair kit repair a large converted house from inside too: in houses of 4x2 and 6x3 the order reached nobody, and the lit Repair button did nothing (2026-12-26, [garrison-repair](docs/garrison-repair.md#houses))
- The experience a kill earns ("+10 xp") still shows on the map once the whole commander tree is bought; the stock game stops showing it (2026-12-17, [company-commanders](docs/company-commanders.md#design-2026-12-17))
- In a game installed in another language the mod's own names and descriptions show, in English, instead of "No Range", and the launcher starts such a game (2026-12-27, [release](docs/release.md#other-languages))

### Removed

- Longer range and sight: snipers x2 (range and sight), machine guns and infantry anti-tank launchers x1.5 (range, crew and carrier sight), tank and tank destroyer guns x2 and anti-tank guns x1.5 (range). They were tests (user decision, 2026-11-26). The feature, its page and its tests are in Git history up to commit `d377837`; the engine facts it measured stay in [blitzkrieg-architecture.md](docs/blitzkrieg-architecture.md) and [runtime-testing.md](docs/runtime-testing.md)

### Mended before the release

Faults of what is new in this release, found and mended before anybody but the owner had it.

- The game no longer closes with an error when a match is left while soldiers who drop their weapon as they die (Volkssturm, Stormtroopers, Panzerjaegers, Rangers, Assault Squads, ...) stand in a house (2026-12-26, [runtime-testing](docs/runtime-testing.md#leaving-a-match-with-soldiers-in-houses-2026-12-26))
- The Panzer Elite's Jagdtiger and Wirbelwind show their sign over the vehicle and in the selection, where an empty shield stood (2026-12-26, [unit-icons](docs/unit-icons.md#icons-the-stock-game-lacks))
- The Operations maps start again under Hedgefire: its AI scripts do not load in the game's Operations module and left Panzerkrieg and Assault black at the first moment (2026-12-26, [stonewall](docs/stonewall.md#the-operations-module))
- The Panzer Elite's 120 mm mortar obeys after its airburst fuze is switched in a fight (Blitzkrieg's own switch pinned the team for good), and the AI uses the fuze (2026-12-24, [blitzkrieg-weapons](docs/blitzkrieg-weapons.md#the-120-mm-mortars-fuze))
- The AI calls in squads, guns and supplies only while it can spare the price and nobody fights the squad that calls; since 2026-12-17 these conditions had no effect (2026-12-25, [ai-usage](docs/ai-usage.md#the-orders-that-were-off))
- A retreat to a reinforcement point ends beside it, 3 to 8 m from its edge, and squads of one or two men no longer stop half way at a gap in a fence, as some did since 2026-12-11 (2026-12-24, [smart-retreat](docs/smart-retreat.md#verification))
- Every structure copied from Blitzkrieg shows its portrait when it is selected (the emplacements, machine gun and anti-tank nests, mines, triage center), instead of the magenta BAD UI square (2026-12-24, [unit-icons](docs/unit-icons.md#what-an-icon-is))
- Builders inside a slit trench can throw mines out of it, as Blitzkrieg meant: the trench gave the order to nobody (2026-12-24, [blitzkrieg-remaining](docs/blitzkrieg-remaining.md#as-built-2026-12-23-1))
- Five of the squads copied from Blitzkrieg cost what the stock scale asks for all their men, not only the first: the US Anti-Tank Squad 305 manpower (317), the Panzerjäger 450 (405), the Light Anti-Tank Squad 300 (255), the Assault Pioneers 546 (515), the Volkssturm 266 (251) (2026-12-24, [blitzkrieg-remaining](docs/blitzkrieg-remaining.md#as-built-2026-12-23))
- Buttons that lay under others show: the Panzer Elite HQ's butterfly bombs and Panther Battlegroup, the Logistik Kompanie's 234/4 and 253 observation half-track (2026-12-24, [officers-and-retreat-points](docs/officers-and-retreat-points.md#as-built-2026-12-24))
- The Infantry Company's .50 cal emplacement can be built: it was the twelfth thing of a menu that shows eleven, so that its button was missing. The Sappers have a second build menu and the Pioneers a third, with their Special Abilities button in cell 11; the Drop buttons for anti-tank weapons no longer cover the second build menu of the 101st's engineers, the Royal Engineer Sappers and the Luftwaffe pioneers. Ten vehicles show an order another one covered: the Marder III's and the Hummel's lockdown, the rapid fire of two Panzer IVs, the smoke of the Tiger aces, the Jagdtiger, the Chaffee and the M20, the Chaffee's field repairs (2026-12-23, [blitzkrieg-remaining](docs/blitzkrieg-remaining.md#as-built-2026-12-23-1))
- The 105 mm howitzer emplacements of the commander trees cost what the stock 25-pounder emplacement does (450 manpower, 75 fuel), so that no emplacement is cheaper than its open gun (2026-12-23, [blitzkrieg-remaining](docs/blitzkrieg-remaining.md#as-built-2026-12-23-1))
- The limits of seven Blitzkrieg vehicles hold (one AVRE, one Tiger Ace, four Staghounds, two Ostwinds, StuH 42s and Wirbelwinds, and the Tiger's): since 2026-12-10 they counted the stock vehicle of the same name instead, so a player could make any number (2026-12-17, [blitzkrieg-vehicles](docs/blitzkrieg-vehicles.md))
- A gun's crew that picked weapons up serves and moves its gun as before: the gunner and the loader keep their hands free, the crew's other men hold the weapons, the rest wait in the squad; before, the gun itself took the first weapon and its crew left it (2026-12-16, [squad-weapons](docs/squad-weapons.md#crews-at-their-gun-found-and-fixed-2026-12-16))
- The US Command Squad, the Panzer Elite mortar bunker and the Panther turret show their icons instead of BAD UI, a stock fault (2026-12-16, [unit-icons](docs/unit-icons.md))
- A soldier holding the Bren or the light MG42 holds it again; since 2026-12-06, when Blitzkrieg's light machine guns came, he stood with his arms spread and the gun at his feet (2026-12-16, [held-weapon-models](docs/held-weapon-models.md#design))
- A structure's Unload button no longer hides a production button: the US HQ's CCKW truck moved to cell 8 (its ammunition truck to 10), the Panzer Elite HQ's Flak Opel Blitz to 8 (2026-12-16, [garrison-occupants](docs/garrison-occupants.md#as-built-2026-12-16))
- Abilities copied from Blitzkrieg keep the conditions Blitzkrieg sets on units it alone has: the British Victor target from a Stuart recce, Wasp or repair carrier again needs a 25-pounder, a Priest or a howitzer emplacement (since the British vehicles' copy of 2026-12-10 it could be called without any), and the Wehrmacht's fire direction a Grille or a howitzer emplacement (2026-12-10, [blitzkrieg-architecture](docs/blitzkrieg-architecture.md#copying-from-blitzkrieg))
- The AI no longer stops with "Fatal AI Error - Execution Paused" once it has one of Blitzkrieg's 81 mm or 4.2-inch mortar teams, its M5 anti-tank gun or one of its vehicles: Hedgefire's AI holds the AI functions their abilities name, which only Blitzkrieg's AI had (2026-12-10, [blitzkrieg-architecture](docs/blitzkrieg-architecture.md#copying-from-blitzkrieg))
- The AI no longer stops with "Fatal AI Error - Execution Paused" as soon as it owns a US or British towed gun (anti-tank guns and howitzers), whose crews can pick weapons up since 2026-12-09; the AI's gun crews leave weapons on the ground, as before (2026-12-10, [squad-weapons](docs/squad-weapons.md#the-ais-pick-up-tactic-found-2026-12-10))
- A weapon a shop makes always lies inside the playable area and apart from the shop's other weapons: a British HQ truck standing by the map's edge put some of its weapons beyond it, out of every squad's reach, and then on the edge on top of one another (2026-12-06; apart since 2026-12-07, [weapon-production](docs/weapon-production.md#3-making-and-delivery))
- A Boys anti-tank rifle lying on the ground shows a rifle (its own model since 2026-12-16); the stock ground version named a model no archive holds and showed a "Missing RGM" cube (2026-12-02, [weapon-production](docs/weapon-production.md#measured-2026-12-02))
- The locked M10, Crocodile, Firefly and StuG IV, the Panzer Elite's improved booby trap and Victor Target say that a commander node opens them ("Activation in Commander Tree."), where a bare number stood since the trees came (2026-12-23, [company-commanders](docs/company-commanders.md))
- In the Stonewall lobby computers keep their level when the sides change and have the ordinary menu, and both armies of a side show in one flag and one name (2026-12-26, [game-options](docs/game-options.md#the-lobbys-places))

## 1.0.1 - 2026-11-21

### Highlights

- Accepts the patched game, version 2.603
- The What's new list uses the full height

### Changed

- The launcher accepts the patched game 2.603.0.199, and its What's new card uses the full height (2026-11-21, [hedgefire-design](docs/hedgefire-design.md), section 10)

## 1.0.0 - 2026-11-14

### Highlights

- The launcher: one installer, then updates
- Snipers cost 1 population instead of 4
- The Elite Mortar Section of the US
- Longer range for snipers and machine guns
- Engineers repair the house they hold
- The camera zooms out 1.5 times further
- New loading screens and menu art
- A start-up intro of our own

### Added

- Engineers with the Structure Repair Kit (British: Expert Engineer) repair the HQ, bunker, machine-gun nest or converted house they hold; convertible houses take the HQ health settings (2026-11-07, [garrison-repair](docs/garrison-repair.md))
- US Elite Mortar Section at the Weapons Support Center: six men, 25-pounder shells, triple mortar range (2026-11-03, [elite-mortar](docs/elite-mortar.md))
- US and Wehrmacht snipers use 1 population instead of 4, campaign variants included (2026-11-03, [sniper-population](docs/sniper-population.md))
- A start-up intro, the AlynGame mark and then the Hedgefire title, in place of the stock logos (2026-11-14, [intro](docs/intro.md))
- Daylight loading screens and main-menu art, three of each, changing at every launch, and the Hedgefire title (2026-11-14, [branding-runtime-fix](docs/branding-runtime-fix.md))
- The mouse-wheel zoom reaches 1.5 times further (2026-11-07, [camera-zoom](docs/camera-zoom.md))
- The Hedgefire launcher: one installer, then updates and Play from one window (2026-11-14, [hedgefire-design](docs/hedgefire-design.md), section 10; [release](docs/release.md))
