# Tank Commander

Blitzkrieg's Tank Commander in Hedgefire: one man, made in a production building, who boards a tank and makes it
better. Asked for by the owner on 2026-12-16 in the Wehrmacht scene of the demo: "the tanks have a place for someone
to get in and give the tank an ability; I could not find in which building to get that person".

Status: **built 2026-12-16**, every army ([verification](#verification)); accepted by the owner on 2026-12-17, in the
Panzer Elite scene.

## What was missing

Blitzkrieg's tanks, copied on 2026-12-09 and 2026-12-10 ([blitzkrieg-vehicles.md](blitzkrieg-vehicles.md)), came with
their place for him (`hold_ext`, one squad of the type `hold_panzerkommandant`), but that feature took vehicles only,
and he is infantry: no building made him, so every copied tank showed an empty place nothing could fill.

## What he does

As in Blitzkrieg, whose four armies have the same man under different uniforms:

| | |
| --- | --- |
| Made in | US: the Barracks, with a Tank Depot. British: the Field Support truck, while a Command Tank lives. Wehrmacht: the Sturm Armory. Panzer Elite: the Kampfgruppe Kompanie, with a Panzer Artillerie Kommand or a Panzerjäger Kommand |
| Price | 220 manpower, 25 s, population 2; two at most on the field |
| Boards | every tank, tank destroyer and assault gun, and the transports; one per tank, 4 s to get in |
| Sight | the vehicle sees 15 m farther |
| Rank 1 | the main gun reloads in 0.85 of the time |
| Rank 2 | the main gun is 1.25 times as accurate |
| Rank 3 | the tank takes 0.85 of the damage |
| US only | the tank can call a howitzer strike (100 munitions, 90 m, Armor Company) |
| Learns | from what his tank kills, so that a new commander gives sight at once and the rest with time |

He gets out again by the Unload button, and lives when his tank is destroyed. Where the tank's model has an open
hatch (Cromwell, Firefly, Stuart, Tiger, King Tiger, Blitzkrieg's own), he stands in it.

## Design

- **The man** is copied, placed and scaled as the vehicles are: `crew_squads` of `config/blitzkrieg-vehicles.json`, in
  Blitzkrieg's building and cell, or the first free one where Hedgefire's panel holds that cell: the US Barracks 3
  (Blitzkrieg's 9 is the grenades' there), the Field Support truck 8 (5 the 4.2-inch mortar's), the Sturm Armory 10,
  the Kampfgruppe Kompanie 7 (5 the 120 mm mortar's). A building marked `crew_only` gives nothing else of that feature.
- **The stock scale** against the Wehrmacht's officer for all four armies, as Blitzkrieg gives the four one set of
  numbers: 60 s becomes 25 s, population 4 becomes 2; 220 manpower and 140 hit points stay.
- **The stock tanks get his place too** (`scripts/lib/tank-commander.js`, `config/tank-commander.json` `seats`):
  Blitzkrieg changed the stock vehicles themselves, and a Tiger called in by a doctrine would otherwise refuse the man a
  built one takes. 36 vehicles: Blitzkrieg's hold extension, or his hold type beside a transport's own.
- **Shared experience** (`sharing`, `army_sharing`): his ranks are what the tank gains, and the stock US and Wehrmacht
  tanks share no experience, so they get Blitzkrieg's share and radius. Every British and Panzer Elite vehicle already
  shares in its army's own way, and a squad has one kind of share: there he takes that kind, and Blitzkrieg's copies
  share as the army's stock tanks do. The British Command Tank and the Panzer Elite squads nearby therefore learn from
  the copies as from any stock tank, which they did not before.
- **He is an officer to the other layers**: he picks a weapon up, has ranks 4 and 5 (US, Wehrmacht, Panzer Elite) and
  is infantry to the lobby's Infantry only option.
- Left out, as for the teams: Blitzkrieg's retreat to an officer and its retreat points
  ([blitzkrieg-remaining.md](blitzkrieg-remaining.md)).

## Measured (2026-12-16)

- An action of his squad on the vehicle within 1 m (`squad_action_apply_ext`, and his ranks' `squad_actions`) reaches
  the tank he rides in, though `despawn_on_load` takes him off the field: a Panther's 7.38 s between shots became 6.25 s
  with him at rank 3 inside, the same with him standing beside it, and 7.38 s again once he walked away.
- The lists of what a stock building makes and what this layer adds may meet: the US Barracks makes the jeep, which
  Blitzkrieg's vehicles also place in the HQ, and the layer's `strip` took it out of the Barracks when the Barracks
  joined the layer. `strip(data, building)` now keeps what the stock building makes.

## Verification

`tank_commander`, for each army against the AI of the same army: his building makes two and no third, he boards a
copied and a stock tank and a transport, each sees 15 m farther and an enemy truck 42 m away comes into a stock tank's
view, he learns from its kill, gets out, boards again, survives its destruction, and at rank 3 the tank fires faster.
Red on the build before it (no such squad, run `20261216T203637Z`). Green on 2026-12-16: US
`20261216T211807Z` (37 checks), Wehrmacht `212039Z` (37), Panzer Elite `212311Z` (35), British `212539Z` (38), with no
fatal SCAR or AI error. The `--check` of every build that writes a changed file passes.

```text
python scripts/run-runtime-test.py tank_commander --race allies --enemy-race allies --game-option SLOC=1 --timeout 1200
```

Not covered in game: the US howitzer strike fired (its item reaches the tank, and the button needs the Armor Company),
and the button pressed by a player: the owner's manual scene. The regressions wait for the release.
