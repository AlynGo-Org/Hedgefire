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

- [ ] **1. The trees** and the calls: `company_commanders --part axis_defense | axis_blitzkrieg | axis_propaganda`, red first.
- [ ] **2. The vehicles' gates** name their nodes: `blitzkrieg_vehicles` for the Wehrmacht.
- [ ] **3. What the nodes change**, per company: a case of its own, as the British one.
- [ ] **4. Bunkers**: base reinforcement and smart retreat with the new node; their own cases for the bunker.
- [ ] **5. The AI**: its three companies, the new orders told, `company_commanders_ai`.
- [ ] **6. The rest**: the looks, icons, texts read one by one, docs, `changes.md`, the manual scene.

## Run record
