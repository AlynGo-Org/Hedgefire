'use strict';
// Squad weapons (docs/squad-weapons.md): one special weapon per man of the full squad, repeatable
// weapon packages and a Drop button per weapon type. Settings: config/squad-weapons.json; the squad
// change: scripts/lib/squad-weapons.js. In-game tests: tests/runtime/cases/squad_weapons_drop.scar,
// squad_weapons_capacity.scar.
//
//   node scripts/build-squad-weapons.js --write   build items, packages, abilities, marks, squads, strings, SCAR
//   node scripts/build-squad-weapons.js --check   verify the mod source matches the plan
//
// Writes:
// - every weapon slot item of a drop type or of an in-scope squad's weapon package with slot_size 1,
//   and every tool with capacity.tool_slot_size;
// - every weapon package of an in-scope squad without its stock caps (local_max_limit 0; the
//   free-slot and owned-count requirements become required_none), the tool packages one per squad,
//   the British one-of-three groups as "the others absent" requirements, a companion upgrade for
//   each listed package (the stock one then hides itself once bought);
// - the order marks (copies of upgrade/ability_lock_out), the Drop abilities per type and cell, and
//   the hidden removal abilities per slot item of a drop type;
// - every in-scope squad that no other build writes: the stock file with the veterancy and squad
//   weapons layers (squads another build writes take the layer there; --check verifies all);
// - the `squad-weapons` strings, Data/scar/hedgefire_squad_weapons.scar from
//   scripts/templates/squad-weapons.scar, the mod's scarutil.scar, and
//   reports/squad-weapons-verification.json (with --write).
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const lib = require('./lib/rgd-edit');
const localization = require('./lib/localization');
const scarutil = require('./lib/scarutil');
const veterancy = require('./lib/veterancy');
const layer = require('./lib/squad-weapons');
const commandCards = require('./lib/command-cards');
const weaponProduction = require('./lib/weapon-production');
const blitzkriegVehicles = require('./lib/blitzkrieg-vehicles');
const infantryBehaviour = require('./lib/infantry-behaviour');
const sniperSpotter = require('./lib/sniper-spotter');
const smartRetreat = require('./lib/smart-retreat');
const garrisonOccupants = require('./lib/garrison-occupants');

const args = process.argv.slice(2);
assert(args.length === 1 && ['--write', '--check'].includes(args[0]), 'Use --write or --check');
const write = args[0] === '--write';
const config = layer.config;
const {toRef, toRelative} = layer;
const get = (table, name) => table?.entries?.find(entry => entry.name === name)?.value;
const tables = table => (table?.entries ?? []).filter(entry => entry.value?.entries);
const refs = table => (table?.entries ?? []).filter(e => typeof e.value === 'string' && e.value.endsWith('.lua')).map(e => e.value);
const bare = value => toRelative(value ?? '').replace(/\.rgd$/, '');
const luaPath = relative => relative.replace(/\.rgd$/, '.lua');
const slotNumber = name => Number(/_(\d+)$/.exec(name ?? '')?.[1]);
const walk = folder => fs.readdirSync(folder, {withFileTypes: true}).flatMap(entry =>
  entry.isDirectory() ? walk(path.join(folder, entry.name)) : entry.name.endsWith('.rgd') ? [path.join(folder, entry.name)] : []);
const vanillaData = relative => lib.parse(lib.readVanilla(relative)).gameData;
const NO_ACTION = 'action\\upgrade_action\\no_action.lua';
const SLOT_ITEM_ADD = 'action\\upgrade_action\\slot_item_add.lua';
const SLOT_ITEM_REMOVE = 'action\\upgrade_action\\slot_item_remove.lua';
const UPGRADE_ADD = 'action\\ability_action\\upgrade_add.lua';
const REQUIRED_NONE = 'requirements\\required_none.lua';
const SLOT_SIZE = 'requirements\\required_slot_item_size.lua';
const SLOT_ITEM = 'requirements\\required_slot_item.lua';
const SQUAD_UPGRADE = 'requirements\\required_squad_upgrade.lua';
const BINARY = 'requirements\\required_binary_expr.lua';
const firstId = localization.firstId('squad-weapons');
const STRINGS_PER_TYPE = 3;
const tools = new Set(config.tools);
const dropItems = new Set(config.types.flatMap(type => type.items));

// --- Squads in scope -----------------------------------------------------------------------
const vanillaSquads = walk(path.join(lib.vanilla, 'sbps')).map(f => path.relative(lib.vanilla, f).replaceAll('\\', '/'));
const modSquads = walk(path.join(lib.source, 'sbps')).map(f => path.relative(lib.source, f).replaceAll('\\', '/')).filter(r => !fs.existsSync(path.join(lib.vanilla, r)));
const squads = [...vanillaSquads, ...modSquads].sort().map(relative => ({relative, data: layer.fileData(relative)})).filter(squad => layer.inScope(squad.relative, squad.data));
assert.equal(squads.filter(s => !modSquads.includes(s.relative)).length, config.expect.squads, `${config.expect.squads} item-carrying stock squads`);

// --- Packages ------------------------------------------------------------------------------
const isWeapon = item => !tools.has(item) && (dropItems.has(item) || Boolean(get(get(get(vanillaData(item), 'slot_item_bag'), 'weapon'), 'weapon')));
const addedItems = bag => tables(get(bag, 'actions')).map(e => e.value).filter(node => node.reference === SLOT_ITEM_ADD).map(node => toRelative(get(node, 'slot_item')));
const packages = new Map();
for (const squad of squads) {
  for (const ref of refs(get(get(squad.data, 'squad_upgrade_ext'), 'upgrades'))) {
    const relative = toRelative(ref);
    if (!relative.startsWith('upgrade/') || !fs.existsSync(path.join(lib.vanilla, relative))) continue;
    const items = addedItems(lib.field(vanillaData(relative), 'upgrade_bag').value);
    if (!items.length) continue;
    const kind = items.some(isWeapon) ? 'weapon' : items.every(item => tools.has(item)) ? 'tool' : 'other';
    if (!packages.has(relative)) packages.set(relative, {relative, items, kind, squads: []});
    packages.get(relative).squads.push(squad.relative);
  }
}
for (const pkg of config.companions) assert.equal(packages.get(pkg)?.kind, 'weapon', `${pkg}: a companion needs a weapon package`);
for (const pkg of config.one_per_squad) assert.equal(packages.get(pkg)?.kind, 'tool', `${pkg}: not a tool package`);
for (const pkg of config.one_of.flat()) assert(packages.has(pkg), `${pkg}: no in-scope squad offers it`);

function squadUpgrade(relative, present) {
  const node = lib.instance(SQUAD_UPGRADE);
  lib.setField(node, 'upgrade_name', toRef(relative));
  lib.setField(node, 'is_present', present);
  lib.setField(node, 'reason', 'usage_and_display');
  return node;
}
function putRequirement(requirements, node, relative) {
  const free = tables(requirements).filter(e => e.value.reference === REQUIRED_NONE).sort((a, b) => slotNumber(a.name) - slotNumber(b.name))[0];
  assert(free, `${relative}: no free requirement slot`);
  lib.replaceNode(requirements, free.name, node);
}
const hasSquadUpgrade = (requirements, relative, present) => tables(requirements).some(e =>
  e.value.reference === SQUAD_UPGRADE && bare(get(e.value, 'upgrade_name')) === bare(relative) && get(e.value, 'is_present') === present);

// The package's data with this feature's changes, before the stock file hides itself.
function packageData(relative) {
  const data = structuredClone(vanillaData(relative));
  const bag = lib.field(data, 'upgrade_bag').value;
  const requirements = lib.field(bag, 'requirements').value;
  const entry = packages.get(relative);
  if (entry?.kind === 'weapon') {
    lib.setField(bag, 'local_max_limit', config.companions.includes(relative) ? 1 : 0);
    for (const e of tables(requirements)) {
      const slots = e.value.reference === SLOT_SIZE;
      const owned = e.value.reference === SLOT_ITEM && entry.items.includes(toRelative(get(e.value, 'slot_item') ?? ''));
      if (slots || owned) lib.replaceNode(requirements, e.name, lib.instance(REQUIRED_NONE));
    }
  }
  if (config.one_per_squad.includes(relative)) lib.setField(bag, 'local_max_limit', 1);
  for (const other of config.one_of.find(group => group.includes(relative))?.filter(item => item !== relative) ?? []) {
    if (!hasSquadUpgrade(requirements, other, false)) putRequirement(requirements, squadUpgrade(other, false), relative);
  }
  return data;
}
const packageFiles = [];
const companionFiles = [];
const packagePaths = [...new Set([...[...packages.values()].filter(p => p.kind === 'weapon').map(p => p.relative), ...config.one_per_squad, ...config.one_of.flat()])].sort();
for (const relative of packagePaths) {
  const base = packageData(relative);
  const stock = structuredClone(base);
  if (config.companions.includes(relative)) {
    putRequirement(lib.field(lib.field(stock, 'upgrade_bag').value, 'requirements').value, squadUpgrade(relative, false), relative);
    const companion = structuredClone(base);
    const bag = lib.field(companion, 'upgrade_bag').value;
    lib.setField(bag, 'local_max_limit', 0);
    const actions = lib.field(bag, 'actions').value;
    for (const e of tables(actions)) if (![SLOT_ITEM_ADD, NO_ACTION].includes(e.value.reference)) lib.replaceNode(actions, e.name, lib.instance(NO_ACTION));
    putRequirement(lib.field(bag, 'requirements').value, squadUpgrade(relative, true), relative);
    companionFiles.push({relative: layer.companionRelative(relative), candidate: lib.rebuild(lib.readVanilla(relative), companion)});
  }
  commandCards.edit(relative, stock);  // the page its squad shows it on (config/command-cards.json)
  packageFiles.push({relative, candidate: lib.rebuild(lib.readVanilla(relative), stock)});
}

// --- Items -----------------------------------------------------------------------------------
const weaponItems = new Set([...dropItems, ...[...packages.values()].filter(p => p.kind === 'weapon').flatMap(p => p.items.filter(item => !tools.has(item)))]);
// An item no stock file has is a copy another build writes with its one slot (Blitzkrieg's weapons,
// scripts/build-blitzkrieg-weapons.js); it is read from the mod source.
const copied = relative => !fs.existsSync(path.join(lib.vanilla, relative));
const itemData = relative => copied(relative) ? lib.parse(lib.readSource(relative)).gameData : vanillaData(relative);
const itemFiles = [];
for (const relative of [...weaponItems, ...tools].sort()) {
  if (copied(relative)) {
    assert.equal(get(lib.field(itemData(relative), 'slot_item_bag').value, 'slot_size'), config.capacity.weapon_slot_size, `${relative}: the copy takes more than one slot`);
    continue;
  }
  const data = structuredClone(vanillaData(relative));
  const bag = lib.field(data, 'slot_item_bag').value;
  assert.equal(get(bag, 'owner_type'), 'squad', `${relative}: not a squad item`);
  const size = tools.has(relative) ? config.capacity.tool_slot_size : config.capacity.weapon_slot_size;
  if (get(bag, 'slot_size') === size) continue;
  const from = get(bag, 'slot_size');
  lib.setField(bag, 'slot_size', size);
  itemFiles.push({relative, from, to: size, candidate: lib.rebuild(lib.readVanilla(relative), data)});
}
const groundOf = item => {
  const ground = get(lib.field(itemData(item), 'slot_item_bag').value, 'drop_item_entity');
  assert(ground, `${item}: no ground entity`);
  return toRelative(ground);
};

// --- Squads written here, and the layer of every squad ----------------------------------------
const reportPath = path.join(lib.kit, 'reports/squad-weapons-verification.json');
const previousReport = fs.existsSync(reportPath) ? JSON.parse(fs.readFileSync(reportPath, 'utf8')) : null;
const previousFiles = new Map((previousReport?.files ?? []).map(item => [item.file, item.sha256]));
const garrisonSquads = new Set(JSON.parse(fs.readFileSync(path.join(lib.kit, 'reports/garrison-repair-verification.json'), 'utf8')).squads.map(s => s.file));
// Who writes a squad is fixed by responsibility: garrison repair writes its engineers and Panzer
// Grenadiers, build-veterancy.js every squad its layer plans for, the Elite Mortar build its own
// squad (not a stock file); this build writes the rest.
function ownership(relative) {
  if (garrisonSquads.has(relative) || !fs.existsSync(path.join(lib.vanilla, relative))) return 'external';
  return veterancy.plan(relative, vanillaData(relative)) ? 'external' : 'own';
}
// The data without this layer and with its counts zeroed: an earlier build of the layer leaves the
// same picture, so such a file may be replaced; an edit elsewhere in the file may not.
function withoutLayer(data) {
  const copy = layer.strip(data);
  const slots = get(copy, 'squad_item_slot_ext');
  if (slots) {
    lib.setField(slots, 'num_slots', 0);
    lib.setField(slots, 'can_pick_up', false);
  }
  const ext = get(copy, 'squad_upgrade_ext');
  if (ext && typeof get(ext, 'number_of_slots') === 'number') lib.setField(ext, 'number_of_slots', 0);
  return JSON.stringify(lib.canonical(copy));
}
const squadFiles = [];
const squadEntries = squads.map(({relative}) => {
  if (ownership(relative) === 'own') {
    const original = lib.readVanilla(relative);
    const data = structuredClone(lib.parse(original).gameData);
    veterancy.apply(relative, data);
    const entry = layer.apply(relative, data);
    // The weapon production layer (scripts/lib/weapon-production.js; build-weapon-production.js
    // --check verifies it): it hides a shop's own squads while a page is open.
    weaponProduction.apply(relative, data);
    blitzkriegVehicles.apply(relative, data);
    // The infantry behaviour layer (scripts/lib/infantry-behaviour.js; build-infantry-behaviour.js
    // --check verifies it): a close-range squad gets the close-range attack plan.
    infantryBehaviour.apply(relative, data);
    sniperSpotter.apply(relative, data);
    smartRetreat.apply(relative, data);
    // The garrison height (scripts/lib/garrison-occupants.js; build-garrison-occupants.js --check verifies it).
    garrisonOccupants.applySquad(relative, data);
    const candidate = lib.rebuild(original, data);
    const filename = path.join(lib.source, relative);
    const current = fs.existsSync(filename) ? fs.readFileSync(filename) : null;
    const earlier = current && withoutLayer(lib.parse(current).gameData) === withoutLayer(data) ? [current] : [];
    squadFiles.push({relative, candidate, earlier});
    return {...entry, written_by: 'build-squad-weapons.js'};
  }
  const filename = path.join(lib.source, relative);
  assert(fs.existsSync(filename), `${relative}: written by another build; run that build first`);
  return {...layer.apply(relative, layer.strip(lib.parse(fs.readFileSync(filename)).gameData)), written_by: 'another build (it applies scripts/lib/squad-weapons.js)'};
});

// --- Marks and abilities ----------------------------------------------------------------------
const markFiles = config.types.map(type => ({relative: layer.markRelative(type.id), candidate: lib.readVanilla(config.mark_template)}));
const stringId = (index, field) => firstId + index * STRINGS_PER_TYPE + field;
function slotItemRequirement(item) {
  const node = lib.instance(SLOT_ITEM);
  lib.setField(node, 'slot_item', toRef(item));
  lib.setField(node, 'min_owned', 1);
  lib.setField(node, 'display_requirement', true);
  lib.setField(node, 'reason', 'usage_and_display');
  return node;
}
function anyOf(items) {
  if (items.length === 1) return slotItemRequirement(items[0]);
  const node = lib.instance(BINARY);
  lib.setField(node, 'operation', 'or');
  lib.setField(node, 'reason', 'usage_and_display');
  lib.replaceNode(lib.field(node, 'requirement_table_1').value, 'required_1', slotItemRequirement(items[0]));
  lib.replaceNode(lib.field(node, 'requirement_table_2').value, 'required_1', anyOf(items.slice(1)));
  return node;
}
function abilityBase() {
  const data = structuredClone(vanillaData(config.ability_template));
  const bag = lib.field(data, 'ability_bag').value;
  for (const list of tables(get(bag, 'action_list'))) {
    assert(tables(list.value).every(e => e.value.reference === 'action\\ability_action\\no_action.lua'), `${config.ability_template}: ${list.name} must be empty`);
  }
  return {data, bag};
}
const cellsUsed = new Map(config.types.map(type => [type.id, new Set()]));
// A squad the rule leaves with no slot (cells null) gets no Drop button and is not listed as lacking one.
for (const entry of squadEntries) for (const type of config.types) if (entry.cells && entry.cells[type.role] !== null) cellsUsed.get(type.id).add(entry.cells[type.role]);
const withoutDrop = squadEntries.filter(entry => entry.cells && (entry.cells.anti_tank === null || entry.cells.machine_gun === null)).map(entry => entry.relative);
const abilityFiles = [];
config.types.forEach((type, index) => {
  for (const cell of [...cellsUsed.get(type.id)].sort((a, b) => parseInt(a, 10) - parseInt(b, 10))) {
    const {data, bag} = abilityBase();
    const place = layer.placeOf(cell);
    lib.setField(bag, 'ui_group_position', place.cell);
    lib.setField(bag, 'enable_in_hold', false);
    const ui = lib.field(bag, 'ui_info').value;
    lib.setField(ui, 'icon_name', `abilities\\hedgefire_drop_${type.id}`);
    lib.setField(ui, 'hotkey_name', '');
    lib.setField(ui, 'screen_name', stringId(index, 0));
    lib.setField(ui, 'help_text', stringId(index, 1));
    lib.setField(ui, 'extra_text', stringId(index, 2));
    lib.replaceNode(lib.field(bag, 'requirements').value, 'required_1', anyOf(type.items));
    commandCards.setCard(bag, {page: place.page}, type.id);  // off the other page of a card, whose orders take the cell
    const add = lib.replaceNode(lib.fieldAt(bag, ['action_list', 'start_self_actions']).value, 'action_01', lib.instance(UPGRADE_ADD));
    lib.setField(add, 'upgrade', toRef(layer.markRelative(type.id)));
    abilityFiles.push({relative: layer.abilityRelative(type.id, cell), candidate: lib.rebuild(lib.readVanilla(config.ability_template), data)});
  }
});
for (const item of [...dropItems].sort()) {
  const {data, bag} = abilityBase();
  lib.setField(bag, 'ui_group_position', 0);
  lib.setField(bag, 'enable_in_hold', true);
  const ui = lib.field(bag, 'ui_info').value;
  for (const field of ['icon_name', 'hotkey_name']) lib.setField(ui, field, '');
  for (const field of ['screen_name', 'help_text', 'extra_text']) lib.setField(ui, field, 0);
  lib.replaceNode(lib.field(bag, 'requirements').value, 'required_1', lib.instance(REQUIRED_NONE));
  const start = lib.fieldAt(bag, ['action_list', 'start_self_actions']).value;
  for (const slot of tables(start).map(e => e.name)) {
    const node = lib.replaceNode(start, slot, lib.instance(SLOT_ITEM_REMOVE));
    lib.setField(node, 'slot_item', toRef(item));
    lib.setField(node, 'fire_and_forget', true);
  }
  abilityFiles.push({relative: layer.removalRelative(item), candidate: lib.rebuild(lib.readVanilla(config.ability_template), data)});
}

// --- Strings and SCAR --------------------------------------------------------------------------
const strings = config.types.flatMap(type => [`Drop ${type.plural}`,
  `Puts every ${type.noun} the squad holds on the ground beside it.`, 'Any squad, own or enemy, can pick it up.']);
const offsets = config.scar.rings.flatMap(radius => [0, 1, 2, 3, 4, 5, 6, 7].map(step =>
  [Math.cos(step * Math.PI / 4), Math.sin(step * Math.PI / 4)].map(value => Number((value * radius).toFixed(4)))));
// Every gun a crew pushes (config pick_up.towed), the stock ones and the mod's: a capture squad names none,
// so the list is not read from the squads.
const ebpsFiles = [...new Set([lib.vanilla, lib.source].flatMap(root => walk(path.join(root, 'ebps'))
  .map(file => path.relative(root, file).replaceAll('\\', '/'))))].sort();
const towedGuns = ebpsFiles.filter(relative =>
  get(get(layer.fileData(relative), 'team_weapon_ext'), 'team_weapon_type') === config.pick_up.towed);
assert(towedGuns.length, 'no towed gun found');
// Every item a thing on the ground gives who picks it up (slotitem_ext on_pickup_actions, at any depth: a
// supply drop's is inside another action).
const slotItems = table => [get(table, 'slot_item'), ...tables(table).flatMap(entry => slotItems(entry.value))].filter(Boolean);
const pickedItems = [...new Set(ebpsFiles.flatMap(relative =>
  slotItems(get(get(layer.fileData(relative), 'slotitem_ext'), 'on_pickup_actions'))))].sort();
assert(pickedItems.length, 'no item on the ground found');
const scarData = [
  `\tinterval = ${config.scar.interval},`,
  `\tset_up_after = ${config.scar.set_up_after},`,
  `\tset_up_tries = ${config.scar.set_up_tries},`,
  `\toffsets = {${offsets.map(([x, z]) => `{${x}, ${z}}`).join(', ')}},`,
  '\ttypes = {',
  ...config.types.map(type => `\t\t{id = "${type.id}", mark = BP_GetUpgradeBlueprint("${luaPath(layer.markRelative(type.id))}"), items = {\n` +
    type.items.map(item => `\t\t\t{item = BP_GetSlotItemBlueprint("${luaPath(item)}"), ground = BP_GetEntityBlueprint("${luaPath(groundOf(item))}"), remove = BP_GetAbilityBlueprint("${luaPath(layer.removalRelative(item))}")},`).join('\n') +
    '\n\t\t}},'),
  '\t},',
  '\tguns = {',
  ...towedGuns.map(gun => `\t\tBP_GetEntityBlueprint("${luaPath(gun)}"),`),
  '\t},',
  '\tpicked = {',
  ...pickedItems.map(item => `\t\tBP_GetSlotItemBlueprint("${item.replaceAll('\\', '/')}"),`),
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

// --- Write or verify ---------------------------------------------------------------------------
const files = [...itemFiles, ...packageFiles, ...companionFiles, ...markFiles, ...abilityFiles, ...squadFiles];
const otherReports = ['reports/garrison-repair-verification.json', 'reports/base-reinforcement-verification.json']
  .map(file => path.join(lib.kit, file)).filter(file => fs.existsSync(file)).map(file => JSON.parse(fs.readFileSync(file, 'utf8')));
const knownData = new Set([...otherReports.flatMap(r => r.data_files ?? []), ...(previousReport?.data_files ?? [])].map(item => `${item.file}|${item.sha256}`));
if (write) {
  for (const file of files) {
    const filename = path.join(lib.source, file.relative);
    const earlier = fs.existsSync(filename) && lib.sha(fs.readFileSync(filename)) === previousFiles.get(file.relative) ? [fs.readFileSync(filename)] : [];
    lib.writeSource(file.relative, file.candidate, [...earlier, ...(file.earlier ?? [])]);
  }
  // A file an earlier build of this feature wrote and this plan no longer has (a type or a size
  // taken out of the configuration) goes, but only while it is exactly what that build wrote;
  // otherwise another build owns it now, or it was edited, and it stays for its owner to check.
  const planned = new Set(files.map(file => file.relative));
  for (const [relative, sha] of previousFiles) {
    const filename = path.join(lib.source, relative);
    if (planned.has(relative) || !fs.existsSync(filename) || lib.sha(fs.readFileSync(filename)) !== sha) continue;
    fs.unlinkSync(filename);
  }
  localization.writeFeatureStrings('squad-weapons', strings, previousReport?.strings ? [previousReport.strings] : []);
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
for (const {relative} of squads) {
  const filename = path.join(lib.source, relative);
  if (!fs.existsSync(filename)) { failures.push(`${relative}: not in the mod source`); continue; }
  const current = lib.parse(fs.readFileSync(filename)).gameData;
  const again = layer.strip(current);
  layer.apply(relative, again);
  verify(JSON.stringify(lib.canonical(again)) === JSON.stringify(lib.canonical(current)), `${relative} lacks the squad weapons layer: rebuild the feature that writes it`);
}
try { localization.checkFeatureStrings('squad-weapons', strings); } catch (error) { failures.push(error.message); }
for (const {relative, text} of dataFiles) {
  verify(fs.existsSync(dataPath(relative)) && fs.readFileSync(dataPath(relative), 'latin1') === text, `${relative} differs from the plan`);
}

if (write && !failures.length) {
  const report = {
    ok: true, design: 'docs/squad-weapons.md', base: 'Original Tales of Valor 2.602',
    items: itemFiles.map(({relative, from, to}) => ({file: relative, slot_size: [from, to]})),
    packages: [...packages.values()].map(p => ({file: p.relative, kind: p.kind, gives: p.items, squads: p.squads.length,
      written: packagePaths.includes(p.relative), companion: config.companions.includes(p.relative) ? layer.companionRelative(p.relative) : null})),
    squads: squadEntries,
    squads_without_a_drop_cell: withoutDrop,
    abilities: abilityFiles.map(file => file.relative),
    scar: {module: config.scar.module, import: importLine, interval: config.scar.interval},
    files: files.map(({relative, candidate}) => ({file: relative, sha256: lib.sha(candidate)})),
    data_files: dataFiles.map(({relative, text}) => ({file: relative, sha256: lib.sha(Buffer.from(text, 'latin1'))})),
    strings: localization.featureEntries('squad-weapons'),
    runtime_tests: ['python scripts/run-runtime-test.py squad_weapons_drop --race <race> --game-option SLOC=1',
      'python scripts/run-runtime-test.py squad_weapons_capacity --race <race> --timeout 900',
      'python scripts/run-runtime-test.py squad_weapons_crews --race <race> --enemy-race <other side> --game-option SLOC=1 --timeout 900'],
  };
  fs.writeFileSync(reportPath, JSON.stringify(report, null, 2) + '\n');
}
if (failures.length) {
  console.error(failures.map(failure => `FAIL ${failure}`).join('\n'));
  process.exit(1);
}
console.log(JSON.stringify({ok: true, mode: write ? 'source written' : 'source verified', items: itemFiles.length,
  packages: packageFiles.length, companions: companionFiles.length, abilities: abilityFiles.length,
  squads: {in_scope: squads.length, written_here: squadFiles.length, without_a_drop_cell: withoutDrop}}, null, 2));
