# Roadmap

Requests from the owner that are not built yet, with their status. When a request's design is
approved, its row links to the design; what is built is listed in [`changes.md`](changes.md).

## Batch of 2026-12-05

Received on 2026-12-05 as one batch. The owner's process for it: every request is clarified until it
is clear and known to be feasible, then recorded here; then all of them are built and tested in one
run, in an order the agent chooses; at the end a manual test scene is prepared and started for each.

| # | Request (the owner's words, translated) | Status |
| --- | --- | --- |
| 1 | Some squads die when one man is left: a three-man mortar team's third man is killed automatically when the other two die. This is unnatural. Find every squad in the game whose last man is killed automatically and change it: when that man is left alone, he flees out of the game, running at his full natural speed to the side of the map, leaving it, and disappearing. | Clarifying |
| 2 | Blitzkrieg has several game modes that can be chosen when the game is set up and the map selected. Research them, report, and decide together which ones Hedgefire gets. | Clarifying |
| 3 | Blitzkrieg designs many weapons and gives them to the armies in different forms. Add those weapons to Hedgefire, with a proposal of how they enter the game and its gameplay. | Clarifying |
| 4 | When a US sniper reaches his fifth star, he can add a partner. The second man of the two-man team is a spotter: a simple weapon, but binoculars as his main tool, to extend the sniper's sight, as real snipers have an assistant for sight and guidance. The spotter's presence gives the sniper abilities such as more accuracy, sight and range. | Clarifying |
| 5 | In combat, infantry keep moving toward the enemy and expose themselves. Remove the pointless forward moves; keep the troops' natural behaviour, but keep the distance to the enemy and pick the best positions. | Clarifying |
| 6 | Retreat should be smart: not always to the base, but to the nearest place where the squad can be reinforced, which may be the nearest building that reinforces, even a teammate's. Exception: engineers always return to the base or main HQ. | Clarifying |
| 7 | An option in which no army can use the Company Commander (the support doctrines). | Clarifying |

### What the research found (2026-12-05)

Read in the stock data (`reference/vanilla`), Blitzkrieg's attribute and data archives, and the
engine module's exported names. Engine behaviour listed here is not yet measured in game.

1. **Last man.** The mechanism is a team weapon's crew roles: a weapon whose `team_weapon_ext`
   marks two roles `required` (gunner and loader) is abandoned when one man is left, and its
   `on_abandon_action` (`critical_action\make_dead`) kills him. 34 stock blueprints have it: every
   mortar, anti-tank gun, howitzer, the Nebelwerfer, the 88 and the Bofors, with campaign variants.
   Heavy machine guns need one role and fire on with one man; the Flakvierling and three campaign 88s
   use `no_action` and kill nobody. The abandoned weapon stays on the field for any squad to crew.
2. **Game modes.** Blitzkrieg's modes are win conditions (`Data/scar/winconditions/`, one entry each
   in the lobby's victory condition list): Annihilation with a population cap of 150, 200, 225, 250
   or none; Fun Mode (cap 350, double income); Annihilation with infantry only (every vehicle,
   emplacement and vehicle call-in locked through `Player_Set*Availability`, cap 175); Victory Points
   with fixed tickets (2500; 750, 1000 and 1250, some with cap 250, one infantry only).
3. **Weapons.** Blitzkrieg adds 464 weapon files, 210 slot items and 69 team weapon entities. The
   weapons come in three forms: about 40 hand-held infantry weapons (MG34, StG44 with scope,
   Panzerbuechse 39, Panzerfaust 100, Granatbuechse 39, Kar98 and G43 scoped, M1919A6, M1941 Johnson,
   M3 grease gun, M12 shotgun, Sten, FG42 variants, and others), about 30 kinds of team weapon
   (M1919A4 and .50 cal machine guns; 50, 81, 107 and 120 mm mortars; Pak 36, 40 and 43; 37 and 76 mm
   guns; LeIG 18; 75 mm pack howitzer; Flak 38 and 43; M55 Maxson; 300 mm Nebelwerfer), and the guns
   of Blitzkrieg's own vehicles.
4. **Spotter.** Precedents: Blitzkrieg's two-man British `artillery_spotter_squad` (a second entity
   type in the squad), its `spotting` ability (binocular animation, weapon off while spotting) and
   `sniper_sight_bonus` (always on, +10 sight). The engine exports `Squad_Merge` and `Squad_Split`,
   and stock abilities call SCAR functions by name (`scar_function_call`). The stock US sniper:
   sight 35 m, range 50 m, accuracy 1.0 beyond short range, 340 manpower.
5. **Infantry behaviour.** A squad's moves in combat come from its squad AI plans
   (`Data/squadai/*.squadai`, named in `squad_combat_behaviour_ext`). The stock infantry attack plan
   bounds forward to 85, 70, 75 and 60 % of its shortest weapon's range and moves for line of sight;
   the idle plan moves a squad that is shot at. Blitzkrieg ships its own copies and removed the line
   of sight moves and the idle move, but kept the forward bounds.
6. **Retreat.** A squad retreats to the buildings whose unit types are in its
   `squad_retreat_ext.retreat_building_types` (stock: `hq`, `hq_wreck`, `retreat_target`); in
   Skirmish only HQs carry those types. A squad reinforces only inside the radius
   (`spawner_ext.reinforce_radius`) of its army's reinforcement points: HQs, production buildings,
   the British trucks, converted houses, and the M3, 251 and 250 half-tracks. Blitzkrieg retreats to
   other targets with `retreat_action` and `entity_type_to_retreat_to` (to an officer, a glider, a
   half-track). Engineers: US Engineers, Wehrmacht Pioneers, British Royal Engineers; the Panzer
   Elite have none. Whether the engine picks the nearest of several targets, and whether a squad may
   reinforce at a teammate's building, is not measured (the harness plays one against one).
7. **No commanders.** The stock campaign switches the Company Commander off with three calls
   (`setup.scar`, `__DisableCompanyCommanderTree`): no command point income
   (`Modify_PlayerResourceRate(player, RT_Action, 0)`), no kicker, and the button disabled
   (`UI_BindingSetEnabled("company_commander", false)`).
