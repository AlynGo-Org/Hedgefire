# Company Commander trees, Wehrmacht: implementation plan

**Spec:** [company-commanders.md](../company-commanders.md#design-2026-12-17), part "The Wehrmacht" (written with task 1). **Skill:**
`running-a-plan`. The British run ([plan](2026-12-17-company-commanders-british.md)) is the pattern, its tools and rulings included.

**Goal:** Blitzkrieg's three Wehrmacht trees in Hedgefire, every node working, used by the AI, tested in game, shown to the owner.

## Execution protocol

Run every task to the end. One checkpoint: after task 6, the owner plays the manual scene. Everything else is a ruling, recorded below.

## What the trees bring (read 2026-12-17)

Army-wide calls: Suppression, Demolition and Assault Stormtroopers, Combat Support (a Panzer III N with an Urban Assault Squad), the Panther G Ace and
the Tiger Ace groups, the Stuka, the 150 mm Hummel and the 280 mm rocket barrages, the registered artillery around a building, Manpower
and Fuel Supplies, Conscription (by phase), Propaganda War and Sector Propaganda (four strengths, by phase), For the Fatherland!, Inspired Assault,
Blitzkrieg Assault!. Buildings of the Pioneers: the 88 mm Flak 36 and Pak 43 emplacements, the Pantherturm, the 105 mm Field Howitzer, the
bunkers' observation version. Squads: the Volkssturm the Terror nodes train (the HQ's and the conscripts').

Stock nodes that other files ask for, and Blitzkrieg's node that opens the same:

| Opens | Stock node | Blitzkrieg's |
| --- | --- | --- |
| For the Fatherland! | defense_00 | defense_02 |
| Advanced Warning (the territory's sight) | defense_10 | defense_21 |
| Fortify the Perimeter (bunkers) | defense_01 | defense_32: **also base reinforcement and smart retreat** (a bunker reinforces after it) |
| Registered Artillery | defense_11 | defense_33 |
| The 88 mm Flak 36 | defense_02 | defense_31 |
| Rocket Artillery | defense_12 | propaganda_03 (a Terror node in Blitzkrieg) |
| Infantry Assault Team | blitzkrieg_00 | blitzkrieg_01 |
| Assault Grenadiers' Assault | blitzkrieg_10 | blitzkrieg_12 |
| Urban Assault Support | blitzkrieg_01 | blitzkrieg_03 |
| Blitzkrieg Assault! | blitzkrieg_11 | blitzkrieg_10 |
| Resource Blitz | blitzkrieg_12 | blitzkrieg_21 |
| Zeal | propaganda_00 | propaganda_22 |
| Propaganda War | propaganda_01 | propaganda_32 |
| Inspired Assault | propaganda_10 | propaganda_12 |
| King Tiger, Firestorm, V1 | propaganda_02, 11, 12 | none of the name: the King Tiger is made in the Panzer Command (propaganda_30), the other two calls go |

Stock squads a building makes for anybody and Blitzkrieg's behind a node: the StuG IV, the StuH 42, the Panther, the Tiger, the Walking Stuka
half-track (each checked when its task starts).

## Tasks

- [x] **1. The trees** and the calls: `company_commanders --part axis_defense | axis_blitzkrieg | axis_propaganda`, red first.
- [x] **2. The vehicles' gates** name their nodes: `blitzkrieg_vehicles` for the Wehrmacht.
- [x] **3. What the nodes change**, per company: a case of its own, as the British one.
- [x] **4. Bunkers**: base reinforcement and smart retreat with the new node; their own cases for the bunker.
- [x] **5. The AI**: its three companies, the new orders told, `company_commanders_ai`.
- [x] **6. The rest**: the looks, icons, texts read one by one, docs, `changes.md`, the manual scene.

## Run record

1. **The trees, 2026-12-17.** `company_commanders --race axis --enemy-race allies`: every node bought in its order for its price, 30 points a tree,
   and the calls: Defensive 28 checks (`214314Z`), Terror 52 (`214831Z`, conscription and the propaganda by phase), Blitzkrieg 36 (`215408Z`). The
   case was not run red for this army (its British run showed the case red, `162107Z`). Two calls failed first and were fixed: Combat Support
   brought the Panzer III and no Urban Assault Squad, which on the stock scale cost more than the call's budget (the engine says nothing; the budget
   now grows by that share, 500 to 709), and the Stuka flew over its targets without a bomb (its bomb's reach, scaled to the 500-pound bomb's, never
   met the ground it flew over; `probe_stuka`: 24 men before, 4 after the fix). The Registered Artillery, aimed at one's own building, has no script
   command: left to the manual scene.
2. **Ruling: the Terror officer.** The stock officer takes the Terror officer's orders (binoculars, shout, experience aura) and the Defensive
   officer's Feuerleit barrage, each shown once its node is bought; Blitzkrieg's Terror officer is not copied (`name_fixes`).
3. **Ruling: what Blitzkrieg left broken stays as it is** where it does no harm (Fortify the Perimeter goes with the stock tree; the Tiger "Late"
   asks for either Terror's Tiger node or the Blitzkrieg Assault, which a Terror player never holds), and is mended where the node would
   otherwise do nothing: the Panzerfaust 100 node's misspelt squads (`name_fixes`), the binoculars' condition on an item Hedgefire left out.
4. **What the nodes change, 2026-12-17/18.** `company_commanders_wehrmacht --race axis --enemy-race axis`: Terror 26 checks (`221155Z`), Blitzkrieg
   45 (`233409Z`), Defensive 59 (`010559Z`). Found and fixed: the stock Panzer IV, StuG IV, Panther and Ostwind (and the British Staghound and SAS
   jeep, `company_commanders_british --part royal_commandos` 46 checks, `230424Z`) had no extension for taking points, so that their node did
   nothing; a node's change now reaches the copy beside the stock unit too. A guess that the engine reads only fifteen modifiers of a list was
   tested (`probe_tank_capture`: the sixteenth works) and its change undone.
5. **The AI, 2026-12-17.** `company_commanders_ai --race allies --enemy-race axis --part <company>`: all 16 nodes by the third minute in each;
   Blitzkrieg 4 squads called and 12 fires (`231956Z`), Terror the Volkssturm and fires (`232259Z`), Defensive two barrages once the tester had men
   in its sight (`232622Z`; with none, `231655Z`, it fired nothing). The HQ's Manpower Blitz and Fuel Supplies, which the stock AI never reads,
   by the orders rule's supplies: red with the rule stopped by a resource the module read too early (`231112Z`), then `ai_orders` 9 checks
   (`231458Z`): manpower 50 to 954, fuel 10 to 85.
6. **The Defensive builds, 2026-12-18.** Each of the nine is built by one Pioneer squad at a time at a free spot in supply, refused at the first
   spots before its node: all nine stand, the three guns with their crews (`010559Z`). Found on the way: the 88 mm emplacement stood empty, as
   the US 105 mm emplacement once did, because the stock 88's crew has no hold type the emplacement takes and its gun is one the Pioneers build:
   Blitzkrieg's crew and gun now serve it (`from_blitzkrieg`). Fixed spots for the builds failed from start to start (out of supply), and a
   Teller mine laid where another mine had stood is never built: the case now finds its spots in supply and uses each once.
7. **The vehicles, 2026-12-18.** `blitzkrieg_vehicles --race axis --enemy-race axis --game-option SLOC=1`: 356 checks, no failure
   (`235857Z`), with each doctrine alone refusing the vehicles its nodes open (`defense_alone`, `blitzkrieg_alone`, `terror_alone`).
8. **The looks, 2026-12-18.** `company_commanders_looks --race axis`: 13 squads and vehicles, every one with its men (`234603Z`).
9. **Ruling: a text that promises what the data does not bring is mended** (`helps`): Blitzkrieg's Tiger Ace Support says a Stormtrooper squad comes
   with the Tiger; its call brings the Tiger alone.
10. **The rest, 2026-12-18.** `game_options` with a Wehrmacht player: Company Commanders off 7 checks (`010951Z`), Infantry only 21 (`011147Z`);
    `crew_population` 19 (`012154Z`: the new crews and both new emplacements take as much population as they have men); `ai_orders` for the
    officer and the Panzerschreck squad, 12 checks each (`011602Z`, `011758Z`); `base_reinforcement_bunker` with Upgraded Bunkers 18 (`011954Z`).
    The manual scene stands (`--play company_commanders --race axis --enemy-race allies`); played with clicks, the Defensive tree's last row is
    bought for its 8 points and the Registered Artillery, called on the player's own Quarters, takes its 125 munitions and its shells fall
    around the building.

Not run (between releases, the owner's rule of 2026-12-16): the regression cases, the start-up check, LAN, the campaign.
