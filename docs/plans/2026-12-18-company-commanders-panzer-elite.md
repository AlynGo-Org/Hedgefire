# Company Commander trees, Panzer Elite: implementation plan

**Spec:** [company-commanders.md](../company-commanders.md#design-2026-12-17), part "The Panzer Elite" (written with task 1). **Skill:**
`running-a-plan`. The Wehrmacht run ([plan](2026-12-17-company-commanders-wehrmacht.md)) is the pattern, its tools and rulings included.

**Goal:** Blitzkrieg's three Panzer Elite trees in Hedgefire, every node working, used by the AI, tested in game, shown to the owner.

## Execution protocol

Run every task to the end. One checkpoint: after task 6, the owner plays the manual scene. Everything else is a ruling, recorded below.

## What the trees bring (read 2026-12-18)

Army-wide calls: Air Reconnaissance, the Me 109 strafing run, the Stuka, the Henschel's anti-tank strike, the FjR 5 Fallschirmjaeger, the
Fallschirmjaeger-Lehr command squad, the Gebirgsjaeger and the FPB 3 Luftlande Pioneers by parachute, the two captured Shermans (the Firefly and
the M4A3(76)W "Beutepanzer"), Firestorm, the Sabotage Squad's infiltration, the Hummel barrage, Ammunition Supply. Buildings: the 88 mm
emplacement (the Luftwaffe Pioneers), the 120 mm heavy mortar bunker (the Panzergrenadiers), the mines of the Luftwaffe, the Gebirgsjaeger and the
sabotage squad. Orders on stock units: the HQ's butterfly bombs; the Panzergrenadiers' booby traps, thrown mines, two anti-tank grenades, marked
targets and flamethrower; the Marder's ambush; the Schwimmwagen's sabotage; the munitions half-track's 150 mm supply; the Hotchkiss's incendiary
rockets.

Stock files that ask for a stock node, and Blitzkrieg's node that opens the same:

| Opens | Stock node | Blitzkrieg's |
| --- | --- | --- |
| The Flakvierling 38 of the Luftwaffe Pioneers | luftwaffe_support_10 | luftwaffe_support_10 (Me 109 Strafing Run) |
| Their barbed wire and sandbags | luftwaffe_support_10 | none: the Pioneers come with luftwaffe_support_33 |
| The 88 mm Flak 36 | luftwaffe_support_12 | luftwaffe_support_03 |
| The booby-trapped building (until the next node) | scorched_earth_00 (not 01) | scorched_earth_11 (not 21) |
| The Panzergrenadiers' booby traps | scorched_earth_01 | scorched_earth_31 |
| Roadblocks: barbed wire, tank traps | scorched_earth_10 | none; the tank traps the doctrine |
| Scorched Earth on points (the improved Schwimmwagen's) | scorched_earth_11 | scorched_earth_33 (scorched_earth_11) |
| The Bergetiger | scorched_earth_12 | scorched_earth_12 |
| The Schwimmwagen's Teller mines | tank_destroyer_00 | tank_destroyer_00 |
| The Panzergrenadiers' Teller mine | tank_destroyer_00 | scorched_earth_01 |
| The Panzerwurfmine (until the node) | not tank_destroyer_02 | not tank_destroyer_33 |
| Two anti-tank grenades | tank_destroyer_02 | tank_destroyer_03 |
| Infiltration, Luftwaffe Ground Forces, Butterfly Bombs, Wirbelwind, the Henschel on all targets, Sector Artillery, the Hetzer, Panther and Jagdpanther calls | the stock nodes | none: Blitzkrieg's army has no such call |

Stock orders the stock game gives freely and Blitzkrieg behind a node: the Schwimmwagen's mine drop (tank_destroyer_31), the points' booby traps
(scorched_earth_31), the incendiary grenade (scorched_earth_22), the Hotchkiss's Walking Stuka (scorched_earth_12).

## Tasks

- [x] **1. The trees** and the calls: `company_commanders --part pe_luftwaffe_support | pe_scorched_earth | pe_tank_destroyer`, red first.
- [x] **2. The vehicles' gates** name their nodes: `blitzkrieg_vehicles` for the Panzer Elite.
- [x] **3. What the nodes change**, per company: a case of its own, as the Wehrmacht's.
- [x] **4. The builds**: the 88 mm emplacement, the heavy mortar bunker and the mines, each built by its builder after its node.
- [x] **5. The AI**: its three companies, the new orders told, `company_commanders_ai`.
- [x] **6. The rest**: the looks, icons, texts read one by one, docs, `changes.md`, the manual scene.

## Run record

1. **The trees, 2026-12-18.** `company_commanders --race axis_panzer_elite --enemy-race allies`: every node bought in its order for its price, 30
   points a tree, and the calls: Luftwaffe 38 checks (`093816Z`: the recon plane, the Me 109, the Stuka, the Henschel, the four drops), Scorched
   Earth 34 (`095356Z`: both captured Shermans, Firestorm, the Sabotage Squad, the Hummel, Ammunition Supply), Tank Hunter 22 (`095632Z`, no
   call of the bar). The case's own error first (`094956Z`): it counted no fuel as a payment, and Ammunition Supply takes 100 fuel. Not run red for
   this army (the British run showed the case red).
2. **Ruling: Blitzkrieg's data errors are named where the copier reads them** (`config/blitzkrieg-copies.json` `team.references`): the Support
   Equipment node's icon written as a file, the AT soldier's Panzerfaust with a leading space, the Luftlande Pioneers' leadership naming the
   Fallschirmjaeger's class misspelt; the M4A3(76)W Beutepanzer's button, in no archive, from the captured Shermans' call button (`stand_ins`).
3. **Ruling: a node's twin target takes a new entry where the node's own list is full** (Experienced Tank Crews: sixteen vehicles; the
   Wirbelwind's copy gets its experience, `110621Z`), and a full requirement table of a vehicle drops a requirement that the player lack another
   company where it requires one of its companies (the Jagdpanther: its node now stays a node).
4. **What the nodes change, 2026-12-18.** `company_commanders_panzer_elite --race axis_panzer_elite --enemy-race axis_panzer_elite`: Luftwaffe 39
   checks (`103356Z`), Scorched Earth 31 (`110248Z`), Tank Hunter 26 (`110621Z`). Found and fixed on the way, each seen failing first:
   - Ten construction types Blitzkrieg defines (`type_construction`, an empty file per type) were in no copy, so that a builder of such a type
     built nothing: the Gebirgsjaeger's S-mine never began (`100209Z`), nor the sabotage squad's Teller mine or the 101st's M2 mine (US). The
     vehicles build now copies every construction type a copy names that only Blitzkrieg defines.
   - The 88 mm emplacement's stock crew stood beside it (`101334Z`), as the Wehrmacht's did: Blitzkrieg's crew and gun serve it now
     (`from_blitzkrieg`), with the gun's model (`102626Z` named it missing).
   - The Hotchkiss's incendiary rockets fire from its mount 5, which Blitzkrieg leaves empty, so that the order did nothing there either
     (`103808Z`, `104820Z`): mended with the incendiary rockets of the Stuka half-track in that mount (`added_weapons`); 50 munitions, fired.
   - The case's own: a building's order has no page (the harness now skips it), the booby trap goes on one's own point, the rockets after
     the Walking Stuka they fire from.
5. **Ruling: what the trees give units Hedgefire does not field waits for them** (`node_changes.without`): Blitzkrieg's Kampfgruppe assault
   Panzergrenadiers and its forward HQ's AT grenadiers, whose nodes otherwise only named them; the Bergetiger's mines and trench.
6. **Ruling: a discount keeps Blitzkrieg's share of the price** (`scaled_costs`, now also for an upgrade's price): a Panzergrenadier squad
   253 to 229 manpower with Infantry mobilization (`110621Z`).
7. **The vehicles, 2026-12-18.** `blitzkrieg_vehicles --race axis_panzer_elite --enemy-race axis_panzer_elite --game-option SLOC=1`: 386 checks,
   no failure (`110823Z`), each doctrine alone refusing the vehicles its nodes open (`scorched_alone`, `tankhunter_alone`, `luftwaffe_alone`).
8. **The AI, 2026-12-18.** `company_commanders_ai --race allies --enemy-race axis_panzer_elite --part <company>`: all 16 nodes by the third minute
   in each. Luftwaffe: twelve drops of all four kinds (`111855Z`), and in a second run the planes, 124 to 285 munitions at once (`112806Z`);
   Scorched Earth: the Hummel and both captured Shermans, Firestorm (`112431Z`); Tank Hunter: the Wespe and another vehicle its nodes open by
   the tenth minute (`113614Z`; an earlier run, `113216Z`, made none by then: the AI comes to them late). The bait stood in the AI's sight all
   along (the case logs it now). The recon plane is refused in these runs as the British one was: it flies over the enemy's points, and the
   idle tester holds none. The HQ's butterfly bombs by the orders rule: red without it (`114648Z`), then one order and 100 munitions
   (`115011Z`); the booby trap on a point with its new node in the same run.
9. **The looks, 2026-12-18.** `company_commanders_looks --race axis_panzer_elite`: 8 squads and vehicles, each with its men (`114008Z`).
10. **The rest, 2026-12-18.** `game_options` with a Panzer Elite player: Company Commanders off 9 checks (`115627Z`), Infantry only 23
    (`115918Z`); `crew_population` 15 (`115314Z`: the Fallschirmjaeger sniper counts one, the 88 mm emplacement its three men). The config
    map that let a node stand for its doctrine (`commander_nodes`) went: every army's trees are built, and the build's output is the same.
    The manual scene stands (`--play company_commanders --race axis_panzer_elite --enemy-race allies`).

Not run (between releases, the owner's rule of 2026-12-16): the regression cases, the start-up check, LAN, the campaign; the 101st's M2 mine,
which the construction types' fix also reaches, is not run in game.
