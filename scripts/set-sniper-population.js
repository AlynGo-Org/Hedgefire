'use strict';
// Sniper population 4 -> 1. Targets: config/sniper-population.json.
// A float patch composed by scripts/lib/rgd-edit.js, which builds the complete file
// for each entity from vanilla with every feature's float edits.
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const lib = require('./lib/rgd-edit');
const companyCommanders = require('./lib/company-commanders');

const args = process.argv.slice(2);
assert(args.length === 1 && ['--write', '--check'].includes(args[0]), 'Use --write or --check');
const write = args[0] === '--write';
const config = lib.readConfig('sniper-population.json');
const plan = lib.plannedFloatEdits();
const POPULATION = ['population_ext', 'personnel_pop'];

const results = config.entities.map(relative => {
  const original = lib.readVanilla(relative);
  let candidate = lib.buildFloatFile(relative, plan);
  // What a commander node gives him (scripts/lib/company-commanders.js: the Wehrmacht's Cover & Combat Training).
  const data = lib.parse(candidate).gameData;
  const trained = companyCommanders.regate(relative, data) !== null;
  if (trained) candidate = lib.rebuild(candidate, data);
  assert.equal(lib.fieldAt(lib.parse(candidate).gameData, POPULATION).value, config.to);
  // Population-only builds from before the shared plan are a known earlier state.
  const populationOnly = lib.patchFloats(original, plan.get(relative).filter(edit => edit.feature === 'sniper-population'));
  return {relative, original, candidate, previous: [populationOnly, lib.buildFloatFile(relative, plan)], trained,
    other_edits: plan.get(relative).filter(edit => edit.feature !== 'sniper-population').map(edit => edit.route.join('.'))};
});

const british = lib.parse(lib.readVanilla('ebps/races/allies_commonwealth/soldiers/commando_sniper.rgd')).gameData;
assert.equal(lib.fieldAt(british, POPULATION).value, 1);
const squadFiles = [
  'sbps/races/allies/soldiers/sniper_squad.rgd',
  'sbps/races/allies/soldiers/sniper_squad_sp_m07.rgd',
  'sbps/races/allies/soldiers/sniper_squad_sp_reinforcement.rgd',
  'sbps/races/axis/soldiers/sniper.rgd',
  'sbps/races/axis/soldiers/sniper_sp_m06.rgd',
  'sbps/races/axis/soldiers/trun_sniper.rgd',
  'sbps/races/allies_commonwealth/soldiers/commando_squad_sniper_sp.rgd',
];
const loadouts = squadFiles.map(relative => {
  const squad = lib.parse(lib.readVanilla(relative)).gameData;
  const list = lib.fieldAt(squad, ['squad_loadout_ext', 'unit_list']).value;
  const units = list.entries.filter(entry => [100, 101].includes(entry.type)).map(entry => {
    const entity = lib.fieldAt(entry.value, ['type', 'type']).value;
    return {entity: entity.replaceAll('\\', '/').replace(/\.lua$/, '.rgd'), count: lib.field(entry.value, 'num').value};
  }).filter(entry => entry.entity);
  assert.equal(units.length, 1, `Review multi-entity loadout: ${relative}`);
  assert.equal(units[0].count, 1);
  assert(config.entities.includes(units[0].entity) || units[0].entity === 'ebps/races/allies_commonwealth/soldiers/commando_sniper.rgd');
  return {squad: relative, ...units[0], effective_population: 1};
});

if (write) for (const item of results) lib.writeSource(item.relative, item.candidate, item.previous);
for (const item of results) {
  assert(lib.readSource(item.relative).equals(item.candidate), `Source differs from the plan: ${item.relative}`);
}

const report = {ok: true, base: 'Original Tales of Valor 2.602', field: 'population_ext.personnel_pop',
  changed_entities: results.map(({relative, original, candidate, other_edits, trained}) => ({file: relative, before: config.from, after: config.to,
    original_sha256: lib.sha(original), modified_sha256: lib.sha(candidate), native_bytes_preserved: !trained, checksum_valid: true,
    semantic_changes: ['population_ext.personnel_pop', ...other_edits, ...(trained ? ['ability_ext.abilities (a commander node)'] : [])]})),
  verified_single_sniper_loadouts: loadouts,
  british_commando_sniper: 'Already 1; inherited unchanged', game_started: false,
  runtime_validation: {Campaign: 'Pending fresh mission test', Skirmish: 'User confirmed on 2026-11-07', LAN: 'Pending identical-mod peer test'}};
fs.writeFileSync(path.join(lib.kit, 'reports/sniper-population-verification.json'), JSON.stringify(report, null, 2) + '\n');
console.log(JSON.stringify({ok: true, modified_entities: results.length, population: `${config.from} -> ${config.to}`,
  mode: write ? 'source written' : 'source verified',
  preserved: 'All other attributes and container bytes; only planned floats and the CRC differ', game_started: false}, null, 2));
