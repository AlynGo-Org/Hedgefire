# Hedgefire changes

Everything Hedgefire changes in Company of Heroes: Tales of Valor 2.602, one line per feature: when
it was decided or built, the first release that ships it, and the page that holds its details. A
change updates this list in the same commit (user request, 2026-11-26).

**Release** is the first Hedgefire release with the change; **next** means built on `main` and not
released yet (releases are on hold until the owner says so).

## Gameplay

| Change | Since | Release | Details |
| --- | --- | --- | --- |
| A weapon a shop makes always lies inside the playable area: a British HQ truck standing by the map's edge put some of its weapons beyond it, out of every squad's reach | 2026-12-06 | next | [weapon-production.md](weapon-production.md#3-making-and-delivery) |
| The weapon shops sell eleven of Blitzkrieg's hand-held weapons, copied into Hedgefire with their models, sounds and icons, so Blitzkrieg need not be installed: for the US and British the M9 bazooka with M6A3C rockets, the M1919A6 and M1941 Johnson machine guns, the M12 shotgun, the M3 grease gun and the Sten; for the Wehrmacht and Panzer Elite the Panzerbüchse 39 and Granatbüchse 39, the MG34, the StG44 with a ZF4 scope and the G43 with a scope. Each has the range of the stock weapon of its class and Blitzkrieg's differences in damage, accuracy and rate of fire from it; squads pick them up and hold them in their item slots, the six that lie on the ground get Drop buttons, and the AI buys them | 2026-12-06 | next | [blitzkrieg-weapons.md](blitzkrieg-weapons.md#built-the-hand-held-weapons-2026-12-06) |
| The weapon shops have four pages instead of two: anti-tank weapons, rifles and submachine guns (with the flamethrowers and the rifle grenade), machine guns (with the BAR), and heavy weapons, which will hold Blitzkrieg's team weapons. The rifles and machine gun pages open with each army's first unlock step, the anti-tank and heavy weapons pages with both; the AI chooses among the rifles and machine guns as it did among the infantry weapons | 2026-12-06 | next | [weapon-production.md](weapon-production.md#1-pages) |
| New Skirmish and LAN lobby options, each on its own and freely combined, for every player and the AI: Population cap (Standard, 150, 200, 250, 350, Unlimited), Income (Normal, Low: half, Double), Infantry only (every vehicle, towed gun, emplacement and vehicle call-in of each army locked; infantry, mortars and machine guns stay), Reserves (100, 200 or 300 infantry soldiers per player for the whole game, a counter in the objectives panel; at zero no infantry is made or reinforced), Company Commanders off (no experience or command points, every doctrine locked); the Victory Point Ticker also offers 750, 1250 and 2500 points | 2026-12-06 | next | [game-options.md](game-options.md) |
| A five-star US sniper can call a spotter (the Spotter button, 120 manpower; he can be called again if he falls): a soldier with binoculars and a carbine who joins the sniper's squad. While he lives the sniper sees 110 m instead of 70, shoots 120 m instead of 100 and hits 25 % more often, and the spotter's Spot shows a point up to 110 m away, in the fog too, for 10 s (recharge 30 s). If the sniper falls, his spotter leaves the battle as a crew's last man does. The AI calls one too | 2026-12-06 | next | [sniper-spotter.md](sniper-spotter.md) |
| A retreating squad runs to the nearest place where it can be reinforced, its own or a teammate's (an HQ, a production building, a British truck while set up, a house converted into a building), instead of always to the HQ, and reinforces there; half-tracks are passed over, and engineers (US Engineers, Pioneers, Royal Engineers) still run to their HQ. Pressing Retreat again keeps the squad going to that point. Skirmish and multiplayer, every army and the AI; campaign missions keep their own retreat points | 2026-12-05 | next | [smart-retreat.md](smart-retreat.md) |
| The Replacement Depot refills short squads at every one of the player's reinforcement points instead of only near the HQ, and passes over a team weapon's fleeing last man | 2026-12-05 | next | [base-reinforcement.md](base-reinforcement.md) |
| A team weapon's last man is no longer killed when one man cannot work it (mortars, anti-tank guns, howitzers, the Nebelwerfer, the 88, the Bofors and Hedgefire's heavy mortar): he leaves the battle, running under the retreat's protection to the map edge on his own side, where he disappears; his player cannot steer him. A towed gun stays on the field for any squad to crew; a carried mortar is removed, as in the stock game. Every army and the AI | 2026-12-05 | next | [crew-flight.md](crew-flight.md) |
| Infantry no longer bound forward in a fight: an attack-move or an attack takes a rifle squad only to where most of its men fire (about 90 % of their range) and into cover nearby, where it holds while the target stays in range; squads armed with submachine guns (US Engineers, Pioneers, Commandos) close to half their weapons' range; an idle squad that is shot at stays where it stands and fires back instead of walking at the shooter (a suppressed one still dives for cover). The AI's squads use the same plans | 2026-12-05; idle squads since 2026-12-06 | next | [infantry-behaviour.md](infantry-behaviour.md) |
| The skirmish AI buys shop weapons too, through the shop's own queue at the same price and time, one at a time, behind the same locks, keeping munitions for its own upgrades and buying anti-tank weapons first while its enemy has vehicles and its anti-tank page is open, an infantry weapon after 3 minutes without one it can pay (harder AIs buy more often); each weapon it makes goes straight to one of its infantry squads with a soldier free to take it (line infantry first, then engineers, the nearest to the shop first), or lies by the shop when none can; at Standard difficulty and above the Wehrmacht AI builds its Kampfkraft Centre without the stock dice roll | 2026-12-03 | next | [weapon-production.md](weapon-production.md#8-the-ai) |
| The weapon shops' weapons unlock in two steps per army: the infantry weapons with the first (US Level 1 Production, British Field Support Truck, Wehrmacht Krieg Barracks, Panzer Elite Panzer-Jäger or Panzer Support Kommand) and the anti-tank weapons with the second as well (Level 2 Production, Armor Command Truck, Sturm Armory, Kampfgruppe Kompanie Upgrade). A locked weapon shows greyed out; a building or truck that falls locks its weapons again | 2026-12-03 | next | [weapon-production.md](weapon-production.md#7-locks) |
| Four buildings make infantry weapons like units, on two submenu pages (anti-tank and infantry weapons; a button with a right arrow opens a page and the back button returns), and put each finished weapon on the ground in front of themselves for any squad to pick up: the US Supply Yard and the British HQ truck sell the US and British weapons, the Kampfkraft Centre and the Logistik Kompanie the Wehrmacht and Panzer Elite weapons, each at its stock price per weapon | 2026-12-02 | next | [weapon-production.md](weapon-production.md) |
| A Boys anti-tank rifle lying on the ground shows a rifle (the stock BAR prop); the stock ground version named a model no archive holds and showed a "Missing RGM" cube | 2026-12-02 | next | [weapon-production.md](weapon-production.md#measured-2026-12-02) |
| An M1919 or .50 cal heavy machine gun held by one soldier sets up in 3 s, as the MG42 and the stock teams' guns (stock items: 1 s and none), keeps its firing direction once set up, and the .50 cal no longer fires on the move | 2026-12-02 | next | [held-weapon-models.md](held-weapon-models.md#calls-made-here-the-owner-may-change-them) |
| One special weapon per man of the full squad (picked up or bought) for all four armies' infantry; weapon packages can be bought again until the squad is full; a Drop button for each weapon type a squad holds puts those weapons on the ground for any squad to pick up | 2026-12-01 | next | [squad-weapons.md](squad-weapons.md) |
| Replacement Depot, a new HQ upgrade for all four armies (150 manpower, 25 fuel, 45 s): squads short of soldiers near the HQ, inside a structure or vehicle too, are reinforced automatically, one soldier at a time, at the normal cost and time | 2026-12-01 | next | [base-reinforcement.md](base-reinforcement.md) |
| Squads inside a structure or vehicle can be reinforced wherever they could be reinforced outside, with the game's own Reinforce button, while the hold has room; the new soldiers take their places inside | 2026-12-01 | next | [base-reinforcement.md](base-reinforcement.md) |
| Five veterancy ranks instead of three. Each army keeps its way of earning them: the US and the Panzer Elite by combat (the Panzer Elite still choosing a path at each rank), the Wehrmacht by two more Kampfkraft purchases per group, the British only for their Lieutenant and Captain. Ranks 1 to 3 are stock; ranks 4 and 5 are new, harder to reach and strong, and show four and five marks above the heads (Panzer Elite: a fourth and fifth path mark); their buttons show five of the stock diamonds (Kampfkraft) and IV and V in the stock numerals (Panzer Elite paths) | 2026-11-26 | next | [veterancy.md](veterancy.md) |
| The Elite Mortar Section is offered only with the Infantry Company doctrine, one section at a time | 2026-11-26 | next | [elite-mortar.md](elite-mortar.md) |
| Engineers with the Structure Repair Kit (British: Expert Engineer) repair the HQ, bunker, machine-gun nest or converted house they hold; convertible houses take the HQ health settings | 2026-11-07 | 1.0.0 | [garrison-repair.md](garrison-repair.md) |
| US Elite Mortar Section at the Weapons Support Center: six men, 25-pounder shells, triple mortar range | 2026-11-03 | 1.0.0 | [elite-mortar.md](elite-mortar.md) |
| US and Wehrmacht snipers use 1 population instead of 4, campaign variants included | 2026-11-03 | 1.0.0 | [sniper-population.md](sniper-population.md) |

## Interface and presentation

| Change | Since | Release | Details |
| --- | --- | --- | --- |
| Every weapon the shops sell shows in the hands of every soldier who holds it: the Lee-Enfield sniper rifle and rifle grenade, the G43, the FG42 and the flamethrowers on every infantry soldier, campaign ones included, and the M1919, .50 cal and MG42 heavy machine guns carried and set up on their tripods, firing with muzzle flash, tracers and sound (stock: these showed only on a few soldiers, and the heavy machine guns vanished once set up and fired unseen) | 2026-12-02 | next | [held-weapon-models.md](held-weapon-models.md) |
| A squad holding a Boys anti-tank rifle, an M1919, a .50 cal or an MG42 heavy machine gun shows the weapon's icon in its panel (stock: the Boys rifle showed the BAD UI square in skirmish, the three machine guns none) | 2026-12-02 | next | [weapon-production.md](weapon-production.md#5-buttons-and-strings) |
| A soldier holding an M1919, .50 cal or MG42 heavy machine gun is animated as a heavy machine gun team's gunner: he carries it on the march, sets it up, kneels behind it with both hands on it and aims, fires, reloads and idles with the stock gunner's own animations, and lifts it again to move (it stood with the gun at its hip; until 2026-12-03 he knelt beside it, at a right angle, while firing); the gun he sets up is its team weapon's own, on its tripod with its belt | 2026-12-02 | next | [held-weapon-models.md](held-weapon-models.md#the-gunners-motion-tree) |
| A 15-second cinematic start-up intro of the hedgerow fighting: the AlynGame mark in embers, P-47s over the bocage, a squad under machine-gun fire, a Sherman breaking through a hedgerow, a Panzer IV firing, and the title over the advancing squad, with an orchestral score (it replaces the unreleased map-to-field intro of 2026-11-22) | 2026-11-27 | next | [intro.md](intro.md) |
| A redesigned Hedgefire title and AlynGame identity, the full Company of Heroes title and a new game icon | 2026-11-22 | next | [branding-runtime-fix.md](branding-runtime-fix.md) |
| The campaign-map artwork is back in the front end | 2026-11-21 | next | [branding-runtime-fix.md](branding-runtime-fix.md) |
| A start-up intro, the AlynGame mark and then the Hedgefire title, in place of the stock logos | 2026-11-14 | 1.0.0 | [intro.md](intro.md) |
| Daylight loading screens and main-menu art, three of each, changing at every launch, and the Hedgefire title | 2026-11-14 | 1.0.0 | [branding-runtime-fix.md](branding-runtime-fix.md) |
| The mouse-wheel zoom reaches 1.5 times further | 2026-11-07 | 1.0.0 | [camera-zoom.md](camera-zoom.md) |

## Distribution

| Change | Since | Release | Details |
| --- | --- | --- | --- |
| Hedgefire has its own executable, `HedgefireCOH.exe` in the game folder, built from the stock `RelicCOH.exe`: version 2.604, the three-minute disconnect grace, and eight option rows in the Skirmish and LAN lobby: the stock three and five for Hedgefire's options, in a lobby whose map information is made compact to fit them. The launcher installs it with the mod and starts it, as `Start-Mod.cmd` does; the stock `RelicCOH.exe` stays as it is | 2026-12-06 | next | [game-options.md](game-options.md) |
| Hedgefire runs on its own copy of the game's engine module, `Hedgefire\HedgefireMod.dll`, shipped with the mod; the stock `WW2Mod.dll` stays untouched | 2026-12-01 | next | [base-reinforcement.md](base-reinforcement.md) |
| A new launcher background: a Sherman with hedge-cutter prongs and an American squad breaking through a Normandy hedgerow, from the intro's world | 2026-11-27 | next | [hedgefire-design.md](hedgefire-design.md), section 6 |
| The launcher accepts the patched game 2.603.0.199, and its What's new card uses the full height | 2026-11-21 | 1.0.1 | [hedgefire-design.md](hedgefire-design.md), section 10 |
| The Hedgefire launcher: one installer, then updates and Play from one window | 2026-11-14 | 1.0.0 | [hedgefire-design.md](hedgefire-design.md), section 10; [release.md](release.md) |

## Outside the mod

| Change | Since | Details |
| --- | --- | --- |
| A multiplayer player whose connection goes silent gets three minutes to come back instead of about 12 seconds (configurable), and the game reports version 2.603. It patches `RelicCOH.exe`, so it applies to the original game and every mod; a standalone tool beside this kit | 2026-11-21 | `../_DisconnectTimeout/README.md` |

## Decided, not built yet

| Change | Decided | Details |
| --- | --- | --- |
| Special capabilities offered in the commander trees, as Blitzkrieg does; options added on request | 2026-11-26 | to be designed |
| A river multiplayer map | 2026-11-09 | [river-map-design.md](river-map-design.md) |

## Removed

| Change | In use | Why |
| --- | --- | --- |
| Longer range and sight: snipers x2 (range and sight), machine guns and infantry anti-tank launchers x1.5 (range, crew and carrier sight), tank and tank destroyer guns x2 and anti-tank guns x1.5 (range) | 2026-11-07 to 2026-11-26; the first three groups shipped in 1.0.0 | They were tests (user decision, 2026-11-26). The feature, its page and its tests are in Git history up to commit `d377837`; the engine facts it measured stay in [blitzkrieg-architecture.md](blitzkrieg-architecture.md) and [runtime-testing.md](runtime-testing.md) |
