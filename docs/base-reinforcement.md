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

Status: **approved by the user on 2026-12-01**; built by
[`plans/2026-12-01-base-reinforcement.md`](plans/2026-12-01-base-reinforcement.md). Not released
([`changes.md`](changes.md)).

## Decisions (user, 2026-11-30)

- Wanted: "when damaged units reach the base, inside the radius of its abilities, their lost
  soldiers are replaced automatically"; this is "a paid upgrade in the base itself". And "when a
  squad is inside a building that gives it the ability to replenish its numbers, it can do so from
  inside: there is a reinforce button, just like when standing near the building, and inside the
  building the soldiers are added up to the squad's capacity. This is natural and should have been
  there from the start." For every army, checked in every mode.
- Automatic reinforcement: only around the HQ, in the HQ's own reinforce radius (25 m; the British
  HQ is their HQ truck).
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
  British HQ truck. 150 manpower, 25 fuel, 45 s. Bought once per player.
- Afterwards, whenever one of the player's squads is short of soldiers and inside the reinforce
  radius of one of the player's HQs (25 m), it reinforces on its own: one soldier is ordered, paid
  and trained as if the player had pressed Reinforce; when that soldier has arrived and the squad is
  still short, the next is ordered.
- With too little manpower nothing is ordered and nothing is held back; the order goes in as soon as
  the manpower is there.
- Squads that cannot reinforce (retreating, loading into a hold, vehicles, units without
  reinforcement) are left alone, exactly as the game's own rules decide. A squad that leaves the
  radius while a soldier is in training is handled as the game handles the Reinforce button.
- A squad inside a structure or vehicle within the HQ radius is reinforced too, seated inside (this
  uses the engine change below).

**Reinforcement from inside (no upgrade).**

- Select the house, bunker or halftrack; its hold panel shows the occupants' badges. Click a badge:
  the squad's own panel opens with the game's own Reinforce button, enabled wherever reinforcing is
  possible outside (inside the radius of an own reinforcement point). Each press costs the normal
  price and the soldier arrives after the normal time, as outside.
- The soldier takes a place inside at once. The squad never steps out. Other squads in the same hold
  stay inside at full strength; the engine may hand out the window places among them again, as it
  does when a squad enters or leaves.
- A full hold refuses the order: in the test, a halftrack holding 12 of 12 soldiers queued nothing
  and nothing broke.

## Approaches considered

| Approach | What it would do | Verdict |
| --- | --- | --- |
| Data only | No data action adds a member to a squad. `resurrect_squad_casualty` only revives recent casualties near the squad; `add_crew_action` adds a vehicle crew model; `garrison_squad_action` makes a new squad inside a halftrack | Impossible |
| SCAR on the stock engine | Every command tried on a held squad does nothing (table below) | Impossible |
| Step out and back (SCAR) | The squad unloads, takes the soldiers the moment it is out, and loads again: about 1.5 s of exit animation and under 0.5 s outside, at each arrival | Works, measured; rejected by the user for the engine patch |
| **Engine patch (chosen)** | Hedgefire's own copy of `WW2Mod.dll` without the three hold tests of the reinforcement code, plus a short routine that seats the new soldier inside | Works, measured |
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

| # | Where | Stock bytes | Patched | Effect |
| --- | --- | --- | --- | --- |
| 1 | 0x101D06A8 (`jne` after the hold test in the check) | `0F 85 D7 00 00 00` | six `NOP` | the check no longer refuses a held squad |
| 2 | 0x101D082B (`jne` after the hold test in can-produce) | `0F 85 FB 00 00 00` | six `NOP` | an order for a held squad enters the queue |
| 3 | 0x101D09E9 (`je` after the hold test in the spawn) | `74 07` | `EB 07` | a finished soldier joins a held squad |
| 4 | 0x101D0F6D, in slot +0x54 right after the spawn call at 0x101D0F5E | `8B 47 4C 51 8D 5C 24 10` | `JMP` to the seating routine, three `NOP` | the squad is seated again with its new soldier |

The seating routine (in a new code section, `.hfcave`) runs after every reinforcement spawn. If the
squad is held, it takes the steps of the engine's own instant unload (0x102FA6C0), without the move
order that function gives at its end, and then the engine's instant load:

1. the holder entity of the squad (0x1037CBD0) and its `HoldExt` (0x10014590);
2. begin the exit (0x102F9F90: moves the squad from the hold's list of squads to its exiting list);
3. release every member from the hold (0x102F9EF0, for each entity of the squad);
4. remove the squad from the hold's books (0x102FA2B0);
5. load the squad again at once (0x102FA7D0, the instant load of the game's instant-garrison
   command), which seats every member, the new one too.

It then restores every register and runs the three instructions it replaced. Nothing else in the
engine changes.

Rules the build must keep, all learned while building the experiment:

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
    sets up; while it has none the engine refuses and nothing is ordered; to be measured).
- One SCAR rule, `Data\scar\hedgefire_base_reinforcement.scar`, built from a template in
  `scripts/templates/` and imported by the mod's `scarutil.scar` beside the garrison repair rule
  (`garrison-repair.md`), with the same safety: the body runs under `pcall`, an error is printed to
  the SCAR log and stops this rule only. Every second, for each player who owns their army's
  upgrade: each of their squads that is short of soldiers (`Squad_Count` < `Squad_GetMax`), not
  reinforcing (`Squad_IsReinforcing`), accepted by the engine's own check
  (`Squad_CanInstantReinforceNow`) and within an HQ's radius of one of their HQ entities (the
  blueprint list and radii come from the build's config), gets `Cmd_ReinforceUnit(squad, 1)`: the
  game's own order, so the engine charges,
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

## Measured (2026-11-30)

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

Not measured yet (the build's cases cover them): the Wehrmacht bunker with the Defensive doctrine,
the 251 and 250 halftracks, the British carriers within an HQ radius, team weapon crews, a save and
load with an order queued, a held squad whose hold dies while an order is queued, start-up crashes
with the new DLL (`--boots`), and LAN.

## Verification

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

## Calls made here (the owner may change them)

- The upgrade's name, *Replacement Depot*, after the wartime replacement depots.
- "HQ" means each army's base HQ blueprints listed above; the British glider HQ (a doctrine call-in)
  is not included.
- The automatic order is one soldier at a time, so that nothing is paid in advance for a soldier who
  might not arrive.
- The rule runs every second: a squad waits at most a second longer than with the button.
- The upgrade's button is at command-card position 12 on every HQ. A structure's panel shares its
  grid with the in-hold abilities of the squads inside (8, 9 and 11; position 8 is the Wehrmacht
  medical kit), 2 to 5 are building controls, 7 is the garrison repair toggle, and the HQs use 1, 2,
  3, 6, 9, 10 and 11 between them; 12 is free on all 33 and is a stock position (23 stock abilities
  use it).
- The seating routine runs for every held squad's reinforcement, whatever ordered it (the button,
  the HQ rule, campaign scripts); a stock script that reinforced a held squad and expected nothing
  now gets the soldiers inside.
- The build's Python tools (`pefile`, and `keystone-engine` to assemble the routine) live in a
  git-ignored environment under `tools/`, pinned, like `tools/diag-venv`. Frida was used only to
  find why the first seating attempt failed; the build does not need it.

## Reference: the experiment that passed (2026-11-30)

The DLL measured in runs `20261130T200121Z`, `20261130T200624Z`, `20261130T211702Z` and
`20261130T214023Z` was built from the stock `WW2Mod.dll` (SHA-256 above) as follows. The build
script reproduces it; its output's SHA-256 was
`2c82e866843b61b80f19881387412e4d7ed1509926626ece085ef765ee76fc60` (written as
`HedgefireSpike.dll`; the name inside the file does not matter to the loader).

1. Patches 1 to 3 (table above), each after checking the stock bytes.
2. The certificate table (security directory, file offset 0x656E00, 0x1588 bytes, the end of the
   file) is removed and its directory entry zeroed.
3. A section header is added after the five stock ones (the header area has room): name `.hfcave`,
   virtual size 0x1000 at the old `SizeOfImage` (RVA 0x665000, so VA 0x10665000), raw size 0x200
   at the old end of the file, characteristics 0x60000020 (code, execute, read); `NumberOfSections`
   becomes 6 and `SizeOfImage` grows by 0x1000. The routine (208 bytes) is its data.
4. Patch 4: at 0x101D0F6D, `E9` with the displacement to 0x10665000, then three `90`. No relocation
   entry overlaps those 8 bytes.
5. The PE checksum is recomputed.

The routine, assembled at 0x10665000 (Intel syntax, as `keystone` takes it). `get_pc` is
0x10665007; the two import slots are read relative to it, so the code holds no absolute address:
`ebp - 0x26088b` is 0x1040477C (`EntityGroupTemp::begin() const`) and `ebp - 0x26085b` is
0x104047AC (`EntityGroupTemp::end() const`). The calls use the engine's own conventions, read from
its callers: 0x1037CBD0 and 0x10014590 take their argument in `eax`; 0x102F9F90 takes the squad in
`ebx` and two stack arguments (`ret 8`); 0x102F9EF0 takes the `HoldExt` in `esi` and four
(`ret 0x10`); 0x102FA2B0 is `thiscall` with one (`ret 4`); 0x102FA7D0 takes the squad in `ecx`, the
`HoldExt` in `edx` and three (`ret 0xc`), the first pointing at load parameters (1.0f, then zeros).

```asm
    pushal
    pushfd
    call get_pc
get_pc:
    pop ebp                          ; ebp = runtime address of get_pc
    mov eax, edi                     ; edi = the squad (set by the hooked function)
    call 0x1037CBD0                  ; holder entity, or 0 if the squad is not held
    test eax, eax
    je done
    call 0x10014590                  ; the holder's HoldExt
    test eax, eax
    je done
    mov esi, eax                     ; esi = HoldExt
    sub esp, 16                      ; scratch: a zero position, then the loop's state
    xor eax, eax
    mov dword ptr [esp], eax
    mov dword ptr [esp + 4], eax
    mov dword ptr [esp + 8], eax
    mov dword ptr [esp + 12], eax
    mov eax, esp
    push eax                         ; position (any; only picks an exit)
    push esi                         ; HoldExt
    mov ebx, edi                     ; squad
    call 0x102F9F90                  ; begin the exit; returns the exit or 0
    or ecx, 0xffffffff
    test eax, eax
    je have_exit
    mov ecx, dword ptr [eax + 0x3c]  ; exit index
have_exit:
    mov dword ptr [esp + 12], ecx
    lea ecx, [edi + 0x74]            ; the squad's entity group
    mov edx, dword ptr [ebp - 0x26088b]
    call edx                         ; begin()
    mov dword ptr [esp + 4], eax
    lea ecx, [edi + 0x74]
    mov edx, dword ptr [ebp - 0x26085b]
    call edx                         ; end()
    mov dword ptr [esp + 8], eax
release_loop:
    mov eax, dword ptr [esp + 4]
    cmp eax, dword ptr [esp + 8]
    je released
    push 1
    push 0
    push dword ptr [esp + 20]        ; exit index
    push dword ptr [eax]             ; entity
    call 0x102F9EF0                  ; release it from the hold
    add dword ptr [esp + 4], 4
    jmp release_loop
released:
    push edi
    mov ecx, esi
    call 0x102FA2B0                  ; remove the squad from the hold's books
    mov dword ptr [esp], 0x3F800000  ; load parameters: 1.0f, 0, 0, 0
    xor eax, eax
    mov dword ptr [esp + 4], eax
    mov dword ptr [esp + 8], eax
    mov dword ptr [esp + 12], eax
    mov eax, esp
    push 1                           ; trusted
    push 0
    push eax
    mov ecx, edi
    mov edx, esi
    call 0x102FA7D0                  ; instant load: seat every member
    add esp, 16
done:
    popfd
    popal
    mov eax, dword ptr [edi + 0x4c]  ; the three instructions the hook replaced
    push ecx
    lea ebx, [esp + 0x10]
    jmp 0x101D0F75
```

The first seating attempt called only 0x102FA2B0 before the load; the load then refused the squad
because it was still in the hold's list of squads (`CanLoad` at 0x102F96E0, list check at
0x102F97A3, traced with Frida). The begin-exit call (0x102F9F90, which calls 0x10257840 and
0x10257360) is what takes it out of that list.
