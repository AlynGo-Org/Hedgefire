# Squad weapons

Two changes to the special weapons that infantry carry, for all four armies:

1. **One special weapon per man.** An infantry squad can hold as many special weapons (bazookas,
   Panzerschrecks, machine guns, sub-machine guns, ...) as it has men at full strength, whether it
   picks them up or buys them. Each squad weapon package can be bought again, at its stock price and
   for its stock amount, until the squad is full.
2. **Drop.** For each weapon type a squad holds, its command card shows a Drop button. Pressing it
   puts every weapon of that type on the ground beside the squad, where any squad, own or enemy, can
   pick it up.

Status: **approved by the user on 2026-12-01, corrected the same day by measurement and the user's
capacity decision** (below), **built and verified in Skirmish on 2026-12-01** by
[`plans/2026-12-01-squad-weapons.md`](plans/2026-12-01-squad-weapons.md) (results:
[Verified](#verified-2026-12-01)). Not released ([`changes.md`](changes.md)); LAN and the campaign are
checked by hand.

## Decisions (user, 2026-12-01)

- Wanted: "In the game each infantry squad can take only a limited number of weapons: for example,
  a squad of four can carry only two shoulder-fired rockets. I want this limit lifted, so that
  weapons can be picked up or bought up to the number of men. I also want a drop ability: a squad
  can drop a particular weapon it has. This probably needs icons; follow the earlier standards."
- Purchases: "repeat purchase at the same price". Each purchase gives the package's stock amount
  and can be repeated until the squad is full.
- Drop: "one button per weapon type". A button for each weapon type the squad holds; those weapons
  fall on the ground beside the squad; any squad, own or enemy, can pick them up; one family-style
  icon per weapon type.
- Tools (replaced 2026-12-16 by one piece of gear per man, [1. Capacity](#1-capacity)): "free
  combination, one minesweeper". Engineers may hold a minesweeper and flamethrowers
  together; a squad still has one minesweeper, as in the stock game; nothing is sold that the squad
  cannot hold.
- Skirmish AI: "unchanged, one game watched". The AI is not changed; one AI-against-AI skirmish in
  the tests records what it buys, and any misbehaviour is fixed separately.
- Weapons that cannot lie on the ground: "no button".
- US Riflemen: "keep the stock". Their two player-wide BAR and bazooka upgrades stay as they are;
  they arm their other men by picking weapons up.
- Last purchase: "allowed, arms the unarmed". A package that only partly fits is sold at the full
  price and gives what fits (the engine does exactly this, measured below).
- The design: "approved; write the plan and build it".
- Capacity, after the measurements below showed that weapons belong to the squad, not to its
  soldiers: "the squad's full strength". One weapon per man of the full squad; a squad short of men
  may hold weapons for its missing men, and the men who join take them.
- Capacity corrected after the owner's own test in the manual scene (2026-12-01): "a squad of six
  could pick up seven weapons; that is wrong and must be fixed". The full strength is the squad's
  normal one, without veterancy's rank 5 soldier, so a six-man squad holds six. No stock modifier
  changes a squad's item slots (the 119 in `modifiers/` checked), so a squad at rank 5 keeps the
  same slots and its extra soldier carries no special weapon.

## Decisions (owner, 2026-12-07)

To be designed and built after the revisions already queued (smart retreat, Blitzkrieg's weapons,
the sniper spotter; [roadmap](roadmap.md)):

- **Every infantry squad can pick weapons up**, the crews of machine guns and mortars too ("machine
  gunners or mortar men can also pick up the weapons on the ground"), in every army. A man cannot
  while he already holds a special weapon: one he picked up or bought, a sniper rifle or a
  flamethrower.
- A crew keeps serving its team weapon; how a crewman who picks a weapon up behaves with the gun is
  measured with probes before the design.

### Measured for the design (2026-12-09)

- **Who cannot pick up today:** among the multiplayer squads of `sbps/races/<army>/soldiers`, 72 of
  137 can; the others are the British machine gun and mortar sections (and the commandos'), the
  Panzer Elite machine gun and mortar sections, the officer squads (Wehrmacht, Panzer Elite, the US
  command platoon), the medics, and the crews that capture enemy guns (`heavy_weapon_capture_*`).
  Corrected the same day: the US and Wehrmacht machine gun and mortar teams, the snipers and the
  Elite Mortar section carry `can_pick_up` but no slot (`num_slots` 0), so they cannot either; of the
  238 squads of the soldiers folders, mod-only ones included, the layer took 78.
- **Squads that name no soldier:** the 100 capture squads list only their gun, and one loadout row
  with no entity whose count (2 to 6) is the crew of that gun (`unit_01`, 3 for a machine gun or a
  57 mm gun, 5 for a PaK 40, 6 for a PaK 43). The towed guns' own squads (anti-tank guns, howitzers,
  anti-aircraft guns, Nebelwerfers; 43 squads, 30 of them multiplayer) are in the `vehicles` folders
  and list their crewmen as soldiers.
- **A capture** (`probe_capture_pickup`, run `20261209T124346Z`, as built): a six-man US rifle squad
  holding two BARs captured an abandoned MG42 and, on another lane, a PaK 38; each time three men went
  to the capture squad (`heavy_weapon_capture_squad_mg`, `..._axis_at_gun`: the gun and three men,
  no item) and the rifle squad kept its other three men and both BARs, none falling to the ground.
  Three bazookas laid beside each capture squad stayed there: as built it cannot pick up.
- **Special weapons of their own** (a weapon whose file or designer name says sniper or flame): the
  US, Wehrmacht and campaign snipers, the campaign commando sniper and the campaign and test flame
  pioneers. The Wehrmacht sniper's G43 is named only in its designer name ("Gewehr 43 Sniper
  Rifle").
- **A crew that picks up** (`probe_crew_pickup`, runs `20261209T111807Z` as built and `112310Z`
  with the Panzer Elite machine gun and mortar sections given `can_pick_up` and three slots): as built
  neither picked anything up; so changed, each took a Panzerschreck from the ground, kept it while
  carrying its weapon and setting it up again, and its weapon went on firing at riflemen and at a
  half-track. No Panzerschreck shot was seen in the 20 s against the half-track: the crew served its
  own weapon.

### Design (approved 2026-12-09)

1. **Every infantry squad picks up:** every squad of `sbps/races/<army>` whose loadout names soldiers
   (entities of `ebps/races/<army>/soldiers`), alone or with a team weapon or gun, and every capture
   squad, campaign blueprints included, gets `can_pick_up`; the capacity layer already applies to it
   once it can ([1. Capacity](#1-capacity)). The towed guns' crews too (the owner, 2026-12-09, below).
2. **Slots per man without a special weapon of his own:** the full strength (rank 5's soldier
   excluded, as now) less the men whose own weapon is a sniper rifle or a flamethrower; a picked or
   bought weapon fills a slot as today. The team weapon's entity takes no slot. A squad left with no
   slot (a sniper alone) stays unable to pick up. A capture squad's full strength is its crew row
   (measured above).
3. **Crews keep their gun:** nothing else changes for a crew: it serves its weapon, carries the
   picked weapon along, and Drop shows for it as for any squad.
4. **Cases:** `squad_weapons_*` extended to a crew of each army, an officer squad and a medic squad,
   each seen unable to pick up before the change.

The owner's answers (2026-12-09) to the questions that came with it:

- **The US sniper squads pick nothing up**, with their spotter or without: they keep no slot.
- **The medics pick nothing up**: they stay unarmed.
- **The officer squads and the gun capture crews pick up**, like every other squad.
- Asked after the capture probe: **the towed guns' own crews pick up too**, as the crews that capture
  the same guns do (anti-tank guns, howitzers, anti-aircraft guns, Nebelwerfers).

### As built (2026-12-09)

Built in the squad layer, `scripts/lib/squad-weapons.js`, which every build that writes a squad file
applies, with `config/squad-weapons.json` `pick_up`; plan:
[plans/2026-12-09-pick-up-for-every-squad.md](plans/2026-12-09-pick-up-for-every-squad.md), whose Run
record holds the rulings.

- **Who:** every squad of `sbps/races/<army>` whose loadout names soldiers (entities of a soldiers
  folder), or, naming none, one crew row (a capture squad): 246 squads, 172 of them stock (79 before),
  the machine gun, mortar and towed guns' crews, the officers and the capture crews among them.
- **Slots:** one per man of the soldier rows less the men whose own weapon is special (its weapon's
  file path or designer name says sniper or flame); a capture squad one per man of its crew row (2 to
  6). A gun in the loadout takes none: the two campaign commando squads with a gun went from 4 slots to
  3, the campaign flame pioneers' squads from 3 to 2. A squad the rule leaves with no slot loses a
  stock pick-up (the campaign's lone commando sniper, the test flame squad).
- **Not taken:** the US sniper squads and the medics (the owner); the squads bound to a stationary gun
  (`team_weapon_type` `tp_stationary`: the British mortar emplacements, the 88 mm Flak, the Bofors and
  the Flakvierling, with their capture squads, 26 squads), whose crew cannot walk to a weapon (measured
  below); and the campaign's four La Fiere paratrooper squads (`pick_up.unseen`), whose animators only
  the DLC2 archive holds, so a weapon they picked up would not show in their hands (the agent's ruling;
  [held-weapon-models.md](held-weapon-models.md#design)).
- **Drop:** the new squads' Drop buttons take free cells as before (7, 9 or 11 for anti-tank weapons,
  11 or 12 for machine guns); a squad without an ability list (the howitzers' crews, the British
  25-pounder's, a few campaign crews) gets the stock `squad_ability_ext` for them.
- **Held models:** the crews' and officers' animators get the weapons' models, Blitzkrieg's crews'
  blueprints included ([held-weapon-models.md](held-weapon-models.md#design), item 1).

### Verification (2026-12-09)

- `squad_weapons_crews` (new; every army against the other side): each crew, towed gun crew,
  officer squad and Blitzkrieg team listed for the army, fresh, with two more of the army's anti-tank
  weapon than its slots laid beside it, holds exactly its slots after picking every one up and the
  rest stay on the ground; the snipers and the British mortar emplacement hold none; the machine gun
  team keeps its gun and its Drop button puts its weapons on the ground; a line squad that captures an
  abandoned PaK 38 forms a capture squad of three, which picks three up. Red on the build before (runs
  `20261209T174418Z` US, `174256Z` Wehrmacht, `174542Z` Panzer Elite, `174856Z` British: every crew,
  officer, gun crew, team and capture squad took none); green after (`182153Z` British, `182326Z` US,
  `182513Z` Wehrmacht, `182702Z` Panzer Elite: 18, 18, 18 and 16 checks), and in its final form
  (two more Blitzkrieg teams, the 82nd's M1919A4 and the British 2-inch mortar, a close-up of every
  squad, the weapons laid beside the men, the fixed south-western start): `20261209T200059Z` US (20),
  `200246Z` Wehrmacht (18), `200421Z` Panzer Elite (16), `200554Z` British (20), no failure.
- Regressions on the build: `squad_weapons_capacity` (US `20261209T184856Z`, Wehrmacht `185735Z`,
  Panzer Elite `190620Z`, British `191547Z`), `ui_squad_weapons` (`185230Z`, `190057Z`, `190934Z`,
  `191941Z`), `crew_flight` (`185347Z`, `190216Z`, `191108Z`, `192107Z`), `held_heavy_machine_guns`
  (`185510Z`, `190347Z`, `191304Z`, `192244Z`), `sniper_spotter` (`192517Z`, 63 checks) and
  `blitzkrieg_weapons` US with its posted clicks (83 checks): no failure. `squad_weapons_drop` failed
  its first type for the Panzer Elite and the British from the south-western start, the other weapon
  laid 7 m off behind a fence (runs `190745Z`, `191747Z`, `193637Z`, `194124Z`; from the other start
  it passed, `193931Z`); nothing of those squads, their animators or the drop rule had changed. The
  case now lays the weapons beside the men from the fixed start: 64 checks for every army
  (`195254Z` Panzer Elite, `195443Z` British, `195652Z` US, `195907Z` Wehrmacht).
- Measured on the way: the British 3-inch mortar section, given two slots, took none of five PIATs 3 m
  away in 40 s (run `20261209T180733Z`): its gun is `tp_stationary`, the stationary rule above.
  Blitzkrieg's 4.2-inch mortar team took three in the case's first layout, where some of its PIATs lay
  out of reach, and four of six within 10 s in the open (`probe_mortar_pickup`, run
  `20261209T182007Z`); the case's squads now stand three to a row.
- The engine makes no medic squad from a script outside an Aid Station (their men are medic entities
  under a medic cap; `Util_CreateSquads` made none, run `20261209T172430Z`), so the case does not make
  them; their files stay stock, which `build-squad-weapons.js --check` holds (they are out of scope).
- A carried machine gun whose crew was killed in one step lay on the ground in some runs and was gone
  in others (the US .30 cal and the MG42, runs `20261209T173455Z`, `173808Z`, `173944Z`); a towed gun
  stays (as [crew-flight.md](crew-flight.md) found), so the case captures a PaK 38.

### The AI's pick-up tactic (found 2026-12-10)

- **Defect.** A squad's AI pick-up tactic names a tactic filter (`squad_ai_ext` `pickup_tactic`
  `tactic_filter`), which the AI player calls by name. In the stock data and Blitzkrieg's, every squad
  that names `TacticFilter_TrivialReject` cannot pick up (stock 56 of 56, Blitzkrieg 117 and 126), every
  squad that can names `TacticFilter_TrivialAccept` (stock 111 of 111, Blitzkrieg 91 and 70), and no
  stock or Blitzkrieg AI script defines `TacticFilter_TrivialReject`: their AI never asks it. The layer
  above gave `can_pick_up` to 16 squads that name it, the towed guns' crews of the US and the British
  (the 37, 57 and 76 mm anti-tank guns, the 75 and 105 mm howitzers, the 6-pounder, the 25-pounder,
  the towed anti-tank gun, the 1897 75 mm, the commandos' captured guns). An AI that owned one stopped
  at once ("Fatal AI Error - Execution Paused"; the AI log: "ERROR - Player 1001 AITactic AIPickUpTactic
  failed to call filter TacticFilter_TrivialReject"): `blitzkrieg_vehicles`, runs `20261209T224054Z` and
  `230253Z`, and `ai_crew_pickup` (new), run `20261209T230934Z`, at the second the AI's 57 mm gun was
  made, before any weapon lay near it.
- **Fix.** Hedgefire's AI defines the filter as the counterpart of the stock
  `TacticFilter_TrivialAccept`: it returns false (`Data/ai/hedgefire_tactics.ai`, written by hand,
  imported by the mod's `default.ai`, `config/ai-scripts.json`). The AI keeps its gun crews from picking
  up, as before the layer; a player's crews pick up (kept by the owner on 2026-12-10, against letting
  the AI's gun crews pick up as a player's do). The reference check no longer passes a name because
  a stock attribute file names it ([blitzkrieg-architecture.md](blitzkrieg-architecture.md#copying-from-blitzkrieg),
  rule 12): it refused `TacticFilter_TrivialReject` before the module and passes with it.
- **Verified:** `ai_crew_pickup` (the US AI's 57 mm gun beside its start, 30 s alone, then three
  bazookas laid beside its crew and 60 s more) was red before the module (run `20261209T230934Z`, the
  error at the second the gun was made) and green after (`231341Z`, `231558Z`, and `231805Z` in its final
  form: 4 checks, no AI log written). The AI drove the gun off at once (43 m away 15 s after the weapons
  were laid), so the case shows the AI playing on, not its crews' choice.

### Crews at their gun (found and fixed 2026-12-16)

The owner's report in the `squad_weapons` scene: the US 57 mm gun "hangs" once its crew picks weapons up.

**Cause** (read in the engine, confirmed in game). The engine hands a squad's weapon to the first member of
the squad without one, and a gun is a member of its crew's squad. So the first bazooka went to the gun itself,
in place of its own weapon, and the next two to the gunner and the loader; the free third man got none.
The crew's places and poses follow the gun's weapon: the two stood beside the gun with empty hands, and after
an attack order walked up to 17 m away from it. No stock or Blitzkrieg crew can pick a weapon up, so their
game never meets this. `probe_gun_crew_control` shows it: of six guns in a row only the two whose
squads hold weapons break, whoever holds them; what did not matter was the weapon's kind and flags, the
moment it was given and the men's animator states.

**Fix.**

- *Engine module, version 7* (`scripts/templates/crew-weapons.asm`): neither a gun nor a man serving one counts
  as free. The weapons go to the crew's other men; what is left waits in the squad, as the engine lets a
  squad's spare weapons wait for men who join. A man who takes a place at the gun hands his weapon back, one
  who leaves it takes a waiting one. So a PaK 40's five men hold five: three carry them, two wait.
- *The gun set up again* (`scripts/templates/squad-weapons.scar`, `Hedgefire_SquadWeapons_SetUp`): a crew
  puts a towed gun on the move to pick a weapon up, and the engine's pick-up ends without setting it up, as a
  move does. Once the squad holds more weapons from the ground than before and has stood without an order for
  1 s, its gun is ordered to where it stands, facing as it does (`probe_gun_crew_pick`).

**The rule's own fault** (the owner's report in the `blitzkrieg_vehicles` scene the same day, fixed the same
day): the game froze with a fatal SCAR error, "No Squad state Active", as the Motor Pool released a 57 mm gun.
The rule counted every item a squad holds, and the US ammunition truck (`abilities/weapon_supply`,
`slot_item/weapon_support`) gives every own infantry squad within 20 m items without a weapon, also a squad
still inside its building. So the rule took the new gun for one whose crew had picked a weapon up and asked for
its orders, which a squad in its building does not have; a gun on the field was ordered to set up whenever such
a truck came by. Now only what a thing on the ground gives counts (`picked`, read by the builder from every
`slotitem_ext`), and a squad without a state is left for a later pass. `gun_crew_production` has the AI's Motor
Pool make the gun between three such trucks: the same error on the build before (run `20261216T181524Z`), no
failure since (`20261216T182154Z`), and `gun_crew_weapons` again without one (US `20261216T182341Z`).

**Verified** with `gun_crew_weapons`, each gun beside one whose crew picked nothing up. Red on the build before
(US: not set up again, crew 6.1 and 4.7 m off while firing, 10.2 and 13.5 m after the move); no failure since:
US `20261216T161130Z`, Wehrmacht `20261216T155754Z`, Panzer Elite `20261216T160036Z`, British
`20261216T160826Z` (their 17-pounder never moves: stock `speed_max` 0). Every capture read: two men at the
breech, the machine gunner kneeling at his gun, the others with their weapons. A man who serves the gun killed:
one with a weapon takes his place and the squad keeps all three; the gun destroyed: no error.
`squad_weapons_crews` US `20261216T161406Z`: no failure. Tools: `squad_weapons_capacity` red before (US: the
minesweeper sold to three men with three flamethrowers), no failure since, US `20261216T155502Z` and the Wehrmacht.
Not run: a saved game loaded with such a crew (the load hands the weapons out again by the same search).

## How the stock game holds weapons (measured)

Probes in `tests/runtime/cases/`, stock data, 2026-12-01:

| Probe (run) | Case | Result |
| --- | --- | --- |
| `probe_weapon_slots` (`20261201T104902Z`) | Three riflemen with five free slots are given five bazookas with `Squad_GiveSlotItem` | Three: this SCAR call gives only to a soldier without an item |
| `probe_weapon_slots` (`20261201T105059Z`) | Four Grenadiers (4 slots; a Panzerschreck takes 2) pick up four Panzerschrecks | Two: **the item slots** |
| `probe_squad_weapons_queue` (`20261201T121917Z`) | Three Volksgrenadiers (5 slots) pick up five bazookas | Five: pick-up is limited by the slots only |
| `probe_squad_weapons_engine` (`20261201T121330Z`), `probe_squad_weapons_queue` | Two Volksgrenadiers buy the MP40 package (+5); three men join; one dies | Five MP40s after the purchase, after the three joined and after the death: **weapons belong to the squad**, its men wield them, spare ones wait for men who join |
| `probe_squad_weapons_engine` | Grenadiers whose slots are full order the Panzerschreck package | Refused, nothing paid (`validate_actions`) |
| `probe_squad_weapons_fit` (`20261201T122604Z`) | The same Grenadiers selected | The weapon package buttons are gone from the panel while the slots are full |
| `probe_squad_weapons_fit` (`20261201T122404Z`) | Tommies with four Brens and one free slot buy the Bren package (+2) | Sold (75 munitions) and gives one Bren |
| `probe_squad_weapons_engine` | Three Volksgrenadiers are given a minesweeper (2 slots) and three bazookas | All four: a tool takes no man |
| `probe_squad_weapons_engine` | `SCMD_SlotItemRemove` | Removes every item of the squad within the same call, and places nothing on the ground |
| `probe_squad_weapons_engine`, `probe_squad_weapons_queue` | `GE_AbilityExecuted` registered on a squad (`Rule_AddSquadEvent`), abilities run with `Cmd_Ability` | Fires for a targeted ability (grenade), not for a timed one without a target (medical kit, the stock drop ability); `Squad_IsDoingAbility` reports the running kit |
| `probe_squad_weapons_engine` | SCAR functions | `Squad_GetGameID` returns a number; `SGroup_ContainsSquad` takes a squad id, not a squad |
| `probe_squad_weapons_remove` (`20261201T123613Z`) | A throwaway squad ability with `upgrade_action/slot_item_remove` (bazooka) in its own start actions, run with `Cmd_Ability` | Removes one bazooka at once; with `fire_and_forget` false the bazooka comes back when the ability ends |
| `probe_squad_weapons_remove` (`20261201T123903Z`) | The same with `fire_and_forget` true: three removals in the start actions; seven inside a `requirement_action`; and `ability_action/upgrade_add` of `upgrade/ability_lock_out` | Three bazookas gone at once and for good, the BAR kept; the wrapped seven took all four, spares included, one tick later; the mark is added, `Squad_RemoveUpgrade` takes it away, the next run adds it again; `Squad_GetSlotItemAt` returns numbers that do not equal `BP_GetSlotItemBlueprint` values |

So the only stock limit is the item slots (`squad_item_slot_ext.num_slots` against each item's
`slot_item_bag.slot_size`), and the weapon packages add purchase caps (`local_max_limit`, a free-slot
requirement, a requirement on how many of the item the squad owns).

## Approaches considered

- **Capacity.** Chosen: every infantry squad's slots equal its full strength and every weapon takes
  one slot, so the engine's own slot check holds one weapon per man everywhere (pick-up, purchase).
  Rejected: many slots plus a data gate on purchases, which cannot limit pick-ups (they are limited
  by the slots only) and would give the two paths different rules.
- **Repeat purchases.** Chosen: the packages lose their caps and the engine's slot check ends them;
  the three packages that also change the squad take their repeats through a companion upgrade.
  Rejected: repeating those three as they are, which would stack their modifiers.
- **Drop.** Chosen: the button leaves an order mark (a marker upgrade, Blitzkrieg pattern 3); a SCAR
  rule that sees the mark counts the squad's weapons of the type, removes exactly those with a hidden
  ability of `fire_and_forget` `upgrade_action/slot_item_remove` actions (the action Blitzkrieg runs
  in an ability's self actions; measured), and only then places the ground weapons, as the stock
  game's own drop places them (`villersbocage_b_mechanics.scar`: the item's ground entity,
  `Util_CreateEntities`), and removes the mark. Nothing is lost or doubled: a removal that does not
  happen leaves the mark for the next pass and places nothing. Rejected: listening to
  `GE_AbilityExecuted`, which does not fire for a button without a target (measured); removing
  everything with `SCMD_SlotItemRemove` and giving the rest back, which loses the spare weapons
  beyond the men alive (`Squad_GiveSlotItem` gives one per soldier, measured); the button removing
  its type itself, which leaves the rule to guess the count from its previous pass;
  `ability_action/spawn_entity`, which takes no offset, so several weapons would lie in one spot
  (corrected 2026-12-02: this line said that neither the stock data nor Blitzkrieg uses the action;
  the stock data uses it for mines, booby traps and smoke, Blitzkrieg also for the ground weapons of
  its supply crates, see [`weapon-production.md`](weapon-production.md#what-exists-stock-data-and-blitzkrieg-read-2026-12-02)).
- **Buttons.** Chosen: two cells per squad, one for anti-tank weapons and one for machine guns; each
  type's button shows only while the squad holds that type. Rejected: a submenu (Blitzkrieg pattern 3
  in [`blitzkrieg-architecture.md`](blitzkrieg-architecture.md)), which needs a gate on every
  ability of every infantry squad.

## 1. Capacity

- Every infantry squad that can pick items up (`squad_item_slot_ext.can_pick_up` true, `num_slots`
  above 0) gets `num_slots` = its full strength: the `max` of its loadout rows that name a soldier
  (Riflemen and Airborne 6, Grenadiers 4, Panzer Grenadiers 3, Tommies 5, US Engineers 3, Pioneers
  2). These are 79 squad blueprints, 36 of them multiplayer; campaign blueprints are included. Since
  2026-12-09 every squad of men picks up and gets the same count, crews and officers included
  ([As built (2026-12-09)](#as-built-2026-12-09)).
  Veterancy's rank 5 soldier adds no slot (decision; `capacity.veterancy_soldier` false in
  `config/squad-weapons.json`).
- Every weapon item (a squad slot item whose `slot_item_bag` has a weapon) takes one slot
  (`slot_size` 1; stock 1, 2 or 4), and so does every tool (minesweepers, demolition charges, the
  British expert wrench; `capacity.tool_slot_size`) since 2026-12-16: three engineers hold three pieces
  of gear, a minesweeper among them or not (the owner; until then tools took none, his decision of
  2026-12-01). Once every man has one, the engine takes the purchase buttons away. Garrison repair's
  marker item keeps `slot_size` 0.
- The squad change is a layer, `scripts/lib/squad-weapons.js`, which every build that writes a squad
  file applies, as it applies the veterancy layer; the feature's own build writes the other squads
  and the item files.

## 2. Repeat purchases

A weapon package is a squad upgrade that gives an infantry squad a weapon. The multiplayer weapon
packages (the build finds them in every squad's upgrade list, campaign squads included):

| Package (`upgrade/...`) | Squads | Gives | Stock cap |
| --- | --- | --- | --- |
| `allies/items/allies_paratrooper_anti_tank_package` | Airborne | 2 recoilless rifles | once |
| `allies/items/allies_rifle_squad_anti_infantry_package` | Rangers | 4 Thompsons | once |
| `allies/items/allies_m2_flamethrower` | US Engineers | 1 flamethrower | flamethrowers owned (`required_slot_item`, `max_owned` 1); slots |
| `allies_cw/items/commonwealth_sgt_bren_package` | Tommies | 2 Brens | once; one package of three |
| `allies_cw/items/commonwealth_sgt_rifle_grenade` | Tommies | 2 rifle grenades | once; one package of three |
| `allies_cw/items/commonwealth_sgt_recon_team` | Tommies | 1 sharpshooter rifle | once; one package of three |
| `allies_cw/items/commonwealth_sgt_piat_package` | Royal Engineers, Sappers, vehicle crew | 2 PIATs | once; not with demolitions |
| `axis/items/axis_squad_item_panzerschreck` | Grenadiers, Stormtroopers | 1 Panzerschreck | slots |
| `axis/items/axis_squad_item_mg42` | Grenadiers | 1 MG42 | slots |
| `axis/items/axis_squad_item_mp44` | Stormtroopers | 2 MP44s | twice |
| `axis/items/axis_squad_item_volksgrenadier_smg` | Volksgrenadiers | 5 MP40s | slots |
| `axis/items/axis_flammenwerfer42_flamethrower` | Pioneers | 1 flamethrower | flamethrowers owned (`required_slot_item`, `max_owned` 1); slots |
| `axis_pe/items/panzer_elite_squad_anti_tank_package` | Panzer Grenadiers | 1 Panzerschreck | once; 4 free slots; one role |
| `axis_pe/items/panzer_elite_squad_mp44_package` | Panzer Grenadiers | 4 MP44s | once; 4 free slots; one role |
| `axis_pe/items/panzer_elite_squad_g43_package` | Panzer Grenadiers | 2 G43s | 4 free slots; one role |
| `axis_pe/items/panzer_elite_falschirmjager_fg42_package` | Fallschirmjäger | 4 FG42s | 4 free slots |

- **The caps go.** `local_max_limit` becomes 0, and the free-slot requirement and the requirement on
  how many of the item the squad owns become `required_none`. Price, time, icon and every other stock
  requirement stay: tech level, supply, doctrine, Panzer Elite's one role per squad (anti-tank, MP44
  or G43), the Royal Engineers' PIATs or demolitions, and the Tommies' one package of three.
- **The engine ends them.** A package is sold while at least one of its weapons fits the squad's
  slots and gives what fits; with no free slot its button is gone, as in the stock game (measured).
- **Three packages also change the squad.** The US Engineers' flamethrower (suppression received
  x1.5), the Royal Engineers' PIATs (range x0.8 on the first hardpoint, and an ability swap) and the
  Tommies' sharpshooter (sight, camouflage detection and weapon handling). For these three the first
  purchase is the stock package; each further purchase is a companion upgrade,
  `hedgefire_<package>_more`, with the same name, icon, price and button position, that gives only
  the weapons and shows once the squad owns the package (patterns 1 and 2 of
  [`blitzkrieg-architecture.md`](blitzkrieg-architecture.md)).
- **Tool packages** (the two minesweepers, the British demolitions and expert engineer) stay one per
  squad: the Pioneers' minesweeper, which only the slots held to one (`local_max_limit` 0), gets
  `local_max_limit` 1.
- **The British one package of three** (Tommies: Brens, rifle grenades or the sharpshooter; Royal
  Engineers, Sappers and vehicle crews: expert engineer, PIATs or demolitions) is the squads'
  `number_of_slots` 1 in the stock game, which a repeat purchase or a companion could run into. These
  squads get `number_of_slots` -1, and each package of a group gets a `required_squad_upgrade` with
  `is_present` false for each other package of its group (reason `usage_and_display`), the way the
  stock Panzer Elite packages keep one role.
- **A stock package with a companion** gets one requirement more: itself absent (`required_squad_upgrade`
  of its own file, `is_present` false, reason `usage_and_display`), so it leaves the panel once bought
  and its companion, which needs it present, takes its place.
- **US Riflemen** keep their two player-wide upgrades (`allies/weapon_package_bar`,
  `weapon_package_bazooka`, two of each for every rifle squad) and arm their other men by picking
  weapons up (decision).
- **The skirmish AI** is unchanged (decision). It buys the same packages and may now buy them more
  often; it does not use the drop buttons, which carry no AI data.

## 3. Drop

**Weapon types.** The weapons that can lie on the ground (a slot item with a `drop_item_entity`),
each type with every slot item that is the same weapon:

| Type | Role | Slot items | Ground entity |
| --- | --- | --- | --- |
| Bazooka | anti-tank | `allies_m9bazooka` | `allied_m9bazooka_item` |
| Recoilless rifle | anti-tank | `allies_m18_recoilless_rifle`, `la_fiere_allies_m18_recoilless_rifle` | `allied_m18_recoilless_rifle_item` |
| Panzerschreck | anti-tank | `axis_panzerschreck`, `axis_panzerschreck_knights_cross`, `trun_axis_panzerschreck` | `axis_panzerschreck_item` |
| | | `panzer_elite_panzerschreck`, `panzer_elite_panzerschreck_dropped`, `panzer_elite_panzerschreck_no_slot` | `axis_pe_panzerschreck_item_dropped` |
| PIAT | anti-tank | `commonwealth_piat`, `villers_bocage_piat` | `commonwealth_piat_item` |
| Boys anti-tank rifle | anti-tank | `commonwealth_boys_at_rifle` | `allied_boys_at_rifle_item` (its stock model is missing, so it showed a "Missing RGM" cube until weapon production gave it a model: [`weapon-production.md`](weapon-production.md#4-new-ground-versions)) |
| BAR | machine gun | `allies_m1918_bar` | `allied_m1918_bar_item` |
| M1919 | machine gun | `allies_m1919_lmg_item` | `allied_m1919_lmg_item` |
| .50 cal | machine gun | `allies_50cal_hmg_squad_item` | `allied_50cal_hmg_squad_item` |
| MG42 | machine gun | `axis_mg42`, `axis_mg42_hmg_item` | `axis_mg42_item`, `axis_mg42_hmg_item` |
| Bren | machine gun | `commonwealth_bren_mark_2` | `commonwealth_bren_item` |
| M6A3C bazooka | anti-tank | `allies_m9bazooka_m6a3c` | `allied_m9bazooka_m6a3c_item` |
| Granatbüchse 39 | anti-tank | `axis_grb39` | `hedgefire_grb39_item` |
| Panzerbüchse 39 | anti-tank | `axis_pzb39` | `hedgefire_pzb39_item` |
| M1919A6 | machine gun | `allies_m1919a6_lmg_item` | `allied_m1919a6_item` |
| M1941 Johnson | machine gun | `allies_m1941_lmg_item` | `allied_m1941_item` |
| MG34 | machine gun | `axis_mg34` | `axis_mg34_item` |

The last six are Blitzkrieg's hand-held weapons that can lie on the ground
([blitzkrieg-weapons.md](blitzkrieg-weapons.md#built-the-hand-held-weapons-2026-12-06)): their items
are the copies in the mod source, which this build reads from there; the anti-tank rifles lie as the
shops' ground versions. The M12 shotgun, the M3, the Sten, the StG44 and the scoped G43 have no ground
entity and no button, as the stock submachine guns.

No stock squad buys the M1919 or the .50 cal squad gun, and only campaign squads buy the MG42 HMG
item; a squad that picks one up can still drop it. The Panzerfaust also has a ground entity but is
a single-shot item, and the instant-use pick-ups (fuel, ammunition, rations, cigarettes) are not
weapons; neither gets a button. Weapons without a ground entity (Thompson, MP40, MP44, G43, FG42,
flamethrowers, rifle grenades, the sharpshooter rifle) get no button (decision).

**Buttons.** Per type, one ability `hedgefire_drop_<type>_<cell>` for each cell its role uses
(template: the stock drop ability `abilities/sp/villers_bocage_drop_weapons`): timed, no cost, no
recharge, a squad caster, not usable inside a hold. It shows only while the squad holds the type: a
`required_slot_item` per slot item of the type, joined by `required_binary_expr` "or", reason
`usage_and_display` (Blitzkrieg pattern 2). Its one start action adds the type's order mark,
`upgrade/hedgefire_drop_order_<type>`, a copy of the stock marker `upgrade/ability_lock_out` (no
action, no requirement, no button; pattern 3).

**Removal.** Per slot item of a drop type, a hidden ability `hedgefire_drop_remove_<item>` (no
button, no requirement, usable inside a hold) whose six start actions are `fire_and_forget`
`upgrade_action/slot_item_remove` of that item: each run removes up to six, at once (measured).

**Cells.** Each squad gets one anti-tank cell and one machine-gun cell among the cells its other
buttons leave free; since 2026-12-22 the infantry whose card Blitzkrieg's orders fill has its cells set by hand
(`drop_cells` in `config/command-cards.json`, mostly 12 for both), on the first page of the card. The fixed squad controls take cells 1 to 6, and 10 on squads that can plant
demolitions (stock `Data/game/taskbar.lua`); the card also shows the abilities of the squad's
soldiers (the riflemen's grenade at 9 and sticky bomb at 10, seen in game). An ability without a
display requirement always shows (greyed while it cannot be used), so its cell is taken; one with a
display requirement shows only when its condition holds, so its cell is used only when no free one
is left (the Panzer Grenadiers' 8, 10 and 11, empty in game). Preference: anti-tank 9, then 7, 11,
12; machine gun 12, then 7, 11, 10. In multiplayer that gives 7 and 12 to most line infantry, 11 and
12 to the engineers (Pioneers, US and Royal Engineers, Sappers, vehicle crews), 9 and 7 to Panzer
Grenadiers and Tankbusters, 7 and 11 to the Fallschirmjäger. Five campaign squads whose buttons
fill the card keep the capacity but get no Drop button for one role or both (listed in
`reports/squad-weapons-verification.json`). A squad that holds two types of one role at once shows
their buttons in the same cell.

**The rule.** `hedgefire_squad_weapons.scar`, imported by the mod's `scarutil.scar` beside the two
existing rules, its body run under `pcall`, every 0.25 s:

1. For each squad of each player that holds an item, it looks for the order mark of every drop type
   (`Squad_HasUpgrade`).
2. For a marked type it counts the squad's slot items of the type (`Squad_GetNumSlotItem`), runs
   each held item's removal ability (`Cmd_Ability`) until none is left, at most four runs per item.
3. When the type is gone, it places one ground entity per removed weapon on a ring around the squad
   (2 m, then 4 m past eight), at fixed offsets with no random numbers, so every machine of a LAN
   game places them alike, and removes the mark (`Squad_RemoveUpgrade`). When some are left, it
   places nothing and keeps the mark for the next pass.

The ground entities belong to the world (`Util_CreateEntities(nil, ...)`, as the stock drop
creates them), so any squad can pick them up (measured: Grenadiers picked up such Panzerschrecks).

## 4. Icons and strings

- **Icons.** One per type, in the family of the stock drop icon
  (`abilities/ability_axis_squad_drop_weapon`: a weapon render without background, the tan drop
  badge on its dark plate in the top right). Codex redraws each weapon from its stock upgrade render
  (same weapon, angle and finish; transparent background; top right empty), the pipeline of the
  Replacement Depot icons; the stock drop badge (pixels 36 to 59 by 0 to 30 of the stock icon) is laid
  over it pixel for pixel, and the stock drop icon is the RGT template (64 x 64, its DXT form). The
  stock upgrade renders cannot be reused as they are: the bazooka and PIAT ones have a fire
  background, and their blue badge has another footprint than the drop badge (measured). Masters in
  `design/hedgefire/squad-weapons/`, RGT exports in `Data/art/ui/ingame/abilities/`.
- **Strings**, in a new range 19020400 to 19020499: per type "Drop <type, plural>" and "Puts every
  <type> the squad holds on the ground beside it, where any squad can pick it up."

## Measured before the build relies on it

The removal and the mark were measured (above). The feature's own cases of the
[runtime harness](runtime-testing.md) measure the rest first:

1. That a companion upgrade takes the stock package's button once the package is bought.
2. Of two shown abilities in one cell, which one the card shows.
3. That a Drop button does nothing for a squad inside a hold (`enable_in_hold` false, as the stock
   drop ability), also when run with `Cmd_Ability`.

## Verification

- `squad_weapons_capacity`, all four armies: squads pick up weapons up to their full strength (four
  Grenadiers take four Panzerschrecks, not five); packages repeat until the squad is full, then their
  button is gone; a last purchase gives what fits; companion purchases leave the squad's modifiers as
  one purchase left them; Panzer Elite's one role and the Tommies' one package of three still hold;
  engineers with a flamethrower each cannot buy a minesweeper, others with one hold a flamethrower for
  each man but one, and a second minesweeper cannot be bought.
- `squad_weapons_drop`, every type: the type's weapons, spares included, land on the ground as its
  ground entities; the squad keeps its other weapons; an enemy squad picks the dropped weapons up; no
  button works inside a hold.
- `ui_squad_weapons`: screenshots of each army's cards with drop buttons in their cells and their
  icons, and of a full squad's panel.
- One AI-against-AI skirmish of several minutes: what each AI buys and holds, recorded in the
  feature's results (decision: watched, not changed).
- The start-up check, and the regression cases of veterancy, garrison repair and base reinforcement.
- Campaign: one mission start with a squad that holds weapons. LAN: by hand.

## Verified (2026-12-01)

Every case ran against the deployed mod, Skirmish on `2p_argentan_crossroads`, the opponent's AI
off unless stated; run ids are folders under `reports/runtime/`.

- **Drop** (`squad_weapons_drop`, 64 checks each, no failure): US `20261201T144921Z`, Wehrmacht
  `20261201T145316Z`, Panzer Elite `20261201T145722Z`, British `20261201T150135Z`. For every one of
  the ten types, a squad holding three of the type and one weapon of the other role, with more
  weapons than men, pressed its Drop button: the type was gone, spares included; the other weapon
  stayed; three ground weapons of the type lay within 6 m; the order mark was gone. An enemy squad
  picked the first three up. A squad inside a house kept its weapon when its Drop button ran
  (measurement 3). Before the build the case failed at its first Drop (`20261201T125624Z`).
- **Capacity, before the correction below** (`squad_weapons_capacity`, no failure): US `20261201T132524Z` (Riflemen picked up 7
  of 9 bazookas; Airborne bought recoilless rifles in four purchases to 7, then were refused; US
  Engineers held a minesweeper and 4 flamethrowers and could not buy a second minesweeper),
  Wehrmacht `20261201T135728Z` (Grenadiers 5 Panzerschrecks picked up and 5 bought; Pioneers a
  minesweeper and 3 flamethrowers), Panzer Elite `20261201T133812Z` (4 and 4; no MP44s after
  Panzerschrecks), British `20261201T134203Z` (5 PIATs picked up; Brens in purchases of 2, 2 and 1
  to 5; no rifle grenades after Brens; the sharpshooter's companion gave a second rifle and left
  the sight at 50 m). Before the build the case failed 4 checks (`20261201T125730Z`); with the
  defect put back (weapons 2 slots, no veterancy soldier) it failed 4 again (`20261201T134714Z`),
  and passed once restored.
- **Cards** (`ui_squad_weapons`, captures read): US `20261201T145152Z`, Wehrmacht
  `20261201T145608Z`, Panzer Elite `20261201T145951Z`, British `20261201T150354Z`. Both Drop buttons
  show in their cells with their icons, beside the soldiers' own buttons (the riflemen's grenade and
  sticky bomb at 9 and 10). With two anti-tank types the shared cell shows one of them (the
  Panzerschreck for the US, Panzer Elite and British squads, the bazooka for the Wehrmacht's), the
  other once the first is dropped (measurement 2). A full squad's package buttons are gone. After
  the sharpshooter the Tommies' panel shows its companion in the package's place and no Bren or
  rifle grenade button (measurement 1).
- **Regression** (before the cell fix of commit `7aa0d84`, which changed only which Drop variant a
  squad lists; every build's `--check` passed after it): `garrison_repair` 46 checks
  (`20261201T141012Z`), `garrison_repair_armies` Wehrmacht 52 (`20261201T141251Z`), Panzer Elite 54
  (`20261201T141557Z`), British 18 (`20261201T141912Z`), `base_reinforcement_hold` 35
  (`20261201T142101Z`), `base_reinforcement_hq` 26 (`20261201T142543Z`), `veterancy_five_ranks` US 24
  (`20261201T142942Z`), no failure.
- **Start-up** (`--boots 20`, the final build deployed): 20 clean starts, no crash
  (`20261201T174559Z-boots`). This feature changes no building file.
- **AI game** (`ai_squad_weapons`, run `20261201T150630Z`): the Wehrmacht tester's side handed to
  the AI (`AI_Enable` raised nothing, but that side held no weapon all game, so it most likely did
  not play; confirmed on 2026-12-03: `AI_Enable` gives a person's side no AI, `probe_ai_state` in
  [weapon-production.md](weapon-production.md#measured-2026-12-03)) against the stock US AI. Eleven game minutes were recorded before the run's wall-clock
  limit: the US AI armed one Engineer squad (one item from minute 9, two at minute 11) and bought no
  other weapon package. No repeated purchases in that time; a longer game, or one against a person,
  may differ.
- **Capacity correction** (the owner's decision above; every result before it counted veterancy's
  soldier). `squad_weapons_capacity` now reads the men of each fresh squad and expects exactly one
  weapon per man. Against the build before the correction it failed 4 checks
  (`20261201T191925Z-squad_weapons_capacity`: 7 weapons held by 6 Riflemen, 7 bought by 6 Airborne,
  4 flamethrowers by 3 Engineers). After it, no failure: US `20261201T192958Z` (6 of 8 bazookas by
  6 men; Airborne 6 in 3 purchases, then refused; Engineers a minesweeper and 3 flamethrowers),
  Wehrmacht `20261201T193846Z` (4 picked up, 4 bought; Pioneers a minesweeper and 2 flamethrowers),
  Panzer Elite `20261201T194740Z` (3 and 3; no MP44s after Panzerschrecks), British
  `20261201T195409Z` (5 and 5; the sharpshooter's companion as before). `squad_weapons_drop`, its
  Panzer Grenadiers now carrying two of each type beside the other weapon to fit their three slots:
  `20261201T193512Z`, `20261201T194336Z`, `20261201T195036Z`, `20261201T195751Z`, 64 checks each, no
  failure. Start-up: 20 clean starts (`20261201T200121Z-boots`). One stock squad starts with more
  weapons than men: Panzer Elite's anti-infantry Tank Busters (3 men, an MP44 package of 4 applied at
  spawn), which now start with 3 MP44s; the Panzer Grenadiers' MP44 package of 4 gives 3 for the
  same reason (`probe_squad_weapons_spawn_fit`, run `20261201T201058Z`).

## Manual test scene

A prepared skirmish for testing by hand, one scene for all four armies
(`tests/runtime/play/squad_weapons.scar`):

```powershell
python scripts/run-runtime-test.py --play squad_weapons --race allies --enemy-race axis
python scripts/run-runtime-test.py --play squad_weapons --race axis --enemy-race allies
python scripts/run-runtime-test.py --play squad_weapons --race axis_panzer_elite --enemy-race allies
python scripts/run-runtime-test.py --play squad_weapons --race allies_commonwealth --enemy-race axis
```

Plenty of resources, the map revealed, the opponent's AI off, the research the army's packages need,
and beside the HQ: a line squad with its army's anti-tank weapon lying beside it, two more than its
slots; three machine guns; a second line squad; two buyers; a house about 70 m out.

| Army | Line squad (slots) | Lying | Buyers: what repeats |
| --- | --- | --- | --- |
| US | Riflemen (6) | 8 bazookas, 3 BARs | Airborne: recoilless rifles 2 per purchase to 6. Engineers: one minesweeper; a flamethrower, then its companion to 3 |
| Wehrmacht | Grenadiers (4) | 6 Panzerschrecks, 3 MG42s | Grenadiers: Panzerschrecks or MG42s, 1 per purchase, to 4. Pioneers: one minesweeper; flamethrowers to 2 |
| Panzer Elite | Panzer Grenadiers (3) | 5 Panzerschrecks, 3 MG42s | Panzer Grenadiers twice: Panzerschrecks 1 per purchase to 3, or G43s (2, then what fits) or MP44s (what fits of 4); one role per squad |
| British | Tommies (5) | 7 PIATs, 3 Brens | Tommies: Brens 2, 2, 1 to 5; one package of three. Sappers: PIATs 2, then their companion, to 4; one package of three |

To try: pick the pile up (the squad takes as many as its slots, the rest stays); press a Drop button
(the weapons of that type land around the squad) and pick them up with the second squad; buy a
package until its button is gone; take a squad with a weapon into the house and press Drop (nothing
happens). Since 2026-12-09 the scene also sets out, 55 m out, the army's machine gun team, a towed
anti-tank gun and an officer squad (the British: Blitzkrieg's 4.2-inch mortar team), each with four
of the army's anti-tank weapon lying beside it, and further out (110 m) an enemy PaK 38 whose crew is
killed as the scene starts, leaving its gun to capture with a line squad: the crews and the officer take one
weapon per man, and so does the capture crew from the three lying beside the gun. Checked as a temporary case for each army (the scene sets up, the line squad picks up one
weapon per man and drops them, every buyer's first purchase is accepted): runs `20261201T193725Z`,
`20261201T194613Z`, `20261201T195249Z`, `20261201T195955Z`, after the capacity correction, no
failure. The owner played it with the US on 2026-12-01; the capacity correction came from that game.
After the correction the owner played it with the US again on 2026-12-02 (6.6 minutes, closed
normally) and confirmed the capacity is right.

## Calls made here (the owner may change them)

1. Changed by the owner on 2026-12-01: full strength no longer includes veterancy's extra soldier
   ([Decisions](#decisions-user-2026-12-01)).
2. The three packages that change the squad repeat through companions. If wrong: a list in the
   configuration.
3. Cells: the preference lists, and the taken and conditional cells, above. If wrong: the preference
   lists in the configuration.
4. Ground weapons land on a 2 m ring around the squad.
5. The Panzerschreck's Wehrmacht and Panzer Elite variants share one button and icon; each lands as
   its own stock ground entity. The MG42 and its campaign HMG item likewise.
6. The stock "minesweeper or flamethrower" limit of US Engineers and Pioneers is gone (decision "free
   combination"); since 2026-12-16 a tool takes a man's slot like a weapon.
7. Icons: OpenAI's moderation refused the recoilless rifle and the M1919 twice each and the house
   image server was off, so the recoilless rifle's icon is the stock upgrade render with its blue
   badge removed, and the M1919 shared the .50 cal render until 2026-12-16; since then it has its own,
   rendered from its model (`scripts/render-weapon-master.py`). If wrong: a new master, then
   `scripts/export-drop-icons.py`. On 2026-12-06 it refused the M6A3C
   bazooka twice and the Granatbüchse 39 three times (once as an edit of the Panzerbüchse's master),
   again with the house image server off: the M6A3C shares the bazooka's master (the same launcher),
   the Granatbüchse uses Blitzkrieg's small render of it (until 2026-12-16 the Panzerbüchse's master).
   Each master's `.json` says so (`shared_with`, `why`).
8. Five campaign squads whose buttons fill the card (`squads_without_a_drop_cell` in the report)
   have no Drop button for one role or both.
