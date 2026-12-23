# Blitzkrieg's defences and building research (groups 5 and 6): implementation plan

**Spec:** [blitzkrieg-remaining.md](../blitzkrieg-remaining.md#5-defensive-buildings), sections 5 and 6, with the owner's decisions of 2026-12-23.
**Skill:** `running-a-plan`. The way in is the one the commander trees' emplacements took (`entities`, 2026-12-17) and the stock tanks' orders
(`added_orders`, 2026-12-18).

**Goal:** everything Blitzkrieg's builders can build and its buildings can research, which Hedgefire lacks, works in Hedgefire beside what is there:
self-contained, on the stock scale, reachable in the build menus and panels, used by the AI.

## Execution protocol

Run every task to the end. One checkpoint: after task 7 the owner plays the manual scene with the four armies (one round for both groups). Then group 4
(officers, retreat points, forward headquarters) gets a design for approval. Everything else is a ruling, recorded below or in the config.

## Decided (owner, 2026-12-23)

1. Blitzkrieg's structures come **beside** the stock ones: nobody loses a building, stock prices and strength stay.
2. The stock guns (88, 25-pounder, 17-pounder, Bofors, 105 mm, Flakvierling) take Blitzkrieg's orders, as the stock tanks did.
3. The Panzer Elite's Infantry Support Center does not come: six of its seven researches are in Hedgefire's buildings; the seventh, Plane Refueling, goes to the HQ.
4. Groups 5 and 6 together, one round of scenes.

## What a build menu can hold (measured 2026-12-23, `ui_build_menus`)

A menu shows eleven things (cell 9 is Back); the twelfth is not there. Two defects of the commander trees came out of it: the Infantry Company's
engineers have twelve, so that the .50 cal nest, the last, cannot be built (`20261223T083608Z`); and the 101st's engineers have a second menu that is empty.
A squad's menus stand in cells 6 and 7; the Pioneers' third stands in cell 10 (`scripts/build-command-card.py`; in 3 until the run record's item 9, which is Attack Ground's on a squad with a flamethrower).

## The structures

| Army | New | Builder, condition |
| --- | --- | --- |
| US | Teller mine | Engineers, Combat Engineers: Armor Company, after the mine research |
| US | machine gun emplacement with its team, slit trench, quad .50 (open and in an emplacement) | 101st Airborne Engineers (the quad: Airborne Company), with the stock observation post, wire, sandbags, mine and Triage Center; the 82nd digs the trench |
| British | open Bofors; open 25-pounder; road blocks | Sappers: a Field Support truck; Royal Canadian Artillery and an Armor truck; Royal Engineers' node 32 |
| British | (stock) Vickers and mortar emplacements, Casualty Clearing Station; trench, mine, detector | Sappers too; the SAS and the Marines |
| Wehrmacht | slit trench, MG42 emplacement, Stock Mine 43, Triage Center | Pioneers (the Stock Mine: not the Defensive Doctrine, which has the S-mine) |
| Wehrmacht | 20 mm Flak 38, open and in an emplacement | Pioneers, Defensive Doctrine (the emplacement: phase 2) |
| Wehrmacht | emplaced Pak 38, Pak 40, Pak 43, le.IG 18 | the 251 half-track with the PzB 41 |
| Panzer Elite | slit trench, (stock) sandbags | Panzer Grenadiers |
| Panzer Elite | MG42 emplacement, Stock Mine 43, (stock) wire, sandbags, road blocks, Teller mine | Assault Pioneers |
| Panzer Elite | fortified Flakvierling, slit trench | Luftwaffe pioneers |
| Panzer Elite | slit trench, S-mine, (stock) road blocks | paratroopers, mountain troops, saboteurs |
| Panzer Elite | mines, incendiary trap, road blocks, trench | Bergetiger |

**Rulings.** What is the stock thing under another name on the stock scale does not come twice: the M1A1 and Hawkins mines (the stock mine), Blitzkrieg's
open 105 mm, 88 mm and Flakvierling (the stock guns, which take its orders), its heavy MG42 bunker (the stock bunker with its MG42). Where Blitzkrieg only
gave a builder his own copy of a thing, the stock one takes the builder's menu. Not reachable in Blitzkrieg either, so not here: the 120 mm mortar bunker of the
Pioneers (its menu's name begins with a space), the infantry's trench of the Wehrmacht (a misspelt menu), the "M2 105mm Howitzer" with a French 75 mm.
The forward Airborne HQ and the HQ glider wait for group 4.

## The menus

- US Engineers: the open howitzer moves to the headquarters menu, beside its emplacement; the Combat Engineers get a menu of their own without the Medic Station,
  which Blitzkrieg never gave them.
- British Sappers: as in Blitzkrieg a second menu holds the 17-pounder, Bofors and 25-pounder emplacements; their page button moves from cell 7 to 11, as the Pioneers' from 10 (run record, item 9).
- Wehrmacht Pioneers: a third menu holds the guns and emplacements.

## The research

| Army | Research | Where, cell |
| --- | --- | --- |
| US, Wehrmacht | Medical Supplies for the HQ Sector | see the run record |
| US | Demolitions, sticky bombs, HVSS, self repair, smoke: already sold. New: M6A3C bazookas and Weapon Mass Production (Infantry), 101st Weapon Supply (Airborne), sandbags and side sandbags, mines (Armor) | Weapons Support Center, Supply Yard |
| US | Fuel Supply, Improved Fuel Supply (Armor), Level 3 Production | Supply Yard |
| US, Wehrmacht, Panzer Elite | Repair Engineers | tank buildings |
| British | Artillery Munition Supply I and II (Royal Canadian Artillery), Littlejohn adaptors (Commandos) | command trucks |
| Wehrmacht | Demolitions; Increased Squad Size I and II (Terror); Fortify the Perimeter (Defensive) | see the run record |
| Panzer Elite | Plane Refueling | HQ |

**Ruling.** The turret .50 cal research only locks what Hedgefire's tanks sell freely; it does not come.

## Tasks

- [x] **1. The copies**: `config/defences-and-research.json`, joined to the armies' settings by `scripts/lib/company-commanders.js` (structures, references, menus,
  the stock guns' orders and weapons); the builders' menus; art, texts, names; references 0.
- [x] **2. The stock guns' orders**: each a cell of its own.
- [x] **3. The research**: panels without a moved button; prices of what a research makes cheaper on Hedgefire's scale.
- [x] **4. The case** `defences`, one part per army, red first: each structure built by its builder in game, refused without its condition, its gun or team
  fires, its orders work; `ui_build_menus`: everything in a cell.
- [x] **5. The case** `building_research`, one part per army, red first: bought, paid, and its effect.
- [x] **6. The AI**: defence lists, orders classified, research bought; watched games.
- [x] **7. The rest**: docs, `changes.md`, roadmap, the manual scene `--play defences`, commit.

## Run record

1. **Before:** `ui_build_menus` on the files as they were: the .50 cal nest missing from the Infantry Company's menu, the 101st's second menu empty
   (`20261223T083608Z`, `083830Z`).
2. **Found by the menus' captures:** a menu entry behind an empty one counts for nothing (`092707Z`); written without gaps every thing stands in its menu
   (`093424Z`, `093710Z`, `093952Z`, `094216Z`).
3. **Found by `defences`:** the emplaced le.IG 18 was built without the second phase (`095203Z`), its condition in a slot that is not read; the crash of
   `095513Z` was the case's own (a squad and its gun destroyed in one moment). Green: Wehrmacht 49 (`101045Z`), Panzer Elite 49 (`101954Z`),
   British 36 of 40 (`103019Z`; the other four are the guns' orders, green in `110711Z`).
4. **Prices:** side by side, an emplaced quad .50, Flakvierling and 105 mm howitzer cost less than the open gun; now never.
5. The first run of `building_research` found Level 3 Production taken from the stock game's own file, which nothing sells (600 munitions), instead of
   Blitzkrieg's (`111403Z`, `113228Z`).
6. **Research, cells:** the HQs of both armies and the British command truck have no free cell; where each stands is in
   [blitzkrieg-remaining.md](../blitzkrieg-remaining.md#as-built-2026-12-23-2). The turret .50 cal research stayed out.
7. **`defences`, US:** 37 of 37 (`180759Z`), the observation post out of the case, for it stands on strategic points alone.
8. **`building_research`:** every research refused to another company, bought at its price and measured. US 36 of 37 (`174248Z`) and the two parts written after it
   (`182051Z`, `182234Z`), Wehrmacht 23 (`175234Z`), British 14 (`181837Z`), Panzer Elite 8 of 9 (`175520Z`) and the air strikes (`194221Z`: the reconnaissance flight from
   50 munitions to 40; the first measure, `182931Z`, had passed falsely: the second call came before the first had recharged and took nothing). Failures of the case itself, corrected in it: the price of the stock BAR package instead of the copy the
   Riflemen buy; the second tank building's vehicle mended by the first one's engineers; the upkeep of a player without income, which stops at 0.
   Upkeep in fuel and munitions is something only Blitzkrieg's copies have (74 vehicles and guns, 1 to 13 a minute; no stock unit): Level 3 Production and the
   Artillery Munition Supply act on them alone. The owner kept it as in Blitzkrieg (2026-12-24).
9. **Found by the panels' captures** (`ui_building_research`, every army): the Pioneers' page button lay under their demolitions on the second page, so that nothing led back to the first; the
   Sappers' the same once they buy demolitions. The layout holds the demolitions in cell 10 whatever a squad's file says. Cell 3, tried first, shows no order
   (`190100Z`); both page buttons went to cell 11, the Pioneers' third menu to 10, their Drop buttons and thrown mine to the second page. `scripts/check-card-cells.js` now looks at
   every squad's card; it found the Drop buttons of four builders over their second menu and ten vehicles with two orders in one cell, corrected with them.
10. **Found by a probe of the demolitions** (`probe_demolitions`, `183548Z`): clicked as a player does, the page button went from the Pioneers' first page too once the second had been open (item 9);
   and the order's help showed a bare number, a text of Blitzkrieg's that an added extension took along. `check-blitzkrieg-references.js` now refuses such numbers and found
   the reason of a node's lock in six more stock files: Hedgefire's own texts (`config/company-commanders.json` `stock_texts`).
11. **The tools:** `manage.py check` from 4 minutes to 14 seconds and `deploy` from 4.5 minutes to 25 seconds (each file read once, contents already cleared of personal
   identifiers not searched again); captures and posted clicks in the screen's own pixels on a scaled display.
12. **The cards on the final build**, looked at: the Pioneers (`192255Z`), the Sappers (`192457Z`), the 101st's engineers (`192808Z`), the Bergetiger (`193003Z`), the Luftwaffe
   pioneers (`193203Z`), the ten vehicles (`193355Z`, `193544Z`, `193731Z`).
13. **The Pioneers' charge** (`pioneer_demolitions`, `204233Z`): a script's order plants none, neither for them nor for the stock US Engineers, so that `building_research` had measured
   nothing; clicked as a player does, one charge lies there for 50 munitions under its sign, and set off it kills the squad beside it.
14. **Every structure looked at** (`defences --part looks`: `204654Z`, `204937Z`, `205211Z`, `205455Z`). It found the Flakvierling beside its empty emplacement: the case had asked only that
   the crew comes and fires. The stock squad has no hold type, as the 88 mm's (2026-12-18); the emplacement takes Blitzkrieg's squad and gun now. The case asks that the crew stands in its
   emplacement (red `213706Z`, green `215230Z`, Panzer Elite 53 of 53), and the build refuses an emplacement that cannot hold the squad it comes with. Blitzkrieg's own, left so: the
   Stock Mine 43 and the Panzer Elite's S-mine show as a few pebbles, to their owner too.
15. **`ui_building_research`**, British: one of the two trucks did not set itself up where the case put it (`180604Z`, `181644Z`, `204444Z`; both beside captured points, `221543Z`), its panel right all
   the same; the case sets them up by their upgrades now (`224101Z`, looked at).
16. **The AI.** Two watched games (`195321Z`, `201502Z`): the medical supplies, the demolitions, the repair engineers of both German armies, the US fuel supply, Weapon Mass Production and M6A3C, Plane
   Refueling bought; of the new defences only the Flakvierling's emplacement built. Hedgefire's list asked for more than five squads of infantry where Blitzkrieg's asks for more than three:
   corrected. The rest is the stock AI's way ([ai-usage.md](../ai-usage.md#design)), so that `ai_defences` asks each thing of the list by itself: the AI chose, placed and finished all of them, the
   commander trees' too: Wehrmacht 18 (`212044Z`, with the trace, and `221116Z`), Panzer Elite 7 (`215741Z`), British 5 (`220812Z`), US 10 (`221252Z`).
   In a third watched game (`221726Z`) the Wehrmacht put up the MG42 emplacement, the British the Bofors one and a trench; the Wehrmacht bought the medical supplies, the demolitions, the repair
   engineers of both tank buildings and both sizes of the Volkssturm.
17. **Red**, the last commit's files in the game: the first research and the first new structure are not there (`building_research` `225311Z`, `defences` `225445Z`).
18. **Not run**, as agreed between releases: the other features' cases, `--boots 20`, LAN, the campaign.
19. The owner took the tests for the scenes (2026-12-24): no manual round of the four armies.
