# Blitzkrieg vehicles

Blitzkrieg's vehicles join Hedgefire's production buildings, each army's in the place that fits it,
copied into Hedgefire with everything they need, so Blitzkrieg need not be installed. Requested by
the owner on 2026-12-07 ([roadmap](roadmap.md#requests-of-2026-12-07)); the copies follow the rules of
[blitzkrieg-architecture.md](blitzkrieg-architecture.md), as Blitzkrieg's weapons did
([blitzkrieg-weapons.md](blitzkrieg-weapons.md)).

Status: **requested and scoped on 2026-12-07**; the [inventory](#proposed-inventory-2026-12-09-for-the-owners-approval),
its placement and the gates **approved by the owner on 2026-12-09** ([Decisions](#decisions-owner-2026-12-09));
the [design](#design-2026-12-09) written the same day; built army by army and each verified in game: the US
([as built](#as-built-2026-12-09)), the British ([as built](#as-built-british-2026-12-10)), the Wehrmacht
([as built](#as-built-wehrmacht-2026-12-10)) and the Panzer Elite ([as built](#as-built-panzer-elite-2026-12-10));
**all four built on 2026-12-10** (the man their tanks have a place for, the Tank Commander, came on 2026-12-16:
[tank-commander.md](tank-commander.md)), the buttons pressed by a player left to the owner's
[manual scene](#manual-scene). Last in the order of work (owner, 2026-12-07), after smart
retreat's and the sniper spotter's revisions, Blitzkrieg's weapons and pick-up for every infantry
squad.

## Decisions (owner, 2026-12-07)

- The request: "I want all the vehicles of the Blitzkrieg mod added, each army's, in its proper
  place in the factories. Make sure all their belongings are moved over too, so that we have no
  errors."
- **Scope:** every distinct vehicle of each army: tanks, armoured cars, half-tracks, trucks and
  support vehicles, each once (its variants count once, as for the weapons). Aircraft, off-map
  call-ins and vehicles only the campaign uses stay out. The full list, with the building each
  vehicle goes to, comes to the owner for approval first.
- **Statistics on the stock scale**, as for the weapons: each vehicle matches the stock vehicle of its
  class and keeps Blitzkrieg's differences from it.
- **Everything that belongs to a vehicle comes with it:** models, textures, animations, effects,
  sounds, weapons, abilities, upgrades, icons and strings; no reference to a Blitzkrieg file remains,
  and the game logs show no new error.

## Decisions (owner, 2026-12-09)

"Hedgefire's doctrines do not change" below was reversed by the owner on 2026-12-16
([blitzkrieg-remaining.md](blitzkrieg-remaining.md#decisions-owner-2026-12-16)); it holds until the trees are built.

Answers to the questions below the [proposed inventory](#proposed-inventory-2026-12-09-for-the-owners-approval):

- **The inventory and Blitzkrieg's placement are approved**, about 100 vehicles; they are built army
  by army, the US first, each army copied, tested and recorded before the next.
- **The stock vehicles Blitzkrieg also makes in a building** (the US Pershing and Hellcat in the Tank
  Depot, the British Kangaroo carrier, the Panzer Elite Hetzer, Marder III, Panzer IV and recon
  motorcycle) are made there as Blitzkrieg makes them; their stock call-ins stay as they are.
- **The ace and reward Tigers** are added where Blitzkrieg makes them, with its conditions.
- **Gates** (asked after reading Blitzkrieg's buildings, [Measured](#measured)): Blitzkrieg's own, as
  far as Hedgefire has their state. Its building research (`motorpool_upgrade`, `tank_depot_upgrade`,
  `upgrade_allied_m24` and the like) is copied and sold in the same building; a gate on the doctrine
  chosen (Armor, Infantry or Airborne Company and the other armies' three) stays as Blitzkrieg has it;
  where Blitzkrieg wants a node of its own commander trees, which Hedgefire's stock trees lack, choosing
  that doctrine is enough. Hedgefire's doctrines do not change.
- **With the Company Commanders off** (the lobby option, [game-options.md](game-options.md)): as with
  no doctrine chosen: each cell shows its no-doctrine vehicle (the M16, not the M15A1), and a vehicle
  only a doctrine brings cannot be built. Correction of 2026-12-10, read from the gates as copied: the
  example was wrong; the M16 needs the Infantry or the Airborne Company and the M15A1 the Armor
  Company, so with no doctrine neither is made, as in Blitzkrieg (`blitzkrieg_vehicles` checks it).
  The decision itself, as with no doctrine, stands.

## Measured

- Blitzkrieg's `sbps/races/<army>/vehicles` hold 55 squad files for the US, 61 for the British, 80
  for the Wehrmacht and 67 for the Panzer Elite (2026-12-07), stock vehicles, variants and towed
  guns among them; the inventory separates the distinct new vehicles.
- **How Blitzkrieg's buildings list them** (2026-12-09, read from `reference/blitzkrieg`, patch layer
  first): a building that makes more than its panel holds (the US Motor Pool 17 squads, the Tank Depot
  13, the Wehrmacht Krieg Barracks, the Panzer Elite Logistik Kompanie, the British trucks) carries a
  submenu ability (`abilities/building_submenue`, the British `building_submenue_cw`) that toggles an
  entity marker (`upgrade/ability_lock_out_submenue`); a squad shows on the main page or the submenu by a
  `display` requirement on that marker, so two squads share a cell, one per page. Each squad's other
  requirements are its gates: the doctrine chosen (`allied_armor`, `allied_infantry`,
  `allied_airborne`, stock player upgrades: the US Motor Pool's cell 2 is the M16 without Armor
  Company and the M15A1 with it), nodes of Blitzkrieg's own commander trees (`allied_armor_20`,
  `_22`, `_03`, `allied_infantry_03`, `_33`, and nodes named as the stock trees' are: read
  2026-12-10, Blitzkrieg gives its own nodes the stock nodes' names with its own content, its
  `allied_armor_00` "Research: M4A3(76)W Sherman" where the stock one is "Raid", `allied_armor_02` the
  M4A3E2 Jumbo where the stock one is the Pershing, `allied_armor_10` "Research: M18 Hellcat" where the
  stock one is "Fast Deployment"), and
  Blitzkrieg's own research (`upgrade/allies/research/motorpool_upgrade`, `tank_depot_upgrade`,
  `tank_depot_upgrade_2`, `upgrade/allies/armory_hvss`, `upgrade/upgrade_allied_m24`,
  `upgrade_allied_m36b1`, `upgrade_allied_m2_halftrack`). The building lists its research in its
  upgrade table (the Motor Pool's `motorpool_upgrade`, the Tank Depot's two). Per building and squad:
  cell, page and gates: `scripts/inventory-blitzkrieg-vehicles.js` (`config/blitzkrieg-vehicles.json`
  `inventory`).
- **Rewards**: two US gates name upgrades no building sells (`upgrade_allied_m24`,
  `upgrade_allied_m36b1`): Blitzkrieg's reward medals grant them (`medals/reward_us_02_m24`,
  `reward_us_04_m36`; about 40 such medals across the armies). Rewards are the stock reward units'
  mechanism: Tales of Valor has nine medals, `reward_staghound_allies` granting the upgrade that brings
  the T17 in place of the M8; a medal names the upgrade it grants (`medal_bag`, field `0x68209F28`), its
  images and strings.

## Design (2026-12-09)

The how, built on the decisions above; the agent's calls, which the owner may change at the manual
scene, are marked so. Built army by army, the US first: each army copied, placed, tested in game and
recorded before the next.

1. **Inventory** (`config/blitzkrieg-vehicles.json`, written by an inventory script from Blitzkrieg's
   buildings): per army, per building, the squads Blitzkrieg makes there that Hedgefire's building
   lacks (the new vehicles, the stock vehicles Blitzkrieg makes buildable, the ace and reward Tigers),
   each with Blitzkrieg's cell, page and gates; the research its gates name; and the stock reference
   vehicle of its class (item 5). Towed guns stay out (row 2 placed them).
2. **Copies** (`scripts/build-blitzkrieg-vehicles.js`): each squad from `reference/blitzkrieg`
   (patch layer first) with every attribute file it names that only Blitzkrieg holds, recursively, by
   the copier the team weapons use (`scripts/lib/blitzkrieg-team.js`), taken out into a module both
   builds share; a file the mod already holds (a team's copy, a stock file) is used as it is. Strings
   in a range of their own (feature `blitzkrieg-vehicles`); art by `scripts/copy-blitzkrieg-art.py`
   (`art.models`, `art.textures`: the vehicles' models, icons, symbols and portraits);
   `scripts/check-blitzkrieg-references.js` refuses any reference that resolves only to Blitzkrieg.
3. **Gates** (the owner's decision): a requirement on a stock upgrade (the doctrine chosen) stays; one
   on a node of Blitzkrieg's own commander trees becomes the choice of that node's doctrine
   (`allied_armor_20` the Armor Company); one on Blitzkrieg's research names the copied research, which
   the building sells where Blitzkrieg's does; any other requirement on Blitzkrieg-only state becomes
   `required_none` and is listed in the report. Revised 2026-12-10 (Wehrmacht): such a requirement reads as
   Blitzkrieg reads it for a player without that state, always met where it asks the state's absence and never
   met where it asks its presence, and one on files the copies bring anyway stays
   ([blitzkrieg-architecture.md](blitzkrieg-architecture.md#copying-from-blitzkrieg), item 5); the British Victor
   target, which any vehicle carrying it could call without a 25-pounder, a Priest or a howitzer emplacement
   since 2026-12-10's British build, needs one again.
4. **Placement** (`scripts/lib/blitzkrieg-vehicles.js`, a building layer, applied by every build that
   writes one of these buildings, as the squad layers are: the weapon production build its team
   buildings, the base reinforcement build the HQs, this build the rest; `--check` verifies every
   building): the squads join the building's production list; the building gets Blitzkrieg's submenu
   ability and marker (copied, `hedgefire_` named where a stock file has the path) and sells the copied
   research. Blitzkrieg's squads keep its cell and page. The agent's call: a squad Hedgefire already
   makes there that Blitzkrieg's building lacks (the ToV T17, row 2's teams) keeps its cell on the
   main page and moves to a free cell of the submenu where a Blitzkrieg squad of the main page takes
   that cell; the layout per building is in the report and in the manual scene.
5. **The stock scale** (the owner's decision of 2026-12-07): each vehicle has a reference, a stock
   vehicle of its class held by both games (the agent's call per vehicle, config `reference`); each
   number of the copy (hit points, speeds, price, time, population; each weapon's damage, range,
   accuracy, rates and penetration, by role: main gun to main gun, coaxial to coaxial) is Blitzkrieg's
   own times the stock reference's over Blitzkrieg's version of the reference, as the weapons were
   scaled ([blitzkrieg-weapons.md](blitzkrieg-weapons.md)). Blitzkrieg rescales unevenly (read
   2026-12-09: tank guns' range x1.5, coaxial machine guns' damage about x4, the Greyhound's hit
   points x2, speeds and fuel lower), so no single factor serves.
6. **Layers** on the copied squads and entities, as on the teams (`applyLayers`): veterancy, smart
   retreat and the rest that reach vehicles.
7. **Tests**: a case per army (`blitzkrieg_vehicles`): each vehicle, its gates granted by script,
   built in its building (the production queue, not a click), comes out, drives 20 m and fires its
   main gun at a target; its numbers read against the scale; no new error in the game's logs; the
   building's pages captured with the submenu toggled by script (`Cmd_Ability` on the building; no
   posted click, which the owner allowed only for other buttons). Seen failing first on the build
   before (the squads absent).

## As built (2026-12-09)

Plan: [plans/2026-12-09-blitzkrieg-vehicles-us.md](plans/2026-12-09-blitzkrieg-vehicles-us.md), whose
Run record holds every ruling with its reason. US first.

### The copies (US)

- `scripts/build-blitzkrieg-vehicles.js` copies the 26 US squads the stock game lacks and the two reward
  medals that grant a gated upgrade: 211 attribute files and 181 strings (feature `blitzkrieg-vehicles`,
  ids 19022000 on); report `reports/blitzkrieg-vehicles-verification.json`. The Jeep and the CCKW
  truck Blitzkrieg makes in the HQ are stock squads: not copied, placed by the building layer.
- **Layers between the builds.** The vehicles are copied over the teams: a file a team's copy holds
  (`scripts/build-blitzkrieg-weapons.js`) is used as it is. The weapons build counts the vehicles'
  copies as Blitzkrieg's state, so the teams' copies and gates are the same with or without the
  vehicles (it fails if a team comes to name a vehicle's copy). Without that, the teams' gates on
  Blitzkrieg's submenu marker, the M5's research and the ammunition item stayed once the vehicles had
  copied those files: 83 team files and the team strings changed (seen 2026-12-09).
- **Gates.** Kept: the doctrine upgrades, the research (`motorpool_upgrade`, `tank_depot_upgrade`,
  `_2`, `armory_hvss`, `armory_advanced_self_repair`), the reward upgrades, the submenu marker, and
  the vehicles' own state (their squad and entity upgrades, slot items, the one-of-a-kind limits); none
  dropped. Every node of a commander tree a gate names became its doctrine (the config's `commander_nodes`, until the trees of all four
  armies were built on 2026-12-18: since then each gate names its node, [company-commanders.md](company-commanders.md)),
  the nodes named as the stock trees' too ([Measured](#measured)): kept as stock nodes, they bound the
  M4A3 to the Armor Company's Raid and left the M4A3, the M4A3E8 and Blitzkrieg's Hellcat unbuildable
  until such a node was bought (found 2026-12-10 by reading each vehicle's gates under each doctrine). A condition on state Hedgefire never has stays and is false, with what it names copied so it
  resolves: the armoured jeep's branch for Blitzkrieg's converted forward HQ (it is built at the HQ by
  the other branch), the Chaffee's and the Jacksons' ambush item, which Blitzkrieg's bushes give (they
  hide in cover by the other branch), the second slots of the ammunition items.
- **Scale.** Each number of the copy's entity is Blitzkrieg's times the stock reference's over
  Blitzkrieg's version (config `references`): the same vehicle in the stock data where there is one
  (the US Stuart and Priest: the Commonwealth's), else one of its class. Not the M8 Greyhound for the
  light tanks: Blitzkrieg doubled its hit points and raised its speed by 41 %, more than any other
  vehicle's, which halved the light tanks' hit points; it sets the M20s' scale only. A number whose
  reference has 0 in either game has no ratio and takes another reference (`number_references`: the
  ammunition truck's manpower the jeep's, the jeeps' fuel the Greyhound's) or keeps Blitzkrieg's (the
  truck's 25 munitions: no stock vehicle costs munitions); the build fails on any other. Every weapon
  the build copies is scaled, wherever a copy names it (a hardpoint, an upgrade's `add_weapon`, the slot
  item an ammunition or long-range ability gives, a barrage), against a stock weapon Blitzkrieg holds too
  and that hits as it does (an area round, a direct hit), or the build fails; a long-range mode keeps
  Blitzkrieg's reach over its gun (`range_factor`); a wreck's cook-off keeps Blitzkrieg's numbers.
  Ranks 1 to 3 show the army's stock vehicle icons (`veterancy_icon_squads`).
- **A consequence to show the owner:** Blitzkrieg cut the M4's and the M10's fuel more than the
  Pershing's (x0.44, x0.64, x0.83), so the Shermans and the Jacksons cost more fuel against their stock
  references than Blitzkrieg's prices suggest against its Pershing: the 76 mm Jumbo 180 and the M36B1
  173 fuel, the stock Pershing 180 (Blitzkrieg: 80 and 110 against 150).
- **Art** (`scripts/copy-blitzkrieg-art.py`, config/blitzkrieg-copies.json `art`): 25 models with the
  tank crews in their hatches, 73 icons (each portrait with its symbol), 2 munitions' hit actions
  (`shell_he_75mm`, `shell_heat`) and 11 firing and wreck actions: 1,124 files, 121 MB, with the
  weapons'. A model the blueprint lists may be a motion object with no mesh (the M21's mortar gunner).
  Textures the meshes name that no archive holds get the file evidently meant (`art.stand_ins`): the
  M20's occlusion map the M8 Greyhound's, which its visible mesh uses; the 76 mm Shermans' maps named
  with the words in another order (`tex_al_sherman_dif_76` for `tex_al_sherman_76_dif`); the M4A3E8's
  mudguards, whose material names its maps under a folder Blitzkrieg never shipped, the M4A3(76)W's
  mudguards' (the same mesh; found 2026-12-10 in the art log, "Using default texture for ...", which the
  copier missed while it read only texture sets and strings: it now reads the textures the meshes'
  materials name). Drawn with the engine's default texture as in Blitzkrieg: the M8 HMC's mudguards
  material, which names Relic's own `\ww2\datasrc\engine\texture_white`. Silent as in their own games:
  the half-tracks' `50_cal_ringout_test_2` (the stock M3's model names it too). The names the HE and HEAT
  hits give after `ActionName`, listed as missing sounds until 2026-12-10, are the hit actions they call,
  which the munitions' copies bring.
- **Other builds that read the mod's data:** the smart retreat leaves Blitzkrieg's WC54 ambulance out of
  the retreat points with the half-tracks ([smart-retreat.md](smart-retreat.md)); the lobby's Infantry
  only option locks the new vehicles with the stock ones ([game-options.md](game-options.md)).
- **The AI's tactics.** The M21's barrage, the Priest's, the Sherman 105's squad tactics, the HVAP and APCR
  rounds and the Shermans' smoke name AI functions only Blitzkrieg's AI scripts define; the US AI stopped
  ("Fatal AI Error") as soon as it had made the M21 (run `20261209T222447Z`). Hedgefire's AI holds them
  since 2026-12-10 ([blitzkrieg-architecture.md](blitzkrieg-architecture.md#copying-from-blitzkrieg), rule
  12), the teams' too.
- **Names with the binary extension.** Blitzkrieg's .50 cal jeep names its machine gun
  `...\m2hb_jeep_hmg.rgd`, and its squads that capture the M1A1 pack howitzer name the gun
  `...\m1a1_75mm_howitzer.rgd` (row 2's teams, copied on 2026-12-06): the game's own names end in `.lua`
  (none of the 1,943 stock entity blueprints holds a `.rgd` name), the copier follows only those, so the
  jeep's copy stood unarmed. `scripts/check-blitzkrieg-references.js` refuses such a name since
  2026-12-10 (seen failing on all four), and the name fixes give each its `.lua` name.

### The buildings (US)

The building layer, `scripts/lib/blitzkrieg-vehicles.js` (design item 4), applied by every build that
writes one of its files: `build-weapon-production.js` (the Motor Pool), `build-garrison-repair.js` (the
HQ), `build-elite-mortar.js` (the Weapon Support Center), `build-veterancy.js` and
`build-squad-weapons.js` (the stock squads), the vehicles build (the Tank Depot, which no other build
writes, and its copies); `build-blitzkrieg-vehicles.js --check` verifies every file in the mod source
(seen failing on the twelve other builds' files until they were rebuilt).

- **The panel.** Cells 1 to 11 on two pages; Blitzkrieg's research and toggle and the building's own
  upgrades and abilities show on both. The building's own upgrades and abilities and weapon production's
  teams (their cells are the owner's of 2026-12-07) stay; Blitzkrieg's squads, research and toggle take
  Blitzkrieg's cell and page where those leave it free; the building's own squads keep their stock cell on
  the main page where nothing of the layer or the teams stands. What loses its cell moves with the squads
  that share it (a reward's or a doctrine's alternative) to the first cell free on its page, else on the
  other (the agent's call: Hedgefire's own squads, which players know, take the free main-page cells
  first). The layout of each building is in the report (`layouts`):

  | Building | Main page | Submenu |
  | --- | --- | --- |
  | Motor Pool | 1 M3 half-track, 2 M15A1 (Armor) or M16 (Infantry, Airborne), 3 M21, 4 to 6 the teams, 7 M20 command car (Armor) or Autocar (Infantry), 8 Calliope jeep (Armor) or WC54 (Infantry), 9 the research, 10 M8 (or the T17 reward), 11 the toggle | 1 M24 (reward) or Stuart, 2 M8 Scott, 3 57 mm gun, 4 T48, 5 M20 utility car |
  | Tank Depot | 1 M10 (or the Hellcat reward), 2 Crocodile, 3 M4A3, 4 M4A3E8 (Armor) or 76 mm Jumbo (Infantry), 5 75 mm Jumbo (Armor) or Priest (Infantry), 6 Sherman 105, 7 the two research steps, 8 M4, 9 and 10 the stock upgrades, 11 the toggle | 2 M36B1 (Infantry, reward) or Blitzkrieg's Hellcat (Armor, Airborne), 3 M36, 4 Pershing |
  | HQ (no submenu, as Blitzkrieg's) | 1 Engineers, 2 jeep, 3 .50 cal jeep (Infantry), recoilless jeep (Armor) or armoured jeep (Airborne), 4 Replacement Depot, 5 free for Unload ([garrison-occupants.md](garrison-occupants.md)), 6 Eselschreck and the Airborne engineers (stock), 7 structure repair, 8 CCKW truck, 9 satchel charges, 10 ammunition truck | |
  | Weapon Support Center | its squads and teams, 8 advanced self repair, 9 HVSS | |

- **Pages.** A squad of a building with the submenu carries one requirement on Blitzkrieg's mark
  (`upgrade/ability_lock_out_submenue`), reason display: absent for the main page, present for the
  submenu, as Blitzkrieg gates its squads. Weapon production's teams in the Motor Pool get theirs from
  their own layer (`config/weapon-production.json` `team_buildings[].page_mark`; the weapons build counts
  that mark as Hedgefire's state, so the teams' gate keeps it). A squad placed on the submenu must be made
  by no other building (it would be hidden there): the layout refuses one.
- **The toggle** is Blitzkrieg's `abilities/building_submenue` with Hedgefire's toggle icons (config
  `submenu_icons`, [blitzkrieg-architecture.md](blitzkrieg-architecture.md#rules-for-future-features)):
  the stock back button while open, the same plaque mirrored into a right arrow while closed
  (`scripts/export-vehicle-icons.py`), in cell 11 of both buildings. The right arrow's hover state is the
  stock back button's (`icon_command_back_hover`) mirrored: a command button shows `<icon>_hover` under
  the mouse, and without it the art log named the missing texture (run `20261210T000717Z`).
- **The stock CCKW truck**, which Blitzkrieg makes in the HQ and no player builds in the stock game,
  costs Blitzkrieg's 150 manpower on the jeep's scale, 137.5 (config `stock_prices`); the jeep keeps its
  stock price. It needs the Barracks, as in Blitzkrieg and as the jeep does in both (config
  `stock_requirements`, which the building layer applies): the stock file has no structure requirement,
  and the tester's HQ panel showed the truck alone buildable without one (run `20261210T001626Z`); with
  it the truck's button is greyed there like the jeep's, and the AI with a Barracks makes it (run
  `20261210T002634Z`). `build-blitzkrieg-vehicles.js` fails while a stock squad Blitzkrieg makes
  buildable requires other structures than Blitzkrieg's file does.
- **Two Hellcats.** Tales of Valor's reward puts its Hellcat in the M10's cell; Blitzkrieg's own Hellcat
  is on the submenu with the Armor or Airborne Company: a player with both sees two Hellcat buttons, the
  owner's decision of 2026-12-09 kept the stock rewards as they are.

### Verification (US, 2026-12-10)

`blitzkrieg_vehicles` (`--race allies --enemy-race allies --game-option SLOC=1`), red on the deployment
before the copies (26 squad blueprints missing, run `20261209T222301Z`), green with them: runs
`20261210T000717Z` and `001626Z` (219 checks), `002634Z` with the CCKW truck's Barracks (220), and
`013140Z` in its final form (220: the harness's `TZ_FireScene`, the Priest's gun fired by its barrage).

- **Made in their buildings, by doctrine.** The US AI, its own unit purchases off, made each of the 28
  squads in the building and phase the layout gives it: no doctrine 7 (the M16 and the M15A1 refused),
  Armor with the M24 reward 12, Infantry 7, Infantry with the M36B1 reward 1, Airborne 1, each within
  16 to 400 game seconds of the request.
- **Each vehicle**, spawned for the tester: its hit points the scaled ones, driven 20 m, and every armed
  one firing at a target in its range (its target losing health, or the vehicle attacking at two moments
  1.5 s apart, within 60 s; the M15A1's target behind it, its mount facing the rear; the Calliope's and
  the Priest's guns by their barrages: ordered to attack a squad 50 m ahead, the Priest drives up to it
  and fires its machine gun instead, run `20261210T012941Z`).
- **Regressions** on the build: `blitzkrieg_teams` US with its posted clicks (`20261210T013557Z`, 82
  checks: the Motor Pool's teams made from cells 4 to 6 of its main page at their price, time, crew and
  population), `weapon_production_pages` US (`004830Z`, 14), `base_reinforcement_hq` US (`004944Z`,
  32), `ai_weapon_production` with the US AI (`005102Z`, 11), `game_options` control and infantry only
  (`010612Z`, 11; `010831Z`, 24), `ai_crew_pickup` (`20261209T231805Z`, 4), 20 starts without a crash
  (`20261210T005454Z`).
- **What the player sees.** The Motor Pool's and the Tank Depot's main pages and submenus and the HQ,
  with no doctrine, Armor and Infantry (15 captures), looked at against the layout above: every button's
  icon loads; a doctrine's squads are greyed or hidden as their requirements say (measured by each cell's
  mean colour: the M20 command car greyed without Armor, bright with it); the toggle in cell 11 shows the
  right arrow while closed and the back button while open; the jeep and the truck greyed in a HQ without
  a Barracks.
- **The session's logs** against the 123 runs of the day before the copies: no fatal SCAR or AI error;
  none of the copied actions and hits (`TZ_ForbidLog`); the mudguard textures and the toggle's hover
  texture found missing were supplied (above); what is left is Blitzkrieg's and the stock game's own
  (the M8 HMC's `texture_white`; actions their models name that neither archive holds).
- **The AI with the copies.** It made and fought with every vehicle without a Fatal AI Error once its
  missing functions were supplied ([blitzkrieg-architecture.md](blitzkrieg-architecture.md#copying-from-blitzkrieg),
  rule 12) and the towed guns' crews' pick-up filter defined
  ([squad-weapons.md](squad-weapons.md#the-ais-pick-up-tactic-found-2026-12-10)).
- **Not covered in game:** the buttons pressed by a player (no script call makes a building produce for
  the tester, and posted clicks do not cover vehicle buttons): the owner's manual scene.

## As built (British, 2026-12-10)

Plan: [plans/2026-12-10-blitzkrieg-vehicles-british.md](plans/2026-12-10-blitzkrieg-vehicles-british.md), on the
US machinery; its Measured section and rulings hold the facts this section rests on.

- **The trucks.** Blitzkrieg's British vehicles come from four truck entities: the HQ truck and its second form
  (`vehicles/hq.rgd`, `hq_reinforcement.rgd`, the same list), the Field Support truck (`soldiers_hq.rgd`) and the
  Armoured Command truck (`armoured_hq.rgd`). Their lists also add infantry and team squads, which stay out
  (the inventory takes a squad only when its first loadout entity's unit types name `vehicle`). 27 vehicles,
  every path lower case (Blitzkrieg spells some in mixed case).
- **Two stock squads Blitzkrieg fields otherwise**, the Staghound (the stock reward of the Armoured Command
  truck, Blitzkrieg's a Field Support truck unit with the Captain) and the AVRE (the stock Royal Engineers'
  call-in, Blitzkrieg's an Armoured Command truck unit), are copied from Blitzkrieg under the stock prefix
  (`hedgefire_bk_`), so the stock squads keep their reward and call-in; a stock squad whose Blitzkrieg version
  requires what the stock file does (the US jeep, the CCKW truck with its Barracks) is placed as it is.
- **Gates.** Blitzkrieg's British tree nodes (`royal_engineers_01`, `_10`, `_12`, `_21`, `_30`,
  `royal_canadian_artillery_11`, `_20`, `royal_commandos_00`; config `commander_node_pattern`) stand for their
  doctrines; `royal_engineers_11`, which Blitzkrieg keeps as the stock node (the same screen name), stays
  Hedgefire's own node. The officers' upgrades (Lieutenant, Captain, Command Tank) are stock state the race's
  start actions hold while an officer lives. Three reward medals: the Wasp, the C15TA armoured truck (in
  place of the Kangaroo) and the Tetrarch CS. The Armoured Command truck's submenu toggle needs the Royal
  Engineers, as in Blitzkrieg.
- **Scale** (design item 5; references in config `references`): the Churchills on the stock Churchill but
  their speed on the AVRE (Blitzkrieg's Churchill call-in alone moves at 1.3, its built Churchills at 2.5);
  the Daimlers on the M8 Greyhound, the C15TAs on the jeep, the Comet and Crusader AA on the Cromwell, the
  Sherman V on the US M4, the Achilles on the US M10 (its speed comes out at 9.05: Blitzkrieg's is a third
  faster than its M10). Every weapon on a stock weapon of its role that hits as it does (the 17-pounder the
  Firefly's, the 2-pounders the Tetrarch's, the 95 mm howitzer the Tetrarch CS's, the Wasp's flamethrower the
  infantry one's reaching 1.5 times as far, the Tulip's RP-3 rockets the Calliope's).
- **Veterancy.** Blitzkrieg gives its British vehicles combat ranks; Hedgefire's British earn ranks through
  their officers only, so the copies take the rank table of the stock Cromwell: no combat ranks, as every
  British vehicle.
- **Names.** A name with the binary extension (`.rgd`) is read as its `.lua` name by the copier itself
  (`scripts/lib/blitzkrieg-copy.js`): the Churchill 95 mm's and the Sherman V's squads named their own
  entities so, one name leading to the next. The Comet's APDS ability named with a leading space and an
  ability file name given as an icon are fixed in config `name_fixes`; two names nothing answers dropped.
- **Art.** 19 models, 45 icons, 3 actions and the Stuka bomb's low-angle munition (1,573 files with the US
  ones); the copier also takes the textures a model's actions swap in (the C15TA's ambulance) and a mesh
  Blitzkrieg ships alone (the 100 kg bomb); stand-ins for the Churchill's `2ex_` maps and the Sherman V's
  occlusion map; the Churchills' turret and suspension sounds, which the stock Churchill names too, silent
  as in both games.
- **The panels** (report `layouts`): HQ trucks, main page Tommies 1, Lieutenant 2, Bren carrier 3, the
  Replacement Depot 4, Field Support and Armoured Command trucks 5 and 6, the shop's page buttons 7, 8, 10,
  setup 9, the vehicles' toggle 11; submenu C15TA ambulance 1, Wasp 2, Daimler armoured car 3, Daimler scout
  car 5 (Blitzkrieg's 4 is the Replacement Depot's), the repair carrier 7. The shop's page buttons hide while
  the submenu is open and the toggle while a page is open (config/weapon-production.json `shops[].page_mark`).
  Field Support truck: Sappers 1, Captain 2, Stuart 3, row 2's teams 4 to 7 on the main page; the submenu
  holds its ten vehicles at Blitzkrieg's cells. Armoured Command truck: Cromwell (or the Kangaroo reward) 1,
  Crusader AA 2, Firefly 3, Achilles or the Royal Artillery's Churchill 4, Command Tank (or the Staghound
  reward) 5, Sherman V 6, Comet 7; submenu the five Churchills 1 to 5.
- **Other builds.** Smart retreat leaves the C15TAs and three Churchills, which have a reinforce radius, out
  of the retreat points with the half-tracks, and counts the repair carrier's Royal Engineers sappers among
  the engineers; the lobby's Infantry only option locks the new vehicles.

### Verification (British, 2026-12-10)

`blitzkrieg_vehicles` (`--race allies_commonwealth --enemy-race allies_commonwealth --game-option SLOC=1`), now
one case for both armies (a table per army): red on the deployment before the copies (all 25 squad blueprints
missing, run `20261210T074453Z`), green with them (`20261210T075843Z`, 239 checks).

- **Made in their trucks, by doctrine.** The British AI, its own unit purchases off, its officers beside its
  start (their upgrades held at once) and its Field Support and Armoured Command trucks set up there, made each
  of the 25 squads its phase allows: no doctrine 11 (the Autocar, the Tetrarch and the Comet refused), the
  Royal Engineers 9 (the AVRE copy with the stock tree's node 11), the Commandos 1, the Commandos with the
  Tetrarch CS reward 1, the Royal Canadian Artillery 1, the Wasp reward 1, the C15TA reward 1 (the Kangaroo
  refused), each within 30 to 171 game seconds of the request. The AI drives its own trucks too: it set its
  Field Support truck up 55 m from where it was placed, later than the case's first window (runs
  `20261210T074650Z`, `075321Z`), so the harness's truck set-up orders again every 15 s while a truck stands
  unset.
- **Each vehicle**, spawned for the tester: its hit points the scaled ones (25), driven 20 m, and every armed one
  firing at a target in its range within 60 s (22).
- **What the player sees** (22 captures, the trucks set up and the tester's officers on the field, looked at
  against the layout): every icon loads; the HQ truck's page buttons and Back are gone on the vehicles'
  submenu, and its toggle on a shop page (both also checked by their marks: the toggle refused on a page, a
  page button refused on the submenu); the reward and doctrine alternatives show one at a time (the Kangaroo or
  the C15TA armoured truck, the Autocar or a Tetrarch, the Achilles or the Royal Artillery's Churchill); the
  Armoured Command truck's toggle only with the Royal Engineers (refused with no doctrine, the Commandos and
  the Royal Canadian Artillery), its submenu the five Churchills, the AVRE greyed without node 11.
- **The session's logs** against the day's 77 runs: no fatal SCAR or AI error; none of the copied actions and
  hits; new only seven actions the copies' models name that neither archive holds (`20mm_flak_tracer`,
  `act_sfx_metal_creek`, `act_sfx_sherman_recoil`, `mobile_overide`, `repair_default_rig_action`, `setskin1`,
  `tank_type`: Blitzkrieg's own lack) and the engine's texture-pack notes.
- **Regressions** on the build: `blitzkrieg_teams` British with its posted clicks (`20261210T084502Z`, 58 checks:
  the Field Support truck's teams made from cells 4 to 7 of its main page beside the submenu),
  `weapon_production_ui` British with posted clicks (`085519Z`, 8: the HQ truck's anti-tank and machine gun
  pages opened, two weapons made and one cancelled, Back), `weapon_production_pages` British and US (`080324Z`,
  16; `080459Z`, 14: the page button the US Supply Yard shares), `base_reinforcement_hq` British (`080625Z`,
  33), `ai_weapon_production` with the British AI (`083958Z`, 11; in `080809Z` the AI's Field Support truck,
  set up by `TZ_SetUpTruck`'s upgrades alone, left its first team queued for thirteen minutes; since 2026-12-27 the case
  sets it up as a player does, [runtime-testing.md](runtime-testing.md)), `game_options` British control and infantry only (`081222Z`, 9;
  `081442Z`, 24), `smart_retreat` British (`081656Z`, 60), `blitzkrieg_vehicles` US on the case's new form
  (`081853Z`, 224), 20 starts without a crash (`082341Z`).

## As built (Wehrmacht, 2026-12-10)

Plan: [plans/2026-12-10-blitzkrieg-vehicles-wehrmacht.md](plans/2026-12-10-blitzkrieg-vehicles-wehrmacht.md), on the
US and British machinery; its Measured section and Run record hold the facts this section rests on.

- **The buildings.** Blitzkrieg reorganised the Wehrmacht (its Sturm Armory makes the Panzer IV and the Ostwind, its
  Panzer Command neither, its Krieg Barracks neither the Grenadiers nor the mortar); Hedgefire keeps every stock squad
  where the stock game makes it and adds Blitzkrieg's: the HQ 3 (the motorcycle, the Schwimmwagen reward and the Opel
  Blitz, all requiring the Quarters), the Krieg Barracks 16, the Sturm Armory 15, the Panzer Command 7 with its heavy
  tank research (`gebaude_panzerfabrik_heavytank`, cell 9). 41 vehicles. The Goliath, which Blitzkrieg's Krieg
  Barracks also makes, stays out (its unit type is `vehicle_self_propelled`; not in the approved inventory).
- **Phases.** Many gates name the stock phases (`upgrade/axis/research/phase_2` to `_4`, "Escalate to Skirmish,
  Assault, Battle Phase"), which the stock HQ sells and the stock buildings require: kept, Hedgefire's own state.
- **One file, one cell.** A squad file holds one cell for every building that makes it: a stock squad another stock
  building makes at another cell than Blitzkrieg gives it is copied under the stock prefix (the motorcycle and the
  Schwimmwagen: the Quarters keeps the stock ones at cell 1, the HQ makes the copies at cell 2).
- **A second page Blitzkrieg's building lacks.** The Sturm Armory's five stock squads (cells 1 to 4) and Blitzkrieg's
  fifteen (cells 1 to 8, one per cell per doctrine) need twelve cells: Hedgefire gives it Blitzkrieg's submenu toggle
  (config `added_submenus`): Blitzkrieg's squads keep their cells on the main page, the stock squads take the submenu at
  their stock cells, each page one game's panel.
- **Gates.** All sixteen tree nodes the gates name are Blitzkrieg's own (none keeps the stock screen name) and stand
  for their doctrines (Defense, Blitzkrieg, Terror). Four reward medals: the 234/3, the 251/22 (the Pak 40
  half-track), the StuPa IV (in place of the StuG IV "upgrade" squad) and the Tiger (in place of the late Tiger); the
  stock Voss Tiger reward brings Blitzkrieg's reward Tiger ace in place of its Tiger ace, the stock Schwimmwagen reward
  the Schwimmwagen in place of the motorcycle. A doctrine's alternatives share a cell as in Blitzkrieg, one shown at
  a time (the engine reads a binary requirement by its own reason: the late StuG IV's OR on Terror hides it for the
  other doctrines).
- **Scale** (config `references`): the 251 variants on the stock 251, the 250/9 on the Panzer Elite's 250, the 234s on
  the 234 armoured car, the Panzer III and IV variants on the Panzer IV, the StuGs, Jagdpanzers and the StuPa on the
  StuG IV, the Grille on the Hummel, the Nashorn on the Marder III, the Panther D on the Panther, the late Tiger and the
  Sturmtiger on the Tiger. The copies whose vehicle is a stock entity take its numbers, and its price where it has none
  (`stock_prices`: the Opel Blitz truck's manpower, the King Tiger's fuel and time). Weapons by role and hit
  (config `weapon_references_note`).
- **Blitzkrieg's data errors** fixed or emptied (config `name_fixes`, `drop`): the PzB 41 half-track names its entity
  without the extension (`scripts/check-blitzkrieg-references.js` refuses such a name since 2026-12-10), two high
  explosive guns under the wrong folder, the Panther D's direct-fire gun under a name never shipped; fourteen criticals
  with a doubled underscore and six other names nothing answers.
- **Art.** 36 models, 125 icons, 13 actions, 2 munitions (2,600 files with the earlier armies'); the stormtrooper
  half-track's three soldier models are held-weapon blueprints; the copier also takes the textures a model's actions
  swap in from any folder (the 251/9's shared maps, the Sturmtiger's winter maps). Seven textures the meshes name
  and no archive holds get the file evidently meant (`art.stand_ins`; the layouts compared as images where the
  folder differs), with the 250/9's machine gun sounds and the Flak 43's recoil sample (2,610 files): the
  Flakpanzer 38(t)'s `marderiii_olc` (its `marderiii_ocl` beside it), the 2alftrack's `2ex_ax_halftrack_tc` (the
  stock half-track's team colour map, whose layout its `2ex_` maps keep), the 251/9's gloss, normal and specular
  maps under its own folder (the stock `races/shared_textures` ones), the 250/9's wreck normal map under
  `races/axis` (the stock Panzer Elite 250's), the Hetzer add-on's `tex_pe_camo_ocl` (the Jagdpanther camouflage's
  own occlusion map, whose diffuse and normal maps the same material names). Drawn with the default texture as in
  Blitzkrieg: the 250/9 gun mesh's dirt and gloss maps and the 251/9 Ausf. D's wreck map (no archive holds them,
  no other map has their layout), and the 234/3's normal map, which Blitzkrieg ships as a DXT texture of
  1024 x 533 pixels, a size the engine does not load ([measured](blitzkrieg-architecture.md#measured-in-game)).

### Verification (Wehrmacht, 2026-12-10)

`blitzkrieg_vehicles` (`--race axis --enemy-race axis --game-option SLOC=1`): red on the deployment before the copies
(all 41 squad blueprints missing, run `20261210T101638Z`), green with them (`20261210T115826Z`, 332 checks), and
green with the art's stand-ins and the AI's own doctrine choice turned off (`20261210T125000Z`, 343 checks: in
`123833Z` the stock AI's first doctrine request, waiting behind the case's, landed 166 s into the phase without a
doctrine and the AI made the Panther D that phase refuses; [runtime-testing.md](runtime-testing.md)).

- **Made in their buildings, by doctrine and reward.** The Wehrmacht AI, its own unit purchases off, its Quarters,
  Krieg Barracks, Sturm Armory and Panzer Command beside its start, the three phases and the heavy tank research held,
  made each of the 41 squads in the building the layout gives it: no doctrine 6 (the Flak 38 half-track and the
  Panther D refused), Defense 9 (the 234 Puma and Blitzkrieg's 234 refused), Blitzkrieg 12 (the StuPa IV refused),
  Blitzkrieg with the StuPa reward 1 (the StuG IV "upgrade" squad refused), Terror 8 (Blitzkrieg's Tiger refused),
  Terror with the Tiger reward 1 (the late Tiger refused), with the Voss Tiger reward 1 (Blitzkrieg's Tiger ace
  refused), the 234/3 reward 1 (the Puma refused), the 251/22 reward 1, the Schwimmwagen reward 1 (the motorcycle
  refused), each within 30 to 401 game seconds of the request.
- **Each vehicle**, spawned for the tester: its hit points the scaled ones (41), driven 20 m (41), and every armed
  one firing at a target in its range within 60 s (38: the Möbelwagen in its ground mode, ordered once it stands, as
  moving puts its gun in its anti-aircraft mode; the Sturmtiger by its targeted ability at a spot revealed 2 s
  before, as its sight is 20 m).
- **What the player sees** (24 captures, the four buildings' pages by doctrine, looked at against the layout): every
  icon loads; the Krieg Barracks and the Sturm Armory open their submenus by their toggles with every doctrine, the
  right arrow on the main page and the back arrow on the submenu; the Krieg Barracks' teams on its main page at
  cells 5 to 8; the Sturm Armory's own squads on its submenu at cells 1 to 4; a doctrine's vehicles greyed without
  it; the HQ's motorcycle and Opel Blitz greyed without a Quarters, as their requirements say. The Panzer Command
  stands in the tester's territory (outside it every button shows greyed: runs `20261210T103224Z`, `111539Z`).
- **The session's logs:** no fatal SCAR or AI error; the art log's default textures were the eleven above in
  `115826Z` and the four Blitzkrieg lacks itself since the stand-ins (`123833Z`, `125000Z`).
- **Regressions** on the build: `weapon_production_pages` Wehrmacht (`20261210T112326Z`, 14 checks),
  `base_reinforcement_hq` Wehrmacht (`112500Z`, 32), `ai_weapon_production` with the Wehrmacht AI (`112640Z`, 11),
  `game_options` Wehrmacht control and infantry only (`113044Z`, 7; `113301Z`, 22), `smart_retreat` Wehrmacht
  (`113502Z`, 60), `blitzkrieg_vehicles` British (`113648Z`, 239) and US (`114143Z`, 226), 20 starts without a
  crash (`114532Z`), `blitzkrieg_teams` Wehrmacht with its posted clicks (`120606Z`, 56: the Krieg Barracks' teams
  on its main page beside the submenu).
- **Not covered in game:** the buttons pressed by a player: the owner's [manual scene](#manual-scene).

### Manual scene

`tests/runtime/play/blitzkrieg_vehicles.scar`, for the owner to press the buttons a case cannot: a few seconds
after the mission starts, plenty of resources and command points, the map revealed, the opponent's AI off, and the
army's buildings whose panels Blitzkrieg's vehicles join placed in the player's territory (the British: the Field
Support and Armoured Command trucks to set up, and the officers whose upgrades their vehicles need); the
Wehrmacht's three phases given. A doctrine is chosen in the commander tree; a reward vehicle needs its reward
chosen in the army builder before the game.

```text
python scripts/run-runtime-test.py --play blitzkrieg_vehicles --race allies --enemy-race axis
python scripts/run-runtime-test.py --play blitzkrieg_vehicles --race allies_commonwealth --enemy-race axis
python scripts/run-runtime-test.py --play blitzkrieg_vehicles --race axis --enemy-race allies
python scripts/run-runtime-test.py --play blitzkrieg_vehicles --race axis_panzer_elite --enemy-race allies
```

## As built (Panzer Elite, 2026-12-10)

Plan: [plans/2026-12-10-blitzkrieg-vehicles-panzer-elite.md](plans/2026-12-10-blitzkrieg-vehicles-panzer-elite.md), on the
machinery of the three earlier armies; its Measured section and Run record hold the facts this section rests on.

- **The buildings.** 39 vehicles: the HQ 2 (Blitzkrieg's recon motorcycle, the Flak 38 Opel Blitz, which requires
  a Logistik Kompanie), the Logistik Kompanie 11 with Blitzkrieg's research (`upg_logistikkompanie`, which five of
  them require), the Panzer Artillerie Kommand 18, the Panzerjäger Kommand 8. The Kampfgruppe Kompanie adds none.
- **The Logistik Kompanie** is also the weapon shop: its pages and the vehicles' submenu never show together
  (`shops[].page_mark`, as the British HQ truck's), and Blitzkrieg's half-tracks on its main page (cells 1 to 4)
  carry weapon production's open mark, absent, as the shop's own buttons do, so a shop page hides them: without
  it the 250 mortar half-track stood at cell 4 of the anti-tank and machine gun pages, which leave that cell free
  (runs `20261210T142125Z`, `153043Z`; the first shop building with Blitzkrieg's squads on its main page, the
  British trucks' being on their submenu). Its two pages hold everything only so: the building's own
  buttons (the anti-tank grenade and squad size upgrades, the defensive bombardment) show on the main page alone,
  as the shop's page buttons do (config `main_page_own_buttons`); its three own squads, which Blitzkrieg's main page
  displaces, stand on the submenu; and the research, which finds no cell free on both pages (the stock grenade
  upgrade holds Blitzkrieg's cell 9), stands on the submenu beside the vehicles that need it.
- **Two added submenus.** The Panzer Artillerie Kommand and the Panzerjäger Kommand get Blitzkrieg's toggle (config
  `added_submenus`, the Sturm Armory's ruling): Blitzkrieg's squads on the main page at its cells, the stock squads
  on the submenu at their stock cells, weapon production's teams on the main page.
- **Gates.** The doctrines Scorched Earth, Tank Hunter and Luftwaffe; fourteen Blitzkrieg tree nodes standing for
  them; nine reward medals; the stock light and heavy arms upgrades the two Kommands sell, which Blitzkrieg's
  Panzerjäger vehicles (Jagdpanther, Jagdpanzer IV/70, Jagdtiger) and Panzer Artillerie vehicles (the Tigers, the
  Panther G) ask each with the other's absence. A requirement on Blitzkrieg-only state goes from a table of
  requirements and becomes a branch that never holds in an OR (the Logistik research's Truppenforschung, a
  Blitzkrieg building, goes: [blitzkrieg-architecture.md](blitzkrieg-architecture.md#copying-from-blitzkrieg),
  rule 5). A full requirement table (the stock table holds seven slots: the Jagdpanther's and the Jagdtiger's) makes
  room for the page mark by emptying a requirement it repeats: their tree node, which turns into the doctrine they
  already require.
- **Scale** (config `references`), the copies whose vehicle is a stock entity priced once per entity (the Panzer
  Elite Panzer IV, which Blitzkrieg's Tank Hunter Panzer IV and its copy of the stock squad share); numbers without a
  ratio and weapons by role in config `number_references_note` and `weapon_references_note`.
- **Blitzkrieg's data errors** fixed or emptied: the 250 mortar half-track names its three grenade upgrades with a
  leading space, the Jagdtiger its high explosive gun under the wrong folder (`name_fixes`); the Jagdtiger wreck's
  rebuilt squad and entity, which Blitzkrieg never shipped (`drop`, as the Sturmtiger's).
- **Art.** 14 models, 52 icons, 6 actions (3,019 files with the earlier armies'); eight stand-ins and four names
  Blitzkrieg lacks itself (config/blitzkrieg-copies.json `stand_ins_note`).
- **Shared files.** Blitzkrieg's submenu toggle (`abilities/building_submenue`) now also hides while a shop page is
  open, since the Logistik Kompanie is the first shop to carry it (no other building has a shop page); the
  Panzer Elite shop's page buttons hide while the vehicles' submenu is open. The earlier armies' 722 other copies
  keep their bytes.

### Verification (Panzer Elite, 2026-12-10)

`blitzkrieg_vehicles` (`--race axis_panzer_elite --enemy-race axis_panzer_elite --game-option SLOC=1`): red on the
deployment before the copies (38 of the 39 squad blueprints missing, the Panzer III N squad having come with the
Wehrmacht copy; run `20261210T132828Z`); the first run on the copies (`133124Z`, 361 checks) found the four faults
of the plan's Run record (item 14); green with their fixes (`140008Z`, `141222Z`, 362 checks each) and again with
the shop pages' fix below (`154455Z`, 362 checks).

- **Made in their buildings, by doctrine, reward and arms upgrade.** The Panzer Elite AI, its own unit, commander
  tree and tech purchases off ([runtime-testing.md](runtime-testing.md)), its Logistik Kompanie, Kampfgruppe
  Kompanie, Panzer Artillerie Kommand and Panzerjäger Kommand beside its start and Blitzkrieg's Logistik research
  held, made each of the 39 squads in the building the layout gives it, in fifteen phases: no doctrine 8 (the 253
  observation half-track, the Hotchkiss and the Hetzer refused), Scorched Earth with the light arms 7 (the Tank
  Hunter Panzer IV and the Luftwaffe Panther refused), Tank Hunter with the light arms 8 (the two Tigers, the Tank
  Hunter Panther and Blitzkrieg's Panzer IV refused), Tank Hunter with the heavy arms 3 (the Jagdpanther and the
  Jagdtiger refused), Luftwaffe 3 (the Luftwaffe Geschützwagen refused), and ten reward phases 1 each (each refusing
  the vehicle its reward replaces), within 30 to 329 game seconds of the request.
- **Each vehicle**, spawned for the tester: its hit points the scaled ones (39), driven 20 m (39), and every armed
  one firing at a target in its range (36; the 250 mortar half-track and the Wespe by their barrages).
- **What the player sees:** the three buildings' submenus opened by their toggles with each doctrine (12, the
  captures looked at); on the Logistik Kompanie a shop page refuses the vehicles' toggle and the submenu a page
  button; the two Kommands' teams on their main pages (`blitzkrieg_teams` below).
- **The shop's pages** (found by looking, fixed): Blitzkrieg's half-tracks on the Logistik Kompanie's main page
  showed on a shop page wherever its weapons left a cell free, the 250 mortar half-track at cell 4 of the anti-tank
  and machine gun pages (`weapon_production_pages` `142125Z`, its captures; `weapon_production_ui` `153043Z`); they
  carry the open mark now ([as built](#as-built-panzer-elite-2026-12-10)), and the pages show only their weapons and
  Back (`weapon_production_pages` `154250Z`, 14 checks, its captures looked at).
- **The session's logs:** no fatal SCAR or AI error; of the vehicles' textures only the 250/9 gun mesh's dirt and
  gloss maps drawn with the default, which Blitzkrieg lacks itself (the log's other defaults are the stock map's
  and interface's own).
- **Regressions** on the build: `weapon_production_pages` Panzer Elite (`142125Z`, 14 checks), `base_reinforcement_hq`
  Panzer Elite (`142308Z`, 32), `game_options` Panzer Elite control and infantry only (`142845Z`, 7; `143107Z`, 22),
  `smart_retreat` Panzer Elite (`143320Z`, 55), `blitzkrieg_vehicles` Wehrmacht (`143511Z`, 344), British (`144217Z`,
  248) and US (`144705Z`, 233), 20 starts without a crash (`145147Z`), `blitzkrieg_teams` Panzer Elite with its posted
  clicks (`151912Z`, 70: each team made in its building at its price and time, crewed, firing), `weapon_production_ui`
  Panzer Elite with its posted clicks (`153043Z`, 8).
- **`ai_weapon_production` with the Panzer Elite AI:** green once in three (`151451Z`, 11). `142447Z` and `150957Z`
  failed its rifle-or-machine-gun and hand-over checks, every weapon laid by the shop, as `20261206T070458Z` had
  before this stage: from game minute 4 every receiving squad of that AI held an item per man. This stage touches
  neither the module, the AI's scripts nor the Panzer Elite infantry. Cause measured on 2026-12-11 and left as it
  is by the owner: the AI's own squad packages fill its receivers
  ([weapon-production.md](weapon-production.md#measured-2026-12-11-the-panzer-elite-ais-weapons-on-the-ground)).
- **The full regression set** after the four armies, on the commit of this stage: every case passing for every
  army but two failures outside row 5, and 20 clean starts ([roadmap.md](roadmap.md#verified-together-2026-12-10)).
- **Not covered in game:** the buttons pressed by a player: the owner's [manual scene](#manual-scene).

## Proposed inventory (2026-12-09, for the owner's approval)

Read from `reference/blitzkrieg` (the patch layer over the base) against the stock data: the vehicle
squads the stock game lacks that a Blitzkrieg building makes (its `spawner_ext` squad table), folded
by their vehicle entity. The names are read from Blitzkrieg's file names and checked against its strings when the build copies them. Blitzkrieg makes all of them in **stock buildings** whose production lists it
extends, but one (its own Airborne barracks), so each goes to the same building in Hedgefire: the
placement is Blitzkrieg's own. Found by `bk-vehicle-builders` and `bk-vehicle-families` (session
scratch, to become the inventory script of the build).

**Not counted:** towed guns and their crews (row 2's teams, done: the 37 mm, 57 mm, 76 mm, 1897, Pak
36/38/40, LeIG 18, howitzers, Nebelwerfers, the 17-pounder's towed version), gliders and every other
call-in (Blitzkrieg's glider buildings drop them), and variants, which count once with their vehicle:
`_fhq` (forward HQ), `_glider`, `_build` (a call-in made buildable), `_reinforce`, `_th` / `_ts` /
`_luft` (doctrine versions), `_ace` / `_reward`, `_starting` / `_single`, and the `test` files.

| Army | Building | New vehicles |
| --- | --- | --- |
| US | Motor Pool | Autocar 75 mm gun truck, jeep with Calliope rockets, M15A1 and M16 anti-aircraft half-tracks, M20 armoured utility car and M20 command car, M21 mortar half-track, T48 57 mm gun motor carriage, M24 Chaffee, M8 Scott, a Stuart (`stuart_squad`), WC54 Dodge ambulance |
| US | Tank Depot | M4A3 Sherman, M4A3E8 Sherman, M4A3E2 Jumbo (75 and 76 mm), M4 Sherman 105 (armoured), M36 Jackson and M36B1, M7 Priest |
| US | Headquarters | Jeep with .50 cal, armoured jeep with .50 cal, jeep with recoilless rifle, CCKW ammunition truck |
| British | HQ truck | C15TA ambulance, Bren carrier (Royal Engineers repair), Wasp flamethrower carrier, Daimler armoured car, Daimler scout car |
| British | Field Support truck | C15TA armoured truck, Autocar 75 mm gun truck, M16 anti-aircraft half-track, M21 mortar half-track, T48 57 mm gun motor carriage, Stuart (recce), Tetrarch and Tetrarch CS |
| British | Armoured Command truck | Churchill Mk VI, Churchill Mk VII and Mk VII QF 75 mm, Churchill 95 mm, Comet, Crusader AA, M10 Achilles, Sherman V |
| Wehrmacht | Krieg Barracks (`platoon_support_building`) | Sd.Kfz. 250/9 and 234/3 and 234 Puma armoured cars, Sd.Kfz. 251 half-tracks (Flak 38, KwK 37, mortar, Pak 36, Pak 40, Panzerbüchse 41, stormtroopers), Sd.Kfz. 11, Flakpanzer 38, Panzerwerfer 42 |
| Wehrmacht | `company_support_building` | Panzer III N, Panzer IV Ausf. E, H and J, Panzer IV command tank, StuG III and StuG IV (late), Jagdpanzer IV L/48 and L/70 (A), Möbelwagen, Grille |
| Wehrmacht | `battalion_support_building` | Panther Ausf. D, Tiger (late), Sturmtiger, Sturmpanzer IV (`stup_iv_blitz`) |
| Panzer Elite | Logistik Kompanie | Sd.Kfz. 221 (Panzerbüchse 41), 234/4 Pak 40, 250/9, 250 with KwK 36, 251 ambulance and 253 observation half-tracks |
| Panzer Elite | Panzerjäger Kommand | Jagdpanzer IV (L/48 and late), Jagdpanther, Jagdtiger, Nashorn, Geschützwagen, Ferdinand/Elefant (Blitzkrieg lists it under the Wehrmacht's squads) |
| Panzer Elite | Panzer Artillerie Kommand | Panther Ausf. D and G, Panzer III N, Panzer IV Ausf. G and J, Panzer IV observation tank, Panzer IV short-barrelled, Tiger (early and late), Hetzer Flamm, Wespe, Marder III and Geschützwagen (Luftwaffe versions) |
| Panzer Elite | Headquarters | Opel Blitz with Flak 38 |

**Questions for the owner** (with the table; answered on 2026-12-09, [Decisions](#decisions-owner-2026-12-09),
but for the Airborne barracks' armoured jeep and the building names, which the build settles): the
stock vehicles Blitzkrieg also makes in a building
(the US Pershing and Hellcat in the Tank Depot, the British Kangaroo carrier, the Panzer Elite
Hetzer, Marder III, Panzer IV and recon motorcycle, each on its stock entity) — add them there as
Blitzkrieg does, or keep them as they are; the vehicles Blitzkrieg's
own Airborne barracks makes (an armoured jeep), which Hedgefire does not have; the ace and reward
tigers, which Blitzkrieg makes in buildings; and the Wehrmacht's building names, read in game before
the build.
