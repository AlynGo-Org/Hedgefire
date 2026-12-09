# Blitzkrieg Vehicles (US) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use `running-a-plan` to implement this plan. Run every
> task to the end in one go; the Execution protocol below is the complete list of stops. Steps use
> checkbox (`- [ ]`) syntax for tracking. Do NOT use superpowers:executing-plans or
> superpowers:subagent-driven-development — both are banned (global rules §9, §10).

**Goal:** Blitzkrieg's US vehicles in Hedgefire's US Motor Pool, Tank Depot and HQ, as Blitzkrieg places
and gates them (the owner's decisions of 2026-12-09), self-contained and on the stock scale.

**Architecture:** An inventory script reads Blitzkrieg's US buildings into `config/blitzkrieg-vehicles.json`.
A build (`scripts/build-blitzkrieg-vehicles.js`) copies each squad with every Blitzkrieg-only file it
names, by the copier the team weapons use (taken out of `scripts/lib/blitzkrieg-team.js` into
`scripts/lib/blitzkrieg-copy.js`), maps its gates, scales its numbers to a stock reference and applies the
squad layers. A building layer (`scripts/lib/blitzkrieg-vehicles.js`) puts the squads, Blitzkrieg's
submenu ability and the copied research into each building, applied by the build that writes it.

**Tech Stack:** RGD data builds in Node (`scripts/lib/rgd-edit.js`), the art copier in Python
(`scripts/copy-blitzkrieg-art.py`), the runtime harness.

**Spec:** [docs/blitzkrieg-vehicles.md](../blitzkrieg-vehicles.md): Decisions (2026-12-07, 2026-12-09),
Measured, Design (2026-12-09), the proposed inventory's US rows.

## Execution protocol

Run every task and every step to the end without stopping. Do not report between tasks and do not ask
whether to continue. There is no checkpoint inside this plan: the owner sees the US vehicles in the
manual scenes at the end of the requests of 2026-12-07; the British, Wehrmacht and Panzer Elite follow
in plans of their own, on this one's machinery.

Everything else is a ruling: decide it with the spec as the authority, record it in the Run record at
the end of this plan, keep going.

## Global constraints

- Read before acting: `AGENTS.md`, `README.md`, [blitzkrieg-vehicles.md](../blitzkrieg-vehicles.md),
  [blitzkrieg-architecture.md](../blitzkrieg-architecture.md) (Copying from Blitzkrieg, Rules for future
  features), [blitzkrieg-weapons.md](../blitzkrieg-weapons.md) (Copies, Team weapons, the scale),
  [weapon-production.md](../weapon-production.md) (team buildings), [runtime-testing.md](../runtime-testing.md).
- Never reference a file under the game's `Blitzkrieg\` folder at run time; read `reference/blitzkrieg`
  (patch layer first) at build time only. `scripts/check-blitzkrieg-references.js` must pass.
- Never build, deploy or start a test while a game runs; never write the workspace while a test runs.
- Every chat message to the owner is Persian; every file, comment and commit is English.
- Commits go on `main`, staged by name (never Codex's `scripts/xvidff.*`); `check-identity.py --tracked
  --git` prints `clean`; `docs/changes.md` in the same commit as the behaviour.
- Every gameplay change passes an in-game case seen failing first.
- Towed guns stay out (row 2's teams). `build-blitzkrieg-weapons.js --check` stays green after the
  copier is shared: its output does not change by a byte.

## Review focus

1. A vehicle whose gate names Blitzkrieg-only state that is neither research nor a commander node must
   not stay hidden forever: it is listed in the report with its requirement made `required_none`.
2. Two squads on one cell and page of a building: the build fails, naming them.
3. A copied file whose path a stock file has (Blitzkrieg's own version of a stock vehicle): the copy goes
   under the stock prefix and every reference follows; the stock vehicle keeps its stock behaviour.
4. A vehicle whose reference is missing from either game: the build fails rather than leaving numbers
   unscaled.
5. The Company Commanders off option: no doctrine upgrade is granted, so each cell shows its
   no-doctrine vehicle; the case checks one such pair (the M16 and the M15A1).

### Task 1: Inventory

- [ ] `scripts/inventory-blitzkrieg-vehicles.js` (`--write`/`--check`): for each building of config
  `buildings` (US: `motorpool`, `2nd_motorpool`, `hq`), Blitzkrieg's production list against
  Hedgefire's (the mod source, else stock); each squad Blitzkrieg adds that is no towed gun: its file,
  cell (`squad_ui_ext.ui_group_position`), page (the `display` requirement on the submenu marker) and
  requirements (kind, upgrade, presence); the research those name and where Blitzkrieg sells it (the
  building's upgrade table). Writes `config/blitzkrieg-vehicles.json` `inventory`; the hand-set parts
  (`reference` per squad, rulings) live beside it and are checked, not written.
- [ ] Set each US squad's `reference` (a stock vehicle squad held by both games, of its class) and the
  doctrine of each Blitzkrieg commander node the gates name (`allied_armor_20` to `allied_armor`).

### Task 2: The shared copier

- [ ] Move `copy`, `kindOf`, `dropGates`, the string and reference handling out of `planTeams` into
  `scripts/lib/blitzkrieg-copy.js` (`createCopier(context, options)`), the gate policy an option
  (`gate(entry, named)` returning keep, replace or none). `planTeams` uses it with today's policy.
- [ ] `node scripts/build-blitzkrieg-weapons.js --check`: green, the report unchanged.

### Task 3: The vehicles build

- [ ] `scripts/build-blitzkrieg-vehicles.js --write/--check`: per inventory squad, the copy with the
  owner's gate policy (stock upgrade kept; commander node to its doctrine; research to its copy; other
  Blitzkrieg-only state `required_none`, listed); the scale of item 5 of the design (entity and weapon
  numbers against the reference, by role); the squad layers (as `applyLayers` for the teams); strings
  (feature `blitzkrieg-vehicles` in `scripts/lib/localization.js`); the report
  `reports/blitzkrieg-vehicles-verification.json`.
- [ ] Art: the vehicles' models and icons in `config/blitzkrieg-copies.json` `art`, copied by
  `scripts/copy-blitzkrieg-art.py`; `scripts/check-blitzkrieg-references.js` green.

### Task 4: The building layer

- [ ] `scripts/lib/blitzkrieg-vehicles.js` `apply(relative, data)`: the squads into the production list,
  the submenu ability and marker, the research into the upgrade table; the layout of design item 4;
  applied by `build-weapon-production.js` (Motor Pool), the HQ's writer, and the vehicles build (Tank
  Depot); `--check` of each verifies it.

### Task 5: In game

- [ ] Case `tests/runtime/cases/blitzkrieg_vehicles.scar` (US): per vehicle, gates granted by script,
  built in its building's queue, out, 20 m driven, main gun fired at a target; the numbers against the
  scale; the pages captured with the submenu toggled by `Cmd_Ability`; red on the deployment before.
- [ ] Build, check everything (`run-all-checks`), deploy, green; look at the captures; the game's
  warnings log free of new missing models, textures, sounds.
- [ ] Regressions: `blitzkrieg_teams` and `weapon_production_pages` (US), `base_reinforcement_hq` (US),
  the boots.

### Task 6: Docs and commit

- [ ] `docs/blitzkrieg-vehicles.md` (as built, verification), `docs/changes.md`, `docs/roadmap.md` row
  5, the weapon production and base reinforcement docs where their buildings gained the layer; commit.

## Run record

Rulings and results, in the order made.
