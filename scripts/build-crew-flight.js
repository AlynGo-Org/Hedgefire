'use strict';
// Crew flight (docs/crew-flight.md): a team weapon's last man, left alone when the weapon needs two,
// runs to the map edge on his side and disappears there instead of dying on the spot.
//
//   node scripts/build-crew-flight.js --write   write the weapons, the SCAR module, config/crew-flight.json and the report
//   node scripts/build-crew-flight.js --check   verify the mod source matches the plan
//
// Writes:
// - every stock team weapon entity that kills its last man on abandon, with the team weapon layer
//   (scripts/lib/crew-flight.js: `no_action` in place of `make_dead`); build-elite-mortar.js applies
//   the same layer to its heavy mortar, and --check verifies every team weapon in the mod source;
// - config/crew-flight.json: the weapons, the squads that serve them (a loadout row naming one) and the
//   squads that crew one captured (`team_weapon_ext.capture_squad_blueprint_*`);
// - Data/scar/hedgefire_crew_flight.scar from scripts/templates/crew-flight.scar with those lists, and
//   the mod's scarutil.scar (scripts/lib/scarutil.js);
// - reports/crew-flight-verification.json (with --write).
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const lib = require('./lib/rgd-edit');
const companyCommanders = require('./lib/company-commanders');
const scarutil = require('./lib/scarutil');
const layer = require('./lib/crew-flight');
const crewPopulation = require('./lib/crew-population');

const args = process.argv.slice(2);
assert(args.length === 1 && ['--write', '--check'].includes(args[0]), 'Use --write or --check');
const write = args[0] === '--write';
const MODULE = 'Data/scar/hedgefire_crew_flight.scar';
const TEMPLATE = 'scripts/templates/crew-flight.scar';
const CONFIG = 'config/crew-flight.json';
const INTERVAL = 0.5;
const optional = (table, name) => table?.entries?.find(entry => entry.name === name)?.value;
const tables = table => (table?.entries ?? []).filter(entry => entry.value?.entries);
const toRelative = ref => ref.replaceAll('\\', '/').replace(/\.lua$/, '.rgd');
const luaPath = relative => relative.replace(/\.rgd$/, '.lua');
const walk = folder => fs.existsSync(folder) ? fs.readdirSync(folder, {withFileTypes: true}).flatMap(entry =>
  entry.isDirectory() ? walk(path.join(folder, entry.name)) : entry.name.endsWith('.rgd') ? [path.join(folder, entry.name)] : []) : [];
const relativeTo = (root, file) => path.relative(root, file).replaceAll('\\', '/');
const dataPath = relative => path.join(lib.kit, 'workspace/Hedgefire', relative);
const reportPath = path.join(lib.kit, 'reports/crew-flight-verification.json');
const previousReport = fs.existsSync(reportPath) ? JSON.parse(fs.readFileSync(reportPath, 'utf8')) : null;
const previousFiles = new Map((previousReport?.files ?? []).map(item => [item.file, item.sha256]));
const failures = [];
const verify = (ok, message) => { if (!ok) failures.push(message); };

// --- The weapons ------------------------------------------------------------------------------
// A stock file is read only when it names make_dead at all, which keeps the parse to a few files.
const MARK = Buffer.from('make_dead', 'latin1');
const stockWeapons = walk(path.join(lib.vanilla, 'ebps')).map(file => relativeTo(lib.vanilla, file)).filter(relative => {
  const buffer = lib.readVanilla(relative);
  return buffer.includes(MARK) && layer.killsLastMan(lib.parse(buffer).gameData);
}).sort();
const modEntities = walk(path.join(lib.source, 'ebps')).map(file => relativeTo(lib.source, file))
  .filter(relative => !fs.existsSync(path.join(lib.vanilla, relative)));
const sourceData = relative => {
  const filename = path.join(lib.source, relative);
  return fs.existsSync(filename) ? lib.parse(fs.readFileSync(filename)).gameData : null;
};
// A mod team weapon whose stock original killed its last man: its own build applies the layer.
const modWeapons = modEntities.filter(relative => layer.requiredRoles(sourceData(relative)) >= 2).sort();
const weaponFiles = stockWeapons.map(relative => {
  const original = lib.readVanilla(relative);
  const data = structuredClone(lib.parse(original).gameData);
  const entry = layer.apply(relative, data);
  // A gun an engineer builds once a commander node is taken names Blitzkrieg's node (scripts/lib/company-commanders.js).
  companyCommanders.regate(relative, data);
  // The weapon itself takes no population (docs/crew-population.md).
  crewPopulation.apply(relative, data);
  return {relative, entry, candidate: lib.rebuild(original, data)};
});
for (const relative of modWeapons) {
  verify(layer.killing(sourceData(relative)).length === 0, `${relative}: still kills its last man; its build must apply scripts/lib/crew-flight.js`);
}
// The rule's weapons: the stock ones changed here, and every mod team weapon that needs two men.
const weapons = [...stockWeapons, ...modWeapons].sort();

// --- The squads -----------------------------------------------------------------------------------
const weaponRefs = new Set(weapons.map(relative => luaPath(relative).replaceAll('/', '\\').toLowerCase()));
const squadFiles = [...walk(path.join(lib.vanilla, 'sbps')).map(file => relativeTo(lib.vanilla, file)),
  ...walk(path.join(lib.source, 'sbps')).map(file => relativeTo(lib.source, file)).filter(relative => !fs.existsSync(path.join(lib.vanilla, relative)))];
const squadBuffer = relative => fs.existsSync(path.join(lib.source, relative)) ? lib.readSource(relative) : lib.readVanilla(relative);
// A squad file is parsed only when it names one of the weapons at all.
const serving = squadFiles.filter(relative => {
  const buffer = squadBuffer(relative);
  const text = buffer.toString('latin1').toLowerCase();
  if (![...weaponRefs].some(ref => text.includes(ref))) return false;
  return tables(optional(optional(lib.parse(buffer).gameData, 'squad_loadout_ext'), 'unit_list'))
    .some(({value: row}) => weaponRefs.has(String(optional(optional(row, 'type'), 'type')).toLowerCase()));
}).sort();
const capture = [...new Set(weapons.flatMap(relative => {
  const ext = optional(sourceData(relative) ?? lib.parse(lib.readVanilla(relative)).gameData, 'team_weapon_ext');
  return (ext?.entries ?? []).filter(entry => /^capture_squad_blueprint_/.test(entry.name) && typeof entry.value === 'string' && entry.value)
    .map(entry => toRelative(entry.value));
}))].filter(relative => !serving.includes(relative)).sort();
for (const relative of capture) verify(squadFiles.includes(relative), `${relative}: a weapon names this capture squad, which no archive holds`);
// The listed squads without a retreat extension (the crews of towed guns): Cmd_Retreat leaves them
// standing (crew_flight, run 20261205T194405Z), so the rule moves them under the retreat's modifiers.
const walkers = [...serving, ...capture].filter(relative =>
  !optional(sourceData(relative) ?? lib.parse(lib.readVanilla(relative)).gameData, 'squad_retreat_ext')).sort();

// --- SCAR -----------------------------------------------------------------------------------------
const scarData = [
  `\tinterval = ${INTERVAL},`,
  `\t-- The squads that serve a listed weapon (${serving.length}) and the squads that crew one captured (${capture.length}).`,
  '\tsquads = {',
  ...[...serving, ...capture].map(relative => `\t\t"${luaPath(relative)}",`),
  '\t},',
  `\t-- Of those, the squads that cannot retreat (no squad_retreat_ext: the crews of towed guns) (${walkers.length}).`,
  '\twalkers = {',
  ...walkers.map(relative => `\t\t"${luaPath(relative)}",`),
  '\t},',
  `\t-- The team weapons that keep their last man (${weapons.length}).`,
  '\tweapons = {',
  ...weapons.map(relative => `\t\t"${luaPath(relative)}",`),
  '\t},',
].join('\n') + '\n';
const DATA_MARK = '--@DATA@--\n';
const template = fs.readFileSync(path.join(lib.kit, TEMPLATE), 'latin1');
assert.equal(template.split(DATA_MARK).length, 2, `${TEMPLATE}: one ${DATA_MARK.trim()} line`);
assert(!template.includes('\r'), `${TEMPLATE}: LF line endings`);
const importLine = `import("${path.basename(MODULE)}")`;
assert(scarutil.imports(importLine), `config/scarutil.json lacks ${importLine}`);
const dataFiles = [{relative: MODULE, text: template.replace(DATA_MARK, scarData)}, {relative: scarutil.path, text: scarutil.build()}];
const configText = JSON.stringify({
  note: 'Written by scripts/build-crew-flight.js (docs/crew-flight.md): the team weapons that keep their last man instead of killing him, the squads that serve them, and the squads that crew one captured; the SCAR rule sends such a last man off the map.',
  weapons, squads: serving, capture_squads: capture, without_retreat: walkers,
}, null, 2) + '\n';

// --- Write or verify --------------------------------------------------------------------------
// scarutil.scar is shared with the other SCAR modules' builds: their earlier texts may be replaced.
const otherReports = ['garrison-repair', 'base-reinforcement', 'squad-weapons', 'weapon-production']
  .map(name => path.join(lib.kit, `reports/${name}-verification.json`)).filter(file => fs.existsSync(file))
  .map(file => JSON.parse(fs.readFileSync(file, 'utf8')));
const knownData = new Set([...otherReports.flatMap(r => r.data_files ?? []), ...(previousReport?.data_files ?? [])].map(item => `${item.file}|${item.sha256}`));
if (write) {
  for (const file of weaponFiles) {
    const filename = path.join(lib.source, file.relative);
    const earlier = fs.existsSync(filename) && lib.sha(fs.readFileSync(filename)) === previousFiles.get(file.relative) ? [fs.readFileSync(filename)] : [];
    lib.writeSource(file.relative, file.candidate, earlier);
  }
  for (const {relative, text} of dataFiles) {
    const filename = dataPath(relative);
    if (fs.existsSync(filename)) {
      const current = fs.readFileSync(filename);
      assert(current.toString('latin1') === text || knownData.has(`${relative}|${lib.sha(current)}`), `Review independently modified ${relative}`);
    }
    fs.mkdirSync(path.dirname(filename), {recursive: true});
    fs.writeFileSync(filename, text, 'latin1');
  }
  fs.writeFileSync(path.join(lib.kit, CONFIG), configText);
}
for (const file of weaponFiles) {
  const filename = path.join(lib.source, file.relative);
  verify(fs.existsSync(filename) && fs.readFileSync(filename).equals(file.candidate), `Source differs from the plan: ${file.relative}`);
}
// No other team weapon in the stock data or the mod source kills its last man.
for (const relative of walk(path.join(lib.source, 'ebps')).map(file => relativeTo(lib.source, file))) {
  verify(!layer.killsLastMan(sourceData(relative)), `${relative}: still kills its last man on abandon`);
}
for (const {relative, text} of dataFiles) {
  verify(fs.existsSync(dataPath(relative)) && fs.readFileSync(dataPath(relative), 'latin1') === text, `${relative} differs from the plan`);
}
verify(fs.existsSync(path.join(lib.kit, CONFIG)) && fs.readFileSync(path.join(lib.kit, CONFIG), 'utf8') === configText, `${CONFIG} differs from the plan`);
if (fs.existsSync(dataPath(scarutil.path))) {
  const lines = fs.readFileSync(dataPath(scarutil.path), 'latin1').split(/\r?\n/);
  verify(lines.filter(line => line === importLine).length === 1, `${scarutil.path}: imports ${importLine} once`);
}

if (write && !failures.length) {
  fs.writeFileSync(reportPath, JSON.stringify({
    ok: true, design: 'docs/crew-flight.md', settings: CONFIG,
    weapons: weaponFiles.map(({relative, entry}) => ({file: relative, required_roles: entry.required_roles, replaced: entry.replaced,
      written_by: 'build-crew-flight.js'})).concat(modWeapons.map(relative => ({file: relative, written_by: 'its own build (it applies scripts/lib/crew-flight.js)'}))),
    squads: serving.length, capture_squads: capture.length, without_retreat: walkers.length,
    scar: {module: MODULE, import: importLine, interval: INTERVAL},
    files: weaponFiles.map(({relative, candidate}) => ({file: relative, sha256: lib.sha(candidate)})),
    data_files: dataFiles.map(({relative, text}) => ({file: relative, sha256: lib.sha(Buffer.from(text, 'latin1'))})),
    runtime_test: 'python scripts/run-runtime-test.py crew_flight --race <race> (tests/runtime/cases/crew_flight.scar)',
  }, null, 2) + '\n');
}
if (failures.length) {
  console.error(failures.map(failure => `FAIL ${failure}`).join('\n'));
  process.exit(1);
}
console.log(JSON.stringify({ok: true, mode: write ? 'source written' : 'source verified', weapons: weapons.length,
  stock_weapons_written: weaponFiles.length, mod_weapons: modWeapons.length, squads: serving.length, capture_squads: capture.length,
  without_retreat: walkers.length}, null, 2));
