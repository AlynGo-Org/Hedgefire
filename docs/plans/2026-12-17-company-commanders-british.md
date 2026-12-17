# Company Commander trees, British: implementation plan

**Spec:** [company-commanders.md](../company-commanders.md#design-2026-12-17), part "The British". **Skill:** `running-a-plan`.

**Goal:** Blitzkrieg's three British trees in Hedgefire, every node working, used by the AI, tested in game, shown to the owner.

## Execution protocol

Run every task to the end. One checkpoint: after task 7, the owner plays the manual scene.
Everything else is a ruling, recorded below.

## Global constraints

- Self-contained copies; no name that only Blitzkrieg's files answer (`scripts/check-blitzkrieg-references.js`).
- A case is seen failing on the build before its change. Between releases only the change's own cases run.
- Never write the workspace or deploy while a game runs.
- The AI's use of each new squad, call and order is part of the task that brings it ([ai-usage.md](../ai-usage.md)).

## What the trees bring (read 2026-12-17)

Army-wide calls: the Commando, Royal Engineer and HQ gliders, the SAS and Artillery Spotter paradrops, two Canadian M4A3(76)W, the
Crocodile Ace, the Priest, the recon Typhoon and its three attacks (fragmentation bombs, armour-piercing rockets, incendiary bombs),
the heavy 4.5-inch barrage, Conceal Deployment. Squads of the Field Support Truck: Commandos, Royal Engineer Sappers, Canadian Infantry,
one per company, in one cell. Orders: the Commandos' sprint, Gammon bombs, ambush and booby traps, the SAS's sabotage, the
25-pounder's and the Priest's airburst salvo.

Stock nodes that other files ask for, and Blitzkrieg's node that opens the same:

| Opens | Stock node | Blitzkrieg's |
| --- | --- | --- |
| Officers' artillery calls, the command tank's smoke | artillery_00 | artillery_30 |
| Creeping Barrage of the 25-pounder | artillery_01 | artillery_13 |
| Supercharge of the 25-pounder, the Priest and the mortars | artillery_10 | artillery_11 |
| Overwatch | artillery_11 | artillery_03 |
| Counter Battery | artillery_12 | artillery_13 |
| Radio detectors | commandos_10 | commandos_10 |
| Hull Down | engineers_01 | engineers_02 |
| Improved Command Vehicles (four trucks, two abilities) | engineers_02 | engineers_03 |

Stock squads a truck makes for anybody and Blitzkrieg's behind a node: the Firefly (engineers_20, artillery_10), the 4.2-inch mortar team
(artillery_01; Hedgefire's copy, after both unlock steps until now).

## Tasks

- [x] **1. The trees.** `config/company-commanders.json` `allies_commonwealth`; `company_commanders --part royal_commando | royal_engineer |
  royal_canadian_artillery`: every node bought in its order for its price; red first.
- [x] **2. The vehicles' gates** name their nodes: `blitzkrieg_vehicles` for the British.
- [x] **3. Royal Engineers**: the sappers and their glider, the two M4A3(76)W, the Crocodile Ace, the Churchills' training, the emplacements' price,
  time and health, the trucks.
- [x] **4. Royal Commandos**: the glider and what it deploys at each level, the HQ glider, the SAS, the Typhoons, the orders.
- [x] **5. Royal Canadian Artillery**: the spotter, the barrages, airburst, Conceal Deployment, the Canadian Infantry, the 4.2-inch team.
- [x] **6. The AI**: its three companies in `ai/hedgefire_company_commanders.ai`, the new orders told (`build-ai-usage.js --check`),
  `company_commanders_ai` with a British AI.
- [x] **7. The rest**: the lobby's two options, the looks of every new squad, icons, docs, `changes.md`, the manual scene.

## Run record

1. **The trees, 2026-12-17.** `company_commanders`, red first (`20261217T162107Z`, all 16 nodes missing): every node bought in its order for its
   price, 30 points a tree, and every army-wide call made: Commandos 36 checks (`165922Z`), Engineers 28 (`170218Z`), Artillery 34
   (`170420Z`), no failure. A glider called by a script is not paid for, the stock one neither (`probe_glider_cost`); one called with a click is (record 9).
2. **The vehicles, 2026-12-17.** `blitzkrieg_vehicles` for the British (`171027Z`, 258 checks): each gated tank refused with the company alone and
   made with its node, the Firefly too. One failure, a defect of 2026-12-10 the case was widened to show: a limit on how many a player owns
   ("one AVRE") named the stock twin of a copied vehicle, so that it never held for seven copies (the AVRE 1, the Staghound 4, the Tiger and the Tiger
   ace, the Ostwind, the StuH and the Wirbelwind 2). The limits now name the copy; `--part at_the_limit`: the second AVRE is refused (`172207Z`).
3. **Ruling: the soldiers' scale.** Every soldier the trees bring takes the stock scale against his reference, also one a truck's squad brought first.
   The Commando sniper and the US airborne sniper take one of the population, as the snipers of 2026-11 do.
4. **Ruling: the airburst.** The 25-pounder fires Blitzkrieg's airburst shell from its free mount 5; the Priest's six mounts are taken, and its order
   fires the stock airburst shell of its Overwatch (mount 3).
5. **What the nodes change, 2026-12-17.** `company_commanders_british`: Engineers 22 checks (`201002Z`: a Bofors emplacement 278 to 228 manpower, a
   machine gun nest 450 to 563 health, a Churchill 700 to 800, the Sappers' flamethrower), Artillery 38 (`201147Z`), Commandos 41 (`192611Z`: what
   the glider makes at each level, the three states of its switches), no failure. It found the airburst refused for want of its weapon, the Captain's
   two Victor Targets on one timer, and the Spotter's marking on the stock Victor Target's button.
6. **The creeping barrage** is checked by its button (it shows with its node): no script call carries it out, the stock gun's neither.
7. **The AI, 2026-12-17.** `company_commanders_ai`: all 16 nodes by the third minute; Commandos (`--part royal_commandos`) two Commando gliders, the
   Tetrarch's, the SAS and all three Typhoon attacks; Engineers the Sappers' glider; Artillery the Spotter and the heavy barrage. Before the
   demand for calls it bought the tree and called nothing (`175618Z`).
8. **The looks, 2026-12-17.** `company_commanders_looks` (`175255Z`): the 17 new squads and vehicles looked at close up with their panels; no model
   or picture missing. The Crocodile Ace took the Crocodile's icon (Blitzkrieg shows the Mk IV's) and a description of its own (Blitzkrieg's says "a
   veteran Jagdpanther Ace").
9. **The manual scene, 2026-12-17.** `--play company_commanders --race allies_commonwealth` stands: trucks, officers, emplacements, 30 points.
   Played with clicks: the Commandos' tree opens whole, its first glider node takes 2 points, the Commando glider shows its landing strip,
   takes its price from the manpower (about 9,300 to 8,788), lands, and six Commandos step out (population 34 to 40).
10. **The lobby's two options and the crews, 2026-12-17.** `game_options` with a British player: Company Commanders off (7 checks) and Infantry
   only (23) hold for the new trees. `crew_population`: the Commando machine gun and mortar crews take as much population as they have men (21
   checks, the US 21).
11. **The AI's orders on the new build, 2026-12-17.** `ai_orders` for the British: 150 checks (`202212Z`), then the Churchills with the hull down's new
   node (`202836Z`) and the AVRE with the page (`203636Z`, 10 checks, no failure). One ruling: a squad that stands in a look-out of its own accord (the
   Captain) turns its page only when it moves on.

Not run (between releases, the owner's rule of 2026-12-16): the regression cases, the start-up check, LAN, the campaign.
