# Unit voices

In every match a unit speaks with the voice of its own army. Until 2026-12-26 no soldier said a word in any Hedgefire match, and since
the armies of a side share units, many would have been mute or spoken with the other army's accent even so.

## What was wrong

Two faults, one behind the other. The owner heard the first in Stonewall on 2026-12-26: shots and nothing else, "no soldiers' voices, no
warnings".

1. **The speech was never loaded.** A module names the caches its sounds come from; `Hedgefire.module` did not name the one that holds the
   speech (`SpeechManagerCoH.cache`), so that the game found no spoken file at all. The stock modules name it. Every match of Hedgefire was
   mute from the start, 1.0.0 and 1.0.1 included. Now the module names it.
2. **The engine takes the army from the player, not from the unit.** A unit's blueprint gives it a voice code of two letters (`cd`, a
   Commando). The engine looks the code up in the list of the *player's* army (`Data/game/speechtuning.lua`, `characters`) and puts that army's
   letter and folder before the name of the file. A British Commando under a US player asked for the US Commando, which does not exist:
   silence. Where both armies know a code, the unit spoke with the wrong accent.

## How it works now

A voice code may carry a third letter that names its army, the letter that army's files begin with (`speech_code` of its blueprint: `l` the US
Army, `x` the Wehrmacht, `c` the British Army, `p` the Panzer Elite). `cdc` is the British Commando for whoever commands him.

- **With the letter**, the engine module looks the code up in the list of the army named, and builds the file's name from it.
- **Without it**, a code belongs to the player's army as before. When that army does not know it and the other army of the side does, the
  module writes the letter into the code where the game keeps it, for the rest of the run. So the units that armies share in a normal match
  (the Wehrmacht's mortar half-tracks, a captured gun's crew) speak too, without a change to their files.
- Stonewall's units get the letter in their files (`scripts/build-stonewall.js`, `voiceOf`): both armies of a side know many codes, and there
  each unit is to keep its own army's voice.
- The Canadians had no voice of their own in the stock lists. `speechtuning.lua` gives them the British soldiers' (`gc1`).

## Files

| File | Holds |
| --- | --- |
| `scripts/templates/unit-voices.asm` | the engine module's part: the army of a letter, the lookup by the unit's army, the file's letter and folder, the codes' numbers |
| `config/engine-patch.json` | its places in `WW2Mod.dll`: 0x1014784C, 0x10147AFF, 0x10147B50, 0x1018027D, 0x10180377, 0x1014B29A, 0x10180AE2 |
| `scripts/build-unit-voices.js [--write, --check]`, `scripts/lib/unit-voices.js` | `Data/game/speechtuning.lua`, the stock file with one line more; which army knows which code |
| `mod/Hedgefire.module` | names the speech cache |

A code that no army of its side knows is an error of the Stonewall build. In the game such a one is told in the warnings log
("Missing character code").

## Proof

`stonewall_voices` puts every unit a Stonewall headquarters sells on the map, selects it, and reads the game's log for codes without a voice, with
the sound on. With the stock lookup the log named the missing codes and the levels of the sound stayed flat.

`stonewall_warnings` lets one thing after another happen far from the camera, with music and effects turned off, so that whatever sounds is speech. The
game's own sound was recorded (Windows gives the sound of one process alone) and turned into text by a speech recogniser.

| Run | What it showed |
| --- | --- |
| `20261226T121509Z` | red: "Missing character code gs/hv" and others for the US Army's British units |
| `20261226T122539Z`, `T171645Z` | green: all 66 units of the US headquarters answered (Boucamps), the sound several times louder while they do |
| `20261226T171934Z` | the same for the Wehrmacht's 66 (Dawnville) |
| `20261226T174240Z`, `T174615Z` | US on Urban Battle: "Build it or blow it, it's all the same to us" as the bought engineers come out, "Engineers gettin' the piss pounded out of us!" as tanks shoot at them, "Engineer unit lost", "Got hostiles in the compound. Base is under attack" five seconds after the first shot at the headquarters |
| `20261226T174925Z` | Wehrmacht on Central Island: "Ready, Pioneers!", "Base is taking fire!" |
| `20261226T181248Z`, `T181755Z` | the whole case green, for the US on Urban Battle and the Wehrmacht on The Castle War, no unit without its voice in either log; no recording, because Windows' sound service on the test PC had stopped at 20:00 |
| `20261226T175832Z` | two LAN clients on one PC with sound on (`--lan plain --stonewall --sound`), no missing voice in either log, in step to the end |
| `20261230T071730Z`, `T072453Z` | post-reboot process recordings of US Engineers on Urban Battle and Wehrmacht Pioneers on Castle War. The selected squad answered selection, Stop and Retreat, and the headquarters warning played. Six checks passed in each game. |
| `20261230T074732Z` | Central Island, third US HQ purchase. The British Infantry Section answered and the base warning sounded. The separate target squad survived the timed tank attack. |
| `20261230T075434Z` | Dawnville, third German HQ purchase. Panzer Grenadiers arrived and all six gameplay checks passed. The post-mixer recording was silent during the match. |
| `20261230T141011Z` | Central Island retest, nine checks passed. Two tanks flanked the actual target and destroyed it in 7.25 s. A speech-only meter showed activity during the attack and after the loss. This verifies timing only. |
| `20261230T193530Z` | Dawnville retest, eight checks passed, no missing code. The Panzer Grenadiers were selected at 59.13 s and ordered to stop and retreat at 64.13 and 69.13. Their speech-only session had activity at 60.18, 65.33 and 70.42 s. Further activity followed the HQ attack, squad attack and loss. The muted meter cannot identify the words. |

Use `--part partner` with `stonewall_warnings` to exercise the other army in each headquarters. A clean speech log and a successful
purchase do not by themselves prove audibility. A local two-client test also leaves the two-physical-machine check open.
