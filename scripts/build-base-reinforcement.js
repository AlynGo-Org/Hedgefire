'use strict';
// Base reinforcement: the Replacement Depot (docs/base-reinforcement.md). A player upgrade at each
// army's HQ (150 manpower, 25 fuel, 45 s); while a player owns it, a SCAR rule gives each of their
// squads that is short of soldiers within the reinforce radius of one of their active reinforcement
// points (the smart retreat's list, scripts/build-smart-retreat.js) the game's own reinforcement
// order, one soldier at a time. Reinforcement from inside a hold is the engine module's part
// (scripts/build-engine-dll.py). Settings: config/base-reinforcement.json. In-game test:
// tests/runtime/cases/base_reinforcement_hq.scar.
//
//   node scripts/build-base-reinforcement.js --write   build upgrades, the HQs no other build writes, strings, SCAR
//   node scripts/build-base-reinforcement.js --check   verify the mod source matches the plan
//
// Writes:
// - upgrade/<army folder>/hedgefire_replacement_depot.rgd for the four armies, from a stock player
//   upgrade with no requirement and no action: owning it is the whole effect;
// - the HQ files no other build writes, each the stock file with the HQ layer
//   (scripts/lib/base-reinforcement.js). build-garrison-repair.js applies the same layer to the HQs
//   it writes; --check verifies that every HQ in the mod source carries it;
// - the `base-reinforcement` strings, Data/scar/hedgefire_base_reinforcement.scar from
//   scripts/templates/base-reinforcement.scar, the mod's scarutil.scar (scripts/lib/scarutil.js);
// - reports/base-reinforcement-verification.json (with --write).
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const lib = require('./lib/rgd-edit');
const localization = require('./lib/localization');
const scarutil = require('./lib/scarutil');
const layer = require('./lib/base-reinforcement');
const weaponProduction = require('./lib/weapon-production');
const blitzkriegVehicles = require('./lib/blitzkrieg-vehicles');
const garrisonOccupants = require('./lib/garrison-occupants');

const args = process.argv.slice(2);
assert(args.length === 1 && ['--write', '--check'].includes(args[0]), 'Use --write or --check');
const write = args[0] === '--write';
const config = layer.config;
const NO_ACTION = 'action\\upgrade_action\\no_action.lua';
const REQUIRED_NONE = 'requirements\\required_none.lua';
const firstId = localization.firstId('base-reinforcement');
const get = (table, name) => table?.entries?.find(entry => entry.name === name)?.value;
const tables = table => (table?.entries ?? []).filter(entry => entry.type === 100 || entry.type === 101);
const refs = table => (table?.entries ?? []).filter(e => e.name !== '$REF' && typeof e.value === 'string' && e.value).map(e => e.value);
const toRelative = ref => ref.replaceAll('\\', '/').replace(/\.lua$/, '.rgd');
const luaPath = relative => relative.replace(/\.rgd$/, '.lua');
const luaNumber = value => String(Number(value.toPrecision(6)));
const sourceOrVanilla = relative => fs.existsSync(path.join(lib.source, relative)) ? lib.readSource(relative) : lib.readVanilla(relative);
const walk = folder => fs.readdirSync(folder, {withFileTypes: true}).flatMap(entry =>
  entry.isDirectory() ? walk(path.join(folder, entry.name)) : entry.name.endsWith('.rgd') ? [path.join(folder, entry.name)] : []);

// --- Upgrades ------------------------------------------------------------------------------
assert.equal(config.strings.length, 3, 'Three strings: name, help text, extra text');
const upgradeFiles = Object.entries(config.armies).map(([army, spec]) => {
  const original = lib.readVanilla(config.template);
  const data = structuredClone(lib.parse(original).gameData);
  const bag = lib.field(data, 'upgrade_bag').value;
  assert(tables(lib.field(bag, 'actions').value).every(a => a.value.reference === NO_ACTION), `${config.template}: has an action`);
  assert(tables(lib.field(bag, 'requirements').value).every(r => r.value.reference === REQUIRED_NONE), `${config.template}: has a requirement`);
  assert.equal(get(bag, 'owner_type'), 'player', `${config.template}: not a player upgrade`);
  const cost = lib.fieldAt(bag, ['time_cost', 'cost']).value;
  for (const resource of cost.entries.filter(e => e.name !== '$REF')) lib.setField(cost, resource.name, 0);
  lib.setField(cost, 'manpower', config.manpower);
  lib.setField(cost, 'fuel', config.fuel);
  lib.setField(lib.field(bag, 'time_cost').value, 'time_seconds', config.seconds);
  lib.setField(bag, 'ui_group_position', config.ui_group_position);
  lib.setField(bag, 'has_speech_code', false);
  const ui = lib.field(bag, 'ui_info').value;
  lib.setField(ui, 'icon_name', spec.icon);
  lib.setField(ui, 'hotkey_name', '');
  lib.setField(ui, 'screen_name', firstId);
  lib.setField(ui, 'help_text', firstId + 1);
  lib.setField(ui, 'extra_text', firstId + 2);
  // The British HQ truck is a weapon shop: its Replacement Depot hides while a page is open
  // (scripts/lib/weapon-production.js; the other armies' depots are not on a shop).
  weaponProduction.apply(spec.upgrade, data);
  blitzkriegVehicles.apply(spec.upgrade, data);
  return {relative: spec.upgrade, army, candidate: lib.rebuild(original, data)};
});

// --- HQs -----------------------------------------------------------------------------------
const hqs = walk(path.join(lib.vanilla, 'ebps', 'races')).map(file => path.relative(lib.vanilla, file).replaceAll('\\', '/')).filter(layer.isHq).sort();
assert.equal(hqs.length, config.hqs.count, `${config.hqs.count} HQ blueprints, found ${hqs.length}`);
const garrison = lib.readConfig('garrison-repair.json');
const garrisonReport = JSON.parse(fs.readFileSync(path.join(lib.kit, 'reports/garrison-repair-verification.json'), 'utf8'));
// The button's position must be free on every HQ's panel, which also shows the building controls,
// the garrison repair toggle and the in-hold abilities of the squads inside.
const position = config.ui_group_position;
assert(!garrison.toggle.reserved_positions.includes(position), `Position ${position} is a building control`);
assert.notEqual(garrison.toggle.ui_group_position, position, `Position ${position} is the garrison repair toggle`);
assert(!Object.keys(garrisonReport.toggle.in_hold_squad_positions).map(Number).includes(position), `Position ${position} is an in-hold squad ability`);
// The command-card position of a squad, ability or upgrade blueprint (null when it has no file).
function positionOf(ref, bagName) {
  const relative = toRelative(ref);
  if (!fs.existsSync(path.join(lib.source, relative)) && !fs.existsSync(path.join(lib.vanilla, relative))) return null;
  return get(get(lib.parse(sourceOrVanilla(relative)).gameData, bagName), 'ui_group_position');
}
const hqChecks = hqs.map(relative => {
  const data = lib.parse(lib.readVanilla(relative)).gameData;
  const radius = get(get(data, 'spawner_ext'), 'reinforce_radius');
  assert(radius > 0, `${relative}: no reinforce radius`);
  const shown = [
    ...refs(get(get(data, 'spawner_ext'), 'squad_table')).map(ref => [ref, 'squad_ui_ext']),
    ...refs(get(get(data, 'ability_ext'), 'abilities')).map(ref => [ref, 'ability_bag']),
    ...['standard_upgrades', 'addon_upgrades'].flatMap(table => refs(get(get(data, 'upgrade_ext'), table)).map(ref => [ref, 'upgrade_bag'])),
  ];
  for (const [ref, bagName] of shown) assert.notEqual(positionOf(ref, bagName), position, `${relative}: ${ref} uses position ${position}`);
  return {relative, radius};
});
// The HQs no other build writes (the British trucks, and hq_sp_hells_highway, which garrison repair
// leaves out): this build writes them, each the stock file with the layer.
const writtenByGarrison = new Set(garrisonReport.files.map(file => file.file));
const hqFiles = hqs.filter(relative => !writtenByGarrison.has(relative)).map(relative => {
  const original = lib.readVanilla(relative);
  const data = structuredClone(lib.parse(original).gameData);
  const slot = layer.applyHq(relative, data);
  // The British HQ trucks are weapon shops: page toggles and stand-ins
  // (scripts/lib/weapon-production.js; build-weapon-production.js --check verifies it).
  weaponProduction.apply(relative, data);
  blitzkriegVehicles.apply(relative, data);
  // The campaign Panzer Elite HQ's occupants (scripts/lib/garrison-occupants.js; build-garrison-occupants.js
  // --check verifies it); the trucks are vehicles, which it leaves alone.
  garrisonOccupants.apply(relative, data);
  return {relative, slot, candidate: lib.rebuild(original, data)};
});

// --- SCAR ----------------------------------------------------------------------------------
const scarData = [
  `\tinterval = ${luaNumber(config.scar.interval)},`,
  '\t-- The army\'s Replacement Depot, by Player_GetRaceName.',
  '\tupgrades = {',
  ...Object.entries(config.armies).map(([army, spec]) => `\t\t${army} = BP_GetUpgradeBlueprint("${luaPath(spec.upgrade)}"),`),
  '\t},',
].join('\n') + '\n';
const DATA_MARK = '--@DATA@--\n';
const scarTemplate = fs.readFileSync(path.join(lib.kit, config.scar.template), 'latin1');
assert.equal(scarTemplate.split(DATA_MARK).length, 2, `${config.scar.template}: one ${DATA_MARK.trim()} line`);
assert(!scarTemplate.includes('\r'), `${config.scar.template}: LF line endings`);
const importLine = `import("${path.basename(config.scar.module)}")`;
assert(scarutil.imports(importLine), `config/scarutil.json lacks ${importLine}`);
const dataFiles = [{relative: config.scar.module, text: scarTemplate.replace(DATA_MARK, scarData)}, {relative: scarutil.path, text: scarutil.build()}];
const dataPath = relative => path.join(lib.kit, 'workspace/Hedgefire', relative);

// --- Write or verify -----------------------------------------------------------------------
const files = [...upgradeFiles, ...hqFiles];
const reportPath = path.join(lib.kit, 'reports/base-reinforcement-verification.json');
const previousReport = fs.existsSync(reportPath) ? JSON.parse(fs.readFileSync(reportPath, 'utf8')) : null;
const previousFiles = new Map((previousReport?.files ?? []).map(item => [item.file, item.sha256]));
// scarutil.scar is shared with garrison repair: either build's earlier text may be replaced.
const knownData = new Set([...(garrisonReport.data_files ?? []), ...(previousReport?.data_files ?? [])].map(item => `${item.file}|${item.sha256}`));
if (write) {
  for (const file of files) {
    const filename = path.join(lib.source, file.relative);
    const earlier = fs.existsSync(filename) && lib.sha(fs.readFileSync(filename)) === previousFiles.get(file.relative) ? [fs.readFileSync(filename)] : [];
    lib.writeSource(file.relative, file.candidate, earlier);
  }
  localization.writeFeatureStrings('base-reinforcement', config.strings, previousReport?.strings ? [previousReport.strings] : []);
  for (const {relative, text} of dataFiles) {
    const filename = dataPath(relative);
    if (fs.existsSync(filename)) {
      const current = fs.readFileSync(filename);
      assert(current.toString('latin1') === text || knownData.has(`${relative}|${lib.sha(current)}`), `Review independently modified ${relative}`);
    }
    fs.mkdirSync(path.dirname(filename), {recursive: true});
    fs.writeFileSync(filename, text, 'latin1');
  }
}

const failures = [];
const verify = (ok, message) => { if (!ok) failures.push(message); };
for (const file of files) {
  const filename = path.join(lib.source, file.relative);
  verify(fs.existsSync(filename) && fs.readFileSync(filename).equals(file.candidate), `Source differs from the plan: ${file.relative}`);
}
// Every HQ in the mod source carries the current layer, whoever wrote it.
for (const relative of hqs) {
  const filename = path.join(lib.source, relative);
  if (!fs.existsSync(filename)) { failures.push(`${relative}: not in the mod source`); continue; }
  const current = lib.parse(fs.readFileSync(filename)).gameData;
  const again = layer.strip(current);
  layer.applyHq(relative, again);
  verify(JSON.stringify(lib.canonical(again)) === JSON.stringify(lib.canonical(current)), `${relative} lacks the Replacement Depot layer: rebuild the feature that writes it`);
}
try { localization.checkFeatureStrings('base-reinforcement', config.strings); } catch (error) { failures.push(error.message); }
for (const {relative, text} of dataFiles) {
  verify(fs.existsSync(dataPath(relative)) && fs.readFileSync(dataPath(relative), 'latin1') === text, `${relative} differs from the plan`);
}
if (fs.existsSync(dataPath(config.scar.module))) {
  const module = fs.readFileSync(dataPath(config.scar.module), 'latin1');
  for (const needed of ['Scar_AddInit(Hedgefire_BaseReinforcement_Init)', 'pcall(Hedgefire_BaseReinforcement_Step)', 'Squad_CanInstantReinforceNow(squad)',
    'Cmd_ReinforceUnit(order, 1)', 'Hedgefire_SmartRetreat_Points({player})', 'not Hedgefire_BaseReinforcement_LeftAlone(squad)']) {
    verify(module.includes(needed), `${config.scar.module}: missing ${needed}`);
  }
}
// The rule refills at the smart retreat's points, every HQ among them.
const smartRetreat = path.join(lib.kit, 'config/smart-retreat.json');
if (!fs.existsSync(smartRetreat)) failures.push('config/smart-retreat.json is missing: run scripts/build-smart-retreat.js --write');
else {
  const listed = new Set(JSON.parse(fs.readFileSync(smartRetreat, 'utf8')).points.map(point => point.blueprint));
  for (const relative of hqs) verify(listed.has(relative), `${relative}: not a reinforcement point of config/smart-retreat.json`);
}
if (fs.existsSync(dataPath(scarutil.path))) {
  const lines = fs.readFileSync(dataPath(scarutil.path), 'latin1').split(/\r?\n/);
  verify(lines.filter(line => line === importLine).length === 1, `${scarutil.path}: imports ${importLine} once`);
}

if (write && !failures.length) {
  const report = {
    ok: true, design: 'docs/base-reinforcement.md', base: 'Original Tales of Valor 2.602',
    upgrade: {template: config.template, manpower: config.manpower, fuel: config.fuel, seconds: config.seconds,
      ui_group_position: position, position_note: config.position_note,
      files: upgradeFiles.map(({relative, army}) => ({file: relative, army, icon: config.armies[army].icon}))},
    hqs: hqChecks.map(({relative, radius}) => ({file: relative, radius,
      written_by: writtenByGarrison.has(relative) ? 'build-garrison-repair.js' : 'build-base-reinforcement.js',
      slot: hqFiles.find(file => file.relative === relative)?.slot ?? null})),
    scar: {module: config.scar.module, import: importLine, interval: config.scar.interval},
    files: files.map(({relative, candidate}) => ({file: relative, sha256: lib.sha(candidate)})),
    data_files: dataFiles.map(({relative, text}) => ({file: relative, sha256: lib.sha(Buffer.from(text, 'latin1'))})),
    strings: localization.featureEntries('base-reinforcement'),
    runtime_test: 'python scripts/run-runtime-test.py base_reinforcement_hq --race <race> (tests/runtime/cases/base_reinforcement_hq.scar)',
  };
  fs.writeFileSync(reportPath, JSON.stringify(report, null, 2) + '\n');
}
if (failures.length) {
  console.error(failures.map(failure => `FAIL ${failure}`).join('\n'));
  process.exit(1);
}
console.log(JSON.stringify({ok: true, mode: write ? 'source written' : 'source verified', upgrades: upgradeFiles.length,
  hqs: {total: hqs.length, written_here: hqFiles.map(file => file.relative), by_garrison_repair: hqs.length - hqFiles.length},
  data_files: dataFiles.length}, null, 2));
