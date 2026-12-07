'use strict';
// Blitzkrieg's hand-held weapons in Hedgefire (docs/blitzkrieg-weapons.md, "Copies"): for every shop
// weapon of config/weapon-production.json that names a weapon of the inventory (`blitzkrieg`,
// config/blitzkrieg-weapons.json), this build copies Blitzkrieg's attribute files from
// reference/blitzkrieg (patch layer first) into the mod source, self-contained and on the stock scale.
// Settings: config/blitzkrieg-copies.json. The art they name comes from scripts/copy-blitzkrieg-art.py;
// scripts/check-blitzkrieg-references.js fails when any reference of the mod resolves only to Blitzkrieg.
//
//   node scripts/build-blitzkrieg-weapons.js --write   write the copies, the strings and the report
//   node scripts/build-blitzkrieg-weapons.js --check   verify the mod source matches the plan
//
// Per weapon:
// - its weapon: Blitzkrieg's, at its own path (or under the stock prefix where a stock file has that
//   path), with the stock reference weapon's ranges, its damage, accuracy and firing times scaled from
//   the stock reference by Blitzkrieg's ratio to its own version of the reference (config scale), and
//   the presentation fields of config weapons[].weapon_fields; a projectile only Blitzkrieg holds is
//   copied with it;
// - its slot item: Blitzkrieg's, with the copied weapon, one item slot (docs/squad-weapons.md,
//   "Capacity"), the icon of config weapons[].item_icon, Hedgefire's name and help, and its ground
//   version: Blitzkrieg's copied, the shops' (config drop_ground) or none (config drop false);
// - Blitzkrieg's ground version, where the shop sells that one: picking it up gives the copied item.
// Per heavy weapons page team (config/weapon-production.json weapons[] with a `squad`): Blitzkrieg's
// squad with every attribute file it names that only Blitzkrieg holds, recursively, gated and placed on
// its page, scaled, with every squad and team weapon layer (scripts/lib/blitzkrieg-team.js).
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const lib = require('./lib/rgd-edit');
const localization = require('./lib/localization');
const squadWeapons = require('./lib/squad-weapons');
const weaponProduction = require('./lib/weapon-production');
const veterancy = require('./lib/veterancy');
const infantryBehaviour = require('./lib/infantry-behaviour');
const sniperSpotter = require('./lib/sniper-spotter');
const smartRetreat = require('./lib/smart-retreat');
const crewFlight = require('./lib/crew-flight');
const {planTeams} = require('./lib/blitzkrieg-team');

const args = process.argv.slice(2);
assert(args.length === 1 && ['--write', '--check'].includes(args[0]), 'Use --write or --check');
const write = args[0] === '--write';
const copies = lib.readConfig('blitzkrieg-copies.json');
const inventory = lib.readConfig('blitzkrieg-weapons.json');
const production = lib.readConfig('weapon-production.json');
const LAYERS = copies.layers.map(layer => path.join(lib.kit, layer));
const REPORT = path.join(lib.kit, 'reports/blitzkrieg-weapons-copies.json');

const toRef = relative => relative.replace(/\.rgd$/, '.lua').replaceAll('/', '\\');
const toRelative = ref => ref.replaceAll('\\', '/').replace(/\.lua$/, '.rgd').toLowerCase();
const bkFile = relative => LAYERS.map(root => path.join(root, relative)).find(file => fs.existsSync(file)) ?? null;
const stockHas = relative => fs.existsSync(path.join(lib.vanilla, relative));
const readBk = relative => {
  const file = bkFile(relative);
  assert(file, `${relative}: not in Blitzkrieg's attribute layers`);
  return fs.readFileSync(file);
};
// Where a copied file goes: its own path, or the stock prefix where a stock file has that path.
const copyPath = relative => stockHas(relative)
  ? path.posix.join(path.posix.dirname(relative), copies.stock_prefix + path.posix.basename(relative)) : relative;
const get = (table, name) => table?.entries?.find(entry => entry.name === name)?.value;
// A leaf by dotted route under `table`, and its setter.
const leaf = (table, route) => route.split('.').reduce((t, name) => get(t, name), table);
function setLeaf(table, route, value) {
  const names = route.split('.');
  const parent = names.slice(0, -1).reduce((t, name) => lib.field(t, name).value, table);
  lib.setField(parent, names[names.length - 1], value);
}
const mean = values => values.reduce((a, b) => a + b, 0) / values.length;
const round = value => Math.round(value * 1e4) / 1e4;

// --- Which weapons -----------------------------------------------------------------------------------
const previous = fs.existsSync(REPORT) ? JSON.parse(fs.readFileSync(REPORT, 'utf8')) : null;
const previousFiles = new Map((previous?.files ?? []).map(item => [item.file, item.sha256]));
const sold = production.weapons.filter(w => w.blitzkrieg);
const plans = sold.map(weapon => {
  const source = inventory.hand_held.find(item => item.id === weapon.blitzkrieg);
  assert(source, `${weapon.id}: no inventory entry ${weapon.blitzkrieg}`);
  const spec = copies.weapons[weapon.id];
  assert(spec, `${weapon.id}: no config/blitzkrieg-copies.json weapons entry`);
  assert.deepEqual(weapon.items, [source.item], `${weapon.id}: the shop must sell the inventory's item`);
  return {weapon, source, spec};
});
for (const id of Object.keys(copies.weapons)) assert(sold.some(w => w.id === id), `config/blitzkrieg-copies.json names ${id}, which no shop sells`);

// --- Strings: a name and a help per weapon -------------------------------------------------------------
const texts = plans.flatMap(({spec}) => [spec.name, spec.help]);
const firstId = localization.firstId('blitzkrieg-weapons');
const stringOf = (index, field) => firstId + index * 2 + field;

// --- Scaling (config scale) ------------------------------------------------------------------------------
// The copy's ranges become those of `ranges` (a stock weapon bag; null keeps Blitzkrieg's); its damage and
// accuracy the stock reference's times one ratio each, Blitzkrieg's copy against Blitzkrieg's own version
// of the reference (from the means; accuracy capped at 1); its firing times the same per field pair, when
// both fire alike. `statistics` is {stock, blitzkrieg}, the two versions of the reference, or null, which
// keeps Blitzkrieg's damage, accuracy and timings. `rangeFactor` is the owner's exception to the stock
// scale (config team.weapons `range_factor`: the US 76 mm gun reaches 1.5 times as far, 2026-12-07): it
// multiplies range.max and the four distance bands, never range.min, as the earlier range change did
// (docs/range-sight.md, in Git history up to commit d377837); sight stays.
function scale(bag, statistics, ranges, rangeFactor = 1) {
  const changes = {};
  const set = (route, value) => {
    const before = leaf(bag, route);
    assert.equal(typeof before, 'number', `weapon_bag.${route} is not a number`);
    const first = changes[route]?.[0] ?? round(before);  // a field set twice reports its value before both
    if (first !== round(value)) changes[route] = [first, round(value)];
    else delete changes[route];
    setLeaf(bag, route, Math.fround(value));  // the file holds 32-bit floats
  };
  if (ranges) for (const route of copies.scale.ranges) set(route, leaf(ranges, route));
  if (rangeFactor !== 1) {
    for (const route of copies.scale.ranges.filter(route => route !== 'range.min')) set(route, leaf(bag, route) * rangeFactor);
  }
  if (!statistics) return {ratios: null, changes};
  const {stock: referenceStock, blitzkrieg: referenceBk} = statistics;
  const ratioOf = routes => {
    const bk = mean(routes.map(route => leaf(referenceBk, route)));
    return bk > 0 ? mean(routes.map(route => leaf(bag, route))) / bk : null;
  };
  // Damage and accuracy scale only between weapons that hit alike, both by an area or both directly: the
  // Granatbuchse's direct hit (radius 0) took the area rifle grenade's accuracy, 5 % at 32 m, and never
  // hit a truck (blitzkrieg_weapons, run 20261206T100109Z). A machine gun's 2 m splash is a direct hit.
  const byArea = weaponBag => leaf(weaponBag, 'area_effect.area_info.radius') > copies.scale.area_radius;
  const hitAlike = byArea(bag) === byArea(referenceBk);
  const damage = hitAlike ? ratioOf(copies.scale.damage) : null;
  if (damage !== null) for (const route of copies.scale.damage) set(route, leaf(referenceStock, route) * damage);
  const accuracy = hitAlike ? ratioOf(copies.scale.accuracy) : null;
  if (accuracy !== null) for (const route of copies.scale.accuracy) set(route, Math.min(1, leaf(referenceStock, route) * accuracy));
  const alike = leaf(bag, 'burst.can_burst') === leaf(referenceBk, 'burst.can_burst');
  const timings = {};
  if (alike) {
    for (const pair of copies.scale.timings) {
      const ratio = ratioOf(pair);
      if (ratio === null || ratio === 0) continue;
      timings[pair[0].replace(/\.min$/, '')] = round(ratio);
      for (const route of pair) set(route, leaf(referenceStock, route) * ratio);
    }
  }
  return {ratios: {damage: damage === null ? null : round(damage), accuracy: accuracy === null ? null : round(accuracy), timings, fire_alike: alike, hit_alike: hitAlike}, changes};
}

// --- The copies -------------------------------------------------------------------------------------------
const files = [];
const scaling = [];
function plan(relative, candidate, from) {
  assert(!files.some(file => file.relative === relative), `${relative}: planned twice`);
  files.push({relative, candidate, from});
}
plans.forEach(({weapon, source, spec}, index) => {
  // The weapon, scaled, and a projectile only Blitzkrieg holds.
  const weaponOriginal = readBk(source.weapon);
  const weaponData = lib.parse(weaponOriginal).gameData;
  const bag = lib.field(weaponData, 'weapon_bag').value;
  const referenceStock = lib.field(lib.parse(lib.readVanilla(source.reference)).gameData, 'weapon_bag').value;
  const referenceBk = lib.field(lib.parse(bkFile(source.reference) ? readBk(source.reference) : lib.readVanilla(source.reference)).gameData, 'weapon_bag').value;
  const scaled = scale(bag, {stock: referenceStock, blitzkrieg: referenceBk}, referenceStock);
  for (const [route, value] of Object.entries(spec.weapon_fields ?? {})) setLeaf(bag, route, value);
  const projectile = leaf(bag, 'projectile.projectile');
  if (projectile) {
    const relative = toRelative(projectile);
    if (!stockHas(relative)) {
      assert(bkFile(relative), `${weapon.id}: its projectile ${projectile} is nowhere`);
      if (!files.some(file => file.relative === copyPath(relative))) plan(copyPath(relative), readBk(relative), relative);
      setLeaf(bag, 'projectile.projectile', toRef(copyPath(relative)));
    }
  }
  plan(copyPath(source.weapon), lib.rebuild(weaponOriginal, weaponData), source.weapon);
  scaling.push({id: weapon.id, weapon: copyPath(source.weapon), reference: source.reference, ...scaled});

  // The slot item.
  const itemOriginal = readBk(source.item);
  const itemData = lib.parse(itemOriginal).gameData;
  const itemBag = lib.field(itemData, 'slot_item_bag').value;
  setLeaf(itemBag, 'weapon.weapon', toRef(copyPath(source.weapon)));
  setLeaf(itemBag, 'slot_size', squadWeapons.config.capacity.weapon_slot_size);
  let drop = '';
  if (spec.drop_ground) drop = toRef(spec.drop_ground);
  else if (spec.drop !== false) {
    const bkDrop = leaf(itemBag, 'drop_item_entity');
    if (bkDrop) {
      const relative = toRelative(bkDrop);
      assert(stockHas(relative) || bkFile(relative), `${weapon.id}: its ground version ${bkDrop} is nowhere; give it a drop_ground`);
      drop = toRef(stockHas(relative) ? relative : copyPath(relative));
    }
  }
  setLeaf(itemBag, 'drop_item_entity', drop);
  setLeaf(itemBag, 'ui_info.icon_name', spec.item_icon);
  setLeaf(itemBag, 'ui_info.screen_name', stringOf(index, 0));
  setLeaf(itemBag, 'ui_info.help_text', stringOf(index, 1));
  setLeaf(itemBag, 'ui_info.extra_text', 0);
  plan(copyPath(source.item), lib.rebuild(itemOriginal, itemData), source.item);

  // Blitzkrieg's ground version, where the shop sells it.
  if (weapon.ground && !stockHas(weapon.ground)) {
    assert.equal(weapon.ground, source.ground, `${weapon.id}: the shop's ground is neither stock nor Blitzkrieg's`);
    const groundOriginal = readBk(source.ground);
    const groundData = lib.parse(groundOriginal).gameData;
    const pickup = lib.fieldAt(groundData, ['slotitem_ext', 'on_pickup_actions', 'action_01']).value;
    assert.equal(toRelative(get(pickup, 'slot_item')), source.item, `${source.ground}: its pick-up gives another item`);
    lib.setField(pickup, 'slot_item', toRef(copyPath(source.item)));
    lib.setField(lib.field(groundData, 'ui_ext').value, 'screen_name', stringOf(index, 0));
    assert.equal(copyPath(source.ground), weapon.ground, `${weapon.id}: the ground copy's path`);
    plan(copyPath(source.ground), lib.rebuild(groundOriginal, groundData), source.ground);
  }
});

// --- The heavy weapons page's teams --------------------------------------------------------------------------
// The stock and Blitzkrieg versions of a reference weapon's bag, as the hand-held copies read them.
const referenceBags = relative => ({
  stock: lib.field(lib.parse(lib.readVanilla(relative)).gameData, 'weapon_bag').value,
  blitzkrieg: lib.field(lib.parse(bkFile(relative) ? readBk(relative) : lib.readVanilla(relative)).gameData, 'weapon_bag').value,
});
// Every squad layer on a copied squad and the crew flight layer on a copied team weapon, as each
// squad-writing build applies them (build-elite-mortar.js): the names of those that changed it.
function applyLayers(relative, data, resolve) {
  const applied = [];
  if (relative.startsWith('sbps/')) {
    // Blitzkrieg's own ranks 4 and 5 give way to Hedgefire's (docs/veterancy.md), which the layer adds.
    const info = get(get(data, 'squad_veterancy_ext'), 'veterancy_rank_info');
    if (info && info.entries.some(entry => veterancy.NEW_RANKS.includes(entry.name)) && veterancy.inScopePath(relative)) {
      info.entries = info.entries.filter(entry => !veterancy.NEW_RANKS.includes(entry.name));
      applied.push('Blitzkrieg ranks 4 and 5 removed');
    }
    if (veterancy.apply(relative, data, resolve)) applied.push('veterancy');
    if (squadWeapons.apply(relative, data)) applied.push('squad weapons');
    if (weaponProduction.apply(relative, data)) applied.push('weapon production');
    if (infantryBehaviour.apply(relative, data)) applied.push('infantry behaviour');
    if (sniperSpotter.apply(relative, data)) applied.push('sniper spotter');
    if (smartRetreat.apply(relative, data)) applied.push('smart retreat');
  }
  if (relative.startsWith('ebps/') && crewFlight.apply(relative, data)) applied.push('crew flight');
  return applied;
}
const heavy = production.shops.flatMap(shop => weaponProduction.weaponsOf(shop).filter(w => w.squad).map(w => ({...w, shop})));
const teamPlan = planTeams({
  copies, inventory, heavy, kit: lib.kit, bkFile, readBk, stockHas, copyPath, toRef, toRelative,
  // A file this build wrote before is not the mod's own: the walk copies it again.
  modHas: relative => !previousFiles.has(relative) && fs.existsSync(path.join(lib.source, relative)),
  // A weapon of config team.weapons takes its own references: `ranges` and `statistics` name a stock
  // weapon, null keeps Blitzkrieg's; an absent key is the team's reference. `range_factor` multiplies
  // its ranges after.
  scaleWeapon: (bag, reference, own = {}) => {
    const statistics = own.statistics === null ? null : referenceBags(own.statistics ?? reference);
    const ranges = own.ranges === null ? null : referenceBags(own.ranges ?? reference).stock;
    return scale(bag, statistics, ranges, own.range_factor ?? 1);
  },
  applyTeamGate: (weapon, data) => weaponProduction.applyTeamGate(weapon.shop, weapon, data),
  applyLayers, defaultResolve: veterancy.defaultResolve, firstStringId: localization.firstId('blitzkrieg-team'),
});
for (const file of teamPlan.files) plan(file.relative, file.candidate, file.from);

// --- Write or verify ---------------------------------------------------------------------------------------
if (write) {
  for (const file of files) {
    const filename = path.join(lib.source, file.relative);
    const earlier = fs.existsSync(filename) && lib.sha(fs.readFileSync(filename)) === previousFiles.get(file.relative) ? [fs.readFileSync(filename)] : [];
    lib.writeSource(file.relative, file.candidate, earlier);
  }
  const planned = new Set(files.map(file => file.relative));
  for (const [relative, sha] of previousFiles) {
    const filename = path.join(lib.source, relative);
    if (planned.has(relative) || !fs.existsSync(filename) || lib.sha(fs.readFileSync(filename)) !== sha) continue;
    fs.unlinkSync(filename);
  }
  localization.writeFeatureStrings('blitzkrieg-weapons', texts, previous?.strings ? [previous.strings] : []);
  localization.writeFeatureStrings('blitzkrieg-team', teamPlan.strings, previous?.team_strings ? [previous.team_strings] : []);
}
const failures = [];
for (const file of files) {
  const filename = path.join(lib.source, file.relative);
  if (!fs.existsSync(filename) || !fs.readFileSync(filename).equals(file.candidate)) failures.push(`Source differs from the plan: ${file.relative}`);
}
try { localization.checkFeatureStrings('blitzkrieg-weapons', texts); } catch (error) { failures.push(error.message); }
try { localization.checkFeatureStrings('blitzkrieg-team', teamPlan.strings); } catch (error) { failures.push(error.message); }
if (write && !failures.length) {
  fs.writeFileSync(REPORT, JSON.stringify({
    ok: true, design: copies.design, settings: 'config/blitzkrieg-copies.json, config/blitzkrieg-weapons.json, config/weapon-production.json',
    weapons: plans.map(({weapon, source, spec}) => ({id: weapon.id, from: source.id, item: copyPath(source.item), weapon: copyPath(source.weapon),
      name: spec.name, icon: spec.item_icon})),
    scaling,
    teams: teamPlan.teams,
    team_layers: teamPlan.layers,
    team_ability_ranges: teamPlan.ability_ranges,
    team_gates: teamPlan.files.filter(file => file.gates || file.dropped.length).map(({relative, gates, dropped}) => ({file: relative, gates_removed: gates, dropped})),
    files: files.map(({relative, candidate, from}) => ({file: relative, from, sha256: lib.sha(candidate)})),
    strings: localization.featureEntries('blitzkrieg-weapons'),
    team_strings: localization.featureEntries('blitzkrieg-team'),
  }, null, 2) + '\n');
}
if (failures.length) {
  console.error(failures.map(failure => `FAIL ${failure}`).join('\n'));
  process.exit(1);
}
console.log(JSON.stringify({ok: true, mode: write ? 'source written' : 'source verified', weapons: plans.length, teams: teamPlan.teams.length,
  files: files.length, team_files: teamPlan.files.length, team_strings: teamPlan.strings.length,
  scaling: scaling.map(s => `${s.id}: damage x${s.ratios.damage}, accuracy x${s.ratios.accuracy}, timings ${JSON.stringify(s.ratios.timings)}`)}, null, 2));
