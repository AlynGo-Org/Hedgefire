# What Blitzkrieg has and Hedgefire does not

A survey of 2026-12-16, made after the owner noticed in the demo that "there still seem to be abilities of Blitzkrieg
that you have not added". Read from `reference/blitzkrieg` (the patch layer first) against the mod source: what each
production building makes and sells, what the stock squads can do and buy, the commander trees. Hedgefire already has
Blitzkrieg's weapons ([blitzkrieg-weapons.md](blitzkrieg-weapons.md)), its crewed team weapons, its vehicles
([blitzkrieg-vehicles.md](blitzkrieg-vehicles.md)) and its Tank Commander ([tank-commander.md](tank-commander.md)).

Status: **all seven groups chosen by the owner on 2026-12-16** ([decisions](#decisions-owner-2026-12-16)); the commander
trees of all four armies are built ([company-commanders.md](company-commanders.md)), and the stock tanks' orders and
rounds ([group 1](#as-built-2026-12-18)); the other groups come next ([roadmap](roadmap.md#requests-of-2026-12-16), row 13).

## Decisions (owner, 2026-12-16)

- Every group below is wanted: "take everything that is in Blitzkrieg into account to add, especially the abilities in
  the Company Commander sections."
- **The commander trees too** (group 7). This reverses the decision of 2026-12-09 that Hedgefire's doctrines do not
  change ([blitzkrieg-vehicles.md](blitzkrieg-vehicles.md#decisions-owner-2026-12-09)), said to the owner in the question
  itself; a vehicle's gate then names its own tree node again, not the doctrine that stands for it.
- **Officers and retreat points** (group 4) get a design joined with smart retreat first, for the owner's approval.

Order of work, the agent's call (the owner may change it), after the demo's last scenes:

1. the commander trees, with the squads, call-ins and air strikes their nodes bring (group 7, part of 3): the inventory
   and the open questions are in [company-commanders.md](company-commanders.md) since 2026-12-17;
2. the stock tanks' ammunition and abilities (1), which the copied tanks already have in the mod;
3. the infantry's abilities and packages (2) and the remaining squads (3);
4. the defensive buildings and the research (5, 6);
5. the officers and retreat points (4).

Each group is inventoried, designed and shown to the owner before it is built, as the weapons and vehicles were, on the
stock scale and self-contained.

## 1. Abilities and ammunition of the stock tanks

Blitzkrieg's copied tanks brought theirs; the stock tanks beside them lack them.

| Tank | Blitzkrieg adds |
| --- | --- |
| Sherman, M10, Pershing | armour-piercing and high explosive rounds, HVAP or APCR shots, machine gun suppression, field repairs, direct fire; the M10's bulldozer, smoke and ambush; the Pershing's rapid shots |
| Firefly, Stuart, Cromwell, Churchill | APDS and high explosive rounds, the Firefly's long-range shot and track-link armour, the Cromwell's counter-fire, direct fire |
| Panther, Tiger, Panzer IV, StuG IV, Ostwind | PzGr. 40 and high explosive rounds, smoke, rapid shots, the Tiger's long-range shot and tank shock, the StuG's ambush, armour skirts, the Ostwind's anti-aircraft position |
| Hetzer, Marder III | PzGr. 40, hollow charge and high explosive rounds, the Marder's ambush, machine gun suppression |

**Decided (owner, 2026-12-18), after the inventory of each tank's orders, rounds and upgrades:** Blitzkrieg's orders, rounds and
upgrades go onto the stock tanks, whose own numbers (armour, gun, price, speed) stay Hedgefire's; Blitzkrieg's always-on tank
mechanics come with them (the accuracy penalty on the move, infantry taking cover behind a tank, the auras), so that the stock tanks
match the copied vehicles beside them.

### As built (2026-12-18)

Per stock tank, what it takes is listed in [config/stock-tank-orders.json](../config/stock-tank-orders.json), which
`scripts/lib/company-commanders.js` joins to the commander trees' additions, so that the vehicles build writes and checks them: the
orders (Blitzkrieg's always-on ones among them), the weapons the orders fire beside the main gun, the round and armour upgrades the
squad sells, the rounds it holds as it comes, Blitzkrieg's unit types it lacks (which Blitzkrieg's abilities pick their targets by)
and the Tiger's reinforcing of infantry (15 m, as its passive order says). The stock
numbers (armour, gun, price, speed) stay Hedgefire's.

- **Where the rounds are bought.** A round's upgrade asks for the ammunition support item, which Blitzkrieg's vehicle buildings give
  every vehicle within 25 m: the US motor pools, the Wehrmacht support buildings, the Panzer Elite kommands, and for the British the
  Royal Commandos' Tetrarch glider alone, as in Blitzkrieg. Hedgefire's stock buildings did not give it, so that the copied vehicles'
  round upgrades could not be bought either; they give it now.
- **Rulings** (each in the config's `rulings`): the stock Hellcat and Hetzer sell or hold the rounds their orders ask for, as
  Blitzkrieg's own squads of them do (its stock squads do not, so the orders were dead in Blitzkrieg too); the Tiger's high explosive
  round is taken from where the file is; the unit types are added, never swapped, so that nothing a stock order picks by them is
  lost; the Churchills take nothing (no call brings them); speeds, crew animations and death effects stay Hedgefire's.
- **Suspected, not settled: Blitzkrieg's ability price changes do nothing.** The Scorched Earth's munitions half-track (its 150 mm
  resupply running, run `20261218T170417Z`) did not make a stock Hummel's FES barrage cheaper: 100 munitions paid, not 85, though the
  Hummel had Blitzkrieg's unit type the resupply picks. Blitzkrieg changes ability prices with `ability_cost_munition_multiplier`
  (also its VT rounds' surcharges and the US and Wehrmacht resupply trucks), a modifier the stock game never uses; the engine may
  not apply it. A probe of that modifier alone would settle it.
- **Not checked in game:** orders that need a rank or a wound (the Pershing's rapid shots, field repairs, the Firefly's and Tiger's
  long-range shots, the Tiger's smoke and tank shock), cover (ambushes, the StuG's camouflage) or another tree's node (hull down).
- **The AI** gives the new orders through the engine's tactics (classified in `config/ai-usage.json`, direct fire left off as a
  player's own plan): in two watched games (`ai_usage --part rich`, `174431Z`, `175015Z`) the US used 7 of them (the Sherman's rounds and
  suppression, the Pershing's and Hellcat's high explosive rounds, HVAP, field repairs), the Wehrmacht 6 (high explosive and PzGr. 40
  shots, the Panther's rapid fire and smoke), the Panzer Elite 3 (the Hetzer's suppression, the Marder's shots), the British 1 (the
  Stuart's rounds), counted per order, so that one another vehicle carries too (HVAP, field repairs, PzGr. 40) may have come
  from it; the rest were on tanks the AI did not make in those games.
- **Case:** `stock_tank_orders`, one part per army ([plan](plans/2026-12-18-stock-tank-orders.md#run-record)); manual scene
  `--play stock_tank_orders --race <army>`.

## 2. Abilities and packages of the infantry

| Army | Blitzkrieg adds |
| --- | --- |
| Every army | Sprint and Hold Position for the line infantry, smoke and other grenades, thrown mines, Evasive Action |
| US | rifle grenades (high explosive, smoke, hollow charge), suppression fire, the airborne's Thompson, Garand and Johnson packages; the sniper's rapid shots, hold fire and medical kit; the machine gun team's camouflaged ambush |
| British | the Commandos' Gammon bombs, grenade volley and booby traps, the sappers' flamethrower, the officers' binoculars |
| Wehrmacht | the Grenadiers' magnetic mine (HHL3), incendiary and fragmentation grenades, G43, MP44 and MP40 packages; the Volksgrenadiers' Panzerfaust, MG34 and Brandflasche; suppression fire |
| Panzer Elite | the Panzer Grenadiers' flamethrower and target marking, the Tank Busters' magnetic mine, Panzerfaust 100 and Panzerschreck ambush |

## 3. New infantry squads

| Army | Squads Blitzkrieg's buildings make |
| --- | --- |
| US (Barracks) | Recon Troop, Rangers, Anti-Tank Squad, Combat Engineers, Repair Engineer Team, Airborne sniper, Ranger Captain |
| British (HQ and Field Support trucks) | Assault Squad, Boys rifle team, Anti-Tank Squad, Royal Engineer Sappers, Commandos, medics, the Vickers team, the 2-inch mortar, the 6-pounder and the 17-pounder as towed guns |
| Wehrmacht (Quarters, HQ) | Volkssturm, Aufklärer (reconnaissance), Panzerjäger, light anti-tank squad, Stormtroopers, Urban Assault Squad, a propaganda officer |
| Panzer Elite (Kampfgruppe Kompanie) | Assault Pioneers, two snipers, the MG42 team, Hauptsturmführer (officer), Panzer Grenadiers of the Tank Hunters |

Some of the British and Panzer Elite team weapons exist in Hedgefire in another form: checked one by one if chosen.

## 4. Officers and retreat points

Blitzkrieg's officers strengthen the squads around them; they, some half-tracks and the airborne HQ are points a squad
can retreat to, and an officer can set a retreat point anywhere. It meets Hedgefire's smart retreat
([smart-retreat.md](smart-retreat.md)), which already sends a squad to the nearest place that reinforces it, so it
would have to be designed together with it.

## 5. Defensive buildings

US: the .50 cal nest, the 76 mm anti-tank and 105 mm howitzer emplacements, the slit trench. British: its own
forms of the gun, howitzer, Bofors, mortar and Vickers emplacements. Wehrmacht: the heavy medic and repair bunkers, a stronger
observation post.

## 6. Building research

Bigger Wehrmacht squads, healing in the HQ's sector, repair engineers that leave the tank buildings, fuel supply of the
US Supply Yard, sandbags and the turret .50 cal for the Shermans, stronger mines and demolitions.

## 7. The commander trees

Blitzkrieg gives its twelve trees the stock nodes' names and its own content, with its
call-ins: the 82nd and 101st Airborne squads, gliders, air strikes, the ace tanks, mass production, propaganda. The
owner decided on 2026-12-09 that Hedgefire's doctrines do not change, so since then a vehicle that needs one of these nodes
needs only its doctrine; taking the trees, chosen on 2026-12-16, ends that and rebalances every army.
