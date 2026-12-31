# Weapon production

One building per army makes infantry weapons and puts them on the ground in front of itself, where
any squad can pick them up:

| Army | Building | Sells |
| --- | --- | --- |
| US | Supply Yard | the Allied list (US and British weapons) |
| British | Headquarters Command Truck | the Allied list |
| Wehrmacht | Kampfkraft Centre | the Axis list (Wehrmacht and Panzer Elite weapons) |
| Panzer Elite | Logistik Kompanie | the Axis list |

Three buttons on each of these buildings open a submenu page by kind: anti-tank weapons, rifles and
submachine guns, and machine guns (four pages from 2026-12-06 for Blitzkrieg's weapons, the fourth the
heavy weapons page, whose crewed teams the army's production buildings make since 2026-12-07,
[blitzkrieg-weapons.md](blitzkrieg-weapons.md); before, two: anti-tank and infantry weapons). On a page, the building's own buttons give way to the weapons. A weapon is made like a
unit: it waits in the building's queue with a progress bar, several of one weapon can be queued, and
a cancelled one is refunded.

Status: **design approved by the owner on 2026-12-02, built and verified in Skirmish the same day**
by `plans/2026-12-02-weapon-production.md` (results:
[Verified](#verified-2026-12-02)). Production through a building's buttons (the queue, its time and
price, cancelling, the rally point) is checked with posted clicks in the test game's window, because
no script call makes a building produce ([Measured](#measured-2026-12-02)). Not released ([`changes.md`](../CHANGELOG.md)); LAN and the
campaign are checked by hand. **Extension approved by the owner on 2026-12-03, built and verified in
Skirmish the same day** by `plans/2026-12-03-weapon-unlocks-and-ai.md`:
the weapons unlock in two steps per army, and the AI buys them too
([Unlocks and the AI](#unlocks-and-the-ai-designed-2026-12-03); results:
[Verified (2026-12-03)](#verified-2026-12-03)). **Four pages** (owner, 2026-12-05, for Blitzkrieg's
weapons): built and verified in Skirmish on 2026-12-06 by Task 12 of
`plans/2026-12-05-request-batch.md` (results:
[Verified (2026-12-06)](#verified-2026-12-06)); the heavy weapons page held Blitzkrieg's team
weapons from Task 14 until 2026-12-07, when the owner moved them to the production buildings of their
kind and the page went: **three pages** since
([blitzkrieg-weapons.md](blitzkrieg-weapons.md#built-the-teams-in-their-buildings-2026-12-07)).

## Decisions (owner, 2026-12-02)

- Wanted: "In the Wehrmacht's unit upgrade buildings and in the US upgrade building, add the ability
  to produce weapons. Add a submenu for it: entering it switches the building's options to buying
  weapons. The US must be able to produce every hand-held weapon that US and British infantry can
  have, and the Germans every weapon the Wehrmacht and the Panzer Elite can have. Choose the time and
  resource costs yourself, by each weapon's power and abilities. When a weapon is ready, release it
  in front of the building."
- Buildings: "Supply Yard and Kampfkraft Centre", the two buildings whose only work is upgrades.
- Panzer Elite and British: "yes, they get it too": the Logistik Kompanie and the British HQ, each with
  its side's list.
- Weapons: "all, with a ground version made" for the weapons that the game never puts on the ground.
- Production: "like making units". The alternative, one of each weapon at a time like research, was
  declined.
- Prices and times: left to the designer, by each weapon's power (section 2).
- Page buttons (asked mid-build): entering a page must read as going into a submenu, for example a
  right arrow, and returning must read as "back". Of three designs shown side by side, the owner
  chose the stone arrow plaque over the page's weapon, with the stock back button to return.
- Testing: posted clicks in the test game's window may press the buttons, to check making a weapon
  through them (`weapon_production_ui`).

## Decisions (owner, 2026-12-07, after the British manual scene)

- The British HQ truck's build menu (the green building with tools, which the stock `taskbar.lua`
  always puts at cell 5) shows inside the shop's pages; it must not.
- **Back** is always at the bottom-left cell (9) of every page, in every army.
- The rally point's flag means nothing inside a page; it shows only at the building's top level.
- A building's menu goes back to its top level when the building is deselected: the next time it is
  selected it shows its own buttons, not the page left open. Every army.
- First in the order of work ([roadmap](roadmap.md#requests-of-2026-12-07)); where the game cannot do
  one of these, the owner is told why.

Built on 2026-12-07 ([1. Pages](#1-pages)): Back at cell 9 of every page in every army, and the
British truck's build menu gone from its pages. The game cannot hide the rally point on a page: it is
a control the engine draws on every building that makes units
(measured: [Measured (2026-12-07)](#measured-2026-12-07)). The main mode after a deselection came on
2026-12-16, through the engine module: [menu-reset.md](menu-reset.md).

## What exists (stock data and Blitzkrieg, read 2026-12-02)

**The buildings' command cards.** Twelve cells, numbered by row (1 to 4, 5 to 8, 9 to 12). A building
that makes units shows its rally point at 12, which no attribute file names
([measured](blitzkrieg-architecture.md#measured-in-game)). Every squad, upgrade and ability it offers
asks for a cell (`ui_group_position`; for a squad, in `squad_ui_ext`). Two buttons that ask for one
cell take turns only when requirements show one at a time: the British truck's squads share 1 and
2, and Blitzkrieg's Krieg Barracks gives its submenu's squads the cells of the squads they replace.

| Building | Blueprint | Its own buttons today |
| --- | --- | --- |
| Supply Yard | `ebps/races/allies/buildings/quarter_master` | two resource upgrades at 1 and 2; makes no units, but has a `spawner_ext` |
| Kampfkraft Centre | `ebps/races/axis/buildings/quarter_master` (Hedgefire's, from `build-veterancy.js`) | the next level of each of four veterancy groups at 1 to 4 (twenty upgrades, four shown); makes no units, but has a `spawner_ext` |
| Logistik Kompanie | `ebps/races/axis_panzer_elite/buildings/logistik_kompanie` | three vehicles at 1 to 3, an off-map bombardment at 6, upgrades at 9 and 10 |
| Headquarters Command Truck | `ebps/races/allies_commonwealth/vehicles/hq` and `hq_reinforcement` (Hedgefire's, from the HQ layer) | seven squads at 1, 2, 3 and 6, Replacement Depot at 4, the set-up and mobility controls at 9; economy and speed upgrades in the unit upgrade panel |

**Weapons.** The hand-held infantry weapons of each side. A ground version is the entity a squad
picks up (a slot item's `drop_item_entity`).

| Side | Has a ground version in use | Has one that nothing uses | Has none |
| --- | --- | --- | --- |
| Allied | M9 bazooka, M18 recoilless rifle, BAR, M1919, .50 cal, PIAT, Bren, Boys anti-tank rifle | Thompson (`allied_m1_thompson_item`, drawn with the BAR prop) | M2 flamethrower, the British sharpshooter rifle, the Tommies' rifle grenade (a Lee-Enfield with a launcher) |
| Axis | Panzerschreck (a Wehrmacht and a Panzer Elite version), MG42, MG42 HMG | MP44 (`axis_mp44_item`, with the stock MP44 prop) | MP40, G43, FG42, Flammenwerfer 42 |

Campaign variants (`trun_`, `villers_bocage_`, `la_fiere_`) are left out. So are the Panzerfaust (a
single-shot item, as in [`squad-weapons.md`](squad-weapons.md#3-drop)), grenades, explosives and
tools, and the guns that are only a unit's own weapon (line rifles, snipers' rifles), which no squad
buys or picks up.

**Precedents.**

1. **A submenu on a building.** Blitzkrieg's `abilities/building_submenue` is a toggle at cell 11
   (`ui_alternate_icon` `commands/icon_command_build_more`). Switched on, it adds the marker upgrade
   `upgrade/ability_lock_out_submenue` to the building; switched off, it removes it. The building's
   squads carry `required_entity_upgrade` on that marker with reason `display`: `is_present` true for
   the submenu's squads, false for the others. Blitzkrieg puts it on its Krieg Barracks (nineteen
   squads), its Motor Pools, **the Panzer Elite Logistik Kompanie and the British HQ trucks**. Its
   British HQ upgrades are gated the same way (`commonwealth_munition_upkeep_upgrade_basic`).
2. **A ground weapon made by data.** Blitzkrieg's supply crates (`ebps/props/supply_drop_*`) run
   `ability_action/spawn_entity` with `player_owned` false. Each crate puts three ground weapons into
   the world when it is created. The stock data uses the same action in 36 files for mines, booby
   traps and smoke (for example `abilities/greyhound_mines`), never for a ground weapon. Its fields are
   the blueprint, a target filter, a duration, `player_owned` and `permanent`: no offset.
   ([`squad-weapons.md`](squad-weapons.md#approaches-considered) said until 2026-12-02 that neither
   the stock data nor Blitzkrieg uses it.)
3. **A ground weapon placed by SCAR.** The stock Villers-Bocage drop and this project's Drop rule
   (`Util_CreateEntities(nil, ...)`, measured: any squad picks such a weapon up).
4. **New ground versions.** Blitzkrieg made ground versions of the FG42 (with the stock MP44 prop
   model), the MP40 and the Thompson (with prop models of its own), and the MG34, M1919A6 and M1941.
5. **No building makes entities.** No stock or Blitzkrieg building lists one in
   `spawner_ext.entity_table`: buildings make squads and upgrades only.

## Approaches considered

- **Production.** Chosen by the owner: like units. Each weapon is a squad blueprint, a stand-in that
  the building makes and that becomes the ground weapon as soon as it appears. Declined by the owner:
  like research, which allows one of each weapon in the queue at a time. Rejected: the building
  making the ground weapon itself, since no building makes entities (precedent 5).
- **Turning the stand-in into the weapon.** Chosen: a SCAR rule, as the Drop rule does. It places the
  weapon on a ring at the stand-in's spot, at fixed offsets, and removes the stand-in. Rejected: data
  alone, with `spawn_entity` in the stand-in's creation actions (precedent 2). That action takes no
  offset, so five weapons from one queue would lie in one spot and look like one. The stand-in would
  also have to die, because the ability, upgrade and critical action lists have no action that removes
  a squad without killing it.
- **Submenu.** Chosen: Blitzkrieg's building submenu (precedent 1), twice per building, one page by
  role. A page has ten cells for weapons: 1 to 11, less its own button (12 is the rally point). The
  Allied list has twelve weapons, so one page cannot hold it. Rejected: one page with a weapon fewer
  (the owner asked for all). Rejected: a "Weapons" button that opens a choice of two pages, which costs
  a click more each time for the same weapons.

## 1. Pages

Three pages since 2026-12-07, in this order: anti-tank weapons, rifles and submachine guns (with the
flamethrowers and the grenade launchers), and machine guns. From 2026-12-06 (owner, 2026-12-05:
[blitzkrieg-weapons.md](blitzkrieg-weapons.md#decisions-owner-2026-12-05)) a fourth, heavy weapons,
held the army's Blitzkrieg team weapons, until the owner moved them to the production buildings of
their kind ("the shops make no people", 2026-12-07). Two before: anti-tank and infantry weapons.

- Each shop building owns one page button per page, `hedgefire_weapons_page_<page>`, and Back,
  `hedgefire_weapons_back`: abilities without cost or recharge, usable while a squad is inside, and
  instant (activation `timed` for no time, as the stock off-map abilities of a building). A page
  button adds two marks to the building: its page's (`upgrade/hedgefire_weapons_page_<page>`) and the
  open mark (`upgrade/hedgefire_weapons_open`), each a copy of the stock marker
  `upgrade/ability_lock_out` (no action, no requirement, no button). Back removes every page's mark and
  the open mark. Until 2026-12-07 each page button was a toggle, a copy of Blitzkrieg's
  `building_submenue`, that became its page's back arrow in its own cell; the owner asked for Back
  always at the bottom-left, and a toggle that Back switched off from outside would stay on and need
  a second press to open its page again.
- **Main mode** (no mark): the building's own buttons and the four page buttons.
- **A page** (its mark): its weapons in the order of section 2, each in the next free cell (each
  stand-in asks for its cell in `squad_ui_ext.ui_group_position`), and Back at the bottom-left cell
  (9), shown and usable only on a page (the open mark present, reason `usage_and_display`). The page
  buttons are hidden and refused on a page (the open mark absent, `usage_and_display`). The building's
  own buttons are hidden on the open mark: one requirement each, `is_present` false, reason `display`
  (`usage_and_display` for an ability), as Blitzkrieg gates its submenu's squads on its one submenu
  mark. One mark keeps each own button at one requirement slot: two of the British truck's squads have
  only three free. The rally point stays: the engine draws it (below).
- **Cells.** A page holds every cell but Back's (9) and the rally point (12): ten weapons on every
  shop. The page buttons and the own buttons leave their cells to the page's weapons, and a weapon of a
  page holds nothing against a page button in the main mode ([Measured (2026-12-06)](#measured-2026-12-06)).
  The page buttons and Back are abilities, which the command panel shows only in cells 5 to 11 (the
  same), so each page button takes a cell from 5 to 11 that no own button uses; where a page button
  or an own ability has cell 9 in the main mode (the US and Wehrmacht rifles, the British set-up),
  it and Back show in turn there, each while the other is hidden (`weapon_production_pages`, 2026-12-07):

  | Shop | Own buttons | Anti-tank | Rifles | Machine guns | Heavy |
  | --- | --- | --- | --- | --- | --- |
  | US Supply Yard | 1, 2 | 8 | 9 | 10 | 11 |
  | British HQ truck | 1 to 6, 9 | 7 | 8 | 10 | 11 |
  | Kampfkraft Centre | 1 to 4 | 8 | 9 | 10 | 11 |
  | Logistik Kompanie | 1 to 3, 6, 9, 10 | 5 | 7 | 8 | 11 |

  The design's Logistik cells were 4, 5, 8 and 11; at 4 the anti-tank page button never showed. The
  build refuses a page button below cell 5 or in an own button's cell, Back outside cells 5 to 11, and
  a page with more weapons than its cells.
- **The British truck's two command trucks** (the Field Support and Armor Command trucks) are buttons
  of their own, in cells 5 and 6 of the main mode, hidden on a page as the truck's other own buttons
  are (`shops[].menu_cells`). The stock truck lists them in a build menu, whose button showed on every
  page (the owner's British scene, 2026-12-07): the game shows a build menu's button while the menu
  lists any item, hidden by a requirement or not. With no item left, the button is gone. Cell 6 also
  belongs to the stock Eselschreck donkey cart, which never shows in play: nothing grants its
  `donkey_upgrade` (`shops[].never_shown`).
- **What hides on a page**: every squad, upgrade and ability with a button that the building offers,
  stock and Hedgefire. That is:
  - Supply Yard: 2 upgrades.
  - Kampfkraft Centre: 20 upgrades.
  - Logistik Kompanie: 3 squads, 2 upgrades and 1 ability.
  - British trucks: 7 squads, the spawning, mobility and Replacement Depot upgrades, and the set-up
    ability.

  The trucks' economy and speed upgrades sit in the unit upgrade panel and stay, unless the probe
  finds them in the command cells.
- **The British trucks** can make units only while set up. Their weapons carry the same requirement as
  their own squads (`commonwealth_building_enable_spawning`). Back always shows on a page, so a page
  that is open when the truck packs up can still be closed.
- **The main mode again after the building is deselected**, since 2026-12-16: [menu-reset.md](menu-reset.md).
  The interface's own menus, which the game leaves when the selection changes (a build menu), cannot be
  opened from a building: their buttons do not show on one.
- **What the game cannot do**: *the rally point only in the main mode* (the owner's request of 2026-12-07;
  [Measured (2026-12-07)](#measured-2026-12-07)). The rally point is a control the engine draws on every
  building that makes units (`entity_commands` in the stock `game/taskbar.lua`, cell 12), and a
  button given cell 12 does not show. The taskbar's only conditions are the engine's `in_hold` and
  `is_converted_building`; none reads an upgrade, so nothing can hide it on a page.

The US Supply Yard, as a sketch (`B` Back; the heavy weapons page, `Hvy` in cell 11 until 2026-12-07,
went with its teams to the production buildings:
[blitzkrieg-weapons.md](blitzkrieg-weapons.md#built-the-teams-in-their-buildings-2026-12-07)):

```text
Main mode                  Anti-tank page              Rifles page                Machine gun page
[Res 1][Res 2][    ][   ]  [Bazooka][M18][PIAT][Boys]  [Thom][M2  ][Sharp][RGr ]  [BAR ][M1919][.50][Bren]
[     ][     ][    ][AT ]  [Rifle G][   ][    ][    ]  [ .. ][ .. ][ ..  ][    ]  [    ][     ][   ][    ]
[Rifl ][ MG  ][    ][Ral]  [B      ][   ][    ][Ral ]  [B   ][    ][     ][Ral ]  [B   ][     ][   ][Ral ]
```

## 2. Weapons, prices and times

- **Price**: the weapon's stock price per weapon, the package price divided by the weapons it gives,
  rounded to 5. Where two armies sell the weapon, the dearer price applies: a shop gives the weapon to
  any squad, so it must not undercut a stock package.
- **Time**: 10 s plus 1 s per 5 munitions, rounded to 5 s, at most 45 s.
- **No population, no upkeep.** A weapon is sold without the doctrine or research that its stock
  package needs, since the owner asked for all weapons. The building's own rules for making units
  still apply (it must exist, and it must be in supply where its units need supply).

**Allied list** (Supply Yard, British HQ trucks):

| Page | Weapon | Stock source | Price | Time |
| --- | --- | --- | --- | --- |
| anti-tank | M9 bazooka | 2 for 60 MP + 90 MU | 30 MP + 45 MU | 20 s |
| anti-tank | M18 recoilless rifle | Airborne, 2 for 125 MU | 65 MU | 25 s |
| anti-tank | PIAT | 2 for 75 MU | 40 MU | 20 s |
| anti-tank | Boys anti-tank rifle | 1 for 35 MU | 35 MU | 15 s |
| infantry | BAR | 2 for 90 MU | 45 MU | 20 s |
| infantry | M1919 | 1 for 100 MU | 100 MU | 30 s |
| infantry | .50 cal | 1 for 100 MU | 100 MU | 30 s |
| infantry | Bren | 2 for 75 MU | 40 MU | 20 s |
| infantry | Thompson | Rangers, 4 for 100 MU | 25 MU | 15 s |
| infantry | M2 flamethrower | 1 for 50 MU | 50 MU | 20 s |
| infantry | Sharpshooter rifle | 1 for 35 MU | 35 MU | 15 s |
| infantry | Rifle grenade (Lee-Enfield with a launcher) | Tommies, 2 for 75 MU | 40 MU | 20 s |

**Axis list** (Kampfkraft Centre, Logistik Kompanie):

| Page | Weapon | Stock source | Price | Time |
| --- | --- | --- | --- | --- |
| anti-tank | Panzerschreck (the Wehrmacht's in the Kampfkraft Centre, the Panzer Elite's in the Logistik Kompanie) | 1 for 75 MU in both | 75 MU | 25 s |
| infantry | MG42 | 1 for 75 MU | 75 MU | 25 s |
| infantry | MG42 HMG | 1 for 200 MU | 200 MU | 45 s |
| infantry | MP40 | Volksgrenadiers, 5 for 50 MU | 10 MU | 10 s |
| infantry | MP44 | Wehrmacht 2 for 75, Panzer Elite 4 for 75 | 40 MU | 20 s |
| infantry | G43 | 2 for 50 MU | 25 MU | 15 s |
| infantry | FG42 | Fallschirmjäger, 4 for 75 MU | 20 MU | 15 s |
| infantry | Flammenwerfer 42 | 1 for 50 MU | 50 MU | 20 s |

The stock sources are the upgrades in `upgrade/*/items/` (and `allies_50cal_hmg_squad` for the
.50 cal), read 2026-12-02. The prices and times live in `config/weapon-production.json`.

**Blitzkrieg's hand-held weapons** (2026-12-06, [blitzkrieg-weapons.md](blitzkrieg-weapons.md)), by
the same rule from Blitzkrieg's dearest package per weapon, after the stock weapons of their page:

| List | Page | Weapon | Price | Time |
| --- | --- | --- | --- | --- |
| allied | anti-tank | M9 bazooka with M6A3C rockets | 60 MU | 20 s |
| allied | machine guns | M1919A6 | 75 MU | 25 s |
| allied | machine guns | M1941 Johnson | 45 MU | 20 s |
| allied | rifles | M12 shotgun | 50 MU | 20 s |
| allied | rifles | M3 grease gun | 15 MU | 15 s |
| allied | rifles | Sten | 10 MU | 10 s |
| axis | anti-tank | Granatbüchse 39 | 25 MU | 15 s |
| axis | anti-tank | Panzerbüchse 39 | 25 MU | 15 s |
| axis | machine guns | MG34 | 75 MU | 25 s |
| axis | rifles | StG44 with ZF4 scope | 30 MU | 15 s |
| axis | rifles | G43 with scope | 40 MU | 20 s |

The British HQ truck then lists eighteen weapon stand-ins after its seven squads, to `squad_25` of its
squad table ([blitzkrieg-weapons.md](blitzkrieg-weapons.md#built-the-hand-held-weapons-2026-12-06)).

## 3. Making and delivery

The shop queues a temporary unit. Both its entity and its squad have empty speech codes, including the fallback speakers,
so a weapon does not announce a sniper, lieutenant or grenadier. The regular soldier templates retain their own voices.
After a purchase reaches the ground the buyer alone gets the stock `UI/Operations/Assault/weapon_upgrade` effect, a weapon bolt closing.
The delivery rule runs in every mode that uses the shop. Computer purchases do not notify a human opponent.

The `weapon_production_sound` case uses the real production queue. Without the change, a Thompson reached the ground without
the delivery effect (`20261230T135202Z`). With the change there was exactly one call at 18.125 s, a real sniper arrived at 66.125 s
without another delivery call, and all eight checks passed (`T141805Z`). These are event times. The application was muted,
so this test does not identify the spoken words.

With the local-player guard, the four skirmishes passed 28 checks. Germany (`20261230T192943Z`) and Panzer Elite
(`T194853Z`) each bought one MP40. The British HQ truck (`T194340Z`) and US shop (`T195334Z`) each bought one Thompson.
Each delivery requested the effect once. The American and German snipers arrived separately without a second effect.
`tests/headless/weapon_delivery.lua` checks the same template with no local player, another player, the buyer and an
AI takeover. Only the local human buyer gets the effect.

In `20261230T195740Z-lan-plain-weapon-delivery`, two local clients bought weapons in turn. Both saw both drops.
Each requested the effect only on its own turn. Both passed nine checks with ten matching result lines and no
sync error. This silent match does not establish how the original sniper line sounds. The existing campaign
check opens a tank mission without a shop, so it provides no campaign purchase evidence.

- **Stand-ins.** One squad blueprint per weapon and per army that sells it:
  `sbps/races/<army>/hedgefire_weapons/hedgefire_weapon_<weapon>`, 18 per Allied army and 13 per Axis army. Each
  has one entity, `ebps/races/<army>/hedgefire_weapons/hedgefire_weapon_<weapon>`, whose `cost_ext` holds the price and
  the time. The entity is not visible, cannot be selected, has no sight, minimap mark or speech, and
  costs no population. Its AI class rating is 0 and it carries no weapon, so the skirmish AI's
  demand for it is 0, and the AI buys only squads with a demand above 0 (`ai/strategy_unit_purchase.ai`
  in `WW2Data.sga`; the demand is the class rating times the AI's class demand plus the anti-class
  ratings the engine derives from the squad's weapons; the stock medic squads are the precedent). The
  first build kept its template's rating (2 to 6) and weapon, and the Wehrmacht AI made stand-ins:
  17 weapons in twelve game minutes (run `20261202T123916Z`; the tester's US side, meant to be handed
  to the AI too, played no part: [Measured (2026-12-03)](#measured-2026-12-03)). The building lists the
  stand-ins in its squad table after its own squads.
- **The rule.** `Data/scar/hedgefire_weapon_production.scar`, imported by the mod's `scarutil.scar`
  beside the existing rules, runs every 0.25 s with its body under `pcall`. For each stand-in squad of
  each player:
  1. It finds the owner's shop nearest the stand-in within 40 m. A shop is a building, or the entity
     of a vehicle squad (the British HQ truck), which an entity search does not return, so the
     player's squads are searched too.
  2. The ring's centre is the stand-in's spot, where the building puts out what it makes. A spot
     closer to the shop's centre than its radius plus 5 m is pushed out to that distance (along the
     shop's facing when the spot is at the centre), so no slot of the ring lies inside the building.
  3. It places the weapon's ground entity on the next slot of the ring: eight slots at 2 m, then
     twelve at 4 m. The offsets are fixed, with no random numbers, so every machine of a LAN game
     places alike. The slot count is kept per shop. A slot beyond the playable area less 5 m
     (`scar.edge_inset`; the map's centre is the origin, `World_GetWidth` and `World_GetLength` its
     size) is skipped for the next one inside it, and only when every slot lies beyond it is the
     weapon laid on its edge. A British HQ truck by the map's edge, at the western start of
     `2p_argentan_crossroads`, first put its fourth to sixth weapons outside the area, where no squad
     could reach them (`blitzkrieg_weapons`, runs `20261206T092446Z`, `095210Z`); moved onto the edge
     instead, five of them lay along it 0.9 m apart (`weapon_production_delivery`, run
     `20261207T001803Z`); fixed 2026-12-06 and 2026-12-07.
  4. It removes the stand-in with `Squad_Destroy`, at once and with nothing to see (the stand-in is
     invisible). The script event `GE_SquadKilled` fires once for it; despawning first changes
     nothing, and no stock skirmish or multiplayer script listens to that event.
- The ground entity belongs to the world (`Util_CreateEntities(nil, ...)`), so any squad, own, allied
  or enemy, can pick it up, up to its one-weapon-per-man capacity
  ([`squad-weapons.md`](squad-weapons.md)). How long it lies there is the stock game's rule for
  ground weapons; this feature does not change it.

## 4. New ground versions

Two stock ground versions that nothing uses serve as they are or nearly: the MP44
(`axis_mp44_item`, used as it is, for both Axis shops; the same weapon in both armies) and the
Thompson (`allied_m1_thompson_item`, copied with another model). Every other new one is a copy of a
stock ground weapon with another model, the slot item it gives when picked up, and its name. The slot
items do not change: soldiers who die with these weapons still drop nothing, as in the stock game.
Hovering over one names its weapon. Every weapon the shops sell takes one item slot (the squad weapons
rule); the build asserts it.

**Every weapon lies as itself** (owner, 2026-12-16: "M3 Grease Gun", "Sten" and "Thompson" lay alike and
the M2 Flamethrower lay as a rifle). From 2026-12-02 the weapons without a stock ground prop borrowed the
stock MP44's or BAR's, because a soldier's own weapon model shows nothing on the ground but the pick-up
ring (Measured): its object file (`.rgo`) shows its meshes only on a soldier's variable. A model without
an object file shows whole, as every stock prop is: an `.rgm` and its `.sua` box. So
`scripts/build-ground-weapon-models.py` makes `gameplay/props/hedgefire_<id>.rgm` and `.sua` from each
weapon's own model as a soldier holds it: the parts the weapon does not have gathered into a point, its
longest side along z and its thinnest up, the lowest vertex on the ground, a gun on a tripod standing. The
ground version's box (`entity_blueprint_ext.simbox`) is the prop's. `config/ground-weapon-models.json` lists
the 19: Thompson, M3, Sten, M2 flamethrower, sharpshooter rifle (scoped), rifle grenade (with the grenade),
Boys rifle, M12 shotgun, M1941, .50 cal, heavy MG42, MP40, FG42, G43, scoped G43, StG44 with the ZF4,
Flammenwerfer 42, PzB 39 and GrB 39. The others keep their stock or Blitzkrieg prop.

- **Stock ground versions corrected for every user** (a dead soldier's drop, the Drop button, the shops;
  `config.ground_fixes`): the Boys rifle (the stock one names `Gameplay\Props\Boys_AT_Rifle`, which no
  archive holds: a "Missing RGM" cube), the .50 cal (the stock one shows the .30 cal) and the heavy MG42
  (the light one on its bipod).
- **Alike by nature**: the M9 bazooka and its M6A3C version, and the two Panzerschrecks, are one weapon
  (`config.same_looks`); the PzB 39 and the GrB 39 show the Boys rifle in the hands and on the ground, since
  no archive, Blitzkrieg's included, holds a model of either. Both builds refuse any other pair that looks
  alike.
- **Laid flat.** `Util_CreateEntities` without a direction faces an entity to its own spot; the engine moves
  the entity to the ground first, so wherever the ground is not at the given height the weapon pointed
  straight up or down, half of it buried, stock props too. The shops' rule and the Drop buttons'
  ([squad-weapons.md](squad-weapons.md)) now face it to a point 100 m along x.

Verified 2026-12-16 (`weapon_looks`: every sold weapon picked up from the ground by one soldier and a second
one laid by the Drop rule, each pair captured standing and after a walk): US `20261216T112057Z` before the
last two fixes (weapons upright, the Bren and the MG42 not held), US and Wehrmacht after them, Wehrmacht 65 checks,
no failure; the captures looked at (runs `20261216T113119Z`, US, and `20261216T113925Z`, Wehrmacht). The US run's
eight failures are the case's own, since mended: it looked for a laid weapon within 1 m of the spot. A first build wrote the turned normals over the vertices' weights, so
eight weapons lay two to four times too large; the vertex layout is now read from the model's own table.

## 5. Buttons and strings

- **Weapon buttons are one family** (owner's request, 2026-12-16): the weapon itself, the stock upgrade
  badge at its stock place, the stock icons' soft shadow, and no two weapons of one army alike.
  19 of the 32 use their stock or Blitzkrieg package icon, which is so already (for example
  `upgrades/package_panzerschrek`). The other 13 are exported from a master (config `weapons[].master`,
  `icons.shop_note`): the [Drop icons' masters](squad-weapons.md#4-icons-and-strings), or a render of the
  mod's own weapon model with its own texture, as the stock icons were made
  (`scripts/render-weapon-master.py`, config `icon_renders`): the M1919, the heavy MG42, the StG 44 with its
  sight, the scoped Lee-Enfield and the G43 without a sight, whose package icons showed another weapon's
  picture, only a sight, a scout, and a G43 with a sight. The export's `--check` refuses a button without
  the badge and a pair that looks alike. Name: the
  weapon. Help: "Makes one <weapon>. It is placed on the ground in front of the building, where any
  infantry squad with room can pick it up."
- **Page buttons** say where they lead (owner's request, 2026-12-02: the first version's lit and
  plain weapon icons did not read as "into a submenu" and "back"). While a page is closed
  (`ui_alternate_icon`), its button shows a stock icon of the page's kind (config `page_icons`): the
  anti-tank packages (`icon_package_anti_tank` for the Allies, `package_panzerschrek` for the Axis),
  the submachine gun packages for the rifles page (`icon_package_anti_infantry`, `package_mp44_smg`),
  the Bren and MG42 packages for the machine guns (`icon_upgrade_cmnw_bren`, `package_mg42`; the US
  BAR package, three long guns stacked, could not be told from the Thompsons beside it), and for the
  heavy weapons the squad icons of the 57 mm and the Pak 38 anti-tank guns; each with a right arrow
  over its upgrade badge (on the guns, over their corner): the stock back button's plaque
  (`commands/icon_command_back`) mirrored, 28 pixels, with a soft shadow, made by
  `scripts/export-weapon-icons.py` (`config icons.enter_badge`). The badge is covered, not erased:
  it lies on the weapon, and erasing it left holes. While a page is open (`icon_name`), its button
  is the stock back button itself, the left arrow the build menus use to go back. The weapon
  buttons around it show which page is open. Names: "Anti-tank Weapons", "Rifles and Submachine
  Guns", "Machine Guns" and "Heavy Weapons". Help: "Shows the anti-tank weapons (the rifles,
  submachine guns, flamethrowers and grenade launchers; the machine guns; the crewed heavy weapons:
  machine guns, mortars and guns) this building makes. Press again to return."
- Strings go in a new Hedgefire range in `scripts/lib/localization.js`.
- **Squad-panel icons.** A squad holding an item shows the item's `ui_info.icon_name` above its
  decorator and in its panel; a texture the game cannot find shows the engine's BAD UI square
  (`art/ui/missingui` in `Engine.sga`). The Boys rifle's item names `weapons/weapon_boysAT`, which only
  the Tales of Valor campaign archive (`DLC1Data.sga`) holds and the skirmish module does not mount
  (owner's report, 2026-12-02): `scripts/export-weapon-icons.py` copies it into the mod as it is
  (`config dlc_textures`). It also checks every sold item's icon against what the module mounts
  (`config mounted_archives`) and the mod. The heavy machine guns' icons:
  [held-weapon-models.md](held-weapon-models.md#design).
- **Held weapons.** Every sold weapon shows in the hands of every soldier who holds it:
  [held-weapon-models.md](held-weapon-models.md).

## 6. Files

- `config/weapon-production.json`: the shops, page cells, the two lists, prices, times, icons, models
  and the ring.
- `scripts/lib/weapon-production.js`: the layer that adds the page buttons and Back to a shop building
  and the page gates to its own squads, upgrades and abilities (and moves the British truck's command
  trucks out of its build menu). Every build that writes one of those files
  applies it:
  - `build-veterancy.js`: the Kampfkraft Centre and its upgrades.
  - `build-base-reinforcement.js`: the British trucks and Replacement Depot.
  - The builds that write the British trucks' and the Logistik Kompanie's squads (the veterancy and
    squad weapons layers).
  - The feature's own build, for the rest.
- `scripts/build-weapon-production.js`: the stand-ins, the new ground versions, the page buttons, Back and marks,
  the Supply Yard and the Logistik Kompanie, the strings and the SCAR module (template
  `scripts/templates/weapon-production.scar`).
- `config/ground-weapon-models.json`, `scripts/build-ground-weapon-models.py`: the models the weapons lie on
  the ground with (section 4); it reads the held models, so it runs after `build-held-weapon-models.py`.
- `scripts/render-weapon-master.py`: masters of weapon icons, rendered from the mod's weapon models.
- `scripts/export-weapon-icons.py`: the page buttons, the weapon icons from their masters, the check that the
  weapon buttons are one family,
  the Boys rifle's squad-panel icon copied from the campaign archive, the heavy machine guns' drawn
  squad-panel icons, and the check that every sold item's icon can be shown.
- The stand-ins stay out of the other squad layers. The veterancy scope leaves out their
  `hedgefire_weapons` folder, and they pick nothing up, so the squad weapons layer skips them.
- The US Motor Pool, where weapon production puts its crewed teams, also holds Blitzkrieg's vehicles and
  their submenu: this build applies their building layer to it beside its own, and the teams' cells
  carry the main page's mark (`team_buildings[].page_mark`;
  [blitzkrieg-vehicles.md](blitzkrieg-vehicles.md#the-buildings-us)); so do the British Field Support
  truck and the Wehrmacht Krieg Barracks since 2026-12-10 (the Krieg Barracks' four teams on its main page at
  cells 5 to 8, Blitzkrieg's vehicles those cells would have taken moved to its submenu:
  [blitzkrieg-vehicles.md](blitzkrieg-vehicles.md#as-built-wehrmacht-2026-12-10)).
- The British HQ truck, a shop, holds Blitzkrieg's vehicles and their submenu too (2026-12-10), and the shop's
  pages and the submenu never show together: the page buttons carry the submenu's mark absent
  (`shops[].page_mark`, reason usage_and_display), as the truck's own buttons carry the open mark absent, and
  the vehicles' toggle carries the open mark absent (the vehicles build). A page button file two shops share
  (the machine guns' at cell 10, the US Supply Yard's too) carries the gate for both, harmless where the mark
  never comes. The vehicles' layout counts the page buttons on the main page only and Back on neither, and
  leaves the stand-ins to the pages ([blitzkrieg-vehicles.md](blitzkrieg-vehicles.md#as-built-british-2026-12-10);
  checked in `blitzkrieg_vehicles`: the toggle refused on a page, a page button refused on the submenu).
- The Panzer Elite Logistik Kompanie, a shop, holds Blitzkrieg's vehicles and their submenu too (2026-12-10), the
  British HQ truck's way, and more: its own buttons (the anti-tank grenade and squad size upgrades, the defensive
  bombardment) show on its main page only, the submenu's mark absent as on the page buttons, and its three own
  squads stand on the submenu, displaced by Blitzkrieg's main page (config/blitzkrieg-vehicles.json
  `main_page_own_buttons`; [blitzkrieg-vehicles.md](blitzkrieg-vehicles.md#as-built-panzer-elite-2026-12-10)). This
  build counts an own squad the vehicles place on their submenu in no cell of the main mode, so its page buttons
  keep 5, 7 and 8. Blitzkrieg's half-tracks on its main page carry this layer's open mark, absent, as its own
  buttons do, so a page hides them (the vehicles' layer puts it). The Panzer Artillerie Kommand's and the Panzerjäger Kommand's teams carry the main page's mark
  (`team_buildings[].page_mark`), since both got a submenu of their own for Blitzkrieg's vehicles.

## Unlocks and the AI (designed 2026-12-03)

### Wanted (owner, 2026-12-03)

- "Make sure the game's AI can use these new capabilities too, not only the players."
- "The weapons must not be active for purchase from the start. For each army, the buttons become
  active through an achievement, the upgrade of something, so that they are not easily reached." The
  owner's examples: the US unlock the light weapons with Level 1 Production in the same building and
  the next ones with Level 2; the Wehrmacht the light weapons with the second building and the
  anti-tank weapons with the third; the British and the Panzer Elite at the designer's judgment.
- Settled with the owner the same day, each the designer's recommendation, chosen from the options
  shown:
  - The Wehrmacht's second and third buildings are the **Krieg Barracks** and the **Sturm Armory**.
    The Wehrmacht Quarters, the first building after the Reich Headquarters, would open the light
    weapons with the shop itself, which needs it.
  - The **light weapons are the whole infantry page**; the second step opens the **anti-tank page**.
  - **British**: the Field Support Truck and the Armor Command Truck. **Panzer Elite**: either of its
    Kommands, and the Kampfgruppe Kompanie Upgrade.
  - **The AI buys like an ordinary player**: behind the same locks, at the same price and time;
    it keeps munitions for its own upgrades, prefers anti-tank weapons once it has seen enemy
    vehicles, and the weapon reaches one of its squads with room; harder AIs buy more.
  - **The AI buys through the shop's own queue**, by an extension of the AI scripts as Blitzkrieg
    ships its own, rather than through a SCAR rule that would pay and make weapons for it.
- Settled after the builder check (2026-12-03), again the designer's recommendations:
  - **The anti-tank page needs both steps.** In three armies the second step can come without the
    first: the Panzer Elite's Kampfgruppe Kompanie Upgrade (160 MP, 35 fuel, 40 s, no prerequisite)
    is cheaper and sooner than any Kommand, a British Captain does not need a Lieutenant, and the
    Sturm Armory needs the Assault Phase, not the Krieg Barracks. So light weapons always come first.
  - **Mild steering of the AI.** The stock Wehrmacht AI builds its Kampfkraft Centre only on a dice
    roll made once a game (60 %, 40 % in one build order), so in about half its games it would never
    buy a weapon. At Standard difficulty and above it builds the shop without the roll, on the stock
    conditions that remain. Easy is unchanged: the stock Axis building rules skip Easy entirely
    (`rules_tech_purchase.ai`, "no rules for easy"), so it has no roll (found while planning). The
    other armies reach their shops and steps in ordinary play, and their tech is left as it is.

### Approaches considered

- **Locks.** One way: each weapon carries its page's unlock as a requirement, as the stock unit
  buttons carry theirs (the Motor Pool needs the Supply Yard; Level 2 Production needs Level 1; the
  Panzer Elite Kommands need either company). No script.
- **The AI.** Chosen by the owner: the AI scripts ask the shop for a weapon as a player's click does,
  so the engine applies the queue, the price, the time and the locks, and the AI's own budget pays.
  Declined: a SCAR rule that charges the AI, waits and makes the weapon. The shop's queue would stay
  empty, the locks and prices would live in two places, and the AI's budget would not know the money
  was spent.

### 7. Locks

Each army has two steps (config `shops[].unlocks`: `first` and `second`). The first opens the
infantry weapons, since 2026-12-06 the rifles and machine gun pages; the second opens the anti-tank
weapons, with the first (config `pages[].steps`), and since 2026-12-07 Blitzkrieg's crewed teams in the
army's production buildings, which need both steps as the heavy weapons page did (owner, 2026-12-07;
[blitzkrieg-weapons.md](blitzkrieg-weapons.md#built-the-teams-in-their-buildings-2026-12-07)).

| Army (shop) | The first step | The second step |
| --- | --- | --- |
| US (Supply Yard) | Level 1 Production, the shop's own upgrade (150 MP, 50 fuel, 60 s): `required_player_upgrade` `allies_resource_upgrade` | Level 2 Production (200 MP, 140 fuel, 90 s): `required_player_upgrade` `allies_resource_upgrade_advanced` |
| British (HQ trucks) | a Field Support Truck, which needs a Lieutenant: `required_entity` `ebps/races/allies_commonwealth/vehicles/soldiers_hq` | an Armor Command Truck, which needs a Captain: `required_entity` `…/vehicles/armoured_hq` |
| Wehrmacht (Kampfkraft Centre) | the Krieg Barracks, after Escalate to Skirmish Phase: `required_structure` `ebps/races/axis/buildings/platoon_support_building` | the Sturm Armory, after Escalate to Assault Phase: `required_structure` `…/company_support_building` |
| Panzer Elite (Logistik Kompanie) | the Panzer-Jäger Kommand or the Panzer-Support Kommand: `required_binary_expr` `or` over `required_entity` on each | the Kampfgruppe Kompanie Upgrade, a player upgrade that in the stock game unlocks the Panzergrenadiers' Panzerschreck: `required_player_upgrade` `struktur_armaments_upgrade` |

- **The anti-tank page needs both steps**, the infantry page's and its own (owner, 2026-12-03), so the
  light weapons always come first, and so did the heavy weapons page (owner, 2026-12-05), as the teams
  in their buildings do now. The US's
  Level 2 needs Level 1 already.
- Each stand-in's squad requirements get its page's unlock with reason `usage`: its button shows on
  the page greyed out, with the requirement in its help, as a stock unit's button does, and cannot be
  queued. The pages themselves always open, so a player sees what each step will bring.
- A structure or truck unlock holds while one stands, as stock requirements do; an upgrade, once
  done, for good. With the first step's building gone, both pages lock until it stands again. A
  weapon already queued then waits in the queue, neither made nor refunded, and is made the moment
  the step stands again; what is queued behind it is still made (measured, [Verified
  (2026-12-03)](#verified-2026-12-03); call 28).
- The help shows the engine's own text for each step, in red under the price: "Requires: Level 1
  Production", "Requires: Field Support Truck", "Requires: Krieg Barracks", "Requires: Panzer-Jager
  Kommand OR Panzer-Support Kommand", and the second steps alike (measured), so the requirements carry
  no text of their own (call 27).
- Values in `config/weapon-production.json` (`unlocks`, per shop and step; `steps`, per page); the
  build writes them and asserts each stand-in's requirement against them.

### 8. The AI

**Buying.** Hedgefire ships copies of the stock AI scripts it changes, as Blitzkrieg ships its own
(`ai/*.ai` in `BKData.sga`): its copy of `ai/default.ai` imports a weapon purchase strategy of its own
(`ai/hedgefire_weapon_purchase.ai`) and registers it as a munitions budget beside the stock add-on
budget (`ai_budget:add`, and the munitions budget type's list). Each purchase round:

1. **Candidates**: the squads of the AI's production list (`PITEM_Spawn`) that are its army's
   stand-ins and that the engine lets it make (`AIProduction_CanProduce` with the production list's
   id, the check the stock unit purchase makes and the one that made the first build's stand-ins:
   the shop stands, the page is unlocked).
2. **Wait** while a weapon of this AI is requested, queued or being made (`UtilPBG_CountTotal`), until
   its level's interval has passed since its last request, and while none of its receiving squads has
   a soldier without an item (one per man, [squad-weapons.md](squad-weapons.md)).
3. **Choose**: an anti-tank weapon once an enemy has vehicles (its own army analysis, which counts
   every enemy squad, seen or not) and its anti-tank page is open, and then an anti-tank weapon
   first: it waits until it can pay one, and after 3 minutes of waiting takes one infantry weapon
   instead, the wait starting again after any purchase (owner, 2026-12-04; `config ai.anti_tank_wait`);
   else an infantry weapon. Since the pages by kind (2026-12-06) each weapon has a kind from its page
   (config `pages[].ai_kind`): anti-tank or infantry (the rifles and machine gun pages, chosen together
   as the infantry page was); the crewed teams are kind heavy, which this budget does not buy. Within the kind, by a
   preference per weapon (config); never one that none of its squads can take.
4. **Pay**: the price within the strategy's budget and above a munitions reserve kept for the AI's
   own upgrades; then `Request_Production` with `PITEM_Spawn`, which queues the stand-in at the shop
   as a click does.

**The crewed teams** (2026-12-06, on the heavy weapons page; since 2026-12-07 in the army's production
buildings, where the engine makes a team the module asks for: [blitzkrieg-weapons.md](blitzkrieg-weapons.md)):
they are made by a second budget of the same module, on manpower (`BUDGET_HedgefireHeavy`, a regular
budget beside the stock ones; `config ai.heavy`): never while one of its teams lives, is queued or
is requested, and only once its level's interval has passed since its last request; an anti-tank gun
while an enemy has vehicles and one can be made, else the team of highest preference, less 10 for each
of the same already bought; only one whose manpower leaves the level's reserve and whose fuel the
budget holds. While it can pay none, it saves for the cheapest, as the stock unit purchase saves for a
unit: it hands the stock budget system that team's price and the reserve, which the budgets after it in
the round may not spend (`ai/util/budget.ai`). Without saving, the Panzer Elite AI, wanting an
anti-tank gun of 345 or 585 manpower once the tester's tank stood, asked for none in twenty minutes
(run `20261206T162449Z`).
Hedgefire's copy of `ai/strategy_unit_purchase.ai` gives the page's teams no demand (`is_heavy`), so
the stock unit purchase never makes them.

The budget's weight, the reserve and the interval follow the AI's difficulty (easy rarely, hardest
most), in `config/weapon-production.json` (`ai`). The stock budget system serves its budgets in the
order of what each holds of its weighted share of the income, and the stock state analysis raises the
unit budget's weight from 42 to 1000 while the base is under attack (`ai/state_analysis.ai`), so that
it alone is served first. The heavy weapons budget does the same while it saves for a team: its weight
is `ai.heavy.saving_weight` (500, below that 1000) from the round in which it can pay none until it asks
for the team, and its level's (4 to 10) otherwise. Without it an AI that wanted an anti-tank gun took
six minutes or more to ask for one, or none in eleven (runs `20261206T171459Z`, `171127Z`), and with
the level weights raised to 10 to 25 a Panzer Elite AI whose infantry purchases took its manpower as it
came (never above 263 in thirteen minutes) asked for no team at all (run `184005Z`). The module is
`scripts/templates/weapon-purchase.ai`, written with Hedgefire's copy of `ai/default.ai` (stock text
plus the edits of `config/ai-scripts.json`) by `scripts/build-weapon-production.js`. The stand-ins keep AI class rating 0, so the stock unit
purchase still never makes them.

**Steering** (owner, 2026-12-03): Hedgefire's copy of `ai/rules_tech_purchase.ai` lets the Wehrmacht
AI build its Kampfkraft Centre without the once-a-game dice roll (`axis_quarter_master_chance`) at
Standard difficulty and above; the rule's other stock conditions stay (two production buildings, 19
fuel a minute), and Easy, whose stock rules skip the Kampfkraft rule altogether, is unchanged. Nothing
else in the AIs' tech changes.

**Delivery.** The SCAR rule (`hedgefire_weapon_production.scar`) gives a weapon made for an AI
player to one of its squads instead of the ground: the infantry squad of that player with room that
suits the weapon best (line infantry before engineers and other specialists, then the one nearest
the shop), with `Squad_GiveSlotItem`; its ground version is never laid. With no such squad it lies by
the shop as a human player's weapon does. Why hand it over: the AI moves its squads by its own
tactics and they seldom come back to base; a scripted walk to the shop would fight its orders. Every
choice is made from game state alone, the same on every machine of a LAN game.

That was not so until 2026-12-31. The rule asked `AI_IsEnabled`, which looks for the computer itself, and a computer lives
on one machine alone; a match shares its computers out among the machines. So that machine handed the weapon over and every other
laid it on the ground. In 1.1.0 a network match with computers therefore falls out of step ("Sync-error detected") when a
computer gets its first weapon that one of its squads can take. The first evening with three people and three computers showed it: the
recording has one computer's orders coming from each of the three machines; the host's ordered the match's first weapon, a BAR (20 s, 160
frames), at frame 3781, and at frame 3945 the host's state alone differed. The rule now asks `AI_IsAIPlayer`, which reads the player's own field
(0x10329870, +0x858) and says the same everywhere, also after a computer took over from a person. No earlier network test had a computer
in an ordinary match; `--lan plain --weapon-delivery` has one now, and `tests/headless/weapon_delivery.lua` plays both machines.

**Measured first** (the plan's first task), since the design leans on them:

- Whether a page's display gate (the page marks of section 1) stops the AI's request for a stand-in
  while the page is closed; the AI does not open pages. If it does, the AI opens the page through its
  toggle before asking, as a player would. Answered: it does not
  ([Measured (2026-12-03)](#measured-2026-12-03)), so the AI asks without opening a page.
- The help text the engine gives each kind of requirement. Answered: it names every step
  ([section 7](#7-locks)).
- What becomes of a stand-in in a queue when its lock returns (a stock unit queued behind a
  structure that falls is the comparison). Answered: it waits in the queue until the step stands
  again, then it is made ([Verified (2026-12-03)](#verified-2026-12-03)).

### Verification of the extension

What ran is in [Verified (2026-12-03)](#verified-2026-12-03):

- The build: every stand-in carries exactly its page's unlock (`--check`). Done; a mutation that
  dropped the second step was caught on exactly the ten anti-tank stand-ins.
- `weapon_production_locks` (new), all four armies, through posted clicks: before the unlock a page's
  weapon cannot be queued (no price taken) and shows greyed; after it (the case completes the upgrade
  or puts down the building or truck) it is queued and made; a structure's unlock goes when the
  building is destroyed. Captures of a locked and an open page are read. Done; it also measured what
  becomes of a queued weapon when the first step falls (the open defect).
- `ai_weapon_production`, now the other way round: each army's AI against a passive tester (a
  person's side cannot be handed to the AI: [Measured (2026-12-03)](#measured-2026-12-03)), four runs,
  the AI with resources and a tester's tank in sight from minute 5: it makes weapons at its shop only
  after its unlock, one at a time, anti-tank ones once it has seen the tank, and its squads hold them.
  Done. How often an AI buys with only its own munitions: `probe_ai_weapon_economy`. A longer game at
  Standard without help: the Wehrmacht AI builds its Kampfkraft Centre itself (`ai_kampfkraft_centre`,
  with the stock roll set to its worst). Done.
- The existing weapon production cases and the manual scene grant the unlocks they need. Done
  (`weapon_production_ui` run; the owner played the Wehrmacht scene on 2026-12-04).
- Regressions of veterancy, base reinforcement and squad weapons; the start-up check (`--boots 20`).

### Calls made here (the owner may change them)

19. **Locked weapons show greyed out with their requirement**, rather than hidden, and the pages
    always open. If wrong: reason `usage_and_display` hides them.
20. **A building's or truck's unlock lasts while one stands**, as stock requirements do; the
    anti-tank page, needing both steps, locks with the first step's building too. If wrong: a marker
    upgrade set once the building first stands.
21. **The AI's weapons go straight to a squad.** If wrong: they lie by its shop, for its own pick-up
    tactic to find.
22. **The AI's reserve, budget weights and weapon preferences** (config `ai`).

Settled while planning (2026-12-03, `plans/2026-12-03-weapon-unlocks-and-ai.md`):

23. **Receivers.** An AI's weapon goes to line infantry first (US Riflemen, Airborne, Rangers;
    Volksgrenadiers, Grenadiers, Stormtroopers, Knight's Cross Holders; Infantry Sections, Canadian
    Infantry, Commandos, PIAT Commandos; Panzer Grenadiers, Fallschirmjäger, both Heavy Infantry
    squads, the Panzer Elite's Volksgrenadiers and Luftwaffe Squad), then to engineers (US Engineers,
    Pioneers, Sappers), the nearest to the shop first; never to officers, snipers or team weapons
    (`config ai.receivers`). If wrong: the lists.
24. **Levels.** Per difficulty, the budget weight, the munitions kept for the AI's own upgrades and
    the seconds between two requests: Easy 2, 75, 240; Standard 4, 50, 150; Hard 5, 35, 90; Hardest
    6, 25, 60 (`config ai.levels`; the reserves halved by the owner on 2026-12-04, see call 29).
    Preferences per weapon in `config ai.preference`, less 10 for each of the kind already bought, so
    an AI varies its weapons.
25. **Mission designers keep control.** The weapon budget stops when a mission switches off the AI's
    unit building (`COMPONENT_BuildUnits`), as the stock unit purchase does. A campaign AI that owns a
    shop and its unlock may buy weapons. If wrong: a campaign switch.
26. **The stock AI is protected.** An error in the weapon module stops its budget only; the stock AI
    plays on. The module writes no log (the AI has none a run collects).
27. **Requirement text.** The unlock requirements carry no text of their own (`ui_name` 0), as nearly
    all stock requirements of these kinds; the engine names the building or upgrade. If the hover in
    `weapon_production_locks` shows no readable text, Hedgefire strings are added.

Measured against these calls (2026-12-03): 19, 20, 21 and 27 hold as written ([Verified
(2026-12-03)](#verified-2026-12-03)); 25 and 26 were not exercised (no campaign run, no error met).
Added while building:

28. **A queued weapon waits when its first step falls** (measured; the engine's rule for a queued
    item whose requirement goes): it stays in the queue, neither made nor refunded, and is made the
    moment the step stands again; what is queued behind it is still made, so the British truck's own
    units are not held back (`weapon_production_queue_wait`). The owner's decision (2026-12-04): a
    cancel rule only if the queue were held back; it is not, so the engine's rule stays. A player
    may cancel the waiting weapon as any queued item.
29. **How often the AI buys** (calls 22 and 24, measured with only its own munitions at Hard,
    `probe_ai_weapon_economy`, twenty minutes): with the first reserves the US AI made 7 weapons, the
    Wehrmacht AI 1 and 2 in two games, its munitions going to its own purchases first. The owner
    halved the reserves (2026-12-04); with them, and the AI waiting for an anti-tank weapon while the
    enemy has vehicles, the British AI made 6, the Panzer Elite 5, the US 4 and the Wehrmacht 0 in one
    game (holding 186 to 271 munitions from minute 10) and a Panzerschreck by minute 12 in another
    (`probe_ai_purchase_state`, which found every link of the purchase working). The Wehrmacht's
    only anti-tank weapon costs 75 munitions; the Allies have cheaper ones. The owner chose an
    infantry weapon after a wait (call 30).
30. **An infantry weapon after 3 minutes** (owner, 2026-12-04): an AI that wants an anti-tank weapon
    and cannot pay one for 180 s takes one infantry weapon, then waits again
    (`config ai.anti_tank_wait`). Measured: the Wehrmacht AI with its own munitions then made 4 and 5
    weapons in 20 minutes, Panzerschrecks among them.

## Measured (2026-12-02)

`probe_weapon_production` and `probe_build_squad_call` of the [runtime harness](runtime-testing.md),
before the build was relied on; the screenshots were read.

| Fact | Run |
| --- | --- |
| **No script call makes a building produce.** `Command_EntityExt` with `CMD_BuildSquad` or `CMD_InstantBuildSquad` is accepted with `BP_GetID` or the blueprint's index, queued or not, and queues nothing, also for Riflemen at a stock Barracks; a blueprint itself is refused. The stock scripts only read production queues. So the cases place stand-ins with `Util_CreateSquads`, and the production itself (the queue, its time and price, cancelling, the rally point) is checked by hand | `20261202T104307Z`, `20261202T104600Z`, `20261202T104827Z`, `20261202T105158Z`, `20261202T105454Z` |
| **Pages.** Each page shows its weapons in cells 1 to N and hides the building's own buttons; the open page's button lights up. A display-only gate hid squads and upgrades but not the other page's button (an ability); with `usage_and_display` it hides | `20261202T104827Z`, `20261202T110024Z` |
| **The US Supply Yard has no ability extension.** The layer gives it the stock one, as Blitzkrieg gave its US Motor Pool one for its submenu toggle; its two page buttons show at 10 and 11 | `20261202T110024Z` |
| **The British truck always shows its build menu at 5.** A weapon asking for 5 did not show, so the truck's infantry page uses 1 to 4 and 6 to 9 (`skip_cells`) | `20261202T111947Z` |
| **The British truck is a vehicle squad's entity**, which `World_GetEntitiesNearPoint` does not return; the rule and the cases search the player's squads too | `20261202T111616Z` |
| **Stand-ins.** Invisible (captures), one man, the population unchanged (US 3 to 3, Wehrmacht 2 to 2, British 11 to 11) | all four armies |
| **Removal.** `Squad_Destroy` fires `GE_SquadKilled` once (a squad event; as a player event it is refused); `Squad_DeSpawn` fires none, and `Squad_Destroy` after it still fires one. No stock skirmish or multiplayer script listens to the event, so `Squad_Destroy` stays | `20261202T110024Z`, `20261202T110436Z` |
| **The ring.** A stand-in placed at the building's centre gave a weapon 7.3 m from it (US Supply Yard, radius 4.3); five at once lay apart, the closest pair 1.6 m (British 2.0 m) | all four armies |
| **Ground versions.** Every weapon of all four lists was picked up and held as its slot item. No soldier's weapon model shows on the ground (Thompson, MP40, G43, Boys, the flamethrowers, the Lee-Enfield, the common weapon models): only the pick-up ring appeared, one weapon at a time in the frame; the stock props do show. The stock Boys ground version showed a "Missing RGM" cube | `20261202T110436Z` to `20261202T111413Z`, `20261202T113739Z` |

## Measured (2026-12-03)

`probe_ai_state` of the [runtime harness](runtime-testing.md), before the unlocks were built: each
question is a condition run in an AI player's script state with `AI_DoString`; when it holds, the AI
asks its shop for a stand-in, one weapon per question, and the case records which weapons the shop
makes (the AI writes nothing to any log a run collects). Runs `20261203T172050Z` and `172352Z`, the
Wehrmacht AI opponent with its Kampfkraft Centre, every page closed.

| Fact | Run |
| --- | --- |
| `AI_DoString(player, code)` runs Lua in an AI player's script state; a stand-in the AI asks for with `Request_Production(..., PITEM_Spawn, ...)` while its page is closed is made: a page's `display` gate does not stop the AI (as the 17 stand-ins of run `20261202T123916Z` showed) | both |
| The AI's state has `Squad_GetSlotItemCount`, `Squad_Count`, `Squad_GetBlueprint`, `Player_GetSquads`, `SGroup_ForEach` and `BP_GetID`, and the stock libraries the purchase uses are global (`ArmyEval_TotalEnemyRatings`, `UtilPBG_CountTotal`, `SquadStats_GetCost`, `ResourceAmount_Has`, `AIProduction_GetProductionItemIDAt`, the `k_*_classID` values, `DEFAULT_HERO_ID`, `COMPONENT_BuildUnits`) | both |
| `AIProduction_CanProduce` asked with id 0 is true for a stand-in whose page is closed | both |
| A false condition makes nothing; the AI's state has no `Scar_DoString` that reaches SCAR (no line came back), so the AI has no log channel | both |
| `AD_Easy` 0, `AD_Standard` 1, `AD_Hard` 2, `AD_Hardest` 3; the runtime launcher's AI plays at 2 (Hard) | both |
| `AI_SetDifficulty(opponent, AD_Standard)` changes `AI_GetDifficulty` to 1, and 3 s later the AI's own `s_diffLevel` is `AD_Standard` | `20261203T172352Z` |
| **A person's side cannot be handed to the AI.** `AI_IsAIPlayer` and `AI_IsEnabled` are true for the AI opponent and false for the tester; `AI_Enable(tester, true)` raises nothing but changes nothing, at the start or late in the game, and `AI_GetDifficulty(tester)` raises "CpuPlayer 1000 not enabled": the tester's side has no AI state (questions to it made nothing). So the earlier "AI against AI" runs had only the opponent's AI playing | both |

## Measured (2026-12-06)

For the four pages, with `weapon_production_pages` and the stock interface files; the captures were
read.

| Fact | Run |
| --- | --- |
| **A building's ability shows only in command cells 5 to 11.** The stock taskbar screens (`art/ui/screens/taskbar.screen` and `taskbar_widescreen.screen` in `WW2Art.sga`) define the entity ability buttons `command_ability_button_05` to `_12` only, while squads and upgrades take `command_button_01` to `_12` (`game/taskbar.lua`). The Panzer Elite's anti-tank page button at cell 4 never showed, neither in the main mode nor as its page's back arrow, with no other button asking for 4; at 5 it shows. No stock building has an ability below cell 5 | `20261206T062808Z`, `20261206T063331Z`, `20261206T063719Z` |
| **A weapon of a closed page holds nothing against a page button, and a hidden page button leaves its cell to a weapon.** The Panzer Elite's Flammenwerfer stand-in at cell 5, the anti-tank page button's cell: in the main mode the button showed there; on the rifles page the Flammenwerfer showed there | `20261206T063719Z` |
| A posted mouse move over a weapon button showed no tooltip in three tries over about 15 s (US, the rifles page); the requirement texts were read on 2026-12-03, and the steps' requirements are unchanged | `20261206T064024Z` |

## Measured (2026-12-07)

For the owner's requests of 2026-12-07 (Back, the rally point, the reset on deselection, the British
build menu), with `probe_shop_menu` (a probe build: a Hedgefire `Data/game/taskbar.lua` and the US
bazooka stand-in made a build-menu item) and `weapon_production_pages`; the captures were read.

| Fact | Run |
| --- | --- |
| **A mod's own `Data/game/taskbar.lua` loads in place of the stock one**: the rally point's icon changed in the probe build. Blitzkrieg ships one too (`BKData.sga`, `BKDataPatch.sga`), the stock file with the squads' build menu at 6 instead of 5 | `20261207T181741Z` |
| **The interface's menu buttons do not show on a building.** `production_menu_button` (the stock British truck's build menu, opening `production_menu_modal`), `squad_production_menu_button` and `hero_menu_button`, given cells 7, 6 and 5 in the building commands, showed nothing on the US Supply Yard, whose production list held an item flagged `use_production_build_menu`, and a press on cell 7 did nothing. So a page cannot be a menu of the interface, which the game would leave on deselection, and whose back button sits at 9 | `20261207T181415Z`, `181741Z` |
| **An item flagged `use_production_build_menu` leaves a building's command card**: the bazooka's cell 1 stayed empty on the anti-tank page | `20261207T181415Z` |
| **The taskbar's conditions are the engine's**: the bind names of `WW2Mod.dll` hold two checks for `if_switch`, `in_hold` and `is_converted_building`, and no upgrade test; the rally point (`modal_rally`, cell 12) is drawn for every building that makes units | the module's strings, read 2026-12-07 |
| **Back and a main-mode ability share cell 9**, each showing while the other is hidden: the US and Wehrmacht rifles page button and the British set-up in the main mode, Back on every page; a posted click on Back returned the US Supply Yard to its main mode | `weapon_production_pages` `20261207T182911Z` (US), `183027Z` (British), `183148Z` (Wehrmacht), `183301Z` (Panzer Elite); `weapon_production_ui` `20261207T183438Z` (US, two weapons made through the buttons, each page closed by a click on Back) |

## Measured (2026-12-11): the Panzer Elite AI's weapons on the ground

`ai_weapon_production` with the Panzer Elite AI failed two runs of three on 2026-12-10 (`20261210T142447Z`,
`150957Z`), and once on 2026-12-06: every weapon made for that AI lay by the shop, from game minute 4 each of
its receiving squads holding an item per man. `probe_pe_receivers` (run `20261211T020708Z`): a fresh Panzer
Grenadier squad of the AI (3 men, no item) takes three of the shop's Panzerschrecks through the rule's
hand-over and refuses a fourth; the MP44 package, a stock squad upgrade the AI buys, gives the same squad three
MP44s, after which it takes none; one anti-tank package gives one item, and two of the shop's then fit. So the
AI's own packages fill its Panzer Grenadiers between the module's request, which sees a squad with room, and
the weapon's delivery 15 to 25 s later; the Panzer Elite have no second receiver (no engineers) and the AI
picks nothing up. Left unexplained: in `142447Z` a squad of three men and no item stood when a Panzerschreck
was laid. The owner left it as it is (2026-12-11), declining a refund of the munitions to an AI whose
receivers have no room: the Panzer Elite AI may spend munitions on weapons that lie by its shop, and
`ai_weapon_production` with the Panzer Elite AI may fail its hand-over and infantry weapon checks for it.

## Verification

- Determinism (Task 15, 2026-12-06): `scripts/templates/weapon-production.scar` read against the [multiplayer rule](blitzkrieg-architecture.md#rules-for-future-features):
  players by index, squads in the engine's order, tables keyed by game IDs, no random numbers;
  nothing departs.
- Regression set (Task 15, 2026-12-07): this feature's cases passed with every other case on the
  final deployment; the runs are listed once, in [roadmap.md](roadmap.md#verified-together).
- `weapon_production_pages`, all four armies: each page button sets its own mark and the open mark
  and clears both, one page at a time; captures of the main mode and every page are read (the own
  buttons hidden, the weapons in their cells, the closed pages' buttons with the right arrow, the
  open page's button the back arrow and the others gone). British: a page opens and closes while the
  truck is packed.
- `weapon_production_delivery`, all four armies, every weapon: a stand-in placed where the building
  puts out what it makes is gone at once and its ground version lies by the building; five at once
  lie apart; a line squad picks weapons up to one per man; an enemy squad picks one up.
- The build asserts each weapon's price and time against the rules and writes them into its
  stand-in. `weapon_production_ui`, all four armies, at real time with the buttons pressed by posted
  clicks: each weapon queued takes its price at once, a cancel gives it back, each weapon is made
  after its time at the head of the queue, and every weapon lies by the building with a rally point
  set far away.
- Two skirmishes of twelve game minutes against the Wehrmacht and the Panzer Elite AI, every player
  with its shop and munitions (`ai_weapon_production`): no AI makes a stand-in. (The tester's side,
  meant to be handed to the AI too, stayed idle: [Measured (2026-12-03)](#measured-2026-12-03).)
- The start-up check (`--boots 20`, since building files change). The regression cases of veterancy,
  base reinforcement and squad weapons.
- A manual scene for the owner, `tests/runtime/play/weapon_production.scar`.
- Campaign and LAN: by hand.

## Verified (2026-12-02)

Skirmish on `2p_argentan_crossroads`, the opponent's AI off unless stated, at speed 8
([runtime-testing.md](runtime-testing.md#speed)); run ids are folders under `local/runs/`. All
runs below are of the final build: stand-ins with AI rating 0 and no weapon, the arrow page buttons.

- **Pages** (`weapon_production_pages`, no failure): US `20261202T131957Z` (6 checks), British
  `20261202T132152Z` (8, the packed truck's page opening and closing too), Wehrmacht
  `20261202T132253Z` (6), Panzer Elite `20261202T132353Z` (6). The captures were read: in the main
  mode both page buttons show the page's weapon with the right arrow; on a page its weapons stand in
  their cells (the British infantry page skipping 5), the building's own buttons are hidden, its own
  button is the back arrow in the same cell, and the other page's button is gone.
- **Delivery** (`weapon_production_delivery`, no failure): US `20261202T132458Z` (29 checks), British
  `20261202T132602Z` (29), Wehrmacht `20261202T132705Z` (21), Panzer Elite `20261202T132809Z` (21).
  Every weapon's stand-in went and its ground version lay by the building; five at once lay 1.4 to
  1.7 m apart; the line squad held one per man; an enemy squad, not under the tester's fire, picked
  a weapon up at once ("Bren Light Machine Gun Obtained" in the US capture). The first version of
  that last check failed in all four armies (runs `20261202T122858Z` to `123650Z`, 0 items): it took
  the first neutral entity near the building as the target, and 20 to 42 lie there, trees and fences
  among them. The case now targets a weapon.
- **Probes** (`probe_weapon_production`, no failure): US `20261202T132911Z` (22 checks), Wehrmacht
  `20261202T133056Z` (18). Their captures of each ground version alone were read: all twenty show
  their model (section 4), none blank and no "Missing RGM" cube.
- **AI** (`ai_weapon_production`, twelve game minutes, the opponent's AI playing; the tester's side,
  meant to be handed to the AI too, stayed idle, as measured on 2026-12-03; every player with its shop
  and 1500 munitions, no failure): US against Wehrmacht `20261202T133834Z`, British
  against Panzer Elite `20261202T134102Z` (again `20261202T143156Z`, with the British truck's queue
  read through its squad). No weapon was made; at the shops the AIs bought veterancy
  upgrades (Wehrmacht), armoured cars and upgrades (Panzer Elite). On the first build: 17 weapons
  (`20261202T123916Z`).
- **Through the buttons** (`weapon_production_ui`, at real time, the buttons pressed by posted clicks
  in the test game's window, 7 checks each, no failure): US `20261202T140613Z`, British
  `20261202T142245Z`, Wehrmacht `20261202T142542Z`, Panzer Elite `20261202T142826Z`. In each: the
  anti-tank page opened; two of its first weapon were queued, each taking its price at once; the
  second was cancelled in the queue and its price came back; a rally point was set far away on the
  field; the first weapon was made after exactly its time (bazooka 20 s, Panzerschreck 25 s); back,
  then the infantry page, whose first weapon (BAR 20 s, MG42 25 s) was made on time too; and both
  weapons lay by the building. The British truck stays set up when its rally point is set, and the
  game announces each weapon as it does a unit ("M9 Bazooka Completed").
- **Regressions** (no failure, the same checks as at real time): `veterancy_five_ranks` Wehrmacht, 65
  (`20261202T133237Z`); `base_reinforcement_hq` British, 27 (`20261202T133425Z`);
  `squad_weapons_capacity` US, 10 (`20261202T133540Z`); `squad_weapons_drop` Wehrmacht, 64
  (`20261202T133706Z`).
- **Start-up check** (`--boots 20`, since building files changed): 20 clean starts, no crash
  (`20261202T134349Z-boots`).
- **Data**: every build's `--check`, `scripts/verify-toolchain.js`, `scripts/export-weapon-icons.py
  --check` and `manage.py check`: ok.
- **Not covered by a script**: LAN and campaign, by hand.

## Verified (2026-12-03)

Skirmish on `2p_argentan_crossroads`, the opponent's AI off, at real time with the buttons pressed by
posted clicks in the test game's window; run ids are folders under `local/runs/`.

- **Locks** (`weapon_production_locks`): US `20261203T185731Z` (9 checks, no failure), British
  `20261203T190103Z` (14 checks), Wehrmacht `20261203T190656Z` (15), Panzer Elite `20261203T191142Z`
  (15); the last three with one failure each, the open defect below. In every army: with no step, a
  pressed infantry weapon queued nothing and took nothing; after the first step it was queued at its
  price; with the first step only, a pressed anti-tank weapon queued nothing; after the second it was
  queued at its price; once the first step's building or truck was destroyed, the first weapon of each
  page queued nothing again. The captures were read: each page's weapons greyed while locked, bright
  once unlocked, greyed again when the first step fell. Hovering a locked weapon shows the engine's
  text in red under its price: "Requires: Level 1 Production" ("Level 2 Production" on the anti-tank
  page), "Requires: Field Support Truck" ("Armor Command Truck"), "Requires: Krieg Barracks" ("Sturm
  Armory"), "Requires: Panzer-Jager Kommand OR Panzer-Support Kommand" ("Kampfgruppe Kompanie
  Upgrade").
- **A queued weapon waits when its first step falls** (call 28). With an anti-tank weapon queued,
  destroying the first step left it in the queue for the 60 s measured, neither made nor refunded
  (British, Wehrmacht, Panzer Elite: "queued 1, made since 0, munitions 0.0 in 60.8 s"); its help reads
  "Producing...". Given the step again, it was made at once (Wehrmacht and Panzer Elite, within 0.5 s;
  the British run predates that stage of the case). It holds nothing back
  (`weapon_production_queue_wait`, British `20261204T070405Z`, 5 checks, no failure): an Infantry
  Section queued behind a bazooka waiting past its time was made 37 s later, the bazooka still
  waiting, and with the step back the queue emptied at once. No cancel rule (owner, 2026-12-04).
- **Through the buttons** with both steps given (`weapon_production_ui`, US `20261203T191659Z`, 7
  checks, no failure): two bazookas queued at their price, the second cancelled in the queue and its
  price back, a rally point set far away; the bazooka and then a BAR made after exactly 20 s each, both
  lying by the building.
- **Hand-over** (`weapon_production_ai_delivery`, at speed 8, the opponent's AI playing with every
  squad but its shop removed and its resources held at zero, stand-ins placed by the case; no
  failure): against the Wehrmacht `20261203T192333Z` (5 checks), British `20261203T192420Z` (5),
  Panzer Elite `20261203T192509Z` (4), US `20261203T192555Z` (5). In each: the weapon went to the
  line squad though the engineers stood nearer; with the line squad full, to the engineers (the Panzer
  Elite have no second choice); with every squad full it lay on the ground; the tester's weapon lay on
  the ground. The rule's counters: 3 made, 2 handed, 1 laid (Panzer Elite 2, 1, 1). Before the change
  (`20261203T192141Z`) the first check failed with the weapon on the ground, and the AI's Pioneers
  then picked up the weapons lying by them by themselves. A person's weapons are unchanged:
  `weapon_production_delivery`, US `20261203T192651Z`, 29 checks, no failure.
- **AI** (`ai_weapon_production`, fourteen game minutes at speed 8, the opponent's AI at Hard with
  its army's shop placed by its start and 800 munitions, the first step given at minute 3 and the
  second at minute 7 unless the AI took it, a tank of the tester's from minute 5; 6 checks each, no
  failure): Wehrmacht `20261203T193237Z` (MG42 at game second 183, FG42, then a Panzerschreck; 3
  made, the Sturm Armory built by the AI itself), British `20261203T193510Z` (BAR at 187, Bren, BAR,
  two Thompsons, then a bazooka; 6), Panzer Elite `20261203T193742Z` (MG42 at 182, then three
  Panzerschrecks; 4), US `20261203T194012Z` (BAR at 185, Bren, BAR, then a bazooka, a PIAT, a bazooka
  and a recoilless rifle; 7). In every run: no weapon before its lock, never two at once, requests 90 s
  apart (Hard's interval), anti-tank weapons once the tank stood, and every weapon handed to a squad
  (none laid). Before the module (`20261203T192904Z`, Wehrmacht) the AI made none.
- **Steering** (`ai_kampfkraft_centre`, twenty game minutes at speed 8, the Wehrmacht AI opponent set
  to Standard and its once-a-game roll set to 100, the worst, in its state with `AI_DoString`; the
  tester passive): with the stock rule (`20261203T194418Z`) no Kampfkraft Centre in 20 minutes (Krieg
  Barracks at minute 10, Sturm Armory 15, Panzer Command 20); with Hedgefire's
  `ai/rules_tech_purchase.ai` (`20261203T194818Z`) the Kampfkraft Centre stood at minute 9, with the
  Krieg Barracks.
- **With its own munitions** (`probe_ai_weapon_economy`, twenty game minutes at Hard, nothing given
  but the shop and the steps of `ai_weapon_production`): the Wehrmacht AI made 1 weapon
  (`20261203T195306Z`) and 2 (`20261203T201443Z`, an MP40 at game second 836 and an MG42 at 926), its
  munitions going to its own purchases first; the US AI made 7 (`20261203T195630Z`, the first at
  minute 7). See call 29.
- **Regressions** (speed 8, no failure): `weapon_production_pages` US `20261203T200044Z` (6 checks),
  British `20261203T200152Z` (8), Wehrmacht `20261203T200258Z` (6), Panzer Elite `20261203T200358Z`
  (6), the captures read: the page buttons as before, the weapons on the pages greyed (no step
  given); `weapon_production_delivery` US `20261203T200501Z` (29), British `20261203T200609Z` (29),
  Wehrmacht `20261203T200715Z` (21), Panzer Elite `20261203T200815Z` (21); `veterancy_five_ranks`
  Wehrmacht 65 (`20261203T200917Z`); `base_reinforcement_hq` British 27 (`20261203T201052Z`);
  `squad_weapons_capacity` US 10 (`20261203T201201Z`); `squad_weapons_drop` Wehrmacht 64
  (`20261203T201322Z`).
- **Start-up check** (`--boots 20`, since squad files changed): 20 clean starts, no crash
  (`20261203T201828Z-boots`).
- **After the owner's answers (2026-12-04)**, the reserves halved and the AI waiting for an
  anti-tank weapon while the enemy has vehicles (calls 24, 28, 29; section 8, Choose):
  `ai_weapon_production` with the tester's tank invulnerable and logged, no failure: Wehrmacht
  `20261204T070729Z` (4 made: MG42, MP44, two Panzerschrecks), British `20261204T071033Z` (6, one
  laid when no squad had room), Panzer Elite `20261204T071329Z` (7, four Panzerschrecks), US
  `20261204T071630Z` (6, four of them anti-tank), the tank standing to the end in each. Before the
  module waited, `20261204T064718Z` had failed the anti-tank check (two MP40s instead).
  `probe_ai_weapon_economy`: British `20261204T072352Z` 6, Panzer Elite `20261204T072755Z` 5, US
  `20261204T073132Z` 4, Wehrmacht `20261204T071936Z` 0; `probe_ai_purchase_state`
  `20261204T073740Z`: every link of the Wehrmacht AI's purchase held, and it had bought a
  Panzerschreck by minute 12. `weapon_production_queue_wait` British `20261204T070405Z` (5 checks,
  no failure): a waiting weapon holds back nothing queued behind it.
- **An infantry weapon after 3 minutes** (call 30): `ai_weapon_anti_tank_wait` (new; the Wehrmacht
  AI with both steps, the tester's tank, its munitions held at 100 so that no Panzerschreck fits)
  bought nothing in 20 minutes before the change (`20261204T090127Z`) and three infantry weapons
  336 and 540 s apart after it (`20261204T090609Z`, 4 checks, no failure). `ai_weapon_production`
  again, no failure: Wehrmacht `20261204T091003Z` (2 Panzerschrecks, then an MP40), British
  `20261204T091256Z`, Panzer Elite `20261204T091548Z`, US `20261204T091841Z`. With its own
  munitions the Wehrmacht AI now made 5 weapons (`20261204T092136Z`, 3 Panzerschrecks) and 4
  (`20261204T092525Z`, 2) in 20 minutes.
- **Data**: every build's `--check`, `scripts/verify-toolchain.js` and `manage.py check`: ok.
- **By hand** (the owner, 2026-12-04): the Wehrmacht manual scene
  (`--play weapon_production --race axis --enemy-race allies`), about 50 minutes of play; the owner
  found the locks and the weapon purchases working. The session's logs hold no SCAR error, and their
  warnings are the stock game's own: no `_hover` texture for a command button's icon (the page and
  Drop buttons, as the stock `ability_axis_throw_grenade` and `building_axis_bunker`), no hit material
  on a ground version (`hedgefire_fg42_item`, `hedgefire_g43_item`, as the stock
  `axis_panzerschreck_item`), duplicate UI textures (`package_mg42`, `weapon_mp44`, logged in 2017 too).
- **Not covered by a script**: LAN and campaign, by hand; the manual scene of the US, the British and
  the Panzer Elite is ready for the owner.

## Verified (2026-12-06)

The four pages, on `2p_argentan_crossroads`; run ids are folders under `local/runs/`. The
interactive cases ran at real time with their ACTION lines pressed by posted clicks in the test game's
window (plan Run record 105).

- **Before the change**: `weapon_production_locks` on the two-page build failed its first check, the
  four pages with their steps ("pages none", `20261206T061536Z`).
- **Pages** (`weapon_production_pages`, no failure): US `20261206T062429Z` (12 checks), British
  `063843Z` (14, the packed truck's heavy weapons page opening and closing), Wehrmacht `062705Z` (12),
  Panzer Elite `063719Z` (12). The captures were read: in the main mode the four page buttons with
  their right arrows in the cells of section 1 beside the own buttons; on each page its weapons in
  their cells, greyed (no step given), its own button the back arrow in its cell, the other page
  buttons and the own buttons gone (the British build menu stays at 5); the heavy weapons page empty.
- **Locks** (`weapon_production_locks`, no failure): US `20261206T064024Z` (17 checks), British
  `064759Z` (26), Wehrmacht `065116Z` (26), Panzer Elite `065429Z` (26). In every army: with no step a
  pressed rifle and machine gun queued nothing; after the first step each was queued at its price
  (Thompson or MP40 25 or 10, BAR or MG42 45 or 75 munitions); with the first step only a pressed
  anti-tank weapon queued nothing, after the second it was queued at its price; each page was closed
  by its own button. British, Wehrmacht and Panzer Elite: with the first step's building or truck
  destroyed, the two weapons still queued waited 60 s, neither made nor refunded (call 28), every
  page's weapon queued nothing again, and with the step back both were made at once. The captures were
  read: each page greyed while locked, bright once open, greyed again. The first British run
  (`064335Z`) failed only the case's old stage 5 (plan Run record 104).
- **Through the buttons** (`weapon_production_ui`, 7 checks each, no failure): US `20261206T072239Z`
  (the anti-tank page opened by its button at 8, two bazookas queued, the second cancelled and refunded,
  the page closed by its button, a BAR queued on the machine gun page at 10, each made after its 20 s,
  both lying by the building), Panzer Elite `072428Z` (the same with the buttons at 5 and 8,
  Panzerschrecks and an MG42 after 25 s).
- **Queue** (`weapon_production_queue_wait`, British `20261206T072625Z`, 5 checks, no failure): a
  waiting bazooka still holds nothing back.
- **Delivery** (`weapon_production_delivery`, no failure): US `20261206T065809Z` (29 checks), British
  `065911Z` (29), Wehrmacht `070016Z` (21), Panzer Elite `070118Z` (21).
- **AI** (`ai_weapon_production`, fourteen game minutes at speed 8, 7 checks each with the new one: a
  rifle or machine gun bought): Wehrmacht `20261206T070221Z` (MG42 at game second 185, MP44, two
  Panzerschrecks, all handed over), British `070734Z` (a Bren, then bazooka, PIAT, two Boys rifles; one
  laid), US `071012Z` (BAR at 184, Bren, Thompson, then four anti-tank weapons), Panzer Elite
  `071947Z` (a Panzerschreck, an FG42); no failure. An earlier Panzer Elite run (`070458Z`) failed the
  hand-over check: its four weapons (an MP44, three Panzerschrecks) all lay by the shop, no receiving
  squad having room or taking them when each was made; the run did not log the squads, and the next one
  handed both its weapons over. Not reproduced; the case now logs the AI's receiving squads whenever a
  weapon is laid. `ai_weapon_anti_tank_wait` (`071251Z`, 4 checks, no failure): with munitions too few
  for a Panzerschreck, the Wehrmacht AI took an FG42 and an MP44, 540 s apart.
  `weapon_production_ai_delivery` (no failure): Wehrmacht `071612Z` (5), British `071705Z` (5), Panzer
  Elite `071758Z` (4), US `071849Z` (5).
- **Start-up check** (`--boots 20`, since building files changed): 20 clean starts, no crash
  (`20261206T072836Z-boots`).
- **Data**: every build's `--check`, `scripts/export-weapon-icons.py --check` and `manage.py check`:
  ok.

## Verified (2026-12-16): one family of buttons

- **Check**: on the icons as they were, the export's family check names the 11 buttons without the badge at
  its place and the two identical pairs (M1919 and .50 cal, Panzerbüchse and Granatbüchse 39); on the new
  ones nothing.
- **In game** (`weapon_production_pages`, no failure; every page read from its capture): US
  `20261216T135447Z`, British `20261216T135731Z`, Wehrmacht `20261216T140022Z`, Panzer Elite
  `20261216T140244Z`.

## Manual test scene

A prepared skirmish for testing by hand, the production through the buttons included
(`tests/runtime/play/weapon_production.scar`):

```powershell
python scripts/run-runtime-test.py --play weapon_production --race allies --enemy-race axis
python scripts/run-runtime-test.py --play weapon_production --race allies_commonwealth --enemy-race axis
python scripts/run-runtime-test.py --play weapon_production --race axis --enemy-race allies
python scripts/run-runtime-test.py --play weapon_production --race axis_panzer_elite --enemy-race allies
```

Plenty of resources, the map revealed, the opponent's AI off, the army's shop beside the HQ (the
British use their HQ truck) with the camera on it, and two line squads in front of it. The weapons
start locked: take the army's two steps as in a game. The scene gives what the steps themselves need:
the Wehrmacht's Skirmish and Assault Phases and a Pioneer squad to build, and the British officers'
upgrades for the trucks; the US research Level 1 and 2 Production at the Supply Yard, and the Panzer
Elite build with their Panzer Grenadiers. To try: open the three pages, hover a locked weapon and read
its requirement, take the first step and buy a rifle or a machine gun, take the second and buy an
anti-tank weapon, destroy the first step's building or truck and see every page lock again; then the
production itself as before (several of one weapon, a cancel, a rally point far away; the weapons
still lie at the building).

## Non-goals

- None of the AI's own tactics change: it only buys weapons ([section 8](#8-the-ai)).
- No Drop button and no drop on death for the weapons that get a new ground version.
- The stock weapon packages do not change.

## Calls made here (the owner may change them)

1. **Two pages by role** instead of one submenu, because twelve weapons do not fit one page. If
   wrong: a third level ("Weapons", then the page). (Four pages by kind since 2026-12-06, the owner's
   answer of 2026-12-05: [blitzkrieg-weapons.md](blitzkrieg-weapons.md); calls 31 to 34.)
2. **Prices** are the stock per-weapon prices, and times follow the price (section 2). If wrong: the
   table in the configuration.
3. **No doctrine or research** is needed for any weapon. If wrong: requirements per weapon. (The
   owner's unlocks of 2026-12-03 add two steps per army: [section 7](#7-locks).)
4. **The British shop is open from the start**, because the HQ truck is the British first building.
   If wrong: a requirement, for example the Field Support Truck. (Its weapons now unlock with the
   Field Support Truck and the Armor Command Truck: [section 7](#7-locks).)
5. **One Panzerschreck per Axis shop**, each army's own version.
6. **One MP44** for both Axis shops, at the dearer stock price of 40.
7. **The ring.** Weapons lie on a ring at the building's exit: 2 m, then 4 m.
8. **The Tommies' rifle grenade is in the Allied list.** It is a hand-held weapon that a squad buys,
   and the owner asked for all of them. It was missing from the first draft; the builder check found
   it.

Rulings made while building (2026-12-02), each with what it costs if wrong:

9. **The cases place stand-ins; production by the button is checked with posted clicks** in the
   test game's window (`weapon_production_ui`, with the owner's permission of 2026-12-02), because no
   script call makes a building produce (Measured). If wrong: nothing is lost.
10. **The ring's centre is pushed out of the building** (radius plus 5 m) instead of being measured
    at the exit, which needs real production. If wrong: weapons lie a few metres further out than the
    exit.
11. **Page gates: `display` for squads and upgrades, `usage_and_display` for abilities**, as measured.
    If wrong: a hidden button shows, or a hidden one can be used by its hotkey.
12. **The US Supply Yard gets the stock ability extension** for its page buttons (Blitzkrieg's US
    Motor Pool precedent).
13. **`Squad_Destroy` removes a stand-in** although it fires `GE_SquadKilled`, which nothing in the
    stock skirmish and multiplayer scripts listens to; keeping it despawned would leave it among the
    player's squads. If wrong: the end-of-game statistics may count one lost squad per weapon (not
    checked).
14. **Models of their own for the ground versions** (2026-12-16, section 4), in place of the stock MP44
    and BAR props of 2026-12-02.
15. **The Boys ground fix** reaches every user of that ground version, the Drop button and dead
    soldiers included, because the stock one shows a missing model.
16. **The British truck's infantry page skips cell 5**, its build menu.
17. **The stand-ins get AI class rating 0 and no weapon**, as section 3 meant from the start; the
    first build kept its templates' ratings and weapons, and the Wehrmacht AI made stand-ins. If
    wrong: an AI spends munitions on weapons it leaves at its base.
18. **The page buttons' arrow covers the upgrade badge instead of erasing it**, because the badge lies
    on the weapon and erasing it left holes; the open page's button is the stock back button as it
    is. If wrong: new page art without a badge (an art task).

Rulings made while building the four pages (2026-12-06; the plan's Run record holds them too):

31. **The two unlock steps are named `first` and `second`**, and each page names the steps it needs
    (config `pages[].steps`), instead of the step names `infantry` and `anti_tank`, which would name a
    page that no longer exists. If wrong: names only.
32. **One open mark hides the shop's own buttons**, added by every page button beside its page's
    mark, instead of one gate per page on each own button: four gates did not fit two of the British
    truck's squads. If wrong: nothing a player sees.
33. **Page icons**: the rifles page keeps the infantry page's icons, the machine gun page takes the
    Bren and MG42 packages (the heavy weapons page, until 2026-12-07, the 57 mm and Pak 38 squad
    icons). If wrong: other stock icons in `config page_icons`, or new art.
34. **The Logistik Kompanie's page buttons stand at 5, 7, 8 and 11** instead of the design's 4, 5, 8
    and 11, because a building's ability shows only in cells 5 to 11 (Measured (2026-12-06)). If
    wrong: no other four cells are free there.
