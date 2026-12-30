# Five-star veterancy

Squads earn five veterancy ranks instead of three. Every army keeps its own stock way of earning
them and gains two more steps; ranks 1 to 3 are stock, ranks 4 and 5 are new and strong. Approved by
the user on 2026-11-26 and built on 2026-11-26 and 2026-11-27 by
`plans/2026-11-26-five-star-veterancy.md`; not released
yet ([`changes.md`](../CHANGELOG.md)).

In [Stonewall](stonewall.md#the-levels) the ranks have no marks and no thresholds of their own: a unit there grows to level 99, and what its five ranks
give comes at levels 5, 10, 20, 30 and 40.

## Decisions (user, 2026-11-26)

- Five veterancy ranks instead of three. Every army keeps its own way of earning them and gains two
  more steps: the US by combat, per squad; the Wehrmacht by purchase at the Kampfkraft Center, per
  unit group; the Panzer Elite by combat, per squad, choosing a path at each rank; the British keep
  no ranks for their sections and vehicles, and their Lieutenant and Captain officers go to five.
- Ranks 1 to 3 keep the stock bonuses unchanged.
- Ranks 4 and 5 are new: thoughtful, harder to reach and dearer than the others, and they make a
  five-star unit really valuable and strong. They need not repeat the pattern of ranks 1 to 3.
- The 20 % per rank idea is dropped. The range and sight increases of 2026-11-07 and 2026-11-22
  were tests and are withdrawn (`changes.md`, Removed); every unit starts from stock values.
- Rank icons for 4 and 5 are made with Codex in the family of the stock rank 1 to 3 icons, with
  those icons as references, and reviewed until they pass. The marks above units' heads keep the
  stock design and nothing new is drawn for them, but they count the rank: four marks at rank 4,
  five at rank 5 (the user, 2026-11-27, correcting a build that kept rank 3's three marks: "only
  its structure stays; the number of stars must show above the heads", as the first request had
  said: "as the game's current standard, or as Blitzkrieg does").
- Future: special capabilities offered in the commander trees, as Blitzkrieg does.

Blitzkrieg ships 175 squads with five ranks and 156 with four on this engine
(`blitzkrieg-architecture.md`); this project measured ranks 4 and 5 in game before building on them.

## How hard ranks 4 and 5 are

- **By combat (US, Panzer Elite, British officers):** each of the two new steps needs twice the
  experience of the step before it: rank 4 = r3 + 2 (r3 - r2), rank 5 = r3 + 6 (r3 - r2). US
  Riflemen 8 / 16 / 32 become 8 / 16 / 32 / **64 / 128**; a Sherman 12 / 24 / 36 becomes 12 / 24 /
  36 / **60 / 108**; Panzer Grenadiers 12 / 26 / 40 become 12 / 26 / 40 / **68 / 124**; Panzer Elite
  vehicles 12 / 29 / 51 become **95 / 183**; the Lieutenant 12 / 30 / 54 becomes **102 / 198** and
  the Captain 12 / 24 / 36 **60 / 108**.
- **By purchase (Wehrmacht):** two more levels in each of the four Kampfkraft groups, each adding
  1000 experience as the stock levels do (ranks at 4000 and 5000). Level 4 costs twice level 3,
  level 5 three times, so they are the dearest upgrades of the army:

  | Group | Level 3 (stock) | Level 4 | Level 5 |
  | --- | --- | --- | --- |
  | Infantry, tanks | 300 manpower, 70 fuel, 50 s | 600 manpower, 140 fuel, 75 s | 900 manpower, 210 fuel, 100 s |
  | Support weapons, vehicles | 250 manpower, 50 fuel, 50 s | 500 manpower, 100 fuel, 75 s | 750 manpower, 150 fuel, 100 s |

  Each level appears only after the one before it, as levels 2 and 3 do in the stock game, and a
  unit made after a purchase starts at its group's rank, as in the stock game. The groups reach the
  stock squads: infantry (Grenadiers, Stormtroopers, Volksgrenadiers, Knight's Cross holders, the
  Officer), support (machine guns, mortars, snipers, Nebelwerfers), vehicles (Pak 38, 88, Puma,
  motorcycle, half-track), tanks (Panzer IV, Panther, StuG and its upgrade, Ostwind).

## What ranks 4 and 5 give

Rank 4 (**Elite**) strengthens what the unit is for. Rank 5 (**Legend**) adds a signature
capability that no other unit of its kind has. Values multiply the unit's value at rank 3.

| Unit kind | Rank 4: Elite | Rank 5: Legend |
| --- | --- | --- |
| Line infantry (riflemen, airborne, rangers, engineers, grenadiers, volksgrenadiers, stormtroopers, panzer grenadiers, paratroopers, officers' squads) | accuracy +15 %, damage taken -10 %, slow self-healing (0.18 hit points a second, the Wehrmacht's stock rank-1 value) | **one more soldier** in the squad (it reinforces to the new size), firing 25 % faster, suppression halved |
| Snipers | accuracy +20 %, health +15 %, damage taken -15 % | **twice the stock range and sight** (US 50 -> 100 m and 35 -> 70 m), firing 25 % faster |
| Machine-gun teams | suppression dealt +25 %, accuracy +15 %, damage taken -10 % | **1.5 times the stock range and crew sight** (MG42 45 -> 67.5 m), suppression taken halved |
| Mortars, howitzers and rocket launchers | firing 15 % faster, accuracy +20 % | **1.5 times the range** of every weapon and barrage, barrage abilities recharge 30 % sooner |
| Anti-tank guns (57mm, Pak 38, 88, Marder III, Geschützwagen) | penetration +25 %, damage taken -15 % | **1.5 times the stock range** (57mm and Pak 38 60 -> 90 m), accuracy +20 % |
| Tanks and tank destroyers | reloading 15 % faster, damage taken -10 %, penetration taken -10 % | **tank ace: 1.5 times the main gun's range and the crew's sight** (Sherman 40 -> 60 m, sight 35 -> 52.5 m), health +20 % |
| Armored cars, half-tracks, jeeps, trucks and anti-aircraft guns | speed +15 %, accuracy +20 % | **recon: 1.5 times the sight**, damage taken -15 %, firing 15 % faster |
| British Lieutenant and Captain | damage taken -15 %, accuracy against them -15 % | **field promotion: the player receives 100 manpower and 50 munitions once**, and damage taken -10 % more |

- Range and sight targets count the stock ranks' own bonuses, so a rank-5 US sniper reaches exactly
  twice its stock range although its rank 3 already adds 15 % (`reports/veterancy-build.json` lists
  every squad's resulting modifiers).
- Tank and machine-gun sight at rank 5 gains half the base radius, less any prior rank addition. This keeps the separate 20 m standing
  bonus at 20 m (owner decision, 2026-12-29). A 35 m Sherman or Panzer IV sees 55 m at rest before promotion and 72.5 m at rest at rank 5.
  The Sherman reads 52.5 m while driving. A 35 m machine gun sees 72.5 m at rest at rank 5, including the MG42 whose earlier ranks already add
  15 m. Compare `veterancy_five_ranks` on both sides. The regular armoured car and jeep figures remain unchanged.
- The engine applies sight additions before multipliers. The two stationary sniper abilities used to push both five-star snipers to the
  engine limit of 127 m. A sniper's fifth star now disables both. Only the listed US sniper squads can recruit a Spotter. See
  [Sniper spotter](sniper-spotter.md) for the measured control and the first-star interaction.
- One more soldier needs a squad whose largest loadout row can grow by one without the others
  (ruling 2 below); squads of one soldier and a few campaign squads take health +25 % instead.
- The Panzer Elite keep choosing a path at each rank: at ranks 4 and 5 their offensive and defensive
  choices give one and a half times the stock level-3 path bonus (accuracy and penetration +22.5 %,
  firing and reloading faster; or 22.5 % less suppression, for vehicles more speed and health and
  less damage and accuracy taken), one path per level and only at the rank. Rank 5 adds the unit
  kind's Legend signature whichever path was chosen.

## Rank icons

Ranks 4 and 5 take new textures above the units' heads (`icon_name`), on the selection panel
(`taskbar_icon_name`) and in the rank-up message (`kicker_icon_name`), in the stock families. As at
the stock ranks, one texture serves above the heads and on the panel, except for the British
officers' and the Panzer Elite panels, which have their own:

| Textures | Size | Used for |
| --- | --- | --- |
| `odds/veterancy_generic_lv4`, `_lv5` | 64 x 32 | above the heads of US and Wehrmacht infantry and the British officers; the infantry's panel |
| `odds/veterancy_gnrc_vehicle_lv4`, `_lv5` | 128 x 32 | US and Wehrmacht vehicles, above the heads and on the panel |
| `odds/veterancy_axis_4`, `_5` | 16 x 16 | Panzer Elite, above the heads (hidden by the stock game, as ranks 1 to 3 are) |
| `odds/veterancy_axis_taskbar_04`, `_05` | 64 x 64 | Panzer Elite, panel |
| `odds/veterancy_allies_taskbar_04`, `_05` | 64 x 64 | British officers, panel |
| `odds/veterancy_kicker_allies_4`, `_5` | 64 x 64 | US and British rank-up message (chevrons) |
| `odds/veterancy_kicker_axis_4`, `_5` | 64 x 64 | Wehrmacht and Panzer Elite rank-up message (diamonds) |
| `research/icon_research_axis_<group>_vet_4`, `_5` | 64 x 64 | Kampfkraft purchase buttons, four groups |
| `upgrades/icon_upgrade_pnze_offense_04`, `_05`, `defense_04`, `_05` | 64 x 64 | Panzer Elite path buttons (IV, V) |

How Codex's masters became these textures: rulings 11 to 14, 16 and 17.

**Panzer Elite path marks.** Above a Panzer Elite squad the stock game shows one mark per path
level chosen (the offensive or defensive mark), and a flashing "choose a path" indicator where the
next mark goes. They are art objects of the squad and vehicle decorators
(`art/ui/screens/decorators.screen` and `decorators_widescreen.screen`: `upgrade01` to `03`,
`upgrade_indicator01` to `03`) and flashes in `art/ui/animations/decorators.lua`. The mod adds a
fourth and fifth of each, copies of the third: the stock marks stand two on a row with the third
centred below, and marks 4 and 5 stand left and right of mark 3, so level 5 shows two marks over
three (ruling 15). Ranks 4 and 5 flash the indicator in their own place, and the level 4 and 5
paths put their mark there.

## How it is built

- `config/veterancy.json`: the numbers (scope, unit kinds, thresholds, bonuses, textures, Kampfkraft
  costs, the path scale, the fallbacks).
- `scripts/lib/veterancy.js`: the squad layer, ranks 4 and 5 for one squad. Every build that writes
  a squad file applies it: this feature's build, garrison repair's (engineers and Panzer
  Grenadiers) and the Elite Mortar Section's.
- `node scripts/build-veterancy.js --write | --check`: the squads no other feature writes, the eight
  Kampfkraft purchases (`upgrade/axis/hedgefire_veteran_<group>_<4|5>`) and their Kampfkraft Center
  buttons, the eight Panzer Elite paths (`upgrade/axis_pe/hedgefire_vet_<kind>_<path>_<4|5>`), the
  strings (localization range `veterancy`), the decorator screens and flashes with the fourth and
  fifth path marks (`Data/art/ui/screens/decorators*.screen`, which hold [the sign of a Stonewall unit's level](stonewall.md#the-sign-of-a-level) too, `Data/art/ui/animations/decorators.lua`,
  made by `scripts/lib/path-marks.js` from the stock files in `local/reference/ui-originals/WW2Art`), and
  `reports/veterancy-build.json` (every squad's kind, thresholds and rank contents, for review).
  Check mode also verifies that every squad file in the mod source carries the layer, that ranks 1
  to 3 stay stock, that every rank 4 and 5 texture exists, and that every path mark the new ranks
  and paths switch exists in both screens with a flash bound to it.
- `local\tools\art-venv\Scripts\python.exe scripts\export-veterancy-icons.py [--check]`: the 26 textures
  from the masters in `design/hedgefire/veterancy/`, and `reports/veterancy-icons.json`.
- In game: `tests/runtime/cases/veterancy_five_ranks.scar`, once per army (commands in its header),
  then the start-up check (`--boots 20`).

## Verified

Without the game: `node scripts/build-veterancy.js --check` (250 squads: 69 line infantry, 30
artillery, 28 anti-tank guns, 19 machine-gun teams, 6 snipers, 39 tanks, 57 light vehicles, 2
officers; 84 earn ranks by combat, 110 by purchase, 56 through Panzer Elite paths; 112 path-mark
decorators found in both screens with their flashes), the garrison repair and Elite Mortar checks,
`export-veterancy-icons.py --check` (26 textures) and `manage.py check`.

In game, `veterancy_five_ranks` on 2026-11-27 (Skirmish, `2p_argentan_crossroads`), after the
correction of the marks above the heads (the first build passed the same checks in runs
`20261126T230515Z` to `20261126T231254Z`):

| Army | Run | Checks | Measured |
| --- | --- | --- | --- |
| US | `20261127T073607Z` | 24 | ranks at 60 / 108 (Sherman) and 64 / 128 (Riflemen); Sherman health x1.2 and sight 52.5 m, and its gun hitting a truck at 51 m where a stock Sherman stayed silent; Riflemen healing 0.176 hit points a second at rank 4 (rank 3: none), one more man (6 -> 7), reinforced and refilled after losing two; sniper health x1.15 and sight 70 m; machine-gun sight 52.5 m; jeep sight 82.5 m |
| Wehrmacht | `20261127T073942Z` | 65 | each Kampfkraft level raising its group one rank (tanks, infantry, support, vehicles), levels 4 and 5 giving ranks 4 and 5, Grenadiers made after level 5 starting at rank 5; Panzer IV health x1.2, sight 52.5 m and its gun hitting a truck at 52 m where a stock Puma stayed silent; Grenadiers 4 -> 5 men; sniper health x1.15 and sight 80 m; MG42 and Puma sight 52.5 m; motorcycle sight 82.5 m |
| Panzer Elite | `20261127T073111Z` | 28 | Jagdpanther rank 5 (366), sight 52.5 m and its gun hitting a truck at 60 m where a 222 stayed silent; Panzer Grenadiers: offensive 4 refused at rank 3, bought at rank 4, defensive 4 then refused, defensive 5 bought at rank 5; 3 -> 4 men; 222 sight 52.5 m, and the 222 buying the five vehicle paths in turn |
| British | `20261127T074235Z` | 9 | Lieutenant ranks at 102 / 198 and Captain at 60 / 108; rank 5 gives exactly 100 manpower and 50 munitions, with its message |

The screenshots of every run were looked at. Above the heads, Riflemen, Grenadiers and the
Lieutenant show three marks at rank 3, four at rank 4 and five at rank 5, in rank 3's span over
the health bar; a Sherman shows four and five, a rank-5 Panzer IV five. Panzer Grenadiers show
their path marks two over one at level 3, two over two after level 4 and two over three after
level 5 (the defensive shield in the fifth place), and a 222 with all five levels two over three
with its defensive fourth mark on the left; the fifth "choose a path" indicator was caught
flashing 0.5 s after the rank-up. The selection panel shows four and five marks inside the badge
(infantry), and the rank-up message the new chevron badge with its glow (the officers' rank 5 also
its "Field promotion" message). Wehrmacht: the Kampfkraft Center offers level 4 after level 3 and
level 5 after level 4 (the level-4 button with one empty diamond) and nothing after level 5.
Panzer Elite: the path buttons show IV at rank 4 and V at rank 5 and go once bought. Start-up
check: 20 starts, no crash (run `20261127T074405Z-boots`).

The rebuilt buttons (ruling 17) were looked at in game on 2026-11-27:

- **Wehrmacht** (run `20261127T120108Z`, 65 checks): the Kampfkraft Center shows the infantry,
  support and vehicle groups' level 4 buttons with five diamonds, the last one empty, and their
  level 5 buttons with all five filled. Those diamonds match the stock level-1 diamonds of the
  groups still at level 1 beside them.
- **Panzer Elite** (run `20261127T120451Z`): the offensive and defensive path buttons show IV and
  then V in the stock numerals.

## Limits

- **Measured through SCAR:** ranks, thresholds, purchases, health, regeneration, sight, squad size,
  reinforcement, the Panzer Elite path rules, the officers' gift, and one gun's reach per army.
  Not measured: accuracy, damage, penetration, suppression, firing and reloading speed, vehicle
  speed, barrage range and recharge. The engine has no getter for them; they use the same modifier
  blueprints, application types and targets as the stock ranks, which the data check verifies.
- **Skirmish only**, one map, one opponent. Campaign missions and LAN are not tested; the campaign
  squads carry the same ranks.
- **Textures the game does not show here:** the Panzer Elite hide their rank art in the stock game
  (`hide_ingame_veterancy_art`), so their dots above the heads, panel diamonds and rank-up
  diamonds did not appear, as ranks 1 to 3 do not; the British officers' panel shows no chevrons
  at any rank; and Wehrmacht ranks bought at the Kampfkraft Center showed no rank-up message, the
  stock level 3 included. The textures exist so that each family is complete wherever the game
  draws it.
- **Not looked at:** the fourth "choose a path" indicator (it is lit for 0.3 s in every 2.5 s and
  no frame caught it; it is built as the fifth, which one did), and a rank 4 or 5 squad's marks on
  the badge of a building it holds (which of the squad's rank textures that badge takes is not
  known; ranks 4 and 5 name four- and five-mark textures in all three fields).
- The range bonus is on the squad's main hardpoint, so a team weapon's crew carry it on their own
  small arms too (ruling 3).
- The Wehrmacht AI may buy levels 4 and 5: they keep level 3's AI settings.
- Tooltips need the mouse and sounds are off in the harness; neither was checked.
- The Elite Mortar Section reaches 337.5 m at rank 5 (ruling 6).

## Rulings made during the build

Decided by the agent while executing the approved plan; each says what it costs if wrong.

1. **Which texture goes where.** The probe showed `icon_name` above the heads, `taskbar_icon_name`
   on the selection panel and `kicker_icon_name` in the rank-up message. Ranks 4 and 5 take their
   family's rank 4 and 5 texture in all three fields, as Blitzkrieg's ranks 4 and 5 do (their
   `icon_name` and `taskbar_icon_name` are `veterancy_generic_lv4` and `_lv5`). The first build
   kept rank 3's `icon_name`, reading "nothing new above the heads" as "rank 3's marks"; the user
   corrected it on 2026-11-27. If wrong: the texture map in `config/veterancy.json`.
2. **One more soldier is a per-squad factor.** `max_squad_size` changes every loadout row (+1 gave
   the Riflemen two more men), so the build picks, per squad, a multiplication that raises only the
   largest row by one whether the engine rounds, floors or multiplies the total (Riflemen x1.225).
   Where no factor does that (rows such as 2 + 1), and for squads of one soldier (an officer, a
   medic, a Knight's Cross holder, where one more would be a second unique unit), rank 5 gives
   health +25 % instead. If wrong: `squad_size_fallback` in the configuration.
3. **Entity modifiers use `apply_to_entity`.** Health with an empty application type did nothing in
   the probe, so health, regeneration, damage, accuracy and penetration taken, sight and speed are
   applied to the entities; squad suppression and squad size to the squad; weapon bonuses to
   `hardpoint_01`, as every stock rank places them. A team weapon's crew therefore carry a range
   bonus on their own small arms too, as they carry the stock accuracy bonuses. If wrong: the
   `STATS` table in `scripts/lib/veterancy.js`.
4. **Squads written by two features.** Garrison repair's engineers and Panzer Grenadiers and the
   Elite Mortar Section are written by their own builds, which now apply the veterancy layer
   (`scripts/lib/veterancy.js`); `build-veterancy.js --check` verifies every squad file in the mod
   source carries it. If wrong: a rebuild of the feature that writes the squad.
5. **Captured weapons follow their weapon.** Capture squads hold the gun alone and take their crew
   from the capturing squad, so they are classified by the weapon in their name (machine gun,
   artillery, anti-tank, anti-aircraft as the stock anti-aircraft guns, which are light vehicles),
   and a crew sight of 35 m is assumed where no entity sees (every stock soldier able to crew has
   35 m). Empty generic capture squads count as infantry and take the fallback health.
6. **Artillery range.** "1.5 times the range" covers every weapon of the entity that owns the
   barrages (auto-fire, barrage and smoke) and each barrage ability's own range (+50 %), so a
   rank-5 barrage reaches as far as its auto-fire. The Elite Mortar Section is a US mortar squad and
   gets the same: 225 -> 337.5 m, more than the width of the 288 m test map. If wrong: exclude it
   in the configuration.
7. **Panzer Elite.** Ranks 4 and 5 give nothing by themselves except rank 5's signature, as the
   stock Panzer Elite ranks give nothing but a marker; the level 4 and 5 paths carry the bonuses.
   The new rank entries flash the "choose a path" indicator in the fourth and fifth mark's place,
   and the level 4 and 5 paths switch it off and show their mark there, as levels 1 to 3 do in
   theirs (the first build kept three marks; corrected with ruling 1). Squads whose ranks add a
   path automatically (Eselschreck, Vampire, the 251 and the Bergetiger) add the level 4 and 5
   defensive paths.
8. **Thresholds by how a squad earns them.** A rank 3 of 1000 or more is bought (Wehrmacht):
   +1000 and +2000. Every other squad, including the Wehrmacht's captured Hotchkiss (6 / 12 / 18),
   follows the combat rule.
9. **Button icons.** The stock Kampfkraft buttons show the level as filled diamonds and the Panzer
   Elite path buttons as Roman numerals, so levels 4 and 5 get new button icons too (eight
   Kampfkraft, four path).
10. **Test and campaign squads** in the stock data (`battle_sim_*`, `_test_*`, mission variants) are
    included: the rule is the folder, and they cost nothing.
11. **How Codex's designs become textures.** Codex designed every rank 4 and 5 texture by editing
    the family's stock rank 3, with ranks 1 and 2 as references (masters and prompts in
    `design/hedgefire/veterancy/`). Its pixels do not sit on the texture grid exactly, so
    `scripts/export-veterancy-icons.py` keeps the design and makes the pixels the family's: the
    panel marks and both kinds of diamonds are the stock rank-1 mark drawn where Codex placed its
    marks (the stock ranks 2 and 3 are built that way); the US rank-up badge is sampled at Codex's
    own block grid in the family's colours; the button marks are built from the stock buttons' own
    diamond and numeral in Codex's layout (ruling 17). The officers' panel chevrons
    extend the stock rank-3 stack by one band per rank, as Codex's design shows, because Codex's
    own chevrons left the stack's ends open and lost the dark lines between bands. If wrong: a new
    master, or the family's way in the export script.
12. **Rank-up badges keep the family's frame and glow.** The image tool returns only opaque or
    transparent pixels, so Codex drew the marks alone; the export adds the stock 3-pixel black
    frame to the US badge (Codex drew 1 pixel) and a glow fitted to the stock rank 3 (a blur of the
    badge, never darker than rank 3's glow). The button marks carry the stock diamond's halo and
    shadow and the stock numeral's outline and shadow (ruling 17).
13. **Layouts.** The panel draws the rank strip over the unit's badge, and rank 3's three marks
    already fill the badge's width: in game a centred row of four or five stock-size marks hung past
    the badge (run `20261126T224741Z`). So ranks 4 and 5 keep rank 3's span and narrow the marks,
    taking fill columns out of the stock mark's middle (infantry 10 -> 7 and 6 pixels, vehicles
    14 -> 13 and 10). Four diamonds stand as a square, five as on a die. A level-4 Kampfkraft button
    shows five smaller diamonds with four filled (the stock buttons show the levels still to buy as
    empty diamonds), level 5 all five filled; three stock-size diamonds in a row would cover the
    upgrade badge, so the five are the stock diamonds at two thirds of their size (ruling 17).
14. **Texture compression.** Pillow's DXT5 encoder stored the stock marks' alpha 205 as 164 (the
    marks looked grey); the export keeps, per 4 x 4 block, Pillow's encoding or a direct one with
    the block's own extremes as endpoints, whichever is closer. Re-encoding the stock textures
    this way is exact for the panel marks and within 18 alpha and 3 colour levels for the others.
15. **Where path marks 4 and 5 stand.** The stock decorators have three places, two on a row and
    the third centred below; the mod adds two more on the third's row, left and right of it, as
    far from it as the second is from the first (`scripts/lib/path-marks.js`). Two rows keep the
    marks under the unit's badge (in the widescreen layout the lower row of three is exactly the
    badge's width); a third row would hang lower over the unit. Level 4 shows two marks over two,
    level 5 two over three. The added art objects are copies of the third with their own name,
    place and ID, and the added flashes copies of the level-3 flash on the new indicator; nothing
    else in the three files changes (the build parses its output to verify it). The stock vehicle
    paths' decorator that switches the indicator off names `vehicle_upgrade_flash1`; the copies
    keep it, as a decorator that switches off plays nothing. If wrong: the rule in
    `scripts/lib/path-marks.js`.
16. **The Panzer Elite dots above the heads.** `veterancy_axis_4` and `_5` are hidden in game, as
    the stock Panzer Elite dots are, and exist so that a rank 4 or 5 entry never names rank 3's
    three dots. They have no Codex master (nothing new is drawn above heads): the export draws the
    stock rank-1 dot where the same rank's Panzer Elite diamonds stand (a square, a die), on the
    stock dots' spacing. If wrong: their family in `scripts/export-veterancy-icons.py`.
17. **The buttons, rebuilt from stock art (2026-11-27).** The user saw in game that the level 4
    and 5 Kampfkraft button of the support group (the snipers' button) was wrong. The first build
    sampled Codex's pixels, so every group's diamonds came out jagged in their own way (the support
    group's like stars, the infantry's with one blurred), and the path buttons' IV and V were heavier
    than the stock I to III, in a cleared box that cut the bullets' soft shadow. The buttons now take
    only the layout from Codex's designs:
    - The stock diamond, filled and empty, is read from the three diamonds of the vehicle buttons,
      each pixel where no other diamond touches it. The vehicle picture stays clear of them; the
      export asserts that the sprites rebuild the stock marks within DXT noise.
    - The three stock diamonds are lifted off each group's level-3 button. Under their partly
      transparent edge the picture is unmixed; their halo's faint outer ring is cleared.
    - Five diamonds go on the stock lattice at two thirds of their size, three over two, with the
      last one empty at level 4. All four groups get the same marks.
    - IV and V are made of the stock I: the V is two I tops whose stems step inward to a point on
      the I's baseline. III is lifted with the level-1 button, which shows the same picture
      without it.

    If wrong: `kampfkraft` and `numeral_button` in `scripts/export-veterancy-icons.py`.

## Stock veterancy

Surveyed on 2026-11-26 from the stock attribute data (multiplayer squads).

- **US (28 squads):** ranks by combat, per squad. Infantry 8 / 16 / 32 experience, tanks 12 / 24 /
  36. Most infantry: rank 1 accuracy +15 % and accuracy against them -20 %; rank 2 suppression -25
  %, firing 25 % faster, damage taken -15 %; rank 3 damage +50 %, accuracy +20 %. Riflemen get +25
  % accuracy at rank 1 and +6 m sticky-bomb range at rank 2. Snipers: rank 1 health +15 %, sight +20
  %; rank 2 suppression -25 %, better camouflage, damage taken -15 %; rank 3 damage +50 %, range +15
  %. Tanks and tank destroyers: speed +25 %, then penetration +50 %, then damage +25 %.
- **Wehrmacht (39 squads):** ranks bought at the Kampfkraft Center in four groups (infantry,
  support weapons, vehicles, tanks), three levels each, each adding 1000 experience to every unit
  of the group (ranks at 1000 / 2000 / 3000). Infantry: self-healing, then elite armour, then health
  +20 %. MG42 teams: reloading 25 % faster and accuracy +25 %, elite armour, sight +15 m. Panzer IV
  and Panther: damage taken -15 %, a roof machine gun, armoured skirts. Support weapons and light
  vehicles: damage taken -15 %, health +15 %, penetration taken -25 %.
- **Panzer Elite (38 squads):** ranks by combat, per squad (infantry 8 / 22 / 38 or 12 / 26 / 40,
  vehicles 12 / 29 / 51); the ranks themselves give nothing but a marker, and at each rank the
  player picks a free path for the squad: offensive (accuracy +15 %, penetration +15 %, about 10 %
  faster fire) or defensive (infantry: suppression -15 %; vehicles: health and speed +15 %, damage
  and accuracy taken -10 %).
- **British (40 squads):** sections and vehicles have three rank entries with no experience and no
  bonus; only the Lieutenant and Captain gain ranks (Lieutenant 12 / 30 / 54: damage taken -15 % and
  +15 health, then accuracy taken -25 % twice and one command point; Captain 12 / 24 / 36: +20 health,
  then point capture).
