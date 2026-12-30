'use strict';
// Five-star veterancy: the squad layer. Design and decisions: docs/veterancy.md; numbers:
// config/veterancy.json.
//
// `apply(relative, data, resolve)` adds veterancy ranks 4 and 5 to one squad's attribute data and,
// for a Panzer Elite squad that chooses a path at each rank, lists its level 4 and 5 path upgrades.
// Ranks 1 to 3 are never edited. Every build that writes a squad file applies this layer before
// encoding it, so a squad that two features change carries both: build-veterancy.js writes the
// squads no other feature writes, build-garrison-repair.js and build-elite-mortar.js apply it to
// theirs, and `build-veterancy.js --check` verifies every squad file in the mod source.
//
// Engine facts it relies on (docs/blitzkrieg-architecture.md, Measured in game):
// - a squad reaches ranks 4 and 5 through `veterancy_rank_04` and `_05` entries;
// - `icon_name` is the art above the heads, `taskbar_icon_name` the selection panel and
//   `kicker_icon_name` the rank-up message; ranks 4 and 5 take their family's rank 4 and 5 texture
//   in all three, so the marks above the heads count the rank as the stock ranks' do;
// - a Panzer Elite squad's "choose a path" indicator is a decorator on an art object of the
//   decorator screens (`upgrade_indicator01` to `03`, flashed by `<squad|vehicle>_upgrade_flash<n>`);
//   ranks 4 and 5 use the fourth and fifth, which build-veterancy.js adds (scripts/lib/path-marks.js);
// - `health_maximum` needs `apply_to_entity`: with an empty application type it does nothing;
// - `max_squad_size` changes every loadout row, so one more soldier is a per-squad factor.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const lib = require('./rgd-edit');
const localization = require('./localization');
const spotter = require('./sniper-spotter');

const config = lib.readConfig('veterancy.json');
const RANK_HASH = {veterancy_rank_04: 1648513076, veterancy_rank_05: 3107732083};
const NEW_RANKS = Object.keys(RANK_HASH);
const ACTION_LISTS = ['squad_actions', 'leader_actions', 'non_leader_actions'];
const NO_ACTION = 'action\\upgrade_action\\no_action.lua';
const NO_MODIFIER = 'modifiers\\no_modifier.lua';
const APPLY_MODIFIERS = 'action\\upgrade_action\\apply_modifiers_action.lua';
const UPGRADE_ADD = 'action\\upgrade_action\\upgrade_add.lua';
const DECORATOR = 'action\\upgrade_action\\ui_decorator_action.lua';
const REQUIREMENT_ACTION = 'action\\upgrade_action\\requirement_action.lua';
const LIEUTENANT = 'sbps/races/allies_commonwealth/soldiers/lieutenant.rgd';
// String offsets in the `veterancy` localization range that the squad layer uses.
const STRING = {officerGift: 32};

const toRef = relative => relative.replace(/\.rgd$/, '.lua').replaceAll('/', '\\');
const toRelative = ref => ref.replaceAll('\\', '/').replace(/\.lua$/, '.rgd');
const optional = (table, name) => table?.entries?.find(entry => entry.name === name)?.value;
const refOf = node => node?.reference ?? optional(node, '$REF') ?? '';
const tables = table => (table?.entries ?? []).filter(entry => entry.value?.entries);
const round = value => Math.round(value * 10000) / 10000;

// Attribute data by attribute-relative path: the mod source's file when there is one, else stock.
const cache = new Map();
function defaultResolve(relative) {
  if (!cache.has(relative)) {
    const own = path.join(lib.source, relative);
    const buffer = fs.existsSync(own) ? fs.readFileSync(own) : lib.readVanilla(relative);
    cache.set(relative, lib.parse(buffer).gameData);
  }
  return cache.get(relative);
}

// --- Which squads, and how they earn ranks ----------------------------------------------------
const squadPath = relative => relative.replace(/^sbps\/races\//, '');
function inScopePath(relative) {
  if (config.scope.except && relative.includes(config.scope.except)) return false;
  if (config.scope.also.includes(relative)) return true;
  return relative.startsWith('sbps/races/') && config.scope.races.includes(squadPath(relative).split('/')[0]);
}
function rankEntries(data) {
  const info = optional(optional(data, 'squad_veterancy_ext'), 'veterancy_rank_info');
  return (info?.entries ?? []).filter(entry => /^veterancy_rank_\d\d$/.test(entry.name) && entry.value?.entries);
}
const stockRanks = data => rankEntries(data).filter(entry => !NEW_RANKS.includes(entry.name));
const experience = entries => ['veterancy_rank_01', 'veterancy_rank_02', 'veterancy_rank_03'].map(name => optional(entries.find(e => e.name === name)?.value, 'experience_value'));

function kindOf(relative) {
  const own = squadPath(relative);
  for (const rule of config.kinds) {
    if (rule.squads?.includes(own)) return rule.kind;
    if (rule.pattern && new RegExp(rule.pattern).test(own) && !(rule.except && new RegExp(rule.except).test(own))) return rule.kind;
  }
  throw new Error(`No unit kind for ${relative}`);
}

function thresholds([, r2, r3]) {
  const {purchase, combat} = config.thresholds;
  if (r3 >= purchase.from_rank_3) return {rule: 'purchase', values: [r3 + purchase.step, r3 + 2 * purchase.step]};
  assert(r3 > r2, `Rank 3 must need more experience than rank 2 (${r2} / ${r3})`);
  return {rule: 'combat', values: [r3 + combat.rank_4_steps * (r3 - r2), r3 + combat.rank_5_steps * (r3 - r2)]};
}

// Panzer Elite style: the squad buys a path upgrade at each rank, or its ranks add one for it.
const PATH_RE = /^upgrade\\axis_pe\\vet_(infantry|vehicle)_(offensive|defensive)_([123])(\.lua)?$/;
function pathUpgradesListed(data) {
  const list = optional(optional(data, 'squad_upgrade_ext'), 'upgrades');
  const kinds = new Set((list?.entries ?? []).map(e => PATH_RE.exec(String(e.value))?.[1]).filter(Boolean));
  assert(kinds.size <= 1, 'A squad lists both infantry and vehicle path upgrades');
  return [...kinds][0] ?? null;
}
function autoPath(rank3) {
  const found = [];
  (function visit(node) {
    for (const entry of tables(node)) {
      if (refOf(entry.value) === UPGRADE_ADD) {
        const match = PATH_RE.exec(String(optional(entry.value, 'upgrade')));
        if (match) found.push({kind: match[1], path: match[2], level: Number(match[3])});
      }
      visit(entry.value);
    }
  })(rank3);
  assert(found.length <= 1, 'A rank adds more than one path upgrade');
  if (found[0]) assert.equal(found[0].level, 3, 'Rank 3 adds a level-3 path upgrade');
  return found[0] ?? null;
}
const pathUpgradeRef = (kind, pathName, level) => `upgrade\\axis_pe\\hedgefire_vet_${kind}_${pathName}_${level}.lua`;

// --- The squad's entities, weapons, abilities and sight ----------------------------------------
function loadoutRows(data) {
  const list = lib.fieldAt(data, ['squad_loadout_ext', 'unit_list']).value;
  return tables(list).map(entry => {
    const type = lib.field(entry.value, 'type').value;
    return {entity: optional(type, 'type'), loadout: refOf(type), num: optional(entry.value, 'num'), max: optional(entry.value, 'max')};
  }).filter(row => row.entity);
}
function weaponHardpoints(entity) {
  const hardpoints = optional(optional(entity, 'combat_ext'), 'hardpoints');
  return tables(hardpoints).filter(hp => tables(optional(hp.value, 'weapon_table')).some(w => optional(w.value, 'weapon'))).map(hp => hp.name).sort();
}
const abilityRefs = table => (table?.entries ?? []).map(e => e.value).filter(v => typeof v === 'string' && v && v.startsWith('abilities\\'));

// --- Modifiers ----------------------------------------------------------------------------------
// The engine side of each stat: modifier blueprint, application type, and which weapons it targets.
// Weapon bonuses go on hardpoint_01, the squad's main weapon, as every stock rank places them.
const STATS = {
  accuracy: {modifier: 'accuracy_weapon_modifier', application: 'apply_to_weapon', weapon: true},
  fire_rate: {modifier: 'cooldown_weapon_modifier', application: 'apply_to_weapon', weapon: true, inverse: true},
  reload_rate: {modifier: 'reload_weapon_modifier', application: 'apply_to_weapon', weapon: true, inverse: true},
  penetration: {modifier: 'weapon_penetration_modifier', application: 'apply_to_weapon', weapon: true},
  suppression_dealt: {modifier: 'weapon_suppression_modifier', application: 'apply_to_weapon', weapon: true},
  received_damage: {modifier: 'received_damage_modifier', application: 'apply_to_entity'},
  received_accuracy: {modifier: 'received_accuracy_modifier', application: 'apply_to_entity'},
  received_penetration: {modifier: 'received_penetration_modifier', application: 'apply_to_entity'},
  received_suppression: {modifier: 'received_suppression_squad_modifier', application: 'apply_to_squad'},
  health: {modifier: 'health_maximum_modifier', application: 'apply_to_entity'},
  health_regeneration: {modifier: 'health_regeneration_modifier', application: 'apply_to_entity'},
  speed: {modifier: 'speed_maximum_modifier', application: 'apply_to_entity'},
};
const MAIN_HARDPOINT = 'hardpoint_01';

function modifierNode(name, {value, usage, application, target = ''}) {
  const node = lib.instance(`modifiers\\${name}.lua`);
  lib.setField(node, 'value', Math.fround(value));
  lib.setField(node, 'usage_type', usage);
  lib.setField(node, 'application_type', application);
  lib.setField(node, 'target_type_name', target);
  lib.setField(node, 'exclusive', false);
  lib.setField(node, 'modifier_id', '');
  return node;
}

// Rank 1 to 3 modifiers of one stat: the product of multiplications and the sum of additions,
// per target (hardpoint), so a rank-5 target lands on its value instead of overshooting it.
function earlierBonus(data, modifierName, target = '') {
  let times = 1;
  let plus = 0;
  const added = new Set();
  for (const rank of stockRanks(data)) {
    (function visit(node) {
      for (const entry of tables(node)) {
        if (refOf(entry.value) === `modifiers\\${modifierName}.lua` && String(optional(entry.value, 'target_type_name')) === target) {
          const value = optional(entry.value, 'value');
          if (optional(entry.value, 'usage_type') === 'addition') { plus += value; added.add(optional(entry.value, 'application_type')); }
          else { assert.equal(optional(entry.value, 'usage_type'), 'multiplication', `${modifierName}: unexpected usage`); times *= value; }
        }
        visit(entry.value);
      }
    })(rank.value);
  }
  return {times, plus, added: [...added]};
}

// The value after ranks 1 to 3 is stock x times + plus (stock ranks combine one form per stat;
// a stat with both is refused). Reaching `factor` x stock takes a multiplication when the earlier
// ranks multiply, and, when they add, an addition computed from the stock value, applied the way
// the earlier addition is.
function towardStock(earlier, factor, stock, application, label) {
  assert(!(earlier.times !== 1 && earlier.plus !== 0), `${label}: earlier ranks both multiply and add`);
  if (earlier.plus === 0) return {usage: 'multiplication', value: factor / earlier.times, application};
  assert(typeof stock === 'number' && stock > 0, `${label}: an added earlier bonus needs the stock value`);
  assert.equal(earlier.added.length, 1, `${label}: earlier additions use one application type`);
  return {usage: 'addition', value: (factor - 1) * stock - earlier.plus, application: earlier.added[0]};
}

// One more soldier: max_squad_size multiplies every loadout row's maximum. The factor must raise
// the largest row by exactly one, keep every other row, and give the squad's total one more, both
// if the engine rounds or floors each result and if it multiplies the total; else the squad takes
// the configured fallback. A squad of one soldier (an officer, a medic, a Knight's Cross holder)
// takes the fallback too: one more would be a second copy of a unique unit (ruling, 2026-11-26).
function squadSizeFactor(rows) {
  const humans = rows.filter(row => row.loadout === 'type_loadout\\unit.lua' && row.max > 0);
  if (humans.length === 0) return {ok: false, why: 'no soldier rows'};
  const main = humans.reduce((a, b) => (b.max > a.max ? b : a));
  const others = rows.filter(row => row !== main && row.max > 0);
  const total = rows.filter(row => row.max > 0).reduce((sum, row) => sum + row.max, 0);
  if (total === 1) return {ok: false, why: 'a squad of one soldier'};
  const low = (main.max + 1) / main.max;
  const high = Math.min((total + 1.5) / total, ...others.map(row => (row.max + 0.5) / row.max));
  if (!(high - low > 0.02)) return {ok: false, why: `rows ${rows.filter(r => r.max > 0).map(r => r.max).join('+')}: no factor raises only the largest row`};
  const factor = Math.fround((low + high) / 2);
  const checks = [[main.max * factor, main.max + 1], ...others.map(row => [row.max * factor, row.max]), [total * factor, total + 1]];
  for (const [value, wanted] of checks) assert(Math.floor(value) === wanted && Math.round(value) === wanted, `Squad size factor ${factor} misses ${wanted}`);
  return {ok: true, factor, rows: `${main.max} -> ${main.max + 1}, total ${total} -> ${total + 1}`};
}

// --- Rank contents ------------------------------------------------------------------------------
function describe(bonus) {
  const {stat, ...rest} = bonus;
  return `${stat} ${Object.entries(rest).map(([k, v]) => `${k} ${v}`).join(' ')}`;
}

// The modifiers and actions one rank adds, with a line each for the report.
function rankContent(relative, data, bonuses, resolve) {
  const modifiers = [];
  const actions = [];
  const notes = [];
  const rows = loadoutRows(data);
  const entities = [...new Set(rows.map(row => row.entity))].map(ref => ({ref, data: resolve(toRelative(ref))}));
  for (const bonus of bonuses) {
    const stat = STATS[bonus.stat];
    if (stat) {
      assert(typeof bonus.times === 'number' || typeof bonus.plus === 'number', `${describe(bonus)}: needs times or plus`);
      const usage = typeof bonus.times === 'number' ? 'multiplication' : 'addition';
      const value = usage === 'multiplication' ? (stat.inverse ? 1 / bonus.times : bonus.times) : bonus.plus;
      modifiers.push({name: stat.modifier, value, usage, application: stat.application, target: stat.weapon ? MAIN_HARDPOINT : '', why: describe(bonus)});
      continue;
    }
    switch (bonus.stat) {
      case 'range': {
        // Snipers, machine guns, anti-tank guns and tanks: the main weapon. Artillery: every
        // weapon of the entities that own its barrages, so a barrage reaches as far as auto-fire.
        const barrageOwners = entities.filter(e => barrageAbilities(e.data).length);
        const hardpoints = kindOf(relative) === 'artillery' && barrageOwners.length
          ? [...new Set(barrageOwners.flatMap(e => weaponHardpoints(e.data)))].sort() : [MAIN_HARDPOINT];
        for (const hardpoint of hardpoints) {
          const plan = towardStock(earlierBonus(data, 'range_weapon_modifier', hardpoint), bonus.times_stock, null, 'apply_to_weapon', `${relative} range ${hardpoint}`);
          modifiers.push({name: 'range_weapon_modifier', ...plan, target: hardpoint, why: `range x${bonus.times_stock} stock (${hardpoint})`});
        }
        break;
      }
      case 'sight': {
        const earlier = earlierBonus(data, 'sight_radius_modifier');
        let sights = [...new Set(entities.map(e => optional(optional(optional(e.data, 'sight_ext'), 'sight_package'), 'outer_radius')).filter(v => v > 0))];
        if (!sights.length) { sights = [config.crew_sight.value]; notes.push(`no entity sees: crew sight ${config.crew_sight.value} m`); }
        assert(earlier.plus === 0 || sights.length === 1, `${relative}: an added earlier sight bonus needs one stock sight, found ${sights.join('/')}`);
        // A multiplier also scales standing sight and a tank commander's bonus. Add just the
        // increase over stock on these crews. The MG42 already adds 15 m before rank five.
        const fixed = ['tank', 'machine_gun'].includes(kindOf(relative)) && !earlier.plus && earlier.times === 1;
        if (fixed) assert.equal(sights.length, 1, relative);
        const plan = fixed
          ? {usage: 'addition', value: (bonus.times_stock - 1) * sights[0], application: 'apply_to_entity'}
          : towardStock(earlier, bonus.times_stock, sights[0], 'apply_to_entity', `${relative} sight`);
        modifiers.push({name: 'sight_radius_modifier', ...plan, target: '', why: `sight x${bonus.times_stock} stock (${sights.join('/')} m${earlier.plus ? ` +${earlier.plus} from ranks 1-3` : ''}${earlier.times !== 1 ? ` x${round(earlier.times)} from ranks 1-3` : ''})`});
        break;
      }
      case 'barrage_range':
      case 'barrage_recharge': {
        const owned = [...new Set([...entities.flatMap(e => barrageAbilities(e.data)), ...barrageAbilities(data, 'squad_ability_ext')])].sort();
        if (!owned.length) { notes.push(`${bonus.stat}: no barrage ability`); break; }
        for (const ability of owned) {
          if (bonus.stat === 'barrage_recharge') {
            modifiers.push({name: 'ability_recharge_time_modifier', value: bonus.times, usage: 'multiplication', application: 'apply_to_ability', target: ability, why: `recharge x${bonus.times} ${short(ability)}`});
          } else {
            const range = optional(lib.field(resolve(toRelative(ability)), 'ability_bag').value, 'range');
            if (!(range > 0)) { notes.push(`barrage_range: ${short(ability)} has no range`); continue; }
            modifiers.push({name: 'ability_max_range_modifier', value: (bonus.times_stock - 1) * range, usage: 'addition', application: 'apply_to_ability', target: ability, why: `range ${range} -> ${round(range * bonus.times_stock)} ${short(ability)}`});
          }
        }
        break;
      }
      case 'squad_size': {
        assert.equal(bonus.plus_soldiers, 1, 'Only one more soldier is supported');
        const size = squadSizeFactor(rows);
        if (size.ok) {
          modifiers.push({name: 'max_squad_size_modifier', value: size.factor, usage: 'multiplication', application: 'apply_to_squad', target: '', why: `one more soldier (${size.rows})`});
        } else {
          notes.push(`one more soldier impossible (${size.why}); fallback ${config.squad_size_fallback.map(describe).join(', ')}`);
          const fallback = rankContent(relative, data, config.squad_size_fallback, resolve);
          modifiers.push(...fallback.modifiers);
        }
        break;
      }
      case 'resources': {
        actions.push({kind: 'resources', manpower: bonus.manpower, munition: bonus.munition, why: describe(bonus)});
        break;
      }
      default:
        throw new Error(`Unknown stat ${bonus.stat}`);
    }
  }
  return {modifiers, actions, notes};
}
const short = ref => String(ref).split('\\').pop().replace(/\.lua$/, '');
function barrageAbilities(data, extension = 'ability_ext') {
  const pattern = new RegExp(config.barrage_abilities);
  return abilityRefs(optional(optional(data, extension), 'abilities')).filter(ref => pattern.test(short(ref)));
}

// An action is kept in a cloned rank when everything it does is a decorator (the Panzer Elite
// "choose a path" indicator above the squad), moved to the rank's own slot by `ownSlot`. Every
// other rank-3 action would apply rank 3 again.
function onlyDecorators(node) {
  const kinds = [];
  (function visit(table) {
    for (const entry of tables(table)) {
      const ref = refOf(entry.value);
      if (/^action\\/.test(ref) && ref !== NO_ACTION) kinds.push(ref);
      visit(entry.value);
    }
  })({entries: [{name: 'self', value: node}]});
  return kinds.includes(DECORATOR) && kinds.every(ref => ref === DECORATOR || ref === REQUIREMENT_ACTION);
}

// Rank 3's indicator decorates `upgrade_indicator03` and flashes it with `<squad|vehicle>_upgrade_flash3`;
// a rank-4 or rank-5 copy shows it in that rank's own place instead.
function ownSlot(action, rank, label) {
  (function visit(table) {
    for (const entry of tables(table)) {
      if (refOf(entry.value) === DECORATOR) {
        for (const slot of tables(entry.value)) {
          const object = optional(slot.value, 'art_object_name');
          if (!object) continue;
          assert.equal(object, 'upgrade_indicator03', `${label}: rank 3 decorates ${object}`);
          lib.setField(slot.value, 'art_object_name', `upgrade_indicator0${rank}`);
          const animation = optional(slot.value, 'animation_name');
          assert(/^(squad|vehicle)_upgrade_flash3$/.test(animation), `${label}: rank 3 flashes ${animation}`);
          lib.setField(slot.value, 'animation_name', animation.replace(/3$/, String(rank)));
        }
      }
      visit(entry.value);
    }
  })({entries: [{name: 'self', value: action}]});
}

function freeActionSlot(table, label) {
  const slot = tables(table).filter(entry => refOf(entry.value) === NO_ACTION).sort((a, b) => a.name.localeCompare(b.name))[0];
  assert(slot, `${label}: no free action slot`);
  return slot;
}

function lieutenantRank3Action(ref) {
  const rank3 = lib.fieldAt(lib.parse(lib.readVanilla(LIEUTENANT)).gameData, ['squad_veterancy_ext', 'veterancy_rank_info', 'veterancy_rank_03']).value;
  const found = tables(lib.field(rank3, 'squad_actions').value).filter(entry => refOf(entry.value) === ref);
  assert.equal(found.length, 1, `The Lieutenant's rank 3 has one ${ref}`);
  return structuredClone(found[0].value);
}

function buildRank(rank3, name, threshold, content, label) {
  const entry = structuredClone(rank3);
  entry.name = name;
  entry.hash = RANK_HASH[name];
  const rank = entry.value;
  lib.setField(rank, 'experience_value', threshold);
  const level = NEW_RANKS.indexOf(name);
  for (const field of ['icon_name', 'taskbar_icon_name', 'kicker_icon_name']) {
    const stock = optional(rank, field);
    const family = config.textures[stock];
    assert(family, `${label}: no rank 4 and 5 textures for ${field} ${stock}`);
    lib.setField(rank, field, family[level]);
  }
  for (const list of ACTION_LISTS) {
    for (const slot of tables(lib.field(rank, list).value)) {
      if (refOf(slot.value) === NO_ACTION) continue;
      if (onlyDecorators(slot.value)) ownSlot(slot.value, level + 4, label);
      else slot.value = lib.instance(NO_ACTION);
    }
  }
  const squadActions = lib.field(rank, 'squad_actions').value;
  for (let start = 0; start < content.modifiers.length; start += 10) {
    const action = lib.instance(APPLY_MODIFIERS);
    const table = lib.field(action, 'modifiers').value;
    const slots = tables(table).filter(e => refOf(e.value) === NO_MODIFIER).map(e => e.name).sort();
    content.modifiers.slice(start, start + 10).forEach((plan, i) => { lib.field(table, slots[i]).value = modifierNode(plan.name, plan); });
    freeActionSlot(squadActions, label).value = action;
  }
  for (const add of content.upgrades ?? []) {
    const action = lib.instance(UPGRADE_ADD);
    lib.setField(action, 'upgrade', add);
    freeActionSlot(squadActions, label).value = action;
  }
  for (const action of content.actions) {
    assert.equal(action.kind, 'resources');
    const gift = lieutenantRank3Action('action\\upgrade_action\\modify_resources.lua');
    for (const resource of ['action', 'fuel', 'munition', 'manpower']) lib.setField(gift, resource, 0);
    lib.setField(gift, 'manpower', action.manpower);
    lib.setField(gift, 'munition', action.munition);
    freeActionSlot(squadActions, label).value = gift;
    const message = lieutenantRank3Action('action\\upgrade_action\\kicker_message_action.lua');
    lib.setField(message, 'message', localization.firstId('veterancy') + STRING.officerGift);
    freeActionSlot(squadActions, label).value = message;
  }
  return entry;
}

// --- The layer ----------------------------------------------------------------------------------
// What `apply` would add to this squad, or null when the squad is not in scope.
function plan(relative, data, resolve = defaultResolve) {
  relative = lib.originOf(relative);
  if (!inScopePath(relative)) return null;
  const ranks = stockRanks(data);
  assert(!rankEntries(data).some(entry => NEW_RANKS.includes(entry.name)), `${relative} already has rank 4 or 5`);
  const xp = experience(ranks);
  if (ranks.length !== 3 || !(xp[2] > 0)) return null;
  const rank3 = ranks.find(entry => entry.name === 'veterancy_rank_03');
  const kind = kindOf(relative);
  const bonus = config.bonuses[kind];
  assert(bonus, `No bonuses for ${kind}`);
  const auto = autoPath(rank3.value);
  const listed = pathUpgradesListed(data);
  const pathStyle = squadPath(relative).startsWith('axis_panzer_elite/') || auto || listed;
  const {rule, values} = thresholds(xp);
  const rank4 = pathStyle ? {modifiers: [], actions: [], notes: []} : rankContent(relative, data, bonus.rank_4, resolve);
  const rank5 = rankContent(relative, data, pathStyle ? bonus.rank_5_signature : [...bonus.rank_5_signature, ...bonus.rank_5], resolve);
  if (auto) {
    rank4.upgrades = [pathUpgradeRef(auto.kind, auto.path, 4)];
    rank5.upgrades = [pathUpgradeRef(auto.kind, auto.path, 5)];
  }
  // All snipers replace stationary sight with double stock sight. Only the listed US squads
  // have a Spotter purchase or take part in the Spotter rule.
  if (kind === 'sniper') rank5.upgrades = [...(rank5.upgrades ?? []), spotter.rank5Marker];
  const paths = listed ? ['offensive', 'defensive'].flatMap(p => [4, 5].map(level => pathUpgradeRef(listed, p, level))) : [];
  return {relative, kind, earning: pathStyle ? 'panzer_elite_paths' : rule === 'purchase' ? 'purchase' : 'combat', thresholds: [...xp, ...values],
    auto_path: auto ? `${auto.kind}_${auto.path}` : null, path_upgrades_listed: paths, rank4, rank5};
}

const lines = content => [...content.modifiers.map(m => `${short(m.name)} ${m.usage === 'addition' ? '+' : 'x'}${round(m.value)}${m.target ? ` @${short(m.target)}` : ''} (${m.why})`),
  ...content.actions.map(a => a.why), ...(content.upgrades ?? []).map(u => `upgrade_add ${u}`), ...content.notes.map(n => `note: ${n}`)];

// Add ranks 4 and 5 (and listed path upgrades) to `data` in place. Returns the report entry, or
// null for a squad out of scope.
function apply(relative, data, resolve = defaultResolve) {
  relative = lib.originOf(relative);
  const planned = plan(relative, data, resolve);
  if (!planned) return null;
  const info = lib.fieldAt(data, ['squad_veterancy_ext', 'veterancy_rank_info']).value;
  const rank3 = lib.field(info, 'veterancy_rank_03');
  info.entries.push(
    buildRank(rank3, 'veterancy_rank_04', planned.thresholds[3], planned.rank4, relative),
    buildRank(rank3, 'veterancy_rank_05', planned.thresholds[4], planned.rank5, relative));
  if (planned.path_upgrades_listed.length) {
    const list = lib.fieldAt(data, ['squad_upgrade_ext', 'upgrades']).value;
    for (const ref of planned.path_upgrades_listed) {
      const slot = list.entries.filter(e => /^upgrade_\d+$/.test(e.name) && e.value === '').sort((a, b) => a.name.localeCompare(b.name))[0];
      assert(slot, `${relative}: no free squad upgrade slot`);
      slot.value = ref;
    }
  }
  const {rank4, rank5, ...rest} = planned;
  return {...rest, rank4: lines(rank4), rank5: lines(rank5)};
}

// The squad's data without this layer: ranks 4 and 5 removed and the path upgrades unlisted.
function strip(data) {
  const copy = structuredClone(data);
  const info = optional(optional(copy, 'squad_veterancy_ext'), 'veterancy_rank_info');
  if (info) info.entries = info.entries.filter(entry => !NEW_RANKS.includes(entry.name));
  const list = optional(optional(copy, 'squad_upgrade_ext'), 'upgrades');
  for (const entry of list?.entries ?? []) if (/^upgrade\\axis_pe\\hedgefire_vet_/.test(String(entry.value))) entry.value = '';
  return copy;
}

module.exports = {config, STRING, toRef, toRelative, defaultResolve, inScopePath, kindOf, plan, apply, strip, rankEntries, NEW_RANKS, pathUpgradeRef, modifierNode, MAIN_HARDPOINT};
