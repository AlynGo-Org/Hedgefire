'use strict';
// Blitzkrieg's vehicles in Hedgefire (docs/blitzkrieg-vehicles.md, "Design (2026-12-09)"): for every squad
// of the inventory (config/blitzkrieg-vehicles.json, written by scripts/inventory-blitzkrieg-vehicles.js)
// that the stock game lacks, Blitzkrieg's squad with every attribute file it names that only Blitzkrieg
// holds, recursively (the copier of scripts/lib/blitzkrieg-copy.js, which the team weapons share), with
// the owner's gates of 2026-12-09, on the stock scale against its reference, and with the squad layers;
// the reward medals that grant a gated upgrade; their strings.
//
//   node scripts/build-blitzkrieg-vehicles.js --write   write the copies, the strings and the report
//   node scripts/build-blitzkrieg-vehicles.js --check   verify the mod source matches the plan
//
// Gates (context.gate of the copier): a binary expression is looked into; a requirement on a node of
// Blitzkrieg's commander trees (config commander_nodes) names that node's doctrine instead; one on
// research a building of the inventory sells, research sold elsewhere (research_elsewhere), a reward's
// upgrade (rewards) or a building's submenu marker stays, and the walk copies what it names; any other
// requirement on Blitzkrieg-only state becomes required_none and is listed in the report.
// Scale (design item 5): the copy's entity takes each number of config scale.entity as Blitzkrieg's own
// times the stock reference's over Blitzkrieg's version of the reference (the reference squad's entity,
// or for one number the squad config number_references gives); every weapon this build copied takes the
// shared weapon scale against its reference of config weapon_references (the first pattern its Blitzkrieg
// path matches). A file the mod already holds (a team's copy, written by scripts/build-blitzkrieg-weapons.js,
// which these copies layer over) is used as it is, never scaled twice.
// The buildings take the squads through the building layer (scripts/lib/blitzkrieg-vehicles.js); the art
// the copies name comes from scripts/copy-blitzkrieg-art.py.
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const lib = require('./lib/rgd-edit');
const localization = require('./lib/localization');
const veterancy = require('./lib/veterancy');
const {createCopier, readUcs, eachString, tables} = require('./lib/blitzkrieg-copy');
const {createSource} = require('./lib/blitzkrieg-source');

const args = process.argv.slice(2);
assert(args.length === 1 && ['--write', '--check'].includes(args[0]), 'Use --write or --check');
const write = args[0] === '--write';
const copies = lib.readConfig('blitzkrieg-copies.json');
const config = lib.readConfig('blitzkrieg-vehicles.json');
const REPORT = path.join(lib.kit, 'reports/blitzkrieg-vehicles-verification.json');
const {toRef, toRelative, bkFile, stockHas, readBk, copyPath, get, leaf, setLeaf, scale, referenceBags, applyLayers} = createSource(copies);
const previous = fs.existsSync(REPORT) ? JSON.parse(fs.readFileSync(REPORT, 'utf8')) : null;
const previousFiles = new Map((previous?.files ?? []).map(item => [item.file, item.sha256]));
const round = value => Math.round(value * 1e4) / 1e4;
const kindOf = node => path.posix.basename(toRelative(node.reference ?? ''), '.rgd');

// --- Gates ------------------------------------------------------------------------------------------------
const kept = new Set([...config.inventory.flatMap(entry => entry.research), ...Object.keys(config.research_elsewhere ?? {}),
  ...Object.keys(config.research_more ?? {}),
  ...Object.keys(config.rewards ?? {})]);
const nodes = new Map(Object.entries(config.commander_nodes ?? {}));
const SUBMENU = /submen/i;
const droppedGates = [];
// A node of Blitzkrieg's commander trees stands for its doctrine: the config's own map, else the stock
// doctrine upgrade its name begins with (allied_armor_21 the Armor Company).
const doctrineOf = upgrade => {
  if (nodes.has(upgrade)) return nodes.get(upgrade);
  const match = /^(upgrade\/(?:allied|axis|cw|commonwealth|pe|panzer_elite)[a-z_]*?)_\d+\.rgd$/.exec(upgrade);
  return match && stockHas(`${match[1]}.rgd`) ? `${match[1]}.rgd` : null;
};
// The vehicles' own state, which the walk copies with them: their squad and entity upgrades, their slot
// items, their squads (a limit of one Calliope).
const OWN_STATE = new Set(['required_squad_upgrade', 'required_entity_upgrade', 'required_slot_item', 'required_squad']);
function gate(node) {
  const kind = kindOf(node);
  // A binary expression, and a table of requirements whatever it is labelled (Blitzkrieg's Hellcat squad
  // labels its whole requirement table required_player_upgrade), are looked into.
  if (kind === 'required_binary_expr' || (node.entries ?? []).some(entry => /^required_\d+$/.test(entry.name ?? ''))) return 'recurse';
  const named = get(node, 'upgrade_name');
  const upgrade = typeof named === 'string' && named ? toRelative(named) : null;
  if (kind === 'required_player_upgrade' && upgrade) {
    const doctrine = doctrineOf(upgrade);
    if (doctrine) {
      lib.setField(node, 'upgrade_name', toRef(doctrine));
      return 'keep';
    }
    if (kept.has(upgrade)) return 'keep';
  }
  if (OWN_STATE.has(kind) || (upgrade && SUBMENU.test(upgrade))) return 'keep';
  const names = [];
  eachString(node, entry => { if (/\.lua$/i.test(entry.value)) names.push(toRelative(entry.value)); });
  droppedGates.push({requirement: kind, names});
  return 'drop';
}

// --- The copies ---------------------------------------------------------------------------------------------
const copier = createCopier({bkFile, readBk, stockHas, copyPath, toRef, toRelative, gate,
  // A file this build wrote before is not the mod's own: the walk copies it again.
  modHas: relative => !previousFiles.has(relative) && fs.existsSync(path.join(lib.source, relative)),
  defaultResolve: veterancy.defaultResolve, firstStringId: localization.firstId('blitzkrieg-vehicles'),
  ucs: readUcs(path.join(lib.kit, '..', copies.team.ucs)),
  // The teams' fixes and drops (config/blitzkrieg-copies.json team) and the vehicles' own.
  references: new Map(Object.entries({...copies.team.references, ...config.name_fixes}).map(([wrong, meant]) => [wrong.toLowerCase(), meant])),
  drop: [...copies.team.drop, ...config.drop].map(pattern => new RegExp(pattern))});
const {copy, files, resolve, strings, nowhere} = copier;

const squads = [];
for (const entry of config.inventory) {
  for (const squad of entry.squads) {
    if (squad.stock) continue;
    squads.push({...squad, army: entry.army, building: entry.building, copy: copy(squad.file, null), reference: config.references[squad.file]});
  }
}
const rewards = Object.entries(config.rewards ?? {}).flatMap(([upgrade, medals]) => medals.map(medal => ({upgrade, medal, copy: copy(medal, null)})));
assert.equal(nowhere.length, 0, `References to files that are nowhere (give each its file in config/blitzkrieg-copies.json team.references):\n${nowhere.join('\n')}`);

// --- The stock scale ----------------------------------------------------------------------------------------
// The data of a squad's vehicle: the entity of its first loadout row.
const entityOf = (squadData, read) => {
  const row = tables(get(get(squadData, 'squad_loadout_ext'), 'unit_list')).map(entry => get(get(entry.value, 'type'), 'type')).find(Boolean);
  assert(row, 'a squad without a loadout entity');
  return toRelative(row);
};
const stockData = relative => lib.parse(lib.readVanilla(relative)).gameData;
const bkData = relative => lib.parse(bkFile(relative) ? readBk(relative) : lib.readVanilla(relative)).gameData;
// A ratio needs the number on both sides of its reference: a number whose reference is 0 in either game
// (the stock CCKW truck costs no manpower) takes the reference config number_references gives it.
const noRatio = [];
const scaledEntities = new Map();  // copy path -> the squad that scaled it
for (const squad of squads) {
  const entity = entityOf(files.get(squad.copy).data);
  const file = files.get(entity);
  squad.entity = entity;
  if (!file) { squad.scale = 'the entity is no copy of this build'; continue; }
  if (scaledEntities.has(entity)) { squad.scale = {scaled_by: scaledEntities.get(entity)}; continue; }
  scaledEntities.set(entity, squad.file);
  assert(squad.reference && stockHas(squad.reference), `${squad.file}: config references names no stock squad for it`);
  const changes = {};
  const references = {};
  for (const route of config.scale.entity) {
    const own = leaf(file.data, route);
    if (typeof own !== 'number' || own === 0) continue;
    // config number_references: another reference for this number, or null to keep Blitzkrieg's (no stock
    // vehicle has it: none costs munitions).
    const own_references = config.number_references?.[squad.file] ?? {};
    const reference = route in own_references ? own_references[route] : squad.reference;
    if (reference === null) { references[route] = null; continue; }
    const referenceEntity = entityOf(stockData(reference));
    const stock = leaf(stockData(referenceEntity), route);
    const theirs = leaf(bkData(referenceEntity), route);
    if (!stock || !theirs) { noRatio.push(`${squad.file} ${route}: ${reference} has ${stock} in the stock data, ${theirs} in Blitzkrieg's`); continue; }
    if (reference !== squad.reference) references[route] = reference;
    const value = own * stock / theirs;
    setLeaf(file.data, route, Math.fround(value));
    if (round(own) !== round(value)) changes[route] = [round(own), round(value)];
  }
  squad.scale = {reference: squad.reference, ...(Object.keys(references).length ? {number_references: references} : {}), changes};
}
assert.equal(noRatio.length, 0, `Numbers without a ratio (give each a reference in config/blitzkrieg-vehicles.json number_references):\n${noRatio.join('\n')}`);

// Every weapon this build copied, wherever a copy names it (a hardpoint, an upgrade's add_weapon, the slot
// item an ammunition ability gives, a barrage, a wreck's cook-off): the shared weapon scale against the
// reference of the first config weapon_references entry its Blitzkrieg path matches, a weapon both games
// hold, so that the ratio is Blitzkrieg's own; `ranges` names the stock weapon whose ranges it takes, or
// null to keep Blitzkrieg's (absent: the reference's); `range_factor` multiplies them after (a long-range
// mode reaches as much farther than its gun as in Blitzkrieg); a null reference keeps Blitzkrieg's numbers
// (no stock weapon does that). A weapon a team's copy holds is the team's, scaled there.
const weapons = [];
const unreferenced = [];
const misfit = [];
for (const file of [...files.values()].filter(item => item.relative.startsWith('weapon/')).sort((a, b) => a.relative.localeCompare(b.relative))) {
  const entry = config.weapon_references.find(item => new RegExp(item.pattern).test(file.from));
  if (!entry) { unreferenced.push(file.from); continue; }
  if (entry.reference === null) { weapons.push({weapon: file.relative, kept: 'no stock weapon of its role'}); continue; }
  for (const reference of [entry.reference, entry.ranges].filter(Boolean)) {
    assert(stockHas(reference) && bkFile(reference), `${entry.pattern}: ${reference} must be a stock weapon Blitzkrieg holds too`);
  }
  const ranges = entry.ranges === null ? null : referenceBags(entry.ranges ?? entry.reference).stock;
  const scaled = scale(lib.field(file.data, 'weapon_bag').value, referenceBags(entry.reference), ranges, entry.range_factor ?? 1);
  // A reference that hits otherwise (an area round against a direct hit) leaves the damage on Blitzkrieg's
  // scale: every vehicle weapon takes one that hits as it does.
  if (scaled.ratios?.hit_alike === false) misfit.push(`${file.from}: ${entry.reference} does not hit as it does`);
  weapons.push({weapon: file.relative, reference: entry.reference, ...(entry.ranges !== undefined ? {ranges: entry.ranges} : {}),
    ...(entry.range_factor ? {range_factor: entry.range_factor} : {}), ...scaled});
}
assert.equal(misfit.length, 0, `Weapon references that hit otherwise (config/blitzkrieg-vehicles.json weapon_references):\n${misfit.join('\n')}`);
assert.equal(unreferenced.length, 0, `Weapons without a reference (config/blitzkrieg-vehicles.json weapon_references):\n${unreferenced.join('\n')}`);
const unusedPatterns = config.weapon_references.filter(item => ![...files.values()].some(file => file.relative.startsWith('weapon/') && new RegExp(item.pattern).test(file.from)));
assert.equal(unusedPatterns.length, 0, `weapon_references entries no copy matches: ${unusedPatterns.map(item => item.pattern).join(', ')}`);

// --- Veterancy icons ----------------------------------------------------------------------------------------
// The copies' ranks 1 to 3 show their army's stock vehicle icons (icon, taskbar icon and kicker: config
// veterancy_icon_squads), as every Hedgefire vehicle does: Blitzkrieg's own textures
// (odds/veterancy_gnrc_vehicle_lv3_4, even the British kicker on a US tank) have no ranks 4 and 5, which the
// veterancy layer adds from the stock family. Not the scale reference's: the British vehicles show none.
const RANK_ICONS = ['icon_name', 'taskbar_icon_name', 'kicker_icon_name'];
const veterancyIcons = [];
for (const squad of squads) {
  const iconSquad = config.veterancy_icon_squads?.[squad.army];
  assert(iconSquad && stockHas(iconSquad), `${squad.army}: config veterancy_icon_squads names no stock squad`);
  const ranks = get(get(files.get(squad.copy).data, 'squad_veterancy_ext'), 'veterancy_rank_info');
  const stockRanks = get(get(stockData(iconSquad), 'squad_veterancy_ext'), 'veterancy_rank_info');
  if (!ranks || !stockRanks) continue;
  for (const name of ['veterancy_rank_01', 'veterancy_rank_02', 'veterancy_rank_03']) {
    const rank = get(ranks, name);
    const stock = get(stockRanks, name);
    if (!rank || !stock) continue;
    for (const field of RANK_ICONS) {
      const value = get(stock, field);
      if (typeof value === 'string' && get(rank, field) !== value) {
        veterancyIcons.push({squad: squad.copy, rank: name, field, from: get(rank, field), to: value});
        lib.setField(rank, field, value);
      }
    }
  }
}

// --- The squad layers, then the bytes ----------------------------------------------------------------------
const layers = [];
for (const file of files.values()) {
  const applied = applyLayers(file.relative, file.data, resolve);
  if (applied.length) layers.push({file: file.relative, layers: applied});
}
const planned = [...files.values()].map(({relative, from, original, data, gates}) => ({relative, from, candidate: lib.rebuild(original, data), gates}));

// --- Write or verify ----------------------------------------------------------------------------------------
if (write) {
  for (const file of planned) {
    const filename = path.join(lib.source, file.relative);
    const earlier = fs.existsSync(filename) && lib.sha(fs.readFileSync(filename)) === previousFiles.get(file.relative) ? [fs.readFileSync(filename)] : [];
    lib.writeSource(file.relative, file.candidate, earlier);
  }
  const plannedPaths = new Set(planned.map(file => file.relative));
  for (const [relative, sha] of previousFiles) {
    const filename = path.join(lib.source, relative);
    if (plannedPaths.has(relative) || !fs.existsSync(filename) || lib.sha(fs.readFileSync(filename)) !== sha) continue;
    fs.unlinkSync(filename);
  }
  localization.writeFeatureStrings('blitzkrieg-vehicles', strings, previous?.strings ? [previous.strings] : []);
}
const failures = [];
for (const file of planned) {
  const filename = path.join(lib.source, file.relative);
  if (!fs.existsSync(filename) || !fs.readFileSync(filename).equals(file.candidate)) failures.push(`Source differs from the plan: ${file.relative}`);
}
try { localization.checkFeatureStrings('blitzkrieg-vehicles', strings); } catch (error) { failures.push(error.message); }

const report = {
  ok: !failures.length, design: 'docs/blitzkrieg-vehicles.md', settings: 'config/blitzkrieg-vehicles.json',
  squads: squads.map(({file, army, building, cell, page, copy: copied, entity, scale: scaled}) => ({file, army, building, cell, page, copy: copied, entity, scale: scaled})),
  weapons, rewards, dropped_gates: droppedGates, veterancy_icons: veterancyIcons, layers,
  files: planned.map(file => ({file: file.relative, from: file.from, gates: file.gates, sha256: lib.sha(file.candidate)})),
  strings: localization.featureEntries('blitzkrieg-vehicles'), failures,
};
if (write && !failures.length) fs.writeFileSync(REPORT, JSON.stringify(report, null, 2) + '\n');
if (failures.length) {
  console.error(failures.map(failure => `FAIL ${failure}`).join('\n'));
  process.exit(1);
}
console.log(JSON.stringify({ok: true, mode: write ? 'source written' : 'source verified', squads: squads.length, rewards: rewards.length,
  files: planned.length, strings: strings.length, dropped_gates: droppedGates.length}, null, 2));
