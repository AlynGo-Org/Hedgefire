# Five-star veterancy (design)

Status: **approved by the user on 2026-11-26 and being built** by
[`plans/2026-11-26-five-star-veterancy.md`](plans/2026-11-26-five-star-veterancy.md): the attribute
data is built (`scripts/build-veterancy.js`, `config/veterancy.json`); the rank icons and the
in-game cases follow.

## Decisions so far (user, 2026-11-26)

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
  those icons as references, and reviewed until they pass. The indicator above units' heads keeps
  the stock design: nothing new is drawn for it.
- Future: special capabilities offered in the commander trees, as Blitzkrieg does.

Feasibility: Blitzkrieg ships 175 squads with five ranks and 156 with four on this engine
(`blitzkrieg-architecture.md`), so the engine accepts more than three ranks. Stock ranks and how
each army earns them: [Stock veterancy](#stock-veterancy).

## Proposal

### How hard ranks 4 and 5 are

- **By combat (US, Panzer Elite, British officers):** each of the two new steps needs twice the
  experience of the step before it. US Riflemen 8 / 16 / 32 become 8 / 16 / 32 / **64 / 128** (the
  user's chosen example); a Sherman 12 / 24 / 36 becomes 12 / 24 / 36 / **60 / 108**; Panzer
  Grenadiers 12 / 26 / 40 become 12 / 26 / 40 / **68 / 124**.
- **By purchase (Wehrmacht):** two more levels in each of the four Kampfkraft groups, each adding
  1000 experience as the stock levels do (ranks at 4000 and 5000). Level 4 costs twice level 3,
  level 5 three times, so they are the dearest upgrades of the army:

  | Group | Level 3 (stock) | Level 4 | Level 5 |
  | --- | --- | --- | --- |
  | Infantry, tanks | 300 manpower, 70 fuel, 50 s | 600 manpower, 140 fuel, 75 s | 900 manpower, 210 fuel, 100 s |
  | Support weapons, vehicles | 250 manpower, 50 fuel, 50 s | 500 manpower, 100 fuel, 75 s | 750 manpower, 150 fuel, 100 s |

  Each level appears only after the one before it, as levels 2 and 3 do in the stock game.

### What ranks 4 and 5 give

Rank 4 (**Elite**) strengthens what the unit is for. Rank 5 (**Legend**) adds a signature
capability that no other unit of its kind has, including the long reach the earlier tests gave as a
flat change. Values multiply the unit's value at rank 3.

| Unit kind | Rank 4: Elite | Rank 5: Legend |
| --- | --- | --- |
| Line infantry (riflemen, airborne, rangers, engineers, grenadiers, volksgrenadiers, stormtroopers, panzer grenadiers, paratroopers, officers' squads) | accuracy +15 %, damage taken -10 %, slow self-healing (0.18 hit points a second, the Wehrmacht's stock rank-1 value) | **one more soldier** in the squad (it reinforces to the new size), firing 25 % faster, suppression halved |
| Snipers | accuracy +20 %, health +15 %, damage taken -15 % | **twice the stock range and sight** (US 50 -> 100 m and 35 -> 70 m), firing 25 % faster |
| Machine-gun teams | suppression dealt +25 %, accuracy +15 %, damage taken -10 % | **1.5 times the stock range and crew sight** (MG42 45 -> 67.5 m), suppression taken halved |
| Mortars, howitzers and rocket launchers | firing 15 % faster, accuracy +20 % | **1.5 times the range**, barrage abilities recharge 30 % sooner |
| Anti-tank guns (57mm, Pak 38, 88, Marder III, AT halftrack) | penetration +25 %, damage taken -15 % | **1.5 times the stock range** (57mm and Pak 38 60 -> 90 m), accuracy +20 % |
| Tanks and tank destroyers | reloading 15 % faster, damage taken -10 %, penetration taken -10 % | **tank ace: 1.5 times the main gun's range and the crew's sight** (Sherman 40 -> 60 m, sight 35 -> 52.5 m), health +20 % |
| Armored cars, half-tracks, jeeps and trucks | speed +15 %, accuracy +20 % | **recon: 1.5 times the sight**, damage taken -15 %, firing 15 % faster |
| British Lieutenant and Captain | damage taken -15 %, accuracy against them -15 % | **field promotion: the player receives 100 manpower and 50 munitions once**, and damage taken -10 % more |

The Panzer Elite keep choosing a path at each rank: at ranks 4 and 5 their offensive and defensive
choices give one and a half times the stock level-3 path bonus, and rank 5 adds the unit kind's
Legend signature whichever path was chosen.

### Rank icons

New textures for ranks 4 and 5 in each stock family that a rank 4 or 5 unit uses outside the world
view, made with Codex from the stock icons and checked at native size against ranks 1 to 3:

| Family | Stock size | Used for |
| --- | --- | --- |
| `odds/veterancy_generic_lv4`, `_lv5` | 64 x 32 | infantry rank on the unit's panel |
| `odds/veterancy_gnrc_vehicle_lv4`, `_lv5` | 128 x 32 | vehicle rank on the unit's panel |
| `odds/veterancy_kicker_allies_4`, `_5` | 64 x 64 | US rank-up message (chevrons) |
| `odds/veterancy_kicker_axis_4`, `_5` | 64 x 64 | Wehrmacht and Panzer Elite rank-up message (diamonds) |
| `odds/veterancy_axis_taskbar_04`, `_05` | 64 x 64 | Panzer Elite rank on the unit's panel |
| British officer families | to be read from their squads | officer rank |

Which field the engine draws above units' heads and which on the unit's panel is measured in game
first; the above-head field keeps the stock rank-3 texture at ranks 4 and 5.

## Build and checks (after approval)

- One build script and one configuration file: every squad's ranks 4 and 5 (thresholds, icons and
  bonuses by unit kind), the Wehrmacht's eight new upgrades and the Kampfkraft Center's buttons, the
  Panzer Elite's new path upgrades, the British officers, and the icons. A data check verifies the
  result against the stock files.
- In-game probes before the build relies on them: a squad reaches rank 5 through
  `Squad_IncreaseVeterancyExperience` and `Squad_GetVeterancyRank`; a rank-5 squad gains its extra
  soldier (`max_squad_size`, used in stock only by a Panzer Elite player upgrade); which texture is
  drawn above heads.
- An in-game case per army: ranks 4 and 5 are reached at the planned experience or purchase, their
  bonuses take effect (health, sight, range and squad size read through SCAR), and screenshots of
  the panel and the rank-up message are looked at. Then the start-up check.

## Rulings made during the build

Decided by the agent while executing the approved plan; each says what it costs if wrong.

1. **Which texture goes where.** The probe showed `icon_name` above the heads, `taskbar_icon_name`
   on the selection panel and `kicker_icon_name` in the rank-up message, so ranks 4 and 5 keep
   rank 3's `icon_name` and take new panel and message textures, as the plan said. If wrong: one
   field per family in `config/veterancy.json`.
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
   The new rank entries show rank 3's "choose a path" indicator again, which the path purchase
   switches off as level 3's does; the level 4 and 5 paths do not change the three path pips
   above the squad (nothing new above heads). Squads whose ranks add a path automatically
   (Eselschreck, Vampire, the 251 and the Bergetiger) add the level 4 and 5 defensive paths.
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
    marks (the stock ranks 2 and 3 are built that way); the US rank-up badge and the button marks
    are sampled at Codex's own block grid in the family's colours. The officers' panel chevrons
    extend the stock rank-3 stack by one band per rank, as Codex's design shows, because Codex's
    own chevrons left the stack's ends open and lost the dark lines between bands. If wrong: a new
    master, or the family's way in the export script.
12. **Rank-up badges keep the family's frame and glow.** The image tool returns only opaque or
    transparent pixels, so Codex drew the marks alone; the export adds the stock 3-pixel black
    frame to the US badge (Codex drew 1 pixel) and a glow fitted to the stock rank 3 (a blur of the
    badge, never darker than rank 3's glow). The new button marks carry no soft shadow: a fitted
    one came out heavy, and the stock one is faint on the dark command panel.
13. **Layouts.** Rows of marks are centred from rank 4 on, as rank 3's row is: the stock rows grow
    to the right from a fixed left edge, which leaves no room for a fifth infantry mark. Four
    diamonds stand as a square, five as on a die. A level-4 Kampfkraft button shows five smaller
    diamonds with four filled (the stock buttons show the levels still to buy as empty diamonds),
    level 5 all five filled; three stock-size diamonds in a row would cover the upgrade badge.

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
  +15 health, then accuracy taken -25 % twice and a resource gift; Captain 12 / 24 / 36: +20 health,
  then point capture).
