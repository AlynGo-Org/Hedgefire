# Blitzkrieg's orders on the stock tanks (group 1): implementation plan

**Spec:** [blitzkrieg-remaining.md](../blitzkrieg-remaining.md#1-abilities-and-ammunition-of-the-stock-tanks), the owner's decision of
2026-12-18 (orders, rounds and upgrades onto the stock tanks, their own numbers kept; Blitzkrieg's always-on tank mechanics with them).
**Skill:** `running-a-plan`. The commander trees' runs ([Panzer Elite](2026-12-18-company-commanders-panzer-elite.md)) are the pattern: the same
`added_orders`, `added_upgrades` and `added_weapons` machinery (`scripts/lib/company-commanders.js`), the same rulings where they apply.

**Goal:** every stock tank Hedgefire fields carries the orders, rounds, upgrades and always-on mechanics Blitzkrieg's version of it has, each
working in game, used by the AI, shown to the owner.

## Execution protocol

Run every task to the end. One checkpoint: after task 6, the owner plays the manual scene. Everything else is a ruling, recorded below.

## The tanks (read 2026-12-18, `tanks.js` of the session's scratch: Blitzkrieg's version against Hedgefire's)

| Army | Stock tanks fielded | Blitzkrieg adds |
| --- | --- | --- |
| US | Sherman, M10, Pershing (both), M18 Hellcat, M8 Greyhound | AP/HE round items and orders, HVAP/APCR shots, MG suppression, field repairs, direct fire, smoke; the M10's bulldozer and ambush; the Pershing's rapid shots; the Tank Commander's howitzer strike |
| British | Firefly, Stuart, Cromwell, Churchill (and AVRE, Crocodile), Tetrarch | APDS/HE rounds, hull down, direct fire; the Firefly's long-range shot and track links; the Cromwell's counter-fire; the AVRE's mine plough and placements |
| Wehrmacht | Panther, Tiger, Panzer IV, StuG IV, Ostwind | PzGr.40/HE rounds and orders, smoke, rapid shots, armour skirts; the Tiger's long-range shot, tank shock and smoke; the StuG's ambush and firing position; the Ostwind's AA position and rounds |
| Panzer Elite | Hetzer, Marder III, Wirbelwind, Hummel | HEAT, PzGr.40 and HE shots, MG suppression; the Wirbelwind's AA position and rounds; the Hummel's FES rounds |

Always-on, on every tank: `tankmoving_penalties`, `vehicle_cover_ability_infantry`, and the auras (`periscope_bonus`, `pe_tank_aura`).

## Tasks

- [x] **1. The mechanism**: a config of the additions per stock file (`config/stock-tank-orders.json`), read by the commander trees' library
  beside its own, so that the vehicles build writes them and every layer check knows them; the weapons the orders fire from Blitzkrieg's
  mounts (`added_weapons`) and the items' weapons.
- [x] **2. The US tanks**, a case `stock_tank_orders --part allies`: each order refused before what it waits for where it waits for something,
  done after, red first.
- [x] **3. The British tanks**, `--part allies_commonwealth`.
- [x] **4. The Wehrmacht's**, `--part axis`.
- [x] **5. The Panzer Elite's**, `--part axis_panzer_elite`.
- [x] **6. The AI and the rest**: the new orders told (`config/ai-usage.json`), the AI's use seen in game, docs, `changes.md`, the manual scene.

## Run record

All runs of `stock_tank_orders` (`reports/runtime/20261218T*-stock_tank_orders`), 2026-12-18.

1. US, while building: 14, 6, 2, 2 failures (`153338Z` to `160100Z`): the round upgrades could not be bought (no building gave the
   ammunition support: the buildings' aura added), the APHE round needs the Tank Depot (`needs`), the Hellcat's high explosive round is
   not sold by the stock squad (ruling), APHE and HVAP exclude each other (a second M10); green 55 (`160400Z`).
2. British: 31 checks, no failure, but a missing icon (the Firefly's track-link armour, `163003Z`): Blitzkrieg's art added with
   the Hellcat's and Hetzer's hit actions and two ability icons (`check-blitzkrieg-references` 6 to 0).
3. Wehrmacht: 9 failures (`163449Z`): the Panther's skirts are the copy's (case), the Tiger's and Panzer IV's PzGr. 40 rounds were
   refused while the tank was still on its last order (the case stops the tank and asks again when nothing was paid, as a player
   clicks again), the Tiger's passive Reinforce Infantry has no effect of its own (the case checks reinforcing beside it instead).
4. The unit types and the Tiger's extension (rulings in the config): red `164504Z` (infantry beside the Tiger not reinforced), green
   59 (`165658Z`). Panzer Elite red `164738Z` (the Hetzer's hollow charge round not sold, its PzGr. 40 shot without the round),
   Hetzer green `165934Z`.
5. The Hummel beside the Scorched Earth's munitions half-track paid 100, not 85 (`165934Z`, and `170417Z` with the half-track's
   squad, its 150 mm resupply running): suspected, not settled, [blitzkrieg-remaining.md](../blitzkrieg-remaining.md#as-built-2026-12-18);
   the check left the case.
6. Red, the group's config emptied (`stock-tank-orders.json` armies, and the weapon references and AI classifications of the last
   commit): every part fails at once, the always-on orders missing and the orders and upgrades not there (`172141Z`, `172329Z`,
   `172459Z`, `172638Z`).
7. Green, restored and rebuilt: US 55 (`173543Z`), British 31 (`173806Z`), Wehrmacht 59 (`174001Z`), Panzer Elite 32
   (`174231Z`); every build's `--check`, the references (0), the AI content lists.
8. The AI, two watched games (`ai_usage --part rich`, `174431Z` British and Wehrmacht, `175015Z` US and Panzer Elite): 17 of the
   new orders used ([as built](../blitzkrieg-remaining.md#as-built-2026-12-18)); the AI content lists of the case refreshed.
9. The manual scene (`--play stock_tank_orders`), Wehrmacht: ready without error, the tanks beside the support building, looked at
   and closed.
10. The checkpoint: the owner played the scene with all four armies (2026-12-19) and accepted it (2026-12-22).
