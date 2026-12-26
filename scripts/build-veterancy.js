'use strict';
// Five-star veterancy (docs/veterancy.md): ranks 4 and 5 for the US, the Wehrmacht, the Panzer
// Elite and the British officers. Settings: config/veterancy.json. The ranks themselves come from
// the squad layer in scripts/lib/veterancy.js.
//
//   node scripts/build-veterancy.js --write   write squads, upgrades, the Kampfkraft Center, strings
//   node scripts/build-veterancy.js --check   verify the mod source against the plan
//
// It writes:
// - every squad in scope that no other feature writes: the stock file plus the squad layer;
// - the Wehrmacht's level 4 and 5 purchases of each Kampfkraft group
//   (upgrade/axis/hedgefire_veteran_<group>_<4|5>), cloned from level 3 (its squad filters and its
//   +1000 experience), each requiring the level before it, and their buttons in the Kampfkraft
//   Center;
// - the Panzer Elite's level 4 and 5 paths (upgrade/axis_pe/hedgefire_vet_<kind>_<path>_<4|5>),
//   cloned from level 3 with each bonus 1.5 times as large, needing rank 4 or 5, the level before
//   on either path and not the other path of the same level, each showing its path mark above the
//   squad in its own place;
// - the decorator screens and animations with those fourth and fifth path marks
//   (Data/art/ui/screens/decorators*.screen, Data/art/ui/animations/decorators.lua;
//   scripts/lib/path-marks.js);
// - the English strings of the `veterancy` range, and reports/veterancy-build.json.
// Squads that another build writes (garrison repair's engineers, the Elite Mortar Section) take the
// layer in that build; --check verifies that every squad file in the mod source carries it. Every
// squad it writes also takes the squad weapons layer (scripts/lib/squad-weapons.js).
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const lib = require('./lib/rgd-edit');
const localization = require('./lib/localization');
const veterancy = require('./lib/veterancy');
const squadWeapons = require('./lib/squad-weapons');
const weaponProduction = require('./lib/weapon-production');
const blitzkriegVehicles = require('./lib/blitzkrieg-vehicles');
const infantryBehaviour = require('./lib/infantry-behaviour');
const sniperSpotter = require('./lib/sniper-spotter');
const smartRetreat = require('./lib/smart-retreat');
const garrisonOccupants = require('./lib/garrison-occupants');
const unitIcons = require('./lib/unit-icons');
const crewPopulation = require('./lib/crew-population');
const pathMarks = require('./lib/path-marks');
const levelSign = require('./lib/level-sign');

const args = process.argv.slice(2);
assert(args.length === 1 && ['--write', '--check'].includes(args[0]), 'Use --write or --check');
const write = args[0] === '--write';
const config = veterancy.config;
const reportPath = path.join(lib.kit, 'reports/veterancy-build.json');
const previous = fs.existsSync(reportPath) ? JSON.parse(fs.readFileSync(reportPath, 'utf8')) : null;
const previousOwn = new Map((previous?.files ?? []).map(item => [item.file, item.sha256]));

const optional = (table, name) => table?.entries?.find(entry => entry.name === name)?.value;
const refOf = node => node?.reference ?? optional(node, '$REF') ?? '';
const tables = table => (table?.entries ?? []).filter(entry => entry.value?.entries);
const short = ref => String(ref).split('\\').pop().replace(/\.lua$/, '');
const walk = dir => !fs.existsSync(dir) ? [] : fs.readdirSync(dir, {withFileTypes: true}).flatMap(entry =>
  entry.isDirectory() ? walk(path.join(dir, entry.name)) : entry.name.endsWith('.rgd') ? [path.join(dir, entry.name)] : []);
const NO_ACTION = 'action\\upgrade_action\\no_action.lua';
const DECORATOR = 'action\\upgrade_action\\ui_decorator_action.lua';
const id = offset => localization.firstId('veterancy') + offset;

// --- Strings ----------------------------------------------------------------------------------
// Offsets: Wehrmacht purchases 0-23 (group, level, then name / help / extra), Panzer Elite path
// names 24-27 and help 28-31, the officers' field promotion message 32 (lib/veterancy.js).
const GROUPS = ['infantry', 'support', 'vehicle', 'tank'];
const PURCHASE_TEXT = {
  infantry: [
    ['Hardened Infantry', 'Infantry reach rank 4: 15% more accuracy, 10% less damage taken and slow self-healing.'],
    ['Legendary Infantry', 'Infantry reach rank 5: one more soldier in each squad (the Officer: 25% more health), 25% faster fire and half the suppression.'],
  ],
  support: [
    ['Hardened Support Units', 'Support units reach rank 4. Snipers: 20% more accuracy and 15% more health, 15% less damage taken. Machine guns: 25% more suppression and 15% more accuracy, 10% less damage taken. Mortars and Nebelwerfers: 15% faster fire and 20% more accuracy.'],
    ['Legendary Support Units', 'Support units reach rank 5. Snipers: twice the range and sight, 25% faster fire. Machine guns: 50% more range and sight, half the suppression. Mortars and Nebelwerfers: 50% more range, barrages ready 30% sooner.'],
  ],
  vehicle: [
    ['Hardened Vehicle Crews', 'Vehicles reach rank 4. Armored cars, motorcycles and half-tracks: 15% more speed and 20% more accuracy. Pak 38 and 88 guns: 25% more penetration and 15% less damage taken.'],
    ['Legendary Vehicle Crews', 'Vehicles reach rank 5. Armored cars, motorcycles and half-tracks: 50% more sight, 15% less damage taken and 15% faster fire. Pak 38 and 88 guns: 50% more range and 20% more accuracy.'],
  ],
  tank: [
    ['Hardened Tank Crews', 'Tanks reach rank 4: 15% faster reloading, 10% less damage and 10% less penetration taken.'],
    ['Tank Aces', 'Tanks reach rank 5: 50% more main gun range and sight, and 20% more health.'],
  ],
};
const PURCHASE_EXTRA = ['Rank 4 of 5.', 'Rank 5 of 5, the highest.'];
const PATH_NAMES = {offensive: ['Offensive Bonus 4', 'Offensive Bonus 5'], defensive: ['Defensive Bonus 4', 'Defensive Bonus 5']};
const PATH_HELP = {
  infantry_offensive: 'Gain a greater Offensive Veterancy Bonus: 22.5% more accuracy and penetration, faster fire and reloading.',
  infantry_defensive: 'Gain a greater Defensive Veterancy Bonus: 22.5% less suppression.',
  vehicle_offensive: 'Give this squad a greater Offensive Veterancy Bonus: 22.5% more accuracy and penetration, faster fire and reloading.',
  vehicle_defensive: 'Give this squad a greater Defensive Veterancy Bonus: 22.5% more speed, 7.5% more health, and less damage and accuracy taken.',
};
const strings = [];
GROUPS.forEach(group => PURCHASE_TEXT[group].forEach(([name, help], level) => strings.push(name, help, PURCHASE_EXTRA[level])));
for (const pathName of ['offensive', 'defensive']) strings.push(...PATH_NAMES[pathName]);
for (const key of ['infantry_offensive', 'infantry_defensive', 'vehicle_offensive', 'vehicle_defensive']) strings.push(PATH_HELP[key]);
assert.equal(strings.length, veterancy.STRING.officerGift, 'The officer message follows the upgrade strings');
strings.push('Field promotion: +100 Manpower, +50 Munitions');
const purchaseString = (group, level, field) => id((GROUPS.indexOf(group) * 2 + (level - 4)) * 3 + ['name', 'help', 'extra'].indexOf(field));
const pathNameString = (pathName, level) => id(24 + (pathName === 'offensive' ? 0 : 2) + (level - 4));
const pathHelpString = (kind, pathName) => id(28 + ['infantry_offensive', 'infantry_defensive', 'vehicle_offensive', 'vehicle_defensive'].indexOf(`${kind}_${pathName}`));

// --- Squads ---------------------------------------------------------------------------------------
// This build writes a squad when the mod source has no file for it, or holds stock bytes or this
// build's earlier output; any other file there belongs to another feature's build.
const vanillaSquads = walk(path.join(lib.vanilla, 'sbps')).map(file => path.relative(lib.vanilla, file).replaceAll('\\', '/'));
const modSquads = walk(path.join(lib.source, 'sbps')).map(file => path.relative(lib.source, file).replaceAll('\\', '/')).filter(relative => !fs.existsSync(path.join(lib.vanilla, relative)));
function ownership(relative) {
  const filename = path.join(lib.source, relative);
  if (!fs.existsSync(path.join(lib.vanilla, relative))) return 'external';
  if (!fs.existsSync(filename)) return 'own';
  const current = fs.readFileSync(filename);
  if (current.equals(lib.readVanilla(relative)) || previousOwn.get(relative) === lib.sha(current)) return 'own';
  return 'external';
}
const squads = [];
const files = [];
for (const relative of [...vanillaSquads, ...modSquads].filter(veterancy.inScopePath)) {
  if (ownership(relative) === 'own') {
    const original = lib.readVanilla(relative);
    const data = structuredClone(lib.parse(original).gameData);
    const entry = veterancy.apply(relative, data);
    if (!entry) continue;
    // The squad weapons layer (scripts/lib/squad-weapons.js; build-squad-weapons.js --check verifies it).
    squadWeapons.apply(relative, data);
    // The weapon production layer (scripts/lib/weapon-production.js; build-weapon-production.js
    // --check verifies it): it hides a shop's own squads while a page is open.
    weaponProduction.apply(relative, data);
    blitzkriegVehicles.apply(relative, data);
    // The infantry behaviour layer (scripts/lib/infantry-behaviour.js; build-infantry-behaviour.js
    // --check verifies it): a close-range squad gets the close-range attack plan.
    infantryBehaviour.apply(relative, data);
    // The sniper spotter layer (scripts/lib/sniper-spotter.js; build-sniper-spotter.js --check
    // verifies it): the US sniper squads' spotter row, button and bonus.
    sniperSpotter.apply(relative, data);
    smartRetreat.apply(relative, data);
    // The garrison height (scripts/lib/garrison-occupants.js; build-garrison-occupants.js --check verifies it).
    garrisonOccupants.applySquad(relative, data);
    unitIcons.apply(relative, data);
    // An HQ's starting guns keep a crew that takes no population (docs/crew-population.md).
    crewPopulation.apply(relative, data);
    squads.push({...entry, written_by: 'build-veterancy.js'});
    files.push({relative, candidate: lib.rebuild(original, data)});
  } else if (lib.originOf(relative) === relative) { // a Stonewall copy keeps its unit's ranks as levels, by a build of its own (scripts/lib/stonewall-levels.js)
    const filename = path.join(lib.source, relative);
    const current = fs.existsSync(filename) ? lib.parse(fs.readFileSync(filename)).gameData : null;
    const entry = current && veterancy.plan(relative, veterancy.strip(current));
    if (!entry) continue;
    squads.push({...veterancy.apply(relative, veterancy.strip(current)), written_by: 'another feature (its build applies scripts/lib/veterancy.js)'});
  }
}

// --- Wehrmacht purchases ----------------------------------------------------------------------
const purchaseRef = (group, level) => level === 3 ? `upgrade\\axis\\veteran_${group}_3.lua` : `upgrade\\axis\\hedgefire_veteran_${group}_${level}.lua`;
const purchaseFiles = [];
for (const group of GROUPS) {
  const stockLevels = [1, 2, 3].map(level => lib.field(lib.parse(lib.readVanilla(`upgrade/axis/veteran_${group}_${level}.rgd`)).gameData, 'upgrade_bag').value);
  const positions = stockLevels.map(bag => optional(bag, 'ui_group_position'));
  assert.deepEqual(new Set(positions).size, 1, `${group}: the stock levels share one button position`);
  const base = `upgrade/axis/veteran_${group}_3.rgd`;
  const stockCost = lib.fieldAt(stockLevels[2], ['time_cost', 'cost']).value;
  for (const [index, level] of [4, 5].entries()) {
    const spec = config.purchases.groups[group].levels[index];
    // The spec: level 4 costs twice level 3 and level 5 three times.
    assert.equal(spec.manpower, (index + 2) * optional(stockCost, 'manpower'), `${group} ${level}: manpower`);
    assert.equal(spec.fuel, (index + 2) * optional(stockCost, 'fuel'), `${group} ${level}: fuel`);
    for (const resource of ['munition', 'action', 'command', 'popcap']) assert.equal(optional(stockCost, resource), 0, `${group} level 3 costs ${resource}`);
    const original = lib.readVanilla(base);
    const data = structuredClone(lib.parse(original).gameData);
    const bag = lib.field(data, 'upgrade_bag').value;
    const requirements = tables(lib.field(bag, 'requirements').value).map(e => e.value).filter(n => refOf(n) !== 'requirements\\required_none.lua');
    assert.equal(requirements.length, 1, `${base}: one requirement`);
    assert.equal(optional(requirements[0], 'upgrade_name'), `upgrade\\axis\\veteran_${group}_2.lua`, `${base}: requires level 2`);
    lib.setField(requirements[0], 'upgrade_name', purchaseRef(group, level - 1));
    const cost = lib.fieldAt(bag, ['time_cost', 'cost']).value;
    lib.setField(cost, 'manpower', spec.manpower);
    lib.setField(cost, 'fuel', spec.fuel);
    lib.setField(lib.field(bag, 'time_cost').value, 'time_seconds', spec.seconds);
    const ui = lib.field(bag, 'ui_info').value;
    lib.setField(ui, 'screen_name', purchaseString(group, level, 'name'));
    lib.setField(ui, 'help_text', purchaseString(group, level, 'help'));
    lib.setField(ui, 'extra_text', purchaseString(group, level, 'extra'));
    lib.setField(ui, 'icon_name', `${config.purchases.groups[group].icon}_${level}`);
    const relative = `upgrade/axis/hedgefire_veteran_${group}_${level}.rgd`;
    // The Kampfkraft Centre is a weapon shop: its purchases hide while a page is open.
    weaponProduction.apply(relative, data);
    blitzkriegVehicles.apply(relative, data);
    purchaseFiles.push({relative, group, level, candidate: lib.rebuild(original, data),
      squads: tables(lib.field(bag, 'actions').value).map(e => optional(e.value, 'squad_type')).filter(Boolean).map(short)});
  }
}
const building = (() => {
  const relative = config.purchases.building;
  const original = lib.readVanilla(relative);
  const data = structuredClone(lib.parse(original).gameData);
  const list = lib.fieldAt(data, ['upgrade_ext', 'standard_upgrades']).value;
  const listed = list.entries.map(e => e.value).filter(v => typeof v === 'string' && /veteran_/.test(v));
  assert.deepEqual(GROUPS.flatMap(group => [1, 2, 3].map(level => `upgrade\\axis\\veteran_${group}_${level}.lua`)).sort(), listed.sort(), `${relative}: lists the twelve stock levels`);
  const refs = GROUPS.flatMap(group => [4, 5].map(level => purchaseRef(group, level)));
  config.purchases.slots.forEach((slot, i) => {
    assert.equal(lib.field(list, slot).value, '', `${relative}: ${slot} must be free`);
    lib.setField(list, slot, refs[i]);
  });
  // Its weapon pages: the page toggles and the stand-ins (scripts/lib/weapon-production.js).
  weaponProduction.apply(relative, data);
  blitzkriegVehicles.apply(relative, data);
  return {relative, candidate: lib.rebuild(original, data)};
})();

// --- Panzer Elite paths -----------------------------------------------------------------------
const scaleModifier = node => {
  const value = optional(node, 'value');
  const usage = optional(node, 'usage_type');
  assert(['multiplication', 'addition'].includes(usage), `Path modifier usage ${usage}`);
  return usage === 'multiplication' ? 1 + config.paths.scale * (value - 1) : config.paths.scale * value;
};
const pathFiles = [];
for (const kind of ['infantry', 'vehicle']) {
  for (const pathName of ['offensive', 'defensive']) {
    const other = pathName === 'offensive' ? 'defensive' : 'offensive';
    const base = `upgrade/axis_pe/vet_${kind}_${pathName}_3.rgd`;
    for (const level of [4, 5]) {
      const original = lib.readVanilla(base);
      const data = structuredClone(lib.parse(original).gameData);
      const bag = lib.field(data, 'upgrade_bag').value;
      const scaled = [];
      const marks = [];
      for (const action of tables(lib.field(bag, 'actions').value)) {
        const ref = refOf(action.value);
        if (ref === 'action\\upgrade_action\\apply_modifiers_action.lua') {
          for (const modifier of tables(lib.field(action.value, 'modifiers').value).filter(e => refOf(e.value) !== 'modifiers\\no_modifier.lua')) {
            const value = Math.fround(Math.round(scaleModifier(modifier.value) * 10000) / 10000);
            scaled.push(`${short(refOf(modifier.value))} ${optional(modifier.value, 'value')} -> ${value}`);
            lib.setField(modifier.value, 'value', value);
          }
        } else if (ref === DECORATOR) {
          // Level 3 shows its path mark above the squad (art object upgrade03, the path's texture)
          // and switches off the "choose a path" indicator (upgrade_indicator03); levels 4 and 5
          // do both in their own places, which the decorator screens below add.
          for (const slot of tables(action.value)) {
            const object = optional(slot.value, 'art_object_name');
            if (!object) continue;
            const match = /^(upgrade|upgrade_indicator)03$/.exec(object);
            assert(match, `${base}: unexpected decorator ${object}`);
            lib.setField(slot.value, 'art_object_name', `${match[1]}0${level}`);
            marks.push(`${match[1]}0${level}${optional(slot.value, 'enabled') ? ' on' : ' off'}`);
          }
        } else assert.equal(ref, NO_ACTION, `${base}: unexpected action ${ref}`);
      }
      const requirements = tables(lib.field(bag, 'requirements').value).map(e => e.value).filter(n => refOf(n) !== 'requirements\\required_none.lua');
      const rank = requirements.filter(n => refOf(n) === 'requirements\\required_squad_veterancy.lua');
      assert.equal(rank.length, 1, `${base}: one rank requirement`);
      assert.equal(optional(rank[0], 'veterancy_rank'), 3);
      lib.setField(rank[0], 'veterancy_rank', level);
      const notOther = requirements.filter(n => refOf(n) === 'requirements\\required_squad_upgrade.lua');
      assert.equal(notOther.length, 2, `${base}: two requirements against the other path`);
      for (const node of notOther) {
        const stock = optional(node, 'upgrade_name');
        assert.equal(stock.replace(/\.lua$/, ''), `upgrade\\axis_pe\\vet_${kind}_${other}_3`);
        assert.equal(optional(node, 'is_present'), false);
        lib.setField(node, 'upgrade_name', veterancy.pathUpgradeRef(kind, other, level).replace(/\.lua$/, stock.endsWith('.lua') ? '.lua' : ''));
      }
      const either = requirements.filter(n => refOf(n) === 'requirements\\required_binary_expr.lua');
      assert.equal(either.length, 1, `${base}: one requirement for the level before`);
      assert.equal(optional(either[0], 'operation'), 'or');
      const before = level === 4 ? p => `upgrade\\axis_pe\\vet_${kind}_${p}_3.lua` : p => veterancy.pathUpgradeRef(kind, p, 4);
      const sides = ['requirement_table_1', 'requirement_table_2'].map(name => tables(lib.field(either[0], name).value).map(e => e.value).filter(n => refOf(n) !== 'requirements\\required_none.lua'));
      for (const side of sides) {
        assert.equal(side.length, 1);
        const stock = optional(side[0], 'upgrade_name');
        const match = /vet_(infantry|vehicle)_(offensive|defensive)_2\.lua$/.exec(stock);
        assert(match && match[1] === kind, `${base}: the level before is ${stock}`);
        lib.setField(side[0], 'upgrade_name', before(match[2]));
      }
      const ui = lib.field(bag, 'ui_info').value;
      lib.setField(ui, 'screen_name', pathNameString(pathName, level));
      lib.setField(ui, 'help_text', pathHelpString(kind, pathName));
      lib.setField(ui, 'icon_name', `${config.paths.icons[pathName]}_0${level}`);
      const relative = veterancy.pathUpgradeRef(kind, pathName, level).replace(/\.lua$/, '.rgd').replaceAll('\\', '/');
      assert.deepEqual(marks.sort(), [`upgrade0${level} on`, `upgrade_indicator0${level} off`], `${base}: one mark on and the indicator off`);
      pathFiles.push({relative, kind, path: pathName, level, scaled, marks, candidate: lib.rebuild(original, data)});
    }
  }
}

// --- Path marks above Panzer Elite squads -------------------------------------------------------
// The decorator screens and animations with the fourth and fifth path marks. This build writes
// them when the mod source has none, or holds this build's earlier output.
// The screens hold the sign of a level in Stonewall too (scripts/lib/level-sign.js).
const uiFiles = pathMarks.files().map(file => pathMarks.SCREENS.includes(file.relative)
  ? {...file, candidate: Buffer.from(levelSign.place(file.candidate.toString('latin1'), file.relative), 'latin1')} : file);
const previousUi = new Map((previous?.path_marks ?? []).map(item => [item.file, item.sha256]));
const uiTarget = relative => path.join(pathMarks.TARGET, relative);

// --- Write or verify --------------------------------------------------------------------------
const allFiles = [...files, ...purchaseFiles, building, ...pathFiles];
assert.equal(new Set(allFiles.map(f => f.relative)).size, allFiles.length, 'A file is planned twice');
const isOwnEarlier = relative => {
  const filename = path.join(lib.source, relative);
  return fs.existsSync(filename) && previousOwn.get(relative) === lib.sha(fs.readFileSync(filename));
};
if (write) {
  for (const file of allFiles) lib.writeSource(file.relative, file.candidate, isOwnEarlier(file.relative) ? [lib.readSource(file.relative)] : []);
  // Files an earlier build wrote and this plan no longer has, while they are exactly that output.
  const planned = new Set(allFiles.map(f => f.relative));
  for (const relative of previousOwn.keys()) {
    if (planned.has(relative) || !fs.existsSync(path.join(lib.source, relative))) continue;
    assert(isOwnEarlier(relative), `A file this build wrote earlier was modified independently: ${relative}`);
    fs.unlinkSync(path.join(lib.source, relative));
  }
  for (const file of uiFiles) {
    const filename = uiTarget(file.relative);
    if (fs.existsSync(filename)) {
      const current = fs.readFileSync(filename);
      assert(current.equals(file.candidate) || previousUi.get(`Data/${file.relative}`) === lib.sha(current), `Data/${file.relative} was written by something else`);
    }
    fs.mkdirSync(path.dirname(filename), {recursive: true});
    fs.writeFileSync(filename, file.candidate);
  }
  localization.writeFeatureStrings('veterancy', strings, previous?.strings ? [previous.strings] : []);
}

const failures = [];
const verify = (ok, message) => { if (!ok) failures.push(message); };
for (const file of allFiles) {
  const filename = path.join(lib.source, file.relative);
  verify(fs.existsSync(filename) && fs.readFileSync(filename).equals(file.candidate), `Source differs from the plan: ${file.relative}`);
}
// Every squad file in the mod source that is in scope carries the current layer, whoever wrote it.
for (const squad of squads.filter(s => s.written_by !== 'build-veterancy.js')) {
  const current = lib.parse(lib.readSource(squad.relative)).gameData;
  const again = veterancy.strip(current);
  veterancy.apply(squad.relative, again);
  verify(JSON.stringify(lib.canonical(again)) === JSON.stringify(lib.canonical(current)), `${squad.relative} lacks the current veterancy layer: rebuild the feature that writes it`);
}
// Ranks 1 to 3 of every squad stay stock.
for (const squad of squads) {
  const filename = path.join(lib.source, squad.relative);
  if (!fs.existsSync(filename) || !fs.existsSync(path.join(lib.vanilla, squad.relative))) continue;
  const ranks = data => veterancy.rankEntries(data).filter(e => !veterancy.NEW_RANKS.includes(e.name)).map(e => [e.name, lib.canonical(e.value)]);
  verify(JSON.stringify(ranks(lib.parse(fs.readFileSync(filename)).gameData)) === JSON.stringify(ranks(lib.parse(lib.readVanilla(squad.relative)).gameData)), `${squad.relative}: ranks 1 to 3 differ from stock`);
}
for (const file of uiFiles) {
  const filename = uiTarget(file.relative);
  verify(fs.existsSync(filename) && fs.readFileSync(filename).equals(file.candidate), `Source differs from the plan: Data/${file.relative}`);
}
// Every rank 4 and 5 texture is in the mod source (scripts/export-veterancy-icons.py writes them).
for (const name of Object.values(config.textures).flat()) verify(fs.existsSync(path.join(pathMarks.TARGET, 'art/ui/ingame', `${name}.rgt`)), `No texture ${name}: run export-veterancy-icons.py`);
// Every decorator that ranks 4 and 5 or the level 4 and 5 paths switch has its art object in each
// decorator of both screens, and a decorator that switches one on flashes that art object (one that
// switches it off may name any flash: the stock vehicle paths name vehicle_upgrade_flash1).
const screens = uiFiles.filter(f => pathMarks.SCREENS.includes(f.relative)).map(f => pathMarks.artObjects(f.candidate));
const flashes = pathMarks.flashes(uiFiles.find(f => f.relative === pathMarks.ANIMATIONS).candidate);
const decorations = [];
const collect = (where, node) => (function visit(table) {
  for (const entry of tables(table)) {
    if (refOf(entry.value) === DECORATOR) {
      for (const slot of tables(entry.value)) {
        const object = optional(slot.value, 'art_object_name');
        if (object) decorations.push({where, object, animation: optional(slot.value, 'enabled') ? optional(slot.value, 'animation_name') : ''});
      }
    }
    visit(entry.value);
  }
})(node);
for (const squad of squads) {
  const filename = path.join(lib.source, squad.relative);
  if (!fs.existsSync(filename)) continue;
  const data = lib.parse(fs.readFileSync(filename)).gameData;
  for (const entry of veterancy.rankEntries(data).filter(e => veterancy.NEW_RANKS.includes(e.name))) collect(`${squad.relative} ${entry.name}`, entry.value);
}
for (const file of pathFiles) collect(file.relative, lib.parse(file.candidate).gameData);
for (const {where, object, animation} of decorations) {
  for (const screen of screens) for (const [widget, objects] of screen) verify(objects.has(object), `${where}: no ${object} in ${widget}`);
  if (animation) verify(flashes.get(animation)?.art === object, `${where}: ${animation} does not flash ${object}`);
}
// Every upgrade the squads and the building reference exists.
const exists = ref => [lib.source, lib.vanilla].some(root => fs.existsSync(path.join(root, ref.replace(/\.lua$/, '.rgd').replaceAll('\\', '/'))));
for (const squad of squads) for (const ref of [...squad.path_upgrades_listed, ...[...squad.rank4, ...squad.rank5].filter(l => l.startsWith('upgrade_add ')).map(l => l.slice(12))]) verify(exists(ref), `${squad.relative}: missing ${ref}`);
if (fs.existsSync(localization.UCS_PATH)) {
  try { localization.checkFeatureStrings('veterancy', strings); } catch (error) { failures.push(error.message); }
} else failures.push('No UCS file');

const count = key => squads.reduce((map, s) => map.set(s[key], (map.get(s[key]) ?? 0) + 1), new Map());
const summary = {
  squads: squads.length,
  written_here: files.length,
  written_by_other_builds: squads.filter(s => s.written_by !== 'build-veterancy.js').map(s => s.relative),
  kinds: Object.fromEntries(count('kind')),
  earning: Object.fromEntries(count('earning')),
  purchases: purchaseFiles.length,
  paths: pathFiles.length,
  path_mark_files: uiFiles.length,
  path_mark_decorators: decorations.length,
};
if (write || failures.length === 0) {
  const report = {
    feature: 'five-star veterancy', design: config.design, revision: config.revision, summary,
    files: allFiles.map(f => ({file: f.relative, sha256: lib.sha(f.candidate)})),
    strings: strings.map((text, i) => [id(i), text]),
    purchases: purchaseFiles.map(({relative, group, level, squads: reached}) => ({file: relative, group, level, squads: reached, cost: config.purchases.groups[group].levels[level - 4]})),
    paths: pathFiles.map(({relative, kind, path: p, level, scaled, marks}) => ({file: relative, kind, path: p, level, modifiers: scaled, marks})),
    path_marks: uiFiles.map(({relative, candidate, added}) => ({file: `Data/${relative}`, sha256: lib.sha(candidate), added})),
    squads: squads.map(({relative, kind, earning, thresholds, auto_path, path_upgrades_listed, rank4, rank5, written_by}) => ({file: relative, kind, earning, thresholds, auto_path, path_upgrades_listed, rank4, rank5, written_by})),
  };
  if (write) fs.writeFileSync(reportPath, JSON.stringify(report, null, 1) + '\n');
}
console.log(JSON.stringify({mode: write ? 'write' : 'check', ok: failures.length === 0, failures: failures.slice(0, 20), failure_count: failures.length, ...summary,
  written_by_other_builds: summary.written_by_other_builds.length}, null, 1));
process.exitCode = failures.length ? 1 : 0;
