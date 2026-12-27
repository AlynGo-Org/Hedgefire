'use strict';
// Menu reset (docs/menu-reset.md): a building left with a submenu or a weapon page open goes back to its
// main page.
//
//   node scripts/build-menu-reset.js --write   write the SCAR module and the report
//   node scripts/build-menu-reset.js --check   verify the mod source matches the plan
//
// Writes Data/scar/hedgefire_menu_reset.scar from scripts/templates/menu-reset.scar with
// config/menu-reset.json and the buildings that carry a menu, read from the mod's entities, so it runs
// after the builds that write them (build-weapon-production.js, build-blitzkrieg-vehicles.js); and the
// mod's scarutil.scar (scripts/lib/scarutil.js).
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const lib = require('./lib/rgd-edit');
const scarutil = require('./lib/scarutil');

const args = process.argv.slice(2);
assert(args.length === 1 && ['--write', '--check'].includes(args[0]), 'Use --write or --check');
const write = args[0] === '--write';
const MODULE = 'Data/scar/hedgefire_menu_reset.scar';
const TEMPLATE = 'scripts/templates/menu-reset.scar';
const REPORT = path.join(lib.kit, 'reports/menu-reset-verification.json');
const ENGINE = JSON.parse(fs.readFileSync(path.join(lib.kit, 'config/engine-patch.json'), 'utf8'));
const config = lib.readConfig('menu-reset.json');
const optional = (table, name) => table?.entries?.find(entry => entry.name === name)?.value;
const luaPath = relative => relative.replace(/\.rgd$/, '.lua');
const toRelative = reference => reference.replaceAll('\\', '/').replace(/\.lua$/, '.rgd');
const dataPath = relative => path.join(lib.places.source, 'Hedgefire', relative);

function strings(table, found = []) {
  for (const {value} of table?.entries ?? []) {
    if (value?.entries) strings(value, found);
    else if (typeof value === 'string') found.push(value);
  }
  return found;
}

// Each menu: its closing ability takes the mark away, so a press on an open page closes it.
for (const menu of config.menus) {
  const named = strings(lib.parse(lib.readSource(menu.close)).gameData).map(toRelative);
  assert(named.includes(menu.mark), `${menu.close} does not name ${menu.mark}`);
  assert(fs.existsSync(path.join(lib.source, menu.mark)), `${menu.mark} is not in the mod`);
}
// The buildings that carry a closing ability.
const root = path.join(lib.source, 'ebps');
const buildings = fs.readdirSync(root, {recursive: true}).filter(name => name.endsWith('.rgd'))
  .map(name => `ebps/${name.replaceAll('\\', '/')}`).sort()
  .flatMap(relative => {
    const abilities = new Set(strings(optional(lib.parse(lib.readSource(relative)).gameData, 'ability_ext')).map(toRelative));
    const menus = config.menus.flatMap((menu, index) => abilities.has(menu.close) ? [index + 1] : []);
    return menus.length ? [{building: relative, menus}] : [];
  });
for (const [index, menu] of config.menus.entries()) {
  assert(buildings.some(({menus}) => menus.includes(index + 1)), `no building carries ${menu.close}`);
}
assert(ENGINE.press.name === 'Hedgefire_PressAbility', 'config/engine-patch.json names the function the module calls');

const scarData = [
  ...['interval', 'grace', 'press_wait'].map(key => `\t${key} = ${config[key]},`),
  '\tmenus = {',
  ...config.menus.map(menu => `\t\t{mark = BP_GetUpgradeBlueprint("${luaPath(menu.mark)}"), close = BP_GetAbilityBlueprint("${luaPath(menu.close)}")},  -- ${menu.id}`),
  '\t},',
  `\tbuildings = {`,
  ...buildings.map(({building, menus}) => `\t\t{building = BP_GetEntityBlueprint("${luaPath(building)}"), menus = {${menus.join(', ')}}},`),
  '\t},',
].join('\n') + '\n';
const DATA_MARK = '--@DATA@--\n';
const template = fs.readFileSync(path.join(lib.kit, TEMPLATE), 'latin1');
assert.equal(template.split(DATA_MARK).length, 2, `${TEMPLATE}: one ${DATA_MARK.trim()} line`);
assert(!template.includes('\r'), `${TEMPLATE}: LF line endings`);
const importLine = `import("${path.basename(MODULE)}")`;
assert(scarutil.imports(importLine), `config/scarutil.json lacks ${importLine}`);
const files = [{relative: MODULE, text: template.replace(DATA_MARK, scarData)}, {relative: scarutil.path, text: scarutil.build()}];

const failures = [];
if (write) {
  for (const {relative, text} of files) fs.writeFileSync(dataPath(relative), text, 'latin1');
  fs.writeFileSync(REPORT, JSON.stringify({
    ok: true, design: config.design, buildings,
    data_files: files.map(({relative, text}) => ({file: relative, sha256: lib.sha(Buffer.from(text, 'latin1'))})),
    runtime_test: 'python scripts/run-runtime-test.py menu_reset --race <race> (tests/runtime/cases/menu_reset.scar)',
  }, null, 2) + '\n');
}
for (const {relative, text} of files) {
  if (!fs.existsSync(dataPath(relative)) || fs.readFileSync(dataPath(relative), 'latin1') !== text) failures.push(`${relative} differs from the plan`);
}
console.log(JSON.stringify({ok: !failures.length, mode: write ? 'source written' : 'source verified', buildings: buildings.length, failures}, null, 1));
process.exitCode = failures.length ? 1 : 0;
