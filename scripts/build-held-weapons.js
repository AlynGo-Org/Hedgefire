'use strict';
// Held heavy machine guns, the attribute side (docs/held-weapon-models.md, Design). For
// each gun of config/held-weapon-models.json (heavy_machine_guns): a Hedgefire copy of its stock
// weapon whose anim_table names the gun's own visibility variable (and, where the stock one does not,
// the state soldiers answer) and whose tracer is the held model's; and its slot items, which give the
// copy and show the gun's icon in the squad panel. The held models themselves:
// scripts/build-held-weapon-models.py.
//
//   node scripts/build-held-weapons.js --write   write the weapons and items, and reports/held-weapons-verification.json
//   node scripts/build-held-weapons.js --check   verify the mod source matches the plan
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const lib = require('./lib/rgd-edit');

const args = process.argv.slice(2);
assert(args.length === 1 && ['--write', '--check'].includes(args[0]), 'Use --write or --check');
const write = args[0] === '--write';
const config = lib.readConfig('held-weapon-models.json').heavy_machine_guns;
const get = (table, name) => table?.entries?.find(entry => entry.name === name)?.value;
const toRef = relative => relative.replace(/\.rgd$/, '.lua').replaceAll('/', '\\');
const reportPath = path.join(lib.kit, 'reports/held-weapons-verification.json');
const previousReport = fs.existsSync(reportPath) ? JSON.parse(fs.readFileSync(reportPath, 'utf8')) : null;
const previousFiles = new Map((previousReport?.files ?? []).map(item => [item.file, item.sha256]));

// The squad weapons build writes the slot items whose stock slot size differs from its own, from the
// stock file; it must not write these, or it would drop this build's weapon and icon.
const squadItems = new Set(JSON.parse(fs.readFileSync(path.join(lib.kit, 'reports/squad-weapons-verification.json'), 'utf8')).items.map(item => item.file));
for (const item of config.guns.flatMap(gun => gun.items)) {
  assert(!squadItems.has(item), `${item}: build-squad-weapons.js writes it too; apply both changes in one build`);
}

const files = [];
const guns = [];
for (const gun of config.guns) {
  // The weapon: the stock file with the held model's variable, state and tracer.
  const original = lib.readVanilla(gun.stock_weapon);
  const weapon = structuredClone(lib.parse(original).gameData);
  const bag = lib.field(weapon, 'weapon_bag').value;
  const anim = lib.field(bag, 'anim_table').value;
  // A weapon_bag field by its dotted path ("setup.duration"): the table holding it and its name.
  const at = route => {
    const names = route.split('.');
    const table = names.slice(0, -1).reduce((t, name) => lib.field(t, name).value, bag);
    return [table, names.at(-1)];
  };
  const fields = () => Object.fromEntries(Object.keys(gun.weapon_fields).map(route => [route, get(...at(route))]));
  const before = {visibility_name: get(anim, 'visibility_name'), state_name: get(anim, 'state_name'), fx_tracer_name: get(bag, 'fx_tracer_name'), ...fields()};
  assert.equal(before.fx_tracer_name, gun.tracer, `${gun.stock_weapon}: its tracer is not ${gun.tracer}`);
  lib.setField(anim, 'visibility_name', gun.variable);
  for (const [name, value] of Object.entries(gun.anim_table)) lib.setField(anim, name, value);
  lib.setField(bag, 'fx_tracer_name', `hf_${gun.id}_${gun.tracer}`);
  // The MG42's handling for the other guns (config weapon_fields): set up in the 3 s the gunner's set-up
  // animation lasts, as a support weapon whose firing direction is set when it is set up
  // (docs/held-weapon-models.md).
  for (const [route, value] of Object.entries(gun.weapon_fields)) {
    const [table, name] = at(route);
    assert.equal(typeof get(table, name), typeof value, `${gun.id}: weapon_bag.${route} holds a ${typeof get(table, name)}`);
    lib.setField(table, name, typeof value === 'number' ? Math.fround(value) : value);  // an RGD float is 32-bit
  }
  files.push({relative: gun.weapon, candidate: lib.rebuild(original, weapon)});
  // The items: the stock files giving the copy, with the gun's icon.
  for (const item of gun.items) {
    const stock = lib.readVanilla(item);
    const data = structuredClone(lib.parse(stock).gameData);
    const itemBag = lib.field(data, 'slot_item_bag').value;
    assert.equal(lib.fieldAt(itemBag, ['weapon', 'weapon']).value.toLowerCase(), toRef(gun.stock_weapon).toLowerCase(), `${item}: does not give ${gun.stock_weapon}`);
    lib.setField(lib.field(itemBag, 'weapon').value, 'weapon', toRef(gun.weapon));
    lib.setField(lib.field(itemBag, 'ui_info').value, 'icon_name', gun.icon);
    files.push({relative: item, candidate: lib.rebuild(stock, data)});
  }
  guns.push({id: gun.id, items: gun.items, weapon: gun.weapon, from: gun.stock_weapon, before,
    after: {visibility_name: gun.variable, ...gun.anim_table, fx_tracer_name: `hf_${gun.id}_${gun.tracer}`,
      ...fields()}, icon: gun.icon});
}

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
}
const failures = files.filter(file => {
  const filename = path.join(lib.source, file.relative);
  return !fs.existsSync(filename) || !fs.readFileSync(filename).equals(file.candidate);
}).map(file => `Source differs from the plan: ${file.relative}`);
if (write && !failures.length) {
  fs.writeFileSync(reportPath, JSON.stringify({ok: true, design: 'docs/held-weapon-models.md', settings: 'config/held-weapon-models.json (heavy_machine_guns)',
    guns, files: files.map(({relative, candidate}) => ({file: relative, sha256: lib.sha(candidate)}))}, null, 2) + '\n');
}
if (failures.length) {
  console.error(failures.map(failure => `FAIL ${failure}`).join('\n'));
  process.exit(1);
}
console.log(JSON.stringify({ok: true, mode: write ? 'source written' : 'source verified', weapons: guns.length, files: files.length}, null, 2));
