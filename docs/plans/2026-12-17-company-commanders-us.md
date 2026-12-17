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
- [ ] **3. The Armor Company**: Combat Engineers in the Barracks, the Pershing Ace and the Super Pershing, the node actions
  on Hedgefire's squads and entities (stage B of the case).
- [ ] **4. The Airborne Company**: the drops, the observation squad's calls, the planes (stage C).
- [ ] **5. The Infantry Company**: the CQB squad, the Ranger truck, the barrages, the emplacements and the riflemen's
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
