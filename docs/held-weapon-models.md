# Held weapon models

Every weapon the four shops sell ([weapon-production.md](weapon-production.md)), and that a squad
can pick up or drop ([squad-weapons.md](squad-weapons.md)), shows in the hands of every soldier who
holds it: carried, aimed and fired, with its muzzle flash, tracers and sound.

The owner's report (2026-12-02): an Engineer holding a bought weapon took the holding pose and showed
no weapon, and one weapon's squad-panel icon showed the engine's BAD UI texture. The owner's
decision: fix the display without removing or restricting any weapon ("never erase the problem
statement to solve a problem"). The owner's second report, the same day: the heavy machine guns were
not held naturally; make them natural, or else take them out of the shops. A soldier holding one is now
animated as a heavy machine gun team's gunner ([the gunners' motion tree](#the-gunners-motion-tree)).
The owner's third report (2026-12-03): while firing, the gunner sat beside his gun, at a right angle to
it, instead of behind it. He now kneels behind it with the stock gunner's own animations, at the team
weapon's own planted gun ([the gun set up in front of him](#the-gun-set-up-in-front-of-a-held-gunner)).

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
| A condition list (`.rgo` `DATACNBP`, of a selector, a behaviour, a motion tree node or a transition) ends with one 32-bit flag per condition: 0, it must hold; 1, it is one of the list's any-of conditions, of which one must hold. All 157,000 lists of the 4,241 stock `.rgo` files have exactly that; the .30 cal team weapon shows its gun while not invisible and visible (0) and its mesh flag is on or it is abandoned (1, not adjacent) | `scripts/relic_chunky.py`, `test-relic-chunky` |
| **A light machine gun's soldier motion answers named guns only.** The stock motion of a held light machine gun is the tree of the MG42's own object (`Axis/Soldiers/Weapons/MG42_light`, in the shared motion tree), whose weapon node holds while `lightmg42_visible` or `bren_visible` is on and whose no-weapon node while both are off. Blitzkrieg's M1919A6, M1941 and MG34, on their own variables, hang on the same `lmg_gun_bone`, but no stock tree moved it: the soldier stood unarmed and the gun lay at his feet. Blitzkrieg lists a motion object of its own for its guns in its shared motion tree (`art/models/weapons/light_machineguns`: the MG42's motion without its meshes and effects, its animation file the stock one's size) | run `20261206T084812Z` (US, captures `02`, `03`); `BKArt.sga`, `BKDataPatch.sga` |
| A motion object's high and low detail copies differ (the MG42's high tree plays 63 animations its low animation file lacks, the submachine guns' 350), so one copy of a stock path cannot serve both levels; a copy at a path of its own, with its own animation file, serves both | `WW2ArtHigh.sga`, `WW2ArtLow.sga` (2026-12-06) |

## The gunners' motion tree

Every soldier is animated by the models `Common/CompleteMotionTree.abp` lists; carrying a heavy
machine gun and kneeling at it are nodes of its `Weapons\HEAVY_MACHINE_GUNS_Sync`.

| Fact | Evidence |
| --- | --- |
| The tree's `weapon` layer takes a gunner only while one of the three team weapons' variables (`mg42_tripod_visible`, `m1917_browning_visible`, `vickers_visible`) is on; else its `noweaspon` node, which plays nothing: a soldier holding a gun on a variable of its own stood with it at his hip | the stock `.rgo`; captures of run `20261202T191413Z` |
| Moving between nodes plays the tree's transitions (`FOLDTRNS`: a kind, the two node paths, 13 bytes of blending, an animation and conditions). Carrying to set up plays the gunner's set-up (`HMG\SYNC\Target\Set_Up_MG42_tri`, 3.03 s, `heavy_machine_guns.rga`), back the tear-down (2.53 s); becoming visible already set up plays the instant set-up, a crew member taking a gun over the attach | the stock `.rgo` and `.rga` |
| The set-up node plays nothing: a team weapon's gunner is attached to the gun's own entity once set up (`skeleton_attach` at 2.95 s of the set-up, as the carried gun hides: `carried_hmg_hide_mesh_2.95`), and the gun entity's own tree animates him from then on. A held gun has no such entity, so its gunner keeps the last frame of what led into the node: kneeling at the gun after the set-up, standing with the gun upright or at his hip after anything else (a gun taken up already set up, the instant set-up) | runs `20261202T203433Z`, `203637Z`, `205315Z` (targets that did not fire back) |
| A motion played once (mode 2) from the instant set-up's start (0.999 of the animation) holds its last frame, in a node as in a transition; repeated (mode 0, the stock idles' mode) from the same start it held a frame from the middle of the set-up, the gun upright | runs `20261202T205744Z` (mode 0), `210133Z` (mode 2) |
| The soldier's set-up ends, and his tear-down starts, in the gun entity's centre aim pose: his pelvis, head and hands where the gun entity's gunner has them, and the carried gun where the gun entity's gun bone binds (within 1 mm) | `AnimationTests` in `test-relic-chunky` |
| The gun entity's tree (`heavy_machine_guns.rgo`) plays its gunner's animations from its own `heavy_machine_guns.rga` by name, a reference to no other model: aiming and firing (the centre poses of two matrices on `heavymachinegun_angle` and `_tilt`), reloading (the MG42's or the Browning's), and calm or tense kneeling idles at random. They move `gunner_metarig_*` and the gun's own bones; the gunner's pelvis hangs on `hmg_root_bone`, which turns the modeller's z-up into y-up | the stock `.rgo` and `.rga` |
| The engine turns a soldier until his weapon's muzzle marker faces his target, whatever his own pose. With a held gun's markers on the carried gun, the gun faced the target and its gunner knelt at a right angle to it: the owner's third report; with them on the planted gun's bone, which points along the soldier, he kneels behind it facing the target | runs `20261203T082810Z`, `083609Z` (as reported), `090222Z`; `093654Z` |
| A model plays the animations of its own `.rga` (beside its `.rgm` and `.rgo`) by name, as the gun entity's tree plays its own; a reference (`DATAXREF`) from a model to its own file is not loaded ("Unable to load XRef's anim") | runs `20261203T093353Z`, `093654Z` |
| Three counts must say what a file holds, or what lies past them is not read: an `.rga`'s and an `.rgo`'s animations (`FOLDMODL` `DATAINFO`, 32 bits at byte 20: "Missing Chunk Type! (ANIM)", "Invalid animation"), a skeleton's bones (`FOLDSKEL` `DATAINFO`) and an object's mesh selectors (the first chunk of its `FOLDMSBP`, a `DATAMSD` version 1: a selector past it is ignored and its meshes are drawn whatever the gunner does) | runs `20261203T085937Z`, `093353Z`, `092748Z`; every stock file (`test-relic-chunky`) |
| A bone a mesh model has that the motion model lacks follows its parent by the mesh model's own hierarchy: Blitzkrieg's M1919A4 and M2HB hang their guns on `m1919_hinge_pivot01` under `hmg_gun_bone`, which their gun entity's motion model lacks | `BKArt.sga`; runs `20261203T093859Z`, `094103Z` |
| Blitzkrieg's copy of the tree (`art/models/weapons/heavy_machineguns_sync`, which its `completemotiontree.abp` names instead of the stock one) is the stock tree with a layer for its own team guns (`weapon_m1919`, on `m1919a4_hmg_visible` and `m2hb_hmg_visible`): 81 nodes; 11 transitions between them; four animations, the M1919A4's set-up, tear-down, attach and detach, references to its carried model (`m1919a4_hmg_sync`); their 12 events; five actions (the gunner attached to the gun at 2.30 s or 3.85 s, the carried gun hidden at 3.85 s, the set-up tripod shown and hidden through `tripod_hmg_setup`); and the variables they and the carried guns' selectors name (`m1919a4_hmg_visible`, `m2hb_hmg_visible`, `tripod_hmg_setup`, `garrisoned_state`). Its other changes: its stock layer answers its own MG42's variable (`mg_42_hmg_visible`; the stock `mg42_tripod_visible` is no longer declared) and its other guns', with guards against the two; its instant set-up names its own copy of the gun entity's animations, which holds the stock animation byte for byte; the editor's preview action (`_currentview`) and an unused string | `BKArt.sga`, `BKDataPatch.sga`; `BlitzkriegLayerTests` in `test-build-held-weapon-models` |
| Blitzkrieg's gun entity tree (`heavy_machineguns.rgo`, its M1919A4's and M2HB's) shows the planted gun and hides its set-up tripod at 3.86 s of its 3.87 s set-up (`m1919_set_up`: `hmg_show_mesh`, `act_hide_m1919_setup`), 0.01 s after the gunner is attached (3.85 s); the stock gun entity shows its gun at the end of its set-up, the event time 999. With the M2HB's carried gun shown, the planted gun stayed hidden on its tripod while it fired after some set-ups from carrying, the set-up tripod in front of the gunner; with the stock time, after none. Neither the order of the models in the gunner's blueprint nor the M2HB's 6 s set-up was the cause | runs `20261208T080615Z`, `081652Z`, `083316Z`, `084326Z` (1 of 3 set-ups); `084753Z`, `085048Z` (none of 8); `082754Z` and `083316Z` (3 s: shown, then hidden) |
| Blitzkrieg's carried M1919A4 and M2HB (`M1919A4_HMG_Sync`, `M2HB_HMG_Sync`, which its `commonmeshes.abp` lists) show their meshes on the guns' variables, the set-up tripod also on `tripod_hmg_setup` and `garrisoned_state`; none of their mesh names is a name of a model the stock list or the US machine gun crew's blueprint holds. The M1919A4 team's crew (`Paratrooper82`) names that list; the M2HB team's crew is the stock US machine gun crew (`MG_Gunner`), whose blueprint names its own carried gun and not the list, in Blitzkrieg too: with the list alone its gunner took the carrying pose with nothing in his hands. The mortars' crews name the stock carried mortars already; the anti-tank guns, howitzers and Nebelwerfer have none | the models' selectors and the crews' blueprints (2026-12-08); run `20261208T075233Z` |
| One copy serves both model detail levels: the high and the low tree have the same nodes and conditions, the low one names fewer idle variations, and every animation the high one names (82) is in the low `heavy_machine_guns.rga` too; the two `.rgm` differ only in their build time | `scripts/build-held-weapon-models.py`, `test-build-held-weapon-models` |
| Blitzkrieg's carried M1919A4 and M2HB carry no tripod; their set-up tripod lies at the model's origin, where their own set-up animation puts it down, not under the gun where the stock set-up leaves it. A mesh kept as its own `FOLDMESH` has its vertices in model space and its `DATANODE` holds its bone's world transform; moved by the team weapon's gun bone and the carried gun bone, Blitzkrieg's team weapon gun gives its carried gun (one offset of 4 mm or 2.4 cm for every vertex, normals within 1/127) | `FrameTests` in `test-relic-chunky` |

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
   stock models of `CommonMeshes.abp` and of the stock soldiers, and for Blitzkrieg's hand-held
   weapons ([blitzkrieg-weapons.md](blitzkrieg-weapons.md#built-the-hand-held-weapons-2026-12-06)) the
   stock M3, Sten, Garand and MP44 models their weapons name, and Blitzkrieg's own M1919A6, M1941 and
   MG34 models (the ones its shared motion tree lists, under `art/models/weapons`), which
   `scripts/copy-blitzkrieg-art.py` copies into the mod (their files are that copier's, not strays of
   this build; none of their mesh names is any other model's of a soldier, read on 2026-12-06), moved
   by the light machine guns' motion (item 4). Both flamethrowers show on one
   variable, so a soldier gets his own side's: the Allied one for US and British soldiers, the Axis
   one for Wehrmacht and Panzer Elite soldiers. Each override is the stock file with the added models
   before its table's closing brace. The facts read a squad's soldier rows only, so a crew's team
   weapon or gun is not taken for a soldier. 32 soldier animators since every squad of men picks
   weapons up (2026-12-09, [squad-weapons.md](squad-weapons.md#as-built-2026-12-09)): the machine gun,
   mortar and gun crews and the officers came in; outside it: `maximillian_voss_tank`, which only the
   Tiger Ace archive holds (config `not_mounted`; `not_soldiers` named the two campaign commando
   squads' guns until the facts left guns out). Three kinds of blueprint are not taken from the stock
   archive as they are:
   - **Blitzkrieg's crews** (the 82nd's paratroopers, the Panzer Elite's camouflaged crews, the British
     2-inch and 4.2-inch mortar crews; `config/blitzkrieg-copies.json` `art.held_blueprints`): this
     build reads their blueprints from Blitzkrieg's archives and writes them with the added models;
     `scripts/copy-blitzkrieg-art.py` copies what they list but not them. Without Blitzkrieg installed
     each is kept as written while it matches the report.
   - **The US machine gunners' blueprint** (`races\allies\soldiers\mg_gunner`), which the motion tree
     (item 3) writes with Blitzkrieg's carried guns: the soldier's models are added to that text and
     the one file is written.
   - **A soldier in both lists**: one whose own weapon's model his animator lacks is listed with that
     weapon's variables (config `own_weapons`) and gets the model the same way, in the same override
     as the weapons he may pick up: the sniper's spotter ([sniper-spotter.md](sniper-spotter.md))
     wears the US Lieutenant's model, whose animator shows only his Colt .45, and carries a carbine,
     so the Lieutenant's animator gets the stock carbine model (`m1_carbine_visible`), and since
     2026-12-09 the shops' weapons for the command platoon's Lieutenant; the two models share no mesh
     name, so the campaign's Lieutenant keeps his Colt. Without it the spotter fired with empty hands
     (run `20261205T234015Z`).
2. **Held heavy machine guns** (config `heavy_machine_guns`). Each gun gets a held model, its own
   variable (`hf_<id>_visible`) and a Hedgefire copy of its weapon:
   - The model (`build-held-weapon-models.py`): a carried (sync) model's meshes, shown on the gun's
     variable while the gunner carries it and until 2.95 s of his set-up; the gun set up (below),
     shown from then on; the firing behaviours, actions and markers of the gun's team-weapon model,
     the markers on the set-up gun's bones as on the team weapon; and the variables those name. Every
     name it adds starts with `hf_<id>_`, every mesh and selector name with one of the gun's
     eight-character tags (`hf…` carried, `hs…` set up), so nothing clashes with the stock carried
     models every soldier lists. The MG42 comes from the stock models; the
     M1919 and the .50 cal from Blitzkrieg's M1919A4 and M2HB models (Relic's meshes, rigged on the
     stock .30 cal's carried bones), with their team weapons' tripods (below). Two Blitzkrieg firing sounds
     play Blitzkrieg-only samples, so the stock sound of the same gun replaces them; every texture,
     effect and sound a held model names is checked against the archives Hedgefire mounts.
   - The weapon (`scripts/build-held-weapons.js`): the stock weapon with the gun's variable, the held
     model's tracer and, for the .50 cal, the heavy machine gun state and tracking names; the M1919
     and the .50 cal handle as the MG42 does (config `weapon_fields`): they set up in 3 s, the
     length of the gunner's set-up animation (stock items: 1 s and none), as support weapons that are
     set up only while standing still and keep their firing direction once set up, and the .50 cal no
     longer fires on the move and tears down in the stock teams' 2.1 s. The gun's items give it and
     name its icon. A team weapon keeps its stock weapon, so a soldier who re-crews an abandoned MG42
     never shows a second gun.
   - The tripod (`mount_tripod`): Blitzkrieg's carried guns carry none, so the M1919's and the .50
     cal's held models take their team weapons' tripod meshes, moved from the team weapon's gun bone
     onto the carried gun bone, so they stand under the gun as on the team weapon; they show while
     the gun is being set up (its state anything but unarmed, until the set-up gun shows).
   - The icons (`scripts/export-weapon-icons.py`): the MG42 shows the stock MG42 silhouette; the
     M1919 and the .50 cal get one drawn from the side of their team-weapon models' gun meshes in the
     stock silhouette's colours and place.
3. **The gunners' motion tree** (`build-held-weapon-models.py`, `motion_tree`, config
   `heavy_machine_guns.motion_tree`), as Blitzkrieg's: a copy of the stock high detail tree at a path
   of its own (`Common\Weapons\Hedgefire_Heavy_Machine_Guns_Sync`), which Hedgefire's copy of
   `CompleteMotionTree.abp` names instead of the stock one.
   - **Blitzkrieg's layer for its team guns** (`blitzkrieg_layer`, config `blitzkrieg_layer`): the
     build ports `weapon_m1919` from Blitzkrieg's copy of the tree exactly as Blitzkrieg has it, read
     from its archives in the order its module mounts them: the layer's nodes after the stock layer, its
     transitions, its four animations, their events, the actions they name and the variables they and
     the carried guns name (the table above). Without it the gunners of the copied M1919A4 and M2HB
     teams carried no gun and walked beside the gun set up instead of manning it (the owner's scene of
     2026-12-07; `probe_team_gun_visibility`, run `20261208T064858Z`). Its animations are references
     to Blitzkrieg's M1919A4 carried model, which the mod carries (`scripts/copy-blitzkrieg-art.py`).
     The gunners find the carried guns where their blueprints name them (`carried`): Hedgefire's copy of
     `Common/CommonMeshes.abp` lists Blitzkrieg's two (`M1919A4_HMG_Sync`, `M2HB_HMG_Sync`) as
     Blitzkrieg's own list does, and its copy of the US machine gun crew's blueprint (`MG_Gunner`, the
     M2HB team's crew, which names its own carried gun and not that list, in Blitzkrieg too) names the
     M2HB's after the .30 cal's, as the stock file lists the crew's weapons before his mesh (`after`; run
     `20261208T075233Z`: without it the M2HB's gunner took the carrying pose with nothing in his hands).
     With it the copy of Blitzkrieg's gun entity tree shows the planted gun at the end of its set-up, as
     the stock one does (`scripts/copy-blitzkrieg-art.py`, `art.event_times`), or the M2HB's planted gun
     stayed hidden after some set-ups (the table above;
     [blitzkrieg-weapons.md](blitzkrieg-weapons.md#the-defects-seen-in-the-scene-2026-12-08)). Blitzkrieg's other
     changes to its copy stay out: its stock layer answers its own MG42's variable instead of the stock
     team's, which would leave the stock MG42 team's gunner without his layer. The build refuses an
     animation the layer plays under a stock name that is not the stock animation, an action named
     that the two trees define differently, an event Blitzkrieg adds that the port leaves out, and a
     variable named that neither tree declares. Without Blitzkrieg installed, the tree built before is
     kept while it matches the report.
   - **The held guns' layer**: the stock `weapon` layer stays as it is; after the two team weapon
     layers, a layer for the held guns (`hf_weapon`), a copy of the stock layer on the held guns'
     variables without the nodes only a team weapon uses (`browning`, `abandoned`). Every way into its
     set-up node plays the MG42 gunner's set-up (the stock set-up does; the instant set-up and a crew
     member's attach are replaced by it; and the step from no held gun straight to set up gets it), and
     the node plays the gun entity's gunner (below), so the gunner kneels behind the gun however he
     came there. All three guns take the MG42's set-up: the .30 cal's leaves the carried gun in the
     gunner's hand, where the gun's own entity takes over in the stock game (run `20261202T195936Z`:
     kneeling, the M1919 and the .50 cal at his side).
4. **Blitzkrieg's light machine guns' motion** (`build-held-weapon-models.py`,
   `light_machine_gun_motion`, config `light_machine_guns`), as Blitzkrieg's: its motion object
   (`art/models/weapons/light_machineguns`: the stock MG42's light machine gun motion without the MG42's
   meshes and effects, plus a bipod node) read from Blitzkrieg's archives in the order
   `Blitzkrieg.module` mounts them, at its own path, which Hedgefire's `CompleteMotionTree.abp` lists
   as Blitzkrieg's does (`..\..\Weapons\LIGHT_MACHINEGUNS`). Its `.rgm`, `.rga` and `.sua` stay
   Blitzkrieg's; in its tree every gun Hedgefire leaves to the stock motion or does not sell
   (`taken_off`: the Bren, Blitzkrieg's own MG42 variable and three guns of its own) is taken as never
   on (`taken_off()`): a condition that holds while one is off goes, an any-of condition that needs one
   on leaves its group, and a transition or behaviour that can then never hold goes (the Bren's
   reloads, the Bren's and MG42's bipods: 11). So it moves only a soldier holding the M1919A6, the M1941
   or the MG34, and the stock MG42 and the Bren keep the stock motion alone. Both detail levels use this
   one copy (3.1 MB). Without Blitzkrieg installed, the files built before are kept while they match the
   report. Its tree's layer has a name of its own (`light_machine_guns.layer`, 2026-12-16): the copy kept the
   stock object's, `mg42-light`, and of two objects of one soldier with a layer of one name only the later
   one's plays, so from 2026-12-06 the copy's no-weapon node stood in for a soldier holding the Bren or the
   stock MG42: his arms spread, the gun at his feet (owner's report; `weapon_looks`, run `20261216T112057Z`;
   held again in the runs after). `test-build-held-weapon-models` refuses a shared layer name. The StG44 is held as the stock MP44 (the same rifle): Blitzkrieg's scoped model needs its
   submachine gun motion, whose animation file is 8.5 MB, for this one weapon.

### The gun set up in front of a held gunner

The stock game hands a team weapon's gunner over to the gun's own entity at 2.95 s of his set-up:
the carried gun hides, the planted one shows in its place, and the gun entity's tree animates the
gunner and the gun together. A held gun has no entity, and holding the set-up's last frame left
the gunner beside his gun, at a right angle to it, while he fired (the owner's third report; the
engine turns him until the muzzle marker, then on the carried gun, faces the target). Now the held
gun does what the gun entity does (config `heavy_machine_guns.set_up`, `motion_tree.gunner`):

- **The planted gun** (`set_up_copy`): each held model also carries its team weapon's planted gun:
  the meshes the team weapon's own selectors show set up (config `set_up_selectors`: the MG42's
  merged gun and tripod with its sandbag selector, which never holds; Blitzkrieg's gun, hinge,
  tripod, ammunition box and belts), on the team weapon's own gun bones and bind, with the materials
  and textures the held model lacked (the belts'). Its selectors hold while the gunner holds the gun
  set up and `_carried_hmg_show_mesh` is off, which the stock set-up turns off at 2.95 s and the
  stock tear-down on at its start; the carried copy shows while the state is unarmed or that flag is
  on. The two hand over without a jump: the set-up ends with the carried gun where the planted one
  stands, and the tear-down starts there. The firing markers hang on the planted gun, so the engine
  turns the gunner to face the target along it.
- **The gunner's animations** (`gunner_animation`, `gunner_animations`): the gun entity's own, on
  the soldier's skeleton: `gunner_metarig_*` channels renamed to the soldier's bones, the pelvis's
  keys moved out of `hmg_root_bone`'s frame into model space, the gun's channels kept, so the
  converted animations pose the soldier and the planted gun exactly as the stock ones pose the gun
  entity's gunner and gun (to 2e-7). They are the gunners' tree's own animation file
  (`hedgefire_heavy_machine_guns_sync.rga`, prefix `HF\`), and its mesh's skeleton gets the gun
  entity's gun bones, which they move (`hmg_bone01` and `hmg_bone02`, names the soldier's carried
  tripod already has, renamed `hfg_bone01`, `hfg_bone02`; the root marker and the Browning's legs,
  which no planted gun needs, left out).
- **The set-up node** (`gunner_node`): firing, reloading (the MG42's reload at an MG42, the
  Browning's at the M1919 and the .50 cal), the calm or tense kneeling idles at random, else
  aiming, with the stock gun entity's modes; the aim and fire poses are its matrices' centre ones.
  For every state, mood and suppression exactly one branch of each level holds.

The models and blueprints live in `Hedgefire\Data\art\models\races\...`, which the module mounts
before the stock archives (as Blitzkrieg ships its models in its common archive, not its
`BKArtHigh`). They loaded in every run here, at this machine's model detail; the low detail setting
was not tried.

## Files

- `config/held-weapon-models.json`: archives, the model per variable, the heavy machine guns (their
  weapon fields and tripods, and the motion tree), and the animators left out.
- `scripts/list-held-weapon-facts.js`: the sold items' weapons and variables, and the animators of
  the squads that can pick items up (read-only).
- `scripts/build-held-weapon-models.py`: the soldier blueprints, the held models, the gunners'
  motion tree (`Data\art\models\races\common\weapons\hedgefire_heavy_machine_guns_sync.*`: the tree,
  its mesh with the gun bones, its own animation file and its simbox), Blitzkrieg's light machine
  guns' motion (`Data\art\models\weapons\light_machineguns.*`), the motion blueprint naming both
  (`Data\art\models\races\common\completemotiontree.abp`) and the blueprints naming Blitzkrieg's
  carried team guns (`Data\art\models\races\common\commonmeshes.abp`,
  `Data\art\models\races\allies\soldiers\mg_gunner.abp`); `reports/held-weapon-models.json`,
  which records the files this build wrote (a run that fails before writing keeps the earlier records).
- `scripts/build-held-weapons.js`: the weapon copies and the heavy machine gun items;
  `reports/held-weapons-verification.json`.
- `scripts/relic_chunky.py`: reads and writes `.rgm`/`.rgo`/`.rga` files (every stock weapon model
  and every stock HMG animation writes back byte for byte) and their variables, selectors,
  conditions, transitions, markers, bones, mesh nodes, animation channels and counts; moves a mesh
  between frames and an animation's keys out of a frame; poses a skeleton.
- Tests: `tests/scripts/test_relic_chunky.py`, `tests/scripts/test_build_held_weapon_models.py`; in game
  `probe_held_weapons` (every sold weapon on every soldier animator of an army, captures),
  `held_heavy_machine_guns` (the three guns carried, set up, firing at their own targets, carried and
  set up again, each gunner's front and right side in view, the army's stock heavy machine gun team
  beside them), `probe_held_hmg_pose` (the same guns firing at unarmed trucks, which do not fire
  back) and `probe_held_hmg_facing` (one MG42 gunner beside the stock team, from the side through his
  set-up, from above and from the side firing and set up, and through his tear-down).

Build order after a change:

```powershell
local\tools\art-venv\Scripts\python.exe scripts\copy-blitzkrieg-art.py   # Blitzkrieg's models, before this build reads them
node scripts/build-held-weapons.js --write
node scripts/build-weapon-production.js --write          # refreshes the item icons it reports
local\tools\art-venv\Scripts\python.exe scripts\export-weapon-icons.py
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
  set up again); after a change to the gunners' tree or the planted guns, `probe_held_hmg_facing` at
  speed 1 (the set-up and tear-down frame by frame beside the stock team), `probe_team_gun_visibility`
  (the M1919A4 and M2HB teams beside the stock M1917 team: made, firing, carried),
  `probe_team_gun_set_ups` (four set-ups from carrying each: one capture is too few for an intermittent
  fault) and the art log of every run (no "Invalid animation" or "Unable to load XRef's anim" line the
  stock runs lack); after a change to the copier's retimed events, `test-copy-blitzkrieg-art`. Regressions of
  the features that give and drop these items, and the start-up check (`--boots 20`), since soldier
  blueprints, models and items change.

## Verified (2026-12-02)

Skirmish on `2p_argentan_crossroads` at speed 8; run ids are folders under `local/runs/`.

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

### Natural handling (the owner's second report)

- **Before** (`held_heavy_machine_guns`, `20261202T191413Z`): each gunner stood with his gun at his
  hip, carrying, set up and firing.
- **Unit tests**: `test-relic-chunky` 17 (every condition list of the stock weapon models and the
  gunners' tree writes back with its flags; the any-of meaning on the .30 cal team weapon; the
  transitions; Blitzkrieg's team weapon guns moved onto its carried gun bones give its carried guns),
  `test-build-held-weapon-models` 35 (the held layer: a held gun holds each node as the MG42 holds its
  stock twin, the stock layer and its transitions byte for byte, every way into the set-up node plays
  the set-up, the node holds its last frame; the tripods stand under the held guns; every condition
  list of a held model has one flag per condition). Put back once each: the stock condition flags
  kept on a held model's selector (the build refused its own output), the `mg42` node's condition
  left out of the any-of conditions (2 failures) and the packed normals read in x, y, z order (an
  error of 132/127).
- **In game**, in the order the build was fixed (US unless named): the gunners joined the .30 cal's
  set-up knelt with the M1919 and the .50 cal at their side, the set-up tripod apart
  (`20261202T195936Z`); with the MG42's set-up the guns came in front of them, the tripod still apart
  (`201124Z`); the team weapons' tripods stood under the guns (`202344Z`); a gunner who had taken his
  gun up already set up, or whose node changed without the set-up, stood with it upright or at his hip,
  the MG42 too (`202741Z`, `203204Z`, British `203433Z`, Wehrmacht `203637Z`, Panzer Elite `203841Z`;
  `probe_held_hmg_pose`, with targets that did not fire back, `205315Z`); with the held layer every
  set-up played (`204907Z`); the set-up node repeating its frame held a middle one (`205744Z`);
  played once, it held the kneeling one (`210133Z`).
- **Final build, every army** (`held_heavy_machine_guns`, 10 checks each, no failure, the army's
  stock heavy machine gun team beside the held guns): US `20261202T210414Z`, British
  `20261202T210618Z`, Wehrmacht `20261202T210822Z`, Panzer Elite `20261202T211025Z`. Each gunner
  played the set-up on taking his gun, knelt at it on its tripod and fired it with its muzzle flash at
  the barrel's end, carried it when ordered on and set it up again; the frames between show the set-up
  and tear-down under way. The stock .30 cal, Vickers and MG42 teams knelt and fired at their guns as
  before.
- **Other soldier types** (`probe_held_hmg_pose` with engineers and volksgrenadiers): US
  `20261202T213959Z`, Wehrmacht `20261202T214200Z`; they knelt and fired at all three guns, the
  frames between showing a set-up under way. The close-ups of `probe_held_weapons` turn each soldier
  to the camera in the instant of the capture, so some of them caught a gunner standing at a set-up
  gun (US `20261202T211433Z`: the Engineer; Wehrmacht `20261202T211943Z`: the Volksgrenadier); the
  other soldier animators knelt at it, and every one showed the three guns.
- **Regressions** (no failure): `probe_held_weapons` US (`20261202T211433Z`) and Wehrmacht
  (`20261202T211943Z`), 21 weapons on every soldier animator; `weapon_production_delivery` US 29
  (`20261202T212535Z`) and Wehrmacht 21 (`20261202T212638Z`); `squad_weapons_drop` US 64
  (`20261202T212736Z`) and Wehrmacht 64 (`20261202T212847Z`).
- **Start-up check** (`--boots 20`, since the motion blueprint every soldier uses, models and weapons
  changed): 20 clean starts (`20261202T213004Z-boots`).

### Kneeling behind the gun (the owner's third report, 2026-12-03)

- **As reported** (`probe_held_hmg_facing`, MG42, from above): the gunner knelt with his gun across
  in front of him, toward the target, at a right angle to his body (`20261203T082810Z`, `083102Z`,
  `083609Z`, the last through his set-up frame by frame).
- **Unit tests**: `test-relic-chunky` 24 (every stock HMG animation's channels write back byte for
  byte and its counts hold; the binds' rotations; the gunner's pelvis moved out of the root bone's
  frame is the soldier's; the set-up ends and the tear-down starts in the centre aim pose; bones,
  selectors and animations appended and counted), `test-build-held-weapon-models` 42 (every converted
  animation poses the soldier and the planted gun as the stock one poses the gun entity's gunner and
  gun, at four times each; one branch of the set-up node per state, mood and suppression; the carried
  and planted copies hand over and never show together; the planted guns are the team weapons' with
  their bones, belts and markers; the tree plays its own animation file and names it nowhere else).
  Put back once each, every one failed its tests: the selectors or the animations left uncounted, the
  pelvis not moved, the markers on the carried gun, the hand-over flag left out, the set-up node
  holding the set-up's last frame.
- **In game**, in the order the build was fixed (Wehrmacht, `probe_held_hmg_facing`): the gunner's
  animations in a file the tree did not count showed the engine's "Missing RGM" cubes
  (`20261203T085937Z`); counted, the tree's references to them were not (`090222Z`, "Invalid
  animation"): the gunner kept the set-up's last pose, and with the markers still on the carried gun
  he faced away from his gun at a right angle. With the planted gun and its markers he knelt behind
  it, facing the target, but its selectors past the object's count were ignored, so it was drawn
  always, beside the carried gun too while he set it up, tore it down and walked on (`092448Z`,
  `092748Z`); counted, the tree's own
  references to its own file were not loaded (`093353Z`, "Unable to load XRef's anim"); named in the
  nodes only, every animation loaded and played (`093654Z`, at speed 1): he sets the gun up, kneels
  behind it with both hands on it, aims, fires with the muzzle flash at the barrel's end, idles
  calmly with a hand on his knee when the target is gone, and lifts the gun with its tripod when
  ordered on, nothing left behind; the art log has no line the stock runs lack.
- **Final build, every army** (`held_heavy_machine_guns`, 10 checks each, no failure): US
  `20261203T093859Z`, Wehrmacht `094103Z`, British `094411Z`, Panzer Elite `094620Z`. Each gunner
  kneels behind his M1919, .50 cal or MG42 on its tripod as the stock team's gunner kneels behind
  his, both hands on the gun, and carries it on.
- **Other soldier types** (`probe_held_hmg_pose`, 8 checks each): US Engineers `20261203T094833Z`,
  Wehrmacht Volksgrenadiers `095039Z`; they knelt behind all three guns and fired them.
- **Regressions** (no failure): `probe_held_weapons` US (`20261203T095248Z`) and Wehrmacht
  (`095800Z`); `weapon_production_delivery` US 29 (`100407Z`) and Wehrmacht 21 (`100524Z`);
  `squad_weapons_drop` US 64 (`100633Z`) and Wehrmacht 64 (`100755Z`).
- **Start-up check** (`--boots 20`, since the motion tree every soldier uses and the held models
  changed): 20 clean starts (`20261203T100921Z-boots`).
- **Data**: `build-held-weapon-models.py --check`, `scripts/verify-toolchain.js` and `manage.py
  check`: ok.

### Blitzkrieg's team guns manned (2026-12-08)

- **As reported** (`probe_team_gun_visibility`, US, the stock M1917 team beside): the M1919A4's gun stood
  on its tripod once set up and fired, its gunner walking beside it; no gun was carried (`20261208T064010Z`,
  whose framing hid two teams, and `064858Z`).
- **Unit tests**: `test-build-held-weapon-models` 65 (`BlitzkriegLayerTests`: the layer, its 11
  transitions, its four animations, 12 events and five actions are Blitzkrieg's byte for byte, the stock
  ones unchanged and the instant set-up the stock animation; every variable named is declared as
  Blitzkrieg declares it; with the M1919A4's or the M2HB's variable on, the layer takes the gunner and no
  other layer holds a node that plays, with a stock or a held gun's on it rests in `noweaspon`; the carried
  guns are listed where their gunners find them; `SharedAnimationTests`; the models placed after a named
  entry), `test-copy-blitzkrieg-art` 4 (the gun entity tree's four end events at 999, nothing else
  changed; the stock gun shows its gun at 999; a repair matching no event refused), `test-relic-chunky` 24.
  Put back once each: without the port 17 tests failed; without the M2HB crew's list its test failed.
- **In game**, in the order the build was fixed (US): with the layer the M1919A4's gunner lay behind his
  gun on its tripod, fired it and carried it when ordered back (`074756Z`, `075233Z`); the M2HB's lay
  behind his gun but carried nothing (`075233Z`: his crew's blueprint lacked the carried model); named
  there, he carried it, and after some set-ups from carrying the gun stood hidden on its tripod while he
  fired (`080615Z`, `081652Z`, `083316Z`; `probe_team_gun_set_ups`, `084326Z`: 1 of 3); with the gun
  entity tree's end events at 999, it stood on its tripod after all 12 set-ups (`084753Z`, `085048Z` as an
  experiment, `085642Z` as built) and the team probe saw both guns carried, set up and firing beside the
  stock team (`085942Z`). The art logs name no animation or reference the runs before lack.
- **Regressions** (no failure): `held_heavy_machine_guns` US `20261208T090148Z` and Wehrmacht `090403Z`
  (10 checks each: the held guns and the stock team), `blitzkrieg_effects` US `090621Z` (33 checks).
- **Data**: `build-held-weapon-models.py --check`, `copy-blitzkrieg-art.py --check`,
  `check-blitzkrieg-references.js`, `build-blitzkrieg-weapons.js --check`, `check-identity.py` and
  `manage.py check`: ok.

### The crews (2026-12-09)

Every squad of men picks weapons up since 2026-12-09 ([squad-weapons.md](squad-weapons.md#as-built-2026-12-09)),
so the animators of the machine gun, mortar and gun crews and of the officers came into item 1: 32
soldier animators, 48 overrides, 433 models added; the build's tests 70 of 70 (two new: a blueprint
given as a base text is extended in place of the stock one; Blitzkrieg's crew blueprints are read from
Blitzkrieg and a blueprint they include from the mod; one changed: a soldier in both lists gets one
override).

- **Looked at** (`squad_weapons_crews` in real time, a close-up of every squad after its pick-up):
  every crewman, officer and gun crewman shows the anti-tank weapon he picked up in his hands, the
  copied Blitzkrieg crews included (the 82nd's M1919A4 team, the Panzer Elite 120 mm crew in
  camouflage, the British 2-inch and 4.2-inch mortar crews), and the US Lieutenant with the
  spotter's carbine model kept (runs `20261209T183317Z` US, `183711Z` Wehrmacht, `184047Z` Panzer
  Elite, `184432Z` British).
- Seen on the way, not this build's: the US command platoon, a campaign squad no multiplayer building
  makes, shows "BAD UI" as its symbol above the Lieutenant when a script makes it: its icon
  (`units\unit_allied_officer`) is in no stock archive.

## Manual test scene

A prepared skirmish for testing by hand, one scene for all four armies
(`tests/runtime/play/held_heavy_machine_guns.scar`, the owner's request of 2026-12-03):

```powershell
python scripts/run-runtime-test.py --play held_heavy_machine_guns --race allies --enemy-race axis
python scripts/run-runtime-test.py --play held_heavy_machine_guns --race axis --enemy-race allies
python scripts/run-runtime-test.py --play held_heavy_machine_guns --race axis_panzer_elite --enemy-race allies
python scripts/run-runtime-test.py --play held_heavy_machine_guns --race allies_commonwealth --enemy-race axis
```

Plenty of resources, the map revealed, the opponent's AI off, and beside the HQ: three of the army's
line squads, one soldier of each holding a heavy machine gun (the M1919, the .50 cal, the MG42); the
army's stock heavy machine gun team beside them; behind them an empty line squad with the three guns
lying in front of it; and 32 m in front of the gunners three of the opponent's trucks, unarmed and
unharmed by fire, as targets that never fire back.

To try: order a gunner to attack his truck (he sets the gun up on its tripod, kneels and fires);
move him (he lifts the gun, carries it and sets it up again where he stops); pick the lying guns up
with the empty squad; compare with the stock team. Checked as a temporary case for each army (the
scene sets up: every gunner holds his gun, the team, the empty squad, the three lying guns and the
trucks are there; ordered to attack, each gun fires at its truck, which stands): runs
`20261203T075334Z` (US), `075431Z` (Wehrmacht), `075530Z` (British), `075629Z` (Panzer Elite), 17
checks each, no failure. A first layout put the trucks behind a hedge, which blocked the MG42's line
of fire (runs `20261203T075013Z`, `075119Z`); the scene now uses the automated case's ground.

The owner's manual test of 2026-12-07 (US): the guns carried, set up in front of the gunner and
fired toward the target as designed; nothing to change.

## Calls made here (the owner may change them)

1. **One flamethrower model per side.** A soldier shows his own side's flamethrower whichever he
   holds, as the stock British soldiers do. If wrong: each flamethrower needs a variable of its own.
2. **The M1919 and the .50 cal handle as the MG42** (the owner asked for natural handling, 2026-12-02):
   they set up in 3 s, the length of the gunner's set-up (stock items: 1 s and 0 s), so they fire
   once the gun stands on its tripod; they are set up only while standing still and keep their firing
   direction once set up; the .50 cal tears down in 2.1 s (stock item: 0) and no longer fires on the
   move. The owner kept the 3 s against the stock times (2026-12-03), knowing a shorter time makes
   the gun fire while it is still being put down.
3. **All three guns take the MG42 gunner's set-up and tear-down**, the .30 cal's leaving the gun in the
   gunner's hand; the M1919 and the .50 cal stand on their own team weapons' tripods. Their gunners
   carry them as the stock gunners carry theirs, and kneel, aim, fire and idle at them as the MG42's
   gunner does (the three team weapons' gun bones bind at one place); the M1919's and the .50 cal's
   gunners reload as the .30 cal team's gunner, whose gun theirs resemble, the MG42's as its own.
   The gunner aims and fires in the matrices' centre poses only and turns as a whole to his target;
   the calm idle the stock plays only at an MG42 and the idles that pass between hubs are left out.
4. **The M1919 and the .50 cal look like Blitzkrieg's M1919A4 and M2HB**, the stock having no such
   models, and play the stock .30 cal team weapon's and the vehicle .50 cal's firing sounds.
5. **The heavy machine gun items give Hedgefire copies of their weapons**, identical but for the
   animation names and the handling above, so that no stock unit changes.
6. **The drawn icons** of the M1919 and the .50 cal (owner's review welcome).
7. **One gunners' tree for both detail levels**, the high detail one: at low detail the gunners now
   have the high detail tree's idle variations, every one of them in the low detail animation file,
   and the held gunner's own animations are the high detail file's. Not looked at in game at low
   detail.
8. **A set-up gun is its team weapon's planted gun**, belts included (the M1919's and the .50 cal's
   belt material and textures copied into their held models), rather than the carried copy moved:
   the carried MG42's tripod is folded, and the team weapon's is what a player knows as that gun set
   up.
