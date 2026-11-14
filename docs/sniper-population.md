# Sniper population cost

Requested behavior: one sniper uses **1 population instead of 4** in Hedgefire.
Base data: the installed original Tales of Valor 2.602 attribute archive.

The override changes `population_ext.personnel_pop` from `4.0` to `1.0` for:

| Side | Entity files under `ebps/races/` |
| --- | --- |
| US | `allies/soldiers/sniper.rgd`, `sniper_airborne.rgd`, `sniper_sp_m07.rgd` |
| Wehrmacht | `axis/soldiers/sniper.rgd`, `sniper_sp_m06.rgd`, `trun_sniper.rgd` |

The British campaign commando sniper already costs 1 and is inherited unchanged.
The Panzer Elite sniper-named halftrack is a vehicle and is outside this change.
Recruitment prices, upkeep fields, abilities, weapons, health and build times
remain unchanged. Original game and third-party mod files remain intact.

`scripts/set-sniper-population.js --write` creates the six source overrides;
`--check` verifies them. Each native RGD keeps its original byte layout. Only
the population float and the required data checksum change. The independent
RGD Suite parser verifies that every other attribute remains equal to vanilla.
Seven standard and campaign sniper squad loadouts were checked: each contains
one matching entity and therefore has an effective population of 1.
Evidence is in `reports/sniper-population-verification.json`.

The general reference validator emits 58 fallback warnings on these six vanilla
files and the same 58 warnings on the modified copies. Comparison found no new
issues; see `reports/sniper-reference-validation.json`. Original references were
preserved rather than rewritten for that validator.

## Runtime acceptance

These are data checks. The following engine tests remain pending:

- Skirmish: recruit one US sniper and one Wehrmacht sniper in separate matches;
  the used-population counter must increase by 1 for each recruit.
- Campaign: start fresh relevant US, Wehrmacht and Tales of Valor missions;
  verify the population change where their counters and sniper units are exposed.
- LAN: every participant uses the same Hedgefire files; verify lobby/match
  loading and a sniper's population in a fresh match.

Run `_Modding/Start-Mod.cmd` for the mod. A running match must be restarted to
load the changed attributes. Existing saves are not acceptance evidence.
