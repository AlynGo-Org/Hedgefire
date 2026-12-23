# Blitzkrieg's sixteen infantry squads (group 3): implementation plan

**Spec:** [blitzkrieg-remaining.md](../blitzkrieg-remaining.md#3-new-infantry-squads), the owner's decisions of 2026-12-22 (the list below was shown and
accepted; group 2 before it, accepted the same day).
**Skill:** `running-a-plan`. The way in is the one the commander trees' infantry took (`crew_squads`, 2026-12-17).

**Goal:** the sixteen squads Blitzkrieg's production buildings make and Hedgefire's lack are made in Hedgefire's buildings, on the stock scale, with
their men, weapons, orders and cards working in game, used by the AI, self-contained.

## Execution protocol

Run every task to the end. One checkpoint: after task 6 the owner plays the manual scene with the four armies. Then group 5 (defensive buildings) gets
a plan of its own. Everything else is a ruling, recorded below or in the configs.

## The squads

| Army | Squad (Blitzkrieg's file) | Men | Scale reference |
| --- | --- | --- | --- |
| US | Recon Troop (`recon_squad`) | 1 | Sniper |
| US | Repair Engineer Team (`engineer_repair`) | 3 | Engineers |
| US | Anti-Tank Squad (`ranger_team_at`) | 4 | Rangers |
| British | Boys AT rifle team (`tommy_boys_at_squad_build_hq`) | 3 | Infantry Section |
| British | Assault Squad (`tommy_assault_squad`) | 5 | Infantry Section |
| British | Anti-Tank Squad (`tommy_at_squad`) | 4 | Infantry Section |
| British | Vickers team (`heavy_machine_gun_section_build`) | 3 + gun | Vickers emplacement crew |
| British | 6-pounder (`cw_6_pounder`), 17-pounder (`cw_towed_at_gun_squad`) | 3, 5 + gun | US 57 mm gun |
| Wehrmacht | Aufklärer (`aufklaerer_squad`) | 1 | Sniper |
| Wehrmacht | Light Anti-Tank Squad (`panzerbusche39_at_squad`) | 4 | Grenadiers |
| Wehrmacht | Panzerjäger (`panzerabwehr_squad`) | 4 | Grenadiers |
| Panzer Elite | MG42 team (`heavy_machine_gun_pe_section`) | 3 + gun | Wehrmacht MG42 team |
| Panzer Elite | Assault Pioneers (`sturmpionier_squad`), Tank Hunter Panzer Grenadiers (`panzer_grenadier_ts_squad`) | 6, 6 | Panzer Grenadiers |
| Panzer Elite | Sniper (`sniper_pe_squad`) | 1 | Wehrmacht sniper |

Each number of a man (price, build time, hit points, speed) is Blitzkrieg's times the reference's stock number over Blitzkrieg's, as for every copy
([blitzkrieg-vehicles.md](../blitzkrieg-vehicles.md)); the squads keep Blitzkrieg's size.

## Tasks

- [x] **1. The inventory**: the squads in `crew_squads` with their references and cells (`config/blitzkrieg-vehicles.json`); every building's panel
  with a cell and a page for each.
- [x] **2. The copies**: weapons on the stock scale (`weapon_references`), what is dropped, texts, icons, models, sounds; every build's `--check`,
  references 0. What a file name alone registers, what a retreat ends, the extensions and types of each man (the lessons of group 2).
- [x] **3. The cards**: each order a cell of its own (`config/command-cards.json`), the Drop buttons beside them; captures.
- [x] **4. The case** `infantry_squads`, one part per army, red first: the building makes the squad at its price, the men hold their weapons and
  fire, each order is carried out, a machine gun and a gun set up, a retreat works, a wounded squad is reinforced.
- [x] **5. The AI**: its orders classified, the squads made in a watched game (`ai_usage --part rich --win-condition zannihilate`).
- [x] **6. The rest**: docs, `changes.md`, roadmap, the manual scene, commit.

## Run record

1. The inventory took all sixteen by `crew_squads`. Left to itself the layout moved stock buttons (the Volksgrenadiers, the Bren carrier, the
   Armoured Command Truck), so that each new squad has its cell and page by hand (`squad_cells`, `squad_pages`, `squad_buildings`, `button_cells`,
   `new_squads_page`: new keys of `config/blitzkrieg-vehicles.json`).
2. **Rulings.** The 6-pounder is Blitzkrieg's squad (`blitzkrieg_squads`), for the stock one is the Villers-Bocage mission's; the 17-pounder is
   priced by the stock 6-pounder (483), for the US 57 mm gun's ratio made it 343, below the Pak 40's 560 by more than the guns differ; the
   scouts keep Blitzkrieg's population of 2 (a sniper's ratio gave 1.33); the Panzerjäger's build time follows the Volksgrenadiers' (34 s, not
   93). The Assault Pioneers' limit counts the squad itself until group 4 brings the forward headquarters' one.
3. **What the checks found:** 27 pictures and models, nine soldiers whose hands show a picked-up weapon only with Hedgefire's own model list, one
   unit type (grb39), seven orders without an AI class, an engineer without the smart retreat's mark, the lobby's infantry-only list.
4. **What the game found:** no world symbol for the 17-pounder; no armour-piercing order for the Panzer Elite's MG42; the Commando
   weapon teams aside, three tree squads whose retreat left Hold Position on. The scouts and the repair team never shoot: they are unarmed in
   Blitzkrieg too (the first version of the case took the HQ bunker's fire for theirs).
5. The prices are read from the built files; the case checks that a squad is made, not what it costs. Made and refused by doctrine: US `213548Z`, British `212641Z`, Wehrmacht `212405Z`,
   Panzer Elite `212931Z`. Men, fire and reinforcement: British `223337Z`, Panzer Elite `223815Z`, US and Wehrmacht in the full runs of item 6.
   Orders (`infantry_orders --part <army>-new`): US 13 (`215050Z`), Wehrmacht 17 (`215343Z`), British 22 (`220752Z`), Panzer Elite 28 (`222912Z`).
   Panels: `225351Z`, `225551Z`, `225757Z`, `225958Z` (`ui_infantry_panels`).
6. The AI: two watched games (`000249Z`, `234515Z`; one more, `230218Z`, ran out of time while other programs held the processor) made six of the
   sixteen: the US Recon Troop, the British Boys team, Assault Squad, Vickers team and 6-pounder, the Wehrmacht Panzerjäger (and gave the Assault
   Squad's grenades and smoke, the Boys rifle's firing position, the Panzerjäger's ambush). An AI makes a third of its units in one game, so
   that the case now asks its rating itself: all sixteen are wanted and made (Panzer Elite `002324Z`, US `002655Z`, Wehrmacht `002920Z`, British `003142Z`).
7. The last commit's files put into the game: the squads' blueprints are not there, in all four armies (`001736Z`, `001836Z`, `001933Z`, `002032Z`).
   The medics out of Hold Position: `003650Z`, `003835Z`.
8. The owner played the scene with each of the four armies on 2026-12-23 and accepted all four.
