# Hedgefire Elite Mortar Section

Revision 2 adds a separate US mortar section using existing original
Tales of Valor 2.602 models, weapons and effects. It is produced at the
**Weapons Support Center** alongside the stock sniper, HMG and mortar.
Revision 3 (user decisions, 2026-11-26) offers it only with the **Infantry Company** doctrine
and **one section at a time** ([Recruitment rules](#recruitment-rules)). Its English name is
**Hedgefire Elite Mortar Section**. Its custom portrait icon keeps the original
olive/brown style with the native mortar-shell glyph and a small helmet star. The master,
exact generation prompt and native-size preview are in `design/elite-mortar-icon-v3/`.

The user reported that icon revision 2 appeared upside down and stylistically
different from its neighbors in the live Weapons Support Center. Revision 3 edits
the original mortar portrait, retaining its pose, painted palette, framing and
upper-left shell glyph, with subtle helmet netting and a small veteran star.
Both DXTC export and preview decoding now account for CoH's bottom-up texture
storage. The stock mortar glyph provides an independent orientation regression
fixture. The old v2 previews remain as historical evidence. Current icon update
status is recorded in `reports/elite-mortar-icon-update.json`.

## UI resource family, revision 4

The next user screenshot showed a magenta selection portrait, a magenta world
badge and a blank squad-tracker symbol. The custom `icon_name` had only its
production-button texture. CoH also resolves a portrait and a symbol using the
same basename; those companion files were missing.

| UI use | Custom file under `Data/art/ui/ingame/` | Native dimensions |
| --- | --- | --- |
| Production button | `units/unit_hedgefire_elite_mortar.rgt` | 64 x 64 |
| Selection portrait | `portraits/unit_hedgefire_elite_mortar_portrait.rgt` | 104 x 72 |
| World badge and squad tracker | `symbols/unit_hedgefire_elite_mortar_symbol.rgt` | 36 x 36 |

The button retains the custom native-style revision 3 artwork and calibrated
orientation. The two companion files are exact copies of the original mortar's
portrait and symbol under the custom basename. The squad uses the original
`mortar` selection group and `allied` badge style; v1's unnecessary custom group
is removed. This completes the original UI resource family while keeping the
unit's existing English name.

The exporter now writes all three files. Validation resolves the family from
the actual SBPS `icon_name`, verifies paths, native dimensions and checksums, and
checks the native bytes for borrowed resources. This prevents the earlier
build-icon-only validation from overlooking missing UI companions. Runtime
confirmation of all four UI surfaces still requires a fresh match.

## Runtime feedback and fixes

The user's v1 screenshot showed a missing-model cube on the officer. They also
reported that casualties could not be replaced above three members and requested
a distinct icon and less excessive, matched shell FX. The earlier data checks
passed despite those problems. Commit `287bc63` preserves that version and its
limited checks.

Revision 2 restores the native officer animator ABP, raises the mortar prop's
crew ceiling from three to six as well as retaining six SBPS human slots, and
uses one 25-pounder donor for both damage and impact FX. Revised engine rendering
and reinforcement still need confirmation in a fresh match.

## Composition and equipment

The squad contains six humans and one synchronized mortar prop. The prop is
equipment, not a seventh soldier. Loadout maxima preserve the same composition
when reinforcing:

| Members | Base and appearance | Personal weapon |
| --- | --- | --- |
| 3 crew | US Rangers, native elite infantry defenses and 65 HP each | Ranger M1 Garand |
| 1 escort | US Ranger, 65 HP | M1918 BAR |
| 1 escort | US Ranger, 65 HP | Thompson SMG |
| 1 officer | Ranger combat template, existing US Officer model, 65 HP | Thompson SMG |

The officer carries a copy of the original passive US leadership ability with
its radius reduced to 12. It halves received suppression and multiplies sight
by 1.25 for nearby allied infantry. Its native effects end with the officer.
This is an ordinary reinforceable officer slot, not a campaign hero with story
scripts or inherited air strikes. The native mortar crew roles, setup, movement,
retreat and faction capture-squad choices are retained. The team-weapon crew
ceiling is now six instead of three. Crew animations
and the engine's role assignment still require runtime testing.

The earlier claim that `Officer_Lieutenant` was unavailable was incorrect:
`Officer_Lieutenant.abp` exists and connects the officer mesh to shared motion
trees and weapons. V1 used the mesh-folder name `Officer` as an animator, which
lacks that root ABP. Revision 2 restores the native
`Races/Allies/Soldiers/Officer_Lieutenant` animator. Validation now resolves five
ABP files and 61 dependency links, including mortar and Thompson resources.
No new character meshes or animations were created.

## Heavy weapon

| Property | Revision 2 setting |
| --- | --- |
| Standard mortar maximum range | 75 |
| Custom automatic, HE barrage and smoke range | 225, exactly three times the originals |
| Minimum range | 15 |
| HE base damage | 125, copied from the native 25-pounder; reduced from v1's 200 |
| Actual HE blast radius | 7, copied from the same 25-pounder donor |
| HE target modifiers, penetration, area falloff and criticals | Existing 25-pounder tables |
| HE impact visuals | The same 25-pounder's `shell_artillery` effects |
| Projectile and firing behavior | Existing high-arc US mortar shell and mortar mechanisms |
| Automatic cooldown | 8 to 10 seconds, plus native firing/aim time |
| HE barrage | Four shells, 35 munitions, 45-second recharge |
| Barrage cooldown between shots | 2.5 to 3 seconds, plus native firing/aim time |
| Smoke | Existing smoke effect and shell behavior, with range increased to 225 |

Damage and effects now come from one native weapon. V1's excessive `rocket_V1`
visuals have been removed from both custom HE weapons. Displayed 125 damage is
before target modifiers and area falloff. Native artillery friendly fire remains
enabled. Extended weapon range does not reveal the map: use
friendly spotting or the native ground-targeted barrage.

## Price and production

Initial loadout totals are **600 manpower, 60 munitions, no fuel, 12 population**
and **75 seconds**. Each human contributes 100 manpower, 10 munitions, 2 population
and 12.5 seconds. The mortar prop has no separate resource/population cost.
Reinforcement costs 50% of a member's price: 50 manpower and 5 munitions, taking
12.5 seconds before external modifiers.

This is a deliberately expensive, powerful mobile artillery squad. Its artillery
damage, five Ranger bodies, officer support, upgraded small arms and threefold
range justify a much higher price than the stock mortar. These are initial
design estimates; match balance has not been playtested.

The building's previously empty `squad_04` entry produces the new squad. Its UI
position is 4; inspection found position 3 occupied by the stock sniper. The
existing three build options and all other building attributes are preserved.
The stock mortar, Rangers, officer prototypes and artillery are inherited
without global changes. The earlier sniper population edits remain present.

## Recruitment rules

Two requirements in free slots of the squad's `squad_requirement_ext.requirement_table`, both
following stock precedents:

| Rule | Requirement | Stock precedent |
| --- | --- | --- |
| Only with the Infantry Company doctrine | `required_2`: `required_player_upgrade` on `upgrade\allied_infantry.lua` (the lock upgrade of `commander_tree/allied_infantry_tree`), `usage_and_display`, so the button is hidden without it | The M18 Hellcat's button, shown only after its upgrade; the 105mm howitzer, built only with the Infantry Company |
| One section at a time | `required_3`: `required_squad` with `max_squad_cap` 1 on the section itself, `usage`, so the button stays visible but disabled while one exists; its tooltip reason is "Only one Elite Mortar Section at a time." | The Wehrmacht officer squad |

Measured in game (`elite_mortar_recruitment`, run `20261126T210456Z`, 6 checks, screenshots
looked at): without a doctrine the Weapons Support Center shows three buttons and an empty
fourth slot; with the Infantry Company upgrade the section's button appears in slot 4; with one
section on the field it is greyed out; with the section gone it is enabled again. The case grants
the doctrine with `Cmd_InstantUpgrade`; choosing it from the commander tree in a real match is
left to a person.

## Editing and verification

`config/elite-mortar.json` records the initial balance settings.
`scripts/build-elite-mortar.js` creates 13 RGD files and 17 English UCS strings.
It checks for independently modified outputs before overwriting them and keeps
the native RGD header/chunk metadata while rebuilding the attribute payload.
Keep a snapshot before rebuilding. Run from `_Modding`:

```powershell
node .\scripts\build-elite-mortar.js
.\tools\art-venv\Scripts\python.exe .\scripts\export-elite-mortar-icon.py
node .\scripts\verify-elite-mortar.js
python .\scripts\verify-elite-mortar-art.py
node .\scripts\set-sniper-population.js --check
python .\scripts\manage.py deploy
python .\scripts\manage.py check
```

The verifier checks recruitment, the doctrine and one-at-a-time requirements, a free UI position, six-member limits in both
the squad loadout and mortar prop, prices, hardpoints, all three ranges, the
complete 25-pounder tables and matching FX donor, leadership, the custom icon
path, 30 blueprint references, RGD CRCs and English string resolution. Art checks
resolve the actual ABP graph. The icon exporter preserves native 64x64 DXT5 and
alpha, clears invisible RGB before compression and compares decoded pixels.
These are data and asset
checks, not proof of engine behavior.

## Runtime acceptance still required

- **Skirmish:** select US, choose the Infantry Company in the commander tree, construct a Weapons
  Support Center and recruit the new option. Check the six soldiers, officer model, resource/population counters,
  production time, reinforcement after each role's death, and retreat.
- Fire automatically with allied spotting and use HE barrage at up to 225
  range. Confirm four shells, the 35-munition charge, cooldown, mortar animations
  and the smaller artillery impacts. Check the new icon and smoke separately,
  and confirm leadership ends after the
  officer dies. Test abandonment/recapture separately; captured equipment uses
  the original faction capture-squad rules rather than recreating elite escorts.
- **Campaign:** start fresh US missions that permit the Weapons Support Center.
  Mission scripts may restrict recruitment or replace the building's build menu.
  No mission unlock scripts or old saves were changed.
- **LAN:** every peer must have identical game/mod files. Check a lobby and new
  match, recruitment, firing and resource synchronization. No LAN compatibility
  claim is based solely on successful data checks.

Start the installed mod through `Start-Mod.cmd`. The build/deploy tools do not
launch the game, and deployment refuses to write while CoH is running.
