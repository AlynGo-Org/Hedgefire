# Base reinforcement

Two changes to how squads get their losses replaced, for all four armies:

1. **Automatic reinforcement at the HQ.** A new HQ upgrade, *Replacement Depot*: once researched,
   any squad that is short of soldiers inside its HQ's reinforce radius is reinforced on its own, one
   soldier at a time, at the game's normal cost and time.
2. **Reinforcement from inside.** A squad inside a structure or aboard a vehicle can be reinforced
   wherever it could be reinforced standing outside it, with the game's own Reinforce button, and
   the new soldiers take their places inside. This needs a change to the engine itself: Hedgefire
   runs on its own copy of the game's engine module, `HedgefireMod.dll`, built from the stock
   `WW2Mod.dll`, which stays untouched.

Status: **approved by the user on 2026-12-01; built and verified in Skirmish on 2026-12-01** by
[`plans/2026-12-01-base-reinforcement.md`](plans/2026-12-01-base-reinforcement.md) (results:
[Verified](#verified-2026-12-01)). Not released ([`changes.md`](changes.md)); LAN and the campaign are
checked by hand.

## Decisions (user, 2026-11-30)

- Wanted: "when damaged units reach the base, inside the radius of its abilities, their lost
  soldiers are replaced automatically"; this is "a paid upgrade in the base itself". And "when a
  squad is inside a building that gives it the ability to replenish its numbers, it can do so from
  inside: there is a reinforce button, just like when standing near the building, and inside the
  building the soldiers are added up to the squad's capacity. This is natural and should have been
  there from the start." For every army, checked in every mode.
- Automatic reinforcement: only around the HQ, in the HQ's own reinforce radius (25 m; the British
  HQ is their HQ truck). **Changed by the owner on 2026-12-05**, with smart retreat: around every
  reinforcement point of the player, since retreating squads stop at the nearest one
  ([smart-retreat.md](smart-retreat.md#the-replacement-depot)). Built on 2026-12-05: the rule takes
  the points from the smart retreat's module, each with its own radius, and passes over a team
  weapon's fleeing last man and a US sniper squad.
- Each automatic soldier costs and takes what the Reinforce button costs and takes; with too little
  manpower it waits.
- Upgrade price: 150 manpower and 25 fuel, 45 s research, the same for all four armies.
- Reinforcement from inside: structures and transport halftracks; always on, no upgrade.
- Scope of reinforcement from inside: wherever reinforcing would be possible outside (the stock
  rule: inside the radius of an own reinforcement point), not only when the structure or vehicle is
  itself a reinforcement point.
- Method: after the engine was shown to refuse every scripted way, the user: "I am certain it can be
  implemented; I remember a mod years ago that had it. Do your utmost, and if needed you may change
  the original code." Chosen: an engine patch in Hedgefire's own copy of the engine module.
- The patched engine module ships ready-made in the release package.
- The upgrade's icon is made with Codex, in exactly the family and style of the other icons, with no
  difference in style or theme.
- A posted click in the test game's window was allowed for checking the Reinforce button.

## Why

The stock game never lets a held squad reinforce, even inside its own HQ's radius, so players walk
squads out of houses and halftracks to refill them and walk them back in. The owner considers the
in-hold refill natural. The HQ upgrade saves clicks for squads that come back damaged, typically
after a retreat, at a price that makes it a choice.

## What the player sees

**Replacement Depot (HQ upgrade).**

- Offered at each army's HQ: the US, Wehrmacht and Panzer Elite headquarters building and the
  British HQ truck, as the fourth button of the command card's top row, in the army's own icon
  style. 150 manpower, 25 fuel, 45 s. Bought once per player.
- Afterwards, whenever one of the player's squads is short of soldiers and inside the reinforce
  radius of one of the player's reinforcement points (an HQ, 25 m; a production building; a British
  truck while set up; a converted house: [smart-retreat.md](smart-retreat.md#the-scar-rule)), it
  reinforces on its own: one soldier is ordered, paid and trained as if the player had pressed
  Reinforce; when that soldier has arrived and the squad is still short, the next is ordered. A team
  weapon's fleeing last man ([crew-flight.md](crew-flight.md)) and a US sniper squad, whose spotter
  only its own button brings, are passed over.
- With too little manpower nothing is ordered and nothing is held back; the order goes in as soon as
  the manpower is there.
- Squads that cannot reinforce (retreating, loading into a hold, vehicles, units without
  reinforcement) are left alone, exactly as the game's own rules decide. A squad that leaves the
  radius while a soldier is in training is handled as the game handles the Reinforce button.
- A squad inside a structure or vehicle within such a radius is reinforced too, seated inside (this
  uses the engine change below).

**Reinforcement from inside (no upgrade).**

- Select the house, bunker or halftrack; its hold panel shows the occupants' badges. Click a badge:
  the squad's own panel opens with the game's own Reinforce button, enabled wherever reinforcing is
  possible outside (inside the radius of an own reinforcement point). Each press costs the normal
  price and the soldier arrives after the normal time, as outside.
- The soldier takes a place inside at once. The squad never steps out. Other squads in the same hold
  stay inside at full strength; the engine may hand out the window places among them again, as it
  does when a squad enters or leaves.
- Up to the hold's capacity: a squad whose hold has no room for one soldier more cannot reinforce
  (the button is disabled and an order is refused, nothing charged). If the hold fills up while a
  soldier is in training, that soldier is cancelled and refunded when it is ready.
- A squad ordered out while a soldier is in training leaves; the soldier joins it outside as soon
  as it is out.

## Approaches considered

| Approach | What it would do | Verdict |
| --- | --- | --- |
| Data only | No data action adds a member to a squad. `resurrect_squad_casualty` only revives recent casualties near the squad; `add_crew_action` adds a vehicle crew model; `garrison_squad_action` makes a new squad inside a halftrack | Impossible |
| SCAR on the stock engine | Every command tried on a held squad does nothing (table below) | Impossible |
| Step out and back (SCAR) | The squad unloads, takes the soldiers the moment it is out, and loads again: about 1.5 s of exit animation and under 0.5 s outside, at each arrival | Works, measured; rejected by the user for the engine patch |
| **Engine patch (chosen)** | Hedgefire's own copy of `WW2Mod.dll` whose three hold tests of the reinforcement code ask whether the hold has room instead of refusing, plus a routine that seats the new soldier inside | Works, measured |
| Swap the squad for a full copy | A new full squad replaces the old one inside | Rejected: breaks control groups, campaign mission tracking, kill counts and ability cooldowns |

## The engine patch

### What the stock engine does

Measured with probes on 2026-11-30 (table "Measured", below) and read in the disassembly of
`WW2Mod.dll` 2.602 (SHA-256 `ccd48859a1d8167d6a0e0f7f4d27b3218e36ae7629808f36d04f829651854436`).
Addresses are virtual addresses at the module's preferred base 0x10000000.

- Reinforcing is a production item in the squad's own queue: `SquadReinforceProductionItem`
  (vtable 0x104E52FC). `SquadProductionQueueExt` receives the command (`SCMD_ReinforceUnit` 51 and
  `SCMD_InstantReinforceUnit` 66, at 0x103A1B10).
- Three tests refuse a held squad. All three use the same question the SCAR functions
  `Squad_IsInHoldEntity` / `Squad_IsInHoldSquad` ask (squad extension 12 has a holder at +0x24):
  1. the item's check (slot +0x50, 0x101D05A0) returns 0 at 0x101D06A1; the UI's Reinforce
     button and `Squad_CanInstantReinforceNow` use this check;
  2. the item's can-produce test (slot +0x40, 0x101D07A0), asked when the order enters the queue,
     returns 0xD at 0x101D0824;
  3. the spawn of the new soldier (0x101D09A0) returns 0 at 0x101D09D3, so an item that finishes
     while the squad is held is cancelled and refunded.
- Without the tests the soldier joins the squad but stands outside, next to the structure or
  vehicle: the spawn adds the soldier to the squad and never to the hold. No load command brings
  the soldier in, because a squad that is in a hold cannot be loaded into one.

### What the patch changes

Each of the three hold tests, and the instructions right after the spawn call, branch to a routine
in a new code section, `.hfcave` (source: `scripts/templates/seat-held-squad.asm`, every routine
commented there; sites and offsets: `config/engine-patch.json`). The same module carries four more
changes: for smart retreat, the retreat state's command filter lets a new retreat order through
([smart-retreat.md](smart-retreat.md#the-engine-change); a vtable slot pointed at
`scripts/templates/retreat-command.asm`), and a retreat's target is the nearest published
reinforcement point (`scripts/templates/retreat-target.asm`, the site `0x10377E90`;
[smart-retreat.md](smart-retreat.md#revision-2-the-engine-chooses-the-point)), near which the retreat ends
(`scripts/templates/retreat-approach.asm`, the site `0x102B23E2`); Hedgefire's lobby options, with the option table moved
into a data section and the base relocation table rewritten into a section of its own
([game-options.md](game-options.md#the-engine-module); `scripts/templates/game-options.asm`); a script
function that presses one of the local player's ability buttons ([menu-reset.md](menu-reset.md);
`scripts/templates/press-ability.asm`); and a crew's picked-up weapons go to its free men, not to the gun or
the men serving it ([squad-weapons.md](squad-weapons.md#crews-at-their-gun-found-and-fixed-2026-12-16);
`scripts/templates/crew-weapons.asm`). Since then also the voices ([unit-voices.md](unit-voices.md)), the panel of a unit's levels ([stonewall.md](stonewall.md#the-levels)), the picture of each level
([stonewall.md](stonewall.md#the-sign-of-a-level); `scripts/templates/level-sign.asm`), what a release tells another ([release.md](release.md#who-may-join-whom); `scripts/templates/own-release.asm`) and the way out
of a match with soldiers in houses ([runtime-testing.md](runtime-testing.md#leaving-a-match-with-soldiers-in-houses-2026-12-26)).
Nothing else in the engine changes; `config/engine-patch.json` carries a version raised with every
change to its sites.

| Site | Stock | Now | Routine |
| --- | --- | --- | --- |
| 0x101D06A8, the check (the Reinforce button, `Squad_CanInstantReinforceNow`) | `jne` refuse when held | `jne` to `check` | a held squad is refused only when its hold has no room for one soldier more |
| 0x101D082B, can-produce (the order enters the queue) | `jne` refuse when held | `jne` to `produce` | the same |
| 0x101D09E9, the spawn | `je` over "fail when held" (9 bytes) | `jmp` to `spawn` | a held squad's soldier spawns while the hold has room and the squad is not being ordered out; otherwise the spawn fails as the stock test made it fail |
| 0x101D0F6D, right after the spawn call at 0x101D0F5E | 8 bytes, three instructions | `jmp` to `seat` | seat the squad again with its new soldier |

- **Room** (`room`): the hold's `num_slots` against the slots its squads use, counted as the
  engine's own load test (0x10256720) counts them: the other squads (0x102560B0) plus this one
  (0x10255C60) plus one. A squad that is not held, or is being ordered out, has room.
- **Seating** (`seat`): if the squad is held and not being ordered out, it takes the steps of the
  engine's own instant unload (0x102FA6C0) without the move order that function gives at its end,
  then the engine's instant load:
  1. the holder entity of the squad (0x1037CBD0) and its `HoldExt` (0x10014590);
  2. begin the exit (0x102F9F90: moves the squad from the hold's list of squads to its exiting list);
  3. release every member from the hold (0x102F9EF0, for each entity of the squad);
  4. remove the squad from the hold's books (0x102FA2B0);
  5. load the squad again at once (0x102FA7D0, the instant load of the game's instant-garrison
     command), which seats every member, the new one too.
  It then restores every register and runs the three instructions it replaced.
- **Ordered out**: a squad given an unload order walks to the exit for about a second before the
  engine begins its exit; meanwhile its active state (the `SquadController`'s +0x20c, as
  `Squad_GetActiveCommand` reads it) is `SQUADSTATEID_Unload` (9). Seating it then would cancel the
  unload, and a soldier let out to join it then stalls the unload, the others waiting at the exit;
  so its soldier's spawn fails, and the engine spawns it again once the squad is out.
- **A failed spawn**: the engine tries again; a soldier that cannot be placed for several seconds
  is cancelled and refunded (measured: the stock engine did this for every held squad).

Rules the build must keep, learned while building the experiment and the module:

- `WW2Mod.dll` has a dynamic base (ASLR, DLL characteristics 0x140): no patched byte may carry a
  relocation (the first hook site, 0x101D0F67, did: 0x101D0F69), and the routine holds no absolute
  address; it reads its import slots relative to its own address.
- The file's Authenticode signature, invalid after any change, is removed (it sat where the new
  section's data goes), and the PE checksum is recomputed.
- Every patch checks the original bytes before writing, and the build refuses a `WW2Mod.dll` whose
  SHA-256 is not the 2.602 one above. Every player runs 2.602.0.199 (`hedgefire-design.md`,
  sections 2 and 10.3; 2.603.0.199 is the same build with the owner's patched `RelicCOH.exe`, the
  same `WW2Mod.dll`).
- With Frida hooks on the hook site and on 0x101D0F75 the game crashed once (run `20261130T195738Z`,
  an access violation right after the routine); without them it never did. Do not trace those two
  addresses.
- Each routine is assembled at its own offset in the section; a routine that reads an import slot
  finds its own address with a call to the next instruction and `pop ebp`, and the build checks that
  the anchor it was given points there. Keystone reads `;` as a statement separator, so the build
  removes the template's comments before assembling.

### Loading and shipping

- The game loads the engine module named by the module descriptor's `DllName` (`ModManager.dll`
  loads it by name and calls `GetDllInterface`; no game file imports `WW2Mod.dll`). A path into the
  mod folder works: `DllName = Hedgefire\HedgefireSpike` loaded `Hedgefire\HedgefireSpike.dll`
  (run `20261130T211120Z`).
- So: `Hedgefire\HedgefireMod.dll`, and `DllName = Hedgefire\HedgefireMod` in all five
  `Hedgefire*.module` descriptors. The stock `WW2Mod.dll` and the stock descriptors stay untouched
  and keep running the original game and every other mod.
- A build script makes the DLL from the stock one and records its SHA-256; `manage.py deploy`
  installs it with the mod and `manage.py check` verifies it. It reaches players inside the release
  payload, like every other mod file (user decision; the launcher syncs `Hedgefire\` by manifest).
- Switching the patch off is one line: `DllName = WW2Mod`. The rest of the mod does not depend on it.
- The game root's `AGENTS.md` gets the rule: Hedgefire runs on `Hedgefire\HedgefireMod.dll`, a
  patched copy of the stock engine module built by the kit; the stock `WW2Mod.dll` stays untouched.
- Every LAN player must run the same `HedgefireMod.dll`; the same Hedgefire release guarantees it.

## The HQ upgrade

- One player upgrade per army (pattern 1 of `blitzkrieg-architecture.md`: a dedicated blueprint
  per use), each in its army's icon family: 150 manpower, 25 fuel, 45 s, added to the
  `upgrade_ext` list of that army's HQ blueprints at a free command-card position:
  - US, Wehrmacht, Panzer Elite: `ebps/races/<army>/buildings/hq` and its variants `hq_2` to
    `hq_8` and the campaign HQs (`hq_sp_*`, and the US `hq_test_for_ronel`), every one with reinforce
    radius 25;
  - British: the HQ trucks `ebps/races/allies_commonwealth/vehicles/hq` and `hq_reinforcement`
    (radius 25; the stock truck upgrades `commonwealth_building_enable_mobile` and
    `commonwealth_building_enable_spawning` change the reinforce radius when the truck packs up and
    sets up; a packed truck refills nothing, measured).
  - The button is at command-card position 4 (see "Calls made here"). The US HQ also makes
    Blitzkrieg's jeeps and trucks; their building layer, which this build applies to the HQ files it
    writes beside its own, keeps the upgrade in its cell
    ([blitzkrieg-vehicles.md](blitzkrieg-vehicles.md#the-buildings-us)).
- One SCAR rule, `Data\scar\hedgefire_base_reinforcement.scar`, built from a template in
  `scripts/templates/` and imported by the mod's `scarutil.scar` beside the garrison repair rule
  (`garrison-repair.md`), with the same safety: the body runs under `pcall`, an error is printed to
  the SCAR log and stops this rule only. Every second, for each player who owns their army's
  upgrade: each of their squads that is short of soldiers (`Squad_Count` < `Squad_GetMax`), not
  reinforcing (`Squad_IsReinforcing`), accepted by the engine's own check
  (`Squad_CanInstantReinforceNow`), within the radius of one of their active reinforcement points
  (`Hedgefire_SmartRetreat_Points`, the smart retreat's list and state test, each point with its own
  radius; until 2026-12-05 the HQ blueprints alone) and not left alone (crew flight's fleeing man, a
  US sniper squad) gets `Cmd_ReinforceUnit(squad, 1)`: the game's own order, so the engine charges,
  trains, honours doctrine time changes and population, and refuses what the button would refuse.
- The rule runs wherever `scarutil.scar` is imported: skirmish, multiplayer (in step on every peer)
  and the campaign.

## Icons and strings

- Four upgrade icons, one per army, drawn by Codex with that army's stock HQ-upgrade and research
  icons as references (US `armory_satchel_charge`, Wehrmacht phase research, Panzer Elite HQ
  upgrades, British truck upgrades), reviewed against the stock icons until they match their family,
  and exported to the game's icon format by the kit's art pipeline (`design/hedgefire/README.md`).
- Reinforcement from inside uses the game's own button and icon; nothing new is drawn for it.
- Strings (English, in a new range of `scripts/lib/localization.js`): the upgrade's name and help
  text, and the requirement line if the build needs one.

## Measured

US Riflemen on `2p_argentan_crossroads`, runtime harness (`runtime-testing.md`). The experimental
DLL ran only for the run, through a temporary `DllName`, with the stock `WW2Mod.dll` untouched.

| Fact | Probe, run |
| --- | --- |
| Near the HQ, `Cmd_ReinforceUnit` (the button's order) charges at once (26 manpower a Rifleman) and adds one soldier about every 6 s; with 5 manpower it is refused and nothing is queued; far from every reinforcement point it is refused | `probe_reinforce`, `20261130T174900Z`, `20261130T175621Z` |
| Stock engine, held squad: `Cmd_ReinforceUnit`, `Cmd_InstantReinforceUnit`, `Cmd_InstantReinforceUnitPos`, despawn and spawn, `Squad_SetPosition` and a normal load all add nobody; `Squad_CanInstantReinforceNow` is false inside and true outside | `probe_reinforce_inside`, `20261130T181526Z`, `20261130T181909Z` |
| An order queued outside goes on after the squad enters: the soldier that finishes while it is held is cancelled and refunded, the next one waits and joins when the squad leaves | `probe_reinforce_inside`, `20261130T181909Z` |
| `Squad_GetReinforceCost` does not exist; `scar_function_call` calls its function with no arguments, once per squad member; `Squad_RemoveUpgrade` exists; 1,915 global SCAR functions are listed | `probe_reinforce_inside`, `20261130T181526Z`; `probe_scar_functions`, `20261130T181406Z` |
| Step out and back: the unload takes about 1.5 s, the instant reinforcement and instant load the moment the squad is out bring it back full in under 0.5 s; the house keeps its owner; the same three commands queued in one call are refused | `probe_reinforce_exit`, `20261130T182450Z`, `20261130T184137Z` |
| Patch 1 alone: `Squad_CanInstantReinforceNow` turns true inside, the order is still refused | `probe_reinforce_held`, `20261130T185646Z` |
| Patches 1 and 2: the instant order adds a soldier, standing outside (5.1 m from the house, 5.9 m from the halftrack) | `probe_reinforce_held`, `20261130T190531Z` |
| Patches 1 to 3: the normal order is charged (54 for two) and both soldiers arrive at 6 s and 12 s, standing outside; neither an instant load, a normal load nor despawn and spawn brings them in (the last puts every member outside while the squad stays "held") | `probe_reinforce_held`, `20261130T191042Z`, `20261130T191520Z`, `20261130T192052Z` |
| Seating with the hold's books only (step 4 without 2 and 3) leaves the squad unheld with its members in place: the instant load refuses it because it is still in the hold's list of squads (traced with Frida) | `probe_reinforce_held`, `20261130T193021Z`; traced `20261130T193855Z`, `20261130T194634Z` |
| All four patches: both soldiers arrive at the normal cost and time and are seated inside the house and the halftrack; the squad is held throughout; it unloads normally afterwards; 9 of 9 checks | `probe_reinforce_held`, `20261130T200121Z` |
| All four patches: with two squads in one house, the reinforced one is seated and the other stays inside at full strength (the engine hands out the places again: the other squad took the freed windows); a halftrack holding 12 of 12 refuses the order (nothing queued, nothing broken) | `probe_reinforce_held_edges`, `20261130T200624Z` |
| All four patches: a squad reinforced inside from 3 to 6 fights from the house as a squad that entered normally: both stood at the same places (four windows at 2.3 to 3.1 m from the centre, two places inside at 0 m), both were attacking, and Grenadiers 15 m away lost 35 of 320 hit points in 20 s to the reinforced squad and 10 to the control | `probe_reinforce_held_combat`, `20261130T214023Z` |
| The game's UI: selecting the house or halftrack shows the hold panel (Capacity 3/6, 3/12); a click on the occupant's badge opens the squad's panel with the game's Reinforce button (`game/taskbar.lua`, `taskbar_hold_selection_panel`: "for allowing squad upgrades in a hold"); one press reinforced the house squad from 3 to 4, two presses the halftrack's squad from 3 to 5, charged 26 each, seated inside; the DLL was loaded from the mod folder | `probe_reinforce_held_ui` with posted clicks, `20261130T211702Z` |

The rows above were measured with the experimental DLL on 2026-11-30, the rows below with the built
module on 2026-12-01.

| Fact | Probe, run |
| --- | --- |
| The edges probe's "a halftrack holding 12 of 12 refuses the order" was the population cap: with room in the population, the first build let a squad in a full halftrack reinforce, and the squad ended outside with its new soldier, which led to the room test | `probe_reinforce_held_timing`, `20261201T071345Z` |
| A squad ordered out walks to the exit for about 1 s with active state 9 (`SQUADSTATEID_Unload`) before it leaves the hold; with the first build a soldier ready in that second seated the squad again and the unload was lost | `probe_reinforce_held_timing`, `20261201T071345Z`, `20261201T073759Z` |
| With the built module: a full halftrack refuses the order and charges nothing, `Squad_CanInstantReinforceNow` is false and turns true once there is room; a hold that fills before the soldier is ready cancels and refunds that soldier; a squad ordered out 3 s or 5 s into the training leaves, and the soldier joins it outside | `probe_reinforce_held_timing`, `20261201T074442Z` |
| A machine gun team takes 3.5 to 4 s to leave a house, reinforced or not; seated in the house's inside places while another squad holds the windows, it ignores `Cmd_UngarrisonSquad`, reinforced or not (stock behaviour) | `probe_reinforce_held_team_weapon`, `20261201T075919Z`, `20261201T080651Z` |
| Manpower income on `2p_argentan_crossroads` with the start sector alone is about 4 a second: a squad left at 0 manpower is refilled within seconds unless the manpower is held at 0 | `base_reinforcement_hq`, `20261201T063654Z` |
| A building's command card shows fixed controls no attribute file names: stop 2, attack ground 3, unload here 5, the veteran squad or build menu 6, rally point 12 (stock `Data/game/taskbar.lua`, `entity_commands`); a button given position 12 does not show | `ui_base_reinforcement`, `20261201T082415Z` |

Not measured: a save and load with an order queued, LAN (two PCs, by the owner) and a campaign
mission (by hand).

## Verification

- Determinism (Task 15, 2026-12-06): `scripts/templates/base-reinforcement.scar` read against the [multiplayer rule](blitzkrieg-architecture.md#rules-for-future-features):
  players by index, squads in the engine's order, tables keyed by game IDs, no random numbers;
  nothing departs.
- Regression set (Task 15, 2026-12-07): this feature's cases passed with every other case on the
  final deployment; the runs are listed once, in [roadmap.md](roadmap.md#verified-together).
Each run is reported with the case, the army, the number of checks and the run id
(`runtime-testing.md`).

- **Engine, per army:** reinforcement from inside in every kind of hold the army has: US converted
  house and M3 halftrack; Wehrmacht converted house, bunker after `axis_defense_01`, 251
  halftrack; Panzer Elite converted house and 250 halftrack; British carriers and a house within the
  HQ's radius. Normal cost and time, seated inside, unload afterwards, other occupants still inside
  at full strength, full hold refused, a hold destroyed while an order is queued.
- **Combat:** a seated squad fires from the windows at an enemy that attacks the house, as a squad
  that entered normally does (`probe_reinforce_held_combat` becomes a case).
- **HQ upgrade, per army:** without the upgrade nothing happens; with it a short squad inside the
  radius refills one soldier at a time at the normal cost; outside the radius nothing; with too
  little manpower it waits, then refills when the manpower is there; a held squad inside the radius
  is refilled inside; the British truck while mobile does nothing.
- **UI:** the occupant badge and the Reinforce button, by posted clicks (as on 2026-11-30), for a
  house and a halftrack; the upgrade's button and icon on each HQ's command card.
- **Start-up:** `run-runtime-test.py --boots 20` with the new DLL, no crash.
- **Not automated:** LAN (two PCs, by the owner) and a campaign mission, by hand.

## Verified (2026-12-01)

Skirmish on `2p_argentan_crossroads`, the built module and data deployed (`manage.py check`
passing), each case passing every check:

| Case | Army | Checks | Run |
| --- | --- | --- | --- |
| `base_reinforcement_hq`: no refill without the upgrade; bought at the HQ (150 manpower, 25 fuel, about 45 s); refilled one soldier per order, each charged; nothing outside the radius; nothing queued without manpower, refilled once there is; refilled aboard a transport, held throughout; British: a packed truck refills nothing | US | 26 | `20261201T064046Z` |
| | Wehrmacht | 26 | `20261201T064402Z` |
| | Panzer Elite | 26 | `20261201T064732Z` |
| | British | 27 | `20261201T065116Z` |
| `base_reinforcement_hold`: each kind of hold the army has, queued and charged, full in time, held throughout, another squad untouched, unloading normally; US edges (full halftrack refused, house destroyed with an order queued); US and Wehrmacht: the reinforced squad fights from the house as one that entered normally | US | 35 | `20261201T081043Z` |
| | Wehrmacht | 39 | `20261201T081511Z` |
| | Panzer Elite | 16 | `20261201T081924Z` |
| | British | 23 | `20261201T082114Z` |
| `probe_reinforce_held_timing`: ordered out during training, full hold, hold filled before the soldier is ready | US | 14 | `20261201T074442Z` |
| `probe_reinforce_held`, `_edges`, `_combat` with the built module | US | 9, 6, 7 | `20261201T074720Z`, `20261201T074950Z`, `20261201T075204Z` |
| `ui_base_reinforcement`: the button at position 4 with its icon, looked at | all four | 3 each | `20261201T082749Z` to `20261201T083129Z` |
| `probe_reinforce_held_ui` with posted clicks: house 3 to 4 with one press, halftrack 3 to 5 with two, charged, held | US | 1 | `20261201T083259Z` |

After the last change (the engine module with the room test, the button at position 4), with
everything deployed: `base_reinforcement_hq` again, US 26, Wehrmacht 26, Panzer Elite 26, British 27
(runs `20261201T084112Z`, `20261201T084414Z`, `20261201T084719Z`, `20261201T085029Z`); the features
that share the HQ files and the engine module: `garrison_repair` 46 (`20261201T085413Z`),
`garrison_repair_armies` Wehrmacht 52, Panzer Elite 54, British 18 (`20261201T085650Z`,
`20261201T090004Z`, `20261201T090329Z`), `veterancy_five_ranks` US 24, Wehrmacht 65, Panzer Elite
28, British 9 (`20261201T090503Z` to `20261201T091241Z`); 20 starts without a crash
(`20261201T091356Z-boots`; also after the HQ files changed, `20261201T065510Z-boots`, and with the
first module, `20261201T061921Z-boots`).

On 2026-12-05, with the refill at every reinforcement point and the engine module's smart retreat
change ([smart-retreat.md](smart-retreat.md#verification)): `base_reinforcement_hq`, extended with a
forward point, US 31, Wehrmacht 31, Panzer Elite 31, British 32 (runs `20261205T222608Z`,
`222714Z`, `222820Z`, `221914Z`); `base_reinforcement_hold` US 35 (`20261205T223221Z`);
`garrison_repair` 46 (`20261205T223336Z`).

## The owner's manual test (2026-12-07)

The owner played `base_reinforcement_axis` (37 minutes): everything as designed, except that the
Grenadiers inside the bunker were not reinforced, although the scene gives the Defensive doctrine's
first unlock that makes bunkers reinforcement points. A defect to reproduce and fix, first in the
order of work ([roadmap](roadmap.md#requests-of-2026-12-07)).

**Cause and fix (2026-12-07).** The unlock (`upgrade/axis_defense_01`) gives every bunker of its
player (`axis_bunker`, `axis_bunker_starting_position`) a 25 m reinforce radius through a
`reinforce_radius_modifier`; the bunker's blueprint itself has none. Since 2026-12-18 Blitzkrieg's Upgraded Bunkers
(`upgrade/axis_defense_32`, [company-commanders.md](company-commanders.md#the-wehrmacht)) does it in the stock node's place. The list of reinforcement points
that the Replacement Depot and smart retreat share was built only from blueprints with a radius of
their own, so it never held a bunker: the Depot refilled no one at a bunker, and a squad retreating
near one ran to the HQ. The list now also takes every blueprint a player upgrade gives a radius,
counted while its player owns that upgrade ([smart-retreat.md](smart-retreat.md#the-scar-rule)). The
Reinforce button pressed for a squad inside a bunker worked before and after (`base_reinforcement_hold`,
Wehrmacht).

- `base_reinforcement_bunker` (new): before the unlock the bunker is no point, the engine refuses the
  Reinforce button's order beside it and the Depot refills no one; after it the bunker is a point of
  25 m, the Depot refills Grenadiers inside it (held throughout, one soldier at a time) and beside it,
  and Grenadiers 35 m beyond it retreat to it instead of the HQ. On the build before the fix 5 of its
  18 checks failed (run `20261207T175127Z`); after it all 18 passed (`20261207T180522Z`).
- After the fix, Wehrmacht: `smart_retreat` 43 (`20261207T180641Z`), `base_reinforcement_hq` 31
  (`20261207T180809Z`).

## Calls made here (the owner may change them)

- The upgrade's name, *Replacement Depot*, after the wartime replacement depots.
- "HQ" means each army's base HQ blueprints listed above; the British glider HQ (a doctrine call-in)
  is not included.
- The automatic order is one soldier at a time, so that nothing is paid in advance for a soldier who
  might not arrive.
- The rule runs every second: a squad waits at most a second longer than with the button.
- The upgrade's button is at command-card position 4 on every HQ. A building's card holds fixed
  controls (stop 2, attack ground 3, unload here 5, the veteran squad or build menu 6, rally point
  12), shares its grid with the in-hold abilities of the squads inside (8, 9 and 11; position 8 is
  the Wehrmacht medical kit) and the garrison repair toggle (7), and the HQs' own squads, abilities
  and upgrades use 1, 2, 3, 6, 9, 10 and 11 between them. Position 12, chosen first from the data
  alone, is the rally point, and the button did not show.
- A held squad reinforces only while its hold has room for one soldier more, as the user asked
  ("up to their capacity"); a soldier whose hold filled while it trained is cancelled and refunded,
  as the stock engine did for every held squad.
- A squad ordered out while a soldier trains leaves; its soldier joins it outside (the spawn waits
  until the squad is out) rather than seating it again, which would cancel the order.
- The engine module guards its source: the stock `WW2Mod.dll` joined the original files that
  `manage.py check` verifies (`reports/original-baseline.json`).
- The icons: Codex drew each army's subject (two replacements walking in, with a white plus) from
  four stock icons of the family; the stock upgrade badge is laid over them pixel for pixel by the
  export. The plus is a little larger than the stock pictograms.
- The seating routine runs for every held squad's reinforcement, whatever ordered it (the button,
  the HQ rule, campaign scripts); a stock script that reinforced a held squad and expected nothing
  now gets the soldiers inside.
- The build's Python tools (`pefile`, and `keystone-engine` to assemble the routine) live in a
  git-ignored environment under `tools/`, pinned, like `tools/diag-venv`. Frida was used only to
  find why the first seating attempt failed; the build does not need it.

## Reference: the experiment that passed (2026-11-30)

The DLL measured in runs `20261130T200121Z`, `20261130T200624Z`, `20261130T211702Z` and
`20261130T214023Z` (SHA-256 `2c82e866843b61b80f19881387412e4d7ed1509926626ece085ef765ee76fc60`,
written as `HedgefireSpike.dll`) skipped the three hold tests outright and seated the squad with
what is now the `seat` routine without its unload check. The first build of
`scripts/build-engine-dll.py` reproduced it byte for byte; the module now built adds the room test
and the unload check (["What the patch changes"](#what-the-patch-changes)).

The first seating attempt called only 0x102FA2B0 before the load; the load then refused the squad
because it was still in the hold's list of squads (`CanLoad` at 0x102F96E0, list check at
0x102F97A3, traced with Frida). The begin-exit call (0x102F9F90, which calls 0x10257840 and
0x10257360) is what takes it out of that list.
