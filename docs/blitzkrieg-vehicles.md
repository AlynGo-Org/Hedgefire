# Blitzkrieg vehicles

Blitzkrieg's vehicles join Hedgefire's production buildings, each army's in the place that fits it,
copied into Hedgefire with everything they need, so Blitzkrieg need not be installed. Requested by
the owner on 2026-12-07 ([roadmap](roadmap.md#requests-of-2026-12-07)); the copies follow the rules of
[blitzkrieg-architecture.md](blitzkrieg-architecture.md), as Blitzkrieg's weapons did
([blitzkrieg-weapons.md](blitzkrieg-weapons.md)).

Status: **requested and scoped on 2026-12-07**; the [inventory](#proposed-inventory-2026-12-09-for-the-owners-approval),
its placement and the gates **approved by the owner on 2026-12-09** ([Decisions](#decisions-owner-2026-12-09));
the [design](#design-2026-12-09) written the same day; to be built army by army, the US first. Last in the order of work (owner, 2026-12-07), after smart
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
  only a doctrine brings cannot be built.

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
  `_22`, `_03`, `allied_infantry_03`, `_33`; the stock trees have `allied_armor_02` only), and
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
   `required_none` and is listed in the report.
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
  dropped. A condition on state Hedgefire never has stays and is false, with what it names copied so it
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
  (`shell_he_75mm`, `shell_heat`) and 11 firing and wreck actions: 1,121 files, 121 MB, with the
  weapons'. A model the blueprint lists may be a motion object with no mesh (the M21's mortar gunner).
  Textures the meshes name that no archive holds get the file evidently meant (`art.stand_ins`): the
  M20's occlusion map the M8 Greyhound's, which its visible mesh uses; the 76 mm Shermans' maps named
  with the words in another order (`tex_al_sherman_dif_76` for `tex_al_sherman_76_dif`). Silent as in
  their own games: the half-tracks' `50_cal_ringout_test_2` (the stock M3's model names it too) and
  the shell hit sounds Blitzkrieg's HE and HEAT actions name.
- **Other builds that read the mod's data:** the smart retreat leaves Blitzkrieg's WC54 ambulance out of
  the retreat points with the half-tracks ([smart-retreat.md](smart-retreat.md)); the lobby's Infantry
  only option locks the new vehicles with the stock ones ([game-options.md](game-options.md)).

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
