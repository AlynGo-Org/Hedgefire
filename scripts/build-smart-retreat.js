'use strict';
// Smart retreat (docs/smart-retreat.md): a retreating squad goes to the nearest place where it can be
// reinforced, its own or a teammate's, instead of always to the HQ; engineers keep the stock retreat
// to their HQ. The Replacement Depot (docs/base-reinforcement.md) refills at the same points.
//
//   node scripts/build-smart-retreat.js --write   write the SCAR module, config/smart-retreat.json and the report
//   node scripts/build-smart-retreat.js --check   verify the mod source matches the plan
//
// Writes:
// - config/smart-retreat.json: the reinforcement points (every entity blueprint of the stock data and
//   the mod's own with spawner_ext.reinforce_radius > 0, less the vehicles; and every blueprint a
//   player upgrade gives a radius through a reinforce_radius_modifier; and the gliders that have one while they stand in
//   their player's territory), each with its radius and kind (a British truck counts while set up, a house once converted, an
//   upgrade's point while its player owns the upgrade, a glider's while its ground is its player's, every other point always),
//   the vehicles left out, the engineer squads, and the upgrades that tell a truck's and a house's state (probe_retreat_states);
// - Data/scar/hedgefire_smart_retreat.scar from scripts/templates/smart-retreat.scar with those lists,
//   and the mod's scarutil.scar (scripts/lib/scarutil.js);
// - the engineer squads that no other build writes, each the stock file with the engineer mark
//   (scripts/lib/smart-retreat.js), which the engine module's retreat choice reads;
// - reports/smart-retreat-verification.json (with --write).
// In-game test: tests/runtime/cases/smart_retreat.scar.
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const lib = require('./lib/rgd-edit');
const companyCommanders = require('./lib/company-commanders');
const scarutil = require('./lib/scarutil');
const garrisonOccupants = require('./lib/garrison-occupants');

const args = process.argv.slice(2);
assert(args.length === 1 && ['--write', '--check'].includes(args[0]), 'Use --write or --check');
const write = args[0] === '--write';
const MODULE = 'Data/scar/hedgefire_smart_retreat.scar';
const TEMPLATE = 'scripts/templates/smart-retreat.scar';
const CONFIG = 'config/smart-retreat.json';
// The rule's interval (s): how often each player's points are published to the engine module.
const INTERVAL = 0.25;
// Vehicles move and are often at the front (owner, 2026-12-05: not the half-tracks): every vehicle
// blueprint is left out but the British trucks, which are points while set up; Blitzkrieg's WC54
// ambulance (docs/blitzkrieg-vehicles.md) is left out with the half-tracks (ruling of 2026-12-09).
const VEHICLE = /^ebps\/races\/[a-z_]+\/vehicles\//;
// A British truck's state: its setup ability adds the first and removes the second; packing up does
// the reverse (upgrade/allies_cw, probe_retreat_states run 20261205T210104Z).
const SET_UP = 'upgrade/allies_cw/commonwealth_building_enable_spawning.rgd';
const PACKED = 'upgrade/allies_cw/commonwealth_building_enable_mobile.rgd';
// Engineers keep the engine's retreat to their HQ (owner, 2026-12-05): US Engineers, Wehrmacht
// Pioneers, British Royal Engineers (sapper_squad), with their variants; not test squads.
const ENGINEER = /(^|_)(engineer|engineers|pioneer|sapper)(_|$)/;
const optional = (table, name) => table?.entries?.find(entry => entry.name === name)?.value;
const refs = table => (table?.entries ?? []).filter(e => e.name !== '$REF' && typeof e.value === 'string' && e.value).map(e => e.value);
const toRelative = ref => ref.replaceAll('\\', '/').replace(/\.lua$/, '.rgd');
const luaPath = relative => relative.replace(/\.rgd$/, '.lua');
const luaNumber = value => String(Number(value.toPrecision(6)));
const walk = folder => fs.existsSync(folder) ? fs.readdirSync(folder, {withFileTypes: true}).flatMap(entry =>
  entry.isDirectory() ? walk(path.join(folder, entry.name)) : entry.name.endsWith('.rgd') ? [path.join(folder, entry.name)] : []) : [];
const relativeTo = (root, file) => path.relative(root, file).replaceAll('\\', '/');
const basename = relative => path.posix.basename(relative, '.rgd');
const exists = relative => fs.existsSync(path.join(lib.source, relative)) || fs.existsSync(path.join(lib.vanilla, relative));
const readData = relative => lib.parse(fs.existsSync(path.join(lib.source, relative)) ? lib.readSource(relative) : lib.readVanilla(relative)).gameData;
// The stock blueprints of a folder and the mod's own (a mod copy of a stock file is read in its place).
const blueprints = folder => [...new Set([
  ...walk(path.join(lib.vanilla, folder)).map(file => relativeTo(lib.vanilla, file)),
  ...walk(path.join(lib.source, folder)).map(file => relativeTo(lib.source, file)),
])].sort();
const dataPath = relative => path.join(lib.kit, 'workspace/Hedgefire', relative);
const reportPath = path.join(lib.kit, 'reports/smart-retreat-verification.json');
const previousReport = fs.existsSync(reportPath) ? JSON.parse(fs.readFileSync(reportPath, 'utf8')) : null;
const failures = [];
const verify = (ok, message) => { if (!ok) failures.push(message); };

// --- The points -------------------------------------------------------------------------------
const {conversions: ownConversions, copied_conversions} = lib.readConfig('garrison-repair.json').converted_toggle;
const conversions = [...ownConversions, ...copied_conversions];
for (const relative of [SET_UP, PACKED, ...conversions]) assert(exists(relative), `${relative}: no such upgrade`);
const withRadius = blueprints('ebps').map(relative => ({relative, data: readData(relative)}))
  .map(({relative, data}) => ({relative, data, radius: optional(optional(data, 'spawner_ext'), 'reinforce_radius') ?? 0}))
  .filter(({radius}) => radius > 0);
const kindOf = ({relative, data}) => {
  if (relative.startsWith('ebps/environment/')) return 'house';
  const upgrades = ['standard_upgrades', 'addon_upgrades'].flatMap(table => refs(optional(optional(data, 'upgrade_ext'), table))).map(toRelative);
  return upgrades.includes(PACKED) ? 'truck' : 'always';
};
const vehicles = withRadius.filter(point => VEHICLE.test(point.relative) && kindOf(point) !== 'truck').map(({relative}) => relative);
const points = withRadius.filter(({relative}) => !vehicles.includes(relative))
  .map(point => ({blueprint: point.relative, radius: point.radius, kind: kindOf(point)}));
// Points a player upgrade makes: a reinforce_radius_modifier that adds a radius to every entity of a
// blueprint, from the moment the upgrade's player owns it. The Defensive doctrine's Upgraded Bunkers give
// every Wehrmacht bunker 25 m (upgrade/axis_defense_32, the stock tree's axis_defense_01 until 2026-12-17; the owner's
// manual test of 2026-12-07, tests/runtime/cases/base_reinforcement_bunker.scar).
const radiusModifiers = (table, found = []) => {
  for (const entry of table?.entries ?? []) {
    if (!entry.value?.entries) continue;
    if (entry.value.reference?.includes('reinforce_radius_modifier')) found.push(entry.value);
    radiusModifiers(entry.value, found);
  }
  return found;
};
for (const upgrade of blueprints('upgrade')) {
  if (companyCommanders.replacedNode(upgrade)) continue;  // a node of a stock tree that went
  const data = readData(upgrade);
  for (const modifier of radiusModifiers(data)) {
    const value = optional(modifier, 'value') ?? 0;
    const target = optional(modifier, 'target_type_name');
    if (optional(modifier, 'application_type') !== 'apply_to_entity_type' || !target || value <= 0) continue;
    const blueprint = toRelative(target);
    verify(optional(modifier, 'usage_type') === 'addition', `${upgrade}: a ${optional(modifier, 'usage_type')} radius modifier on ${blueprint}`);
    verify(optional(optional(data, 'upgrade_bag'), 'owner_type') === 'player', `${upgrade}: not a player upgrade`);
    verify(exists(blueprint) && !points.some(point => point.blueprint === blueprint), `${blueprint}: no such blueprint, or a point already`);
    points.push({blueprint, radius: value, kind: 'upgrade', upgrade});
  }
}
// Points a blueprint makes itself on its player's ground: the gliders without a radius of their own (the HQ glider, docs/officers-and-retreat-points.md;
// the stock game's Commando gliders) give themselves one, by an action that asks for the player's territory, or for supplied territory.
for (const relative of blueprints('ebps')) {
  if (points.some(point => point.blueprint === relative) || vehicles.includes(relative)) continue;
  const actions = optional(optional(optional(readData(relative), 'action_apply_ext'), 'actions'), 'ability_actions');
  for (const {value: action} of actions?.entries ?? []) {
    const [modifier] = radiusModifiers(action?.entries ? action : null);
    if (!modifier) continue;
    const asked = optional(action, 'requirement_table')?.entries.filter(entry => entry.value?.entries && !/required_none/.test(entry.value.reference)) ?? [];
    verify(optional(modifier, 'application_type') === 'apply_to_entity' && optional(modifier, 'usage_type') === 'addition' && asked.length === 1
      && /required_in_territory/.test(asked[0].value.reference), `${relative}: a reinforce radius under conditions this build does not know`);
    points.push({blueprint: relative, radius: optional(modifier, 'value'), kind: asked[0] && optional(asked[0].value, 'in_supply') ? 'supply' : 'territory'});
  }
}
points.sort((a, b) => a.blueprint < b.blueprint ? -1 : a.blueprint > b.blueprint ? 1 : 0);
const count = kind => points.filter(point => point.kind === kind).length;
// The design's points must be there (docs/smart-retreat.md, "The stock behaviour").
for (const [relative, kind] of [
  ['ebps/races/allies/buildings/hq.rgd', 'always'], ['ebps/races/allies/buildings/barracks.rgd', 'always'],
  ['ebps/races/axis/buildings/hq.rgd', 'always'], ['ebps/races/axis/buildings/quarter_master.rgd', 'always'],
  ['ebps/races/axis_panzer_elite/buildings/hq.rgd', 'always'], ['ebps/races/axis_panzer_elite/buildings/logistik_kompanie.rgd', 'always'],
  ['ebps/races/allies_commonwealth/vehicles/hq.rgd', 'truck'], ['ebps/races/allies_commonwealth/vehicles/soldiers_hq.rgd', 'truck'],
  ['ebps/races/allies_commonwealth/vehicles/armoured_hq.rgd', 'truck'], ['ebps/races/allies_commonwealth/buildings/glider_hq.rgd', 'always'],
  ['ebps/environment/art_ambient/buildings/holland/buildings/plaster_2x1_01/plaster_2x1_01.rgd', 'house'],
  ['ebps/races/axis/buildings/axis_bunker.rgd', 'upgrade'], ['ebps/races/allies_commonwealth/buildings/glider_fhq.rgd', 'territory'],
]) verify(points.some(point => point.blueprint === relative && point.kind === kind), `${relative}: not a point of kind ${kind}`);
verify(points.some(point => point.blueprint === 'ebps/races/axis/buildings/axis_bunker.rgd' && point.radius === 25
  && point.upgrade === 'upgrade/axis_defense_32.rgd'), 'The bunker: 25 m after upgrade/axis_defense_32');
for (const relative of ['ebps/races/allies/vehicles/m3_halftrack.rgd', 'ebps/races/axis/vehicles/sdkfz_251_halftrack.rgd',
  'ebps/races/axis/vehicles/sdkfz_251_halftrack_rebuilt.rgd', 'ebps/races/axis_panzer_elite/vehicles/250_light_halftrack.rgd',
  'ebps/races/axis_panzer_elite/vehicles/250_light_halftrack_rebuilt.rgd']) verify(vehicles.includes(relative), `${relative}: not left out`);

// --- The engineers ---------------------------------------------------------------------------
const engineers = blueprints('sbps/races').filter(relative => ENGINEER.test(basename(relative)) && !/test/.test(basename(relative)));
for (const relative of ['sbps/races/allies/soldiers/engineer_infantry.rgd', 'sbps/races/axis/soldiers/pioneer_squad.rgd',
  'sbps/races/allies_commonwealth/soldiers/sapper_squad.rgd']) verify(engineers.includes(relative), `${relative}: not an engineer squad`);
verify(!engineers.some(relative => relative.includes('/axis_panzer_elite/')), 'The Panzer Elite have no engineers');

// --- The engineer mark (scripts/lib/smart-retreat.js) -------------------------------------------------
// The layer marks the engineers config/smart-retreat.json lists, which this build writes: a change to
// the list takes a second --write before the layer reads it.
const markLayer = require('./lib/smart-retreat');
verify(markLayer.ENGINEERS.size === engineers.length && engineers.every(relative => markLayer.ENGINEERS.has(relative)),
  'config/smart-retreat.json lists other engineers than this build finds: run --write again');
const previousFiles = new Map((previousReport?.files ?? []).map(item => [item.file, item.sha256]));
// An engineer squad is this build's when the mod source holds no file for it, the stock bytes or this
// build's earlier output; any other file belongs to the build that wrote it, which applies the layer: a
// squad no stock file has is a copy (the Royal Engineers' sappers of Blitzkrieg's repair carrier, which
// scripts/build-blitzkrieg-vehicles.js copies).
function writtenHere(relative) {
  if (!fs.existsSync(path.join(lib.vanilla, relative))) return false;
  const filename = path.join(lib.source, relative);
  if (!fs.existsSync(filename)) return true;
  const current = fs.readFileSync(filename);
  return current.equals(lib.readVanilla(relative)) || previousFiles.get(relative) === lib.sha(current);
}
const engineerFiles = engineers.filter(writtenHere).map(relative => {
  const original = lib.readVanilla(relative);
  const data = structuredClone(lib.parse(original).gameData);
  markLayer.apply(relative, data);
  // The garrison height, the last squad layer (scripts/lib/garrison-occupants.js).
  garrisonOccupants.applySquad(relative, data);
  return {relative, candidate: lib.rebuild(original, data)};
});
for (const relative of engineers) {
  const own = engineerFiles.find(file => file.relative === relative);
  verify(markLayer.marked(own ? lib.parse(own.candidate).gameData : readData(relative)),
    `${relative}: no engineer mark (the build that writes it must apply scripts/lib/smart-retreat.js)`);
}
const twice = blueprints('sbps').filter(relative => !engineers.includes(relative) && markLayer.marked(readData(relative)));
verify(twice.length === 0, `squads that hold a retreat type twice, read as engineers: ${twice.join(', ')}`);

// --- SCAR -----------------------------------------------------------------------------------------
const scarData = [
  `\tinterval = ${luaNumber(INTERVAL)},`,
  `\t-- Reinforcement points {blueprint, reinforce radius, kind[, upgrade]}: ${points.length}, of them ${count('truck')} British trucks, ${count('house')} houses, ${count('upgrade')} made by an upgrade and ${count('territory') + count('supply')} by the ground they stand on.`,
  '\tpoints = {',
  ...points.map(point => `\t\t{"${luaPath(point.blueprint)}", ${luaNumber(point.radius)}, "${point.kind}"${point.upgrade ? `, "${luaPath(point.upgrade)}"` : ''}},`),
  '\t},',
  '\t-- A British truck is set up while it has the first upgrade and not the second.',
  `\tset_up = "${luaPath(SET_UP)}",`,
  `\tpacked = "${luaPath(PACKED)}",`,
  '\t-- A house is a point once it has one of these.',
  '\tconversions = {',
  ...conversions.map(relative => `\t\t"${luaPath(relative)}",`),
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
  note: 'Written by scripts/build-smart-retreat.js (docs/smart-retreat.md): the reinforcement points a retreating squad may go to (its own and its teammates\'), each with its reinforce radius and kind (always; a British truck while set up; a house once converted; a blueprint an upgrade gives a radius, while its player owns that upgrade; a glider while it stands in its player\'s territory, or supplied territory), the vehicles left out but the British trucks (they move and are often at the front: the half-tracks, Blitzkrieg\'s WC54 ambulance), the engineer squads (marked in their squad data, scripts/lib/smart-retreat.js, so that the engine module\'s retreat choice leaves them the stock retreat to their HQ), and the upgrades that tell a truck\'s and a house\'s state. The SCAR module publishes the active points to the engine module, which chooses a retreat\'s nearest one; the Replacement Depot refills at the same points.',
  settings: {interval_seconds: INTERVAL},
  truck_upgrades: {set_up: SET_UP, packed: PACKED}, conversions,
  points, vehicles_left_out: vehicles, engineers,
}, null, 2) + '\n';

// --- Write or verify --------------------------------------------------------------------------
// scarutil.scar is shared with the other SCAR modules' builds: their earlier texts may be replaced.
const otherReports = ['garrison-repair', 'base-reinforcement', 'squad-weapons', 'weapon-production', 'crew-flight']
  .map(name => path.join(lib.kit, `reports/${name}-verification.json`)).filter(file => fs.existsSync(file))
  .map(file => JSON.parse(fs.readFileSync(file, 'utf8')));
const knownData = new Set([...otherReports.flatMap(r => r.data_files ?? []), ...(previousReport?.data_files ?? [])].map(item => `${item.file}|${item.sha256}`));
if (write) {
  for (const file of engineerFiles) {
    const filename = path.join(lib.source, file.relative);
    const earlier = fs.existsSync(filename) && previousFiles.get(file.relative) === lib.sha(fs.readFileSync(filename)) ? [fs.readFileSync(filename)] : [];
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
for (const {relative, text} of dataFiles) {
  verify(fs.existsSync(dataPath(relative)) && fs.readFileSync(dataPath(relative), 'latin1') === text, `${relative} differs from the plan`);
}
verify(fs.existsSync(path.join(lib.kit, CONFIG)) && fs.readFileSync(path.join(lib.kit, CONFIG), 'utf8') === configText, `${CONFIG} differs from the plan`);
for (const file of engineerFiles) {
  const filename = path.join(lib.source, file.relative);
  verify(fs.existsSync(filename) && fs.readFileSync(filename).equals(file.candidate), `${file.relative} differs from the plan`);
}
if (fs.existsSync(dataPath(scarutil.path))) {
  const lines = fs.readFileSync(dataPath(scarutil.path), 'latin1').split(/\r?\n/);
  verify(lines.filter(line => line === importLine).length === 1, `${scarutil.path}: imports ${importLine} once`);
}

if (write && !failures.length) {
  fs.writeFileSync(reportPath, JSON.stringify({
    ok: true, design: 'docs/smart-retreat.md', settings: CONFIG,
    points: {total: points.length, always: count('always'), trucks: count('truck'), houses: count('house'), upgrades: count('upgrade'), ground: count('territory') + count('supply')},
    vehicles_left_out: vehicles.length, engineers: engineers.length,
    scar: {module: MODULE, import: importLine, interval: INTERVAL},
    data_files: dataFiles.map(({relative, text}) => ({file: relative, sha256: lib.sha(Buffer.from(text, 'latin1'))})),
    files: engineerFiles.map(({relative, candidate}) => ({file: relative, sha256: lib.sha(candidate)})),
    runtime_test: 'python scripts/run-runtime-test.py smart_retreat --race <race> --enemy-race <race> --ally-race <race> --game-option SLOC=1 --win-condition zannihilate (tests/runtime/cases/smart_retreat.scar)',
  }, null, 2) + '\n');
}
if (failures.length) {
  console.error(failures.map(failure => `FAIL ${failure}`).join('\n'));
  process.exit(1);
}
console.log(JSON.stringify({ok: true, mode: write ? 'source written' : 'source verified',
  points: {total: points.length, always: count('always'), trucks: count('truck'), houses: count('house'), upgrades: count('upgrade'), ground: count('territory') + count('supply')},
  vehicles_left_out: vehicles, engineers: engineers.length}, null, 2));
