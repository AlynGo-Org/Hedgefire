# Officers, retreat points and forward headquarters (group 4): implementation plan

**Spec:** [officers-and-retreat-points.md](../officers-and-retreat-points.md), approved by the owner on 2026-12-24 with all three recommendations.
**Skill:** `running-a-plan`. The way in is the last groups': settings joined by `scripts/lib/company-commanders.js`, copies by
`scripts/build-blitzkrieg-vehicles.js`, cells by `config/command-cards.json`.

**Goal:** the last of Blitzkrieg's groups: its officers with their auras, calls and retreat points, the squads' order to gather at them, and the forward headquarters; self-contained,
on the stock scale, used by the AI.

**Architecture:** settings in `config/officers.json` (joined to the armies' as the defences' are) and `config/forward-hqs.json` with one new layer, `scripts/lib/forward-hqs.js`, for what a squad's
file says about the houses and gliders that make it beside its own building.

## Execution protocol

None. Run every task to the end, then report once (the owner takes the tests for the scenes, 2026-12-24). Everything else is a ruling, recorded below.

## Measured before (2026-12-24, `probe_converted_house_panel`, runs `061805Z` and the three after it)

- **A defect of the earlier groups:** a converted house lost the 57 mm (US) and the mortar and the Pak 38 (Wehrmacht). The same squad file stands in its own building and in the house, and the page mark
  given it there (shown while `ability_lock_out_submenue` is on) never holds in a house. This group mends it.
- A converted house does not place squads by their cell: `Data/game/taskbar.lua` `converted_building_production_buttons` fills 1, 2, 3, 4, 6, 7, 9, 10, 11, 12 in the order of the race
  blueprint's `ambient_building_upgrade_squads.style_01`, leaving out what is hidden. Cell 8 is free for a button, 5 is Unload, 12 the rally point.
- So one squad file serves both places; no `_fhq` twins as in Blitzkrieg, but for one (the Tommies, whose cell 1 is the Sappers' too, on the glider).

## Rulings

1. **Going to the officer or the point** keeps Blitzkrieg's lists of squads and its orders: one cell for both, the point's order in place of the officer's while a point stands. Shown only while its target stands
   (Blitzkrieg greys the officer's). Cell 12, Blitzkrieg's: on the second page where the squad has one (the spec), else on its only page, whose two Drop buttons then share the other cell. Where 12 of the second page is taken: 6 there, over the
   build menu the first page has. Four builders' cards are full (US and Combat Engineers, Luftwaffe and Assault Pioneers): there the order shares 12 with the Drop button.
2. **Left out:** Blitzkrieg's `retreat` item and `suppression_break_ability_retreat` (what they do the stock retreat does), the infiltration team's retreat to a US glider (its name begins with a space: dead in Blitzkrieg too).
3. **The stock British "Withdraw to Captain's Position"** stays the stock one (60 s recharge), hides while a point stands and ends Hold Position, as Blitzkrieg's.
4. **The Terror Doctrine's Officer** comes in the stock Officer's place, as in Blitzkrieg: the stock one's button hides with that doctrine, and the orders the Terror tree gave him on 2026-12-17 (binoculars, "Get up and
   fight", more experience) go to the man they belong to. A player without a doctrine still has the stock Officer.
5. **Made in:** the Ranger Captain in the Barracks (Blitzkrieg's cell 7, for which the Repair Engineers went to 6), the Terror Officer in the Quarters (9, the Blitzkrieg Doctrine's anti-tank squad's), the Hauptsturmführer in the Kampfgruppe Kompanie (second page, 3).
6. **A converted house has two pages**, Blitzkrieg's button at cell 8: five squads of the line, then the rest (first infantry on one page and guns on the other, in cells 1, 2, 3, 4, 6, 9, 10, 11; changed the same evening, for a squad inside lays its own orders over 9 to 11). Garrison repair keeps 7 of the first page. The Knight's Cross Holders stay, which Blitzkrieg took out.
7. **The Panzer Elite convert houses to a forward HQ too**, as in Blitzkrieg, beside their own medical house (whose button moves to cell 2).
8. **The Airborne Company's own conversion** (400 manpower, 45 s), which the spec forgot, comes with the forward Airborne HQ: the same orders and guns in a house.
9. **The HQ glider** makes Hedgefire's own squads and reinforces while its sector is its player's.

## Tasks

- [x] **1. The case first**: `officers`, one part per army (made at its price in its building, refused as a second; the aura read on a squad inside and outside 40 m; the calls; the point set for 50 munitions, one at a time; a squad's way to the officer,
  to the point once one stands, and by the Retreat button to the nearest reinforcing place all the same); `forward_hqs` (what a converted house, the Airborne house and HQ and the glider make and refuse, that they reinforce and draw a retreat). Red on the files as they are.
- [x] **2. The officers**: `config/officers.json`; copies, prices, the stock officers' orders and cards; art, texts.
- [x] **3. The retreat orders** on every squad of Blitzkrieg's lists: cells, the Drop buttons' new places, `check-card-cells.js` with a rule for them.
- [x] **4. The forward headquarters**: `config/forward-hqs.json`, `scripts/lib/forward-hqs.js`, the race lists, the conversions, the houses, the Airborne HQ in the 82nd's menu, the glider; smart retreat and the menu reset know them.
- [x] **5. The AI**: one officer, behind the infantry; a point where its fighting is; hurt but whole squads go there; the glider; the Airborne HQ. Cases `ai_orders`, `ai_defences` extended; one watched game.
- [x] **6. Looked at**: a picture of every new unit and structure, the officers' cards, the panels of the buildings and houses.
- [x] **7. The rest**: docs, `changes.md`, roadmap, commit.

## Run record

1. **Before** (the last commit's files): `officers` Wehrmacht, 3 of 6 failed (`20261224T074501Z`: no aura, no orders to gather); `forward_hqs --part panel` Wehrmacht, 8 of 21
   (`073758Z`: no second page, no mortar, Pak 38, Stormtroopers or Volkssturm in a house).
2. **Found by the first green runs:** a production queue takes six; the called Riflemen came back for 1 manpower a man (the stock file of their name), now the stock Riflemen; the smoke stood in cell 4 of the Airborne HQ, where no order
   shows, now 7; the jeep and the 57 mm shared its cell 3 (a copy of the jeep at 2). `check-building-panels.js`, written for that, found four more pairs.
3. **Slot items** (`probe_shared_cell`, `074912Z`, `080708Z`): a trench gave its men nothing; given by its hold, they have the item inside alone. `trench_mine`: US 7 of 7 (`080857Z`).
4. **`officers`:** Wehrmacht `081048Z` (every failure the case's own: a point is destroyed by `Entity_Kill`, not by health 0), US 41 of 41 (`081544Z`), British 27 of 27 (`081911Z`),
   Panzer Elite 30 of 31 (`082317Z`). The one is a defect: a squad whose second page was open when the officer fell had no button back to its first. A page button stays now while its page is open.
5. **`forward_hqs --part panel`:** US 28 of 29 (`075451Z`, the seventh squad of a full queue), Wehrmacht 23 of 23 (`082815Z`), Panzer Elite 12 of 12 (`083111Z`), British 0 of 6 (`082555Z`): the glider held no mark, for its file
   had no `upgrade_ext`; with it 6 of 6 (`084317Z`). `--part serves`: US 23 of 23 (`083531Z`), Wehrmacht 5 of 5 (`085129Z`).
6. The page button that stays (`officers --part Luftwaffe`): 4 of 4 (`084529Z`).
7. **The officers made by the AI** (`infantry_squads --part officers`): US 11 of 11 (`085530Z`), Panzer Elite 11 of 11 (`090300Z`); Wehrmacht 14 of 15 (`085942Z`), the case's own fault: the Terror Officer asks for
   the Krieg Barracks, as in Blitzkrieg, which the scene lacked.
8. **The AI's officer never set his point** (`ai_orders --part officers`, `090504Z` US, 4 of 10 failed): the order to follow a squad, given in the same moment, took the other back (`probe_point_order`, `090959Z`). He is left alone for 6 s now:
   US 10 of 10 (`093625Z`).
9. **A hurt Panzer Elite squad stopped 27 m from its house** (`forward_hqs --part serves`, `085334Z`): a fault of the smart retreat since 2026-12-11, not of the house ([smart-retreat.md](../smart-retreat.md#verification)). Engine patch
   version 9: Panzer Elite 7 of 7 (`101616Z`); `smart_retreat` US 66 of 66 (`101838Z`), Panzer Elite 61 of 61 (`102434Z`).
10. **Texts of Blitzkrieg's that tell something else** (every new button's read in a list): the retreat point's use, the Heavy Weapon Squad's limit, the strafing run's name.
11. **Two orders in one cell** (`probe_shared_cell`): neither the slot nor what came first decides which is seen (`092920Z`, `103815Z`). The order to gather hides now while the squad holds a weapon it could drop.
12. **The glider never came by a script's order** (`forward_hqs --part serves`, `083350Z` to `113014Z`): such an order carries no direction. By the button and two posted clicks it lands, for 250 manpower
    (`--part call`, 3 of 3, `113910Z`).
13. **A squad inside a house lays its own orders over cells 9 to 11, and an order in 5 hides Unload** (`--part inside`, US, 2 of 10 failed, `124413Z`). At most five squads on a house's first page and six on the second since:
    US 29 of 29 (`132919Z`), Wehrmacht 14 of 14 (`133625Z`), Panzer Elite 6 of 6 (`134548Z`); every button of every page pressed again: US 82 of 82 (`145814Z`), Wehrmacht 40 of 40 (`140612Z`), Panzer Elite 19 of 19 (`142509Z`).
14. **`--part serves`** on the final files: US 27 of 27 (`110208Z`), Wehrmacht 7 of 7 (`111519Z`), British 9 of 9 (`114453Z`). **`trench_mine`:** 7 of 7 in each army (British `112530Z`, Wehrmacht `113348Z`, Panzer Elite `115145Z`,
    US `150312Z`). **`menu_reset`** with the houses' page: US (`115658Z`) and Panzer Elite (`120236Z`), 19 of 19 each. **`officers`** Wehrmacht 63 of 63 (`151128Z`).
15. **"BAD UI" in place of a selected structure's portrait**, for every structure copied since 2026-12-17 (seen in the captures of the glider): a building's icon names its portrait too, which the copies lacked. `structure_portraits`, written for it: US red
    (`143219Z`, nine missing), then green in all four armies (`144510Z`, `144814Z`, `145037Z`, `145432Z`), the pictures looked at.
16. **The AI:** its officer made in the Wehrmacht too with the Krieg Barracks (15 of 15, `150843Z`); points and gathering, Wehrmacht (`151513Z`), Panzer Elite (`152038Z`), British (`153751Z`; `151734Z` failed on the scene: the hurt squad
    was a machine gun section, which hides), 7 of 7 each; the forward Airborne HQ's orders 3 of 3 (`152403Z`).
17. **The British AI stopped in the first second it had a Lieutenant or a Captain** (`ai_officer_calls`, written to see whether he calls the glider, `163318Z`): "failed to call tactic demand function AITacticDemand_HighDemand", which
    Blitzkrieg's HQ glider names and only its own AI scripts define. The check of such names had left out this kind; it knows it now ([rule 12](../blitzkrieg-architecture.md#copying-from-blitzkrieg)).
18. **Then he called none** (360 s, `165646Z`): an order to a squad carries no direction, the AI's own tactic's neither, and one that asks for it is refused. The AI's player gives it by a rule (`orders.landings`,
    [ai-usage.md](../ai-usage.md)): the first glider after 7 s, no second while it stood, the next 96 s after it was gone (`182519Z`). The two air strikes of veteran officers, from the commander trees, go the same way (`orders.passes`): called once the officer holds the third rank, for 170 and 180 munitions (`ai_orders --part strikes`, British `190433Z`, Panzer Elite `190607Z`).
19. **No AI officer called a squad** (360 s with a full purse: British `182519Z`, US `184653Z`, Panzer Elite `185330Z`): Blitzkrieg's tactic for these orders names no class. With the paratroopers' classes: the US Riflemen after 118 s (`191235Z`), the Brandenburgers after 121 (`191714Z`), the Heavy Weapon Squad and the gliders (`191846Z`). The build refuses such a tactic now, and it
    found two more, the Observation Squad's supply drop and the Chaffee's repair of itself.
20. **Two checks of December's cases were stale.** The Commando glider's second call skipped the conditions (the order's last argument; `152946Z`, two gliders): asked as a player asks, a second is refused at five places while one stands (25 of 25, `192738Z`), and lands with the last commit's file (`194343Z`). The Terror tree: the Volkssturm get up by themselves in
    2.5 s, so that the shout is measured within one, and a package is sold on its player's ground alone (`probe_shout`, `probe_package_done`): 28 of 28 (`183715Z`).
21. **On the final files:** the houses' own conversions, US (`193741Z`) and Panzer Elite (`194059Z`), 8 of 8 each; the portraits, US (`192450Z`) and Panzer Elite (`193300Z`); the British officers' orders 10 of 10 (`193542Z`).
22. **Watched, three AIs with full purses for twelve minutes** (`ai_usage --part brief`): the British beside the tester against two Wehrmacht (`195855Z`) called their HQ glider twice and played without an error until their trucks were lost; the US against two Panzer Elite (`200813Z`) made the Ranger Captain, who set three retreat points
    and had smoke dropped four times, converted a house to the Airborne headquarters and used its squads, jeep and fire, and had munitions dropped by the Observation Squad; a Panzer Elite command squad set its point. No AI error in either.
