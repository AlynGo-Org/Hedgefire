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

- [ ] **1. The framework.** `config/company-commanders.json`, `scripts/build-company-commanders.js` (`--write`,
  `--check`, report `reports/company-commanders-verification.json`), a string range in
  `scripts/lib/localization.js`. The trees and nodes copied; the US race file; `tuning` with the points' prices. Case
  `company_commanders` (stage A): the tester's race has the trees, each of the 48 nodes is bought in its order for its
  price, a node before its parent is refused; red first.
- [ ] **2. The vehicles' gates** name their nodes for the US (`build-blitzkrieg-vehicles.js`): `blitzkrieg_vehicles` US
  with the nodes of each phase instead of the doctrine.
- [ ] **3. The Armor Company**: Combat Engineers in the Barracks, the Pershing Ace and the Super Pershing, the node actions
  on Hedgefire's squads and entities (stage B of the case).
- [ ] **4. The Airborne Company**: the drops, the observation squad's calls, the planes (stage C).
- [ ] **5. The Infantry Company**: the CQB squad, the Ranger truck, the barrages, the emplacements and the riflemen's
  defences (stage D).
- [ ] **6. The rest**: the AI's strategy and tactics, the lobby's two options, `experience_at_limit` at 30, icons looked at
  in game, docs, `changes.md`, the manual scene `company_commanders`.

## Run record

