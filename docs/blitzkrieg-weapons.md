# Blitzkrieg weapons

Blitzkrieg's infantry and crew-served weapons join Hedgefire's weapon shops: its hand-held weapons on
the shops' pages beside the stock ones, and its team weapons on a page of their own, heavy weapons,
which makes the crewed team. Every shop then has four pages by kind. Request 3 of the owner's batch of 2026-12-05
([roadmap](roadmap.md#batch-of-2026-12-05)). The shops and their pages:
[weapon-production.md](weapon-production.md).

Status: **designed and approved by the owner on 2026-12-05** (after the agent's review and the owner's). The inventory is final (2026-12-06, below), the shops' four pages are built and verified (2026-12-06, [weapon-production.md](weapon-production.md#1-pages)), and the hand-held weapons are built and verified (2026-12-06, [below](#verified-the-hand-held-weapons-2026-12-06)), and so are the team weapons (2026-12-06, [below](#verified-the-team-weapons-2026-12-06)); all of it verified with the batch's whole set of cases on 2026-12-07 ([roadmap.md](roadmap.md#verified-together)), and the owner's manual test is pending. Not released (releases are on hold). The plan: [plans/2026-12-05-request-batch.md](plans/2026-12-05-request-batch.md).

## Decisions (owner, 2026-12-05)

- Every distinct Blitzkrieg hand-held and team weapon, each for the army that has it in Blitzkrieg;
  variants of one weapon count once; not the guns of Blitzkrieg's own vehicles.
- Hand-held weapons join the infantry and anti-tank pages of the weapon shops, with the same unlock
  steps; squads pick them up and drop them as today; the AI buys them.
- Team weapons get a page of their own, heavy weapons, in each army's shop, which makes the crewed
  team; it opens with the second unlock step; the AI builds them.
- The agent's call: grenades, rifle grenades, mines, barrages and other thrown or fired abilities are
  abilities, not weapons, and stay out.

Answers to the design review (owner, 2026-12-05):

- A page holds at most ten weapons (the British HQ truck nine), and the allied infantry page alone
  would reach about fifteen, so every shop gets **four pages by kind**: anti-tank, rifles and
  submachine guns, machine guns, and heavy weapons. The rifles and machine gun pages open with the
  first unlock step, the anti-tank and heavy weapons pages with the second. The stock infantry page
  is split into the rifles and machine gun pages.
- Hand-held weapons stay **shared** between the two armies of a side, as today (the US shop also
  sells British weapons); **heavy weapons** are sold only by the shop of the army that has them in
  Blitzkrieg.
- **Statistics on the stock scale:** each weapon takes the range of the stock weapon of its class
  (a Blitzkrieg MG34 the MG42's 40 m, not 60 m), and keeps Blitzkrieg's differences in damage and
  accuracy relative to that weapon. The owner withdrew Hedgefire's own range increases on 2026-11-26
  ([changes.md](changes.md)).

## Decisions (owner, 2026-12-07, after playing the manual scene with the US)

These replace the heavy weapons page of the decisions above; the revision's design is still to be
written and approved.

- **The weapon shops make no people, only weapons.** A weapon on its own (hand-held, no crew) stays in
  the shops, where weapons have always been bought. A new team, which has its own men, weapon and
  abilities, is bought in one of the army's production buildings, chosen by what the team is: the
  building that makes the army's stock team of the same kind (machine gun teams where the army's
  machine gun team is made, mortars beside its mortar, and so on). The table of which team goes to
  which building comes to the owner for approval.
- **A copied weapon brings everything that belongs to it.** The US 81 mm mortar's shells hit the
  ground with no effect and no sound; every copy must carry its effects and sounds, firing, impact
  and the rest.
- **Defects seen in the scene, to be identified and fixed in every army:** one hand-held weapon is
  not held, its soldier standing in a broken pose (the owner's screenshot, the M1941 Johnson as far
  as the picture shows); the `.30 cal M1919A4` and `.50 cal M2HB` machine gun teams show no gun.
- **The US 76 mm anti-tank gun's range is 1.5 times** what it has now (owner, 2026-12-07), an
  exception to the stock scale above; built with these weapons' revision.
- **Where each team is bought** (the table the owner approved on 2026-12-07, every army as proposed:
  the building that makes the army's stock team of the same kind, read in the stock production
  lists, and never the British HQ truck, which is a weapon shop; every building has the free cells):

  | Army | Team | Building | Beside |
  | --- | --- | --- | --- |
  | US | M1919A4 and M2HB machine guns, M1 81 mm mortar | Weapon Support Center | the stock machine gun and mortar teams |
  | US | M3 37 mm and M5 76 mm anti-tank guns, M1A1 75 mm pack howitzer | Motor Pool | the stock 57 mm anti-tank gun (the howitzer is a towed gun as well) |
  | British | 2-inch and 4.2-inch mortars, 75 mm Mle 1897 gun, M1A1 pack howitzer | Field Support Truck | Sappers, Captain and Stuart (the British make no such team in their stock production) |
  | Wehrmacht | Pak 36, Pak 40 and Pak 43 anti-tank guns, LeIG 18 infantry gun | Krieg Barracks | the stock Pak 38 and mortar |
  | Panzer Elite | Granatwerfer 36 and 42 mortars | Kampfgruppe Kompanie | the 250 mortar half-track |
  | Panzer Elite | Pak 36 and Pak 40 anti-tank guns | Panzerjäger Kommand | the Marder III |
  | Panzer Elite | 300 mm Nebelwerfer | Panzer Artillerie Kommand | the Panzer Elite's artillery |

  With the teams gone from the shops, their heavy weapons page has nothing left to sell.
- **What a team needs in its building** (owner, 2026-12-07, asked when the move was built): both
  unlock steps of its army, as on the heavy weapons page (the US Level 2 Production, the British Armor
  Command Truck, the Wehrmacht Sturm Armory, the Panzer Elite Kampfgruppe Kompanie Upgrade), not the
  building alone and not Blitzkrieg's own caps and doctrines.
- Order of work (owner, 2026-12-07): smart retreat's revision 2, then these weapons, then the
  sniper spotter's revision 2, then pick-up for every infantry squad
  ([squad-weapons.md](squad-weapons.md#decisions-owner-2026-12-07)), then Blitzkrieg's vehicles
  ([blitzkrieg-vehicles.md](blitzkrieg-vehicles.md)).

Read on 2026-12-07 in the owner's game logs (the scene of that day): the sound log could not open
`sound\weapons\m1919a6\m1919_a6_ringout`, `sound\weapons\50cal\50_cal_ringout_test_2`,
`sound\weapons\cw_37mm\...` and several explosion and debris sounds; the warnings log holds about
10,200 "SPDx10 -- Unable to create vertex declaration" errors (`CreateInputLayout`, E_INVALIDARG),
all in the two minutes the teams were on screen. Which of them stock runs show too is to be measured
against a stock run before any is called a defect of the copies. Read in the files since
([the copies' effects and sounds](#built-the-copies-effects-and-sounds-2026-12-07)): the M1919A6's
ringout and the 37 mm gun's canister blasts are Blitzkrieg's own misspelt names, which now play the
sound each meant; `50_cal_ringout_test_2` is named by no file of the mod or of the stock game, only by
Blitzkrieg's own half-track models.

## What Blitzkrieg has

Read in `reference/blitzkrieg` (5.3.6, base and patch layers) against the stock data: 464 weapon
files, 210 slot items and 69 team weapon entities that the stock game lacks.
`scripts/inventory-blitzkrieg-weapons.js` narrows them to the list below and writes it, with every
item's weapon, squads, makers, folded variants and the reasons each other file stays out, to
[`config/blitzkrieg-weapons.json`](../config/blitzkrieg-weapons.json) (`--check` verifies it against
the reference data). Final on 2026-12-06: 11 hand-held and 19 team weapons (24 before the guns their
crews cannot move were counted as positions the same day, [below](#positions)).

**What counts** (the script's rules):

- A **hand-held** weapon is a Blitzkrieg-only slot item a squad holds as its own weapon (owner
  squad, weapon type squad, hardpoint 1, not a vehicle's or a position's mount) that a Blitzkrieg
  upgrade or squad gives; its army is that upgrade's or squad's folder. Out: abilities (accessory
  and player items: grenades, mines, barrages, the scoped Kar98 the Grenadiers fire by ability, the
  Panzerfaust 100), markers, items on a weapon a stock item already carries (the Fallschirmjäger
  Panzerschreck, the Gebirgsjäger G43, the Brandtrupp flamethrower), the line infantry's own rifles
  (the Rangers' Garand, the SAS Lee-Enfield), items no upgrade or squad gives (the commandos' Boys and
  Lee-Enfield sniper rifle, the M1903 HEAT launcher), and the stormtroopers' carried 50 mm mortar,
  which is the Granatwerfer 36 team's weapon.
- A **team** weapon is a Blitzkrieg-only entity with `team_weapon_ext` whose squad an army's
  building, gun position or call-in makes; Blitzkrieg makes several from positions an engineer
  builds, and a position's gun folds into the mobile version of its weapon (the .50 cal's into the
  M2HB tripod). A gun its crew cannot move (`team_weapon_type` `tp_stationary`, as the stock Bofors,
  Flakvierling and 3-inch emplacement) is a position whatever its name. Out: entities whose main
  weapon a stock team fires (the commandos' 3-inch mortar, the Fallschirmjäger mortar, the single
  25-pounder, 88, Bofors and howitzer), positions without a mobile version (the Maxson, the 107 mm
  mortar, the Flak 38 and the Flak 43: [Positions](#positions)), and weapons no army makes in play
  (the MG34 team and the 1897 howitzer, which only their own files name).
- **Variants count once:** the suffixes `_single`, `_starting`, `_stellung`, `_fhq`, `_nest`,
  `_gunnest`, `_bunker`, `_emplacement`, `_mobile`, `_securement`, `_folded`, `_dummy`, unit names
  (`_commandos`, `_fsj`, `_82nd`, `_gebirgs`), `copy of`, one weapon file, or equal statistics.

| Army | Hand-held | Team (the heavy weapons page) |
| --- | --- | --- |
| US | M1919A6 and M1941 Johnson light machine guns, M3 grease gun, M12 shotgun, M9 bazooka with M6A3C rockets (also British) | M1919A4 and M2HB machine guns, M1 81 mm mortar, M3 37 mm and M5 76 mm anti-tank guns, M1A1 75 mm pack howitzer |
| British | Sten | 2-inch and 4.2-inch mortars, 75 mm Mle 1897 gun, M1A1 75 mm pack howitzer |
| Wehrmacht | MG34 (also Panzer Elite), StG44 with ZF4 scope, Panzerbüchse 39, Granatbüchse 39 | Pak 36, Pak 40, Pak 43, LeIG 18 |
| Panzer Elite | G43 with scope | Granatwerfer 36 (50 mm) and 42 (120 mm), Pak 36, Pak 40, 300 mm Nebelwerfer |

The hand-held weapons are shared by the two armies of a side, as today; each team belongs to the
army that makes it in Blitzkrieg, so a weapon both armies make (the Pak 36 and 40) is on both shops'
heavy pages.

**Pages** (weapons, stock + Blitzkrieg, against the cells): the allied anti-tank page 4 + 1 of 9,
machine guns 4 + 2 of 9, rifles 4 + 3 of 9 (the flamethrower and the rifle grenade with the rifles);
the axis anti-tank page 2 + 2 of 10, machine guns 2 + 1, rifles 5 + 2; the heavy pages US 6 of 10,
British 4 of 9, Wehrmacht 4 of 10, Panzer Elite 5 of 10. The script fails if a page overflows.

**Scale.** Each weapon takes the ranges of the stock weapon of its class, by army or side, and keeps
Blitzkrieg's damage, accuracy and rate of fire relative to Blitzkrieg's own version of that stock
weapon (each entry's `reference`; Blitzkrieg overrides all but the Wehrmacht howitzer's, which it
inherits):

| Class | Allied reference | Axis reference |
| --- | --- | --- |
| Light machine gun | BAR | MG42 |
| Submachine gun, shotgun | Thompson | MP40 |
| Assault rifle | | MP44 |
| Scoped rifle | sharpshooter rifle | sharpshooter rifle |
| Anti-tank launcher | bazooka | Panzerschreck |
| Anti-tank rifle | Boys rifle | Boys rifle |
| Grenade launcher | rifle grenade | rifle grenade |
| Heavy machine gun | .30 cal M1917 | MG42 |
| Mortar | US 60 mm; British 3-inch | GrW 34 81 mm |
| Anti-tank gun | 57 mm (the 6-pounder's) | Pak 38 |
| Howitzer, infantry gun | US 105 mm; British 25-pounder | the Wehrmacht 105 mm |
| Rocket launcher | | 150 mm Nebelwerfer |

## Design

### Copies

Every weapon is copied by `scripts/build-blitzkrieg-weapons.js` from `reference/blitzkrieg` (patch
layer first) following the checklist in
[blitzkrieg-architecture.md](blitzkrieg-architecture.md#copying-from-blitzkrieg): its slot item,
weapon, upgrade or squad and entity blueprints, criticals, models, animations, textures, icons, sounds
and strings, recursively, under `hedgefire_bk_` names where a stock file of the same path exists,
with every reference moved to the copies and every gate on Blitzkrieg-only state removed. Art comes
from Blitzkrieg's archives at build time (`BKArt.sga`, `BKSound.sga`), never at run time; a headless
check fails the build if any reference resolves only to Blitzkrieg.

**Scaling.** For every copied weapon the build names the stock weapon of its class (a light machine
gun the MG42 or the BAR, a submachine gun the MP40 or the Thompson, a scoped rifle the sharpshooter
rifle, an anti-tank gun the Pak 38 or the 57 mm, and so on; the table is recorded here with the
inventory), sets the copy's ranges to that weapon's, and scales its damage, accuracy and rate of fire
by Blitzkrieg's ratio to Blitzkrieg's own version of that stock weapon, so a weapon that is stronger
in Blitzkrieg stays stronger by the same proportion.

### Hand-held weapons

Each joins `config/weapon-production.json` like the stock weapons: its side's list, page (anti-tank
for rockets and anti-tank rifles, machine guns, or rifles and submachine guns), price and time
(Blitzkrieg's upgrade cost
where it sells the weapon, else the stock weapon of its class), a ground version, a held model for
every soldier who can hold it ([held-weapon-models.md](held-weapon-models.md)), its icon, and an AI
preference. Squads hold it within their item slots
([squad-weapons.md](squad-weapons.md)), and its Drop button joins the others.

### Team weapons

Each shop's two page toggles become four (anti-tank, rifles and submachine guns, machine guns, heavy
weapons), with the same submenu pattern and icons in the same family. The four fit the main view's
free cells of every shop (stock cells read in the data): the US Supply Yard uses 1 and 2, so 8 to 11
are free; the Kampfkraft Centre uses 1 to 4; the Logistik Kompanie uses 1 to 3, 6, 9 and 10, so 5, 7,
8 and 11; the British HQ truck uses 1 to 4, 6 and 9 and shows its build menu at 5, so 7, 8, 10 and 11.
The layout probe confirmed the cells (built 2026-12-06; the Logistik's first choice, 4, has no
ability button: [weapon-production.md](weapon-production.md#1-pages)). On a page, the truck has nine
cells for weapons; the build fails if any page holds more weapons than its shop's cells. The heavy weapons page
lists the army's Blitzkrieg team weapons; each makes the crewed team at the building's spawner with
the price, time and population of its Blitzkrieg squad; the page needs the second unlock step.

The stock infantry page's weapons move to the rifles and machine gun pages, so the weapon production
cases (`weapon_production_ui`, `weapon_production_locks`, `weapon_production_delivery`, the AI cases)
and the manual scene follow the four pages; the AI module chooses its page as before, anti-tank
while the enemy has vehicles, and otherwise a rifle or a machine gun by its preference list. Each team follows crew flight
([crew-flight.md](crew-flight.md)) when its weapon needs two men. The AI module that buys weapons
([weapon-production.md](weapon-production.md#8-the-ai)) gains a heavy weapons budget: one team at a
time, preferring anti-tank guns while the enemy has vehicles.

### Size and credit

The art adds to the release; its size is measured and reported with the build. The release notes and
the README name the Blitzkrieg Mod team as the source of the copied weapons, as they are of the held
machine guns' models.

## Built: the hand-held weapons (2026-12-06)

**Copies.** `scripts/build-blitzkrieg-weapons.js` (settings `config/blitzkrieg-copies.json`, report
`reports/blitzkrieg-weapons-copies.json`) writes 28 attribute files: per weapon its weapon, its slot
item and, where the shop sells Blitzkrieg's, its ground version; the two projectiles only Blitzkrieg
holds (the Panzerbüchse's shell, the Granatbüchse's 30 mm grenade). Two weapons have a stock file's
path and are copied under `hedgefire_bk_` names (the M3 and the Sten). Names and help texts are
Hedgefire's (19020800 onward, `scripts/lib/localization.js`). Each item takes one item slot
([squad-weapons.md](squad-weapons.md)); the M12 drops nothing (Blitzkrieg's drops a BAR), and the
anti-tank rifles drop the shops' own ground versions (Blitzkrieg's names none that exists).

**Scale** (the report's `scaling`; values written as 32-bit floats): ranges are the reference's;
damage and accuracy are the reference's times Blitzkrieg's ratio to its own version of the reference
(the means over the fields, accuracy at most 1), only where the copy and the reference hit alike (both
by an area or both directly); the firing times are scaled pair by pair only where the copy and the
reference fire alike (`burst.can_burst` equal); every other field stays Blitzkrieg's (penetration
among them). The Granatbüchse hits directly and the rifle grenade by an area: given the rifle
grenade's accuracy (5 % at 32 m) it never hit a truck (run `20261206T100109Z`), so it keeps
Blitzkrieg's damage and accuracy.

| Weapon | Reference | Damage | Accuracy | Firing times |
| --- | --- | --- | --- | --- |
| M9 bazooka, M6A3C rockets | bazooka | 1 | 1 | reload as the bazooka |
| M1919A6 | BAR | 1.24 | 1.03 | scaled |
| M1941 Johnson | BAR | 1.07 | 1 | scaled |
| M12 shotgun | Thompson | 5.67 | 1.54 | Blitzkrieg's (it fires single shots) |
| M3 grease gun | Thompson | 0.93 | 0.90 | scaled |
| Sten | Thompson | 0.90 | 0.91 | scaled |
| Granatbüchse 39 | rifle grenade | Blitzkrieg's | Blitzkrieg's | reload scaled |
| Panzerbüchse 39 | Boys rifle | 1.09 | 1.14 | scaled |
| MG34 | MG42 | 0.92 | 1 | scaled (rate of fire 0.6, bursts 1.67) |
| StG44 with ZF4 | MP44 | 1 | 1.10 | scaled |
| G43 with scope | sharpshooter rifle | 1.24 | 0.98 | scaled |

**Art.** `scripts/copy-blitzkrieg-art.py` (settings `config/blitzkrieg-copies.json` `art`, report
`reports/blitzkrieg-art.json`) copies 61 files (2.32 MB) at build time from Blitzkrieg's archives, in
the order `Blitzkrieg.module` mounts them (`BKDataPatch`, `BKData`, `BKArt`, `BKSound`): the held
models of the M1919A6, the M1941 and the MG34 (those Blitzkrieg's shared motion tree lists, under
`art/models/weapons`), the ground models of the M1919A6 and the MG34, the Granatbüchse's grenade, and
13 icons, with every texture and sound they name that no stock archive holds. One sound the M1919A6's
model names, `m1919_a6_ringout`, Blitzkrieg lacks too (a misspelling of its `m1919a6_a6_ringouts`):
it is listed under `missing` and plays nothing, as in Blitzkrieg. Without Blitzkrieg installed the
copier keeps the copies while they match its record.

**Held models** ([held-weapon-models.md](held-weapon-models.md)): the M3, the Sten and the M12 show
stock models (the M3, the Sten, the Garand, whose variables their weapons name); the M6A3C shows the
stock bazooka, the G43 the stock sniper G43, the StG44 the stock MP44 (the same rifle; Blitzkrieg's
scoped model needs its 8.5 MB submachine gun motion for this one weapon); the anti-tank rifles show the
Boys rifle (no archive holds a model for Blitzkrieg's `pzb39_visible` or `grb39_visible`); the
M1919A6, the M1941 and the MG34 show Blitzkrieg's models, moved by Blitzkrieg's light machine guns'
motion, which `scripts/build-held-weapon-models.py` copies (3.1 MB) with the Bren and the stock MG42
left to the stock motion: without it a soldier stood unarmed with the gun at his feet (run
`20261206T084812Z`). The weapons' effect names are set to actions their models hold
(`config/blitzkrieg-copies.json` `weapon_fields`; the M1919A6's model has no target action, so it
names none, as the bazooka).

**Icons.** Shop buttons: Blitzkrieg's upgrade icons where it has a fitting one (M6A3C, M1919A6, M3, MG34),
else masters exported by `scripts/export-weapon-icons.py` (M12, Sten, the two anti-tank
rifles, G43). Squad panel: Blitzkrieg's weapon icons (the Sten's from `BKDataPatch`), the stock Boys
rifle's for the anti-tank rifles, the MG42's for the MG34, the MP44's for the StG44. Drop buttons: six
new types ([squad-weapons.md](squad-weapons.md)), from Codex masters; OpenAI's moderation refused the
M6A3C bazooka twice and the Granatbüchse three times while the house image server was off, so the
first shares the bazooka's master (the same launcher); the second uses Blitzkrieg's own small render of it
since 2026-12-16 (`icon_package_pzb39`, the cup at its muzzle; until then the Panzerbüchse's master). Since
that day the shop buttons are [one family](weapon-production.md#5-buttons-and-strings), and the M1941 and the
StG 44 with its sight use a master too.

**Self-contained.** `scripts/check-blitzkrieg-references.js` reads every reference of the mod's
attribute files, scripts, blueprints, models and sounds against the mod, what `Hedgefire.module`
mounts from the stock game, and Blitzkrieg, and fails on a name only Blitzkrieg holds. Its first run
found two: the Sten item's `package_icon` (the icon, then in `BKDataPatch` only, is now copied) and the
Granatbüchse grenade's model (now copied). The US command platoon's stock icon
(`units\unit_allied_officer`) is missing from the stock game and only Blitzkrieg adds it; the check
lists such stock references and does not fail on them.

**The British HQ truck's squad table** now runs to `squad_25` (seven stock squads and eighteen weapon
stand-ins). Blitzkrieg's own platoon support building goes to `squad_23`, so the engine reads such
entries; the RGD suite's dictionary names only up to `squad_20`, so `scripts/lib/rgd-edit.js` adds
`squad_21` to `squad_99` (without them the entries read back as bare hashes and a layer could not find
them again).

## Built: the team weapons (2026-12-06)

**The page.** Each army's heavy weapons page lists its Blitzkrieg teams (`config/weapon-production.json`
`weapons[]` with a `squad`): the US six (M1919A4 and M2HB machine guns, M1 81 mm mortar, M3 37 mm and
M5 76 mm anti-tank guns, M1A1 pack howitzer), the British four (2-inch and 4.2-inch mortars, the 75 mm
Mle 1897 gun, the M1A1 pack howitzer), the Wehrmacht four (Pak 36, Pak 40, Pak 43, LeIG 18) and the
Panzer Elite five (Granatwerfer 36 and 42, Pak 36, Pak 40, the 300 mm Nebelwerfer, which Blitzkrieg's
own text calls the 210 mm Nebelwerfer 42). A
button makes the team itself at the shop: the shop's spawner lists the copied squad, whose
requirements are the page's (the page open, both unlock steps) and whose button stands in its cell.
Its price, time and population are its Blitzkrieg squad's: the sums of its loadout's entities, as the
engine charges a squad (the report's `teams`). The teams fill the cells from 1 in the order above; the
page's own button, the back arrow, stays in cell 11 in every shop. The US Supply Yard's page:

```text
 1 M1919A4    2 M2HB        3 M1 81 mm     4 M3 37 mm
 5 M5 76 mm   6 M1A1        7              8
 9            10            11 back        12 rally point
```

The 300 mm Nebelwerfer, as the stock 150 mm, takes no attack order and fires only its barrages
(Blitzkrieg's: 75 munitions each, the stock 150 mm's nothing; [measured](blitzkrieg-architecture.md#measured-in-game)).

### Positions

Blitzkrieg's Maxson, 107 mm mortar, Flak 38 and Flak 43 were on the pages first and
left them the same day: their crews cannot move them (`tp_stationary`; the Maxson's and the Flaks'
guns have no movement at all, the 107 mm's a top speed of 0), as the stock Bofors and Flakvierling
emplacements. Blitzkrieg makes them from gun nests an engineer builds where they are to stand. Made by
a shop, the Maxson was found and gone 0.3 s later (`blitzkrieg_teams`, runs `20261206T141949Z` and
`143936Z`; spawned on open ground by script it stayed, `probe_team_spawn`, run `20261206T143628Z`),
and a 107 mm would have stood by the shop for good. By the design's own rule, a position without a
mobile version stays out; the inventory now takes a gun its crew cannot move for a position, and the
weapon production layer still takes their squads out of a shop's table where an earlier build put them
(`config/weapon-production.json` `retired_squads`).

**Copies.** `scripts/lib/blitzkrieg-team.js`, called by `scripts/build-blitzkrieg-weapons.js` (settings
`config/blitzkrieg-copies.json` `team`), copies each team's Blitzkrieg squad and, recursively, every
attribute file it names that only Blitzkrieg holds: 192 files for the 19 teams (entities, crews,
weapons, abilities, items, upgrades, projectiles, criticals and the squads that capture the guns). A
name the mod or the stock attributes hold is used as it is, so a copy shares the stock grenades, smoke
and hold-fire abilities. Where the copy differs from Blitzkrieg:

- Blitzkrieg's own retreat (to an officer, a barracks or a retreat point, and its retreat item) is left
  out (`team.drop`): it pulls in its officers, research and repair, 85 to 148 files per squad against 8
  to 22 without; Hedgefire's retreat is the smart retreat ([smart-retreat.md](smart-retreat.md)).
- A requirement on Blitzkrieg-only state becomes `required_none`; the team weapons' own requirements,
  Blitzkrieg's gates for building them as emplacements (the Pak 43's phase 4 and Defensive doctrine),
  go too, since the shop makes the squad. The abilities' doctrine options stay (the 4.2-inch mortar's
  supercharge with the Royal Canadian Artillery, the Nebelwerfer's incendiary salvo with Scorched
  Earth): Blitzkrieg's design on stock doctrines.
- Names no file answers (Blitzkrieg's data errors) are mapped to the file meant (`team.references`),
  and so are Blitzkrieg's own veterancy icon variants, to the stock families Hedgefire's ranks 4 and 5
  follow. Blitzkrieg's ranks 4 and 5 on its squads give way to Hedgefire's
  ([veterancy.md](veterancy.md)).
- Strings: Blitzkrieg's English texts under Hedgefire ids (localization feature `blitzkrieg-team`,
  19021200 onward, 82 lines). Where Blitzkrieg's names would mislead on the page, the team gets its
  own (`team.names`): the M1919A4 team ("101st Airborne .30 cal. M1917 HMG Team" in Blitzkrieg) and
  the M2HB squad and gun (the stock .30 cal team's strings in Blitzkrieg).
- Every squad and team weapon layer of Hedgefire applies to the copies: veterancy, squad weapons,
  weapon production, infantry behaviour, the sniper spotter, and crew flight on the thirteen guns that
  need two men.

**Scale.** The weapons of each team weapon follow the stock scale as the hand-held ones do, with these
additions (the report's `teams[].scaling`, `team_ability_ranges`):

- An area weapon is one whose area reaches beyond 2 m (`scale.area_radius`): Blitzkrieg gives its
  machine guns a 2 m splash and the anti-tank guns' shots 0.5 to 1 m, while its shells and grenades
  reach 4 m and more. So the M2HB scales against the .30 cal (10 a round against its 7), and the
  anti-tank guns' HE shells and the 37 mm canister keep Blitzkrieg's damage, as the Granatbüchse does.
- A team's other weapons take the team's reference unless their role has its own
  (`team.weapons`): the LeIG 18's direct fire reaches as far as a gun's (the Pak 38's 60 m) and its
  barrage as the 105 mm howitzer; the 4.2-inch mortar's supercharge as the stock supercharge (108 m);
  the canister keeps its 40 m. A weapon two teams share is scaled once, by the first: the British M1A1
  shares the US one's (the US 105 mm's scale).
- A copied ability that fires one of the gun's hardpoints reaches no farther than that hardpoint's
  weapons, as a stock barrage reaches its mortar's range: six abilities shortened (the 81 mm's barrage
  85 m, the 4.2-inch mortar's 100 m, the British mortars' Victor Target 100 m and the 2-inch's smoke
  140 m to 75, the 120 mm's barrage 120 to 85, the 4.2-inch supercharge 130 to 108).

**Art.** `scripts/copy-blitzkrieg-art.py` now also reads Blitzkrieg's animator blueprints (`.abp`,
recursively, models by paths from their folder) and textures a mesh names by its full path, takes with
a unit or vehicle icon the world symbol and portrait the game derives from it (`symbols/<name>_symbol`,
`portraits/<name>_portrait`: without it the M3 showed "BAD UI" above it, run `20261206T141949Z`), and
lists what Blitzkrieg itself lacks instead of failing (the 81 mm shell's misspelt trail effect, the
M3's two blast sounds): 318 files, 28.4 MB, with the guns, the crews Blitzkrieg dresses differently
(the 82nd's paratroopers, the British mortar and gun crews, the Panzer Elite's camouflaged crews), the
shells, and the icons. `scripts/check-blitzkrieg-references.js` reads the same derived names. Where
Blitzkrieg ships its own version of a stock file at the stock path (the anti-tank guns' shared crew
motion, the soldiers' complete motion tree), the copies use the stock one. Since 2026-12-09, when every
squad of men picks weapons up ([squad-weapons.md](squad-weapons.md#as-built-2026-12-09)), the four crew
blueprints themselves (`art.held_blueprints`) are written by `scripts/build-held-weapon-models.py`,
from Blitzkrieg's own, with the models of the weapons a crewman may pick up; the copier copies what
they list ([held-weapon-models.md](held-weapon-models.md#design)).

**Infantry only** ([game-options.md](game-options.md)) locks the page's towed guns (the anti-tank guns,
howitzers and the Nebelwerfer) and leaves its mortars and machine guns; a team weapon in an army's
vehicles folder counts as a towed gun whatever its types (Blitzkrieg types the Nebelwerfer a vehicle
only).

**The AI** ([weapon-production.md](weapon-production.md#8-the-ai)): a heavy weapons budget beside the
weapons one, on manpower (`ai.heavy`): one team at a time (none while a team of the page lives or is
requested), an anti-tank gun while the enemy has vehicles, else by preference, with a reserve and an
interval by difficulty; while it can pay none, it saves for the cheapest, as the stock unit purchase
saves for a unit, and takes first claim on the AI's manpower until it asks for it, as the stock AI's
unit budget does while its base is under attack.
Hedgefire's copy of the stock unit purchase gives the page's teams no demand, so only this budget makes
them.

## Built: the copies' effects and sounds (2026-12-07)

The owner's scene of 2026-12-07 found the US 81 mm mortar's shells landing with neither effect nor
sound. The copies lacked two kinds of file that no name in the mod pointed the reference check at,
and four names that Blitzkrieg itself misspells played nothing:

- **Where a round lands.** The engine plays `art/actions/weapons/<event>_<munition>_<surface>.action`,
  a name it builds itself: the event `hit` or `deflect`, the munition the weapon's `fx_munition_name`,
  the surface the `fx_material_name` of what was hit or the terrain's (the 24 surfaces the stock rain
  action covers, `art/actions/terrain/weather/hit_rain_<surface>`). Three munitions of the copies have
  such actions only in Blitzkrieg's art: `mortar_heavy` (the US 81 mm mortar), `mortar_light` (the
  British 2-inch mortar's barrage) and `airburst_small` (the Granatwerfer 42's airburst barrage). Their
  144 actions are copied (`config/blitzkrieg-copies.json` `art.munitions`); the effects and sounds they
  name are the stock game's.
- **Actions named by their path.** A weapon's `on_fire_actions` and a projectile's `explosion_ext`
  `on_detonate_actions` name actions under `art/actions` (`dca_action_name`). Five of the copies' are
  only Blitzkrieg's and are copied (`art.actions`): the shockwave where the 2-inch and 50 mm mortar
  shells burst, the 37 mm gun's canister shot (its muzzle and its spread), and the M5's and the
  Pak 43's firing shockwave, with the one effect they name that no stock archive holds
  (`fx_damage/glass/glass_09_new`).
- **Blitzkrieg's own misspelt names** (ruling of 2026-12-07, after the owner's "every copy brings
  everything that belongs to it"): each gets the file it evidently meant, under the name the copy uses
  (`art.stand_ins`). The M1919A6's ringout, `m1919_a6_ringout`, is Blitzkrieg's `m1919a6_ringouts`
  (its `m1919a6_a6_ringouts` plays the same samples). The M3 37 mm gun's canister blast, its firing
  sound, `2w_stuart_shotgun_blast` and `aw_stuart_shotgun_blast`, is the stock Stuart's
  `cw_stuart_shotgun_blast` from the same folder (Blitzkrieg's `cw_stuart_shotgun_blas2` plays a speech
  line). The 81 mm shell's trail, `fx_special\Xortar_trail_00`, is the stock `mortar_trail_00`.
  Blitzkrieg's mortar deflect actions call the stock action `Weapons\deflect_mortar_wood` (`ActionName`),
  which plays: the copier read the call as a missing sound until 2026-12-10
  ([blitzkrieg-architecture.md](blitzkrieg-architecture.md#copying-from-blitzkrieg), rule 2).

`scripts/check-blitzkrieg-references.js` finds both kinds now. It reads the names under `art/actions/`
and the action files' own strings, and it fails a mod weapon whose munition has an action that only
Blitzkrieg holds. Without the 144 copies it failed exactly the three munitions; without the five named
actions it failed the six references to them.

**Verified in game** (`blitzkrieg_effects`, new, each army's copies fired on the western lane; what the
engine could not load is forbidden in the session's art and sound logs, `TZ_ForbidLog`, the sound on):

- **Red**, on the deployment before the copies: US `20261208T063727Z` (all seven names: `mortar_heavy_`,
  `xortar_trail_00`, `splash_damage\canister_m3`, both canister blasts, `shockwave_atgun_m5`,
  `m1919_a6_ringout`), British `062933Z` (`splash_damage\shockwave]`, `mortar_light_`), Wehrmacht
  `063056Z` (`shockwave_antitank_pak43`), Panzer Elite `063208Z` (`splash_damage\shockwave]`). Two of
  the case's first versions proved nothing and were corrected: a run without sound (`062752Z`) opens no
  sound file, and the canister ability, which takes a unit, ignored an order at a position. The Panzer
  Elite's airburst toggle could not be switched on in the red runs (its gun is spawned only set up, which
  the case learned after: `probe_airburst_toggle`), so `airburst_small` has no red run; its copies are
  those of the two munitions that had one.
- **Green**, on the deployment with them: US `065947Z` (28 checks), British `070134Z` (12), Wehrmacht
  `070256Z` (6), Panzer Elite `070403Z` (13: the mortar set up, its toggle on with 50 munitions spent,
  its airburst barrage fired and landed), no forbidden name in any log.

## Built: the US 76 mm gun's range (2026-12-07)

The owner's exception to the stock scale: the M5 76 mm anti-tank gun reaches 1.5 times its
stock-scale range, 90 m instead of the stock 57 mm gun's 60 m, with its armour-piercing and its
high-explosive rounds alike (the engine picks the round by the target). `config/blitzkrieg-copies.json`
`team.weapons` gives both weapons a `range_factor` of 1.5, which the build applies after the stock
ranges: `range.max` and the four distance bands (30, 60, 90 and 90 m), never `range.min`, as the
earlier range change did (`docs/range-sight.md`, in Git history up to commit `d377837`). Its sight
stays the gun's 40 m, so it fires that far at what another unit sees.

**Verified** (`blitzkrieg_ranges`, new, US on the western lanes, the map revealed): before the change the
armour-piercing round never engaged a truck 75 m away (run `20261208T063320Z`, the deployment of commit
`2f11477`); with it the gun hit the truck from 72.9 m and, ordered to attack a line squad (an anti-tank
gun takes no infantry target of its own: run `070512Z`), hit it with its high-explosive round from
68.7 m, beyond the stock scale's 60 m; its sight stayed 40 m (run `20261208T091030Z`, 7 checks).

## Built: the teams in their buildings (2026-12-07)

The owner's placement table ([above](#decisions-owner-2026-12-07-after-playing-the-manual-scene-with-the-us)):
`config/weapon-production.json` lists the teams (`teams`) apart from the shops' weapons, each with its
building (`team_buildings`) and its command cell there, the first cells the building's own squads,
upgrades and abilities leave free, read from the buildings (`build-weapon-production.js` refuses a
cell another button takes):

| Building | Cells |
| --- | --- |
| US Weapon Support Center | 5 M1919A4, 6 M2HB, 7 M1 81 mm mortar (its own squads 1 to 3, the elite mortar section 4) |
| US Motor Pool | 4 M3 37 mm, 5 M5 76 mm, 6 M1A1 pack howitzer |
| British Field Support truck | 4 2-inch mortar, 5 4.2-inch mortar, 6 75 mm Mle 1897, 7 M1A1 pack howitzer |
| Wehrmacht Krieg Barracks | 5 Pak 36, 6 Pak 40, 7 Pak 43, 8 LeIG 18 |
| Panzer Elite Kampfgruppe Kompanie | 4 Granatwerfer 36, 5 Granatwerfer 42 |
| Panzer Elite Panzerjäger Kommand | 4 Pak 36, 5 Pak 40 |
| Panzer Elite Panzer Artillerie Kommand | 4 300 mm Nebelwerfer |

- **The layer** (`scripts/lib/weapon-production.js`): a team building's spawner lists its teams after
  its own squads; every build that writes such a building applies it (the elite mortar's build the
  Weapon Support Center's, `build-weapon-production.js` the others), and the shops no longer list
  them. The heavy weapons page, its mark, its two page buttons and their icons are gone.
- **A team's requirements** (`teamNodes`, applied by `build-blitzkrieg-weapons.js` to the copied
  squad), in place of every requirement Blitzkrieg gave it: its building in supply, the stock
  `required_in_territory` node every stock squad carries (ruling of 2026-12-07: a building's units
  follow the stock rule of the units beside them; the copies had none on the heavy weapons page); for
  the British truck, the truck set up, the entity upgrade the truck's own Sappers need; and both
  unlock steps of the army (the owner's answer above), reason usage, so the button shows greyed with
  the engine's text until then. Its button stands in its cell, not in a build menu. Since 2026-12-10 a
  team in a building with Blitzkrieg's vehicle submenu (the US Motor Pool) also stays on the main page:
  Blitzkrieg's submenu mark absent, reason display (`team_buildings[].page_mark`;
  [blitzkrieg-vehicles.md](blitzkrieg-vehicles.md#the-buildings-us)).
- **The AI's tactics** (found 2026-12-10): the 81 mm mortar's and the 4.2-inch mortar's barrages and the
  M5's HVAP round name AI functions only Blitzkrieg's AI scripts define (`TacticDemand_NearEnemyClump_M2_Mortar`
  and its target filter, `_107mm_Mortar`, `TacticDemand_IsShootingVeh`); an AI that had such a team
  stopped with a Fatal AI Error as soon as it weighed the ability (the owner met it in a game of his own;
  the vehicles' M21 showed the same in `blitzkrieg_vehicles`, run `20261209T222447Z`). Hedgefire's AI now
  holds Blitzkrieg's definitions ([blitzkrieg-architecture.md](blitzkrieg-architecture.md#copying-from-blitzkrieg),
  rule 12), and the runner ends and fails a run whose AI log holds such an error
  ([runtime-testing.md](runtime-testing.md#fatal-errors)).
- **Names with the binary extension** (found 2026-12-10): the squads that capture the M1A1 pack howitzer
  named the gun `...\m1a1_75mm_howitzer.rgd`, as Blitzkrieg's own do; the game's names end in `.lua`,
  and the team's name fixes (`team.references`) now give the `.lua` name.
  `scripts/check-blitzkrieg-references.js` refuses such a name.
- **The AI** asks for a team as before (`Request_Production`, the team budget of
  [weapon-production.md](weapon-production.md#8-the-ai)); the engine makes it in the building that
  lists it, so an AI without that building makes none of its teams.
- **The data** (`Hedgefire_WeaponProduction.armies[army].teams`): each team's building, cell, building
  blueprints, price, time, population and squad, for the cases.
- **Cases**: `blitzkrieg_teams` (a team pressed with the first step only queues nothing, then every
  team pressed in its building's cell, made at its price within its time, fires, its last man),
  `ai_weapon_production` (the AI's teams from its production buildings), and the shop cases on three
  pages (`weapon_production_pages`, `weapon_production_locks`).
- **Verified** (no failure unless named): `weapon_production_pages` US 13 (`20261208T070628Z`), British
  15 (`070748Z`), Wehrmacht 13 (`070908Z`), Panzer Elite 13 (`071025Z`); `ai_weapon_production`, ten
  checks each, against the Wehrmacht's AI (`091203Z`), the Panzer Elite's (`091549Z`), the British
  (`094235Z`; in `091937Z` it made weapons but kept its trucks from queueing anything for twenty
  minutes, which the next run did not repeat; its Field Support truck is set up by the harness's
  upgrades, so the case reads what the AI queues there, not what comes out) and the US (`092332Z`),
  the AI given its team buildings
  with its second step (given at the start, a US AI built there first, took no territory and kept a
  population cap of 30: `072305Z`); `weapon_production_delivery` US 45 (`093234Z`) and Wehrmacht 35
  (`093350Z`); `weapon_production_ai_delivery` 5 (`093459Z`); 10 of 10 starts (`093600Z-boots`).
  `blitzkrieg_teams`, every team pressed in its building by posted clicks: US 78 checks
  (`20261209T084735Z`), British 56 (`095041Z`), Wehrmacht 55 (`093205Z`), Panzer Elite 69
  (`094213Z`), no failure. Its first runs failed on the scene, not the mod: the US Motor Pool stood
  outside the tester's territory, every button greyed "Requires: Must be in territory"
  (`083716Z`); the British Field Support truck, set up by the harness's upgrades where it was given,
  beside a structure, took the 2-inch mortar's price and made nothing in 150 s (`085822Z`), and its
  setup ability ordered there left it packed (`092208Z`). The case now places its buildings in
  territory and drives the truck to open ground, where its own setup ability set it up in 6.5 s and
  the 2-inch mortar team came out in 29.8 s (its time 30). `weapon_production_locks`, the shops' three
  pages pressed by posted clicks through both unlock steps: US 17 checks (`20261209T113119Z`), British
  26 (`113641Z`), Wehrmacht 26 (`114200Z`), Panzer Elite 26 (`114652Z`), no failure.

## The defects seen in the scene (2026-12-08)

The owner's scene of 2026-12-07 showed two defects ([above](#decisions-owner-2026-12-07-after-playing-the-manual-scene-with-the-us)):

- **The M1919A4 and M2HB teams showed no gun.** `probe_team_gun_visibility` (run `20261208T064858Z`)
  found the gun on its tripod once set up, its gunner walking beside it instead of manning it, and no
  gun carried. A team weapon's gunner is moved by the gunners' motion tree that every soldier lists,
  which Hedgefire already replaces for its held heavy machine guns; it was the stock tree, which answers
  only the stock teams' guns. Blitzkrieg's copy of that tree adds a layer for its own team guns, and its
  slot weapon list names the two guns carried. Both are Hedgefire's now as Blitzkrieg has them: the
  build ports the layer into Hedgefire's gunners' tree and lists the two carried guns, which the mod
  copies (`config/blitzkrieg-copies.json` `art.models`). The M2HB's gunner still carried nothing (run
  `20261208T075233Z`): its crew is the stock US machine gun crew, whose blueprint names its own carried
  gun and not that list, in Blitzkrieg too, so Hedgefire's copy of it names the M2HB's carried gun as
  well. How, and what of Blitzkrieg's copy stays out: [held-weapon-models.md](held-weapon-models.md#design),
  item 3. Since then the M1919A4's and the M2HB's gunners lie behind their guns on the tripod, fire
  them, and take them up to carry them ([verified](held-weapon-models.md#blitzkriegs-team-guns-manned-2026-12-08)).
  Every other copied team's crew already names its carried weapon (the mortars' crews the stock carried
  mortars) or carries none (the anti-tank guns, howitzers and Nebelwerfer are pushed).
- **The planted gun after every set-up** (ruling of 2026-12-08): with the carried gun shown, the M2HB
  stood hidden on its tripod while it fired after some set-ups from carrying, its set-up tripod in front
  of the gunner (`probe_team_gun_visibility`, runs `20261208T080615Z`, `081652Z`, `083316Z`;
  `probe_team_gun_set_ups`, run `084326Z`: 1 of 3). Blitzkrieg's gun entity tree shows the planted gun and
  hides the set-up tripod at 3.86 s of its 3.87 s set-up, 0.01 s after the gunner is attached, where the
  stock gun entity does at the end of its set-up (the event time 999); the copy takes the stock time
  (`config/blitzkrieg-copies.json` `art.event_times`, the tear-down's matching events too), and the gun
  stood on its tripod after every one of eight set-ups (runs `084753Z`, `085048Z`). Two first guesses
  were wrong and are not in the mod: the order of the models in the crew's blueprint (run `081652Z`) and
  the M2HB's 6 s set-up, longer than that animation (one run at 3 s showed the gun, `082754Z`, the next
  did not, `083316Z`).
- **A hand-held weapon not held, its soldier in a broken pose** (the owner's screenshot: the M1941
  Johnson as far as it shows). Not reproduced: `probe_held_johnson` gave the Johnson (and, beside it,
  the M1919A6, on the same motion) to every squad kind the shops arm, standing, moving and firing in
  close-ups, and every soldier held it (runs `20261208T065039Z` US, `065232Z` British; the art log
  names no animation the motion lacks). The owner is asked in the manual scene which soldier it was
  and what he was doing.

## The 120 mm mortar's fuze

The Panzer Elite's Granatwerfer 42 team has a switch between its plain shells and shells that burst in the air (50 munitions, on
until the team packs up). Until 2026-12-24 a team that was firing when the player pressed it obeyed no order any more, a retreat
neither, until it was dead.

**Cause** (`probe_heavy_mortar_move`, run `20261224T205221Z` on five lanes: a move one second after the switch 0 to 1 m, a team never
switched 26 to 30 m). Blitzkrieg's switch swaps two weapons at once: the gun's own (its first mount) and the barrage's, which stands
in the second. The barrage's new weapon takes the target the gun is fighting and fires at it without a pause, although no barrage was
ordered, and a team whose gun fires does not pack up. Swapping the second mount alone does it, swapping the first alone does not;
the switch's price, recharge, duration and condition play no part. Outside a fight there is no target to take, and the team moves.

**Repair** (`scripts/lib/mortar-fuze.js`; `config/blitzkrieg-copies.json` `team.fuzes`). The barrage with the bursting shells has a
mount of its own on the gun from the start (the fourth), and an order of its own
(`hedgefire_axis_sync_mortar_barrage_120mm_airburst`). The switch swaps the gun's own weapon alone and marks the gun; of the two
barrage orders, which share one cell of the card, the one that fits the mark shows. For the player nothing else changes: one
switch, one barrage button, the same prices (50 and 35 munitions) and shells, and the ranks' longer range for both.

The AI uses the fuze since then: before its barrage at an enemy group, once it holds 120 munitions, enough for both
([ai-usage.md](ai-usage.md)).

**Verified** by `mortar_fuze`. The player's mortar (`20261224T225730Z`, 13 checks): switched in a fight and sent away a second later, four
teams went 27 to 30 m and one retreated 103 m; without the fuze the plain barrage alone was taken, with it the other alone, each at its
price, and both hurt the enemy. The AI's (`225521Z`, 4 checks): with a full purse it took the fuze and fired the bursting barrage as soon as it
played; with 100 munitions it fired the plain one and left the fuze (before its condition was a filter it took it: `224739Z`, that check
failing). `blitzkrieg_effects` hears and sees the bursting shells land from the new order (`223444Z`, 11).

## Approaches considered

| Approach | Verdict |
| --- | --- |
| Hand-held weapons in the shops' pages, team weapons on a third page (chosen) | Uses the shops, unlocks, pick-up and AI that exist |
| As Blitzkrieg: squad upgrades on its squads | Most of those squads do not exist in Hedgefire |
| Team weapons from each army's support building | Spreads the new weapons over buildings the shops already gather |

## Verification

- Data: the inventory script's list (recorded here); every copy self-contained (headless check);
  every build's `--check`; `verify-toolchain.js`; the start-up check (`--boots 20`) after the copies.
- `blitzkrieg_weapons` (new case, each army, in batches): every hand-held weapon is bought on its page
  (posted clicks), lies at the shop, is picked up, shows in the soldier's hands (screenshots), fires
  and deals damage; every team weapon is made on the heavy page, sets up, fires, and its last man
  flees. The page stays locked without its step. The art log names no missing model, texture or
  animation.
- AI: the opponent buys hand-held weapons and builds a heavy weapon in a twenty-minute game.
- By hand: the manual scene `blitzkrieg_weapons`.
- Regression set (Task 15, 2026-12-07): this feature's cases passed with every other case on the
  final deployment; the runs are listed once, in [roadmap.md](roadmap.md#verified-together).

### Verified: the hand-held weapons (2026-12-06)

- Data: `build-blitzkrieg-weapons.js --check` (11 weapons, 28 files), `check-blitzkrieg-references.js`
  (no reference resolves only to Blitzkrieg; it lists the US command platoon's stock icon, which only
  Blitzkrieg adds), every build's `--check`, `python scripts/manage.py check`,
  `node scripts/verify-toolchain.js` (5,268 files round-trip).
- `blitzkrieg_weapons`, final runs, every army passing: `20261206T121402Z` (US, 83 checks),
  `122109Z` (British, 83), `122808Z` (Wehrmacht, 70), `123406Z` (Panzer Elite, 70). Each weapon was
  bought on its page by posted clicks at its price, made, picked up by a line squad cut to one man,
  held (every capture read: the weapon in his hands; the Wehrmacht's StG44 holder faced away in the
  final run, and run `20261206T114030Z` shows him holding it), attacked a target 3 m inside its stock
  range from where he stood (32 m; the MG34 37 m) in lane 100, dealt damage 6 m away, stayed silent 6 m
  beyond the range (41 m; the MG34 46 m), and the six with a Drop type were dropped by their buttons.
  The art and warning logs of the four runs name none of the copied files.
- The case's own corrections (run record, rulings 118 and 121 to 124): prices read with the income
  stopped, a one-man target on the spot asked for, lane 150 left out (the map's edge moved its
  targets inside the range), and both sides' squad AI plans emptied, since the infantry plans stepped
  a holder and his target out of each other's range.
- Found by the case and fixed: soldiers holding the M1919A6 and M1941 with the gun at their feet (the
  light machine guns' motion, ruling 114), weapons laid beyond the map's edge by the British HQ truck
  (ruling 119), the Granatbüchse that never hit (ruling 120), and idle squads stepping out of each
  other's range ([infantry-behaviour.md](infantry-behaviour.md)).
- Start-up check: `--boots 20`, 20 of 20 starts clean (run `20261206T125631Z-boots`).

### Verified: the team weapons (2026-12-06)

On `2p_argentan_crossroads`; run ids are folders under `reports/runtime/`; rulings are the plan's
Run record.

- **Data**: `build-blitzkrieg-weapons.js --check` (19 teams, 192 files), `check-blitzkrieg-references.js`
  (no reference resolves only to Blitzkrieg), `copy-blitzkrieg-art.py --check` (318 files), every
  build's `--check`, the engine module's and the executable's checks and `manage.py check`: 28 checks,
  all passing after the last build.
- **Before the change**: `blitzkrieg_teams` failed its first check, no team on the page (run
  `20261206T140119Z`), and `ai_weapon_production` its two heavy checks (run `20261206T141537Z`).
- **The teams** (`blitzkrieg_teams`, new, at real time with its ACTION lines pressed by posted clicks):
  every team of the army pressed on the heavy page, queued at its price, made within its time with its
  crew, its gun and its population; a fresh team of its blueprint on a lane fires at a target inside its
  range (an unarmed truck for the anti-tank guns, a line squad for the rest; the Nebelwerfer by its
  barrage, ruling 147); cut to one man, a two-man gun's last man leaves it and flees and a machine
  gun's keeps it. US `20261206T150128Z` (74 checks), British `151123Z` (50), Wehrmacht `151807Z` (50),
  Panzer Elite `161811Z` (62), no failure; at low income too (ruling 149): US `153101Z`, British
  `154041Z`, Wehrmacht `154711Z`.
- **Infantry only** (`HFIO=1` with `--win-condition zannihilate`, ruling 149): every towed gun pressed
  queued nothing, the mortars and machine guns were made and fired. US `20261206T171835Z` (60),
  British `172400Z` (41), Wehrmacht `172834Z` (31), Panzer Elite `173044Z` (48), no failure.
- **The page** (`weapon_production_pages`, no failure): US `20261206T165147Z` (12 checks), British
  `165305Z` (14), Wehrmacht `165424Z` (12), Panzer Elite `165539Z` (12); the captures show each army's
  teams from cell 1 in page order (US 1 to 6; British 1 to 4, the truck's build menu at 5; Wehrmacht 1
  to 4; Panzer Elite 1 to 5), the back arrow at 11, greyed without the steps.
  **The lock** (`weapon_production_locks`, US `20261206T165656Z`, 22 checks, ruling 154): with the first
  step only a pressed M1919A4 queued nothing, after the second it was queued at its price; the page
  greyed, then bright.
- **Captures read**: every team firing on its lane (the M3's symbol shown, the Pak 40's crew around
  its gun, the Nebelwerfer's launch smoke, rocket trail and hit).
- **AI** (`ai_weapon_production`, twenty game minutes at speed 8, the tester's tank from minute 9,
  a receiving squad given with it, rulings 150 to 153), every check passing in seven runs on the final
  module: Panzer Elite `20261206T185919Z`, `190620Z`, `191321Z`; Wehrmacht `190248Z`, `192022Z`; British
  `190950Z`; US `191651Z`. Each AI bought a rifle or machine gun and, once the tank stood, anti-tank
  weapons, every weapon behind its lock and handed over or laid; it asked for one team at a time, and
  after the tank (its earlier team removed) for an anti-tank gun, 43 to 512 s after it. Before the heavy weapons budget
  saved with first claim, three runs asked for no team in twenty minutes (`162449Z`, `171127Z`,
  `184005Z`; rulings 151, 152).
- **Found by the cases and fixed**: positions their crews cannot move (ruling 142), towed guns moved by
  script (143), the derived world symbol and portrait (144), retired squads left in the shops (145),
  the Nebelwerfer's barrage (147), the AI's heavy weapons budget that never saved and seldom had
  first claim (151, 152).
- **Start-up check**: `--boots 20`, 20 of 20 starts clean (`20261206T184704Z-boots`; the AI module,
  which changed after it, is not loaded before a game).
