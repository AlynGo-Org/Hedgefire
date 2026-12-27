# Blitzkrieg architecture (reference)

How the Blitzkrieg Mod team builds features on Company of Heroes 2.602, and which of
their patterns this project adopts. Studied on 2026-11-07 at the user's request.

The base stays the original Tales of Valor data. Blitzkrieg data and assets may be
copied when useful (user decision, 2026-11-07), only as self-contained copies; see
[Copying from Blitzkrieg](#copying-from-blitzkrieg).

## Sources and method

Read-only. Nothing in the installed `Blitzkrieg/` folder was changed.

- `Blitzkrieg.module` (Blitzkrieg 5.3.6) and the strings inside `Blitzkrieg Launcher.exe`.
- Archive listings through the RGD Suite `SgaArchive` reader.
- SCAR libraries extracted from `BKDataPatch.sga` and compared with the originals in
  `WW2/Archives/WW2Data.sga`.
- Attribute archives extracted for study (git-ignored), patch over base:

  ```powershell
  .\rgd.cmd extract-sga ..\..\Blitzkrieg\Archives\BKAttrib.sga local\reference\blitzkrieg\base
  .\rgd.cmd extract-sga ..\..\Blitzkrieg\Archives\BKAttribPatch.sga local\reference\blitzkrieg\patch
  ```

## Packaging and launch

| Item | Blitzkrieg | This project |
| --- | --- | --- |
| Engine code | Stock `WW2Mod` DLL (`DllName = WW2Mod`) | Hedgefire's own patched copy, `Hedgefire\HedgefireMod.dll` (`docs/base-reinforcement.md`) |
| Attributes | Loose `Blitzkrieg\DataAttrib` (30 hot-fix files, no houses) over archive layers `BKAttribMOD1`, `BKAttribPatch`, `BKAttribDLC2`, `BKAttribDLC1`, `BKAttrib` (with its 261 house overrides), then the stock archive. Missing layer names are tolerated and reserved for later patches | The same in a release since 2026-12-27, `HFAttrib` ([release.md](release.md#the-archives)); loose `Hedgefire\DataAttrib` in the development copy, including 234 house overrides (garrison repair) |
| Data and art | Loose `Blitzkrieg\Data` over `BKDataPatch`, `BKData`, `BKArt*` and the stock archives; one archive per map | The same in a release: `HFArt`, `HFSound`, `HFData`, one archive per map; loose `Hedgefire\Data` in the development copy |
| Launch | .NET launcher: `RelicCOH.exe -mod Blitzkrieg -dev -nomovies` (or through Steam) | The Hedgefire launcher (on the development PC it has the kit prepare the mod without a window first), or `Start-Mod.cmd`: `RelicCOH.exe -mod Hedgefire -dev`, the game's own executable carrying Hedgefire's patch, the untouched original kept beside it as `RelicCOH.exe.original` (`docs/game-options.md`) |
| AI scripts | Changed `ai/*.ai` in `BKData.sga` | Three stock files with listed edits (`config/ai-scripts.json`) and two modules of its own, loose in `Hedgefire\Data\ai`: the weapon purchases, and Blitzkrieg's AI functions its copies name ([rule 12](#copying-from-blitzkrieg)) |

The owner's decision of 2026-12-07: Hedgefire's behaviour and file structure are to be exactly like
Blitzkrieg's; the release and packaging changes that follow are discussed with the owner after the
current work. The first step is built (2026-12-07): Hedgefire starts from the game's own
`RelicCOH.exe` with its patch, as Blitzkrieg starts from `RelicCOH.exe`
([game-options.md](game-options.md#decisions-owner-2026-12-07-after-testing-from-the-desktop-shortcut)).

Loose override folders and `-dev` are the same deployment model. Loose house overrides
once made the game crash at start-up far more often; the cause was this project's RGD writer, which
wrote the panel vertex lists of building files with the wrong table type
([crashes](runtime-testing.md#crashes), fixed by `patches/rgd-suite-preserve-table-int.patch`).
With the fix, 234 loose house overrides start without a crash.

## SCAR scope

Blitzkrieg changes only these SCAR files, and no gameplay mechanic is implemented in SCAR:

- `Data\scar\luaconsts.scar`: blueprint constants for the new units (about 1,250 added
  lines), so the stock scripts and win conditions can refer to them.
- `Data\scar\wcutil.scar`: new structures counted by the annihilation win conditions.
- `Data\scar\scarutil.scar`: comments out the `-dev` cheat script import.
- `Data\scar\winconditions\`: custom annihilation and victory-point variants.

Features are attribute data, and SCAR stays in its standard places. This project follows the
same split (rule in the game root's `AGENTS.md`). Its one SCAR rule (garrison repair: ending a
repair at full health and rebuilding a converted house's walls, which data cannot express) is imported by
the mod's copy of `scarutil.scar`, the stock file plus one import line, as Blitzkrieg ships its own
copy of that file.

## Attribute patterns

1. **A dedicated blueprint per use.** Instead of editing a shared stock blueprint,
   Blitzkrieg adds one per squad or role. Repair alone has about 40 variants
   (`repair_ability_us_engi`, `_wh`, `_re`, `_cw_sappers`, `_combat_engineer`,
   `_defensive`, `_westwall`, ...), each with its own button position.
2. **Static ownership, gated display.** A squad owns every variant it may need.
   Requirements with reason `usage_and_display` decide which one shows:
   `required_player_upgrade` (for example `veteran_support_3`, `axis_defense`),
   `required_squad_upgrade` (marker upgrades, pattern 3), `required_slot_item` (with
   `display_requirement = true`), `required_entity`, and `required_binary_expr` /
   `required_unary_expr` combinations. Example: Panzer Grenadiers own both
   `repair_ability_pe` and `repair_ability_pe_improved`, gated on the player upgrade
   `upgrade_advanced_repair`; the stock game swaps them instead. Garrison repair (revision 11)
   gates its two Panzer Elite crew repairs the same way, because a swap did not reach the
   always_on abilities of squads that already existed ([measured in game](#measured-in-game)).
   `required_in_state` appears as a top-level requirement only with reason `usage`. Nested
   inside `required_unary_expr` / `required_binary_expr` it also appears with
   `usage_and_display`, as `not garrisoned` OR'd with slot-item or marker conditions
   (`ally_throw_satchel_charge`, `ambush_camo_timed_commandos`). This project's tests
   showed that a top-level garrisoned display gate does not hide a button (revisions 2 and 3
   of `docs/garrison-repair.md`), so a state-dependent button here uses a marker (pattern 3).
3. **State through marker squad upgrades.** An ability adds a marker upgrade when it
   starts (`upgrade_add`) and removes it when it ends (`upgrade_remove`); other
   abilities gate on the marker. Examples:
   - `squad_submenue`: a toggle, usable inside structures, at position 9. It adds
     `ability_lock_out_submenue`, which switches the visible button set (a submenu).
   - `hold_ground`: a toggle that adds `ability_lock_out_holdground`, which blocks sprint.
   - `building_submenue_fhq`: a toggle at position 8 of the panel of a house converted to a
     forward HQ, shown by `required_entity_upgrade`. Blitzkrieg's `convert_ambient_building`
     upgrade adds it to the house with a `replace_ability_action` that removes nothing, so no house
     file needs it. On, it adds `ability_lock_out_submenue_fhq` to the house itself and, through an
     area target action (radius 5, allied infantry), to the squads inside the house; off removes
     both.
   - `axis_stormtrooper_halftrack_medic_aura`: always_on; when its usage requirement
     (not moving, not in combat) fails, its `end_self_actions` add `ability_lock_out_truck`.

   Marker upgrades: `ability_lock_out`, `_camo`, `_counter_battery`, `_holdground`,
   `_submenue`, `_submenue_fhq`, `_truck`.
4. **Permanent progression through swaps.** `replace_ability_action` with
   `requires_removal = true` in squad veterancy ranks: for example US Engineers swap
   `repair_ability` for `repair_ability_pioneer_vet_3` at rank 4, and sprint for `_vet3` at rank 3.
   A player upgrade's swap of an always_on ability reaches only the squads made after it; the
   squads already on the field keep the old one ([measured in game](#measured-in-game)).
5. **Effects while garrisoned.** An always_on ability usable inside structures runs a
   `requirement_action` gated on `required_in_state.garrisoned` and
   `required_in_cover` (`tp_garrison_cover`), which applies modifiers (`building_camo`).
6. **Content around a unit.** New blueprints, art in their own archives, strings per
   language under `Locale\`, constants in `luaconsts.scar`, and AI plans and
   personalities under `Data\ai` and `Data\squadai`.
7. **Camera.** A `Data\camera.lua` override with `DistMax = 60`: the same file and value
   as this project's camera zoom (`docs/camera-zoom.md`).
8. **Area actions instead of a target click.** `action\ability_action\target.lua` with
   `area_info` (circle and radius), `do_recalc_targets` and a `target_info` filter runs its
   `subactions` on every unit it finds around the caster, for as long as the ability runs.
   Vanilla puts only critical actions in `subactions`; Blitzkrieg also puts ability actions
   there (`heal_action`, `requirement_action`, `upgrade_add`, `upgrade_remove`, ...).
   - `commonwealth_hull_down_churchill_avre`: a toggle whose area target (radius 20) runs
     `heal_action` (5) on every allied vehicle: repair without a target click.
   - Vanilla `commonwealth_bren_capture_enable`: always_on, `all_entities` and usable inside a
     hold; British infantry inside a Bren carrier reach the carrier with radius 2. Blitzkrieg's
     in-garrison `building_camo` also uses `all_entities`.
   - **`entity_targets` decides what an area search finds.** With `false` it finds squads
     (infantry, vehicles); every search in the stock and Blitzkrieg data that must reach
     buildings sets `true`. `axis_ammunitions_supply` shows both side by side: radius 20,
     `false` for allied vehicles, `true` with `is_building` for buildings.
   - A `requirement_action` inside the subactions is re-evaluated for each target over time:
     the Blitzkrieg triage center heals only infantry that stand still. Vanilla
     `villers_bocage_self_repair` heals inside a `requirement_action` with
     `kill_action_on_failed_requirements` that stops and restarts the heal with its requirement.
     Over structures it failed in game: such a `requirement_action` never ran its ability
     actions, and `heal_action` there did nothing ([measured in game](#measured-in-game)).
   - Area-applied slot items have no explicit removal anywhere (`slot_item\slit_trench`,
     `slot_item\forward_hq`): the game removes them when the ability ends, but not from a
     target that walks out of the area while it still runs ([measured in game](#measured-in-game)).
     Area-applied `upgrade_add` is not removed either, so the forward HQ removes its upgrades in
     its end actions.
9. **Long gun range with short sight.** Blitzkrieg lowers tank sight to 20 m (stock 35) and lengthens
   cannon range (Sherman 60, Tiger 65), and lets its tanks, tank destroyers and anti-tank infantry see
   enemy vehicles at 70 to 90 m through `sight_ext.extended_sight` (`extended_sight_radius`, with
   `extended_sight_target_info` = enemy and `has_unit_type` vehicle); its snipers see enemy infantry at
   80 m the same way. The stock game uses the mechanism only for Panzer Elite infantry and crews
   (vehicles at 70 m, `tank_awareness` at 90 m) and the 250 Vampire (infantry at 80 m). This project
   lengthened tank and anti-tank gun range without it on 2026-11-22 and withdrew the change on
   2026-11-26 (`changes.md`, Removed).

None of Blitzkrieg's repair abilities works from inside a structure or repairs houses.
This project's in-structure repair combines patterns 1, 2, 3 and 8 (`docs/garrison-repair.md`).

**Toggle icons.** Every stock and Blitzkrieg toggle with a button sets `ui_alternate_icon`. The
button shows `ui_info.icon_name` while the toggle is on and `ui_alternate_icon` while it is off
([measured in game](#measured-in-game)). The stock names follow that rule (`camouflage_toggled`:
`camouflage_on` / `camouflage_off`; `ambush_camo_toggled`: `_enabled` / `_disabled`; hull down
shows `hull_down` while off and `hull_down_release` while on), and 32 Blitzkrieg toggles
(`hold_ground`, `hmg_camouflage_toggled`, `building_submenue`) put a lit `_hover` texture in
`icon_name` and the plain one in `ui_alternate_icon`, so their button lights up while on. The two
stock toggles without one have no button. Revision 6 of `docs/garrison-repair.md` left it empty,
and its button showed a missing (pink) texture.

A targeted ability is not a precedent for acting on the caster's own structure. The Panzer
Elite building booby trap has `garrison_target` and `enable_in_hold`, but a garrisoned squad
could not cast a targeted Repair with those flags on its own structure (revision 5 test).

## Measured in game

- **Names the engine knows only by a file** (2026-12-22, `infantry_auras`; `WW2Mod.dll` 0x10250590 loads the folders, 0x10250280 looks a name up
  and answers -1 for one without a file). `type_unit_class` (unit types), `shared_timers`, `type_construction`, `type_holdable`,
  `type_veterancy`, `type_target_weapon` and a dozen more hold an empty file per name. A unit type without one is in no order's reach
  (`action/ability_action/target.lua` finds nobody), while `Entity_IsOfType`, which compares the text, says yes; a timer without one is
  shared by no two orders. No reference names such a file, so that following references does not find it:
  `scripts/check-blitzkrieg-references.js` checks the names, `config/blitzkrieg-copies.json` `registered_names` lists the copied ones.
- **An order Blitzkrieg holds on the soldier stays on the soldier** (2026-12-22, `infantry_orders`): on the squad's list the engine asks none of
  its conditions (the grenades, the Panzerfaust 100, the HHL3 fired without their research).
- **An order that marks each man** (`upgrade_add` with `apply_to_entities_in_squad`, `validate_actions`) is refused, without a word, for soldiers
  without an `upgrade_ext` (the Tank Busters' ambush, `infantry_camouflage`); camouflage needs a `camouflage_ext` on each man, and without it
  the order runs and hides nobody.
- **A squad in Hold Position does not retreat** unless its `squad_retreat_ext.actions` end the order (`stop_ability_action`), as Blitzkrieg's do.
  The action names the order, so that a renamed copy of it is not ended.

A precedent shows that the engine accepts a combination; how it behaves is measured with the
[runtime harness](runtime-testing.md). Probes and cases are in `tests/runtime/cases/`; all
measured from 2026-11-09 to 2026-12-06, with US units unless a row names another army.

| Behaviour | Measured by |
| --- | --- |
| A `health_regeneration_modifier` of value v heals 8 v hit points per second | `probe_repair_rates` |
| Vanilla Repair heals its `heal_action` amount per second per squad on a structure, the same for one engineer or three (US Engineers: 5) | `probe_repair_rates` |
| Two regeneration modifiers on one entity add up (two of 0.25: 4 hit points per second) unless they are `exclusive` (2) | `probe_regen_stacking` |
| A stock house (`regeneration_disabled = true`, `can_repair = false`, panel health system) gains nothing from a regeneration modifier. A house with the HQ health settings (`use_panel_health_system = false`, `can_repair = true`) gains its hit points from one, as an HQ, and shows them on its health bar | `probe_structure_heal`, `probe_converted_house`, `probe_house_hq_health` |
| `heal_action` in an area target's subactions does nothing to a structure; a `requirement_action` there never ran its ability actions | first build of garrison repair revision 7 |
| A critical `apply_modifiers_action` placed directly in the subactions works, and its modifier goes when the ability ends | `garrison_repair` |
| Slot items applied by an area target go when the ability ends, but stay on a squad that walks out of the area while it runs | `garrison_repair` (bunker) |
| A held house belongs to its occupant and returns to the world on leaving, so a search run on leaving must accept "not enemy", not "allied" | `garrison_repair`, `probe_crew_mark` |
| A structure's panel shows the in-hold abilities of the squads inside it (the Wehrmacht medical kit at position 8), and where the structure has an order in the same cell its own is the one seen and pressed | the user's session log; ten kinds of US squads in the Airborne house, on both pages of their cards (`probe_house_guest_orders`, run `20261224T220359Z`), and its orders pressed with the 82nd inside (`forward_hqs --part inside`, run `20261224T215632Z`) |
| The moves of a squad AI plan: an element goes to cover the search finds; with none it stays, unless `always_move` (and a search radius above 0) or its target is beyond the weapons' whole range, whatever percentage of it the move names | the engine's move state and `probe_close_approach` ([infantry-behaviour.md](infantry-behaviour.md#when-a-plans-move-runs)) |
| A team weapon whose second mount gets another weapon while the gun fires: that weapon takes the gun's target, fires without a pause, and the team hears no order any more, a retreat neither. Swapping the gun's own (first) mount does no harm | `probe_heavy_mortar_move` ([blitzkrieg-weapons.md](blitzkrieg-weapons.md#the-120-mm-mortars-fuze)) |
| Of a tactic's functions the demand (added to the priority) only orders a squad's tactics, and the filter alone refuses one | the engine, 0x103267C0 and 0x103261A0; `probe_ai_barrage_purse` ([ai-usage.md](ai-usage.md#the-orders-that-were-off)) |
| An upgrade is held only by an entity with `upgrade_ext` and `upgrade_apply_ext`: a team weapon's gun has none in the stock game, and `upgrade_add` on one does nothing until they are added; its orders then see the mark by `required_entity_upgrade`, not by `required_squad_upgrade` | `mortar_fuze` |
| An archived attribute file whose recorded time is older than the stock data (time 0) keeps the stock health behaviour of a house (no regeneration), although the loaded attribute values are the override's; with a recent time it behaves like a loose file | `probe_house_panels`, `probe_structure_heal` |
| Building overrides written by the unpatched RGD writer (panel vertex lists typed `table` instead of `table_int`) raised the rate of a start-up crash in the panel loader; written with the fix, 234 house overrides crashed none of 20 starts | start-up checks (`--boots`), [crashes](runtime-testing.md#crashes) |
| Player HQ blueprints carry their own panel data inside `building_destruction_ext` (64 to 226 panels each, with -1 neighbours) although `use_panel_health_system` is false; bunkers and nests carry none. The Hell's Highway HQ (`hq_sp_hells_highway`) points to another model's panel file, and loading its override, written by the unpatched RGD writer, caused every start-up crash of the first revision 8 build | the stock attribute files, `read-crash-dumps.py` |
| Every house override written by the unpatched RGD writer misbehaved: with `regeneration_disabled = false` it took no damage at all (a Sherman fired for 40 s without effect; a stock house fell in 35 s), and with only an added ability, or with the HQ health settings, no panel fell and its health did not drop, then it collapsed at once. A byte-for-byte copy of the stock file behaved like the stock house, and so did the same overrides once written by the fixed writer | `probe_house_damage`, `probe_house_health_bar`, `probe_house_hq_health` (2026-11-10 to 2026-11-12) |
| A Sherman hit takes 175 hit points from a house with the HQ health settings, whatever its maximum; with the stock 500 the house fell after 3 hits (16 s), with 1225 it stood until the 7th, as many as the stock house took (35 s). Its walls still break, less often than its hit points drop | `probe_house_hq_health`, `probe_house_damage` |
| A house's health bar follows its destroyed panels (`Entity_GetHealthPercentage`; each of the test house's 14 panels took 2/14), and it falls when enough panels are gone, whatever its health value (it stood 20 s at 0). `Entity_SetHealth` changes the health value only; `Entity_BuildingReset` restores every panel at once and keeps the conversion, the owner, the squad inside and the production queue. No call restores one panel | `probe_house_health_bar`, `probe_house_set_health`, `probe_house_reset` |
| A conversion upgrade's `replace_ability_action` without removal adds the ability to the converted house (Blitzkrieg's forward HQ pattern) | `garrison_repair_house` |
| A house's structure decorator shows nothing for a `ui_decorator_action` on its only art object `boobytrap` while the house is garrisoned; a `kicker_message_action` with `loop_interval` in a toggle's `start_self_actions` repeats above the house while the toggle is on and stops when it goes off | `ui_garrison_repair`, `probe_house_kicker` |
| `Entity_StopAbility` takes three arguments (entity, ability, a boolean; `false` and `true` both switch a toggle off); with two, as the stock `EGroup_StopAbility` passes them, it raises a fatal SCAR error that pauses every script | `probe_stop_ability` |
| A structure model with a `Repair` behaviour plays its `repair_icon` (`fx_ui\repair_ring_01`, the spinning wrench) while the structure's `Blowtorch_State` is `Active`. Vanilla Repair sets it on its target; a critical `animator_set_state` in an area target sets it too and is undone when the ability ends. HQ, bunker and nest models have the behaviour; ordinary house models do not | `ui_garrison_repair` screenshots, the stock `.rgo` models |
| When one engineer of a garrisoned squad dies, the other engineers' in-hold abilities keep running: garrison repair's mark and order stay | `probe_crew_casualty` |
| A toggle's button shows `ui_info.icon_name` while the toggle is on and `ui_alternate_icon` while it is off, also before it was first switched on (the button's centre matched the mean colour of the one texture or the other in every frame) | `probe_toggle_icon`, `ui_garrison_repair` screenshots |
| A player upgrade's swap (`replace_ability_action` with `requires_removal`, in a filter action per squad type) of an always_on ability reaches only the squads made after the upgrade completed: Panzer Grenadiers that existed kept the old one, also after leaving and entering a structure again, while the swap of their stock Repair did happen. An always_on ability gated by `required_player_upgrade` switches at once on every squad, inside a structure too (2.25 to 6.5 hit points per second at the purchase of Advanced Repair) | `probe_pe_improvement`, `probe_pe_ownership`, `garrison_repair_armies` (Panzer Elite) |
| `Squad_IsDoingAbility` on an always_on ability tells whether the squad owns it, whether or not its requirements hold. `Cmd_Ability` runs an ability that the squad does not own (a stock Repair the squad had swapped away healed at its own rate), so it cannot test ownership | `probe_pe_ownership`, `probe_pe_vanilla_improvement` |
| `Cmd_InstantUpgrade(player, upgrade)` buys a player upgrade as the purchase button does: its actions reach the squads, and `Player_HasUpgrade` turns true | `probe_pe_improvement`, `garrison_repair_armies` |
| A gun fires, without an order, at a target that only another squad of its player sees: a Sherman (sight 35 m, range 80 m) hit a truck 60 m away that only a sniper beside the truck saw. On a map revealed with `FOW_RevealAll` it fires at such a target too | `probe_spotter_vision` (run `20261121T232248Z`) and `cannon_range`, with the withdrawn range change deployed; both files are in Git history at commit `d377837` |
| Hedges and buildings block the line of fire: left alone, a gun does not fire at a target behind them; ordered to attack, it drives closer first (10 to 60 m on `2p_argentan_crossroads`). Runs in blocked lanes were first misread as "a gun engages only inside its own sight"; the same shot fired from 60 m in a clear lane | `probe_lane_survey` (run `20261121T231946Z`) and `probe_spotter_vision`, in Git history at commit `d377837` |
| A squad spawned near the map edge is moved to where it fits: trucks asked for 60 and 75 m away in a lane 150 m from the start stood 43 and 57 m away, and stock guns hit them inside their stock range | `cannon_range` run `20261126T205801Z`, after the range change was withdrawn |
| A squad reaches veterancy ranks 4 and 5 once its `veterancy_rank_info` has `veterancy_rank_04` and `_05` entries: US Riflemen with entries at 64 and 128 experience reached them (`Squad_GetVeterancyRank` 4, then 5), as Blitzkrieg's five-rank squads imply | `probe_veterancy_ranks` (runs `20261126T212010Z` to `20261126T212542Z`) |
| A rank entry's `icon_name` is drawn on top of the squad's badge above the heads, its `taskbar_icon_name` on the squad's badge in the selection panel, and its `kicker_icon_name` floats above the unit for about 3 s after the rank-up | `probe_veterancy_ranks` screenshots (run `20261126T212010Z`) |
| `max_squad_size_modifier` in a rank's `squad_actions` (`apply_to_squad`) changes each loadout row: addition +1 raised the Riflemen (5 riflemen + 1 sergeant) from 6 to 8, multiplication 1.2 from 6 to 7 (`Squad_GetMax`). It raises the maximum only and adds no soldier by itself | `probe_veterancy_ranks` (runs `20261126T212010Z`, `20261126T212333Z`, `20261126T212542Z`) |
| `health_maximum_modifier` in a rank with an empty `application_type` changed neither `Entity_GetHealthMax` nor `Squad_GetHealthMax`, and neither did the stock US sniper's rank-1 x1.15, which has the same empty field; with `apply_to_entity`, x1.2 raised each rifleman from 55 to 66 (squad 330 to 396). `sight_radius_modifier` x1.5 `apply_to_entity` raised the sight from 35 to 52.5 (`Entity_GetSightOuterRadius`) | `probe_veterancy_ranks` (runs `20261126T212333Z`, `20261126T212542Z`) |
| A rank's `range_weapon_modifier` on `hardpoint_01` lengthens the range at which the gun engages on its own: a rank-5 Sherman (40 -> 60 m), Panzer IV (40 -> 60 m) and Jagdpanther (45 -> 67.5 m) hit an unarmed truck at 51 to 60 m where a stock gun of 40 m stayed silent. A rank's `max_squad_size` factor lets `Cmd_InstantReinforceUnit` fill the new size, and the squad refills to it after losses (Riflemen 7, Grenadiers 5, Panzer Grenadiers 4); a rank's `health_regeneration_modifier` +0.022 `apply_to_entity` heals 0.176 hit points a second | `veterancy_five_ranks` (runs in `docs/veterancy.md`) |
| A mod's copies of `art/ui/screens/decorators.screen` and `decorators_widescreen.screen` replace the stock ones in game: art objects added to the squad and vehicle decorators (`upgrade04`, `upgrade05`) show the texture a path upgrade's `ui_decorator_action` gives them, and an added indicator (`upgrade_indicator05`) flashed with an added flash of the mod's copy of `art/ui/animations/decorators.lua` (caught fading 0.5 s after the rank-up). Buying any squad upgrade floats the stock upgrade kicker (a blue circle with an arrow) above the squad for a few seconds | `veterancy_five_ranks` (run `20261127T073111Z`) |
| The selection panel draws a squad's rank strip (64 x 32) over its badge, and rank 3's three marks fill the badge's width: a wider row hung past it. Panzer Elite squads (`hide_ingame_veterancy_art`) show neither panel marks nor a rank-up message, and the British officers no panel marks, at any rank; Wehrmacht ranks bought at the Kampfkraft Center showed no rank-up message in captures 1.5 s after the purchase, the stock level 3 included | `veterancy_five_ranks` screenshots |
| The engine refuses every reinforcement of a squad that is held, by three tests in `WW2Mod.dll`; no data action or SCAR command adds a member to a held squad, and an order queued outside is cancelled or paused while the squad is held. Without the tests the new soldier stands outside the hold; seating the new soldier takes the engine's own exit and instant load | the probes in [`base-reinforcement.md`](base-reinforcement.md#measured) |
| A hold's panel shows its occupants' badges; a click on a badge opens that squad's own panel, with its Reinforce button (`game/taskbar.lua`, `taskbar_hold_selection_panel`) | `probe_reinforce_held_ui` with posted clicks (run `20261130T211702Z`) |
| `DllName` in a module descriptor may name a DLL inside the mod folder (`Hedgefire\HedgefireSpike`); `ModManager.dll` loads it by name | `probe_reinforce_held_ui` (run `20261130T211120Z`) |
| A squad ordered out of a hold walks to the exit for about a second, its active state `SQUADSTATEID_Unload` (9) as `Squad_GetActiveCommand` reads it, before it leaves the hold. A machine gun team seated in a house's inside places while another squad holds the windows ignores `Cmd_UngarrisonSquad` | `probe_reinforce_held_timing`, `probe_reinforce_held_team_weapon` (runs `20261201T073759Z`, `20261201T080651Z`) |
| A building's command card shows fixed controls that no attribute file names: stop 2, attack ground 3, unload here 5, the veteran squad or build menu 6, rally point 12 (stock `Data/game/taskbar.lua`, `entity_commands`). A button given one of these positions does not show | `ui_base_reinforcement` (run `20261201T082415Z`) |
| A mod's own `Data/game/taskbar.lua` replaces the stock one (Blitzkrieg ships one, which moves the squads' build menu from 5 to 6). Its conditions are the engine's (`in_hold`, `is_converted_building`), none reads an upgrade; the interface's menu buttons (`production_menu_button` and the like) do not show on a building, so a building's submenu stays a mark-based page (pattern 2) | `probe_shop_menu` (runs `20261207T181415Z`, `181741Z`; [weapon-production.md](weapon-production.md#measured-2026-12-07)) |
| Weapons belong to the squad: pick-up and purchase are limited by the item slots only (`num_slots` against each item's `slot_size`); spare weapons beyond the men alive stay with the squad, through deaths too, and the men who join take them; `Squad_GiveSlotItem` alone gives only to a soldier without an item; a tool (minesweeper) takes no man. A package whose item does not fit is refused and its button leaves the panel; one that partly fits is sold and gives what fits | the probes in [`squad-weapons.md`](squad-weapons.md#how-the-stock-game-holds-weapons-measured) |
| `upgrade_action/slot_item_remove` in a squad ability's own start actions, run with `Cmd_Ability` (the ability need not be owned), removes one item of its kind at once; with `fire_and_forget` false the item returns when the ability ends, with `true` it is gone for good; inside a `requirement_action` it runs one tick later. `ability_action/upgrade_add` of a marker upgrade shows to `Squad_HasUpgrade`, `Squad_RemoveUpgrade` takes it away | `probe_squad_weapons_remove` (runs `20261201T123613Z`, `20261201T123903Z`) |
| `GE_AbilityExecuted` registered on a squad (`Rule_AddSquadEvent`) fires for a targeted ability run with `Cmd_Ability` (grenade), not for a timed one without a target (medical kit, the stock drop ability); `Squad_IsDoingAbility` reports the running timed ability | `probe_squad_weapons_engine`, `probe_squad_weapons_queue` (runs `20261201T121330Z`, `20261201T121917Z`) |
| No script call makes a building produce a squad. `Command_EntityExt` with `CMD_BuildSquad` or `CMD_InstantBuildSquad` is accepted with `BP_GetID` (1884537438 for the Riflemen) or the blueprint's index among the squad blueprints (61), queued or not, and queues nothing, also for Riflemen at a stock Barracks; a blueprint itself is refused ("type expected=unsigned long"). The stock scripts only read production queues | `probe_build_squad_call` (runs `20261202T105158Z`, `20261202T105454Z`) |
| On a building, a `required_entity_upgrade` with reason `display` hides squads and upgrades but not abilities; with `usage_and_display` an ability hides too. A hidden button leaves its cell to one that asks for it, a hidden squad to an ability and a hidden ability to a squad (the Panzer Elite's Flammenwerfer stand-in at the anti-tank page button's cell 5) | `probe_weapon_production` (runs `20261202T104827Z`, `20261202T110024Z`, captures); `weapon_production_pages` (run `20261206T063719Z`) |
| A building's ability shows only in command cells 5 to 11: the stock taskbar screens (`art/ui/screens/taskbar.screen`, `taskbar_widescreen.screen`) define the entity ability buttons `command_ability_button_05` to `_12` only, while squads and upgrades take `command_button_01` to `_12`. A page button at cell 4 never showed; no stock building has an ability below cell 5 | `weapon_production_pages` (runs `20261206T062808Z`, `20261206T063331Z`), the stock files |
| A building's squad table may hold more than ten squads (new `squad_NN` entries, as Blitzkrieg's Krieg Barracks lists nineteen), and a building without an ability extension may be given the stock one (as Blitzkrieg's US Motor Pool): the US Supply Yard showed two page toggles and twelve weapons, the British truck nineteen squads | `probe_weapon_production` (US, British) |
| A squad's build menu shows eleven things, by their priority, and no more (cell 9 is Back): a twelfth has no button (the Infantry Company's .50 cal nest until 2026-12-23). A thing the player cannot see for want of a company takes no cell. A squad may carry three menus, each in the cell `Data/game/taskbar.lua` gives it (`build_menu_repeat`), and one whose type is a mod's own needs an empty file of that name in `type_construction`; a menu nothing visible stands in still shows its button | `ui_build_menus` (runs `20261223T083608Z`, `093424Z`) |
| The demolitions' button stands in cell 10 (`command_plant_demolitions` in `Data/game/taskbar.lua`), whatever cell the squad's `squad_plant_demolition_ext` names; it and an order's button lie over what else the card has in their cell (a build menu, another order: the Pioneers' page button was gone on their second page, and after a visit there from the first too). A squad's order shows in cells 5 to 12 alone, as a building's; cell 3 is Attack Ground's on a squad with a flamethrower. A squad shows the build menus every one of its members has: a machine gun team, whose gun builds nothing, shows none. `scripts/check-card-cells.js` refuses what cannot be seen | `ui_building_research` (run `20261223T181322Z`), a probe of the demolitions (`183548Z`, `190100Z`), `ui_build_menus` (`190350Z`, `190544Z`) |
| A squad's charge is planted by the player's click alone: `SCMD_PlaceCharge`, given by a script on a house or on the ground, plants nothing, neither for the Pioneers nor for the stock US Engineers; the button and a click on the ground do. `Command_PlayerEntity(player, player, PCMD_DetonateCharges, egroup)` sets a charge off, as the click on its sign does | `pioneer_demolitions` (run `20261223T204233Z`), a probe (`193917Z`) |
| The menus a structure stands in (`construction_ext.construction_menus`) are read by number up to the first empty entry: a fifth behind two empty ones put it in no menu | `ui_build_menus` (runs `20261223T092707Z`, `093424Z`) |
| A converted house (`convert_ambient_building` and its kin) does not place squads by their cell: `Data/game/taskbar.lua` `converted_building_production_buttons` fills its cells in order with the squads of the race blueprint's `ambient_building_upgrade_squads.style_01`, leaving out what is hidden (1, 2, 3, 4, 6, 7, 9, 10, 11, 12); 5 is Unload while somebody is inside, unless an order of the house stands there, 8 free for a page button, 12 the rally point. A squad inside shows its own orders that work in a hold (`enable_in_hold`) at their cells beside the house's buttons. A page mark of a squad's own building never holds there: the 57 mm, the Wehrmacht's mortar and its Pak 38 were gone from the houses from 2026-12-09 to 24. A `display` condition on a mark the house's own button sets gives it two pages | `probe_converted_house_panel` (runs `20261224T061805Z` to `062129Z`), `forward_hqs --part panel` |
| A building's production queue takes six; a click on a seventh squad does nothing and costs nothing | `forward_hqs --part panel` (US, 2026-12-24) |
| Of two orders of one cell and page that show at once one is seen, and which one neither their slots in the squad's list (`ability_NN`) nor which came first decides: two orders of a cell must exclude each other by their conditions | `probe_shared_cell` (captures: the order to gather in slot 38 over the Drop button in 10, `20261224T092920Z`, and in 2 as well, `103815Z`; with other files the Drop button, `080708Z`) |
| An order to a squad carries no direction, neither a script's (`Cmd_Ability` hands its direction on for a player or a structure alone, `Command_SquadPosAbility` has none) nor the AI's own (its `AIAbilityTactic` takes one position from the tactic's filter: read in the engine's code). What a squad does on the spot does without the one it asks for (`ui_direction_required`: ambushes, binoculars); an order at a place that asks for one is refused: the HQ glider, a plane's pass, the creeping barrages. A player's clicks give it, and so does an order of the player's own | `forward_hqs --part serves` (never landed, `20261224T083350Z` to `113014Z`), `--part call` (landed, `113910Z`), `probe_officer_strikes` (`184047Z`: refused, and flown once price and conditions were skipped), `ai_officer_calls` (the AI's officers called no glider in 360 s, `165646Z`; its player gave the order: 7 s, `182519Z`) |
| An order a soldier or a vehicle carries (`ability_ext`) whose tactic names no class is asked for its demand, so that a function the AI lacks stops it, but never given: an AI's Captain, Ranger Captain and Hauptsturmführer called no squad in 360 s with a full purse. With the classes of the paratroopers' drops they do | `ai_officer_calls` (runs `20261224T182519Z`, `184653Z`, `185330Z`; after: US `191235Z` 118 s, Panzer Elite `191714Z` 121 s, British `191846Z`) |
| A slot item given by `hold_ext.on_loaded_squad_actions` is the squad's while it is inside and goes as it leaves (a truck: 1 aboard, 0 on foot). One an area action of the structure gives (Blitzkrieg's slit trenches, 1 m) reached none of the men inside | `probe_shared_cell`, `trench_mine` |
| A structure's requirement in the fourth slot of its table behind three empty ones is not asked (Blitzkrieg's emplaced le.IG 18, built without the second phase); in the first slot it is | `defences` (runs `20261223T095203Z`, `101045Z`) |
| An open gun engineers build is a structure only until it is finished; then the structure is its squad's gun. A script that destroys the squad and the structure in one moment ends the game (`EntityManager::DoDeleteEntity`, fatal exit) | `defences` (run `20261223T095513Z`) |
| The British HQ truck always shows its build menu at cell 5 (`build_menu_repeat`): a button asking for 5 does not show | `probe_weapon_production` (run `20261202T111947Z`) |
| `World_GetEntitiesNearPoint(player, ..., OT_Player)` does not find the entity of a vehicle squad (the British HQ truck); the player's squads do (`Squad_EntityAt(squad, 0)`), as base reinforcement finds its HQs | `probe_weapon_production` (run `20261202T111616Z`) |
| `Squad_Destroy` fires the script event `GE_SquadKilled` once (registered with `Rule_AddSquadEvent`; `Rule_AddPlayerEvent` refuses that event type); `Squad_DeSpawn` fires none, and `Squad_Destroy` after it still fires one. No stock skirmish or multiplayer script listens to the event | `probe_weapon_production` (runs `20261202T104307Z`, `20261202T110024Z`, `20261202T110436Z`) |
| A ground weapon shows only with a prop model: an animator naming a soldier's weapon model (Thompson, MP40, G43, Boys, the US and Axis flamethrowers, the Lee-Enfield, `Races\Common\Weapons`) shows nothing but the pick-up ring. The stock Boys ground version names `Gameplay\Props\Boys_AT_Rifle`, which no archive holds, and showed a "Missing RGM" cube | `probe_weapon_production` captures, one weapon at a time (runs `20261202T110024Z` to `20261202T111413Z`, `20261202T113739Z`) |
| The skirmish AI buys a squad only when its demand is above 0: the squad's `squad_ai_ext.class_rating` times the AI's demand for its class, plus anti-class ratings the engine derives from the squad's weapons (`ai/strategy_unit_purchase.ai` and `ai/util/demand.ai` in `WW2Data.sga`; the per-army offsets name stock blueprints only). Squads copied from a sniper, an officer or Panzer Grenadiers with their rating and weapon were bought by the AI: the Wehrmacht AI bought 17 in twelve game minutes | `ai_weapon_production` (run `20261202T123916Z`) |
| A squad made through a building's button takes its price when it is queued, gives it back when it is cancelled in the queue, and is made after its `cost_ext.time_cost.time_seconds` at the head of the queue; the game announces it as a unit ("M9 Bazooka Completed"). A vehicle squad that makes squads (the British HQ truck) keeps the queue on the squad: `Entity_GetProductionQueueSize` on its entity reads 0 | `weapon_production_ui` (runs `20261202T140613Z` to `142826Z`, and `141008Z`) |
| Game time runs faster through the console: `Scar_DebugConsoleExecute("setsimrate(n)")` gives n / 8 game seconds per real second (16, 32, 64: 2, 4 and 7.8 in an idle scene; `getsimrate` reads 8 by default), while `Scar_SetSimRate` is accepted and changes nothing | `probe_sim_rate` (runs `20261202T125942Z`, `20261202T130726Z`) |
| A soldier shows a held weapon only if its animator blueprint (`art/models/<animator>.abp`, `WW2Art.sga`) lists a model that shows meshes on the weapon's `visibility_name`. Models added to a soldier's blueprint by a mod's loose copy of it show in game (Blitzkrieg extends `commonmeshes.abp` and its soldiers' blueprints the same way); the mesh names of all models of one soldier share one namespace, so a copied model needs names of its own | `probe_held_weapons`, run `20261202T174753Z` ([held-weapon-models.md](held-weapon-models.md#how-a-soldier-shows-a-weapon-measured)) |
| A heavy machine gun held by one soldier follows the team weapon gunner's animations, which move the soldier's `carried_hmg_*` bones to the gun's place, carried and set up; a team weapon's firing effects are actions of its own model on its gun bone's markers, and the carried model's gun bone has the same frame. A behaviour's condition on a variable no model of the soldier declares never holds | `held_heavy_machine_guns` (runs `20261202T182955Z` to `20261202T184203Z`) |
| A mod's copy of a motion tree at a path of its own, which its copy of `Common/CompleteMotionTree.abp` names instead of the stock tree, animates every soldier (Blitzkrieg's `art/models/weapons/heavy_machineguns_sync`); a second layer of nodes beside the stock layer, with transitions of its own, animates the soldiers whose variables it names while the stock layer rests in its empty node (Blitzkrieg's `weapon_m1919`, Hedgefire's `hf_weapon`), and the stock gunners kept their animations | `held_heavy_machine_guns` (runs `20261202T210414Z` to `211025Z`, the stock teams beside the held guns) ([held-weapon-models.md](held-weapon-models.md#the-gunners-motion-tree)) |
| A team weapon's set-up node plays nothing, its gunner being attached to the gun's entity; a held gun's gunner keeps the last frame of what led into the node. A node motion played once (mode 2) from 0.999 of an animation, as the stock instant set-up, holds its last frame; repeated (mode 0) from 0.999 it held a frame from the middle | `probe_held_hmg_pose` (runs `20261202T205315Z`, `205744Z`, `210133Z`) |
| The engine turns a soldier until his weapon's muzzle marker faces the target, whatever his pose: a held gun's markers on a bone whose bind lies across him left him at a right angle to his gun | `probe_held_hmg_facing` (runs `20261203T083609Z`, `090222Z`, `093654Z`) ([held-weapon-models.md](held-weapon-models.md#the-gun-set-up-in-front-of-a-held-gunner)) |
| A model plays its own `.rga` (the file beside its `.rgm` and `.rgo`) by animation name, as the stock gun entity's tree does; a `DATAXREF` from a model to its own file is not loaded. A gun entity's gunner animations play on a soldier renamed (`gunner_metarig_*` to `metarig_*`) with the pelvis's keys moved out of `hmg_root_bone`'s frame; a bone a mesh model has and the motion model lacks follows its parent by the mesh model's own hierarchy (Blitzkrieg's `m1919_hinge_pivot01`) | `probe_held_hmg_facing`, `held_heavy_machine_guns` (runs `20261203T093353Z` to `094103Z`) |
| Counts that must say what a file holds, or the rest is not read: a `FOLDMODL` `DATAINFO`'s animations (32 bits at byte 20, in an `.rga` and an `.rgo`), a `FOLDSKEL` `DATAINFO`'s bones, and an object's mesh selectors (the first chunk of its `FOLDMSBP`, a `DATAMSD` version 1; an uncounted selector's meshes are drawn always) | runs `20261203T085937Z`, `092748Z`, `093353Z`; every stock file (`test-relic-chunky`) |
| A condition list ends with one flag per condition: 0 must hold, 1 is one of the any-of conditions, of which one must hold (all 157,000 lists of the stock `.rgo` files) | `scripts/relic_chunky.py`, `test-relic-chunky` |
| The skirmish AI writes nothing to any log a run collects, and its state has no `Scar_DoString` that reaches SCAR. `AI_DoString(player, code)` runs Lua in an AI player's script state, so a question to the AI is answered through what it then does: asked for a stand-in by `Request_Production(..., PITEM_Spawn, ...)`, the shop makes it, its page closed (a `display` gate does not stop the AI) | `probe_ai_state` (runs `20261203T172050Z`, `172352Z`) |
| The AI's script state has the squad, slot item and group functions SCAR has (`Squad_GetSlotItemCount`, `Squad_Count`, `Player_GetSquads`, `SGroup_ForEach`, `BP_GetID`), and the stock AI libraries are global to a module it imports | `probe_ai_state` |
| Only the launcher's opponent is an AI player: `AI_Enable(tester, true)` gives a person's side no AI (`AI_IsEnabled` stays false, `AI_GetDifficulty` raises "CpuPlayer 1000 not enabled"). `AI_SetDifficulty(opponent, AD_Standard)` reaches the AI's own `s_diffLevel` within 3 s; the launcher's AI plays at 2 (Hard) | `probe_ai_state` |
| A squad requirement with reason `usage` (`required_player_upgrade`, `required_structure`, `required_entity`, `required_binary_expr` `or`) greys the squad's button and refuses a click; its help shows the engine's "Requires: <name>" in red for every one of these kinds, with no text of its own (`ui_name` 0) | `weapon_production_locks` |
| A squad queued when its requirement goes stays in the queue, neither made nor refunded (its help reads "Producing..."), and is made at once when the requirement holds again; what is queued behind it is still made | `weapon_production_locks` (stages 5 and 7), `weapon_production_queue_wait` |
| A stock AI rule's once-a-game roll can be pinned in the AI's state with `AI_DoString` (`s_RANDOM_RULES_PURCHASE1` of `ai/rules_tech_purchase.ai`) | `ai_kampfkraft_centre` |
| A retreating squad does not go to the nearest of its retreat buildings: with a second HQ 110 m forward, Riflemen 50 m from the stock HQ (71 m from the second) retreated to the second. A retreat ordered to a point (`Cmd_Retreat(group, position)`) keeps the retreat state (`Squad_GetActiveCommand` 11) and speed (19.4 m in 4 s against 11.6 m walking) | `probe_batch_feasibility` (runs `20261205T152452Z`, `20261205T152626Z`), [smart-retreat.md](smart-retreat.md#the-stock-behaviour) |
| A team weapon whose `on_abandon_action` is `no_action` keeps its last crewman as a one-man squad without the gun, and he obeys orders; with the stock `make_dead` the squad is gone at once | `probe_batch_feasibility` (run `20261205T152300Z`), [crew-flight.md](crew-flight.md#the-stock-behaviour) |
| One instant reinforcement (`Cmd_InstantReinforceUnit`) fills the first loadout row with room, and adds men far from every reinforcement point | `probe_batch_feasibility` (runs `20261205T152300Z`, `20261205T152626Z`) |
| A squad reinforces beside a teammate's reinforcement point as beside its own (the Reinforce button's order taken, charged, a man added); far from every point the order is taken by SCAR but charges nothing and adds no one; `Squad_CanInstantReinforceNow` answers true everywhere, so it does not test the place | `probe_ally_reinforcement` (run `20261205T172619Z`, `4p_bedum` with a teammate), [smart-retreat.md](smart-retreat.md#the-stock-behaviour) |
| Infantry move forward by their attack plan's bounds under an attack-move (to 23 to 25 m from riflemen held 50 m away, the plan's 60 to 70 % of 35 m), while an attack order's approach is the engine's own (24 to 32 m, with any plan); an idle squad shot at from beyond its sight creeps toward the shooter (5 to 9 m in 40 s toward a machine gun 38 to 43 m away; a gun 44.6 m away drew no answer) | `probe_infantry_stock_moves` (run `20261205T175505Z`), `infantry_behaviour` on the stock plans ([infantry-behaviour.md](infantry-behaviour.md#the-stock-behaviour)) |
| A mod's loose copy of a squad AI plan (`Data/squadai/<plan>.squadai`) replaces the stock plan of every squad that names it. `PHASE_GOTO` repeats phases for as long as the plan runs; a plan that ends lets an attack order carry the squad on to about 70 % of its range; a move repeated with its cover search creeps a few metres closer each time; a retaliation plan restarts with every new burst unless it stays (a long wait, as the stock dive-for-cover plan) | `infantry_behaviour` (runs `20261205T180851Z`, `181142Z`, `190704Z`), [infantry-behaviour.md](infantry-behaviour.md#design) |
| A team weapon whose `on_abandon_action` is `no_action` leaves its last man in his squad, which the rule then sends away; `Cmd_Retreat` moves only squads with a `squad_retreat_ext` (the crews of towed guns have none and stand still), and the stock retreat's modifiers applied from SCAR (`Modifier_Create` with `MAT_Entity`/`MAT_Squad`) move such a crewman 23 to 30 m in 4 s. An abandoned carried mortar is removed and nothing is left on the ground; a towed gun stays, nobody's. A capture crew that abandons its gun turns back into a squad of its men's own type. The engine ignores the selectable flags (`Misc_SetSquadSelectable`, `Misc_SetEntitySelectable`) on the Pak 38's crew | `crew_flight` (runs `20261205T193851Z` to `203551Z`), [crew-flight.md](crew-flight.md#the-stock-behaviour) |
| An engine call given a wrong argument type (`Modifier_Create` with a nil `MAT_` constant, undefined while the mod's modules load) is a fatal SCAR error that pauses every script, also inside `pcall`; a plain Lua error (`assert`) inside `pcall` is caught | `crew_flight` (run `20261205T194822Z`) |
| A rule that walks every squad of a game meets squads without an active command (all their men despawned, or the squad in its first tick inside the building that made it); `Squad_GetActiveCommand` on one is a fatal SCAR error ("No Squad state Active"), also inside `pcall`. The stock `Squad_IsRetreating` asks `Squad_HasActiveCommand` first | `smart_retreat` (run `20261205T211923Z`), `gun_crew_production` (run `20261216T181524Z`) |
| The scripted front end loads no win condition unless it calls `AddWinCondition(name)` in `SCRIPT_Before` (`RelicCOH.exe` 2.602 at 0x823550); both stock win conditions set `g_CheckAnnihilate` as they load (`scar/winconditions/zannihilate.scar`, `vptickerwin-annihilate.scar`) and a campaign mission loads none, so the flag tells a lobby's game from a mission | `probe_retreat_states` (runs `20261205T205541Z`, `210004Z`) |
| A retreating squad takes no new order: its state's command filter (`SquadStateRetreat`, vtable `0x104ADD74` slot `+0x10` in `WW2Mod.dll` 2.602) swallows every command, so neither `Cmd_Retreat` to another point, `Cmd_Stop`, `Cmd_Move`, `Squad_SetPosition` nor a despawn and spawn turns it; with Hedgefire's filter, which lets `SCMD_Retreat` (63) through, a retreat to a point turns it and keeps the retreat state, and other orders are still swallowed | `probe_retreat_states` (runs `20261205T214534Z`, `214745Z`, `215253Z` with a test module, `215646Z` with the built one), [smart-retreat.md](smart-retreat.md#the-engine-change) |
| A British truck takes reinforcements only while set up, with `commonwealth_building_enable_spawning` and without `_enable_mobile`: the HQ truck spawns so; the Field Support truck arrives packed (`_enable_mobile` and `_enable_mobile_dummy`); packing up (`Cmd_InstantUpgrade` of `_enable_mobile`) removes `_enable_spawning`; a truck with both reinforced nobody. `Cmd_Ability` with the truck's own position did not run its setup ability. A house converted with `convert_ambient_building` keeps the upgrade and reinforces as a Barracks does; unconverted, though its player's, it charged nothing and added no one | `probe_retreat_states` (runs `20261205T205541Z`, `210104Z`) |
| The scripted front end's `SetGameOption(id, value)` takes the engine module's four-letter option id (`RelicCOH.exe` 2.602 at 0x822e40 refuses any other length) and a whole number: `SLOC` 1 (fixed starting locations) put the tester on the western start of `2p_argentan_crossroads` in every run. Squads spawned 70 m from the opponent's start neither closed on nor fired at targets in range | `infantry_behaviour` (runs `20261205T183246Z` to `183653Z`; `182349Z`, `182648Z`) |
| A building makes a squad with every loadout row full, whatever the row's `num`: the opponent's AI made the US sniper squad with a second row (num 0, max 1) with both men; `Util_CreateSquads` with its default loadout does the same. A squad without `squad_reinforce_ext` takes no instant reinforcement (`Squad_CanInstantReinforceNow` false, `Cmd_InstantReinforceUnit` adds nobody) | `probe_spotter_production`, `probe_sniper_spotter` (runs `20261205T224835Z`, `20261205T225036Z`) |
| `Squad_Merge` joins a squad of the same blueprint whatever the loadout limit; a man merged into a squad takes its weapon modifiers (a rank's range x2 on `hardpoint_01` reached his carbine) but not its entity modifiers (his sight stayed 35 m beside the rank's 70 m), and later squad abilities' entity modifiers do not reach him either | `probe_sniper_spotter` (run `20261205T225254Z`), `sniper_spotter` |
| A `sight_radius_modifier` addition goes to the stock radius before the multipliers, whatever their order, and a sight reads at most 127 m: on a 35 m rifleman +40 read 75 m, x2 and +40 in either order 127 m (as 150 would), x4 127 m and x3.6 126 m | `probe_sight_modifiers` (run `20261205T233116Z`) |
| An objective reads its title and description string ids as 32-bit floats (`Obj_Create`, called by the stock `Objective_Register`): above 2^24, as every Hedgefire id is, an odd id shows its even neighbour (the reserve counter's title 19020717 showed string 19020716, "Yes"), and an even id shows as written. A string a SCAR function takes by id gets an even id | `game_options` (runs `20261206T032319Z`, `20261206T033044Z`) |
| `Player_SetPopCapOverride` sets a personnel cap above the race's `max_personnel_cap` (125 in the stock race blueprints): `Player_GetMaxPopulation(player, CT_Personnel)` read 150 at once for both players, where the stock start reads 30 | `game_options` (runs `20261206T030157Z`, `20261206T032319Z`) |
| `Player_SetUpgradeAvailability` given the values of `luaconsts.scar`'s `UPG.COMMANDER_TREE` (flattened) raised "Invalid parameter 2 (type expected=UpgradeBlueprint, received=userdata)", and `pcall` caught it with the scripts going on; the same armies' commander tree upgrades read with `BP_GetUpgradeBlueprint` from the race blueprints (`company_commander_tree_NN`, each tree's `lock_upgrade` and `upgrade_rowNN_colNN`) were accepted. `UPG.COMMANDER_TREE` has no Panzer Elite tree | `game_options` (runs `20261206T031725Z`, `20261206T032319Z`) |
| A squad's production lock (`Player_SetSquadProductionAvailability` with `ITEM_LOCKED`) also refuses its reinforcement: the Reinforce order (`Cmd_ReinforceUnit`) beside the HQ added no one and the squad's Reinforce button showed greyed. The reinforce command's own lock (`Player_SetCommandAvailability` with `SCMD_ReinforceUnit`) and a lock on the squad's soldiers' entities stopped neither | `probe_reserve_lock` (run `20261206T035256Z`, captures) |
| A squad's production lock on the AI: what it had queued is made, and nothing more (the Wehrmacht AI made the 1 or 2 squads queued, then none for 240 s with 3000 manpower; with only the command lock it made 5 to 7) | `game_options` (runs `20261206T040351Z`, `20261206T040846Z`, `20261206T041105Z`) |
| Reinforcement needs room in the personnel cap: with only the command lock, a squad beside its HQ took no man while its player stood above the cap and took one with room (14 of 30) | `game_options` (runs `20261206T040846Z`, `20261206T041105Z`) |
| A skirmish records itself (`playback/temp.rec` in the profile), and the scripted front end plays a recording back with `SetGamePlayback("playback:NAME.rec")` (the name alone or with `.rec` is "unable to find playback file"); the recording brings back the lobby's options, Hedgefire's included (their getters returned the recorded values), and the same SCAR runs again. A game with every Hedgefire option played back in step to the same end state; played back with the income option left out of the module, it reported "REC -- SyncCmd Checksum Error" and "simulation is out of sync" 704 times and ended elsewhere | `options_replay` (runs `20261206T051644Z`, `051839Z`, `052140Z`; `052013Z`) |
| A skirmish cannot save itself from SCAR: `Scar_Autosave` with a string id, as the campaign calls it, returns nil and writes no file | `probe_save` (run `20261206T052307Z`) |
| The stock starting resources option: Standard starts the US at its race's `starting_resources` (410 manpower, 0 munitions, 15 fuel), High at 900 manpower, 50 munitions and 30 fuel more | `stock_options` (runs `20261206T052447Z`, `052536Z`) |
| An army's vehicle cap starts at its race blueprint's `base_vehicle_cap` (0; the Panzer Elite 1, which its starting Kettenkrad fills) and grows with territory, so an AI makes no vehicle early in a game; `Player_SetMaxPopulation(player, CT_Vehicle, 20)` (stock `player.scar`, a modifier) raised it at once | `game_options` (runs `20261206T044311Z` to `20261206T045526Z`) |
| The skirmish AI asked for a squad through its own production (`AI_DoString` with `Request_Production(s_selfplayer, 13, 90, PITEM_Spawn, blueprint, 0)`) makes it at a building beside its own start, given room in its caps (a Pak 38, a 222 armoured car and a Bren carrier, each within 300 s); at buildings placed in the middle of the map, or with no room in its vehicle cap, it made none of them | `game_options` (runs `20261206T043227Z`, `20261206T044311Z`, `20261206T045340Z`, `20261206T045526Z`) |
| `RT_Action` is experience, which turns into command points, `RT_Command`, which the commander tree's choices cost: after a two-minute fight the tester held 10 to 20 experience and 1 command point, and the AI had taken three choices | `game_options` controls (runs `20261206T040201Z`, `20261206T040622Z`) |
| A targeted ability with `can_target_in_fow` false does nothing on a point in the fog. Its `reveal_area` with `fire_and_forget` false ends with the ability, which ends with the caster's next action (a squad shown for under 2 s; with the casters' fire held, 10.3 s); with `true`, as in every stock targeted reveal (26 abilities), it lasts its `duration` | `sniper_spotter` (runs `20261205T232353Z`, `20261205T235002Z`, `20261205T235225Z`) |
| A held weapon's model shows on its variable, but the soldier's pose and the weapon's bone come from the motion objects of the shared motion tree, which answer named variables: Blitzkrieg's M1919A6 and M1941 on stock soldiers stood unarmed with the gun at their feet. Blitzkrieg lists motion objects of its own for its guns there (`art/models/weapons/light_machineguns`, `rifles`, `submachineguns`: the stock motions with its variables added) ([held-weapon-models.md](held-weapon-models.md)) | `blitzkrieg_weapons` (run `20261206T084812Z`) |
| A building's squad table may run past `squad_20` (Blitzkrieg's platoon support building lists `squad_21` to `squad_23`); the RGD suite's dictionary names entries to `squad_20` only, so later ones read back as bare hashes until the kit names them (`scripts/lib/rgd-edit.js`) | `local/reference/blitzkrieg` (2026-12-06) |
| A one-man squad holding a Blitzkrieg weapon (M12, M3, Sten, or his Garand) fires at a one-man target 32 m and 6 m away within 2 to 5 s, whether `Cmd_Stop` or `SGroup_SnapFacePosition` came before its placement. Squads move by their own squad AI plans when they meet an enemy, so a range test sets both sides' plans to the stock `empty-plan` (`Squad_SetRetaliationPlan`, `Squad_SetReactionPlan`, as stock `groups.scar` does); `Squad_GetAttackTargets(squad, group)` reads a squad's current targets | `probe_held_weapon_fire`, `blitzkrieg_weapons` |
| A squad's retaliation plan (`squad_ai_retaliation_file`) also runs when an idle squad only meets an enemy, before either fires. A plan whose cover move takes the squad away from the enemy (`DT_AWAY_FROM_TARGET`, cover within 6 m) carried two idle squads that met near the edge of their range out of each other's reach, and they stopped firing; a plan table with no phase, as the stock `empty-plan` holds, leaves them where they stand, firing | `probe_idle_contact`, `blitzkrieg_weapons` |
| A towed gun moved by `Squad_SetPosition` takes no attack order: Blitzkrieg's M3 37 mm kept command 0 for 25 s and the stock 57 mm attacked only after 23 s, while the same guns spawned in place (`Util_CreateSquads`) fired within 3 to 4 s | `probe_towed_attack` (run `20261206T143459Z`) |
| A team weapon whose gun its crew cannot move (`team_weapon_type` `tp_stationary`, as the stock Bofors and Flakvierling emplacements) is removed at once when a building makes it: Blitzkrieg's Maxson, made by the US Supply Yard, was found and gone 0.3 s later; spawned on open ground by script it stayed. Blitzkrieg makes such guns from positions an engineer builds where they are to stand | `blitzkrieg_teams` (runs `20261206T141949Z`, `143936Z`), `probe_team_spawn` (run `20261206T143628Z`) |
| The game derives a unit's world symbol and its portrait from its icon (`units/<name>` gives `symbols/<name>_symbol` and `portraits/<name>_portrait`); a unit whose derived textures are missing shows a "BAD UI" placeholder above it. A structure's icon gives its portrait too (`buildings/<name>`: `portraits/<name>_portrait`; `tmp/buildings/`: `tmp/portraits/`) | `blitzkrieg_teams` (run `20261206T141949Z`, capture of Blitzkrieg's M3); `structure_portraits` |
| The stock AI serves its budgets in the order of what each holds of its weighted share (`ai/util/budget.ai`). A budget that cannot pay returns the price it wants, which the budgets after it in the round may not spend, but one of low weight (8, beside the unit budget's 42 and the tech budget's 15 to 65) seldom comes first: a Panzer Elite AI whose unit purchases spent its manpower as it came (never above 263 in thirteen minutes) asked for no team. Raised to 500 while it saves, as the stock state analysis raises the unit budget to 1000 while the base is under attack, Hedgefire's heavy weapons budget got its team in seven games of seven | `ai_weapon_production` (runs `20261206T162449Z`, `171127Z`, `184005Z`; `185919Z` to `192022Z`) |
| A Nebelwerfer takes no attack order on a squad, the stock 150 mm and Blitzkrieg's 300 mm alike (`Cmd_Attack`: command 3, never attacking, for 25 s, the target 64 m away): its weapon has `enable_auto_target_search` false, and it fires through its barrage ability (command 5, then firing). Blitzkrieg's 300 mm barrage costs 75 munitions (the stock one nothing), and a tester without them ordered it in vain | `probe_nebelwerfer_fire` (run `20261206T161516Z`) |
| The British officers' upgrades (`allies_cw/commonwealth_building_lieutenant_upgrade`, `_captain_upgrade`, `_command_tank_upgrade`), which the trucks' vehicles need, come from the race's start actions while a Lieutenant, a Captain or a Command Tank lives: spawned by script for the AI, its officers gave it all three at once | `blitzkrieg_vehicles` (run `20261210T075843Z`) |
| The skirmish AI drives its own British trucks: a Field Support truck spawned for it and ordered to set up stood unset for the 45 s a case gave it and was later set up 55 m away; its Armoured Command truck set up where it stood. The AI made the vehicles of both | `blitzkrieg_vehicles` (runs `20261210T074650Z`, `075321Z`, `075843Z`) |
| The engine does not load a DXT texture whose width or height is no multiple of four, the block size: Blitzkrieg's 234/3 normal map (1024 x 533) was drawn with the default texture ("Using default texture for ..." in the art log), while its DXT maps of 640 x 640, 436 x 544 and 512 x 320 and its uncompressed 1024 x 533 gloss map load | `blitzkrieg_vehicles` Wehrmacht (run `20261210T115826Z`, art log; `scripts/copy-blitzkrieg-art.py` lists such a copy) |
| A squad riding in a vehicle, taken off the field by its `despawn_on_load`, still acts on the vehicle: the `target` actions of its `squad_action_apply_ext` and of its ranks (vehicles within 1 m) reach it, and its `squad_holdable_ext` modifiers too ([tank-commander.md](tank-commander.md#measured-2026-12-16)) | `tank_commander` and a probe of 2026-12-16: a Panther's 7.38 s between shots became 6.25 s with a rank 3 Tank Commander inside; its sight 35 m became 50 m |
| `Cmd_Ability(group, ability, target)` reads a bare squad or entity as its position: an order at a squad (`tp_squad`: follow, mark) or at a point (a booby trap) needs an SGroup or an EGroup, or nothing happens and nothing is said. A refused order is silent too; `Squad_IsDoingAbility` tells, for a toggle as long as it is on | `ai_orders` (runs `20261217T130836Z`, `131315Z`) |
| A squad that holds its ground (`hold_ground`), a vehicle in a locked position or on watch with binoculars carries out no move order, and has no destination to read (`Squad_HasDestination` false): only the toggle itself lets it go. Camouflage alone lets a crew go | `ai_orders` (runs `125814Z`, `134049Z`) |
| A strategic point that becomes an observation post is another entity: a script that keeps the entity itself is stopped by the next call ("Invalid Entity", a fatal SCAR error); it keeps `Entity_GetGameID` and asks `Entity_IsValid` | `ai_orders` (run `125814Z`) |
| The stock AI uses an order only by its `ability_bag.ai_tactic` with a priority of 0 or more; the stock game's and Blitzkrieg's camouflage, lock-down, follow and mark orders have -1, and so have the US and Wehrmacht mortar barrages, whose British twin has 75 ([ai-usage.md](ai-usage.md)) | read 2026-12-17 |
| An order fires the weapon in the mount it names (`use_hardpoint`, `hardpoint`): on a unit whose mount is empty the engine refuses the order and says nothing. An entity has six mounts | `company_commanders_british`, 2026-12-17: the 25-pounder's airburst, refused until mount 5 held its shell |
| A limit on how many a player owns (`required_squad`) counts the blueprint it names: a copy under the stock prefix has to name itself | `blitzkrieg_vehicles --part at_the_limit`, 2026-12-17: a second AVRE made, then refused |
| An officer's barrage, a Victor Target and an overwatch are refused on ground the player does not see; the guns' barrages are not | `company_commanders_british`, 2026-12-17 |
| A squad without `squad_capture_strategic_point_ext` takes no point, whatever modifier enables it: the stock Panzer IV, StuG IV, Panther, Ostwind, Staghound and SAS jeep have none, Blitzkrieg's versions have it and switch it off as the squad comes (`squad_action_apply_ext`, `capture_enable_squad_modifier` -1), so that the node's +1 makes it take points | `company_commanders_wehrmacht --part axis_blitzkrieg`, `company_commanders_british --part royal_commandos`, 2026-12-18 |
| A call for troops (`reinforcements_action`) brings no squad that costs more than its `points_total`, and says nothing: the Combat Support's Urban Assault Squad never came at 510 manpower against 500 | `company_commanders --part axis_blitzkrieg`, 2026-12-17 |
| A player's ability aimed at an entity (`tp_entity`: the Registered Artillery on one's own building) has no script command: `Command_PlayerPosAbility` and `Command_PlayerAbility` take a position or nothing | `company_commanders --part axis_defense`, 2026-12-17 |
| An order always on (`activation` always_on, the soldiers' cover training, zeal, the Tiger's fear) shows on the squad as done (`Squad_IsDoingAbility`) with its node and without it: its condition stands in the order, not in the doing | `company_commanders_wehrmacht`, 2026-12-17 |
| A requirement on an item (`required_slot_item`) that names none is never met: the order is refused to every squad (the Terror officer's binoculars, whose retreat item Hedgefire left out) | `company_commanders_wehrmacht --part axis_propaganda`, 2026-12-17 |
| A construction type is a file of its own (`type_construction/<type>.rgd`, empty): a builder whose menu names a type no file defines builds nothing of it, and says nothing. Blitzkrieg defines ten types the stock game lacks (the 82nd, the 101st's engineers, the SAS, the Royal Marines and Sappers, the Gebirgsjaeger, the sabotage squad, the Fallschirmjaeger's); a copy that names one needs its file | `company_commanders_panzer_elite --part pe_luftwaffe_support`, 2026-12-18: the Gebirgsjaeger's S-mine never began (`100209Z`), built once the type was copied |
| The stock AI puts up one production building of a tier and refuses the others (`ai/rules_tech_purchase.ai`); at its population cap, with nobody to fight, it makes nothing more: 25 squads of 6 kinds in forty minutes | `ai_usage` (run `20261217T121641Z`) |
| The population of a building a player orders is reserved with its crew's and freed when the crew arrives; a scripted order (`Command_PlayerSquadConstructBuilding`) reserves nothing and frees it all the same ([crew-population.md](crew-population.md)) | `probe_emplacement_population` |

## This project against these patterns (audit, 2026-11-07)

| Feature | Mechanism here | Blitzkrieg pattern | Verdict |
| --- | --- | --- | --- |
| Range and sight (withdrawn 2026-11-26, `CHANGELOG.md`) | Weapon and sight values in attribute data | Same kind of data edits; for cannons, extended sight against vehicles (9) | Aligned while it existed |
| Sniper population (`docs/sniper-population.md`) | Squad population values | Same | Aligned |
| Crew population (`docs/crew-population.md`) | Population values of the crewed weapons and their men | Same, with other numbers: in Blitzkrieg the gun counts too | Aligned in form, the numbers are the owner's |
| Elite mortar (`docs/elite-mortar.md`) | New blueprints, art and strings | 6 | Aligned; the AI uses it since 2026-12-17 (`docs/ai-usage.md`) |
| Camera zoom (`docs/camera-zoom.md`) | `Data\camera.lua` | 7 | Identical |
| Branding | Data art overrides and a launcher | Launcher and art archives | Aligned |
| Garrison repair, revision 11 (`docs/garrison-repair.md`) | Hidden crew abilities of the engineers inside (area search with `entity_targets`) mark the HQ, bunker or house; its Repair toggle, shown by the mark (a house's also by its conversion, which adds the toggle as Blitzkrieg's conversion adds its submenu), gives them a marker slot item; while they hold it, their crew repair applies an exclusive regeneration modifier and the repair icon state to the structure. Panzer Grenadiers own both Panzer Elite crew repairs, gated on the repair improvements. Convertible houses take the stock HQ health settings. One SCAR rule, in `scarutil.scar` as Blitzkrieg changes it, ends a repair at full health and rebuilds a converted house's walls then | 1, 2, 3 and 8 | Aligned; passed in game with all four armies, screenshots checked |
| Garrison repair, revision 10 (retired) | The same, but the improvement upgrades swapped the Panzer Elite crew repairs (pattern 4), and the toggle's lit icon was its `ui_alternate_icon` | 1, 2, 3, 4 and 8 | Aligned in form; Panzer Grenadiers on the field kept the slower crew repair after Advanced Repair, and the button was lit while off |
| Garrison repair, revision 9 (retired) | Houses stock; the SCAR rule restored a converted house in one step after the repair work | 1, 2, 3 and 8 | Aligned; the user wants an HQ's gradual repair |
| Garrison repair, revision 8 (retired) | The same without houses or the SCAR rule | 1, 2, 3 and 8 | Aligned; the repair icon kept spinning after the repair was complete |
| Garrison repair, revision 6 (retired) | In-structure toggles on the squad with an area heal, shown by unlock and garrison marker squad upgrades | 1, 2, 3, 5 and 8 | Aligned in form, but its search kept `entity_targets = false` and its toggle had no `ui_alternate_icon`; failed in game |
| Garrison repair, revision 5 (retired) | Dedicated repair copies with booby-trap flags, swapped in with `requires_removal` | 1 and 4 | Aligned in form, but rested on a false precedent; failed in game |
| Garrison repair, revision 4 (retired) | Entry and exit swaps through hidden marker upgrades and `replace_ability_action` | 3 uses display gates, not swaps | Departed; already retired |
| Base reinforcement (`docs/base-reinforcement.md`) | Reinforcement from inside: Hedgefire's own copy of the engine module, without the three hold tests of the reinforcement code and with a routine that seats the new soldier. Replacement Depot: one player upgrade per army at its HQs, and one SCAR rule in `scarutil.scar` beside garrison repair's | 1 for the upgrades; none for the engine part, which no data or SCAR can express ([measured](#measured-in-game)) | Aligned where a pattern applies; passed in game with all four armies |
| Squad weapons (`docs/squad-weapons.md`) | Item slots and sizes, packages without their caps, one-of-three requirements, companion upgrades (data); Drop buttons that add a marker upgrade, hidden removal abilities, and one SCAR rule in `scarutil.scar` that places the ground weapons as the stock Villers-Bocage drop does | 1, 2 and 3 | Aligned; passed in game with all four armies |
| Weapon production (`docs/weapon-production.md`) | Stand-in squads made by the shop's own spawner, on two page toggles (Blitzkrieg's building submenu) that hide the shop's own buttons by a mark; one SCAR rule in `scarutil.scar` turns each stand-in into its ground weapon, as the Drop rule and the stock Villers-Bocage drop place ground weapons | 1, 2 and 3 | Aligned; passed in game with all four armies; production through the button is checked by hand, since no script call makes a building produce |
| Smart retreat (`docs/smart-retreat.md`) | One SCAR rule in `scarutil.scar` that sends a new retreat to the nearest active reinforcement point of the team (the lists written from the data by its build), and one change in Hedgefire's engine module: the retreat state lets a new retreat order through. The Replacement Depot refills at the same points | none for the engine part: no data or SCAR turns a retreat once begun ([measured](#measured-in-game)) | Aligned where a pattern applies; passed in game with all four armies |
| Game options (`docs/game-options.md`) | Lobby options carried by Hedgefire's executable and engine module; one SCAR module in `scarutil.scar` applies them at the start with Blitzkrieg's calls (`Player_SetPopCapOverride`, `Modify_PlayerResourceRate`, per-army `ITEM_LOCKED` lists written from the data) and the campaign's for the commander tree, and a rule counts each army's reserve | Blitzkrieg's win conditions (SCAR scope), as lobby options instead of list entries | Aligned in its calls; the lobby rows are not a Blitzkrieg pattern |
| Menu reset (`docs/menu-reset.md`) | One SCAR rule in `scarutil.scar` that presses the button closing a page once its building is deselected, through a function of Hedgefire's engine module that sends a click's command | none: Blitzkrieg's submenus stay open when left | Departed at the owner's request; passed in game with all four armies |
| Deployment | Loose files, `-dev` | Same model | Aligned |

No rollback is needed.

**Correction.** The revision 3 test (a second repair button outside after buying the
kit) was read as "a squad-upgrade display gate does not hide a button". Blitzkrieg
relies on that gate throughout (pattern 3). The revision 3 ability also carried a
`required_in_state.garrisoned` display gate, which Blitzkrieg never uses for display;
that gate, not the squad-upgrade gate, explains the visible button.

## Rules for future features

- New behaviour goes in a new `hedgefire_*` blueprint. Edit a shared stock blueprint
  only when the change must reach every user of it.
- A button that depends on a state: a marker squad upgrade added and removed by an
  ability, and `required_squad_upgrade` with `usage_and_display` on the button. Never use
  `required_in_state` as a display gate. On a building, a mark hides squads and upgrades with
  reason `display`, but an ability only with `usage_and_display` ([measured](#measured-in-game)).
- A permanent unlock: `replace_ability_action` with `requires_removal = true`. Not for an
  always_on ability that squads on the field may already own: give the squads every variant and
  gate each on the player upgrade (pattern 2).
- Before relying on an engine behaviour, find a precedent in the stock data or in
  `local/reference/blitzkrieg/`, and name it in the feature's documentation. The precedent must
  show the same action in the same situation (for example, an effect on the caster's own
  structure from inside it), not only share flags with the new ability.
- An effect without a target click (an aura, an in-structure repair): an area target action
  (pattern 8), not a targeted ability. A search that must reach buildings sets
  `entity_targets = true`; one that reaches squads keeps it false.
- Every toggle with a button sets `ui_info.icon_name` (shown while on) and `ui_alternate_icon`
  (shown while off) to textures that exist, in the stock archives or exported by the feature; a
  button that lights up while on takes the `_hover` texture as its `icon_name`, as Blitzkrieg's do.
  A toggle that opens a submenu shows where it leads instead: a right arrow while off and the stock
  back button (`commands/icon_command_back`) while on (weapon production's page buttons, owner's
  request of 2026-12-02). The feature's build checks both. A command icon (`art/ui/ingame/commands`)
  also needs its `_hover` texture wherever the stock icon it stands beside has one: the game loads it
  for the button and logs it missing otherwise.
- A button on a structure: an ability in the structure's `ability_ext`, shown by
  `required_entity_upgrade` on a marker that units add to it (the forward HQ pattern). Its
  position must also be free among the in-hold abilities of every squad that can be inside, and lie
  in cells 5 to 11: the command panel has no ability button in its first row
  ([measured](#measured-in-game)).
- Repairing or healing a structure without a target click: an exclusive
  `health_regeneration_modifier` from a critical `apply_modifiers_action` in an area target, not
  `heal_action`, on structures that are repairable in vanilla; and a critical `animator_set_state`
  `Blowtorch_State` `Active` beside it, so the structure shows the spinning repair icon.
- Every engine behaviour a design relies on is checked in game by a case or probe before the
  feature is reported ([runtime testing](runtime-testing.md)).
- Rebuild building files (houses, and HQs, which embed panel data) only with the patched RGD
  writer: `node scripts/verify-toolchain.js` must report every stock file rebuilt byte for byte.
  Unpatched, it broke the damage of every rebuilt house and raised the start-up crash rate. Run the
  start-up check after any change to building files, and read the dumps of any crash to name the file.
- Give a converted house an ability through its conversion upgrade (`replace_ability_action`
  without removal), as Blitzkrieg does. To make houses repairable, give them the stock HQ health
  settings (`use_panel_health_system = false`, `can_repair = true`) and scale their hit points to
  keep their durability; a panel house cannot be repaired gradually.
- A SCAR rule must never raise an error: a Lua error in a rule pauses every script of the game.
  Run the rule's body under `pcall`, print the error to the SCAR log, and remove the rule.
  Confirm each engine function's argument count in game before relying on it.
- A SCAR rule runs in every player's game and must do the same on every machine, or a network game
  falls out of step: walk players by index and squads through `Player_GetSquads` and
  `SGroup_ForEach` (the engine's order), key tables by game ID numbers (`Squad_GetGameID`,
  `Entity_GetGameID`), never by squads, entities or players, use no `math.random`, and let
  `Game_GetLocalPlayer` steer only what is drawn (a counter, a button binding), never an order, a
  resource or a modifier. The one way to act on what only one machine knows (its player's selection) is
  `Hedgefire_PressAbility`, which sends a click's command to every machine ([menu-reset.md](menu-reset.md)).

## Copying from Blitzkrieg

Allowed, provided the mod still runs on a game where Blitzkrieg is not installed
(user decision, 2026-11-07). For every copied file:

1. Copy it from `local/reference/blitzkrieg/` (patch layer first, then base) into
   `mod/Hedgefire/`. Never mount, read or reference anything under the game's
   `Blitzkrieg\` folder or its archives at run time.
2. Follow every reference it contains, recursively: abilities, upgrades, squad and
   entity blueprints, weapons, slot items, criticals and other attribute files, plus
   art (textures, icons, models, animations), FX and sounds. A reference that resolves
   in the stock archives needs nothing; one that resolves only in Blitzkrieg is copied too. A unit
   or vehicle icon also brings the world symbol and portrait the game derives from its name
   ([measured](#measured-in-game)), and a model may be an animator blueprint (`.abp`) naming others.
   Actions count too: those a weapon or projectile names by path under `art/actions` (its firing and
   detonation), and those the engine builds from a weapon's `fx_munition_name` where its round lands
   (`art/actions/weapons/<hit|deflect>_<munition>_<surface>.action`), which no file names: a weapon
   whose munition has them only in Blitzkrieg fires silent, invisible rounds
   ([blitzkrieg-weapons.md](blitzkrieg-weapons.md#built-the-copies-effects-and-sounds-2026-12-07)).
   A name Blitzkrieg misspells and lacks itself gets the file it evidently meant, under that name.
   A model may be a mesh alone (the 100 kg bomb a Stuka bomb's projectile names: an `.rgm` without an `.rgo`),
   and its actions may swap in textures its mesh does not name (the C15TA's ambulance variant): the art copier
   takes both (2026-12-10). An action calls others by `ActionName`, a path under `art/actions` written with or
   without its leading backslash (`Weapons\deflect_shell_88mm_metal`, `\Terrain\physics_big_explosion`; a name
   without a folder is one of the model's own actions); the copier follows both since 2026-12-10 (it had read the
   first kind as sounds and listed the 75 mm HE hits and the mortar deflects as silent, which play). A DXT texture
   whose side is no multiple of four does not load ([measured](#measured-in-game)): the copier lists such a copy.
3. Give copied blueprints `hedgefire_` names where a stock file of the same path exists
   and must keep its stock behaviour, and update every reference to the new path. A stock squad Blitzkrieg
   fields with other requirements (the British Staghound, a reward in the stock game and a Field Support truck
   unit in Blitzkrieg; the AVRE, a call-in and an Armoured Command truck unit) is copied from Blitzkrieg so
   (`hedgefire_bk_`), and the stock squad keeps its role
   ([blitzkrieg-vehicles.md](blitzkrieg-vehicles.md#as-built-british-2026-12-10)). A stock entity a copy names is
   used as it is, unless the stock file would make the vehicle another thing: the Panzer Elite Panzer IV entity holds
   no weapon in the stock game (no player builds it), so Blitzkrieg's two Panzer IV squads on it stood unarmed (run
   `20261210T133124Z`); config `blitzkrieg_versions` copies Blitzkrieg's version of such a file under the prefix. Nor
   is such an entity's squad a scale reference: on the stock Panzer Elite Panzer IV squad (300 manpower, 30 s) the
   Panzer IV family took a placeholder's prices; the real Panzer IV is (2026-12-10).
4. Move Blitzkrieg string IDs into a Hedgefire range in `scripts/lib/localization.js`
   and update every `screen_name`, `help_text` and `extra_text` that uses them.
5. Remove or replace gates on Blitzkrieg-only state (for example its `ability_lock_out_*`
   marker upgrades or player upgrades that this mod does not grant), or the copy will
   never show. A gate on state Hedgefire never has is one of Blitzkrieg's that Hedgefire lacks the state of, and
   goes (the owner's "as far as Hedgefire has their state"): from a table of requirements, all of which must
   hold, it goes and holds (the Panzer Elite Logistik Kompanie's research, which Blitzkrieg ties to its own
   Truppenforschung building); from an OR it goes as that branch, which never holds (a NOT of an all-met table,
   `never` in `scripts/lib/blitzkrieg-copy.js`). Made always met there, it lifted the limit the OR set (the
   Wehrmacht fire direction ability, "own a Grille, a howitzer or an 88", and the British Victor target held with
   none of them; found 2026-12-10). A branch of an OR that asks the state's absence would hold rather than go:
   none is known, and the build fails on one. A gate on a file the copies bring anyway is not Blitzkrieg-only
   state: `scripts/build-blitzkrieg-vehicles.js` copies twice and keeps it the second time (the Grille, the one
   retreat point a Feldwebel may place).
6. Verify headlessly that no reference in the mod resolves only to Blitzkrieg data
   before deploying (`scripts/check-blitzkrieg-references.js`), then test in game. Read
   Blitzkrieg's archives in the order its module mounts them, the patch archives first: some files
   live only there (the Sten's squad-panel icon in `BKDataPatch.sga`).
7. A held weapon also needs a motion that answers its variable: copy Blitzkrieg's motion object for
   it, not only the model ([held-weapon-models.md](held-weapon-models.md)).
8. So does a team weapon's gunner: a crewed gun whose variable no layer of the gunners' motion tree
   answers stands alone, its gunner beside it, and no carried gun shows. Port Blitzkrieg's layer for
   it, and list its carried model where the crew's animator blueprint finds it: Blitzkrieg's
   `commonmeshes.abp`, or the crew's own blueprint when it names no such list (the M2HB's crew, which
   Blitzkrieg missed: [held-weapon-models.md](held-weapon-models.md#design), item 3). An event a copied
   motion tree fires near the very end of an animation may not fire: Blitzkrieg's gun entity showed its
   planted gun at 3.86 s of a 3.87 s set-up, and the gun stayed hidden after some set-ups; the copy uses the
   stock end-of-animation time, 999 (`art.event_times`,
   [blitzkrieg-weapons.md](blitzkrieg-weapons.md#the-defects-seen-in-the-scene-2026-12-08)).
9. Two builds that copy from Blitzkrieg are layered, never mutual: the later uses the earlier's copies
   as Hedgefire's, and the earlier counts the later's as Blitzkrieg's, so its output does not depend on
   whether the later has run. The vehicles are copied over the team weapons; when the teams' build
   counted the vehicles' copies as Hedgefire's, its gates on Blitzkrieg-only state stayed and 83 of its
   files changed ([blitzkrieg-vehicles.md](blitzkrieg-vehicles.md#as-built-2026-12-09)).
10. A gate on a commander tree node is on Blitzkrieg's tree even where a stock file has the node's name:
    Blitzkrieg gives its own nodes the stock nodes' names with its own content (its `allied_armor_00` is
    "Research: M4A3(76)W Sherman", the stock one "Raid"). Read the node's strings in Blitzkrieg before
    taking it for the stock one; kept as stock state, it made three US vehicles unbuildable. A node whose
    Blitzkrieg version keeps the stock node's screen name is the stock node, Hedgefire's own state, and its
    gate stays (`sameUpgrade` in `scripts/lib/blitzkrieg-copy.js`): the British `royal_engineers_11`, which the
    AVRE copy needs as the stock AVRE call-in does. A node with another stock string is Blitzkrieg's
    (`royal_canadian_artillery_11` carries the string of the stock tree's Supercharge, which Blitzkrieg moved).
11. An attribute name ending in `.rgd` is Blitzkrieg's error (the game's names end in `.lua`, and no stock
    entity blueprint holds one), meaning the `.lua` name. Since 2026-12-10 the copier reads it so itself
    (`scripts/lib/blitzkrieg-copy.js`): the British vehicles held thirteen in one chain (the Churchill 95 mm's and
    the Sherman V's squads named their own entities so, those entities their guns, the guns their shells), one
    leading to the next. `scripts/check-blitzkrieg-references.js` still refuses any left in the mod, and since
    2026-12-10 an entity, squad, weapon, slot item or critical named without its extension where the file
    exists (the Wehrmacht PzB 41 half-track named its entity so, and the inventory saw no vehicle; config
    `name_fixes`). Blitzkrieg also names files in the wrong folder (the late Tiger's high explosive gun under
    `tank_gun` for `tank_gun_he`) and with a doubled underscore (`critical__internal_fire`): look for the file
    meant before emptying a name nothing answers.
12. AI functions are dependencies too. A squad or ability names its AI tactic demand and its target and
    tactic filters by name (`TacticDemand_NearEnemyClump_M21_Mortar_HE`), and the AI player calls them; one
    its scripts lack stops every script of that AI ("Fatal AI Error - Execution Paused", the AI log's
    "failed to call tactic demand function ..."). Blitzkrieg defines its own in its AI scripts
    (`BKData.sga` `ai/tactics/*.ai`). `scripts/build-blitzkrieg-ai.js` copies each one a copy names, with
    the Blitzkrieg-only functions and constant settings it uses, recursively, into Hedgefire's module
    `Data/ai/hedgefire_blitzkrieg_ai.ai`, imported by the mod's copy of `default.ai`
    (`config/ai-scripts.json`); `scripts/check-blitzkrieg-references.js` refuses a name no AI script of the
    stock game or the mod defines (seen failing on fourteen names). Found 2026-12-10: the US AI stopped as
    soon as it had made an M21 half-track, and the row 2 teams' mortar barrages and the M5's HVAP round
    named such functions too (the owner met the error in a game of his own). A name a stock attribute file
    uses is no exception: the stock data names `TacticFilter_TrivialReject`, which no stock or Blitzkrieg
    script defines, only on squads whose AI never asks it, and the AI stopped once squad weapons let such
    squads pick up. A name neither defines goes in Hedgefire's own `Data/ai/hedgefire_tactics.ai`, written
    by hand ([squad-weapons.md](squad-weapons.md#the-ais-pick-up-tactic-found-2026-12-10)). Until 2026-12-24 the check
    left out the demands of a player's own abilities (`AITacticDemand_...`), of which Blitzkrieg gives one to the officers'
    HQ glider: a soldier's order is asked for it even when its tactic names no class, and the British AI stopped in the first
    second it had a Lieutenant (`ai_officer_calls`, run `20261224T163318Z`).

Models: Blitzkrieg's M1919A4 and M2HB heavy machine guns are Relic meshes that their archive
holds; Hedgefire derives its held models from them at build time
([held-weapon-models.md](held-weapon-models.md)), with its own mesh, marker and action names and
their team weapons' tripod meshes moved under the carried guns, and checks every texture, effect and
sound they name against the stock archives. Its gunners' motion tree follows Blitzkrieg's (a copy at
a path of its own with a layer of its own): it is built from the stock tree, into which the build ports
Blitzkrieg's layer for its team guns as Blitzkrieg has it, and not copied from theirs, whose stock layer
answers Blitzkrieg's own MG42 instead of the stock team's. Two of their firing
sounds play Blitzkrieg-only samples (stored under stock Flakvierling paths, which they would also
replace), so the stock sound of the same gun takes their place.
