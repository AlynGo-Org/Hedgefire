'use strict';
// The sniper's spotter (docs/sniper-spotter.md): at rank 5, at a reinforcement point of its team, a US
// sniper's squad buys the Spotter in its purchase box and a spotter walks out to join it (Revision 2);
// while the spotter lives the sniper sees, shoots and hits farther.
// Settings: config/sniper-spotter.json. In-game test: tests/runtime/cases/sniper_spotter.scar.
//
//   node scripts/build-sniper-spotter.js --write   write the blueprints, strings, the SCAR module and the report
//   node scripts/build-sniper-spotter.js --check   verify the mod source matches the plan
//
// Writes:
// - the spotter (a copy of the US sniper's soldier with the US Lieutenant's model and portrait, his
//   own carbine, the five-star sniper's sight, no cost and no population, and the Spot ability);
// - his carbine (the M1 carbine with its distances divided by the multipliers the squad's weapon
//   modifiers give him once he has joined, so he fires as far as a stock carbine);
// - four marker upgrades (copies of the stock marker ability_lock_out): the rank-5 mark, which the
//   veterancy layer's rank 5 adds to the US sniper squads; the spotter's presence; the request (from
//   a purchase until he joins); the near-point mark (while the squad stands at a reinforcement point);
// - the Spotter upgrade (a squad upgrade in the purchase box for 200 manpower, shown at rank 5 while the
//   squad has neither a spotter nor one on his way, bought only with the near-point mark; the SCAR rule
//   answers it), the bonus (an always-on squad ability while the presence mark holds: sight, range and
//   accuracy) and Spot (the spotter's targeted reveal);
// - the `sniper-spotter` strings, Data/scar/hedgefire_sniper_spotter.scar from
//   scripts/templates/sniper-spotter.scar, the mod's scarutil.scar (scripts/lib/scarutil.js);
// - reports/sniper-spotter-verification.json (with --write).
// The US sniper squads themselves carry the squad layer (scripts/lib/sniper-spotter.js) from the build
// that writes them; --check verifies it and their rank-5 mark.
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const lib = require('./lib/rgd-edit');
const localization = require('./lib/localization');
const scarutil = require('./lib/scarutil');
const layer = require('./lib/sniper-spotter');
const veterancy = require('./lib/veterancy');

const args = process.argv.slice(2);
assert(args.length === 1 && ['--write', '--check'].includes(args[0]), 'Use --write or --check');
const write = args[0] === '--write';
const config = layer.config;
const toRef = layer.toRef;
const luaPath = relative => relative.replace(/\.rgd$/, '.lua');
const luaNumber = value => String(Number(value.toPrecision(6)));
const optional = (table, name) => table?.entries?.find(entry => entry.name === name)?.value;
const tables = table => (table?.entries ?? []).filter(entry => entry.value?.entries);
const NO_ACTION = 'action\\ability_action\\no_action.lua';
const NO_UPGRADE_ACTION = 'action\\upgrade_action\\no_action.lua';
const NO_MODIFIER = 'modifiers\\no_modifier.lua';
const REQUIRED_NONE = 'requirements\\required_none.lua';
const SQUAD_UPGRADE = 'requirements\\required_squad_upgrade.lua';
const APPLY_MODIFIERS = 'action\\ability_action\\apply_modifiers_action.lua';
const REVEAL = 'action\\ability_action\\reveal_area.lua';
const firstId = localization.firstId('sniper-spotter');
assert.equal(config.strings.length, 9, 'Nine strings: the spotter, the upgrade, Spot, the near-point requirement\'s line');
const dataPath = relative => path.join(lib.places.source, 'Hedgefire', relative);
const reportPath = path.join(lib.kit, 'reports/sniper-spotter-verification.json');
const previousReport = fs.existsSync(reportPath) ? JSON.parse(fs.readFileSync(reportPath, 'utf8')) : null;
const previousFiles = new Map((previousReport?.files ?? []).map(item => [item.file, item.sha256]));
const failures = [];
const verify = (ok, message) => { if (!ok) failures.push(message); };
const files = [];
// The UI text ids (numbers) of a table, with their paths: a template's own texts must not survive
// into a file made from it (the Drop template's usage line once read "Left-click to drop any found
// weapons" under the Spotter button).
const TEXT_FIELDS = new Set(['screen_name', 'help_text', 'extra_text', 'ui_usage_txt', 'ui_name']);
function texts(table, at = '', out = []) {
  for (const entry of table?.entries ?? []) {
    if (entry.value?.entries) texts(entry.value, `${at}/${entry.name}`, out);
    else if (TEXT_FIELDS.has(entry.name) && typeof entry.value === 'number' && entry.value > 0) out.push({at: `${at}/${entry.name}`, id: entry.value});
  }
  return out;
}
const edit = (relative, change) => {
  const original = lib.readVanilla(relative);
  const data = structuredClone(lib.parse(original).gameData);
  const own = new Set(texts(data).map(text => text.id));
  change(data);
  for (const left of texts(data).filter(text => own.has(text.id))) failures.push(`${relative}: its text ${left.id} is left at ${left.at}`);
  return lib.rebuild(original, data);
};
const setUi = (ui, icon, first) => {
  lib.setField(ui, 'icon_name', icon);
  lib.setField(ui, 'hotkey_name', '');
  lib.setField(ui, 'screen_name', first);
  lib.setField(ui, 'help_text', first + 1);
  lib.setField(ui, 'extra_text', first + 2);
};
function squadUpgrade(relative, present, reason) {
  const node = lib.instance(SQUAD_UPGRADE);
  lib.setField(node, 'upgrade_name', toRef(relative));
  lib.setField(node, 'is_present', present);
  lib.setField(node, 'reason', reason);
  return node;
}
function putRequirement(requirements, node, label) {
  const free = tables(requirements).filter(e => e.value.reference === REQUIRED_NONE).sort((a, b) => a.name.localeCompare(b.name))[0];
  assert(free, `${label}: no free requirement slot`);
  lib.replaceNode(requirements, free.name, node);
}

// --- Markers and the carbine ------------------------------------------------------------------
for (const key of ['rank5', 'present', 'requested', 'near']) files.push({relative: config.markers[key], candidate: lib.readVanilla(config.markers.template)});
files.push({relative: config.spotter.weapon, candidate: edit(config.spotter.weapon_from, data => {
  const range = lib.fieldAt(data, ['weapon_bag', 'range']).value;
  const divide = (table, name) => {
    assert(optional(table, name) > 0, `${config.spotter.weapon_from}: range ${name} is not positive`);
    lib.setField(table, name, Math.fround(optional(table, name) / config.spotter.range_divisor));
  };
  divide(range, 'max');
  const mid = lib.field(range, 'mid').value;
  for (const band of ['short', 'medium', 'long', 'distant']) divide(mid, band);
})});

// --- The spotter --------------------------------------------------------------------------------
const portrait = optional(optional(lib.parse(lib.readVanilla(config.spotter.portrait_from)).gameData, 'ui_ext'), 'icon_name');
assert(portrait, `${config.spotter.portrait_from}: no portrait`);
files.push({relative: config.spotter.entity, candidate: edit(config.spotter.from, data => {
  lib.setField(lib.field(data, 'entity_blueprint_ext').value, 'animator', config.spotter.animator);
  const hardpoints = lib.fieldAt(data, ['combat_ext', 'hardpoints']).value;
  for (const hardpoint of tables(hardpoints)) {
    for (const weapon of tables(optional(hardpoint.value, 'weapon_table'))) {
      const named = optional(weapon.value, 'weapon');
      assert(!named || (hardpoint.name === 'hardpoint_01' && weapon.name === 'weapon_01'), `${config.spotter.from}: another weapon ${named}`);
    }
  }
  lib.setField(lib.fieldAt(hardpoints, ['hardpoint_01', 'weapon_table', 'weapon_01']).value, 'weapon', toRef(config.spotter.weapon));
  lib.setField(lib.fieldAt(data, ['sight_ext', 'sight_package']).value, 'outer_radius', config.spotter.sight);
  lib.setField(lib.field(data, 'population_ext').value, 'personnel_pop', 0);
  const cost = lib.fieldAt(data, ['cost_ext', 'time_cost', 'cost']).value;
  for (const resource of cost.entries.filter(entry => entry.name !== '$REF')) lib.setField(cost, resource.name, 0);
  const ui = lib.field(data, 'ui_ext').value;
  lib.setField(ui, 'icon_name', portrait);
  lib.setField(ui, 'screen_name', firstId);
  lib.setField(ui, 'help_text', firstId + 1);
  const abilities = lib.fieldAt(data, ['ability_ext', 'abilities']).value;
  assert(abilities.entries.every(entry => entry.name === '$REF' || entry.value === ''), `${config.spotter.from}: has abilities of its own`);
  lib.field(abilities, 'ability_01').value = toRef(config.spot.ability);
})});

// --- The Spotter upgrade, the bonus and Spot -------------------------------------------------------
files.push({relative: config.upgrade.file, candidate: edit(config.upgrade.template, data => {
  const bag = lib.field(data, 'upgrade_bag').value;
  assert.equal(optional(bag, 'ui_group'), 'unit_upgrade_panel', `${config.upgrade.template}: not a purchase box item`);
  // The template's own actions go: the SCAR rule answers the purchase.
  const actions = lib.field(bag, 'actions').value;
  for (const entry of tables(actions)) {
    if (entry.value.reference !== NO_UPGRADE_ACTION) lib.replaceNode(actions, entry.name, lib.instance(NO_UPGRADE_ACTION));
  }
  const time = lib.field(bag, 'time_cost').value;
  lib.setField(time, 'time_seconds', config.upgrade.seconds);
  const cost = lib.field(time, 'cost').value;
  for (const resource of cost.entries.filter(entry => entry.name !== '$REF')) lib.setField(cost, resource.name, 0);
  lib.setField(cost, 'manpower', config.cost.manpower);
  lib.setField(bag, 'ui_group_position', config.upgrade.ui_group_position);
  lib.setField(bag, 'has_speech_code', false);
  setUi(lib.field(bag, 'ui_info').value, config.upgrade.icon, firstId + 2);
  // No weight for the AI's own planner: the SCAR rule buys for the AI.
  (function zero(table) {
    for (const entry of table.entries) {
      if (entry.value?.entries) zero(entry.value);
      else if (typeof entry.value === 'number') entry.value = 0;
    }
  })(lib.field(bag, 'ai_info').value);
  const requirements = lib.field(bag, 'requirements').value;
  // The template's own requirements (its submenu mark and its squad size) go.
  for (const entry of tables(requirements)) {
    if (entry.value.reference !== REQUIRED_NONE) lib.replaceNode(requirements, entry.name, lib.instance(REQUIRED_NONE));
  }
  putRequirement(requirements, squadUpgrade(config.markers.rank5, true, 'usage_and_display'), config.upgrade.file);
  putRequirement(requirements, squadUpgrade(config.markers.present, false, 'usage_and_display'), config.upgrade.file);
  putRequirement(requirements, squadUpgrade(config.markers.requested, false, 'usage_and_display'), config.upgrade.file);
  putRequirement(requirements, squadUpgrade(config.upgrade.file, false, 'usage_and_display'), config.upgrade.file);
  const near = squadUpgrade(config.markers.near, true, 'usage');
  lib.setField(near, 'ui_name', firstId + 8);
  putRequirement(requirements, near, config.upgrade.file);
})});
files.push({relative: config.bonus.ability, candidate: edit(config.bonus.template, data => {
  const bag = lib.field(data, 'ability_bag').value;
  assert.equal(optional(bag, 'activation'), 'always_on', `${config.bonus.template}: not always on`);
  lib.setField(bag, 'ui_group_position', 0);
  for (const field of ['icon_name', 'hotkey_name']) lib.setField(lib.field(bag, 'ui_info').value, field, '');
  putRequirement(lib.field(bag, 'requirements').value, squadUpgrade(config.markers.present, true, 'usage'), config.bonus.ability);
  const start = lib.fieldAt(bag, ['action_list', 'start_self_actions']).value;
  const apply = tables(start).filter(e => e.value.reference === APPLY_MODIFIERS);
  assert.equal(apply.length, 1, `${config.bonus.template}: one apply_modifiers_action`);
  const modifiers = lib.field(apply[0].value, 'modifiers').value;
  for (const slot of tables(modifiers)) lib.replaceNode(modifiers, slot.name, lib.instance(NO_MODIFIER));
  const planned = [
    veterancy.modifierNode('sight_radius_modifier', {value: config.bonus.sight_times, usage: 'multiplication', application: 'apply_to_entity'}),
    veterancy.modifierNode('range_weapon_modifier', {value: config.bonus.range_times, usage: 'multiplication', application: 'apply_to_weapon', target: veterancy.MAIN_HARDPOINT}),
    veterancy.modifierNode('accuracy_weapon_modifier', {value: config.bonus.accuracy_times, usage: 'multiplication', application: 'apply_to_weapon', target: veterancy.MAIN_HARDPOINT}),
  ];
  const slots = tables(modifiers).map(e => e.name).sort();
  planned.forEach((node, i) => lib.replaceNode(modifiers, slots[i], node));
})});
files.push({relative: config.spot.ability, candidate: edit(config.spot.template, data => {
  const bag = lib.field(data, 'ability_bag').value;
  assert.equal(optional(bag, 'activation'), 'targeted', `${config.spot.template}: not targeted`);
  lib.setField(bag, 'ui_group_position', config.spot.ui_group_position);
  lib.setField(bag, 'range', config.spot.range);
  lib.setField(bag, 'range_ignore', false);
  // Spot looks into the fog, as Blitzkrieg's spotting does; the flare template could not, and Spot
  // on a hidden squad did nothing (run 20261205T232353Z).
  lib.setField(bag, 'can_target_in_fow', true);
  lib.setField(bag, 'recharge_time', config.spot.recharge);
  setUi(lib.field(bag, 'ui_info').value, config.spot.icon, firstId + 5);
  lib.setField(bag, 'ui_usage_txt', config.spot.usage_text);
  const targets = lib.fieldAt(bag, ['action_list', 'start_target_actions']).value;
  let reveals = 0;
  for (const action of tables(targets)) {
    if (action.value.reference === REVEAL) {
      reveals += 1;
      lib.setField(action.value, 'radius', config.spot.radius);
      lib.setField(action.value, 'duration', config.spot.seconds);
      lib.setField(action.value, 'all_player', false);
      // The reveal outlives the ability, as in every stock targeted reveal (the off-map barrages):
      // the flare template's ended with the ability, after 0.8 s (run 20261205T233344Z).
      lib.setField(action.value, 'fire_and_forget', true);
    } else if (action.value.reference !== NO_ACTION) {
      lib.replaceNode(targets, action.name, lib.instance(NO_ACTION));
    }
  }
  assert.equal(reveals, 1, `${config.spot.template}: one reveal_area`);
})});

// --- The US sniper squads (written by their own build) ---------------------------------------------
const squadReport = config.squads.map(relative => {
  const filename = path.join(lib.source, relative);
  if (!fs.existsSync(filename)) { failures.push(`${relative}: not in the mod source`); return {relative}; }
  const data = lib.parse(fs.readFileSync(filename)).gameData;
  verify(layer.carries(relative, data), `${relative} lacks the sniper spotter layer: rebuild the feature that writes it (build-veterancy.js)`);
  const rank5 = optional(optional(optional(data, 'squad_veterancy_ext'), 'veterancy_rank_info'), 'veterancy_rank_05');
  const marked = JSON.stringify(lib.canonical(rank5 ?? {})).includes(toRef(config.markers.rank5).replaceAll('\\', '\\\\'));
  verify(marked, `${relative}: its rank 5 does not add ${config.markers.rank5}: rebuild build-veterancy.js`);
  return {relative, layer: true, rank5_marker: marked};
});

// --- SCAR ---------------------------------------------------------------------------------------
const scarData = [
  `\tinterval = ${luaNumber(config.scar.interval)},`,
  `\tcost = ${config.cost.manpower},`,
  '\t-- The US sniper squads.',
  '\tsquads = {',
  ...lib.withCopies(config.squads).map(relative => `\t\t"${luaPath(relative)}",`),
  '\t},',
  `\tspotter = "${luaPath(config.spotter.entity)}",`,
  `\trank5 = "${luaPath(config.markers.rank5)}",`,
  `\tpresent = "${luaPath(config.markers.present)}",`,
  `\trequested = "${luaPath(config.markers.requested)}",`,
  `\tnear = "${luaPath(config.markers.near)}",`,
  `\tupgrade = "${luaPath(config.upgrade.file)}",`,
  `\tjoin_distance = ${luaNumber(config.scar.join_distance)},`,
  `\tresend_distance = ${luaNumber(config.scar.resend_distance)},`,
  `\tfront_margin = ${luaNumber(config.scar.front_margin)},`,
  `\tback_seconds = ${luaNumber(config.scar.back_seconds)},`,
  `\tstill_seconds = ${luaNumber(config.scar.still_seconds)},`,
  `\tstill_step = ${luaNumber(config.scar.still_step)},`,
  `\tfight_seconds = ${luaNumber(config.scar.fight_seconds)},`,
  `\tbinoculars = {machine = "${config.scar.binoculars.machine}", raised = "${config.scar.binoculars.raised}", lowered = "${config.scar.binoculars.lowered}"},`,
].join('\n') + '\n';
const DATA_MARK = '--@DATA@--\n';
const template = fs.readFileSync(path.join(lib.kit, config.scar.template), 'latin1');
assert.equal(template.split(DATA_MARK).length, 2, `${config.scar.template}: one ${DATA_MARK.trim()} line`);
assert(!template.includes('\r'), `${config.scar.template}: LF line endings`);
const importLine = `import("${path.basename(config.scar.module)}")`;
assert(scarutil.imports(importLine), `config/scarutil.json lacks ${importLine}`);
const dataFiles = [{relative: config.scar.module, text: template.replace(DATA_MARK, scarData)}, {relative: scarutil.path, text: scarutil.build()}];

// --- Write or verify --------------------------------------------------------------------------
const otherReports = ['garrison-repair', 'base-reinforcement', 'squad-weapons', 'weapon-production', 'crew-flight', 'smart-retreat']
  .map(name => path.join(lib.kit, `reports/${name}-verification.json`)).filter(file => fs.existsSync(file))
  .map(file => JSON.parse(fs.readFileSync(file, 'utf8')));
const knownData = new Set([...otherReports.flatMap(r => r.data_files ?? []), ...(previousReport?.data_files ?? [])].map(item => `${item.file}|${item.sha256}`));
if (write) {
  for (const file of files) {
    const filename = path.join(lib.source, file.relative);
    const earlier = fs.existsSync(filename) && lib.sha(fs.readFileSync(filename)) === previousFiles.get(file.relative) ? [fs.readFileSync(filename)] : [];
    lib.writeSource(file.relative, file.candidate, earlier);
  }
  localization.writeFeatureStrings('sniper-spotter', config.strings, previousReport?.strings ? [previousReport.strings] : []);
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
for (const file of files) {
  const filename = path.join(lib.source, file.relative);
  verify(fs.existsSync(filename) && fs.readFileSync(filename).equals(file.candidate), `Source differs from the plan: ${file.relative}`);
}
try { localization.checkFeatureStrings('sniper-spotter', config.strings); } catch (error) { failures.push(error.message); }
for (const {relative, text} of dataFiles) {
  verify(fs.existsSync(dataPath(relative)) && fs.readFileSync(dataPath(relative), 'latin1') === text, `${relative} differs from the plan`);
}
if (fs.existsSync(dataPath(scarutil.path))) {
  const lines = fs.readFileSync(dataPath(scarutil.path), 'latin1').split(/\r?\n/);
  verify(lines.filter(line => line === importLine).length === 1, `${scarutil.path}: imports ${importLine} once`);
}
// The upgrade's texture is the mod's own (a missing texture shows as BAD UI); Spot's is stock and
// checked against WW2Art.sga by the export. The first build's button and its texture are gone.
const upgradeIcon = `Data/art/ui/ingame/${config.upgrade.icon.replaceAll('\\', '/')}.rgt`;
verify(fs.existsSync(dataPath(upgradeIcon)), `${upgradeIcon}: run scripts/export-spotter-icon.py`);
for (const retired of ['DataAttrib/attrib/abilities/hedgefire_call_spotter.rgd', 'Data/art/ui/ingame/abilities/hedgefire_call_spotter.rgt']) {
  verify(!fs.existsSync(dataPath(retired)), `${retired}: the first build's Spotter button, replaced by the upgrade (Revision 2); delete it`);
}

if (write && !failures.length) {
  fs.writeFileSync(reportPath, JSON.stringify({
    ok: true, design: config.design, settings: 'config/sniper-spotter.json',
    squads: squadReport,
    files: files.map(({relative, candidate}) => ({file: relative, sha256: lib.sha(candidate)})),
    data_files: dataFiles.map(({relative, text}) => ({file: relative, sha256: lib.sha(Buffer.from(text, 'latin1'))})),
    strings: localization.featureEntries('sniper-spotter'),
    runtime_test: 'python scripts/run-runtime-test.py sniper_spotter --race allies --enemy-race axis (tests/runtime/cases/sniper_spotter.scar)',
  }, null, 2) + '\n');
}
if (failures.length) {
  console.error(failures.map(failure => `FAIL ${failure}`).join('\n'));
  process.exit(1);
}
console.log(JSON.stringify({ok: true, mode: write ? 'source written' : 'source verified', files: files.map(file => file.relative),
  squads: squadReport.length, data_files: dataFiles.length}, null, 2));
