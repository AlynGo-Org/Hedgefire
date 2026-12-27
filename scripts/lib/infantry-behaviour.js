'use strict';
// Infantry behaviour in combat. Design: docs/infantry-behaviour.md; settings:
// config/infantry-behaviour.json.
//
// `plans()`: Hedgefire's copies of stock squad AI plans, as [{relative, text}]. Each keeps its stock
// file's header (the import of squadai-util and the battle chatter) and replaces the plan table with
// one move. The mod's Data folder is read before the archive, so a copy replaces the stock plan.
//
// `apply(relative, data)`: the squad layer. A squad whose attack plan is a rifle plan and whose men
// mostly carry a close-range weapon (config.close_range) gets the close plan instead: no distance type
// of a plan tells a submachine gun from a rifle of the same range. Every build that writes a squad file
// applies it after the other squad layers: build-veterancy.js, build-squad-weapons.js,
// build-garrison-repair.js and build-elite-mortar.js to theirs, build-infantry-behaviour.js to the
// squads no other build writes; `build-infantry-behaviour.js --check` verifies every squad file.
const path = require('node:path');
const assert = require('node:assert/strict');
const lib = require('./rgd-edit');
const {fileData} = require('./squad-weapons');

const config = lib.readConfig('infantry-behaviour.json');
const optional = (table, name) => table?.entries?.find(entry => entry.name === name)?.value;
const tables = table => (table?.entries ?? []).filter(entry => entry.value?.entries);
const toRelative = ref => ref.replaceAll('\\', '/').replace(/\.lua$/, '.rgd');
const RIFLE_PLANS = new Set(config.close_range.rifle_plans);
const MAX_MEDIUM_ACCURACY = Math.fround(config.close_range.max_medium_accuracy);

// --- The plans ------------------------------------------------------------------------------------
const number = value => Number.isInteger(value) ? value.toFixed(1) : String(value);
// The move `m` (an entry of config.moves) as a squad AI action.
function moveAction(m, formation) {
  return `ACTION_MOVE_POSTURE_EXT( ${m.distance}, ${number(m.percentage)}, ${number(m.cover_radius)}, ${number(m.cover_angle)}, `
    + `"${formation}", ${m.pace}, ${m.min_pace}, ${m.posture}, ${m.min_posture}, ${number(m.delay)}, `
    + `${m.allow_backwards}, ${m.allow_leave_los}, ${m.always_move} )`;
}
// `text` as comment lines of at most `width` characters after `prefix`.
function commentLines(prefix, text, width = 100) {
  const lines = [];
  let line = '';
  for (const word of text.split(' ')) {
    if (line && prefix.length + line.length + 1 + word.length > width) {
      lines.push(prefix + line);
      line = word;
    } else line = line ? `${line} ${word}` : word;
  }
  if (line) lines.push(prefix + line);
  return lines;
}
// A data phase of `name` whose elements all take `action`.
const dataPhase = (name, action) => [
  '\t{',
  '\t\ttype = DATA_PHASE,',
  `\t\tname = "${name}",`,
  '\t\t{',
  '\t\t\tapply_to = ET_All,',
  '\t\t\tactions = ',
  '\t\t\t{',
  `\t\t\t\t${action},`,
  '\t\t\t}',
  '\t\t},',
  '\t},',
];
// The plan table: the move; for a move that holds (config.hold), then a wait, the keeping move (to the
// move's keep_percentage, without a cover search and without stepping back, and only for a target out of
// range) and a return to the wait;
// for a move with a stay, then one long wait. An entry with `"none": true` makes no move: its table
// holds only its reason, as the stock empty-plan's holds nothing.
function planTable(plan) {
  const m = config.moves[plan.move];
  assert(m, `No move "${plan.move}" in config/infantry-behaviour.json`);
  const hold = config.hold;
  const lines = [
    'plan = ',
    '{',
    '\t------------------------------------------------------------------------------',
    ...commentLines('\t-- ', `Hedgefire (docs/infantry-behaviour.md): ${m.why}`),
  ];
  if (m.none) {
    assert(!m.hold && !m.stay && m.distance === undefined, `The move "${plan.move}" makes none, so it has no move, hold or stay`);
    lines.push('}');
    return lines;
  }
  lines.push(...dataPhase(m.phase, moveAction(m, plan.formation)));
  if (m.hold) {
    assert(typeof m.keep_percentage === 'number', `The move "${plan.move}" holds, so it needs a keep_percentage`);
    const keep = {...m, percentage: m.keep_percentage, cover_radius: 0, cover_angle: 0, allow_backwards: false, always_move: false};
    lines.push('\t------------------------------------------------------------------------------',
      ...commentLines('\t-- ', hold.why),
      ...dataPhase(hold.phase, `ACTION_WAIT_RANDOM( ${number(hold.min_seconds)}, ${number(hold.max_seconds)} )`),
      ...dataPhase(hold.keep, moveAction(keep, plan.formation)),
      `\tPHASE_GOTO( "${hold.again}", "${hold.phase}" ),`);
  }
  if (m.stay) lines.push(...dataPhase(m.stay.phase, `ACTION_WAIT_PRECISE( ${number(m.stay.seconds)} )`));
  lines.push('}');
  return lines;
}
// The mod's copies of the stock plans.
function plans() {
  const {SgaArchive} = require(path.join(lib.places.tools, 'rgd-suite/bundled/rgd-tools/dist/sga'));
  const archive = new SgaArchive(path.resolve(lib.places.game, config.stock_archive));
  return config.plans.map(plan => {
    const stock = archive.extractFile(plan.stock_path).toString('latin1');
    const eol = stock.includes('\r\n') ? '\r\n' : '\n';
    const marker = eol + config.plan_line;
    const at = stock.indexOf(marker);
    assert(at >= 0 && stock.indexOf(marker, at + 1) < 0, `${plan.stock_path}: a line starting "${config.plan_line}" must occur exactly once`);
    return {relative: plan.path, move: plan.move, text: stock.slice(0, at + eol.length) + planTable(plan).map(line => line + eol).join('')};
  });
}

// --- The squad layer --------------------------------------------------------------------------------
const planOf = data => optional(optional(data, 'squad_combat_behaviour_ext'), 'squad_ai_file');
// The weapon most of the squad's men carry: each loadout row's soldier's first weapon, counted by the
// row's men; null when no row names a soldier with a weapon.
function mainWeapon(data) {
  const men = new Map();
  for (const {value: row} of tables(optional(optional(data, 'squad_loadout_ext'), 'unit_list'))) {
    const soldier = optional(optional(row, 'type'), 'type');
    if (typeof soldier !== 'string' || !soldier.endsWith('.lua')) continue;
    const table = optional(optional(optional(optional(fileData(toRelative(soldier)), 'combat_ext'), 'hardpoints'), 'hardpoint_01'), 'weapon_table');
    const weapon = optional(optional(table, 'weapon_01'), 'weapon');
    if (typeof weapon !== 'string' || !weapon.endsWith('.lua')) continue;
    men.set(weapon, (men.get(weapon) ?? 0) + (optional(row, 'max') ?? 0));
  }
  let best = null;
  for (const [weapon, count] of men) if (best === null || count > men.get(best)) best = weapon;
  return best;
}
// {weapon, medium_accuracy} when the squad names a rifle plan and its men's weapon is close-range.
function closeRange(data) {
  const plan = planOf(data);
  if (typeof plan !== 'string' || !RIFLE_PLANS.has(plan.toLowerCase())) return null;
  const weapon = mainWeapon(data);
  if (weapon === null) return null;
  const medium = optional(optional(optional(fileData(toRelative(weapon)), 'weapon_bag'), 'accuracy'), 'medium');
  return typeof medium === 'number' && medium <= MAX_MEDIUM_ACCURACY ? {weapon: toRelative(weapon), medium_accuracy: medium} : null;
}

// The layer, in place. Returns the report entry, or null for a squad it leaves alone.
function apply(relative, data) {
  const close = closeRange(data);
  if (close === null) return null;
  const from = planOf(data);
  lib.setField(lib.field(data, 'squad_combat_behaviour_ext').value, 'squad_ai_file', config.close_range.plan);
  return {relative, from, to: config.close_range.plan, ...close};
}

module.exports = {config, plans, planOf, mainWeapon, closeRange, apply};
