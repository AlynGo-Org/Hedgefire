# Roadmap

Requests from the owner that are not built yet or not yet tested by the owner, with their status
and their design. Each design holds the request's decisions, what was read and measured, and its
verification; what is built is listed in [`changes.md`](changes.md).

Since 2026-12-26 the open tasks are cards on [the board](board.md); this page is the record of the requests before it.

## Stonewall (asked 2026-12-25)

Built on 2026-12-26 in one run and tested by the agent in the game ([stonewall.md](stonewall.md)); changed the same day after the owner's first match (cards of TASK-1 on the board); left: the owner's own play, a LAN match with several
people, and the balance as people feel it. Its rulings for the owner to review: [the plan](plans/2026-12-26-stonewall.md#rulings).

## Batch of 2026-12-05

Received on 2026-12-05 as one batch. The owner's process for it: every request is clarified until it
is clear and known to be feasible, then recorded; then all of them are built and tested in one run,
in an order the agent chooses; at the end a manual test scene is prepared and started for each.
Clarified the same day in seven rounds of questions, with one round more after an independent
builder's review of the designs; the engine behaviours the designs rest on were measured first
(`probe_batch_feasibility`) or read in the disassembly where noted.

| # | Request (the owner's words, translated) | Design | Status |
| --- | --- | --- | --- |
| 1 | Some squads die when one man is left: a three-man mortar team's third man is killed automatically when the other two die. This is unnatural. Find every squad in the game whose last man is killed automatically and change it: when that man is left alone, he flees out of the game, running at his full natural speed to the side of the map, leaving it, and disappearing. | [crew-flight.md](crew-flight.md) | Built and verified: built 2026-12-05, every army, [verified together](#verified-together); manual test pending |
| 2 | Blitzkrieg has several game modes that can be chosen when the game is set up and the map selected. Research them, report, and decide together which ones Hedgefire gets. | [game-options.md](game-options.md) | Built and verified: built 2026-12-06 as five lobby options and three more victory point values, [verified together](#verified-together); LAN with two machines and the manual test pending |
| 3 | Blitzkrieg designs many weapons and gives them to the armies in different forms. Add those weapons to Hedgefire, with a proposal of how they enter the game and its gameplay. | [blitzkrieg-weapons.md](blitzkrieg-weapons.md) | Built and verified: built 2026-12-06, eleven hand-held weapons and the heavy pages' team weapons, every army, [verified together](#verified-together). After the manual scene (2026-12-07) the owner decided the shops make no people: the teams move to the production buildings of their kind; defects to fix in every army: missing effects and sounds, a weapon not held, machine gun teams without a gun ([decisions](blitzkrieg-weapons.md#decisions-owner-2026-12-07-after-playing-the-manual-scene-with-the-us)) |
| 4 | When a US sniper reaches his fifth star, he can add a partner. The second man of the two-man team is a spotter: a simple weapon, but binoculars as his main tool, to extend the sniper's sight, as real snipers have an assistant for sight and guidance. The spotter's presence gives the sniper abilities such as more accuracy, sight and range. | [sniper-spotter.md](sniper-spotter.md) | Built and verified: built 2026-12-06, the US and the AI's sniper, [verified together](#verified-together). Revision 2 approved 2026-12-07 after the manual scene: the Spotter as a squad upgrade bought near a reinforcement point, the spotter walking out of it, 200 manpower, Spot fixed, binoculars raised when still ([design](sniper-spotter.md#revision-2-approved-2026-12-07)); built 2026-12-09 (row 3 of [the next batch](#requests-of-2026-12-07)) |
| 5 | In combat, infantry keep moving toward the enemy and expose themselves. Remove the pointless forward moves; keep the troops' natural behaviour, but keep the distance to the enemy and pick the best positions. | [infantry-behaviour.md](infantry-behaviour.md) | Built and verified: built 2026-12-05, every army, [verified together](#verified-together); tested by the owner on 2026-12-07; the US close approach that stalled at times mended on 2026-12-24 ([why](infantry-behaviour.md#when-a-plans-move-runs)) |
| 6 | Retreat should be smart: not always to the base, but to the nearest place where the squad can be reinforced, which may be the nearest building that reinforces, even a teammate's. Exception: engineers always return to the base or main HQ. | [smart-retreat.md](smart-retreat.md) | Built and verified: built 2026-12-05 (with one change in Hedgefire's engine module), every army, [verified together](#verified-together). Revision 2 approved 2026-12-07 after the manual scene: the engine chooses the point, so the path preview and the first step are right from the first moment ([design](smart-retreat.md#revision-2-the-engine-chooses-the-point)); built the same day (row 1 of [the next batch](#requests-of-2026-12-07)) |
| 7 | An option in which no army can use the Company Commander (the support doctrines). | [game-options.md](game-options.md) | Built and verified: built 2026-12-06 as the Company Commanders off option, [verified together](#verified-together); manual test pending |

### How the designs meet

Found in the agent's review of the designs before the owner's (2026-12-05), and written into them:

- A fleeing crewman ([crew-flight.md](crew-flight.md)) is passed over by the smart retreat, the
  Replacement Depot's refill and the reserves count; a US sniper squad whose spotter row is empty is
  passed over by the Depot, which fills squads short of their maximum.
- The reserves count every soldier from every source (production, the Reinforce button, the Depot, a
  spotter, a heavy weapon's crew) and never the shops' stand-in squads.
- Infantry only locks towed guns, those of the shops' heavy weapons page included.
- Blitzkrieg's two-man team weapons follow crew flight, and their capture squads too.
- The five-star sniper's rank modifiers reach his spotter's carbine as well (measured), so its
  distances allow for them and he fires as far as a stock carbine
  ([sniper-spotter.md](sniper-spotter.md#as-built)).
- Every new SCAR rule follows the multiplayer rule of
  [blitzkrieg-architecture.md](blitzkrieg-architecture.md#rules-for-future-features), and the batch's
  rules are measured together with about 300 squads on the map.

Decisions that reach beyond one design: the game's executable may change for the lobby (owner,
2026-12-05; [game-options.md](game-options.md#decisions-owner-2026-12-05)); the Replacement Depot
refills at every reinforcement point ([base-reinforcement.md](base-reinforcement.md#decisions-user-2026-11-30));
automated tests may click in the test game's window for the lobby, the Spotter button and the shops'
new pages ([runtime-testing.md](runtime-testing.md)).

### Verified together

Task 15 of the [plan](plans/2026-12-05-request-batch.md#task-15-the-whole-set-together), 2026-12-06
and 2026-12-07. Each failure met on the way and each call made is in the plan's Run record (rulings
155 to 163).

- Determinism: every SCAR template the batch added or changed was read against the
  [multiplayer rule](blitzkrieg-architecture.md#rules-for-future-features); nothing departs (the
  "Determinism" line of each feature doc's Verification).
- Load: with 302 squads on the map the batch's rules cost 4.0 % of the game's pace
  ([game-options.md](game-options.md#verification), "Cost"; ruling 155).
- An AI game: `ai_weapon_production` (below) and `probe_ai_weapon_economy`, the AI with only its own
  munitions for 20 minutes, for each army: the Wehrmacht AI made 2 weapons (`20261206T220104Z`), the
  Panzer Elite 6 (`220440Z`), the British 1 (`220811Z`), the US 5 (`221150Z`).
- The full regression set: every case in `tests/runtime/cases/` that is not a probe, each army where
  the case takes one, at speed 8 (1 for the cases that click in the window), and 20 starts, all clean
  (`20261207T000257Z-boots`). No run of the set stopped on a SCAR error (every run since Task 14
  scanned). The set's runs before 2026-12-07 00:43 UTC ran on the deployment of commit `280845b`,
  and the runs of Task 14 it counts on the same but for the AI module (ruling 156); the weapon
  production rule's edge fix (ruling 158) was deployed then, and every case that lays a shop's
  weapons or reads where they lie ran again on it. The last run of each case and army, all passing
  (checks in brackets):

| Case | Final runs |
| --- | --- |
| `ai_kampfkraft_centre` | `20261206T214132Z` (2) |
| `ai_squad_weapons` | `20261206T214505Z` (1) |
| `ai_weapon_anti_tank_wait` | `20261206T223125Z` (4) |
| `ai_weapon_production` | the AI as Panzer Elite `20261206T185919Z`, `190620Z`, `191321Z`; Wehrmacht `190248Z`, `192022Z`; British `190950Z`; US `191651Z` (10 each; Task 14's final runs, ruling 156) |
| `base_reinforcement_hold` | US `20261206T202307Z` (35), Wehrmacht `202442Z` (39), British `202611Z` (23), Panzer Elite `202733Z` (16) |
| `base_reinforcement_hq` | US `20261206T201711Z` (31), Wehrmacht `201836Z` (31), British `202001Z` (32), Panzer Elite `202139Z` (31) |
| `batch_load` | `20261206T194417Z`, `195130Z`, `200151Z` (2 each; ruling 155) |
| `blitzkrieg_teams` | US `20261206T150128Z` (74), British `151123Z` (50), Wehrmacht `151807Z` (50), Panzer Elite `161811Z` (62); Infantry only `171835Z` (60), `172400Z` (41), `172834Z` (31), `173044Z` (48) (Task 14, ruling 156) |
| `blitzkrieg_weapons` | US `20261207T005738Z` (83), British `010518Z` (83), Wehrmacht `011251Z` (70), Panzer Elite `011906Z` (70) |
| `branding_strings` | `20261206T201555Z` (15) |
| `crew_flight` | US `20261206T222608Z` (28), Wehrmacht `222728Z` (28), British `222845Z` (25), Panzer Elite `223007Z` (28) |
| `elite_mortar_recruitment` | `20261206T210507Z` (6) |
| `game_options` | no option `20261206T213156Z` (9), all five `213415Z` (42) |
| `garrison_repair` | `20261206T203314Z` (46) |
| `garrison_repair_armies` | Wehrmacht `20261206T222438Z` (52; it failed once in three runs, ruling 161), British `203849Z` (18), Panzer Elite `203708Z` (54) |
| `garrison_repair_house` | `20261206T203437Z` (30) |
| `held_heavy_machine_guns` | US `20261206T212202Z`, Wehrmacht `212426Z`, British `212703Z`, Panzer Elite `212932Z` (10 each) |
| `infantry_behaviour` | US `20261207T013356Z` (15; stage D stalled in 3 of its 14 runs, ruling 159, [explained and mended](infantry-behaviour.md#when-a-plans-move-runs) on 2026-12-24), Wehrmacht `014120Z` (15), British `014310Z` (15), Panzer Elite `014454Z` (13) |
| `options_replay` | with the options `20261206T213657Z` (1), without `213813Z` (1) |
| `smart_retreat` | US `20261206T211150Z` (43), Wehrmacht `211335Z` (43), British `211520Z` (43), Panzer Elite `211705Z` (40) |
| `smoke` | US `20261206T201307Z` (3), Wehrmacht `201433Z` (3) |
| `sniper_spotter` | `20261206T212019Z` (28) |
| `squad_weapons_capacity` | US `20261206T204202Z` (10), Wehrmacht `204337Z` (10), British `204514Z` (10), Panzer Elite `204638Z` (6) |
| `squad_weapons_drop` | US `20261206T204753Z`, Wehrmacht `204920Z`, British `205057Z`, Panzer Elite `205229Z` (64 each) |
| `stock_options` | `RSST=0` `20261206T213928Z` (1), `RSST=1` `214029Z` (1) |
| `ui_base_reinforcement` | US `20261206T222046Z`, Wehrmacht `222201Z`, British `203104Z`, Panzer Elite `203208Z` (3 each) |
| `ui_garrison_repair` | `20261206T204014Z` (14) |
| `ui_sniper_spotter` | `20261207T000141Z` (4) |
| `ui_squad_weapons` | US `20261206T205357Z`, Wehrmacht `205511Z`, British `205624Z`, Panzer Elite `205736Z` (1 each) |
| `veterancy_five_ranks` | US `20261206T205846Z` (24), Wehrmacht `210021Z` (65), British `210347Z` (9), Panzer Elite `210210Z` (28) |
| `weapon_production_ai_delivery` | US against the Wehrmacht AI `20261207T004917Z` (5), against the Panzer Elite `005022Z` (4); Wehrmacht against the British `005129Z` (5), against the US `005235Z` (5) |
| `weapon_production_delivery` | US `20261207T004357Z` (45), Wehrmacht `004517Z` (35), British `004637Z` (45), Panzer Elite `004759Z` (35) |
| `weapon_production_locks` | US `20261206T165656Z` (22; Task 14), British `20261207T002745Z`, Wehrmacht `003134Z`, Panzer Elite `003523Z` (33 each) |
| `weapon_production_pages` | US `20261206T165147Z` (12), British `165305Z` (14), Wehrmacht `165424Z` (12), Panzer Elite `165539Z` (12) (Task 14) |
| `weapon_production_queue_wait` | `20261206T233622Z` (5) |
| `weapon_production_ui` | US `20261207T005341Z`, Panzer Elite `005535Z` (7 each) |

Left open then: `infantry_behaviour`'s stage D stall (ruling 159), explained and mended on 2026-12-24, and the one failure of
`garrison_repair_armies` for the Wehrmacht (ruling 161), not seen again in the four Wehrmacht runs since.

## Requests of 2026-12-07

Raised by the owner while playing the batch's manual scenes and the demo of everything not yet
seen. Order of work (owner, 2026-12-07): rows 6 to 10 first, the defects and changes found in the
demo, then rows 1 to 5 in order.

| # | Request | Design | Status |
| --- | --- | --- | --- |
| 1 | The retreat's path right from the first moment: no correction after the first decision | [smart-retreat.md](smart-retreat.md#revision-2-the-engine-chooses-the-point) | Built 2026-12-07: the engine module chooses the nearest published point ([as built](smart-retreat.md#revision-2-the-engine-chooses-the-point)); `smart_retreat` passes for every army with the first-decision checks, and so do the regressions (crew flight, base reinforcement, the starts: [smart-retreat.md](smart-retreat.md#verification)); the owner's look at the path preview pending |
| 2 | The weapon shops make no people: each crewed team to the production building of its kind; every copy complete with its effects and sounds; the defects seen fixed in every army; the US 76 mm gun's range x1.5 | [blitzkrieg-weapons.md](blitzkrieg-weapons.md#decisions-owner-2026-12-07-after-playing-the-manual-scene-with-the-us) | Decided; the placement table approved on 2026-12-07 ([blitzkrieg-weapons.md](blitzkrieg-weapons.md#decisions-owner-2026-12-07-after-playing-the-manual-scene-with-the-us)). Built 2026-12-07: the copies' effects and sounds ([as built](blitzkrieg-weapons.md#built-the-copies-effects-and-sounds-2026-12-07)) the 76 mm range ([as built](blitzkrieg-weapons.md#built-the-us-76-mm-guns-range-2026-12-07)) and the teams in their buildings, needing both steps (owner, 2026-12-07; [as built](blitzkrieg-weapons.md#built-the-teams-in-their-buildings-2026-12-07)), every team pressed in its building in every army on 2026-12-09 (`blitzkrieg_teams`), and the shops' pages through both steps (`weapon_production_locks`). Built 2026-12-08: the machine gun teams' gunners carry, set up and man their guns (Blitzkrieg's layer of the gunners' tree and its carried guns; the guns' planted model shown at the end of every set-up; [as built](blitzkrieg-weapons.md#the-defects-seen-in-the-scene-2026-12-08)); the Johnson's broken pose not reproduced, asked in the manual scene |
| 3 | The sniper's spotter: a squad upgrade bought near a reinforcement point, the spotter walking out of it, 200 manpower, Spot fixed, binoculars raised when still | [sniper-spotter.md](sniper-spotter.md#revision-2-approved-2026-12-07) | Built 2026-12-09 ([as built](sniper-spotter.md#as-built-revision-2)): `sniper_spotter` 63 checks and the purchase box pressed by a posted click (`ui_sniper_spotter` 7); Spot walks only to a point beyond its range, as every targeted ability does, and reaches 150 m since the owner's decision of 2026-12-09 (110 m before); accepted by the owner in the manual scene, 2026-12-16 |
| 4 | Every infantry squad picks weapons up, crews included, unless the man holds a special weapon | [squad-weapons.md](squad-weapons.md#decisions-owner-2026-12-07) | Decided; probed 2026-12-09 (a crew that picks up keeps serving its gun); the [design](squad-weapons.md#design-approved-2026-12-09) approved on 2026-12-09: the US sniper squads and the medics pick nothing up, the officers, the gun capture crews and the towed guns' crews do. Built 2026-12-09 ([as built](squad-weapons.md#as-built-2026-12-09)): 246 squads, the crews' weapons shown in their hands; `squad_weapons_crews` red before and green after for every army; the crews bound to a stationary gun and the campaign's La Fiere paratroopers left out (rulings in the plan's Run record); fixed 2026-12-10: an AI that owned a US or British towed gun stopped with a Fatal AI Error, its crew's pick-up filter defined in no AI script ([squad-weapons.md](squad-weapons.md#the-ais-pick-up-tactic-found-2026-12-10), `ai_crew_pickup`); the owner's manual scene pending |
| 5 | Blitzkrieg's vehicles in each army's production buildings, complete, on the stock scale | [blitzkrieg-vehicles.md](blitzkrieg-vehicles.md) | The inventory and placement approved on 2026-12-09 (Blitzkrieg's own buildings, the stock vehicles it builds and its ace Tigers too; [decisions](blitzkrieg-vehicles.md#decisions-owner-2026-12-09)); built army by army: the US built 2026-12-09 and 2026-12-10 and verified in game on 2026-12-10 ([as built](blitzkrieg-vehicles.md#as-built-2026-12-09), [verification](blitzkrieg-vehicles.md#verification-us-2026-12-10); plan [2026-12-09-blitzkrieg-vehicles-us.md](plans/2026-12-09-blitzkrieg-vehicles-us.md)): all 28 made in their buildings by doctrine and fired, the regressions green; the British built and verified in game on 2026-12-10 ([as built](blitzkrieg-vehicles.md#as-built-british-2026-12-10), [verification](blitzkrieg-vehicles.md#verification-british-2026-12-10); plan [2026-12-10-blitzkrieg-vehicles-british.md](plans/2026-12-10-blitzkrieg-vehicles-british.md)): all 25 made in their trucks by doctrine and fired, the HQ truck's shop pages and vehicles' submenu never together; the Wehrmacht built and verified in game on 2026-12-10 ([as built](blitzkrieg-vehicles.md#as-built-wehrmacht-2026-12-10), [verification](blitzkrieg-vehicles.md#verification-wehrmacht-2026-12-10); plan [2026-12-10-blitzkrieg-vehicles-wehrmacht.md](plans/2026-12-10-blitzkrieg-vehicles-wehrmacht.md)): all 41 made in their buildings by doctrine and reward and fired, the Sturm Armory's stock squads on a submenu of their own, the regressions green; the Panzer Elite built and verified in game on 2026-12-10 ([as built](blitzkrieg-vehicles.md#as-built-panzer-elite-2026-12-10), [verification](blitzkrieg-vehicles.md#verification-panzer-elite-2026-12-10); plan [2026-12-10-blitzkrieg-vehicles-panzer-elite.md](plans/2026-12-10-blitzkrieg-vehicles-panzer-elite.md)): all 39 made in their buildings by doctrine, reward and arms upgrade and fired, the Logistik Kompanie's shop pages and vehicles' submenu never together, two Kommands given a submenu of their own; **all four armies built**; the owner's manual scenes pending |
| 6 | The lobby's new option rows: none of their dropdowns can be chosen, and their items show no hover | [game-options.md](game-options.md#decisions-owner-2026-12-07-after-testing-from-the-desktop-shortcut) | Fixed 2026-12-07: the lobby session's option list held only the stock three ([the lobby layouts](game-options.md#the-lobby-layouts)); the owner's check pending |
| 7 | Hedgefire's executable patch in the game's own `RelicCOH.exe`; `HedgefireCOH.exe` goes; behaviour and file structure exactly like Blitzkrieg's | [game-options.md](game-options.md#decisions-owner-2026-12-07-after-testing-from-the-desktop-shortcut) | Built 2026-12-07: the patch first ended every skirmish started in the stock game or Blitzkrieg, so its options now depend on the loaded engine module (version 3) and both start again; then the build moved into `RelicCOH.exe`, the original kept as `RelicCOH.exe.original`, the deploy, the runner and the launcher with it ([the executable](game-options.md#the-executable)); the rest of the Blitzkrieg-like structure is discussed with the releases |
| 8 | The launcher's Play starts the game itself, with no console window, on the development PC too | [hedgefire-design.md](hedgefire-design.md#104-development-pc) | Built 2026-12-07: the kit's preparation runs without a window and the launcher starts `RelicCOH.exe`; the owner's check from the desktop shortcut pending |
| 9 | Squads inside a bunker are not reinforced | [base-reinforcement.md](base-reinforcement.md#the-owners-manual-test-2026-12-07) | Fixed 2026-12-07: the points the Depot and smart retreat share held no bunker, which only the unlock's modifier makes a point (`base_reinforcement_bunker`: 5 of 18 checks failing before, 18 of 18 after); accepted by the owner in the scene, 2026-12-17 |
| 10 | Shop menus: the British truck's build menu inside the pages; Back always bottom-left; the rally flag only at the top level; the menu back to its top level on deselection; every army | [weapon-production.md](weapon-production.md#decisions-owner-2026-12-07-after-the-british-manual-scene) | Built 2026-12-07: Back at the bottom-left of every page in every army, the British build menu gone from the pages (its two command trucks are buttons of their own); the game cannot hide the rally point on a page ([why](weapon-production.md#measured-2026-12-07)); back to the top level on deselection since 2026-12-16 ([menu-reset.md](menu-reset.md)); the owner's check pending |

### Verified together (2026-12-10)

Once row 5 was built, the full regression set ran on the deployment of commit `17c4485`: every case in
`tests/runtime/cases/` that is not a probe, each army where the case takes one, at speed 8 (1 for the
cases that click in the window, pressed by posted clicks), and 20 starts, all clean
(`20261210T204246Z-boots`). Runs made earlier the same day on this build, or on one that differs only in
files the case does not read, count: the Panzer Elite stage's regressions and `blitzkrieg_vehicles` for
every army ([plan](plans/2026-12-10-blitzkrieg-vehicles-panzer-elite.md#run-record), items 16 and 18).
`batch_load`, a load measurement against a run without the rules, did not run. No run stopped on a fatal
SCAR or AI error. Each case's runs, in order (checks in brackets):

| Case | Runs (checks) |
| --- | --- |
| `ai_crew_pickup` | US `20261210T184856Z` (4) |
| `ai_kampfkraft_centre` | US `20261210T183732Z` (3) |
| `ai_squad_weapons` | US `20261210T184139Z` (2) |
| `ai_weapon_anti_tank_wait` | US `20261210T184450Z` (5) |
| `ai_weapon_production` | the AI as Panzer Elite `20261210T151451Z` (11), the AI as Wehrmacht `185032Z` (11), the AI as British `185449Z` (11), the AI as US `185904Z` (11) |
| `base_reinforcement_bunker` | Wehrmacht `20261210T161849Z` (19) |
| `base_reinforcement_hold` | US `20261210T160513Z` (36), Wehrmacht `160719Z` (40), British `160930Z` (24), Panzer Elite `161355Z` (17) |
| `base_reinforcement_hq` | Panzer Elite `20261210T142308Z` (32), US `155921Z` (32), Wehrmacht `160104Z` (32), British `160304Z` (33) |
| `blitzkrieg_effects` | US `20261210T192037Z` (34), British `192225Z` (13), Wehrmacht `192406Z` (7), Panzer Elite `192529Z` (14) |
| `blitzkrieg_ranges` | US `20261210T192651Z` (8) |
| `blitzkrieg_teams` | Wehrmacht `20261210T120606Z` (56), Panzer Elite `151912Z` (70), US `192828Z` (82), British `193940Z` (58) |
| `blitzkrieg_vehicles` | Wehrmacht `20261210T143511Z` (344), British `144217Z` (248), US `144705Z` (233), Panzer Elite `154455Z` (362) |
| `blitzkrieg_weapons` | US `20261210T194815Z` (84), British `195556Z` (84), Wehrmacht `200336Z` (71), Panzer Elite `200954Z` (71) |
| `branding_strings` | US `20261210T155755Z` (16) |
| `crew_flight` | US `20261210T172909Z` (29), Wehrmacht `173100Z` (29), British `173251Z` (26), Panzer Elite `173436Z` (29) |
| `elite_mortar_recruitment` | US `20261210T172722Z` (7) |
| `game_options` | Panzer Elite no option `20261210T142845Z` (7), Panzer Elite infantry only `143107Z` (22), US no option `182428Z` (11), US all five `182731Z` (46) |
| `garrison_repair` | US `20261210T163520Z` (47) |
| `garrison_repair_armies` | Wehrmacht `20261210T163933Z` (53), Panzer Elite `164138Z` (55), British `164349Z` (19) |
| `garrison_repair_house` | US `20261210T163736Z` (31) |
| `held_heavy_machine_guns` | US `20261210T175422Z` (11), Wehrmacht `180030Z` (11), British `181010Z` (11), Panzer Elite `181901Z` (11) |
| `infantry_behaviour` | US `20261210T174259Z` (16, failed), Wehrmacht `174518Z` (16), British `174726Z` (16), Panzer Elite `174930Z` (14) |
| `options_replay` | recorded with the options `20261210T183100Z` (2), replayed `183250Z` (2) |
| `smart_retreat` | Panzer Elite `20261210T143320Z` (55), US `173625Z` (60, failed), Wehrmacht `173830Z` (60), British `174046Z` (60), US `203644Z` (60), US `203846Z` (60), US `204043Z` (60) |
| `smoke` | US `20261210T155510Z` (4), Wehrmacht `155636Z` (4) |
| `sniper_spotter` | US `20261210T175138Z` (64) |
| `squad_weapons_capacity` | US `20261210T164820Z` (11), Wehrmacht `165037Z` (11), British `165246Z` (11), Panzer Elite `165445Z` (7) |
| `squad_weapons_crews` | US `20261210T170438Z` (21), Wehrmacht `170642Z` (19), British `170843Z` (21), Panzer Elite `171050Z` (17) |
| `squad_weapons_drop` | US `20261210T165634Z` (65), Wehrmacht `165841Z` (65), British `170039Z` (65), Panzer Elite `170236Z` (65) |
| `stock_options` | RSST=0 `20261210T183435Z` (2), RSST=1 `183604Z` (2) |
| `ui_base_reinforcement` | US `20261210T162613Z` (4), Wehrmacht `162840Z` (4), British `163059Z` (4), Panzer Elite `163323Z` (4) |
| `ui_garrison_repair` | US `20261210T164535Z` (15) |
| `ui_sniper_spotter` | US `20261210T203349Z` (8) |
| `ui_squad_weapons` | US `20261210T171250Z` (2), Wehrmacht `171435Z` (2), British `171612Z` (2), Panzer Elite `171751Z` (2) |
| `veterancy_five_ranks` | US `20261210T171926Z` (25), Wehrmacht `172131Z` (66), Panzer Elite `172344Z` (29), British `172539Z` (10) |
| `weapon_production_ai_delivery` | US against the Wehrmacht AI `20261210T190308Z` (6), US against the Panzer Elite AI `190430Z` (5), Wehrmacht against the British AI `190547Z` (6), Wehrmacht against the US AI `190718Z` (6) |
| `weapon_production_delivery` | US `20261210T190843Z` (46), Wehrmacht `191026Z` (36), British `191208Z` (46), Panzer Elite `191400Z` (36) |
| `weapon_production_locks` | US `20261210T201620Z` (18), British `201828Z` (27), Wehrmacht `202201Z` (27), Panzer Elite `202539Z` (27) |
| `weapon_production_pages` | Panzer Elite `20261210T154250Z` (14), US `191536Z` (14), British `191712Z` (16), Wehrmacht `191855Z` (14) |
| `weapon_production_queue_wait` | British `20261210T202910Z` (6) |
| `weapon_production_ui` | Panzer Elite `20261210T153043Z` (8), US `203144Z` (8) |

Failed, none of them from row 5:

- `smart_retreat` US, stage 1b (`20261210T173625Z`): sent to the right point from the first decision, the
  squad stopped 21.6 m from the Barracks, 1.6 m beyond its reinforce radius; the three US runs after it
  passed. Since 2026-12-11 the point's position is the target and squads stop 8 to 16 m from it
  ([smart-retreat.md](smart-retreat.md#verification), "Where a retreat ends").
- `infantry_behaviour` US, stage D (`20261210T174259Z`): the Engineers' approach stalled at 15.7 m, as
  in ruling 159; explained and mended on 2026-12-24 ([infantry-behaviour.md](infantry-behaviour.md#when-a-plans-move-runs)).
- `ai_weapon_production` with the Panzer Elite AI failed two runs of three earlier that day (`142447Z`,
  `150957Z`), every weapon laid by the shop while the AI's squads were full, as once on 2026-12-06: the AI's
  own MP44 and anti-tank packages fill its Panzer Grenadiers, which the owner left as it is on 2026-12-11
  ([weapon-production.md](weapon-production.md#measured-2026-12-11-the-panzer-elite-ais-weapons-on-the-ground)).

## Requests of 2026-12-11

Raised by the owner after the smart retreat scene of the demo, to be fixed in the same run and shown before the
demo goes on.

| # | Request | Design | Status |
| --- | --- | --- | --- |
| 1 | A sniper in a building reaches far less than on the ground; inside it should reach and see 10 % more than on the ground (the height) | [garrison-occupants.md](garrison-occupants.md) | Decided the same day: every occupant of every structure infantry enter, with its own range and sight and 10 % more of both. Reproduced (a five-star sniper in a stock house never shot beyond the house's own sight) and built 2026-12-16 |
| 2 | An engineer's Repair on a converted house takes a cell that already did something | [garrison-occupants.md](garrison-occupants.md#the-stock-behaviour-measured-2026-12-11-and-2026-12-16) | Measured: on a converted house of every army Repair (7) and Unload (5) take free cells; on the US and Panzer Elite HQs Unload hid a production button at 5, which the owner asked to fix: moved, built 2026-12-16. The owner may report the converted house again if it recurs |
| 3 | Every house takes twice the soldiers | [garrison-occupants.md](garrison-occupants.md) | No earlier record of the request found; the soldiers doubled, the squads kept (owner, 2026-12-11). Built 2026-12-16 |
| 4 | The headquarters takes twice the soldiers too (owner, 2026-12-16, after the scene) | [garrison-occupants.md](garrison-occupants.md) | 24 instead of 12 for the US, the Wehrmacht and the Panzer Elite; the squads kept. Built 2026-12-16 |

## Requests of 2026-12-16

Raised by the owner in the `blitzkrieg_weapons` scene of the demo (US); fixed in the same run and shown again:
rows 1 to 6 accepted the same day, row 7 raised then. Rows 8 to 10 from the `squad_weapons` scene (US), shown
again and accepted the same day. Row 11 from the `blitzkrieg_vehicles` scene (US), shown again and accepted with
the US vehicles the same day; the British and the Wehrmacht vehicles accepted the same day. Rows 12 and 13 from the
Wehrmacht scene; the Panzer Elite vehicles and the Tank Commander accepted on 2026-12-17, so row 5 of 2026-12-07 is
accepted for every army. The last scene, base reinforcement in the Wehrmacht base with the bunker of row 9 of
2026-12-07, accepted the same day: the demo's scenes are done, the lobby and the launcher left to the owner's look.

| # | Request | Design | Status |
| --- | --- | --- | --- |
| 1 | The demo never full screen and never holding the mouse; a window large enough to see everything | [runtime-testing.md](runtime-testing.md#the-window-of-a-scene) | Built 2026-12-16 |
| 2 | No two units with the same icon (two mortar or machine gun teams with different weapons), in any army | [unit-icons.md](unit-icons.md) | Built 2026-12-16, every army; a check refuses a new pair |
| 3 | A building left with a submenu open shows its main page when it is selected again, in every army | [menu-reset.md](menu-reset.md) | Built 2026-12-16, every army, the vehicles' submenus too |
| 4 | Weapons on the ground look alike (M3, Sten, Thompson) | [weapon-production.md](weapon-production.md#4-new-ground-versions) | A fault of the mod (stand-in models), built 2026-12-16 |
| 5 | A soldier with the Bren stands with his arms spread | [held-weapon-models.md](held-weapon-models.md#design) | A fault of the mod since 2026-12-06, the light MG42 too; built 2026-12-16 |
| 6 | The M2 flamethrower lies as a rifle, and any case like it | [weapon-production.md](weapon-production.md#4-new-ground-versions) | With 4 |
| 7 | The Supply Yard's weapon buttons: some alike, some without the up arrow; make them one family | [weapon-production.md](weapon-production.md#5-buttons-and-strings) | Built 2026-12-16, every army; a check refuses a button outside the family |
| 8 | (From the `squad_weapons` scene.) The 57 mm gun hangs once its crew picks weapons up | [squad-weapons.md](squad-weapons.md#crews-at-their-gun-found-and-fixed-2026-12-16) | A fault of the mod since 2026-12-09, every army's guns and machine guns; built 2026-12-16 |
| 9 | The US Command Squad shows BAD UI | [unit-icons.md](unit-icons.md#icons-the-stock-game-lacks) | A stock fault; built 2026-12-16 |
| 10 | Three engineers with three flamethrowers can still buy a minesweeper: three pieces at most | [squad-weapons.md](squad-weapons.md#1-capacity) | Built 2026-12-16, every tool and army |
| 11 | (From the `blitzkrieg_vehicles` scene.) The game froze with a fatal SCAR error as a 57 mm gun was released | [squad-weapons.md](squad-weapons.md#crews-at-their-gun-found-and-fixed-2026-12-16) | A fault of row 8's rule beside an ammunition truck, every army's towed guns; fixed 2026-12-16 |
| 12 | (From the Wehrmacht's `blitzkrieg_vehicles` scene.) The tanks have a place for a man who gives them an ability; in which building is he made? | [tank-commander.md](tank-commander.md) | In none: the vehicles came without Blitzkrieg's Tank Commander. Built 2026-12-16, every army, with a place in the stock tanks too; accepted 2026-12-17 |
| 13 | It seems there are still abilities of Blitzkrieg the mod lacks | [blitzkrieg-remaining.md](blitzkrieg-remaining.md) | Surveyed 2026-12-16; the owner chose all seven groups the same day, the Company Commander trees above all ([decisions and order](blitzkrieg-remaining.md#decisions-owner-2026-12-16)); group by group: the US and the British trees built and verified on 2026-12-17, the Wehrmacht's and the Panzer Elite's on 2026-12-18, waiting for the owner's look (as built: [US](company-commanders.md#as-built-us-2026-12-17), [British](company-commanders.md#as-built-british-2026-12-17), [Wehrmacht](company-commanders.md#as-built-wehrmacht-2026-12-18), [Panzer Elite](company-commanders.md#as-built-panzer-elite-2026-12-18)); the stock tanks' orders and rounds (group 1) built and verified on 2026-12-18 ([as built](blitzkrieg-remaining.md#as-built-2026-12-18)) and accepted by the owner on 2026-12-22; the infantry's orders, packages and mechanics (group 2) built, verified and accepted by the owner on 2026-12-22 ([as built](blitzkrieg-remaining.md#as-built-2026-12-22)); the sixteen new squads (group 3) built, verified and accepted by the owner on 2026-12-23 ([as built](blitzkrieg-remaining.md#as-built-2026-12-23)); the defensive buildings and the research (groups 5 and 6) built on 2026-12-23 ([as built](blitzkrieg-remaining.md#as-built-2026-12-23-1)), accepted on their tests on 2026-12-24; the officers, retreat points and forward headquarters (group 4), the last, approved and built the same day ([as built](officers-and-retreat-points.md#as-built-2026-12-24)), so that nothing of the survey is left |

## Requests of 2026-12-17

Raised by the owner in the US `company_commanders` scene, with all 30 command points spent.

| # | Request | Design | Status |
| --- | --- | --- | --- |
| 1 | A kill still shows its experience on the map when the whole tree is bought | [company-commanders.md](company-commanders.md#design-2026-12-17) | Built and verified 2026-12-17 |
| 2 | A weapon served by infantry takes as much of the population as it has men on the screen; find every one and fix it | [crew-population.md](crew-population.md) | Built and verified 2026-12-17, every army |
| 3 | The AI uses every added ability, vehicle and squad, as a normal player would | [ai-usage.md](ai-usage.md) | Built and verified 2026-12-17 for what the mod has; part of every later group's definition of done |

**Found while testing, fixed on 2026-12-24:** the Panzer Elite's 120 mm mortar. A team whose airburst fuze was switched while it fired
obeyed no order any more, by Blitzkrieg's own data ([blitzkrieg-weapons.md](blitzkrieg-weapons.md#the-120-mm-mortars-fuze)); the AI uses the fuze since.

## Requests of 2026-12-25

| # | Request | Design | Status |
| --- | --- | --- | --- |
| 1 | Playing with friends over the internet without Tailscale, with RustDesk as the only tool, by changing the game's own network layer | [rustdesk-play.md](rustdesk-play.md) | Built 2026-12-25 ([plan](plans/2026-12-25-rustdesk-play.md)) and played for 20 minutes between two PCs over real RustDesk on 2026-12-26, a loss of the internet included. Open: the friends' evening, after which the Tailscale setup may go |
