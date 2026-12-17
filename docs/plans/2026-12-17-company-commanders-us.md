# Company Commander trees, US: implementation plan

**Spec:** [company-commanders.md](../company-commanders.md#design-2026-12-17). **Skill:** `running-a-plan`.

**Goal:** Blitzkrieg's three US trees in Hedgefire, every node working, tested in game, shown to the owner.

## Execution protocol

Run every task to the end. One checkpoint: after task 6, the owner plays the manual scene.
Everything else is a ruling, recorded below.

## Global constraints

- Self-contained copies; no name that only Blitzkrieg's files answer (`scripts/check-blitzkrieg-references.js`).
- A case is seen failing on the build before its change. Between releases only the change's own cases run.
- Never write the workspace or deploy while a game runs.

## Tasks

- [x] **1. The framework.** `config/company-commanders.json`, `scripts/lib/company-commanders.js`, the copies in
  `scripts/build-blitzkrieg-vehicles.js` (ruling 1). The trees and nodes copied; the US race file; `tuning` with the points' prices. Case
  `company_commanders` (stage A): the tester's race has the trees, each of the 48 nodes is bought in its order for its
  price, a node before its parent is refused; red first.
- [x] **2. The vehicles' gates** name their nodes for the US (`build-blitzkrieg-vehicles.js`): `blitzkrieg_vehicles` US
  with the nodes of each phase instead of the doctrine.
- [x] **3. The Armor Company**: Combat Engineers in the Barracks, the Pershing Ace and the Super Pershing, the node actions
  on Hedgefire's squads and entities (stage B of the case).
- [x] **4. The Airborne Company**: the drops, the observation squad's calls, the planes (stage C).
- [x] **5. The Infantry Company**: the CQB squad, the Ranger truck, the barrages, the emplacements and the riflemen's
  defences (stage D).
- [ ] **6. The rest**: the AI's strategy and tactics, the lobby's two options, `experience_at_limit` at 30, icons looked at
  in game, docs, `changes.md`, the manual scene `company_commanders`.

## Run record

1. **Ruling: one build.** The trees are copied by `scripts/build-blitzkrieg-vehicles.js`, not by a build of their own: the
   nodes name the vehicles and the vehicles' gates name the nodes, and one walk of the copier settles both. The trees'
   own part (what is copied, the race blueprint, the points' prices, the stock gates) is `scripts/lib/company-commanders.js`.
2. **The trees, 2026-12-17.** `company_commanders --part allied_infantry | allied_airborne | allied_armor`: every node bought
   in its order for its price, a node refused before its parent, 30 points in all. The game gives a player 30 points
   once, spent or not, so that each tree needs a run of its own (`--part`, new in the runner). The tree screen looked at in
   the game: 16 places, the arrows and prices, with no change to the screen files.
3. **The calls, 2026-12-17.** All 15 army-wide abilities called as a player calls them and paid: the squads come, the fire
   hurts, the recon plane shows the ground. Two findings: the 250 lb bomb on the stock bomb's range reached nothing (its
   plane throws it from 75 m; it keeps Blitzkrieg's ranges), and the Observation Squad is refused a drop in the player's own
   base, as in Blitzkrieg. Runs: Infantry 30 checks, Airborne 38, Armor 26, no failure.
4. **Ruling: the M10 and the Crocodile** wait for a node now, as in Blitzkrieg; the stock Tank Depot made them for anybody
   (config `node_squads`).
5. **The vehicles, 2026-12-17.** `blitzkrieg_vehicles` US with the nodes of each phase: 231 checks, no failure; 28 vehicles
   made, the six gated ones refused with the doctrine alone.
6. **The AI, 2026-12-17.** `company_commanders_ai`, an AI given 30 points and left to play ten minutes: it took the Airborne
   Company within the first minute, bought all 16 nodes by the third, called in 7 squads and spent munitions on its abilities
   13 times. Blitzkrieg's strategy file was not needed: the stock one already walks whatever the tree holds; only the
   abilities' use per company had to be told (`ai/hedgefire_company_commanders.ai`).
7. **What the nodes change, 2026-12-17.** A case of its own, `company_commanders_effects --part <company>`: each thing is
   refused with the company alone and done with the nodes. It found four defects the calls had not shown, each seen failing
   first: the 101st's mortar team could not be called (the stock crewman has no parachute, and the engine then drops nobody
   and takes nothing), nor its machine gun team without the Supply Yard's upgrades (the gate of the Weapon Support Center
   stands on the squad; the node now stands for both steps), and the 105 mm howitzer stood beside its empty emplacement (the
   stock squad has no hold type, the stock gun is itself something engineers build: Blitzkrieg's gun and crew are copied).
   Infantry 55 checks, Airborne 36, Armor 26, no failure.
8. **The looks, 2026-12-17.** `company_commanders_looks` captures each new squad close up. Two defects every check had passed:
   the 101st's engineers were the engine's "Missing RGM" boxes (a stock blueprint of that path shows no model in skirmish) and the CQB
   squad's icon "BAD UI". The runner now fails any case whose art log says the engine drew its default for a model or an interface
   picture ("no model or picture missing"). The new soldiers and the Tank Commanders show the weapons they pick up
   (`art.held_blueprints`).
9. **Ruling: what waits for the tanks' group.** Two nodes promise something to the stock tanks too, the ammunition of the
   M4 (Ammunition Reserves) and the commander's howitzers on the stock M4, the Pershing and the Calliope (Artillery Support).
   Blitzkrieg's own tanks have both; the stock ones get them with group 1 of
   [blitzkrieg-remaining.md](../blitzkrieg-remaining.md#1-abilities-and-ammunition-of-the-stock-tanks), next after the trees.
10. **Left as Blitzkrieg's.** The howitzer's emplacement asks for the Tank Depot too; a slit trench is refused in the base's own
   sector; the engine pays a call back when the same squad calls again within 8 s (its ability is still running).
11. **The rest of task 6, 2026-12-17.** `experience_at_limit` for the US: at 30 held points a kill still shows "+10 xp". The
   lobby's Company Commanders off locks the new trees and Infantry only their vehicle calls and emplacements (`game_options` with
   `HFCM=1` and `HFIO=1`). Looked at in the scene: the choice of a company, the tree, the engineers' two menus (the defences fill their
   twelve cells, the arrow back among them). Waiting for the checkpoint: the owner's scene, one start per company.
