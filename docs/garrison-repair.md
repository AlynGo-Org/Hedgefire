# Garrison repair

Requested on 2026-11-07. An engineer squad that bought the unlock repairs the structure it
occupies: a player HQ, bunker or machine-gun nest (user decision, 2026-11-10), or a house that a
player converted into a building, the house that became an HQ (user decision, 2026-11-11). The
structure shows a **Repair** toggle on its own panel while such a squad is inside (user decision,
2026-11-09); its health rises as an HQ's does under vanilla Repair (user request, 2026-11-11), and
the toggle switches itself off at full health. Unconverted houses show no toggle. Outside, Repair is
the vanilla ability. Settings: `config/garrison-repair.json`. Build:
`scripts/build-garrison-repair.js`. In-game tests: `tests/runtime/cases/garrison_repair.scar`,
`garrison_repair_house.scar`, `garrison_repair_armies.scar` and `ui_garrison_repair.scar`
([runtime testing](runtime-testing.md)). Current design: revision 11.

## Behaviour

| Item | Setting |
| --- | --- |
| Who | US Engineers, Wehrmacht Pioneers, Panzer Elite Panzer Grenadiers and British Royal Engineers (Sappers), including their reinforcement and campaign squad variants (13 squads) |
| Unlock | US, Wehrmacht and Panzer Elite squads buy **Structure Repair Kit** (40 munitions, 20 s, unit upgrade panel position 3). British Royal Engineers use the vanilla **Expert Engineer** sergeant upgrade (75 munitions), unchanged |
| Outside a structure | The vanilla Repair button, unchanged. Never a second repair button |
| Inside | No repair button on the squad. Select the structure: while an unlocked squad is inside, its panel shows **Repair** (position 7, the repair wrench). It is a toggle: on, the button shows its lit icon and the engineers inside repair; off, or when they leave, the repair stops. No target click |
| HQ, bunker, nest | While on, health rises at the squad's rate and the spinning repair wrench shows above the structure. At full health the toggle switches itself off and the wrench stops; switched on at full health, it goes off again at once |
| Converted house | The same as an HQ: health and health bar rise at the squad's rate, and at full health the toggle switches itself off. A "Repairing" kicker pulses above the house while it is on (house models have no wrench), and at full health its broken walls come back |
| Houses in general | Every house a player can convert uses the HQ health settings (user decision, 2026-11-12): its health bar shows hit points, and it falls when they reach 0; its walls still break as it is hit. Its hit points are 2.45 times the stock value, so a Sherman needs about as many hits to bring it down as in the stock game (see [Houses](#houses)) |
| Unconverted house | No Repair toggle: only a conversion adds one |
| While repairing | The squad keeps firing (user decision, 2026-11-07). No vanilla repair penalties (triple damage taken, a small manpower drain), because the toggle may stay on |
| Rate | The squad's vanilla Repair rate on a structure, per squad and whatever its size: 5 hit points per second for US Engineers and Pioneers, 2.25 for Panzer Grenadiers (6.5 after Advanced Repair), 10 for Royal Engineers with Expert Engineer. Two unlocked squads inside do not add up |
| Structures | 37 player structures: 30 HQs of the US, the Wehrmacht and the Panzer Elite (with their campaign variants, except the Panzer Elite HQ of the Hell's Highway mission) and 7 bunkers and machine-gun nests; and every house a player converts, out of 234 convertible house blueprints |

Panzer Elite has no dedicated engineer squad. Panzer Grenadiers build and repair for
that army, so they get the kit (user decision). Tank Busters and Luftwaffe squads do not. The
British HQ is a truck, their gun nests take no infantry, and the British cannot convert houses, so
no British structure gets the toggle: Royal Engineers can use it only inside another player's
structure, which in a real game means an ally's in a team game (not tested, see
[Not verified in game](#not-verified-in-game)).

## Mechanism

Attribute data for the ability mechanics, as in the stock and Blitzkrieg data, and one SCAR rule
where data cannot express the behaviour. Each part rests on a precedent in the stock or Blitzkrieg
data (`docs/blitzkrieg-architecture.md`, patterns 3 and 8) and on a measurement in game
([measured in game](blitzkrieg-architecture.md#measured-in-game)).

| Part | Data | Precedent and evidence |
| --- | --- | --- |
| Crew mark (squad) | `hedgefire_garrison_crew_kit` and `_expert`, one per unlock: hidden, always_on, `all_entities`, `enable_in_hold`; usage requirements garrisoned and the unlock. Entering: an area target (`entity_targets = true`, radius 5, allied `building` or `ambient_building`) adds the crew marker `hedgefire_repair_crew` to the structure or house. Leaving: an area target over buildings and houses that are not enemy removes it, and a `requirement_action` drops the repair order from the squad | Vanilla `commonwealth_bren_capture_enable` (infantry inside a Bren carrier find it, radius 2); Blitzkrieg `axis_ammunitions_supply` (`entity_targets` for buildings) and the Churchill AVRE (critical actions in a requirement action of an ability list) |
| Structure toggle | `hedgefire_structure_repair` in the first free ability slot of each of the 37 structures, position 7, shown by the crew marker (`required_entity_upgrade`, `usage_and_display`). Its button shows `ui_info.icon_name` while on and `ui_alternate_icon` while off, so `icon_name` is the lit wrench (`icon_ability_allied_repair_hover`) and `ui_alternate_icon` the plain one. On: an area target (allied infantry, radius 5) gives the squads inside the repair order; the game takes it back when the toggle goes off | Blitzkrieg `building_submenue_fhq`: a house toggle shown by an entity upgrade that reaches the squads inside with the same search. Blitzkrieg's toggles light up while on the same way (`hold_ground`: `icon_name` the `_hover` texture); measured with `probe_toggle_icon` |
| House toggle | `hedgefire_structure_repair_converted`: the structure toggle with the house help text, shown by the crew marker and one of the conversions (nested `required_binary_expr` or) on the house's first page (since 2026-12-24), and a repeating "Repairing" `kicker_message_action` in its `start_self_actions`. The conversion upgrades (`convert_ambient_building`, its Panzer Elite and Hell's Highway church versions, and since 2026-12-24 the Airborne Company's: [officers-and-retreat-points.md](officers-and-retreat-points.md#forward-headquarters-1)) add it to the house with a `replace_ability_action` that removes nothing | Blitzkrieg's `convert_ambient_building` adds `building_submenue_fhq` to the house the same way, and gates on the conversion inside nested binary expressions (`50mm_pak38`). Stock toggles put kickers in `start_self_actions` (`commonwealth_building_toggle`); `button_enemy_vehicle` repeats one with `loop_interval` |
| Repair order | Slot item `hedgefire_repair_order` (from `commonwealth_expert_wrench`): no slot space, one per squad, never dropped, no icon | Blitzkrieg marker slot items `forward_hq` and `slit_trench` |
| Crew repair (squad) | One per vanilla repair (`hedgefire_garrison_repair`, `_pe`, `_pe_improved`, `_over_repair`): hidden, always_on, `all_entities`, `enable_in_hold`; usage requirements garrisoned, the unlock and the repair order. Its area target over allied buildings and houses (as the mark's) applies two critical actions to the structure: one exclusive health regeneration modifier, value = vanilla heal amount / 8, and `animator_set_state` `Blowtorch_State` `Active` (undone to `Inactive`). Both go when the ability ends | Blitzkrieg `triage_center` (regeneration through an area target). Vanilla Repair sets `Blowtorch_State` to `Active` on its target; the HQ, bunker and nest models then play their `repair_icon` (`fx_ui\repair_ring_01`, the spinning wrench). Measured: value v heals 8 v hit points per second; exclusive modifiers do not stack |
| Houses | The 234 convertible house files take the stock HQ health settings: `building_destruction_ext.use_panel_health_system = false`, `health_ext.can_repair = true`, and `hitpoints` times 2.45; nothing else changes. Two campaign towers (`concrete_1x2_tower_01/02_sp_m07`) already use hit points in vanilla and only become repairable | Every stock HQ has these settings. Measured in game: the regeneration modifier then repairs a house at the vanilla rate, as an HQ ([Houses](#houses)) |
| SCAR rule | `scripts/templates/garrison-repair.scar`, filled in by the build and written to `Data\scar\hedgefire_garrison_repair.scar`; the mod's copy of the stock `Data\scar\scarutil.scar` imports it, one line after the stock `import("GarrisonBuilding.scar")`. Every 0.5 s, for each structure that holds a squad with the repair order and is at full health (`Entity_GetHealthPercentage` 1): a converted house gets its walls back (`Entity_BuildingReset`), and the toggle is stopped (`Entity_StopAbility(entity, ability, false)`). An error stops this rule only and is printed to the SCAR log | Every mission and win condition imports `scarutil.scar`; Blitzkrieg ships its own copy of it. `Entity_BuildingReset` keeps the conversion, the owner, the squads inside and the production queue (`probe_house_reset`) |
| Structures | The structure toggle in a free ability slot; nothing else changes. Every selected structure is repairable in vanilla (`can_repair = true`), so the modifier raises its health with its health flags untouched | Measured on an HQ and a bunker: 5 hp/s |

Vanilla Repair has no `enable_in_hold`, so it never shows inside.

**Crew repairs** and the squads that own them:

| Vanilla | Crew repair | Squads | Unlock |
| --- | --- | --- | --- |
| `repair_ability` (and Pioneers' `repair_ability_pioneer_vet_3`, same rate) | `hedgefire_garrison_repair` | US Engineers, Pioneers | Kit |
| `repair_ability_pe` | `hedgefire_garrison_repair_pe_unimproved`: runs while the player owns neither repair improvement | `panzer_grenadier_squad`, `panzer_grenadier_squad_elite` | Kit |
| `repair_ability_pe_improved` | `hedgefire_garrison_repair_pe_improved`: runs while the player owns Advanced Repair or `pgrenadier_upgrade_b1u2` | the same two squads | Kit |
| `repair_ability_pe` | `hedgefire_garrison_repair_pe` | `panzer_grenadier_squad_forward_build_sp` (a campaign squad that no improvement reaches) | Kit |
| `repair_ability_over_repair` | `hedgefire_garrison_repair_over_repair` | Royal Engineers | Expert Engineer |

Over-repair's extra health above maximum is not applied: vanilla decays it in the targeted repair's
end actions, which the crew repair does not have.

**Panzer Elite repair improvements.** The player upgrades `upgrade_advanced_repair` and
`pgrenadier_upgrade_b1u2` swap the stock `repair_ability_pe` for the improved repair
(`replace_ability_action` with `requires_removal`, in a filter action per squad type); the build
leaves both upgrades vanilla. The squads they reach own both gated crew repairs instead, each with
a `required_player_upgrade` gate, as Blitzkrieg gives Panzer Grenadiers both stock repairs: the
inside rate follows the outside one at the purchase, also for a squad already on the field or
inside a structure. Revisions 7 to 10 gave the upgrades a parallel swap of the crew repairs, which
reached only the squads made after the purchase ([History](#history)).

**Structures.** Every vanilla entity under `ebps/races/` whose hold accepts infantry by command
(`disallow_load_command = false`, `enable_trigger_abilities_in_hold = true`), with unit type
`building` and an `ability_ext`, gets the structure toggle in its first free ability slot. A
structure's panel also shows the in-hold abilities of the squads inside it (positions 8, 9 and 11,
for example the Wehrmacht medical kit at 8); position 7 is free on every such structure, on every
convertible house and in every in-hold squad ability, and the build checks all three. Skipped: 6
crew emplacements that squads cannot enter by command (the British gun nests and the Wehrmacht
howitzer), and one excluded HQ, `hq_sp_hells_highway` (Panzer Elite, Hell's Highway mission), whose
override crashed two of twenty starts of the first revision 8 build. Those starts used the RGD
writer before its fix ([Houses](#houses)), which most likely caused them; the HQ has not been
tried again.

### Houses

**Why the HQ settings.** A stock house uses the panel health system: its health bar follows its
destroyed panels (on the test house each broken panel of 14 took 2/14 of the bar), it falls when
half of its panels are gone whatever its health value, a regeneration modifier does not raise it,
and SCAR can restore its panels only all at once (`Entity_BuildingReset`). So revision 9 restored a
converted house in one step after the repair work; the user's test (2026-11-11) found that wrong
and asked for a repair exactly like an HQ's, with the HQ's settings. A stock HQ has
`use_panel_health_system = false` and `can_repair = true`; a house has the opposite. The settings
belong to the house blueprint, not to one house, so every convertible house takes them, converted
or not, for every player (user decision, 2026-11-12).

**Measured with the HQ settings** (`probe_house_hq_health`, `garrison_repair_house`,
`probe_house_damage`, 2026-11-12, on `plaster_2x1_01`):

- The health bar shows hit points (`Entity_GetHealthPercentage` = health / maximum), the crew
  repair raises them at 5 hp/s (US Engineers), and the house falls when they reach 0. Its walls
  still break as it is hit, less often than its hit points drop, and they stay broken while its
  health rises; the SCAR rule rebuilds them at full health.
- Each Sherman hit took 175 hit points, whatever the house's maximum. The stock house fell after
  about 7 hits (35 s); with the HQ settings and its stock 500 hit points after 3 (16 s); with 1225
  (2.45 times) it stood until the 7th (175 left after 40 s). So the hit points of every panel house
  are multiplied by 2.45: 231 houses go from 500 to 1225 and one from 800 to 1960. Other weapons
  (infantry anti-tank weapons, artillery, explosives) were not measured; their effect on houses now
  follows hit points rather than panels.
- 20 starts with all 234 house overrides (run `20261111T221844Z-boots`), then 30 with the final
  build (run `20261111T224905Z-boots`), crashed none.

**The RGD writer bug.** Revisions 7 and the first revision 9 draft also overrode houses, and every
rebuilt house misbehaved in game: with `regeneration_disabled = false` it took no damage at all,
with only an added ability no panel fell under a tank's fire and the house then collapsed at once,
and starts crashed far more often (12 of 30 in revision 7). A byte-for-byte copy of a stock house
file behaved like the stock house, which pointed at the files our build wrote. The cause was the
bundled RGD Suite writer: building files list each panel's vertices in tables keyed 1, 2, 3, ...,
which the stock files type `table_int` (101); the reader reports them as plain tables (100), and the
writer typed a table `table_int` only when its *parent* table had numeric keys, so every rebuilt
building file had panel vertex lists of the wrong type. The data checks could not see it, because
they compare decoded data, where both types read the same. The fix
(`patches/rgd-suite-preserve-table-int.patch`) also types a table `table_int` when its own keys
are all numeric; the writer then rebuilds all 5,268 stock attribute files byte for byte, and
`scripts/verify-toolchain.js` now checks exactly that. The build refuses to run without the patch:
it first rebuilds a stock house unchanged and compares the bytes. The 30 HQ overrides, which embed
panel data too, were rebuilt with the fix (the 7 bunkers and nests carry none).

**Visuals.** House models have no repair icon (no `Blowtorch_State`), and a UI decorator on the
structure decorator's only art object (`boobytrap`, which the booby trap uses) showed nothing above
a garrisoned house, so the house toggle pulses the "Repairing" kicker (`probe_house_kicker`).

**Large houses (2026-12-26).** The toggle gives its order to every squad with a man within a radius of the structure's middle, and until this day
that radius was 5 m, the forward HQ's. In a large house no man stands so near: 6 to 9 m away in a 4x2 house, 7 to 13 m in a 6x3 house, so that
the button lit up, "Repairing" showed and nothing was repaired. Found in Stonewall, whose bank is a 4x2 house; one house of each of
five sizes measured by `probe_house_repair_sizes` (run `20261226T033256Z`: 2x1, 2x3 and 3x3 repaired, 4x2 and 6x3 not). The radius is
15 m now, for houses and structures alike. The order then also reaches engineers in a house beside it, who repair theirs as well while the toggle is
on; the SCAR rule puts walls back only where one is missing, so such a house at full health is left alone. After the change all five sizes are repaired (run `20261226T035634Z`).

## History

- **Revisions 1-4** used a separate timed **Repair Structure** ability that healed the occupied
  structure through `use_hold_action`. User test (2026-11-07): two repair buttons outside after the
  purchase, and nothing happened inside.
- **Revision 5** swapped vanilla Repair for a copy with the Panzer Elite building booby trap's
  flags. User test (2026-11-07): inside, it asked for a target and clicking the structure did
  nothing: a targeted repair walks its casters to the target, which a garrisoned squad cannot do.
- **Revision 6** gave the squad an in-structure toggle whose area target action healed allied
  structures within 5 m. User test (2026-11-09): the button was on the squad (the user wants it on
  the structure), it turned pink when switched on, and nothing was repaired. Causes: no
  `ui_alternate_icon`, and an area search with `entity_targets = false`, which finds squads only.
- **Revision 7** moved the button to the structure, on all 284 garrisonable structures, houses
  included. The [runtime harness](runtime-testing.md) found, one by one: `heal_action` does nothing
  to a structure reached by an area target; a requirement gate in the subactions never ran; houses
  do not regenerate with `regeneration_disabled`; the crew mark stayed on a released house; a
  squad that walked away from a switched-on bunker kept the order; and the toggle clashed with the
  medical kit at position 8. User test (2026-11-10): houses took no damage at all, the spinning
  repair icon never showed, and only the houses that became HQs should get the ability. (The houses'
  missing damage came from the RGD writer bug found in revision 10.)
- **Revision 8** limited the feature to the player HQs, bunkers and nests (user decision,
  2026-11-10), left every house stock, and set the structure's `Blowtorch_State` while it is
  repaired, as vanilla Repair does, so the spinning wrench shows. User test (2026-11-11): on a
  machine-gun nest the wrench kept spinning after the repair was complete, and a house the user had
  converted into an HQ, with unlocked engineers inside, showed no Repair: the user meant converted
  houses, not the player HQ buildings.
- **Revision 9** (user decision, 2026-11-11: converted houses, HQs, bunkers and nests) added the
  house toggle through the conversion upgrades and a SCAR rule that ended a repair at full health and
  restored a converted house in one step after the repair work. `Entity_StopAbility` with two
  arguments raised a fatal SCAR error that paused every script; it takes three, and the rule stops
  itself on any error. User test (2026-11-11): a house at 50 % jumped to 100 % at once; the repair
  must be exactly an HQ's.
- **Revision 10** (user decision, 2026-11-12) gives every convertible house the HQ health settings,
  with hit points scaled to the stock durability, lets the crew repair reach houses, and reduces the
  SCAR rule to ending the repair at full health and rebuilding a converted house's walls then. On
  the way it found and fixed the RGD writer bug behind the earlier house failures. User test
  (2026-11-12): right; test the other armies.
- **Revision 11** (2026-11-12) came from running every army in game (`garrison_repair_armies`).
  Panzer Grenadiers that were on the field when the player bought Advanced Repair kept repairing
  inside at 2.25 hit points per second, while squads made afterwards repaired at 6.5: the
  upgrades' swap of the crew repairs, an always_on ability, reached only new squads
  (`probe_pe_improvement`, `probe_pe_ownership`). The squads now own both crew repairs, gated on
  the player upgrades, and the upgrades stay vanilla. The screenshots also showed the button the
  wrong way round since revision 7: a toggle's button shows `icon_name` while on and
  `ui_alternate_icon` while off (`probe_toggle_icon`), so the lit wrench showed while the toggle
  was off; the two icons are swapped. (Revision 10's report that the button "lights when on" was a
  misreading of the same screenshots.)

Display gates learned on the way: a top-level `required_in_state.garrisoned` with
`usage_and_display` did not hide a button (revisions 2 and 3); squad-upgrade and
player-upgrade display gates do.

## Verification

**Build checks.** `node scripts/build-garrison-repair.js --check` decodes the built files and asserts:

- the RGD writer rebuilds a stock house byte for byte (the writer patch is present);
- each crew mark is a buttonless always_on, in-hold, `all_entities` ability that requires being
  garrisoned and its unlock; entering marks the sample targets "own bunker" and "held house",
  leaving unmarks them (also a released house), and leaving drops the repair order;
- each crew repair also requires the order; its one action is the area search over buildings and
  houses with the exclusive health regeneration modifier, whose rate equals the vanilla heal
  amount, and the repair icon state, set `Active` and undone to `Inactive`;
- both toggles sit at position 7 with vanilla Repair's name, the lit wrench as `icon_name` (shown
  while on) and the plain one as `ui_alternate_icon` (shown while off), both present in
  `WW2Art.sga`, and order allied infantry; for every combination of the crew marker and the three
  conversions, the structure toggle shows exactly with the crew marker and the house toggle
  exactly with the crew marker and a conversion; only the house toggle has the kicker; position 7
  is free on every structure, every convertible house and in every in-hold squad ability;
- each of the 37 structure files is a player structure, repairable in vanilla, and differs from
  vanilla only in its ability list, by the toggle; each of the 234 house files differs from vanilla
  only by the HQ health settings and the scaled hit points (no ability); each conversion upgrade
  differs from vanilla only by the action that adds the house toggle;
- the mod's `scarutil.scar`, read back, is the stock file plus the import, right after the stock
  garrison helper's; the module lists exactly the 37 structures and calls what the rule needs;
- the kit changes no ability; Expert Engineer and both Panzer Elite repair improvements stay
  vanilla (the build writes no file for them); the squads an improvement reaches own the two gated
  Panzer Elite crew repairs and not the ungated one;
- **simulation**: for each of the 13 squads, every order of its unlock and repair improvements, every
  prefix of that order, every player-upgrade state in which the vanilla squad shows one repair
  button, with and without the order: outside exactly one repair button, always vanilla; inside
  none on the squad; inside exactly one mark runs when unlocked and none otherwise, so the
  structure toggle and a converted house's toggle show exactly then and an unconverted house's
  never; exactly one crew repair runs when unlocked and ordered, at the rate of the vanilla Repair
  shown outside in the same state (144 states).

`node scripts/verify-toolchain.js` rebuilds all 5,268 stock attribute files and requires each data
chunk to come out byte for byte (it caught the writer bug once that comparison was added).

**Mutation runs** (2026-11-12, revision 11) plant one defect at a time in the build and confirm
the checks fail; where a read-back would name the defect at once, it is removed too, so the
simulation must catch it. All 31 were caught: the revision 6 squad-only search, an empty off
icon, the two icons the wrong way round (revisions 7 to 10), a toggle shown without a crew, a
repair that ignores the toggle, Panzer Grenadiers repairing inside at the US rate, the improved
crew without its gate, the unimproved crew without its gate, the squads an improvement reaches
given the base crew only, revision 10's crew swap, an unscaled modifier value, a stacking
modifier, a changed health flag on a structure, a missing repair icon state, an icon state never
undone, the toggle at position 8, a mark that does not drop the order, a house toggle without the
conversion gate, a conversion left out of the gate, a conversion that adds nothing, an add that
requires a removal, no house kicker, a crew repair that misses houses, a house that keeps its
panel health system, a house that stays unrepairable, unscaled house hit points, the toggle put
into the house files, a SCAR rule that never rebuilds the walls, `Entity_StopAbility` with two
arguments, a `scarutil.scar` without the import, and the RGD writer without its patch. A control
shows why the simulation now models the swap limit: under the old model, revision 10's crew swap
passed every check. The mutation script is session tooling, not kept in the repository.

**In game** (2026-11-12, revision 11, final build, skirmish on `2p_argentan_crossroads`):

- `garrison_repair` (US Engineers in a US HQ and in a Wehrmacht bunker, 46 checks): the SCAR rule is
  loaded; inside; no mark without the kit; marked with it; no repair before the toggle; ordered
  when switched on; repairing at the vanilla rate (5 hp/s on both); the order withdrawn and the
  repair stopped when switched off; both back when switched on again; from 99 % the toggle switched
  itself off at full health and, switched on at full health, went off again; on leaving: the order
  dropped, the repair stopped, the mark removed; the rule still running at the end. Run
  `20261112T060312Z-garrison_repair`.
- `garrison_repair_house` (30 checks): a US house converted by the tester and damaged by a tank
  shows its hit points on its health bar; it is marked only with the kit; its toggle orders the
  squad; it is repaired at 5 hp/s, as an HQ; switching off stops the repair; from 99 % the toggle
  switched itself off at full health with every wall back, the house still converted and the
  tester's, the engineers still inside; leaving unmarks it. An unconverted house is marked but
  nobody can be ordered to repair it. Run `20261112T060552Z-garrison_repair_house`.
- `garrison_repair_armies`, the same links for each other army, with screenshots of the structure's
  panel while repairing and at full health:
  - Wehrmacht (52 checks, run `20261112T061700Z-garrison_repair_armies`): Pioneers with the kit in a
    Wehrmacht HQ, a Wehrmacht bunker and a house the tester converted with
    `convert_ambient_building` and a Sherman damaged: 5 hp/s on all three; the house's walls back
    at full health.
  - Panzer Elite (54 checks, run `20261112T061957Z-garrison_repair_armies`): Panzer Grenadiers with
    the kit in a Panzer Elite HQ, a Panzer Elite bunker and a house converted with
    `convert_ambient_building_panzer_elite`: 2.25 hp/s; Advanced Repair bought while they repaired
    inside the HQ raised it to 6.5 at once; squads made after the purchase repaired at 6.5.
  - British (18 checks, run `20261112T062305Z-garrison_repair_armies`): Royal Engineers with Expert
    Engineer in a Wehrmacht bunker that the test gives the British player (they have no structure
    of their own that infantry can enter): 10 hp/s.
- `ui_garrison_repair` (14 checks, run `20261112T060010Z-ui_garrison_repair`, screenshots in its
  `screens` folder): on the HQ, the bunker and the converted house, Repair shows at position 7 while
  the crew is inside, plain while off and lit while on (the button's centre has the mean colour of
  the plain or the lit texture); the health bar grows on all three; the repair effect glows above
  the HQ and the bunker while on, partly behind the squad's garrison badge, and is gone at full
  health; at full health the button is plain again and the house's broken wall is whole; Repair is
  gone after the squad left; an unconverted house's panel has no Repair. The armies' screenshots
  show the same button on every army's structures, with no other button at position 7.
- Start-up check: 20 starts of the final build, no crash (run `20261112T062507Z-boots`).
- Revision 10's runs that revision 11 did not repeat: `probe_house_damage` (an unconverted house
  with the HQ settings loses 175 hit points per Sherman hit and breaks walls as it does, run
  `20261111T224704Z-probe_house_damage`); the manual test scene `--play garrison_repair_us`, run
  once as a temporary case, sets up without a SCAR error.
- `probe_house_kicker` (run `20261111T211010Z-probe_house_kicker`): the "Repairing" kicker pulses
  above the converted house while the toggle is on and none shows in the 5 s after it is off.
- `probe_crew_casualty` (revision 7): when one engineer of the repairing squad dies inside, the
  structure keeps its mark, the squad keeps the order, and the repair goes on at 5 hp/s.

## Not verified in game

- **Variants of the tested squads**: Pioneers after Veteran Support 3, Panzer Grenadiers after
  `pgrenadier_upgrade_b1u2` (only Advanced Repair was bought in game), Elite Panzer Grenadiers,
  the campaign and reinforcement squads, and the Hell's Highway church conversion are covered by
  the build's checks and simulation only.
- **Team games**: engineers inside an allied player's structure. That is the only way British
  Royal Engineers can use the feature in a real game; the toggle sits on the structure's panel,
  which its owner commands. The harness plays one tester against one AI.
- **House durability** against weapons other than the Sherman's gun; houses other than the tested
  one, whose hit points were scaled by the same factor.
- Campaign missions and LAN: the SCAR rule runs wherever `scarutil.scar` is imported, which is
  every mission and win condition, but only skirmish was run.
- The spinning wrench plays at the model's own marker, where the garrison badge of the squad
  inside also sits, so the badge hides part of it. Moving it would need a change to the stock
  model.
- `replace_ability_action` with `requires_removal` adds only when the removal happened, as vanilla
  Panzer Elite Advanced Repair relies on. (That it cannot remove an always_on ability a squad
  owns was measured, and the simulation models it.)
- The unnamed target-expression flag `0x62E649F3` does not change how an expression evaluates.

Allied structures within 5 m of the engineers, other than the occupied one, also get the crew
marker: their own panels then show Repair, and switching it on there orders the squad too.

## Player check

- **Skirmish, US, Wehrmacht, Panzer Elite:** garrison your damaged HQ (or a bunker) before the
  unlock: no Repair on the squad or the structure. Buy the kit: select the structure, Repair shows
  on its panel at position 7, plain; switch it on: the button lights, the wrench spins above the
  structure and health rises while the squad keeps firing; at full health the button goes plain and
  the wrench stops. Leave: Repair disappears from the panel; the squad shows one vanilla repair
  button.
- **British, team game:** Royal Engineers with Expert Engineer inside an ally's HQ, bunker or
  converted house: whether the ally's panel shows Repair, and who can switch it, is untested.
- **Converted house:** convert a house, let it be damaged, put kit engineers inside: Repair shows;
  switch it on: "Repairing" pulses above the house and its health bar grows as an HQ's; at full
  health the walls come back and the button goes off. An unconverted house shows no Repair; any
  house now shows its hit points and falls when they run out.
- **Campaign:** start fresh missions with engineers.
- **LAN:** identical files on every peer.

## Commands

From `Hedgefire/Source`:

```powershell
python .\scripts\manage.py snapshot
node .\scripts\build-garrison-repair.js --write
node .\scripts\build-garrison-repair.js --check
python .\scripts\manage.py deploy
python .\scripts\manage.py check
python .\scripts\run-runtime-test.py garrison_repair
python .\scripts\run-runtime-test.py garrison_repair_house
python .\scripts\run-runtime-test.py garrison_repair_armies --race axis --enemy-race allies
python .\scripts\run-runtime-test.py garrison_repair_armies --race axis_panzer_elite --enemy-race allies
python .\scripts\run-runtime-test.py garrison_repair_armies --race allies_commonwealth --enemy-race axis
python .\scripts\run-runtime-test.py ui_garrison_repair
python .\scripts\run-runtime-test.py --boots 30
```

Strings 19020100-19020105 live in the shared `Hedgefire.ucs`; each feature owns an
ID range in `scripts/lib/localization.js` and replaces only its own lines.
