# Blitzkrieg vehicles

Blitzkrieg's vehicles join Hedgefire's production buildings, each army's in the place that fits it,
copied into Hedgefire with everything they need, so Blitzkrieg need not be installed. Requested by
the owner on 2026-12-07 ([roadmap](roadmap.md#requests-of-2026-12-07)); the copies follow the rules of
[blitzkrieg-architecture.md](blitzkrieg-architecture.md), as Blitzkrieg's weapons did
([blitzkrieg-weapons.md](blitzkrieg-weapons.md)).

Status: **requested and scoped on 2026-12-07**; the [inventory](#proposed-inventory-2026-12-09-for-the-owners-approval)
and its placement **approved by the owner on 2026-12-09** ([Decisions](#decisions-owner-2026-12-09)),
to be built army by army, the US first. Last in the order of work (owner, 2026-12-07), after smart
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
  cell, page and gates, by `bk-production` (session scratch, to become the inventory script).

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
