'use strict';
// The levels of Stonewall's units (docs/stonewall.md, "The levels"; settings: config/stonewall-levels.json), for scripts/build-stonewall.js.
//
// The engine keeps five ranks a squad and gives each rank's gifts itself; a rank past its threshold is the script's to give. So a copy of the mode
// keeps the ranks its unit has in a normal match, with thresholds the engine never reaches and marks nobody sees, and the script raises the rank at
// the level this file names. Besides: forty upgrades of the squad, ten ranks of each of four paths, every one asking for a point (an upgrade that the
// script gives while the unit has one to spend) and taking it away; and one upgrade for each gift past the stars.
const assert = require('node:assert/strict');
const lib = require('./rgd-edit');
const localization = require('./localization');

const FEATURE = 'stonewall-levels';
const TEMPLATE = 'upgrade/allies/items/allies_rifle_squad_anti_infantry_package.rgd'; // a stock upgrade a squad buys for itself
const NO_ACTION = 'action\\upgrade_action\\no_action.lua';
const NONE = 'requirements\\required_none.lua';
const GROUP = 'hero_panel'; // the buttons beside the unit's picture (scripts/build-command-card.py)
const toRef = relative => relative.replace(/\.rgd$/, '.lua').replaceAll('/', '\\');
const get = (table, name) => table?.entries?.find(entry => entry.name === name)?.value;
const at = (table, route) => route.split('.').reduce((value, name) => get(value, name), table);
const numbered = (table, name) => table.entries.filter(entry => new RegExp(`^${name}_\\d+$`).test(entry.name)).sort((a, b) => Number(a.name.replace(/\D/g, '')) - Number(b.name.replace(/\D/g, '')));
const pad = number => String(number).padStart(2, '0');

const pointFile = 'upgrade/hedgefire_sw_point.rgd';
const rankFile = (path, rank) => `upgrade/hedgefire_sw_rank_${path}_${rank}.rgd`;
const giftFile = name => `upgrade/hedgefire_sw_gift_${name}.rgd`;

// --- What a rank gives, in words -----------------------------------------------------------------------------------
const signed = (value, word) => `${value > 0 ? '+' : '-'}${Math.abs(value)} % ${word}`;
const factor = word => (value, usage) => usage === 'multiplication' ? Math.round((value - 1) * 100) && signed(Math.round((value - 1) * 100), word) : value && `${value > 0 ? '+' : ''}${Math.round(value * 10) / 10} ${word}`;
const WORDS = [ // the order is the order in the line
  ['health_maximum_modifier', factor('health')],
  ['received_damage_modifier', factor('damage taken')],
  ['received_penetration_modifier', factor('of shells get through')],
  ['damage_weapon_modifier', factor('damage')],
  ['accuracy_weapon_modifier', factor('accuracy')],
  ['weapon_penetration_modifier', factor('penetration')],
  ['range_weapon_modifier', factor('range')],
  ['reload_weapon_modifier', factor('reload time')],
  ['cooldown_weapon_modifier', factor('time between shots')],
  ['received_accuracy_modifier', factor('chance to be hit')],
  ['received_suppression_squad_modifier', factor('suppression')],
  ['max_squad_size_modifier', () => 'a larger squad'],
  ['speed_maximum_modifier', factor('speed')],
  ['sight_radius_modifier', factor('sight')],
  ['weapon_scatter', factor('scatter')],
  ['weapon_suppression_modifier', factor('suppressive fire')],
  ['health_regeneration_modifier', value => value > 0 && 'mends by itself'],
  ['ability_max_range_modifier', () => 'longer ability range'],
  ['ability_recharge_time_modifier', () => 'faster abilities'],
  ['ability_cost_munition_multiplier', () => 'cheaper abilities'],
  ['camouflage_conceal_radius', () => 'better camouflage'],
];
const MOST = 3; // things a line names

function modifiersOf(rank) {
  const out = [];
  (function walk(node) { for (const entry of node?.entries ?? []) if (entry.value?.entries) { const kind = /^modifiers\\(?!no_modifier)(.*)\.lua$/.exec(entry.value.reference ?? '')?.[1]; if (kind) out.push({kind, value: get(entry.value, 'value'), usage: get(entry.value, 'usage_type')}); else walk(entry.value); } })(rank);
  return out;
}
// The abilities (their names) and the choices of a bonus that ask for exactly this rank.
function unlockedAt(gates, rank) {
  const names = [...new Set(gates.filter(gate => gate.rank === rank).map(gate => gate.name))];
  const choices = names.filter(name => /^(Offensive|Defensive) Bonus/.test(name));
  return [...names.filter(name => !choices.includes(name)).map(name => `new: ${name}`), ...(choices.length ? ['choose an offensive or a defensive bonus'] : [])];
}
function line(rank, gates, number) {
  const modifiers = modifiersOf(rank);
  const words = WORDS.map(([kind, say]) => modifiers.filter(modifier => modifier.kind === kind).map(modifier => say(modifier.value, modifier.usage)).find(Boolean)).filter(Boolean);
  const unknown = modifiers.find(modifier => !WORDS.some(([kind]) => kind === modifier.kind));
  assert(!unknown, `no words for ${unknown?.kind}`);
  return [...unlockedAt(gates, number), ...words].slice(0, MOST).join(', ');
}

module.exports = function levels({put, describe, fromMod, nameOf}) {
  const config = lib.readConfig('stonewall-levels.json');
  const strings = [];
  // Every id is even: the script reads a number as a 32-bit float (build-stonewall.js, "Strings").
  const text = value => { let index = strings.indexOf(value); if (index < 0) { index = strings.length; strings.push(value, null); } return localization.firstId(FEATURE) + index; };
  const upgrades = [pointFile, ...config.paths.flatMap(path => Array.from({length: config.path_ranks}, (item, i) => rankFile(path.id, i + 1))), ...config.gifts.map(gift => giftFile(gift.name))];

  function requires(relative, present = true) {
    const node = lib.instance('requirements\\required_squad_upgrade.lua');
    lib.setField(node, 'upgrade_name', toRef(relative));
    lib.setField(node, 'is_present', present);
    lib.setField(node, 'reason', 'usage_and_display');
    return node;
  }
  // One action that applies modifiers to the whole squad ("squad", "add") and to every weapon place of its men and vehicles ("weapons").
  function modifiers({squad = {}, add = {}, weapons = {}}) {
    const action = lib.instance('action\\upgrade_action\\apply_modifiers_action.lua');
    const slots = numbered(get(action, 'modifiers'), 'modifier');
    const wanted = [...Object.entries(squad).map(([kind, value]) => [kind, value, 'multiplication', 'apply_to_squad', '']), ...Object.entries(add).map(([kind, value]) => [kind, value, 'addition', 'apply_to_squad', '']),
      ...Object.entries(weapons).flatMap(([kind, value]) => Array.from({length: config.hardpoints}, (item, i) => [kind, value, 'multiplication', 'apply_to_weapon', `hardpoint_${pad(i + 1)}`]))];
    assert(wanted.length <= slots.length, `${wanted.length} modifiers for ${slots.length} places`);
    wanted.forEach(([kind, value, usage, application, target], i) => {
      const node = lib.instance(`modifiers\\${kind}.lua`);
      for (const [name, setting] of [['value', Math.fround(value)], ['usage_type', usage], ['application_type', application], ['target_type_name', target]]) lib.setField(node, name, setting);
      slots[i].value = node;
    });
    return action;
  }
  // An upgrade a squad gets at once and for nothing, everything else of the stock one taken off.
  function upgrade(relative, {info, position = 0, needs = [], actions = []}) {
    const original = lib.readVanilla(TEMPLATE);
    const data = structuredClone(lib.parse(original).gameData);
    const bag = lib.field(data, 'upgrade_bag').value;
    describe(lib.field(bag, 'ui_info').value, info ?? {icon: ''}, text);
    lib.setField(lib.field(bag, 'ui_info').value, 'hotkey_name', '');
    lib.setField(lib.field(bag, 'time_cost').value, 'time_seconds', 0);
    for (const entry of lib.fieldAt(bag, ['time_cost', 'cost']).value.entries) if (typeof entry.value === 'number') entry.value = 0;
    numbered(lib.field(bag, 'actions').value, 'action').forEach((entry, i) => { entry.value = actions[i] ?? lib.instance(NO_ACTION); });
    numbered(lib.field(bag, 'requirements').value, 'required').forEach((entry, i) => { entry.value = needs[i] ?? lib.instance(NONE); });
    for (const name of ['speech_code_2', 'speech_code_3']) for (const entry of lib.field(bag, name).value.entries) if (/^code_/.test(entry.name)) entry.value = '';
    for (const [name, value] of [['has_speech_code', false], ['ui_event_cue', false], ['validate_actions', false], ['local_max_limit', 0], ['global_max_limit', 0], ['enable_in_hold', true], ['ui_group', GROUP], ['ui_group_position', position]]) lib.setField(bag, name, value);
    const ai = lib.field(bag, 'ai_info').value;
    for (const table of ['military', 'anti_military']) for (const entry of lib.field(ai, table).value.entries) if (typeof entry.value === 'number') entry.value = 0;
    put(relative, original, data);
  }

  function writeUpgrades() {
    const remove = lib.instance('action\\upgrade_action\\upgrade_remove.lua');
    lib.setField(remove, 'upgrade', toRef(pointFile));
    upgrade(pointFile, {});
    config.paths.forEach((path, place) => {
      for (let rank = 1; rank <= config.path_ranks; rank++) upgrade(rankFile(path.id, rank), {
        info: {title: `${path.title} ${rank}`, help: path.help, extra: `Rank ${rank} of ${config.path_ranks}. Costs one point of this unit; it earns one every ${config.point_every} levels.`, icon: `stonewall/rank_${path.id}_${rank}`},
        position: place + 1, needs: [requires(pointFile), requires(rankFile(path.id, rank), false), ...(rank > 1 ? [requires(rankFile(path.id, rank - 1))] : [])], // bought once: else the first rank is offered for ever
        actions: [modifiers(path), structuredClone(remove)],
      });
    });
    for (const gift of config.gifts) upgrade(giftFile(gift.name), {actions: [modifiers(gift)]});
  }

  // What asks for a rank among a squad's and its men's abilities and upgrades: {rank, name}.
  const files = new Map();
  const read = relative => { if (!files.has(relative)) { let data = null; try { data = lib.parse(fromMod(relative)).gameData; } catch (error) { if (error.code !== 'ENOENT') throw error; } files.set(relative, data); } return files.get(relative); };
  const toFile = reference => reference.replaceAll('\\', '/').replace(/\.lua$/i, '.rgd').toLowerCase();
  function gatesOf(data) {
    const held = new Set();
    const collect = table => { for (const entry of table?.entries ?? []) if (typeof entry.value === 'string' && /^(abilities|upgrade)\\/i.test(entry.value)) held.add(toFile(entry.value)); };
    collect(at(data, 'squad_ability_ext.abilities'));
    collect(at(data, 'squad_upgrade_ext.upgrades'));
    for (const row of at(data, 'squad_loadout_ext.unit_list')?.entries ?? []) { const type = at(row.value, 'type.type'); if (type) collect(at(read(toFile(type)), 'ability_ext.abilities')); }
    const gates = [];
    for (const relative of held) {
      const bag = get(read(relative), relative.startsWith('upgrade/') ? 'upgrade_bag' : 'ability_bag');
      const name = nameOf(at(bag, 'ui_info.screen_name'));
      if (name) (function walk(node, denied) { for (const entry of node?.entries ?? []) if (entry.value?.entries) { if (/required_squad_veterancy\.lua$/.test(entry.value.reference ?? '')) { if (!denied) gates.push({rank: get(entry.value, 'veterancy_rank'), name}); } else walk(entry.value, denied || /unary/.test(entry.value.reference ?? '')); } })(get(bag, 'requirements'), false);
    }
    return gates;
  }

  // The five ranks of a copy: its own, or those of the unit named for it in "models", reduced to what fits any unit.
  const RANKS = config.ranks.length;
  const rankNode = (info, number) => get(info, `veterancy_rank_${pad(number)}`);
  const counts = node => node && get(node, 'experience_value') > 0;
  function borrowed(node) {
    const copy = structuredClone(node);
    (function walk(table) {
      for (const entry of table.entries) {
        const reference = entry.value?.reference;
        if (!entry.value?.entries) continue;
        if (/^action\\/.test(reference ?? '') && !/apply_modifiers_action\.lua$/.test(reference)) entry.value = lib.instance(reference.replace(/[^\\]+\.lua$/, 'no_action.lua'));
        else if (/^modifiers\\/.test(reference ?? '') && get(entry.value, 'application_type') === 'apply_to_ability') entry.value = lib.instance('modifiers\\no_modifier.lua');
        else walk(entry.value);
      }
    })(copy);
    return copy;
  }
  function prepare(data, squad) {
    const info = lib.fieldAt(data, ['squad_veterancy_ext', 'veterancy_rank_info']).value;
    const model = config.models[squad];
    const ranks = [];
    for (let number = 1; number <= RANKS; number++) {
      if (!counts(rankNode(info, number))) {
        assert(model, `${squad} has no rank ${number} and no model for it`);
        const source = rankNode(at(read(`sbps/races/${model}.rgd`), 'squad_veterancy_ext.veterancy_rank_info'), number);
        assert(counts(source), `${model} has no rank ${number}`);
        const name = `veterancy_rank_${pad(number)}`;
        const node = borrowed(source);
        if (get(info, name)) lib.field(info, name).value = node; else lib.addEntry(info, name, {type: 100}, node);
      }
      const rank = rankNode(info, number);
      lib.setField(rank, 'experience_value', config.threshold * number);
      for (const [name, value] of [['hide_ingame_veterancy_art', true], ['icon_name', ''], ['taskbar_icon_name', ''], ['kicker_icon_name', '']]) lib.setField(rank, name, value);
      ranks.push(rank);
    }
    const extension = lib.field(data, 'squad_upgrade_ext').value;
    if (get(extension, 'number_of_slots') === undefined) lib.addEntry(extension, 'number_of_slots', {type: 0}, -1); else lib.setField(extension, 'number_of_slots', -1);
    const list = lib.field(extension, 'upgrades').value;
    const places = numbered(list, 'upgrade');
    const open = places.filter(entry => entry.value === '');
    upgrades.forEach((relative, i) => { if (open[i]) open[i].value = toRef(relative); else lib.addEntry(list, `upgrade_${places.length + i - open.length + 1}`, places[0], toRef(relative)); });
    const gates = gatesOf(data);
    return ranks.map((rank, i) => { const words = line(rank, gates, i + 1); return words ? text(words) : 0; }); // 0: the rank gives nothing by itself, the script gives a point more
  }

  const scar = relative => relative.replace(/\.rgd$/, '.lua');
  return {
    prepare, writeUpgrades, text, FEATURE, strings,
    // The script's table (Data/scar/hedgefire_stonewall_data.scar).
    // `sign`: what the script adds to a level it shows, so that the engine module takes the level's picture and not the number of Assault's heroes.
    script: () => ({last: config.last, sign: lib.readConfig('engine-patch.json').level_sign.added, curve: config.curve, every: config.point_every, ranks: config.ranks, threshold: config.threshold, point: scar(pointFile),
      paths: config.paths.map(path => ({id: path.id, files: Array.from({length: config.path_ranks}, (item, i) => scar(rankFile(path.id, i + 1)))})),
      gifts: config.gifts.map(gift => ({level: gift.level, file: scar(giftFile(gift.name)), text: text(gift.title)}))}),
  };
};
