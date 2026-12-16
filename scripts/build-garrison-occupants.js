'use strict';
// Garrison occupants (docs/garrison-occupants.md; settings config/garrison-occupants.json; the layers
// scripts/lib/garrison-occupants.js). A structure looks for its occupants' targets as far as their weapons reach,
// they see and reach 10 % farther for the height, and houses and headquarters
// hold twice the soldiers.
//
//   node scripts/build-garrison-occupants.js --write   write the height ability, the structures and squads no other
//                                                      build writes, and the report
//   node scripts/build-garrison-occupants.js --check   rebuild and compare with the mod source; verify that every
//                                                      structure and squad of the layers in the mod source carries them
//
// A layer file is this build's when the mod source holds no file for it, the stock bytes, or this build's earlier
// output; any other file belongs to the build that wrote it, which applies the layer (structures:
// build-garrison-repair.js and build-base-reinforcement.js; squads: every squad-writing build). A squad written
// here takes every squad layer, in the order every squad-writing build applies them. The weapon shops' stand-ins
// (config/weapon-production.json, standin) are no soldiers: no squad layer takes them.
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const lib = require('./lib/rgd-edit');
const layer = require('./lib/garrison-occupants');
const veterancy = require('./lib/veterancy');
const squadWeapons = require('./lib/squad-weapons');
const weaponProduction = require('./lib/weapon-production');
const blitzkriegVehicles = require('./lib/blitzkrieg-vehicles');
const infantryBehaviour = require('./lib/infantry-behaviour');
const sniperSpotter = require('./lib/sniper-spotter');
const smartRetreat = require('./lib/smart-retreat');

const args = process.argv.slice(2);
if (args.length !== 1 || !['--write', '--check'].includes(args[0])) {
  console.error('Usage: node scripts/build-garrison-occupants.js --write | --check');
  process.exit(2);
}
const write = args[0] === '--write';
const config = layer.config;
const get = (table, name) => table?.entries?.find(entry => entry.name === name)?.value;
const tables = table => (table?.entries ?? []).filter(entry => entry.value?.entries);
const REQUIRED_NONE = 'requirements\\required_none.lua';
const REQUIRED_IN_STATE = 'requirements\\required_in_state.lua';
const APPLY_MODIFIERS = 'action\\ability_action\\apply_modifiers_action.lua';
const NO_ACTION = 'action\\ability_action\\no_action.lua';
const NO_MODIFIER = 'modifiers\\no_modifier.lua';
const reportPath = path.join(lib.kit, 'reports/garrison-occupants-verification.json');
const previous = fs.existsSync(reportPath) ? JSON.parse(fs.readFileSync(reportPath, 'utf8')) : null;
const previousFiles = new Map((previous?.files ?? []).map(item => [item.file, item.sha256]));
const failures = [];
const walk = dir => !fs.existsSync(dir) ? [] : fs.readdirSync(dir, {withFileTypes: true}).flatMap(entry =>
  entry.isDirectory() ? walk(path.join(dir, entry.name)) : entry.name.endsWith('.rgd') ? [path.join(dir, entry.name)] : []);
const relativeTo = (root, file) => path.relative(root, file).split(path.sep).join('/');
const sourceData = relative => {
  const filename = path.join(lib.source, relative);
  return fs.existsSync(filename) ? lib.parse(fs.readFileSync(filename)).gameData : null;
};

function writtenHere(relative) {
  const filename = path.join(lib.source, relative);
  if (!fs.existsSync(filename)) return true;
  const current = fs.readFileSync(filename);
  const stock = path.join(lib.vanilla, relative);
  return (fs.existsSync(stock) && current.equals(fs.readFileSync(stock))) || previousFiles.get(relative) === lib.sha(current);
}
// This build's earlier output may be replaced; any other custom file would have made the file another build's.
const earlier = relative => {
  const filename = path.join(lib.source, relative);
  return fs.existsSync(filename) && previousFiles.get(relative) === lib.sha(fs.readFileSync(filename)) ? [fs.readFileSync(filename)] : [];
};

// --- The height ability ---------------------------------------------------------------------------
// Hidden, always on, enabled in a hold, cast by every soldier while the squad is garrisoned: sight on the
// soldier and weapon range on each infantry hardpoint, which end with the ability when the squad leaves.
function heightAbility() {
  const template = config.height.template;
  const original = lib.readVanilla(template);
  const data = structuredClone(lib.parse(original).gameData);
  const bag = lib.field(data, 'ability_bag').value;
  assert.equal(get(bag, 'activation'), 'always_on', `${template}: not always on`);
  assert.equal(get(bag, 'squad_caster'), 'all_entities', `${template}: not cast by every soldier`);
  lib.setField(bag, 'enable_in_hold', true);
  lib.setField(bag, 'ui_group_position', 0);
  const ui = lib.field(bag, 'ui_info').value;
  for (const field of ['icon_name', 'hotkey_name']) lib.setField(ui, field, '');
  for (const field of ['screen_name', 'help_text', 'extra_text']) assert.equal(get(ui, field), 0, `${template}: a text of its own (${field})`);
  const requirements = lib.field(bag, 'requirements').value;
  assert(tables(requirements).every(entry => entry.value.reference === REQUIRED_NONE), `${template}: requirements of its own`);
  const garrisoned = lib.instance(REQUIRED_IN_STATE);
  lib.setField(garrisoned, 'garrisoned', true);
  lib.setField(garrisoned, 'reason', 'usage');
  const first = tables(requirements).map(entry => entry.name).sort((a, b) => Number(a.split('_')[1]) - Number(b.split('_')[1]))[0];
  lib.replaceNode(requirements, first, garrisoned);
  const list = lib.field(bag, 'action_list').value;
  const acting = tables(list).flatMap(actions => tables(actions.value).filter(action => action.value.reference !== NO_ACTION)
    .map(action => `${actions.name}.${action.name}`));
  assert.deepEqual(acting, ['start_self_actions.action_01'], `${template}: one action, the start's first`);
  const apply = lib.fieldAt(list, ['start_self_actions', 'action_01']).value;
  assert.equal(apply.reference, APPLY_MODIFIERS, `${template}: its action applies modifiers`);
  assert.equal(get(apply, 'permanent'), false, `${template}: modifiers that outlast the ability`);
  assert.equal(get(apply, 'duration'), 0, `${template}: modifiers with a duration of their own`);
  const modifiers = lib.field(apply, 'modifiers').value;
  for (const slot of tables(modifiers)) lib.replaceNode(modifiers, slot.name, lib.instance(NO_MODIFIER));
  const planned = [
    veterancy.modifierNode('sight_radius_modifier', {value: config.height.sight_times, usage: 'multiplication', application: 'apply_to_entity'}),
    ...config.height.hardpoints.map(target => veterancy.modifierNode('range_weapon_modifier',
      {value: config.height.range_times, usage: 'multiplication', application: 'apply_to_weapon', target})),
  ];
  const slots = tables(modifiers).map(entry => entry.name).sort();
  assert(slots.length >= planned.length, `${template}: ${slots.length} modifier slots for ${planned.length} modifiers`);
  planned.forEach((node, i) => lib.replaceNode(modifiers, slots[i], node));
  return {relative: config.height.ability, kind: 'ability', candidate: lib.rebuild(original, data)};
}
const ability = heightAbility();
assert(writtenHere(ability.relative), `${ability.relative}: written by another build`);

// --- Structures -------------------------------------------------------------------------------------
const layerFiles = layer.layerFiles();
assert(layerFiles.length > 0, 'No structure infantry enter');
const structures = layerFiles.filter(writtenHere).map(relative => {
  const original = lib.readVanilla(relative);
  const data = structuredClone(lib.parse(original).gameData);
  layer.apply(relative, data);
  return {relative, kind: 'structure', candidate: lib.rebuild(original, data)};
});
const structureRows = layerFiles.map(relative => {
  const own = structures.find(file => file.relative === relative);
  const current = own ? lib.parse(own.candidate).gameData : sourceData(relative);
  const again = layer.strip(relative, structuredClone(current));
  const applied = layer.apply(relative, again);
  if (JSON.stringify(lib.canonical(again)) !== JSON.stringify(lib.canonical(current))) {
    failures.push(`${relative} lacks the structure layer: rebuild the feature that writes it`);
  }
  return {file: relative, kind: applied.kind, slots: applied.slots,
    written_by: own ? 'build-garrison-occupants.js' : 'another build (it applies scripts/lib/garrison-occupants.js)'};
});
// A structure copied from Blitzkrieg carries the layer too (its build applies it).
const modEntities = walk(path.join(lib.source, 'ebps')).map(file => relativeTo(lib.source, file)).filter(relative => !fs.existsSync(path.join(lib.vanilla, relative)));
for (const relative of modEntities.filter(relative => layer.isStructure(sourceData(relative)))) {
  const current = sourceData(relative);
  const again = structuredClone(current);
  layer.apply(relative, again);
  if (JSON.stringify(lib.canonical(again)) !== JSON.stringify(lib.canonical(current))) failures.push(`${relative} lacks the structure layer: rebuild the feature that writes it`);
}

// --- Squads -----------------------------------------------------------------------------------------
const standins = new Set(weaponProduction.config.shops.flatMap(shop => weaponProduction.weaponsOf(shop).filter(weapon => !weapon.squad)
  .map(weapon => weaponProduction.standinSquad(shop.army, weapon.id))));
const squadScope = (relative, data) => !standins.has(relative) && layer.squadInScope(data);
const stockSquads = walk(path.join(lib.vanilla, 'sbps')).map(file => relativeTo(lib.vanilla, file));
const modSquads = walk(path.join(lib.source, 'sbps')).map(file => relativeTo(lib.source, file)).filter(relative => !fs.existsSync(path.join(lib.vanilla, relative)));
const squads = stockSquads.filter(relative => squadScope(relative, lib.parse(lib.readVanilla(relative)).gameData) && writtenHere(relative)).map(relative => {
  const original = lib.readVanilla(relative);
  const data = structuredClone(lib.parse(original).gameData);
  veterancy.apply(relative, data);
  squadWeapons.apply(relative, data);
  weaponProduction.apply(relative, data);
  blitzkriegVehicles.apply(relative, data);
  infantryBehaviour.apply(relative, data);
  sniperSpotter.apply(relative, data);
  smartRetreat.apply(relative, data);
  const applied = layer.applySquad(relative, data);
  return {relative, kind: 'squad', slot: applied.slot, candidate: lib.rebuild(original, data)};
});
const squadRows = [...stockSquads, ...modSquads].map(relative => {
  const own = squads.find(file => file.relative === relative);
  const data = own ? lib.parse(own.candidate).gameData : sourceData(relative);
  if (!data) return null;
  const count = (get(get(data, 'squad_ability_ext'), 'abilities')?.entries ?? []).filter(entry => entry.value === layer.HEIGHT_REF).length;
  if (!squadScope(relative, data)) {
    if (count) failures.push(`${relative}: out of the squad layer's scope, but holds ${layer.HEIGHT_REF}`);
    return null;
  }
  if (!layer.carriesSquad(data)) failures.push(`${relative} holds ${layer.HEIGHT_REF} ${count} times, not once: rebuild the feature that writes it`);
  return {file: relative, written_by: own ? 'build-garrison-occupants.js' : 'another build (it applies scripts/lib/garrison-occupants.js)'};
}).filter(Boolean);

// --- Write or verify --------------------------------------------------------------------------------
const planned = [ability, ...structures, ...squads];
if (write) {
  for (const file of planned) lib.writeSource(file.relative, file.candidate, earlier(file.relative));
  // A file an earlier build wrote and this plan no longer has goes, while it is exactly that output.
  const plannedPaths = new Set(planned.map(file => file.relative));
  for (const [relative, sha] of previousFiles) {
    const filename = path.join(lib.source, relative);
    if (plannedPaths.has(relative) || !fs.existsSync(filename) || lib.sha(fs.readFileSync(filename)) !== sha) continue;
    fs.unlinkSync(filename);
  }
}
for (const file of planned) {
  const filename = path.join(lib.source, file.relative);
  if (!fs.existsSync(filename) || !fs.readFileSync(filename).equals(file.candidate)) failures.push(`Source differs from the plan: ${file.relative}`);
}

const count = kind => structureRows.filter(row => row.kind === kind).length;
const report = {
  ok: failures.length === 0, design: 'docs/garrison-occupants.md', settings: 'config/garrison-occupants.json',
  structures: structureRows.length, houses: count('house'), headquarters: count('headquarters'), squads: squadRows.length,
  occupants: config.occupants, height: config.height, house_slots_times: config.houses.slots_times, headquarters_slots_times: config.headquarters.slots_times,
  files: planned.map(file => ({file: file.relative, kind: file.kind, sha256: lib.sha(file.candidate)})),
  structure_layer: structureRows, squad_layer: squadRows, failures,
};
if (write) fs.writeFileSync(reportPath, `${JSON.stringify(report, null, 2)}\n`);
for (const failure of failures) console.log(`FAIL ${failure}`);
console.log(`${write ? 'Wrote' : 'Checked'} the height ability, ${structures.length} structures of ${structureRows.length} (${report.houses} houses, ${report.headquarters} headquarters) and ` +
  `${squads.length} squads of ${squadRows.length}; ${failures.length} failures`);
process.exit(failures.length ? 1 : 0);
