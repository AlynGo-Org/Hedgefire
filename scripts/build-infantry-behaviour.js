'use strict';
// Infantry behaviour in combat (docs/infantry-behaviour.md; settings: config/infantry-behaviour.json):
// Hedgefire's copies of stock squad AI plans (workspace/Hedgefire/Data/squadai/), and the squads the
// squad layer (scripts/lib/infantry-behaviour.js) changes that no other build writes.
//
//   node scripts/build-infantry-behaviour.js --write   write them and reports/infantry-behaviour-verification.json
//   node scripts/build-infantry-behaviour.js --check   verify the plans, and that every squad file in the
//                                                      mod source carries the layer and no other plan change
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const lib = require('./lib/rgd-edit');
const layer = require('./lib/infantry-behaviour');
const veterancy = require('./lib/veterancy');
const squadWeapons = require('./lib/squad-weapons');
const weaponProduction = require('./lib/weapon-production');
const blitzkriegVehicles = require('./lib/blitzkrieg-vehicles');
const garrisonOccupants = require('./lib/garrison-occupants');

const args = process.argv.slice(2);
assert(args.length === 1 && ['--write', '--check'].includes(args[0]), 'Use --write or --check');
const write = args[0] === '--write';
const reportPath = path.join(lib.kit, 'reports/infantry-behaviour-verification.json');
const previousReport = fs.existsSync(reportPath) ? JSON.parse(fs.readFileSync(reportPath, 'utf8')) : null;
const previousFiles = new Map((previousReport?.files ?? []).map(item => [item.file, item.sha256]));
const previousData = new Map((previousReport?.data_files ?? []).map(item => [item.file, item.sha256]));
const dataPath = relative => path.join(lib.kit, 'workspace/Hedgefire', relative);
const failures = [];
const verify = (ok, message) => { if (!ok) failures.push(message); };

// --- The plans ------------------------------------------------------------------------------------
const plans = layer.plans();

// --- The squads -----------------------------------------------------------------------------------
const walk = dir => fs.existsSync(dir) ? fs.readdirSync(dir, {withFileTypes: true})
  .flatMap(entry => entry.isDirectory() ? walk(path.join(dir, entry.name)) : [path.join(dir, entry.name)]) : [];
const relativeTo = (root, file) => path.relative(root, file).replaceAll('\\', '/');
const vanillaSquads = walk(path.join(lib.vanilla, 'sbps')).map(file => relativeTo(lib.vanilla, file));
const modSquads = walk(path.join(lib.source, 'sbps')).map(file => relativeTo(lib.source, file))
  .filter(relative => !fs.existsSync(path.join(lib.vanilla, relative)));
const garrisonSquads = new Set(JSON.parse(fs.readFileSync(path.join(lib.kit, 'reports/garrison-repair-verification.json'), 'utf8')).squads.map(s => s.file));
// Who writes a stock squad is fixed by responsibility, as build-squad-weapons.js decides it: garrison
// repair its engineers, build-veterancy.js every squad its layer plans for, build-squad-weapons.js the
// other item-carrying squads; this build the rest.
function writerOf(relative, stock) {
  if (garrisonSquads.has(relative)) return 'build-garrison-repair.js';
  if (veterancy.plan(relative, stock)) return 'build-veterancy.js';
  if (squadWeapons.inScope(relative, stock)) return 'build-squad-weapons.js';
  return 'build-infantry-behaviour.js';
}
const sourceData = relative => {
  const filename = path.join(lib.source, relative);
  return fs.existsSync(filename) ? lib.parse(fs.readFileSync(filename)).gameData : null;
};
const squads = [];
const squadFiles = [];
for (const relative of [...vanillaSquads, ...modSquads].sort()) {
  const current = sourceData(relative);
  const stockBuffer = fs.existsSync(path.join(lib.vanilla, relative)) ? lib.readVanilla(relative) : null;
  if (stockBuffer === null) {
    // A mod squad: its own build writes it and applies the layer; it must leave nothing to change.
    const missed = layer.apply(relative, structuredClone(current));
    verify(missed === null, `${relative}: its build must apply scripts/lib/infantry-behaviour.js`);
    continue;
  }
  const stock = lib.parse(stockBuffer).gameData;
  const entry = layer.apply(relative, structuredClone(stock));
  if (entry === null) {
    // Left alone: a squad file another feature wrote keeps the stock plan.
    if (current) verify(layer.planOf(current) === layer.planOf(stock), `${relative}: its attack plan differs from the stock one`);
    continue;
  }
  const writer = writerOf(relative, stock);
  squads.push({...entry, written_by: writer});
  if (writer !== 'build-infantry-behaviour.js') {
    verify(current !== null && layer.planOf(current) === entry.to, `${relative}: not yet the close-range plan; run ${writer} --write`);
    continue;
  }
  // Written here: every squad layer, in the order every squad-writing build applies them.
  const data = structuredClone(stock);
  veterancy.apply(relative, data);
  squadWeapons.apply(relative, data);
  weaponProduction.apply(relative, data);
  blitzkriegVehicles.apply(relative, data);
  layer.apply(relative, data);
  garrisonOccupants.applySquad(relative, data);
  squadFiles.push({relative, candidate: lib.rebuild(stockBuffer, data)});
}

// --- Write or verify ---------------------------------------------------------------------------
if (write) {
  for (const file of squadFiles) {
    const filename = path.join(lib.source, file.relative);
    const earlier = fs.existsSync(filename) && lib.sha(fs.readFileSync(filename)) === previousFiles.get(file.relative) ? [fs.readFileSync(filename)] : [];
    lib.writeSource(file.relative, file.candidate, earlier);
  }
  for (const {relative, text} of plans) {
    const filename = dataPath(relative);
    if (fs.existsSync(filename)) {
      const current = fs.readFileSync(filename);
      assert(current.toString('latin1') === text || lib.sha(current) === previousData.get(relative), `Review independently modified ${relative}`);
    }
    fs.mkdirSync(path.dirname(filename), {recursive: true});
    fs.writeFileSync(filename, text, 'latin1');
  }
  // A file an earlier build wrote and this plan no longer has goes, while it is exactly what that
  // build wrote.
  const planned = new Set(squadFiles.map(file => file.relative));
  for (const [relative, sha] of previousFiles) {
    const filename = path.join(lib.source, relative);
    if (planned.has(relative) || !fs.existsSync(filename) || lib.sha(fs.readFileSync(filename)) !== sha) continue;
    fs.unlinkSync(filename);
  }
  const plannedData = new Set(plans.map(plan => plan.relative));
  for (const [relative, sha] of previousData) {
    const filename = dataPath(relative);
    if (plannedData.has(relative) || !fs.existsSync(filename) || lib.sha(fs.readFileSync(filename)) !== sha) continue;
    fs.unlinkSync(filename);
  }
}
for (const file of squadFiles) {
  const filename = path.join(lib.source, file.relative);
  verify(fs.existsSync(filename) && fs.readFileSync(filename).equals(file.candidate), `Source differs from the plan: ${file.relative}`);
}
for (const {relative, text} of plans) {
  const filename = dataPath(relative);
  verify(fs.existsSync(filename) && fs.readFileSync(filename).toString('latin1') === text, `Source differs from the plan: ${relative}`);
}
if (write && !failures.length) {
  fs.writeFileSync(reportPath, JSON.stringify({ok: true, design: 'docs/infantry-behaviour.md', settings: 'config/infantry-behaviour.json',
    plans: plans.map(({relative, move, text}) => ({file: relative, move, sha256: lib.sha(Buffer.from(text, 'latin1'))})),
    squads,
    files: squadFiles.map(({relative, candidate}) => ({file: relative, sha256: lib.sha(candidate)})),
    data_files: plans.map(({relative, text}) => ({file: relative, sha256: lib.sha(Buffer.from(text, 'latin1'))}))}, null, 2) + '\n');
}
if (failures.length) {
  console.error(failures.map(failure => `FAIL ${failure}`).join('\n'));
  process.exit(1);
}
console.log(JSON.stringify({ok: true, mode: write ? 'source written' : 'source verified', plans: plans.length,
  close_range_squads: squads.length, written_here: squadFiles.length}, null, 2));
