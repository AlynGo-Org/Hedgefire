'use strict';
// Blitzkrieg's hand-held weapons in Hedgefire (docs/blitzkrieg-weapons.md, "Copies"): for every shop
// weapon of config/weapon-production.json that names a weapon of the inventory (`blitzkrieg`,
// config/blitzkrieg-weapons.json), this build copies Blitzkrieg's attribute files from
// local/reference/blitzkrieg (patch layer first) into the mod source, self-contained and on the stock scale.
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
// Per crewed team (config/weapon-production.json teams): Blitzkrieg's squad with every attribute file it
// names that only Blitzkrieg holds, recursively, gated and placed in its production building's cell,
// scaled, with every squad and team weapon layer (scripts/lib/blitzkrieg-team.js).
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const lib = require('./lib/rgd-edit');
const localization = require('./lib/localization');
const squadWeapons = require('./lib/squad-weapons');
const weaponProduction = require('./lib/weapon-production');
const veterancy = require('./lib/veterancy');
const {planTeams} = require('./lib/blitzkrieg-team');

const args = process.argv.slice(2);
assert(args.length === 1 && ['--write', '--check'].includes(args[0]), 'Use --write or --check');
const write = args[0] === '--write';
const copies = lib.readConfig('blitzkrieg-copies.json');
const inventory = lib.readConfig('blitzkrieg-weapons.json');
const production = lib.readConfig('weapon-production.json');
const REPORT = path.join(lib.kit, 'reports/blitzkrieg-weapons-copies.json');

const {toRef, toRelative, bkFile, stockHas, readBk, copyPath, get, leaf, setLeaf, scale, referenceBags, applyLayers}
  = require('./lib/blitzkrieg-source').createSource(copies);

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
    if (spec.ground_animator) weaponProduction.layDown(groundData, spec.ground_animator);
    assert.equal(copyPath(source.ground), weapon.ground, `${weapon.id}: the ground copy's path`);
    plan(copyPath(source.ground), lib.rebuild(groundOriginal, groundData), source.ground);
  }
});

// Blitzkrieg's vehicles (scripts/build-blitzkrieg-vehicles.js) are copied over the teams: they use a
// team's copy as it is, and their own copies stay Blitzkrieg's state to this build, so the teams' copies
// and gates are the same whether or not the vehicles were built (docs/blitzkrieg-vehicles.md, "As built").
const VEHICLE_REPORT = path.join(lib.kit, 'reports/blitzkrieg-vehicles-verification.json');
const vehicleCopies = new Set(fs.existsSync(VEHICLE_REPORT) ? JSON.parse(fs.readFileSync(VEHICLE_REPORT, 'utf8')).files.map(item => item.file) : []);
// But for the marks the weapon production layer itself names (config/weapon-production.json
// team_buildings[].page_mark: Blitzkrieg's submenu mark, which the vehicles build copies): a team in a
// building with the vehicles' submenu keeps its main-page requirement on it, as Hedgefire's state; and the commander
// tree's node that calls a team in or is its research (teams[].or_node, node), which the vehicles build copies too.
const productionMarks = new Set([...Object.values(production.team_buildings).map(building => building.page_mark), ...production.teams.flatMap(team => [team.or_node, team.node])].filter(Boolean));
const crewed = production.teams;
const teamPlan = planTeams({
  copies, inventory, crewed, kit: lib.kit, bkFile, readBk, stockHas, copyPath, toRef, toRelative,
  // A file this build wrote before is not the mod's own: the walk copies it again; nor is a vehicle's copy.
  modHas: relative => productionMarks.has(relative)
    || (!previousFiles.has(relative) && !vehicleCopies.has(relative) && fs.existsSync(path.join(lib.source, relative))),
  // A weapon of config team.weapons takes its own references: `ranges` and `statistics` name a stock
  // weapon, null keeps Blitzkrieg's; an absent key is the team's reference. `range_factor` multiplies
  // its ranges after.
  scaleWeapon: (bag, reference, own = {}) => {
    const statistics = own.statistics === null ? null : referenceBags(own.statistics ?? reference);
    const ranges = own.ranges === null ? null : referenceBags(own.ranges ?? reference).stock;
    return scale(bag, statistics, ranges, own.range_factor ?? 1);
  },
  applyTeamGate: (team, data) => weaponProduction.applyTeamGate(team, data),
  applyLayers, defaultResolve: veterancy.defaultResolve, firstStringId: localization.firstId('blitzkrieg-team'),
});
for (const file of teamPlan.files) plan(file.relative, file.candidate, file.from);
const taken = files.filter(file => vehicleCopies.has(file.relative)).map(file => file.relative);
assert.equal(taken.length, 0, `Copies the vehicles build wrote, which a team now names: delete them, run this build, then scripts/build-blitzkrieg-vehicles.js --write (it uses the teams' copies):\n${taken.join('\n')}`);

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
