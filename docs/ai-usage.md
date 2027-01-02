# The AI uses everything

Asked by the owner on 2026-12-17: "all these abilities, vehicles and new groups that were added must also be used by the AI like a
normal player. All the abilities." It covers what is there today and every group that still comes
([blitzkrieg-remaining.md](blitzkrieg-remaining.md)): a group is finished when the AI uses it too.

Status: **built and verified in game on 2026-12-17** for what Hedgefire has today.

## How an AI player decides (read in the stock scripts, `WW2Data.sga`, 2026-12-17)

| What | Who decides | What a new thing needs |
| --- | --- | --- |
| A unit | `strategy_unit_purchase.ai`: every squad its buildings can make, by the squad's class rating, what its weapons are good against, and a rule per named unit; fewer the more of it there are | a class rating above 0, and not to be beaten every time by a rating far above the others |
| A commander node, an army-wide call | `strategy_command_tree.ai`, `player_abilities.ai`: the company's table of abilities | a line in `ai/hedgefire_company_commanders.ai` |
| A defence, a post | `strategy_defence_purchase.ai`: **a list per army**, by name | a line in that list |
| Research | `strategy_tech_purchase.ai`: every upgrade its buildings sell, at random within what it can pay | nothing |
| A squad's package | `strategy_addon_purchase.ai`: every package its squads can buy, by rating | nothing |
| An order of a squad | the engine, from the ability's own `ai_tactic`: a priority, when (`tactic_demand`, `tactic_filter`), during what (`class_list`) and at whom (the target filters) | a priority of 0 or more, with functions that answer |
| A toggle that depends on what the squad does next (an ambush, a firing position) | nobody: the stock game and Blitzkrieg switch these off for the AI (priority -1) | Hedgefire's own rule |

Blitzkrieg rewrote the first and the third for its units (a rule per unit, lists with its emplacements) and left the last to the
player. Of the orders the four armies' squads have in Hedgefire, 265 are on for the AI and **143 are off** (2026-12-17).

## Design

1. **A watch first.** `ai_usage` lets three AI players play and lists, per army, every unit, defence, research, package
   and order that came and that never came; `scripts/list-ai-content.js` writes what there is to watch. It measures before and after.
2. **Defences**: `Data/ai/hedgefire_defences.ai` adds what Hedgefire's armies can build to the stock lists, with Blitzkrieg's
   limits and conditions (a gun emplacement only against vehicles, a trench or machine gun with more than three squads of infantry); the Wehrmacht's and the Panzer Elite's since 2026-12-23, those of their
   commander trees too, which no list held before.
3. **Orders the engine's tactics can give**: the ability's `ai_tactic`, set by one layer (`scripts/lib/ai-tactics.js`) on copies and
   stock files alike, with the stock game's functions and priorities of the same kind of order (a barrage as the British mortar's, a
   mark as the British "Button Enemy Vehicle").
4. **Orders that need a state**: one SCAR module, `Data/scar/hedgefire_ai_orders.scar`, for AI players only and only in games with a win
   condition (the campaign's AI squads follow their mission). The order is the player's own (`Cmd_Ability`): checked, paid and recharged
   as a player's click. [Stonewall](stonewall.md) starts it itself for its computer teammates (`Hedgefire_AIOrders_Init(true)`, 2026-12-26) and
   leaves out its enemy, whose squads that mode's own script leads (`Hedgefire_AIOrders.without`). There the AI keeps its tactics only: `AI_EnableComponent` switches off
   what would look for points and bases (`COMPONENT_Attacking`, `Defending`, `ForwardDefending`, `Securing`, `Resourcing`) and what would buy (`BuildUnits`,
   `BuildResearch`), and the mode's script posts and leads the squads.
5. **Units** the AI never makes because the stock rating is 0 (ambulances, ammunition trucks, the Tank Commander) get a demand
   of one at a time, with a condition; a unit not had yet in the game is wanted half as much again; a second production building is
   built once the purse is full (`hedgefire_unit_demand.ai`, `hedgefire_tech_demand.ai`).

**How many defences come.** An AI asks for one of its list every 13 seconds, and few are put up: its builders capture and fight first, and with four of them
standing nothing more came in thirteen minutes, though a full purse asked for one each time (trace of 2026-12-23, the Wehrmacht). In the watched games an AI
put up one to seven in 25 minutes, in the stock game's list and Hedgefire's alike. So `ai_defences` takes each thing down once it is finished: then the AI put up every
one of its list by its own choice, at a place of its own (plan, item 16).

The US test limits both stock construction lists to unfinished entries in the current phase. Otherwise unrelated
observation posts and gun nests take up the available sites. The AI checks demand and eligibility, chooses a site
and sends its own builders. The game places no finished defence on its behalf. Run Airborne before Infantry
because the Airborne MG nest excludes Infantry Company. The phase numbers for `--part` stay the same. A finished
trench belongs to the world, so the case checks its ID against the AI's earlier construction site. In run
`20261230T032156Z` the AI completed all eleven constructions. This checks the ability to build each item.
The frequency of purchases during ordinary play is measured separately in `ai_usage`.

## The orders that were off

The officer retreat order is unavailable while its designated retreat point exists. The AI reads the negative entity requirement from
the order and checks it against the player's actual structures before spending a retry. A squad at full strength but low health should
then gather at the active point. A squad missing soldiers still needs reinforcement.

The Panzer Elite Flakvierling crew in its nest operates a stationary team weapon. After the air threat disappears it must return to
ground fire and hit a jeep from the mount. The 12 m move check still applies to mobile units. The point trap requires Scorched Earth
and its point-trap node. Remove the earlier Tank Destroyer fixture before testing it. After the charge appears at the captured point,
the opposing squad must take damage when it tries to capture that point.

For the page check, keep one squad out of the opposing headquarters' line of fire. Its own second-page marker must
change twice in 240 seconds. Counting page orders across the entire army could miss a stalled squad.

Settings and reasons: `config/ai-usage.json`. The numbers are those of 2026-12-17; the later groups added to each.

| Now | Orders |
| --- | --- |
| The engine gives it, by a tactic (`tactics`) | 39: mortar, gun and rocket barrages, fire on one target together, marks, aimed fire, shots at a vehicle or a squad, smoke, sprints out of fire, the paratroopers' drops |
| The rule gives it (`orders`) | 74 buttons: 31 ambushes, 9 firing positions, 7 anti-aircraft positions, 7 of cover (hull down, hold position), 3 of watching (binoculars, the Hummel's rapid fire), the aid station, the infantry's speed beside a vehicle, the Goliath, 3 pages of orders, 8 "follow", 4 traps; a Tank Commander boards a tank |
| Left to the player (`left_off`) | 32, with the reason of each: what only holds a player's own plan (hold fire, hold facing, the machine gun's fire mode, the turret's direct fire, the bulldozer), the counter-battery fire at guns heard, the sabotage of a point both sides use |
| Nobody can give it | 1: the Stormtrooper backup squad's "follow", on a second page the squad has no button for, in Blitzkrieg too (`unreachable` in the build's report) |

`scripts/build-ai-usage.js --check` refuses an order that is off and in none of the three lists, so that nothing added later is
forgotten.

**Aimed orders need a filter that finds the target.** Blitzkrieg turned the squads' pinning bursts (BAR, Johnson gun, MG34, MG42) and the scoped StG44's
shot into orders with a target and left their tactic without one, so that its AI never fires them; nor did Hedgefire's (`ai_infantry_orders`,
420 s without one, 2026-12-22). They take the grenade's filter, and `build-ai-usage.js --check` refuses an aimed order the AI is told to give with
no filter at all. On a squad with two pages the rule turns the page every 40 s, so that the second page's orders come too.

**A condition is a filter.** A tactic names a demand and a filter. The engine adds the demand to the priority and sorts a squad's tactics by
the sum, whatever its sign, and starts the first whose filter accepts and whose order can be given (`WW2Mod.dll`, 0x103267C0 and 0x103261A0).
So a demand below zero refuses nothing: an AI took the 120 mm mortar's fuze in all five rounds with 160 munitions or more although its demand had
been told to ask for a million; the same condition as a filter kept it from the fuze in every round (`probe_ai_barrage_purse`, runs
`20261224T223749Z` and `225916Z`). Hedgefire's other conditions (room and manpower to spare for the calls, few munitions
for the supply drop, nobody fighting the squad) were demands too until 2026-12-25. Each is a filter now, and its demand asks the filter, as the stock
functions do. The officers' calls still come (`ai_officer_calls`: US `20261224T230407Z`, Panzer Elite `230607Z`, British `230804Z`). The 101st's
Observation Squad has a mortar and supplies dropped while its player can spare them and nothing in 240 s when he cannot (`ai_drops`, `231738Z`);
with the filters taken out it called three things in that time (`231425Z`).

A building's supply order (`orders.supplies`): the Wehrmacht HQ's Manpower Blitz and Fuel Supplies, which Blitzkrieg moved from the army's
bar to the HQ, where the stock AI never looks. The rule gives one while the AI has less of what it gives than `below` and more munitions
than `keep`, every `supply_again` seconds at most (`ai_orders`, 2026-12-18: two orders, manpower 50 to 954 and fuel 10 to 85).

A building's order aimed at the enemy (`orders.strikes`): the Panzer Elite HQ's butterfly bombs, which Blitzkrieg's Luftwaffe tree puts
on the HQ. The rule gives it at the enemy squad the AI sees nearest to the building within `range` metres, while it has more munitions
than `keep`, every `strike_again` seconds at most. The same bombs of the Luftlande Pioneers and the command squad are given by a tactic.

**Officers, retreat points and the forward Airborne HQ** (2026-12-24, [officers-and-retreat-points.md](officers-and-retreat-points.md)). `orders.points`: an officer sets a point where he stands while none does, when a squad of
his player within 60 m is in a fight, nobody shoots at him and he is 60 m from the base. `orders.gathers`, every order of those names: a squad that is shot at, has every man and less than 60 % of its health goes to
its officer or point, 25 to 120 m off, once a minute at most; one that lost men is the stock AI's to retreat. `orders.strikes` takes a building by an upgrade it holds too, and an order without a target
or at the building itself (the Airborne HQ's strafing run, inspiration and smoke); `orders.drops`: a squad the building calls by parachute, one of each. An order on a squad's second page is given after the
page is turned. `orders.landings`: the British officers' HQ glider. A glider comes only with a direction, and no order to a squad carries one, a script's or the AI's own, so that the AI's officers never called it:
the AI's player gives it himself, by a copy of the order that only AI players get (`abilities/hedgefire_ai_glider_fhq.rgd`). `orders.passes`, the same way: the air strikes the Commando Captain and the Luftwaffe command squad call at their third rank, at the enemy
squad seen nearest to them within 60 m. The squads an officer calls (Riflemen, Heavy Weapon Squad, Brandenburgers), the Churchill's Tommies and the Observation Squad's supply drop come by tactics like the paratroopers' drops: Blitzkrieg's name no class,
and the engine gives no order by such a tactic, so that the build counts it as switched off now, as it does an order drawn in a direction. The Wehrmacht's Officer, whom the stock AI never makes (a limit of 0), and the three new ones are wanted one at a time once more than three squads of infantry stand (`hedgefire_unit_demand.ai`).

The rule's times (seconds and metres) are in `orders.times`: a squad takes a position after standing 5 s, leaves it as soon as the AI
sends it away, and holds one that hears no order to move (hold position, a firing position) 25 s at most.

## Measured

`ai_usage`, three AI players (Hard), 2026-12-17. The rich run (`--part rich`, 25 game minutes) gives each AI resources every minute
and takes its squads after four minutes, so that only its own choice keeps it from a thing; in an ordinary game it has less of everything.

| Army | Before (rich) | After (rich) |
| --- | --- | --- |
| US | | 31 and 29 of 52 units, 39 and 38 of 139 orders; the Airborne Company's eight drops, the Crocodile, the Hellcat, the Tank Commander |
| British | 10 of 50 units, 3 of 108 orders | 26 of 50 units, 18 of 108 orders; its partner, beaten back to the first truck, 13 and 7 |
| Wehrmacht | 13 and 14 of 67 units, 7 and 6 of 131 orders | 20 and 29 of 67 units, 12 and 14 of 131 orders; against two US AIs 22 and 15 |
| Panzer Elite | | 12 of 63 units, 11 of 122 orders, its base lost in minute 20 |

Runs: before `20261217T124403Z`; after `20261217T150228Z` (Wehrmacht), `152244Z` (British, Panzer Elite), `153359Z` (US). In an
ordinary game before the change the Wehrmacht made 6 units of 67 in forty minutes (`121641Z`).

No single game shows everything: an AI takes one company of three, loses what stands, and is dealt its units by chance among the
eight it rates best. That an order works is not left to that chance: `ai_orders` puts every squad with such orders in an AI's
hands and in the situation that asks for it.

The Panzer Elite's Combined Advance requires two completed player upgrades. The Tank Hunter doctrine
opens the button and `pe_tank_destroyer_21` allows its use. The isolated `ai_orders` case with
`--enemy-race axis_panzer_elite --win-condition zannihilate --part pe_positions --game-option SLOC=1`
put friendly infantry 11.3 m from the medical half-track. On 2027-01-02 at 10:02:14 UTC the engine
refused the order with only the doctrine. With both requirements, the 10:09:17 run observed the toggle
and 13 m of movement. The stationary quad also returned to ground fire and hit the jeep, and the Panzer IV
left its firing position and moved 12 m. All 15 checks passed. The full case now requires the half-track
to perform the ability even if the AI has recorded a refused order. The test grants the prerequisites
to the test player only.

The full exercise also exposed a map dependency (`20270102T101524Z`). The medical half-track was
still moving when its standing order was checked. The quad missed its ground target and the Panzer IV
left its firing position without travelling the required distance. The two lobby starts put the same
relative coordinates on different terrain. The three checks now use the same positions measured from
the western base on Argentan Crossroads. The half-track and infantry start farther apart, with a stop
order for each. The case checks for a stationary pair inside the 25 m radius, the actual toggle and
subsequent movement. The quad still has to damage the jeep from its mount, and the Panzer IV still
has to move at least 12 m.

## Files

| File | What |
| --- | --- |
| `config/ai-usage.json` | the orders by tactic, by rule and left off, with the reasons; the rule's times |
| `scripts/build-ai-usage.js` | the stock abilities and the SCAR module; `--check` |
| `scripts/lib/ai-tactics.js` | the tactics layer, applied by every build that writes an ability |
| `scripts/templates/ai-orders.scar` | the rule |
| `scripts/lib/ai-content.js`, `scripts/list-ai-content.js` | what there is to make, build, buy and order; the lists of the watch |
| `Data/ai/hedgefire_*.ai` | tactics, defences, unit and building demand, the companies' calls; imported by the mod's `default.ai` (`config/ai-scripts.json`) |
| `tests/runtime/cases/ai_usage.scar`, `ai_orders.scar`, `ai_defences.scar` | the watch; the orders one by one; the defences phase by phase |
| `tests/runtime/cases/ai_infantry_orders.scar`, `ai_officer_calls.scar`, `ai_drops.scar`, `mortar_fuze.scar` | what the AI gives by the engine's own tactics: the packages' orders, the officers' calls, the paratroopers' drops, the mortar's fuze |

## Known limits

- The campaign's AI squads get no orders from the rule: they follow their mission.
