# Held weapon models

Every weapon the four shops sell ([weapon-production.md](weapon-production.md)), and that a squad
can pick up or drop ([squad-weapons.md](squad-weapons.md)), shows in the hands of every soldier who
holds it: carried, aimed and fired, with its muzzle flash, tracers and sound.

The owner's report (2026-12-02): an Engineer holding a bought weapon took the holding pose and showed
no weapon, and one weapon's squad-panel icon showed the engine's BAD UI texture. The owner's
decision: fix the display without removing or restricting any weapon ("never erase the problem
statement to solve a problem").

## How a soldier shows a weapon (measured)

| Fact | Evidence |
| --- | --- |
| A soldier is drawn from the models its **animator blueprint** lists: `art/models/<animator>.abp` in `WW2Art.sga`, a Lua table named by the soldier's `entity_blueprint_ext.animator`. The stock soldiers list the shared motion tree (`Common/CompleteMotionTree.abp`), the shared slot-weapon list (`Common/CommonMeshes.abp`, 15 weapons), their own weapons and their mesh | the stock `.abp` files |
| A weapon shows when one of those models shows meshes on the animator variable its `weapon_bag.anim_table.visibility_name` names (for example `BAR_Visible`); its `state_name` drives the soldier's animations. A model shows meshes through its mesh selectors (`.rgo` `DATAMSD` and their conditions); the Boys rifle's selector holds on `!= off`, the others on `== on` | the stock `.rgo` objects, `scripts/relic_chunky.py` |
| Models added to a soldier's blueprint show in his hands: a US Rifleman with the Lee-Enfield, the G43, the FG42 and the flamethrower added showed all four | experiment run `20261202T174753Z` |
| **Mesh names are shared by every model of one soldier.** A copy of the MG42's carried model with the same mesh names, shown only when set up, hid the stock carried model's gun while the soldier carried it; with names of their own, the held models show while carried and set up. (The stock Vickers carried model, built from the .30 cal's, also gives its meshes names of their own, a `cw_` prefix.) | runs `20261202T174753Z`, `20261202T182955Z` |
| A heavy machine gun held by one soldier is carried and set up with the team weapon gunner's animations (`HEAVY_MACHINE_GUNS_Sync`). These move the soldier's `carried_hmg_*` bones; the carried (sync) model's meshes follow them, also set up in front of the kneeling gunner. The stock carried model hides once the gunner has set up (`_carried_hmg_show_mesh` off), because a team weapon's own entity takes its place | runs `20261202T174753Z`, `20261202T182955Z` |
| A team weapon's muzzle flash, tracers and firing sound are actions of its own model, on markers of its gun bone. The carried models have none, so a held gun fired without them. The full model's gun bone and the carried model's have the same local frames (MG42: `ax_mg42` under `hmg_gun_bone` and `carried_ax_mg42` under `carried_hmg_gun_bone` alike), so its markers fit the carried gun | the stock and Blitzkrieg `.rgm` skeletons and markers |
| A condition on a variable that no model of the soldier declares never holds: the .50 cal's muzzle flash waits for `piercing_state` off, which only the team weapon's motion tree declares. Declared, the flash shows | runs `20261202T183646Z`, `20261202T184203Z` |
| A model a weapon's variable needs that does not load (selectors naming meshes the `.rgm` lacks) leaves the weapon unusable to the animator: the soldier did not even take the pose | run `20261202T182304Z` |

## What was missing (stock Tales of Valor 2.602)

Run `20261202T153950Z` to `20261202T160400Z` (the probe below, before the fix), read with the data:

- **Rifles and flamethrowers.** `CommonMeshes.abp` lists neither the Lee-Enfield (the British
  sniper rifle and rifle grenade, `leeenfield_visible`), the G43, the FG42 nor a flamethrower, so
  only the soldiers whose own blueprint lists one showed it (the Lee-Enfield: British Commandos,
  Pipers, Sappers, Tommies; the G43: Panzer Elite Panzergrenadiers; the FG42: Fallschirmjäger and
  Luftwaffe; the flamethrowers: the Engineers and Pioneers and those British). The campaign's medic
  lists no slot weapon at all.
- **Heavy machine guns.** The M1919, .50 cal and MG42 items: their only models are the team weapons'
  carried meshes, hidden once the gunner set up, and they fired without muzzle flash, tracers or
  sound. The M1919's weapon names the MG42's variable (it would show an MG42); the .50 cal's names
  none and follows `cal30_tripod_State`, which no soldier's motion tree answers.
- **Icons.** The three heavy machine gun items name no squad-panel icon; the Boys rifle's names one
  only the campaign archive holds (BAD UI in skirmish; the fix is in
  [weapon-production.md](weapon-production.md#5-buttons-and-strings)).

## Design

The Blitzkrieg team's pattern: they extend `commonmeshes.abp` with their slot weapons and give
soldiers models in their own blueprints (their Wehrmacht lists the flamethrower and the G43).
Hedgefire overrides each soldier's blueprint instead of the shared list, so no soldier gets a model
twice (the stock DLC1 list dropped the MP40 that Pioneers list themselves).

1. **Soldier blueprints** (`scripts/build-held-weapon-models.py`). For every soldier animator of a
   squad that can pick items up (the squad weapons scope; `scripts/list-held-weapon-facts.js`), the
   build resolves the stock blueprint and every blueprint it includes, reads which variables its
   models show, and adds a model for each variable of a sold weapon it lacks (config `models`): the
   stock models of `CommonMeshes.abp` and of the stock soldiers. Both flamethrowers show on one
   variable, so a soldier gets his own side's: the Allied one for US and British soldiers, the Axis
   one for Wehrmacht and Panzer Elite soldiers. Each override is the stock file with the added models
   before its table's closing brace. 21 soldier animators, campaign ones included; outside it: two
   team weapons in campaign loadouts, and `maximillian_voss_tank`, which only the Tiger Ace archive
   holds (config `not_soldiers`, `not_mounted`).
2. **Held heavy machine guns** (config `heavy_machine_guns`). Each gun gets a held model, its own
   variable (`hf_<id>_visible`) and a Hedgefire copy of its weapon:
   - The model (`build-held-weapon-models.py`): a carried (sync) model's meshes, shown on the gun's
     variable whenever the gunner holds it, carrying and set up; the firing behaviours, actions and
     markers of the gun's team-weapon model, the markers moved onto `carried_hmg_gun_bone` (through
     any unrotated node between them); and the variables those name. Every name it adds starts with
     `hf_<id>_`, every mesh and selector name with the gun's eight-character tag, so nothing clashes
     with the stock carried models every soldier lists. The MG42 comes from the stock models; the
     M1919 and the .50 cal from Blitzkrieg's M1919A4 and M2HB models (Relic's meshes, rigged on the
     stock .30 cal's carried bones), whose tripods show once set up. Two Blitzkrieg firing sounds
     play Blitzkrieg-only samples, so the stock sound of the same gun replaces them; every texture,
     effect and sound a held model names is checked against the archives Hedgefire mounts.
   - The weapon (`scripts/build-held-weapons.js`): the stock weapon with the gun's variable, the held
     model's tracer and, for the .50 cal, the heavy machine gun state and tracking names. The gun's
     items give it and name its icon. A team weapon keeps its stock weapon, so a soldier who re-crews
     an abandoned MG42 never shows a second gun.
   - The icons (`scripts/export-weapon-icons.py`): the MG42 shows the stock MG42 silhouette; the
     M1919 and the .50 cal get one drawn from the side of their team-weapon models' gun meshes in the
     stock silhouette's colours and place.

The models and blueprints live in `Hedgefire\Data\art\models\races\...`, which the module mounts
before the stock archives (as Blitzkrieg ships its models in its common archive, not its
`BKArtHigh`). They loaded in every run here, at this machine's model detail; the low detail setting
was not tried.

## Files

- `config/held-weapon-models.json`: archives, the model per variable, the heavy machine guns, and
  the animators left out.
- `scripts/list-held-weapon-facts.js`: the sold items' weapons and variables, and the animators of
  the squads that can pick items up (read-only).
- `scripts/build-held-weapon-models.py`: the soldier blueprints and the held models;
  `reports/held-weapon-models.json`.
- `scripts/build-held-weapons.js`: the weapon copies and the heavy machine gun items;
  `reports/held-weapons-verification.json`.
- `scripts/relic_chunky.py`: reads and writes `.rgm`/`.rgo` files (every stock weapon model writes
  back byte for byte) and their variables, selectors, conditions and markers.
- Tests: `scripts/test-relic-chunky.py`, `scripts/test-build-held-weapon-models.py`; in game
  `probe_held_weapons` (every sold weapon on every soldier animator of an army, captures) and
  `held_heavy_machine_guns` (the three guns carried, set up and firing).

Build order after a change:

```powershell
node scripts/build-held-weapons.js --write
node scripts/build-weapon-production.js --write          # refreshes the item icons it reports
tools\art-venv\Scripts\python.exe scripts\export-weapon-icons.py
python scripts/build-held-weapon-models.py --write
python scripts/manage.py deploy
```

## Verification

- Headless: `build-held-weapon-models.py --check` (every sold weapon's variable shown by every
  soldier animator in scope; every texture, effect and sound of a held model in the mounted
  archives), `build-held-weapons.js --check`, `export-weapon-icons.py --check` (every sold item's
  icon can be shown), the unit tests, and `manage.py check`.
- In game, every army: `probe_held_weapons` (21 weapons on every soldier animator, captures read by
  eye) and `held_heavy_machine_guns` (each gun carried, set up, firing at its own target, moved and
  set up again). Regressions of the features that give and drop these items, and the start-up check
  (`--boots 20`), since soldier blueprints, models and items change.

## Verified (2026-12-02)

Skirmish on `2p_argentan_crossroads` at speed 8; run ids are folders under `reports/runtime/`.

- **Before the fix** (`probe_held_weapons`): `20261202T153950Z` to `20261202T160400Z`, read in
  [What was missing](#what-was-missing-stock-tales-of-valor-2602).
- **Unit tests**: `test-relic-chunky` 9, `test-build-held-weapon-models` 23 (the held MG42 from the
  stock archives, the held M1919 and .50 cal from Blitzkrieg's). With the mesh-chunk rename put back
  out of the build, `test_every_selected_mesh_exists` failed for both Blitzkrieg guns (4 failures).
- **Soldier blueprints** (`probe_held_weapons`, rifles and flamethrowers added): US
  `20261202T180342Z`, British `20261202T180857Z`, Wehrmacht `20261202T181453Z`. Every soldier showed
  the Lee-Enfield (both items), the G43, the FG42 and his side's flamethrower; the weapons the stock
  shared list already held still showed.
- **Heavy machine guns** (`held_heavy_machine_guns`), in the order the build was fixed: the MG42
  showed carried and set up, the M1919 and the .50 cal not at all and their gunners took no pose,
  and the M1919's icon was BAD UI (`20261202T182304Z`: their selectors named meshes renamed in the
  data but not in Blitzkrieg's mesh chunks; icons not exported yet); all three showed
  (`20261202T182955Z`); Blitzkrieg's tripods stood on the ground while carried, now shown once set up
  (`20261202T183305Z` US, `20261202T183433Z` Wehrmacht); a burst showed no .50 cal muzzle flash
  (`20261202T183646Z`) although each gun fired at its own target (`20261202T183917Z`, 8 checks);
  with `piercing_state` declared, the .50 cal's muzzle flash and casings showed at its barrel's end,
  as the M1919's smoke and casings and the MG42's flash and tracers did (`20261202T184203Z`).
- **Final build, every army** (`probe_held_weapons`, the soldiers turned toward the camera): US
  `20261202T184413Z`, British `20261202T184932Z`, Wehrmacht `20261202T185527Z`, Panzer Elite
  `20261202T190125Z`. Every soldier animator held and showed all 21 weapons, the three heavy machine
  guns included (set up on their tripods where the gunner had set up); the campaign's medic and Tiger
  crew too. The Panzer Elite cells that looked empty before the fix (the MP40 on the Tankbusters, the
  MP44 on the Fallschirmjäger and Panzergrenadiers, the Thompson on the Luftwaffe, the Boys on the
  Panzergrenadiers) showed their weapons once the soldiers faced the camera: those weapons were in
  the shared list all along, and the earlier frames showed backs.
- **Final build, heavy machine guns** (`held_heavy_machine_guns`, 8 checks each, no failure): US
  `20261202T184203Z`, British `20261202T190554Z`, Panzer Elite `20261202T190736Z`, Wehrmacht
  `20261202T191413Z`. Each gun showed carried, set up, fired at its own target with its muzzle flash or
  tracers at the barrel's end, and was carried again.
- **Regressions** (no failure, the same checks as before): `weapon_production_delivery` US 29
  (`20261202T190936Z`) and Wehrmacht 21 (`20261202T191037Z`); `squad_weapons_drop` US 64
  (`20261202T191133Z`) and Wehrmacht 64 (`20261202T191245Z`).
- **Start-up check** (`--boots 20`, since soldier blueprints, models and items changed): 20 clean
  starts, no crash (`20261202T191551Z-boots`).
- **Data**: every build's `--check`, `export-weapon-icons.py --check`, `scripts/verify-toolchain.js`
  and `manage.py check`: ok.
- **Not covered by a script**: campaign and LAN, by hand; the low model detail setting.

## Calls made here (the owner may change them)

1. **One flamethrower model per side.** A soldier shows his own side's flamethrower whichever he
   holds, as the stock British soldiers do. If wrong: each flamethrower needs a variable of its own.
2. **The .50 cal keeps its stock setup time of 0.** Its gunner fires standing or kneeling with the
   gun at his side and does not set the tripod down, so its tripod never shows. A setup time like the
   M1919's (1 s, teardown 3.5 s) would make him set it up, at the cost of the time before he fires.
3. **The M1919 and the .50 cal look like Blitzkrieg's M1919A4 and M2HB**, the stock having no such
   models, and play the stock .30 cal team weapon's and the vehicle .50 cal's firing sounds.
4. **The heavy machine gun items give Hedgefire copies of their weapons**, identical but for the
   animation names, so that no stock unit's display changes.
5. **The drawn icons** of the M1919 and the .50 cal (owner's review welcome).
