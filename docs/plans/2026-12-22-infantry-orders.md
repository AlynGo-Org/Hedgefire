# Blitzkrieg's orders and packages on the infantry (group 2): implementation plan

**Spec:** [blitzkrieg-remaining.md](../blitzkrieg-remaining.md#2-abilities-and-packages-of-the-infantry), the owner's decisions of 2026-12-22.
**Skill:** `running-a-plan`. The pattern is the stock tanks' ([2026-12-18-stock-tank-orders.md](2026-12-18-stock-tank-orders.md)).

**Goal:** every stock infantry squad Hedgefire fields carries the orders, packages and always-on mechanics Blitzkrieg's version of it has, on a
command card where each has a cell of its own, working in game, used by the AI, shown to the owner.

## Execution protocol

Run every task to the end. One checkpoint: after task 6, the owner plays the manual scene with the four armies. Then group 3 (the new squads) gets
a plan of its own. Everything else is a ruling, recorded in the configs' `rulings` or below.

## Design

- **Additions** in `config/stock-infantry-orders.json`, joined to the commander trees' by `scripts/lib/company-commanders.js`, as the tanks'.
- **The card.** Blitzkrieg's infantry has more orders than twelve cells: its cards have a second page behind a "Special Abilities" button, and the
  build menu one cell further (6, not 5). Hedgefire takes both: `scripts/build-command-card.py` (the stock `game/taskbar.lua` with Blitzkrieg's
  two changes) and `config/command-cards.json` with `scripts/lib/command-cards.js` (cell and page per order, variants for one unit alone).
- **What stays:** a stock order Blitzkrieg only replaced by its own version keeps its price and its research and takes the version's cell.
- **What goes to group 4:** officers' auras and squads, retreat points, forward headquarters and the HQ glider.

## Tasks

- [x] **1. The card**: the build menu's cell, the second page, the Drop buttons beside them; captures of every card (`ui_infantry_cards`).
- [x] **2. The US infantry**, `infantry_orders --part allies`, red first.
- [x] **3. The British**, `--part allies_commonwealth`.
- [x] **4. The Wehrmacht**, `--part axis`.
- [x] **5. The Panzer Elite**, `--part axis_panzer_elite`.
- [x] **6. The AI and the rest**: the new orders told and seen used, docs, `changes.md`, the manual scene.

## Run record

1. Before (captures `091424Z` US, `091742Z` Wehrmacht, `091959Z` British, `092156Z` Panzer Elite): on the squads copied from Blitzkrieg Hold
   Position covered the build menu, so that the Combat Engineers could build nothing and the Royal Engineer Sappers lacked their first menu; the
   copied Wehrmacht squads' Sprint was grey, tied to the stock order that waits for six Panzer Elite researches.
2. The Assault Grenadiers' packages were dropped (`104413Z`: never sold, each man has an MP44), orders of the soldier moved back from the squad's
   list to the soldier (their conditions were not asked there), and the first green runs came: US 62 (`113213Z`), Wehrmacht 63 (`112911Z`),
   British 33 (`112507Z`), Panzer Elite 22 (`112719Z`).
3. Camouflage: the snipers' own came at once; US riflemen in a house, the machine guns' ambush (`115358Z`) and the Tank Busters' (`115610Z`)
   hid nobody, for the stock soldiers lack `camouflage_ext`, the Tank Busters `upgrade_ext` too. Green: US 9 (`131712Z`),
   Wehrmacht 6 (`123247Z`), Panzer Elite 3 (`132539Z`).
4. A squad in Hold Position did not retreat (`121435Z`): Blitzkrieg's squads end the order in `squad_retreat_ext`. New kind `stopped_orders`.
5. The types and timers: Sturmangriff did nothing for Grenadiers (0.31 against 0.31, `121719Z`), the speed order nothing for Panzer Grenadiers,
   the Hummel paid 100 munitions, the 300 mm Nebelwerfer fired two barrages at once (`130504Z`). With the type `infantry` in their place the two
   auras worked (`124925Z`), with fewer types they did not: the engine reads the names from files (WW2Mod.dll 0x10250590). After copying the 12
   types and 14 timers: Panzer Elite 6 (`131043Z`), Wehrmacht 3 (`131300Z`: 0.08 against 0.31).
6. Again with the retreat: US 66 (`133625Z`), Wehrmacht 67 (`134523Z`; `133944Z` ended when the wounded sniper of the case was shot), British 37 (`133234Z`),
   Panzer Elite 26 (`132904Z`).
7. The last commit's files put into the game, one squad per army: all four fail (`141803Z` US Riflemen, `141917Z` Tommies, `142057Z`
   Volksgrenadiers, `142220Z` Tank Busters).
8. The cards after it all: British `135218Z`, Wehrmacht `135859Z`, Panzer Elite `140624Z`: no two orders in one cell, Hold Position beside the
   build menu. The British HQ truck lost its build menu to weapon production's layout long ago, so that the menu's new cell does not touch it.
9. The AI: the first two games (`142748Z`, `144101Z`) were played without a win condition, so that Hedgefire's rule never ran; with one (`145108Z`,
   `150338Z`) 19 of the new orders and nine packages came. The pinning bursts and the StG44's shot never did (`ai_infantry_orders`, `151742Z`): their
   tactic had no filter for a target. With one: Wehrmacht `152550Z`, US `152831Z`, British `153048Z`, Panzer Elite `153251Z`, all green.
10. The owner played the scene with the four armies on 2026-12-22 and accepted it; group 3 follows.
