'use strict';
// Crew population (docs/crew-population.md): a weapon its crew serves, bought, built or captured, takes as much of the
// population cap as it has men. Settings: config/crew-population.json; the layer: scripts/lib/crew-population.js.
//
//   node scripts/build-crew-population.js --write   write this build's files and the report
//   node scripts/build-crew-population.js --check   verify the mod source
//
// Writes the stock team weapons, crewmen and emplacements that no other build writes (those take the layer in their
// own build; a gun a commander node opens also takes its node, scripts/lib/company-commanders.js), the free copy of a
// crewman that an Axis HQ's starting guns keep, and
// reports/crew-population-verification.json. --check also walks every squad of the stock data and the mod source whose
// loadout holds a team weapon: its population is the number of its men, with the emplacement it comes with; the
// listed free squads take none.
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const lib = require('./lib/rgd-edit');
const layer = require('./lib/crew-population');
const companyCommanders = require('./lib/company-commanders');

const args = process.argv.slice(2);
assert(args.length === 1 && ['--write', '--check'].includes(args[0]), 'Use --write or --check');
const write = args[0] === '--write';
const {config} = layer;
const REPORT = path.join(lib.kit, 'reports/crew-population-verification.json');
const previous = fs.existsSync(REPORT) ? JSON.parse(fs.readFileSync(REPORT, 'utf8')) : null;
const previousFiles = new Map((previous?.files ?? []).map(item => [item.file, item.sha256]));
const walk = folder => fs.existsSync(folder) ? fs.readdirSync(folder, {withFileTypes: true}).flatMap(entry =>
  entry.isDirectory() ? walk(path.join(folder, entry.name)) : entry.name.endsWith('.rgd') ? [path.join(folder, entry.name)] : []) : [];
const list = folder => [...new Set([lib.vanilla, lib.source].flatMap(root =>
  walk(path.join(root, folder)).map(file => path.relative(root, file).replaceAll('\\', '/'))))].sort();
const get = (table, name) => table?.entries?.find(entry => entry.name === name)?.value;
const inSource = relative => fs.existsSync(path.join(lib.source, relative));
const inStock = relative => fs.existsSync(path.join(lib.vanilla, relative));
const toRelative = ref => ref.replaceAll('\\', '/').replace(/\.lua$/, '.rgd').toLowerCase();

// --- This build's files ------------------------------------------------------------------------------
// Attribute files name their fields by hash: a stock entity without the hash of `team_weapon_ext` is not parsed.
const MARK = Buffer.alloc(4);
MARK.writeUInt32LE(lib.field(lib.parse(lib.readVanilla('ebps/races/axis/vehicles/88mm_flak_36_at.rgd')).gameData, 'team_weapon_ext').hash);
const listed = new Set([...config.crews, ...config.emplacements]);
// This build writes a file the mod source lacks, or holds as the stock file, this plan or this build's earlier output;
// any other file there belongs to another feature's build.
const mine = (relative, candidate) => !inSource(relative) || lib.sha(lib.readSource(relative)) === previousFiles.get(relative) ||
  [lib.readVanilla(relative), candidate].some(buffer => buffer && lib.readSource(relative).equals(buffer));
const files = [];
for (const relative of walk(path.join(lib.vanilla, 'ebps')).map(file => path.relative(lib.vanilla, file).replaceAll('\\', '/')).sort()) {
  const original = lib.readVanilla(relative);
  if (!listed.has(relative) && !original.includes(MARK)) continue;
  const data = structuredClone(lib.parse(original).gameData);
  const change = layer.apply(relative, data);
  if (!change) continue;
  // A gun a builder makes once a commander node is taken names Blitzkrieg's node (scripts/lib/company-commanders.js): the Panzer
  // Elite's Flakvierling, which no other build writes.
  const candidate = companyCommanders.regate(relative, data) ? lib.rebuild(original, data)
    : lib.patchFloats(original, [{route: ['population_ext', 'personnel_pop'], from: change.from, to: change.to}]);
  if (mine(relative, candidate)) files.push({...change, candidate});
}
// The free crewman: the stock one as he is.
for (const {from, to} of Object.values(config.free_crews)) {
  assert.equal(lib.fieldAt(lib.parse(lib.readVanilla(from)).gameData, ['population_ext', 'personnel_pop']).value, 0, `${from}: counts for the population in the stock game`);
  files.push({relative: to, from: 0, to: 0, copy_of: from, candidate: lib.readVanilla(from)});
}

if (write) {
  for (const file of files) lib.writeSource(file.relative, file.candidate, inSource(file.relative) && lib.sha(lib.readSource(file.relative)) === previousFiles.get(file.relative) ? [lib.readSource(file.relative)] : []);
  const planned = new Set(files.map(file => file.relative));
  for (const relative of previousFiles.keys()) if (!planned.has(relative) && inSource(relative) && lib.sha(lib.readSource(relative)) === previousFiles.get(relative)) fs.unlinkSync(path.join(lib.source, relative));
}

// --- Every squad that crews a weapon -------------------------------------------------------------------
const failures = [];
for (const file of files) if (!inSource(file.relative) || !lib.readSource(file.relative).equals(file.candidate)) failures.push(`Source differs from the plan: ${file.relative}`);
const cache = new Map();
const read = relative => {
  if (!cache.has(relative)) cache.set(relative, inSource(relative) ? lib.parse(lib.readSource(relative)).gameData : inStock(relative) ? lib.parse(lib.readVanilla(relative)).gameData : null);
  return cache.get(relative);
};
const populationOf = data => get(get(data, 'population_ext'), 'personnel_pop') ?? 0;
// The squads an emplacement comes with, by squad: the buildings whose construction makes it.
const emplacementOf = new Map();
for (const relative of list('ebps').filter(relative => /\/buildings\//.test(relative))) {
  const actions = get(get(get(read(relative), 'construction_ext'), 'on_construction_actions'), 'upgrade_actions');
  for (const action of actions?.entries ?? []) {
    const squad = get(action.value, 'squad_blueprint');
    if (typeof squad === 'string' && squad) emplacementOf.set(toRelative(squad), [...(emplacementOf.get(toRelative(squad)) ?? []), relative]);
  }
}
const squads = [];
for (const relative of list('sbps')) {
  let men = 0;
  let population = 0;
  let weapon = null;
  for (const row of get(get(read(relative), 'squad_loadout_ext'), 'unit_list')?.entries ?? []) {
    const type = get(get(row.value, 'type'), 'type');
    const count = get(row.value, 'num');
    if (!type || !count) continue;
    const entity = toRelative(type);
    const data = read(entity);
    if (!data) continue;  // a stock campaign squad names an entity no archive holds
    population += populationOf(data) * count;
    if (get(data, 'team_weapon_ext')) weapon = entity;
    else men += count;
  }
  if (!weapon) continue;
  const buildings = emplacementOf.get(relative) ?? [];
  const expected = config.free_squads.includes(relative) ? 0 : men;
  if (population !== expected) failures.push(`${relative}: ${men} men take ${population} of the population, not ${expected}`);
  for (const building of buildings) if (populationOf(read(building))) failures.push(`${building}: takes ${populationOf(read(building))} of the population beside its crew`);
  squads.push({squad: relative, weapon, men, population, ...(buildings.length ? {emplacements: buildings} : {})});
}
for (const relative of [...listed, ...config.free_squads, ...Object.keys(config.free_crews)]) if (!read(relative)) failures.push(`${relative}: no such file`);
for (const relative of list('ebps')) {
  const data = read(relative);
  const to = layer.target(relative, data);
  if (to !== null && get(data, 'population_ext') && populationOf(data) !== to) failures.push(`${relative} takes ${populationOf(data)} of the population, not ${to}: rebuild the feature that writes it`);
}

if (write && !failures.length) fs.writeFileSync(REPORT, JSON.stringify({ok: true, design: config.design, settings: 'config/crew-population.json', squads,
  files: files.map(({candidate, relative, ...file}) => ({file: relative, ...file, sha256: lib.sha(candidate)})),
  runtime_test: 'python scripts/run-runtime-test.py crew_population --race <race> (tests/runtime/cases/crew_population.scar)'}, null, 2) + '\n');
if (failures.length) {
  console.error(failures.map(failure => `FAIL ${failure}`).join('\n'));
  process.exit(1);
}
console.log(JSON.stringify({ok: true, mode: write ? 'source written' : 'source verified', files: files.length, squads: squads.length}, null, 2));
