# Five-star veterancy build plan

Execute with the `running-a-plan` skill, end to end in one run. Steps use checkbox syntax.

**Goal:** five veterancy ranks for the US, Wehrmacht, Panzer Elite and the British officers, as
approved by the user on 2026-11-26.

**Spec:** [`../veterancy.md`](../veterancy.md) (approved proposal). The spec wins over this plan.

**Corrected after the run (2026-11-27):** this plan kept rank 3's art above the heads at ranks 4 and
5 ("Rules the build applies", Task 1); the user corrected it, and ranks 4 and 5 now show four and
five marks there, Panzer Elite squads a fourth and fifth path mark (`../veterancy.md`, rulings 1,
7 and 15).

**Architecture:** one build script, `scripts/build-veterancy.js` (`--write` / `--check`), reads
`config/veterancy.json` and the stock attribute data and writes every changed squad, the new
Wehrmacht and Panzer Elite upgrades, the Kampfkraft Center, and the English strings into
`workspace/Hedgefire/`. Icons: Codex masters under `design/hedgefire/veterancy/`, exported to native
RGT by `scripts/export-veterancy-icons.py`. In-game proof: probes, then one harness case per army.

## Execution protocol

No checkpoints. No gated action is planned (no push, no release, no merge into a protected
branch; `_Modding` commits go on `main` by the user's decision of 2026-11-07). The icons are
reviewed by the agent, as the user asked ("review the design yourself until you approve it").

## Global constraints

- Base: stock Tales of Valor 2.602 data in `reference/vanilla/Data/attrib`. Ranks 1 to 3 stay
  byte-for-byte as stock in meaning: the build adds ranks 4 and 5 and never edits ranks 1 to 3.
- Every file the build writes decodes to stock plus exactly the planned additions (check mode).
- No Blitzkrieg file is copied; Blitzkrieg is a precedent only.
- New strings live in a new `veterancy` range of `scripts/lib/localization.js`.
- English only in files; the user is answered in Persian.
- Every gameplay behaviour is proven by an in-game case before it is reported; then `--boots 20`.
- `docs/changes.md`, `docs/veterancy.md` and `README.md` are updated in the commit that builds it.

## Rules the build applies

- **Squads:** every `sbps/races/allies/**`, `axis/**` and `axis_panzer_elite/**` squad with three
  stock ranks and a non-zero rank-3 threshold, campaign variants included; from
  `allies_commonwealth`, only `soldiers/lieutenant` and `soldiers/captain`.
- **Thresholds:** combat armies: rank 4 = r3 + 2 (r3 - r2), rank 5 = rank 4 + 4 (r3 - r2)
  (Riflemen 64 / 128, Sherman 60 / 108). Wehrmacht: r3 + 1000 and r3 + 2000 (4000 / 5000).
- **Rank entries 4 and 5:** cloned from the squad's rank 3 (icons, decorators, flags), with the new
  threshold and the unit kind's actions. `icon_name` keeps rank 3's texture if the probe shows it
  is the above-head art; the panel and kicker fields take the new textures.
- **Unit kind** by sbps path, first match wins: snipers (`sniper`, not halftracks); machine-gun
  teams (`machine_gun`, `mg_`); mortars and artillery (`mortar`, `howitzer`, `nebelwerfer`,
  `calliope`, `hummel`, `priest`, `stuka`); anti-tank guns (`57mm`, `pak`, `88`, `marder`,
  `250_10`, `geschutzwagen`, `at_gun`); tanks and tank destroyers (tank and destroyer blueprints:
  `sherman`, `pershing`, `m10`, `m18`, `panzer_iv`, `panther`, `tiger`, `stug`, `hetzer`,
  `jagdpanther`, `hotchkiss`, `ostwind`, `wirblewind`, `crocodile`); other `vehicles/` squads are
  light vehicles; other `soldiers/` squads are line infantry; the two British officers are
  officers. The build writes the resulting list to `reports/veterancy-build.json` for review.
- **Bonuses:** the spec's table. Weapon modifiers target `hardpoint_01` (the main weapon, as the
  stock ranks do). "Twice / 1.5 times the stock range or sight" is a target: the rank-5 factor is
  the target divided by the value after ranks 1 to 4 (stock ranks add sniper range x1.15, sniper
  sight x1.2, MG42 sight +15 and similar). Barrage abilities: `ability_recharge_time` addition of
  -30 % of each barrage ability's own recharge, per ability the squad's entities own.
- **Wehrmacht:** `upgrade/axis/hedgefire_veteran_<group>_4` and `_5` for infantry, support, vehicle
  and tank, cloned from `veteran_<group>_3` (its filters and +1000 experience), costs and times from
  the spec, each requiring the previous level (`required_player_upgrade`, `usage_and_display`),
  listed in free slots `upgrade_13` to `upgrade_20` of `ebps/races/axis/buildings/quarter_master`.
  Button icons: new research icons if the stock ones show a level count, else the level-3 icon.
- **Panzer Elite:** `upgrade/axis_pe/hedgefire_vet_<infantry|vehicle>_<offensive|defensive>_4` and
  `_5`, cloned from level 3 with each bonus 1.5 times as large (x1.15 -> x1.225, x0.9 -> x0.85),
  requiring rank 4 or 5 and not the opposite path of the same level, listed in each Panzer Elite
  squad's `squad_upgrade_ext.upgrades` beside levels 1 to 3; rank 5 also carries the unit kind's
  Legend signature.
- **British officers:** rank 4: damage taken x0.85, accuracy taken x0.85; rank 5: a
  `modify_resources` action (cloned from the Lieutenant's rank 3) giving 100 manpower and 50
  munitions once, and damage taken x0.9.

## Review focus

1. A squad that already owns a rank-3 range or sight bonus (US sniper, MG42, T17, Volksgrenadier):
   rank 5 must land on the target value, not overshoot it.
2. A Panzer Elite squad must be able to choose a level-4 path only at rank 4, one path per level.
3. A Wehrmacht unit built after the level-5 purchase must start at rank 5, as stock units do after
   level 3.
4. A five-star infantry squad must reinforce to one more soldier, and losing members must not
   break its loadout.
5. The rank-up message and the unit panel at ranks 4 and 5 must show the new icons, and the
   above-head indicator must look as at rank 3.

---

### Task 1: Probes for the engine facts the build relies on

**Files:** `tests/runtime/cases/probe_veterancy_ranks.scar`; a temporary hand-built rank-4/5 entry on
the US Riflemen (the Task 2 build later replaces it).

- [x] Write the probe: spawn Riflemen; raise experience with `Squad_IncreaseVeterancyExperience`;
      log `Squad_GetVeterancyRank` after each threshold; at rank 5 log the squad size limit
      (reinforce after losing a man), health and sight; capture the unit panel and the rank-up
      message at ranks 3, 4 and 5 with the panel selected.
- [x] Run it, look at the screenshots, record which texture field shows above heads, on the panel
      and in the message, and whether `max_squad_size` +1 in a rank's `squad_actions` works.
- [x] Record the facts in `docs/blitzkrieg-architecture.md` (Measured in game) and rule on any
      failed fact (for example, no extra soldier: replace it with health +25 % and record why).

### Task 2: Configuration and build script

**Files:** `config/veterancy.json`, `scripts/build-veterancy.js`, `scripts/lib/localization.js`
(new range `veterancy`), outputs under `workspace/Hedgefire/DataAttrib/attrib/` and the UCS file,
`reports/veterancy-build.json`.

- [x] Configuration: unit-kind patterns, bonus tables, threshold rule, Wehrmacht costs, Panzer
      Elite scale, officer bonuses, icon names, string ids.
- [x] Check mode first: it must fail while the outputs are missing.
- [x] Build: ranks 4 and 5 on every squad of the rules; Wehrmacht upgrades and the Kampfkraft
      Center; Panzer Elite path upgrades and squad lists; officers; strings.
- [x] Check mode passes: each output decodes to stock plus the planned additions; references
      resolve; the kind list is in the report.
- [x] Commit.

### Task 3: Rank icons with Codex

**Files:** `design/hedgefire/veterancy/` (masters, prompts), `scripts/export-veterancy-icons.py`,
`workspace/Hedgefire/Data/art/ui/ingame/odds/*.rgt` (and research icons if needed),
`reports/veterancy-icons.json`.

- [x] For each family, give Codex (`codex-imagegen` skill) the stock ranks 1 to 3 as reference
      images and ask for ranks 4 and 5 in the same family; review at native size beside 1 to 3;
      repeat until right.
- [x] Export to RGT in the stock format and size of the family; verify decoded pixels.
- [x] Commit.

### Task 4: In-game cases per army

**Files:** `tests/runtime/cases/veterancy_five_ranks.scar`.

- [x] Per army (`--race allies`, `axis`, `axis_panzer_elite`, `allies_commonwealth`): a squad of
      each kind reaches ranks 4 and 5 at the planned experience (Wehrmacht: by `Cmd_InstantUpgrade`
      of levels 4 and 5, and a squad built afterwards starts at rank 5); measured bonuses (health,
      sight, squad size, range through a hit beyond the old reach in a clear lane); Panzer Elite
      path buttons at rank 4; officer resource gift; screenshots of panel and message looked at.
- [x] `--boots 20`.
- [x] Commit.

### Task 5: Documents

- [x] `docs/veterancy.md` becomes the feature page (built, measured, limits), `docs/changes.md`
      moves the feature from "Decided" to "Gameplay", `README.md` mentions it.
- [x] Commit; report once to the user (Persian), with every ruling.
