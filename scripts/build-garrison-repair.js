'use strict';
// Garrison repair (revision 11): a player HQ, bunker or machine-gun nest, or a house a player
// converted into a building, with an unlocked engineer squad inside shows a Repair toggle on its
// own panel; while it is on, the engineers inside repair the structure as an HQ is repaired, and
// at full health the toggle switches itself off. Unconverted houses show no toggle. Outside,
// Repair is vanilla.
// Design, precedents and limits: docs/garrison-repair.md. Settings: config/garrison-repair.json.
// In-game tests: tests/runtime/cases/garrison_repair.scar and ui_garrison_repair.scar.
//
//   node scripts/build-garrison-repair.js --write   build abilities, upgrades, structure and squad overrides, strings, SCAR
//   node scripts/build-garrison-repair.js --check   verify source matches the plan
//
// Attribute data for the ability mechanics, as in the stock game:
// - Crew mark (squad side): one hidden always_on ability per unlock, active while the squad is
//   garrisoned and unlocked. Each engineer inside runs an area target action (entity_targets,
//   radius 5) that marks the occupied structure or house with the crew upgrade; leaving runs the
//   end actions, which remove it.
// - Structure side: every selected player structure owns the Repair toggle, shown only while it
//   carries the crew upgrade. Converting a house adds the house toggle to it (the conversion
//   upgrades carry an ability add, as in Blitzkrieg; no house file is overridden), shown only while
//   it carries the crew upgrade and a conversion. While a toggle is on, its area target action
//   gives the squads inside the repair order slot item, which the game removes when the toggle
//   goes off or the squad leaves.
// - Crew repair (squad side): each vanilla repair the squads use gets a hidden always_on ability
//   that runs only while the squad is garrisoned, unlocked and ordered. Its area target gives the
//   occupied structure or house an exclusive health regeneration modifier at the vanilla repair
//   rate and sets its Blowtorch_State to Active, as vanilla Repair does to its target (the HQ,
//   bunker and nest models then play the spinning repair icon); the game undoes both when the
//   ability ends. House models have no repair icon, so the house toggle repeats a "Repairing"
//   kicker while it is on.
// - Houses: every convertible house takes the HQ health settings (no panel health system,
//   repairable, hit points scaled to keep the stock durability), so that the regeneration
//   modifier repairs a converted house as it repairs an HQ (user decision, 2026-11-12). This
//   needs the RGD writer patch patches/rgd-suite-preserve-table-int.patch, checked below.
// - Squads own the crew abilities statically. A Panzer Elite squad that a repair improvement
//   (player upgrade) reaches owns two crews, gated on the player owning none of the improvements
//   or at least one, as Blitzkrieg gates the two Panzer Elite repairs; a swap would miss squads
//   that already exist when the improvement is bought (measured).
// SCAR, where data cannot express the behaviour (scripts/templates/garrison-repair.scar): a rule
// stops the toggle of a structure at full health and gives a converted house its broken walls
// back then. The mod's copy of the stock scarutil.scar imports it.
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const lib = require('./lib/rgd-edit');
const localization = require('./lib/localization');
const veterancy = require('./lib/veterancy');
const squadWeapons = require('./lib/squad-weapons');
const scarutilLib = require('./lib/scarutil');
const baseReinforcement = require('./lib/base-reinforcement');
const weaponProduction = require('./lib/weapon-production');
const blitzkriegVehicles = require('./lib/blitzkrieg-vehicles');
const companyCommanders = require('./lib/company-commanders');
const infantryBehaviour = require('./lib/infantry-behaviour');
const sniperSpotter = require('./lib/sniper-spotter');
const smartRetreat = require('./lib/smart-retreat');
const garrisonOccupants = require('./lib/garrison-occupants');
const forwardHqs = require('./lib/forward-hqs');

const args = process.argv.slice(2);
assert(args.length === 1 && ['--write', '--check'].includes(args[0]), 'Use --write or --check');
const write = args[0] === '--write';
const config = lib.readConfig('garrison-repair.json');
const ABILITY_NO_ACTION = 'action\\ability_action\\no_action.lua';
const UPGRADE_NO_ACTION = 'action\\upgrade_action\\no_action.lua';
const CRITICAL_NO_ACTION = 'action\\critical_action\\no_action.lua';
const REQUIRED_NONE = 'requirements\\required_none.lua';
const REQUIRED_IN_STATE = 'requirements\\required_in_state.lua';
const REQUIRED_SQUAD_UPGRADE = 'requirements\\required_squad_upgrade.lua';
const REQUIRED_ENTITY_UPGRADE = 'requirements\\required_entity_upgrade.lua';
const REQUIRED_SLOT_ITEM = 'requirements\\required_slot_item.lua';
const REQUIRED_BINARY = 'requirements\\required_binary_expr.lua';
const REQUIRED_PLAYER_UPGRADE = 'requirements\\required_player_upgrade.lua';
const REPLACE = 'action\\upgrade_action\\replace_ability_action.lua';
const HEAL = 'action\\ability_action\\heal_action.lua';
const TARGET = 'action\\ability_action\\target.lua';
const UPGRADE_ADD = 'action\\ability_action\\upgrade_add.lua';
const UPGRADE_REMOVE = 'action\\ability_action\\upgrade_remove.lua';
const SLOT_ITEM_APPLY = 'action\\critical_action\\slot_item_apply.lua';
const SLOT_ITEM_REMOVE = 'action\\critical_action\\slot_item_remove.lua';
const REQUIREMENT_ACTION = 'action\\ability_action\\requirement_action.lua';
const APPLY_MODIFIERS = 'action\\critical_action\\apply_modifiers_action.lua';
const ANIMATOR_STATE = 'action\\critical_action\\animator_set_state.lua';
const KICKER = 'action\\ability_action\\kicker_message_action.lua';
const REGENERATION = 'modifiers\\health_regeneration_modifier.lua';
const NO_MODIFIER = 'modifiers\\no_modifier.lua';
const BINARY = 'type_ability_target_type\\binary_expr.lua';
const UNARY = 'type_ability_target_type\\unary_expr.lua';
const EXPRESSION_FLAG = 0x62E649F3; // unnamed bool on target expressions; vanilla top-level nodes set it
const ACTION_LISTS = ['start_self_actions', 'start_target_actions', 'end_self_actions', 'end_target_actions'];
const toRef = relative => relative.replace(/\.rgd$/, '.lua').replaceAll('/', '\\');
const toRelative = ref => ref.replaceAll('\\', '/').replace(/\.lua$/, '.rgd');
const short = ref => ref.split('\\').pop().replace(/\.lua$/, '');
const tables = table => table.entries.filter(entry => entry.type === 100 || entry.type === 101);
const get = (table, name) => table?.entries?.find(entry => entry.name === name)?.value;
const strings = table => (table?.entries ?? []).filter(e => e.name !== '$REF' && typeof e.value === 'string' && e.value);
const firstId = localization.firstId('garrison-repair');
const STRING = {kitName: 0, kitHelp: 1, kitExtra: 2, toggleHelp: 3, houseToggleHelp: 4, repairing: 5};
assert.equal(config.strings.length, Object.keys(STRING).length, 'One string per STRING slot');
const spec = config.in_structure;
const kitSpec = config.upgrade;
const toggleSpec = config.toggle;
const houseSpec = config.converted_toggle;
const houseHealth = config.houses;
const scarSpec = config.scar;
const UNLOCK = {kit: toRef(kitSpec.file), expert_engineer: toRef(config.expert_engineer.file)};
const markOf = Object.fromEntries(Object.entries(config.crew.mark).map(([unlock, relative]) => [unlock, toRef(relative)]));
const markRefs = new Set(Object.values(markOf));
// The crew of each vanilla repair (ungated variants), every crew, and the two crews gated on the
// Panzer Elite repair improvements (config.improvements).
const crewOf = new Map(config.crew.variants.filter(v => !v.while).map(v => [toRef(v.vanilla), toRef(v.file)]));
const crewRefs = new Set(config.crew.variants.map(v => toRef(v.file)));
const gatedCrew = Object.fromEntries(config.crew.variants.filter(v => v.while).map(v => [v.while, toRef(v.file)]));
assert.deepEqual(Object.keys(gatedCrew).sort(), ['improved', 'unimproved'], 'One crew per improvement state');
const improvementRefs = config.improvements.upgrades.map(toRef);
const crewMarker = toRef(config.markers.crew);
const orderRef = toRef(config.order.file);
const toggleRef = toRef(toggleSpec.file);
const houseToggleRef = toRef(houseSpec.file);
// The conversions this build writes, and those another does (the Airborne Company's, which scripts/build-blitzkrieg-vehicles.js copies with the button).
const allConversions = [...houseSpec.conversions, ...houseSpec.copied_conversions];
const conversionRefs = allConversions.map(toRef);
// The mark of a converted house's second page, where a squad's button may stand in the toggle's cell (config/forward-hqs.json).
const housePageRef = toRef(forwardHqs.config.page_mark);

// --- Target expressions ----------------------------------------------------------
// Evaluate a type_ability_target_type expression for a described target.
function accepts(expression, target) {
  switch (short(expression.reference)) {
    case 'all': return true;
    case 'allied': return target.allied;
    case 'enemy': return target.enemy;
    case 'has_unit_type': return target.types.includes(short(get(expression, 'unit_type')));
    case 'binary_expr': {
      const left = accepts(get(expression, 'target_info1'), target);
      const right = accepts(get(expression, 'target_info2'), target);
      const operation = get(expression, 'operation');
      assert(['and', 'or'].includes(operation), `Unmodelled operation: ${operation}`);
      return operation === 'and' ? left && right : left || right;
    }
    case 'unary_expr':
      assert.equal(get(expression, 'operation'), 'not');
      return !accepts(get(expression, 'target_info'), target);
    default: throw new Error(`Unmodelled target expression: ${expression.reference}`);
  }
}
// Sample targets. A garrisoned house belongs to its occupant while held (hold_ext.revert_ownership)
// and returns to the world when the squad leaves (releasedHouse); a converted house stays the
// player's (heldHouse covers both).
const SAMPLES = {
  heldHouse: {allied: true, enemy: false, types: ['ambient_building']},
  releasedHouse: {allied: false, enemy: false, types: ['ambient_building']},
  enemyHouse: {allied: false, enemy: true, types: ['ambient_building']},
  ownBunker: {allied: true, enemy: false, types: ['building', 'defence_building']},
  enemyBunker: {allied: false, enemy: true, types: ['building', 'defence_building']},
  ownVehicle: {allied: true, enemy: false, types: ['vehicle']},
  enemyVehicle: {allied: false, enemy: true, types: ['vehicle']},
  ownInfantry: {allied: true, enemy: false, types: ['infantry']},
  wreckedBridge: {allied: false, enemy: false, types: ['wrecked_bridge']},
};
// The crew mark marks structures and houses.
const STRUCTURES = new Set(['heldHouse', 'ownBunker']);
// The leaving search accepts "not enemy" rather than "allied", so that a house whose ownership
// returns to the world as the squad leaves is still unmarked (the runtime test caught this).
const LEFT_STRUCTURES = new Set(['heldHouse', 'releasedHouse', 'ownBunker']);
// The crew repair regenerates structures and houses (houses have the HQ health settings).
const REPAIRED = new Set(['heldHouse', 'ownBunker']);
function expression(ref, fields = {}) {
  const node = lib.instance(ref);
  for (const [name, value] of Object.entries(fields)) lib.setField(node, name, value);
  return node;
}
function binary(operation, left, right) {
  const node = expression(BINARY, {operation});
  lib.setField(node, EXPRESSION_FLAG, true);
  lib.replaceNode(node, 'target_info1', left);
  lib.replaceNode(node, 'target_info2', right);
  return node;
}
const hasType = type => expression('type_ability_target_type\\has_unit_type.lua', {unit_type: type});
function anyStructureType() {
  const [first, ...rest] = Object.values(spec.unit_types).map(hasType);
  return rest.reduce((left, right) => binary('or', left, right), first);
}
// allied and a structure or a house
const alliedStructure = () => binary('and', expression('type_ability_target_type\\allied.lua'), anyStructureType());
// not enemy and one of the target unit types
function notEnemyStructure() {
  const notEnemy = expression(UNARY, {operation: 'not'});
  lib.setField(notEnemy, EXPRESSION_FLAG, true);
  lib.replaceNode(notEnemy, 'target_info', expression('type_ability_target_type\\enemy.lua'));
  return binary('and', notEnemy, anyStructureType());
}
function healActions(table, found = []) {
  for (const entry of tables(table)) {
    if (entry.value.reference === HEAL) found.push(entry.value);
    healActions(entry.value, found);
  }
  return found;
}
// The heal a vanilla repair applies to an allied structure, in hit points per second per squad
// (probe_repair_rates). Over-repair's extra health above maximum (bonus_health_amount) is not
// carried over: vanilla decays it in the end actions of the targeted repair.
function structureHeal(bag, label) {
  const heals = healActions(lib.field(bag, 'action_list').value).filter(heal => accepts(get(heal, 'target_info'), SAMPLES.ownBunker));
  assert.equal(heals.length, 1, `Expected one structure heal: ${label}`);
  return {amount: get(heals[0], 'amount'), vanilla_bonus_health_amount: get(heals[0], 'bonus_health_amount')};
}

// --- Requirements and actions ----------------------------------------------------------
function setRequirementTable(table, requirements) {
  const slots = tables(table).map(entry => entry.name).filter(name => /^required_\d+$/.test(name))
    .sort((a, b) => Number(a.split('_')[1]) - Number(b.split('_')[1]));
  assert(slots.length >= requirements.length, 'Not enough requirement slots');
  slots.forEach((name, i) => lib.replaceNode(table, name, requirements[i] ?? lib.instance(REQUIRED_NONE)));
}
const setRequirements = (bag, requirements) => setRequirementTable(lib.field(bag, 'requirements').value, requirements);
const garrisoned = () => expression(REQUIRED_IN_STATE, {garrisoned: true, reason: 'usage'});
const squadUpgrade = (ref, reason) => expression(REQUIRED_SQUAD_UPGRADE, {upgrade_name: ref, is_present: true, reason});
const entityUpgrade = (ref, reason) => expression(REQUIRED_ENTITY_UPGRADE, {upgrade_name: ref, is_present: true, reason});
const ordered = () => expression(REQUIRED_SLOT_ITEM, {slot_item: orderRef, min_owned: 1, max_owned: 10, reason: 'usage'});
// left or right, as a requirement (required_binary_expr: each side is a requirement table)
function either(left, right, reason = 'usage_and_display') {
  const node = expression(REQUIRED_BINARY, {operation: 'or', reason});
  setRequirementTable(lib.field(node, 'requirement_table_1').value, [left]);
  setRequirementTable(lib.field(node, 'requirement_table_2').value, [right]);
  return node;
}
// The house carries one of the conversions: nested ors, as Blitzkrieg nests its forward HQ gate.
const anyConversion = () => conversionRefs.map(ref => entityUpgrade(ref, 'usage_and_display')).reduceRight((right, left) => either(left, right));
// The player owns none of the repair improvements, or at least one (gates of the two Panzer Elite crews).
const playerUpgrade = (ref, present) => expression(REQUIRED_PLAYER_UPGRADE, {upgrade_name: ref, is_present: present, reason: 'usage'});
const improvementGates = {
  unimproved: () => improvementRefs.map(ref => playerUpgrade(ref, false)),
  improved: () => [improvementRefs.map(ref => playerUpgrade(ref, true)).reduceRight((right, left) => either(left, right, 'usage'))],
};
function clearActions(bag) {
  const list = lib.field(bag, 'action_list').value;
  for (const name of ACTION_LISTS) {
    for (const action of tables(lib.field(list, name).value)) action.value = lib.instance(ABILITY_NO_ACTION);
  }
  return list;
}
const slotNames = table => tables(table).map(entry => entry.name).sort();
const putAction = (table, index, ref) => lib.replaceNode(table, slotNames(table)[index], lib.instance(ref));
function upgradeAction(table, index, ref, upgrade) {
  const node = putAction(table, index, ref);
  lib.setField(node, 'upgrade', upgrade);
  return node;
}
// An area target action, placed in an action list (by default as its first action).
function areaTarget(list, listName, {entityTargets, unitType = '', filter, radius, slot = 0}) {
  const table = lib.field(list, listName).value;
  const node = lib.replaceNode(table, slotNames(table)[slot], lib.instance(TARGET));
  lib.setField(node, 'entity_targets', entityTargets);
  lib.setField(node, 'do_recalc_targets', true);
  lib.setField(node, 'die_with_creator', true);
  lib.setField(node, 'unit_type', unitType);
  lib.replaceNode(node, 'target_info', filter);
  lib.setField(lib.field(node, 'area_info').value, 'area_type', 'circle');
  lib.setField(lib.field(node, 'area_info').value, 'radius', radius);
  return lib.field(node, 'subactions').value;
}
// The structure an engineer inside occupies (entity_targets: structures are entities without a
// squad; the stock and Blitzkrieg data set it for every building search).
const structureSearch = (list, listName, filter, slot = 0) => areaTarget(list, listName, {entityTargets: true, filter, radius: spec.radius, slot});
// A hidden always_on ability of the engineers inside, from the proven in-garrison template.
function crewAbility(requirements) {
  const original = lib.readVanilla(config.crew.template);
  const data = structuredClone(lib.parse(original).gameData);
  const bag = lib.field(data, 'ability_bag').value;
  assert.equal(get(bag, 'activation'), 'always_on');
  assert.equal(get(bag, 'enable_in_hold'), true);
  assert.equal(get(bag, 'squad_caster'), 'all_entities');
  assert.equal(get(bag, 'ui_group_position'), 0, 'A crew ability has no button');
  setRequirements(bag, requirements);
  return {original, data, list: clearActions(bag)};
}

// --- Crew mark: one per unlock ---------------------------------------------------------
function buildMark(unlock) {
  const {original, data, list} = crewAbility([garrisoned(), squadUpgrade(UNLOCK[unlock], 'usage')]);
  upgradeAction(structureSearch(list, 'start_target_actions', alliedStructure()), 0, UPGRADE_ADD, crewMarker);
  // Leaving: "not enemy" rather than "allied", so a structure whose ownership changes as the
  // squad leaves is still unmarked.
  upgradeAction(structureSearch(list, 'end_target_actions', notEnemyStructure()), 0, UPGRADE_REMOVE, crewMarker);
  // Leaving also drops the repair order: the toggle's area action does not take it back from a
  // squad that walks away from a structure left switched on (runtime test, bunker). A critical
  // action in an ability list needs a requirement_action around it, as in the Blitzkrieg Churchill
  // AVRE's end actions.
  const drop = putAction(lib.field(list, 'end_self_actions').value, 0, REQUIREMENT_ACTION);
  lib.setField(drop, 'check_self', true);
  lib.setField(putAction(lib.fieldAt(drop, ['action_table', 'critical_actions']).value, 0, SLOT_ITEM_REMOVE), 'slot_item', orderRef);
  return {relative: config.crew.mark[unlock], candidate: lib.rebuild(original, data)};
}

// --- Crew repair: one per vanilla repair -------------------------------------------------
// heal_action does nothing to a structure reached by an area target, and a requirement_action
// in the subactions never ran its actions (runtime tests). A health regeneration modifier
// applied directly repairs, as the Blitzkrieg triage center heals, and goes when the ability
// ends. Every engineer inside applies one, so it is exclusive: they do not stack, and the
// structure gains the squad's vanilla Repair rate, which is per squad whatever its size.
// The structure's Blowtorch_State goes Active while it is repaired, as vanilla Repair sets it on
// its target: the HQ, bunker and nest models then play their spinning repair icon (house models
// have no such state; the house toggle's kicker stands in for it).
function buildRepair({vanilla, file, unlock, while: phase}) {
  const heal = structureHeal(lib.field(lib.parse(lib.readVanilla(vanilla)).gameData, 'ability_bag').value, vanilla);
  const {original, data, list} = crewAbility([garrisoned(), squadUpgrade(UNLOCK[unlock], 'usage'), ordered(), ...(phase ? improvementGates[phase]() : [])]);
  const subactions = structureSearch(list, 'start_target_actions', alliedStructure());
  const apply = putAction(subactions, 0, APPLY_MODIFIERS);
  const regeneration = lib.replaceNode(lib.field(apply, 'modifiers').value, 'modifier_01', lib.instance(REGENERATION));
  lib.setField(regeneration, 'value', heal.amount / spec.regeneration_hp_per_second_per_value);
  lib.setField(regeneration, 'application_type', 'apply_to_entity');
  lib.setField(regeneration, 'usage_type', 'addition');
  lib.setField(regeneration, 'exclusive', true);
  const icon = putAction(subactions, 1, ANIMATOR_STATE);
  lib.setField(icon, 'state_machine_name', spec.repair_icon.state_machine);
  lib.setField(icon, 'do_action_state_name', spec.repair_icon.on);
  lib.setField(icon, 'undo_action_state_name', spec.repair_icon.off);
  return {relative: file, candidate: lib.rebuild(original, data)};
}

// --- Repair toggles (structure side) ------------------------------------------------------
// The structure toggle shows with the crew mark; the house toggle also needs a conversion, stands on the
// first page of the house's panel and repeats the "Repairing" kicker above the house while it is on.
const kickerFields = () => {
  const k = houseSpec.kicker;
  const [r, g, b, a] = k.colour_rgba;
  return {message: firstId + k.string, message_colour_r: r, message_colour_g: g, message_colour_b: b, message_colour_a: a,
    message_duration: k.duration, loop_interval: k.loop_interval, team_only: k.team_only};
};
assert.equal(houseSpec.kicker.string, STRING.repairing, 'The kicker shows the Repairing string');
function buildToggle(file, requirements, help, kicker = false) {
  const original = lib.readVanilla(toggleSpec.template);
  const data = structuredClone(lib.parse(original).gameData);
  const bag = lib.field(data, 'ability_bag').value;
  for (const [name, value] of Object.entries({
    activation: 'toggle', enable_in_hold: true, casters_can_evacuate: false, garrison_target: false,
    squad_caster: 'one_entity', target: 'tp_any', range: 0, range_ignore: true, chase_target: false,
    is_default_action: false, disable_combat: false, duration_time: -1, ui_usage_txt: 0,
    validate_actions: false, has_speech_code: false,
    ui_group_position: toggleSpec.ui_group_position, ui_alternate_icon: toggleSpec.icons.off,
  })) lib.setField(bag, name, value);
  setRequirements(bag, requirements);
  const list = clearActions(bag);
  // The button shows icon_name while on and ui_alternate_icon while off: lit while repairing.
  lib.setField(lib.field(bag, 'ui_info').value, 'icon_name', toggleSpec.icons.on);
  // While on: the squads inside hold the repair order (the forward HQ toggle reaches them so).
  const order = areaTarget(list, 'start_target_actions', {entityTargets: false, unitType: toggleSpec.squad_search.unit_type,
    filter: expression('type_ability_target_type\\allied.lua'), radius: toggleSpec.squad_search.radius});
  lib.setField(putAction(order, 0, SLOT_ITEM_APPLY), 'slot_item', orderRef);
  if (kicker) {
    const node = putAction(lib.field(list, 'start_self_actions').value, 0, KICKER);
    for (const [name, value] of Object.entries(kickerFields())) lib.setField(node, name, value);
  }
  const ui = lib.field(bag, 'ui_info').value;
  assert.equal(lib.field(ui, 'extra_text').value, 0, 'Vanilla Repair has no extra text');
  lib.setField(ui, 'hotkey_name', '');
  lib.setField(ui, 'help_text', firstId + help);
  return {relative: file, candidate: lib.rebuild(original, data)};
}
const buildStructureToggle = () => buildToggle(toggleSpec.file, [entityUpgrade(crewMarker, 'usage_and_display')], STRING.toggleHelp);
const buildHouseToggle = () => buildToggle(houseSpec.file, [entityUpgrade(crewMarker, 'usage_and_display'), anyConversion(),
  expression(REQUIRED_ENTITY_UPGRADE, {upgrade_name: housePageRef, is_present: false, reason: 'display'})], STRING.houseToggleHelp, true);

function buildCrewMarker() {
  const original = lib.readVanilla(config.markers.template);
  return {relative: config.markers.crew, candidate: lib.rebuild(original, structuredClone(lib.parse(original).gameData))};
}

function buildOrder() {
  const original = lib.readVanilla(config.order.template);
  const data = structuredClone(lib.parse(original).gameData);
  const bag = lib.field(data, 'slot_item_bag').value;
  for (const [name, value] of Object.entries(config.order.fields)) lib.setField(bag, name, value);
  lib.setField(lib.field(bag, 'ui_info').value, 'icon_name', '');
  return {relative: config.order.file, candidate: lib.rebuild(original, data)};
}

// --- Structures that get the toggle ----------------------------------------------------
const uiPositionCache = new Map();
function uiPosition(ref, bagName) {
  const key = `${bagName}:${ref}`;
  if (!uiPositionCache.has(key)) {
    const relative = toRelative(ref);
    const file = path.join(lib.vanilla, relative);
    uiPositionCache.set(key, fs.existsSync(file) ? get(lib.field(lib.parse(fs.readFileSync(file)).gameData, bagName).value, 'ui_group_position') : null);
  }
  return uiPositionCache.get(key);
}
function walk(directory) {
  return fs.readdirSync(directory, {withFileTypes: true}).flatMap(entry => entry.isDirectory()
    ? walk(path.join(directory, entry.name)) : entry.name.endsWith('.rgd') ? [path.join(directory, entry.name)] : []);
}
// The player structures (ebps/races/, unit type building): the HQs and the bunkers and
// machine-gun nests (user decision, 2026-11-10); they get the structure toggle. The houses
// (ebps/environment/, unit type ambient_building) that a player can convert into a building, the
// house that became an HQ (user decision, 2026-11-11): their conversion adds the house toggle, and
// they get the HQ health settings (config.houses). Both must be garrisonable by command.
const upgradesOffered = data => ['standard_upgrades', 'addon_upgrades'].flatMap(table => strings(get(get(data, 'upgrade_ext'), table)).map(e => e.value));
function selectStructures() {
  const selected = [];
  const houses = [];
  const skipped = {excluded: [], no_ability_ext: [], no_free_slot: [], load_by_command_disallowed: [], abilities_disabled_in_hold: [], houses_not_convertible: 0};
  const candidates = [
    ...walk(path.join(lib.vanilla, 'ebps', 'races')).map(file => ({file, unitType: 'building'})),
    ...walk(path.join(lib.vanilla, 'ebps', 'environment')).map(file => ({file, unitType: 'ambient_building'})),
  ];
  for (const {file, unitType} of candidates) {
    const buffer = fs.readFileSync(file);
    if (!buffer.includes('hold_infantry')) continue;
    const data = lib.parse(buffer).gameData;
    const hold = get(data, 'hold_ext');
    if (!hold || !strings(get(hold, 'acceptable_types')).some(e => /hold_infantry\.lua$/.test(e.value))) continue;
    const types = strings(get(get(data, 'type_ext'), 'unit_type_list')).map(e => e.value);
    if (!types.includes(unitType)) continue;
    const relative = path.relative(lib.vanilla, file).replaceAll('\\', '/');
    const house = unitType === 'ambient_building';
    if (house && !upgradesOffered(data).some(ref => conversionRefs.includes(ref))) { skipped.houses_not_convertible += 1; continue; }
    if (relative in config.structures.excluded) { skipped.excluded.push(relative); continue; }
    if (get(hold, 'disallow_load_command') !== false) { skipped.load_by_command_disallowed.push(relative); continue; }
    if (get(hold, 'enable_trigger_abilities_in_hold') !== true) { skipped.abilities_disabled_in_hold.push(relative); continue; }
    const abilities = get(get(data, 'ability_ext'), 'abilities');
    if (!abilities) { skipped.no_ability_ext.push(relative); continue; }
    if (!abilities.entries.some(e => /^ability_\d+$/.test(e.name ?? '') && e.value === '')) { skipped.no_free_slot.push(relative); continue; }
    // The toggle's position must be free on this structure's panel.
    for (const entry of strings(abilities)) assert.notEqual(uiPosition(entry.value, 'ability_bag'), toggleSpec.ui_group_position, `${relative}: ${entry.value} uses the toggle position`);
    for (const ref of upgradesOffered(data)) assert.notEqual(uiPosition(ref, 'upgrade_bag'), toggleSpec.ui_group_position, `${relative}: ${ref} uses the toggle position`);
    if (house) houses.push(relative);
    else selected.push({relative, kind: /\/hq[^/]*\.rgd$/.test(relative) ? 'hq' : 'bunker_or_nest'});
  }
  return {selected, houses, skipped};
}
// A structure's panel also shows the in-hold abilities of the squads inside it (the game logged a
// clash at position 8 with the Wehrmacht medical kit), so the toggle must avoid their positions too.
function inHoldSquadPositions() {
  const button = new Map(); // ability ref -> its in-hold button position, or null
  const used = new Map();
  for (const file of walk(path.join(lib.vanilla, 'sbps'))) {
    const abilities = get(get(lib.parse(fs.readFileSync(file)).gameData, 'squad_ability_ext'), 'abilities');
    for (const entry of strings(abilities)) {
      if (!button.has(entry.value)) {
        const relative = toRelative(entry.value);
        const bag = fs.existsSync(path.join(lib.vanilla, relative)) ? lib.field(lib.parse(lib.readVanilla(relative)).gameData, 'ability_bag').value : null;
        const shown = bag && get(bag, 'enable_in_hold') === true && get(bag, 'activation') !== 'always_on' && get(bag, 'ui_group_position') !== 0;
        button.set(entry.value, shown ? get(bag, 'ui_group_position') : null);
      }
      const position = button.get(entry.value);
      if (position !== null) used.set(position, [...new Set([...(used.get(position) ?? []), short(entry.value)])]);
    }
  }
  return used;
}

// --- Upgrades ----------------------------------------------------------------------
function upgradeFrom(relative, base, configure) {
  const original = lib.readVanilla(base);
  const data = structuredClone(lib.parse(original).gameData);
  configure(lib.field(data, 'upgrade_bag').value);
  return {relative, candidate: lib.rebuild(original, data)};
}
function freeSlot(actions) {
  const free = tables(actions).filter(a => a.value.reference === UPGRADE_NO_ACTION).sort((a, b) => a.name.localeCompare(b.name))[0];
  assert(free, 'No free upgrade action slot');
  return free;
}
const swapsIn = table => tables(table).filter(entry => entry.value.reference === REPLACE).map(entry => ({
  remove: lib.field(entry.value, 'ability_to_remove').value, add: lib.field(entry.value, 'ability_to_add').value,
  strict: lib.field(entry.value, 'requires_removal').value,
}));

// The kit is a plain squad upgrade: owning it is the unlock. It changes no ability.
const kitFile = upgradeFrom(kitSpec.file, kitSpec.template, bag => {
  for (const action of tables(lib.field(bag, 'actions').value)) action.value = lib.instance(UPGRADE_NO_ACTION);
  // Squad-item requirements (in supply) are kept from the template.
  const cost = lib.fieldAt(bag, ['time_cost', 'cost']).value;
  for (const resource of cost.entries.filter(e => e.name !== '$REF')) lib.setField(cost, resource.name, 0);
  lib.setField(cost, 'munition', kitSpec.munition);
  lib.setField(lib.field(bag, 'time_cost').value, 'time_seconds', kitSpec.seconds);
  lib.setField(bag, 'has_speech_code', false);
  lib.setField(bag, 'ui_group_position', kitSpec.ui_group_position);
  const ui = lib.field(bag, 'ui_info').value;
  lib.setField(ui, 'icon_name', kitSpec.icon_name);
  lib.setField(ui, 'hotkey_name', '');
  lib.setField(ui, 'screen_name', firstId + STRING.kitName);
  lib.setField(ui, 'help_text', firstId + STRING.kitHelp);
  lib.setField(ui, 'extra_text', firstId + STRING.kitExtra);
});

// --- Squads and structures -------------------------------------------------------------
const slotNumber = (name, prefix) => Number(new RegExp(`^${prefix}_(\\d+)$`).exec(name)?.[1]);
function addToFirstFree(table, prefix, value, relative) {
  const slots = table.entries.filter(e => slotNumber(e.name, prefix));
  assert(!slots.some(slot => slot.value === value), `${value} already present: ${relative}`);
  const free = slots.filter(slot => slot.value === '').sort((a, b) => slotNumber(a.name, prefix) - slotNumber(b.name, prefix))[0];
  assert(free, `No free ${prefix} slot: ${relative}`);
  free.value = value;
  return free.name;
}
const squadAbilities = data => lib.fieldAt(data, ['squad_ability_ext', 'abilities']).value.entries.map(e => e.value).filter(v => typeof v === 'string' && v && v !== 'tables\\ability_table.lua');
const squadUpgrades = data => lib.fieldAt(data, ['squad_upgrade_ext', 'upgrades']).value.entries.map(e => e.value).filter(v => typeof v === 'string' && v && v !== 'tables\\upgrade_table.lua');
const expertAdds = swapsIn(lib.field(lib.field(lib.parse(lib.readVanilla(config.expert_engineer.file)).gameData, 'upgrade_bag').value, 'actions').value);
assert.equal(expertAdds.length, 1, 'Vanilla Expert Engineer has one repair swap');
assert(crewOf.has(expertAdds[0].add), `No repair ability for ${expertAdds[0].add}`);
const kitCrewOf = new Map(Object.entries(config.kit_variant_of).map(([from, to]) => [toRef(from), crewOf.get(toRef(to))]));
// Whether a repair improvement swaps this squad's vanilla repair (the stock filter actions).
const vanillaUpgradeBag = relative => lib.field(lib.parse(lib.readVanilla(relative)).gameData, 'upgrade_bag').value;
const improvedSwap = swap => swap.remove === toRef(config.improvements.vanilla_from) && swap.add === toRef(config.improvements.vanilla_to);
const reachedByImprovement = squadRef => config.improvements.upgrades.some(upgrade => swapsForSquad(vanillaUpgradeBag(upgrade), squadRef).some(improvedSwap));
// The crew abilities a squad owns: its unlock's mark and the repair of each vanilla repair it has;
// a squad that an improvement reaches owns the two gated Panzer Elite crews instead of the base one.
function squadPlan(relative, unlock) {
  if (unlock === 'expert_engineer') return [markOf[unlock], crewOf.get(expertAdds[0].add)];
  const owned = squadAbilities(lib.parse(lib.readVanilla(relative)).gameData);
  let repairs = [...new Set(owned.filter(ref => kitCrewOf.has(ref)).map(ref => kitCrewOf.get(ref)))];
  assert(repairs.length > 0, `Squad owns no repair with a crew ability: ${relative}`);
  if (reachedByImprovement(toRef(relative))) {
    const base = crewOf.get(toRef(config.improvements.vanilla_from));
    assert(repairs.includes(base), `${relative}: an improvement reaches it, but it has no base Panzer Elite crew`);
    repairs = repairs.flatMap(ref => ref === base ? [gatedCrew.unimproved, gatedCrew.improved] : [ref]);
  }
  return [markOf[unlock], ...repairs];
}
const squadList = [...kitSpec.squads.map(s => [s, 'kit']), ...config.expert_engineer.squads.map(s => [s, 'expert_engineer'])];
const squadFiles = squadList.map(([relative, unlock]) => {
  const original = lib.readVanilla(relative);
  const squad = structuredClone(lib.parse(original).gameData);
  const abilities = lib.fieldAt(squad, ['squad_ability_ext', 'abilities']).value;
  const added = squadPlan(relative, unlock).map(ref => ({ref, slot: addToFirstFree(abilities, 'ability', ref, relative)}));
  let kitSlot = null;
  if (unlock === 'kit') kitSlot = addToFirstFree(lib.fieldAt(squad, ['squad_upgrade_ext', 'upgrades']).value, 'upgrade', toRef(kitSpec.file), relative);
  else assert(squadUpgrades(squad).includes(UNLOCK.expert_engineer), `Expert Engineer must be purchasable: ${relative}`);
  // These squads are in five-star veterancy too, which this build applies to the files it writes
  // (scripts/lib/veterancy.js; build-veterancy.js --check verifies it).
  veterancy.apply(relative, squad);
  // These squads carry the squad weapons layer too (scripts/lib/squad-weapons.js;
  // build-squad-weapons.js --check verifies it).
  squadWeapons.apply(relative, squad);
  // The weapon production layer (scripts/lib/weapon-production.js): no squad written here is a
  // shop's own button today, so it changes nothing; it stays so a future one is covered.
  weaponProduction.apply(relative, squad);
  blitzkriegVehicles.apply(relative, squad);
  // The infantry behaviour layer (scripts/lib/infantry-behaviour.js; build-infantry-behaviour.js
  // --check verifies it): the Pioneers, close-range squads, get the close-range attack plan.
  infantryBehaviour.apply(relative, squad);
  sniperSpotter.apply(relative, squad);
  smartRetreat.apply(relative, squad);
  // The garrison height (scripts/lib/garrison-occupants.js; build-garrison-occupants.js --check verifies it).
  garrisonOccupants.applySquad(relative, squad);
  return {relative, unlock, candidate: lib.rebuild(original, squad), added, kitSlot};
});
const structurePlan = selectStructures();
// A structure's repair is a health regeneration modifier. It raises the health of a structure
// that is repairable in vanilla (health_ext.can_repair), so the structures keep their health
// flags; every selected one must be repairable.
const structureFiles = structurePlan.selected.map(({relative, kind}) => {
  const original = lib.readVanilla(relative);
  const data = structuredClone(lib.parse(original).gameData);
  assert.equal(get(lib.field(data, 'health_ext').value, 'can_repair'), true, `${relative}: not repairable in vanilla`);
  const slot = addToFirstFree(lib.fieldAt(data, ['ability_ext', 'abilities']).value, 'ability', toggleRef, relative);
  // The HQs offer the Replacement Depot too (scripts/lib/base-reinforcement.js;
  // build-base-reinforcement.js --check verifies it).
  baseReinforcement.applyHq(relative, data);
  // The weapon production layer: no structure written here is a shop today; it changes nothing.
  weaponProduction.apply(relative, data);
  blitzkriegVehicles.apply(relative, data);
  // It looks for its occupants' targets as far as their weapons reach (scripts/lib/garrison-occupants.js;
  // build-garrison-occupants.js --check verifies it).
  garrisonOccupants.apply(relative, data);
  return {relative, kind, slot, candidate: lib.rebuild(original, data)};
});
// The SCAR rule takes a converted house to own the house toggle: every convertible, garrisonable
// house has an ability extension with a free slot, as the stock houses that Blitzkrieg's
// conversion gives its submenu.
const skippedHouses = [...structurePlan.skipped.no_ability_ext, ...structurePlan.skipped.no_free_slot].filter(relative => relative.startsWith('ebps/environment/'));
assert.deepEqual(skippedHouses, [], 'Convertible houses without a free ability slot');
assert(structurePlan.houses.length > 0, 'No convertible house found');
// Houses take the HQ health settings, so that the regeneration modifier repairs a converted house
// as it repairs an HQ (user decision, 2026-11-12). The writer must reproduce a stock building file
// byte for byte, or the rebuilt houses' panel data breaks their damage (config.houses.writer_note).
{
  const stock = lib.readVanilla(structurePlan.houses[0]);
  assert(lib.rebuild(stock, structuredClone(lib.parse(stock).gameData)).equals(stock),
    'The RGD writer does not reproduce a stock house: apply patches/rgd-suite-preserve-table-int.patch to local/tools/rgd-suite');
}
// A panel house gets the HQ health settings with its hit points scaled; a house that already uses
// hit points in vanilla (two campaign towers) only becomes repairable, keeping its durability.
const panelHouse = data => get(lib.field(data, 'building_destruction_ext').value, 'use_panel_health_system') === true;
function houseEdits(data) {
  const health = lib.field(data, 'health_ext').value;
  if (panelHouse(data)) {
    lib.setField(lib.field(data, 'building_destruction_ext').value, 'use_panel_health_system', houseHealth.use_panel_health_system);
    // RGD floats are 32-bit: plan the value the file will hold.
    lib.setField(health, 'hitpoints', Math.fround(get(health, 'hitpoints') * houseHealth.hitpoints_multiplier));
  }
  lib.setField(health, 'can_repair', houseHealth.can_repair);
}
const houseFiles = structurePlan.houses.map(relative => {
  const original = lib.readVanilla(relative);
  const data = structuredClone(lib.parse(original).gameData);
  assert.equal(get(lib.field(data, 'health_ext').value, 'can_repair'), false, `${relative}: already repairable in vanilla`);
  const panels = panelHouse(data);
  houseEdits(data);
  // Its occupants' targets, and twice its soldiers (scripts/lib/garrison-occupants.js); what a forward headquarters has (scripts/lib/forward-hqs.js).
  garrisonOccupants.apply(relative, data);
  forwardHqs.applyHouse(relative, data);
  return {relative, kind: 'house', panels, candidate: lib.rebuild(original, data)};
});
// Converting a house adds the house toggle to it: an ability add (replace_ability_action that
// removes nothing) in the conversion upgrade, as Blitzkrieg's convert_ambient_building adds
// building_submenue_fhq. Everything else in the upgrade stays vanilla.
const conversionFiles = houseSpec.conversions.map(relative => upgradeFrom(relative, relative, bag => {
  const actions = lib.field(bag, 'actions').value;
  assert(!swapsIn(actions).length, `${relative}: vanilla already swaps an ability`);
  const node = lib.replaceNode(actions, freeSlot(actions).name, lib.instance(REPLACE));
  lib.setField(node, 'ability_to_remove', '');
  lib.setField(node, 'ability_to_add', houseToggleRef);
  lib.setField(node, 'apply_to_entities_in_squad', false);
  lib.setField(node, 'requires_removal', false);
  forwardHqs.applyConversion(relative, bag);
}));

// --- SCAR rule -------------------------------------------------------------------------
// The swaps an upgrade applies to a squad: its own, and those of filter actions for that squad.
function swapsForSquad(bag, squadRef) {
  const actions = lib.field(bag, 'actions').value;
  const swaps = swapsIn(actions);
  for (const filter of tables(actions).filter(a => short(a.value.reference) === 'filter_action')) {
    if (get(filter.value, 'squad_type') === squadRef) swaps.push(...swapsIn(lib.fieldAt(filter.value, ['action_table', 'upgrade_actions']).value));
  }
  return swaps;
}
const luaPath = relative => relative.replace(/\.rgd$/, '.lua');
const luaNumber = value => String(Number(value.toPrecision(6)));
const bpList = (getter, relatives) => ['{', ...relatives.map(r => `\t\t${getter}("${luaPath(r)}"),`), '\t}'].join('\n');
const scarData = [
  `\tinterval = ${luaNumber(scarSpec.interval)},`,
  `\torder = BP_GetSlotItemBlueprint("${luaPath(config.order.file)}"),`,
  `\tstructure_toggle = BP_GetAbilityBlueprint("${luaPath(toggleSpec.file)}"),`,
  `\thouse_toggle = BP_GetAbilityBlueprint("${luaPath(houseSpec.file)}"),`,
  '\t-- A house that carries one of these is converted and owns the house toggle.',
  `\tconversions = ${bpList('BP_GetUpgradeBlueprint', allConversions)},`,
  '\t-- The player structures that own the structure toggle.',
  `\tstructures = ${bpList('BP_GetEntityBlueprint', structureFiles.map(s => s.relative))},`,
].join('\n') + '\n';
const DATA_MARK = '--@DATA@--\n';
const scarTemplate = fs.readFileSync(path.join(lib.kit, scarSpec.template), 'latin1');
assert.equal(scarTemplate.split(DATA_MARK).length, 2, `${scarSpec.template}: one ${DATA_MARK.trim()} line`);
assert(!scarTemplate.includes('\r'), `${scarSpec.template}: LF line endings`);
const scarModule = scarTemplate.replace(DATA_MARK, scarData);
const {SgaArchive} = require(path.join(lib.places.tools, 'rgd-suite/bundled/rgd-tools/dist/sga'));
// The mod's scarutil.scar has one source (scripts/lib/scarutil.js, config/scarutil.json): the stock
// file plus every Hedgefire module's import, this one's among them.
const moduleImport = `import("${path.basename(scarSpec.module)}")`;
assert(scarutilLib.imports(moduleImport), `config/scarutil.json lacks ${moduleImport}`);
const stockScarutil = scarutilLib.stock();
const scarutil = scarutilLib.build();
const dataFiles = [{relative: scarSpec.module, text: scarModule}, {relative: scarutilLib.path, text: scarutil}];
const dataPath = relative => path.join(lib.places.source, 'Hedgefire', relative);

// --- Write or verify -----------------------------------------------------------------
const markFiles = Object.keys(config.crew.mark).map(buildMark);
const repairFiles = config.crew.variants.map(buildRepair);
const files = [...markFiles, ...repairFiles, buildStructureToggle(), buildHouseToggle(), buildCrewMarker(), buildOrder(), kitFile,
  ...conversionFiles, ...squadFiles, ...structureFiles, ...houseFiles];
assert.equal(new Set(files.map(f => f.relative)).size, files.length, 'A file is planned twice');
const reportPath = path.join(lib.kit, 'reports/garrison-repair-verification.json');
const previousReport = fs.existsSync(reportPath) ? JSON.parse(fs.readFileSync(reportPath, 'utf8')) : null;
const previousFiles = new Map((previousReport?.files ?? []).map(item => [item.file, item.sha256]));
const isEarlierBuild = relative => {
  const filename = path.join(lib.source, relative);
  return fs.existsSync(filename) && lib.sha(fs.readFileSync(filename)) === previousFiles.get(relative);
};
assert(!config.retired_files.some(relative => files.some(file => file.relative === relative)), 'A retired file is also built');
if (write) {
  for (const file of files) {
    // An earlier build of this feature is a known state that may be replaced.
    const earlier = isEarlierBuild(file.relative) ? [lib.readSource(file.relative)] : [];
    lib.writeSource(file.relative, file.candidate, earlier);
  }
  for (const relative of config.retired_files) {
    const filename = path.join(lib.source, relative);
    if (!fs.existsSync(filename)) continue;
    assert(isEarlierBuild(relative), `Retired file was modified independently: ${relative}`);
    fs.unlinkSync(filename);
  }
  // Files an earlier build wrote and this plan no longer has (revision 8 dropped the 246 house
  // overrides) are removed too, but only while they are exactly what that build wrote.
  const planned = new Set(files.map(file => file.relative));
  for (const relative of previousFiles.keys()) {
    if (planned.has(relative) || !fs.existsSync(path.join(lib.source, relative))) continue;
    assert(isEarlierBuild(relative), `A file this feature built earlier was modified independently: ${relative}`);
    fs.unlinkSync(path.join(lib.source, relative));
    for (let folder = path.dirname(path.join(lib.source, relative)); folder !== lib.source && fs.readdirSync(folder).length === 0; folder = path.dirname(folder)) {
      fs.rmdirSync(folder);
    }
  }
  localization.writeFeatureStrings('garrison-repair', config.strings, previousReport?.strings ? [previousReport.strings] : []);
  // The SCAR files may replace only what an earlier build wrote.
  const previousData = new Map((previousReport?.data_files ?? []).map(item => [item.file, item.sha256]));
  for (const {relative, text} of dataFiles) {
    const filename = dataPath(relative);
    if (fs.existsSync(filename)) {
      const current = fs.readFileSync(filename);
      assert(current.toString('latin1') === text || lib.sha(current) === previousData.get(relative), `Review independently modified ${relative}`);
    }
    fs.mkdirSync(path.dirname(filename), {recursive: true});
    fs.writeFileSync(filename, text, 'latin1');
  }
}
for (const file of files) assert(lib.readSource(file.relative).equals(file.candidate), `Source differs from the plan: ${file.relative}`);
for (const relative of config.retired_files) assert(!fs.existsSync(path.join(lib.source, relative)), `Retired file still in source: ${relative}`);
localization.checkFeatureStrings('garrison-repair', config.strings);
for (const {relative, text} of dataFiles) assert.equal(fs.readFileSync(dataPath(relative), 'latin1'), text, `${relative} differs from the plan`);
// Read back from the written files: the mod's scarutil.scar is the stock file plus the mod's
// imports, this module's once, right after the stock garrison helper's; the module lists the
// structures that own the structure toggle, and calls what the rule needs.
const writtenScarutil = fs.readFileSync(dataPath(scarutilLib.path), 'latin1').split(/\r?\n/);
const importLine = writtenScarutil.indexOf(moduleImport);
assert(importLine > 0 && writtenScarutil.lastIndexOf(moduleImport) === importLine, `${scarutilLib.path}: imports the module once`);
assert.equal(writtenScarutil[importLine - 1 - scarutilLib.importLines.indexOf(moduleImport)], scarutilLib.importAfter, `${scarutilLib.path}: imports the module after the stock garrison helper`);
assert.deepEqual(writtenScarutil.filter(line => !scarutilLib.importLines.includes(line)), stockScarutil.split(/\r?\n/), `${scarutilLib.path}: otherwise the stock file`);
const writtenModule = fs.readFileSync(dataPath(scarSpec.module), 'latin1');
const writtenStructures = [...writtenModule.matchAll(/BP_GetEntityBlueprint\("([^"]+)"\)/g)].map(m => m[1].replace(/\.lua$/, '.rgd'));
assert.deepEqual(writtenStructures.sort(), structureFiles.map(s => s.relative).sort(), `${scarSpec.module}: the structures that own the structure toggle`);
for (const stop of ['Scar_AddInit(Hedgefire_GarrisonRepair_Init)', 'pcall(Hedgefire_GarrisonRepair_Step)', 'Entity_StopAbility(structure, toggle, false)', 'Entity_BuildingReset(structure)', 'Entity_GetHealthPercentage(structure) >= 1']) {
  assert(writtenModule.includes(stop), `${scarSpec.module}: missing ${stop}`);
}

// --- Independent read-back --------------------------------------------------------
const sourceOrVanilla = relative => fs.existsSync(path.join(lib.source, relative)) ? lib.readSource(relative) : lib.readVanilla(relative);
const abilityBag = ref => lib.field(lib.parse(sourceOrVanilla(toRelative(ref))).gameData, 'ability_bag').value;
const upgradeBag = relative => lib.field(lib.parse(sourceOrVanilla(relative)).gameData, 'upgrade_bag').value;
const liveActions = table => tables(table).filter(entry => ![ABILITY_NO_ACTION, CRITICAL_NO_ACTION, UPGRADE_NO_ACTION].includes(entry.value.reference)).map(entry => entry.value);
const liveRequirements = table => tables(table).map(e => e.value).filter(n => n.reference !== REQUIRED_NONE);
const requirementsOf = bag => liveRequirements(lib.field(bag, 'requirements').value);
function describe(n) {
  if (n.reference === REQUIRED_BINARY) {
    const sides = ['requirement_table_1', 'requirement_table_2'].map(name => liveRequirements(get(n, name)).map(describe).join('&'));
    return `${get(n, 'operation')}:${get(n, 'reason')}(${sides.join('|')})`;
  }
  if (n.reference === REQUIRED_PLAYER_UPGRADE) return `required_player_upgrade:${get(n, 'reason')}:${get(n, 'upgrade_name')}=${get(n, 'is_present')}`;
  return `${short(n.reference)}:${get(n, 'reason')}:${get(n, 'garrisoned') ?? get(n, 'upgrade_name') ?? `${get(n, 'slot_item')}>=${get(n, 'min_owned')}`}`;
}
const liveModifiers = table => tables(table).map(entry => entry.value).filter(node => node.reference !== NO_MODIFIER);
const actionsIn = (bag, name) => liveActions(lib.field(lib.field(bag, 'action_list').value, name).value);
// An area target action, checked; returns its subactions.
function checkTarget(node, label, {entityTargets, unitType = '', radius, reaches}) {
  assert.equal(node.reference, TARGET, `${label}: area target`);
  for (const [name, value] of Object.entries({entity_targets: entityTargets, do_recalc_targets: true, die_with_creator: true, unit_type: unitType, entity_types_to_choose: ''})) assert.equal(get(node, name), value, `${label}: ${name}`);
  assert.equal(get(get(node, 'area_info'), 'area_type'), 'circle');
  assert.equal(get(get(node, 'area_info'), 'radius'), radius, `${label}: radius`);
  for (const [name, sample] of Object.entries(SAMPLES)) {
    if (reaches) assert.equal(accepts(get(node, 'target_info'), sample), reaches.has(name), `${label}: reaches ${name}`);
  }
  return liveActions(get(node, 'subactions'));
}
// The single area target action of an action list, checked; returns its subactions.
function checkSearch(bag, listName, label, options) {
  const found = actionsIn(bag, listName);
  assert.equal(found.length, 1, `${label}: one action in ${listName}`);
  return checkTarget(found[0], label, options);
}
function checkCrewFlags(bag, label) {
  for (const [name, value] of Object.entries({activation: 'always_on', enable_in_hold: true, squad_caster: 'all_entities', ui_group_position: 0})) assert.equal(get(bag, name), value, `${label}: ${name}`);
}
const markChecks = Object.entries(config.crew.mark).map(([unlock, relative]) => {
  const bag = abilityBag(toRef(relative));
  checkCrewFlags(bag, relative);
  assert.deepEqual(requirementsOf(bag).map(describe).sort(), [`required_in_state:usage:true`, `required_squad_upgrade:usage:${UNLOCK[unlock]}`].sort(), `${relative}: requirements`);
  assert.equal(actionsIn(bag, 'start_self_actions').length, 0, `${relative}: start_self_actions must be empty`);
  const dropping = actionsIn(bag, 'end_self_actions');
  assert.deepEqual(dropping.map(n => n.reference), [REQUIREMENT_ACTION], `${relative}: one end_self action`);
  assert.equal(liveRequirements(get(dropping[0], 'requirement_table')).length, 0, `${relative}: the order is always dropped`);
  const dropTable = get(dropping[0], 'action_table');
  assert.equal(liveActions(get(dropTable, 'ability_actions')).length + liveActions(get(dropTable, 'upgrade_actions')).length, 0);
  assert.deepEqual(liveActions(get(dropTable, 'critical_actions')).map(n => [n.reference, get(n, 'slot_item')]), [[SLOT_ITEM_REMOVE, orderRef]], `${relative}: leaving drops the repair order`);
  const entering = checkSearch(bag, 'start_target_actions', `${relative} entering`, {entityTargets: true, radius: spec.radius, reaches: STRUCTURES});
  assert.deepEqual(entering.map(n => [n.reference, get(n, 'upgrade')]), [[UPGRADE_ADD, crewMarker]], `${relative}: marks the structure`);
  const leaving = checkSearch(bag, 'end_target_actions', `${relative} leaving`, {entityTargets: true, radius: spec.radius, reaches: LEFT_STRUCTURES});
  assert.deepEqual(leaving.map(n => [n.reference, get(n, 'upgrade')]), [[UPGRADE_REMOVE, crewMarker]], `${relative}: unmarks the structure`);
  return {mark: relative, unlock};
});
// The repair of a crew repair ability, in hit points per second.
function repairRate(bag, label) {
  checkCrewFlags(bag, label);
  for (const name of ['start_self_actions', 'end_self_actions', 'end_target_actions']) assert.equal(actionsIn(bag, name).length, 0, `${label}: ${name} must be empty`);
  const subactions = checkSearch(bag, 'start_target_actions', `${label} repairing`, {entityTargets: true, radius: spec.radius, reaches: REPAIRED});
  assert.deepEqual(subactions.map(n => n.reference).sort(), [ANIMATOR_STATE, APPLY_MODIFIERS].sort(), `${label}: the modifier and the repair icon state, no heal_action`);
  const apply = subactions.find(n => n.reference === APPLY_MODIFIERS);
  const icon = subactions.find(n => n.reference === ANIMATOR_STATE);
  assert.deepEqual(['state_machine_name', 'do_action_state_name', 'undo_action_state_name'].map(name => get(icon, name)),
    [spec.repair_icon.state_machine, spec.repair_icon.on, spec.repair_icon.off], `${label}: repair icon state on, undone when the repair ends`);
  assert.equal(get(apply, 'permanent'), false, `${label}: the modifier goes when the ability ends`);
  const modifiers = liveModifiers(get(apply, 'modifiers'));
  assert.deepEqual(modifiers.map(n => [n.reference, get(n, 'application_type'), get(n, 'usage_type'), get(n, 'exclusive')]),
    [[REGENERATION, 'apply_to_entity', 'addition', true]], `${label}: one exclusive health regeneration`);
  return get(modifiers[0], 'value') * spec.regeneration_hp_per_second_per_value;
}
// The improvement gates, as describe() renders them: every improvement absent; or at least one present.
const gateDescriptions = {
  unimproved: improvementRefs.map(ref => `required_player_upgrade:usage:${ref}=false`),
  improved: [improvementRefs.map(ref => `required_player_upgrade:usage:${ref}=true`).reduceRight((right, left) => `or:usage(${left}|${right})`)],
};
const repairChecks = config.crew.variants.map(({vanilla, file, unlock, while: phase}) => {
  const bag = abilityBag(toRef(file));
  assert.deepEqual(requirementsOf(bag).map(describe).sort(), [`required_in_state:usage:true`, `required_squad_upgrade:usage:${UNLOCK[unlock]}`, `required_slot_item:usage:${orderRef}>=1`, ...(phase ? gateDescriptions[phase] : [])].sort(), `${file}: requirements`);
  const rate = repairRate(bag, file);
  const vanillaHeal = structureHeal(abilityBag(toRef(vanilla)), vanilla);
  assert(Math.abs(rate - vanillaHeal.amount) < 1e-4, `${file}: same repair rate as vanilla (${rate} vs ${vanillaHeal.amount})`);
  return {repair: file, vanilla, unlock, while: phase ?? 'always', repair_hp_per_second: rate, vanilla_heal_amount: vanillaHeal.amount, vanilla_bonus_health_amount: vanillaHeal.vanilla_bonus_health_amount};
});
// Whether a button with these requirements shows on a structure that carries these entity
// upgrades. Only the requirement kinds the toggles use are modelled; each must gate display.
function holds(node, entityUpgrades) {
  assert(/display/.test(get(node, 'reason')), `${short(node.reference)}: not a display gate`);
  switch (node.reference) {
    case REQUIRED_ENTITY_UPGRADE: return get(node, 'is_present') === entityUpgrades.has(get(node, 'upgrade_name'));
    case REQUIRED_BINARY: {
      const [left, right] = ['requirement_table_1', 'requirement_table_2'].map(name => liveRequirements(get(node, name)).every(n => holds(n, entityUpgrades)));
      assert(['and', 'or'].includes(get(node, 'operation')));
      return get(node, 'operation') === 'and' ? left && right : left || right;
    }
    default: throw new Error(`Unmodelled requirement ${node.reference}`);
  }
}
const shows = (bag, entityUpgrades) => requirementsOf(bag).every(node => holds(node, entityUpgrades));
// The toggles: structure abilities shown by the crew mark (the house toggle also by a conversion)
// that order the squads inside to repair.
const toggle = abilityBag(toggleRef);
const houseToggle = abilityBag(houseToggleRef);
const vanillaRepair = abilityBag(toRef(toggleSpec.template));
assert(!toggleSpec.reserved_positions.includes(toggleSpec.ui_group_position), 'The toggle must not take a building control position');
const inHoldPositions = inHoldSquadPositions();
assert(!inHoldPositions.has(toggleSpec.ui_group_position), `The toggle position is taken by in-hold squad abilities: ${inHoldPositions.get(toggleSpec.ui_group_position)}`);
// A toggle's button shows ui_info.icon_name while on and ui_alternate_icon while off (measured
// with probe_toggle_icon). Both icons must exist in the stock archive.
const iconKey = name => `${toggleSpec.icon_folder}\\${name}.rgt`.replaceAll('/', '\\').toLowerCase();
const archiveIcons = new Set(new SgaArchive(path.resolve(lib.places.game, toggleSpec.icon_archive)).listFiles()
  .map(entry => (typeof entry === 'string' ? entry : entry.path ?? entry.name).replaceAll('/', '\\').toLowerCase()));
const subsetsOf = items => items.reduce((all, item) => [...all, ...all.map(set => [...set, item])], [[]]);
const toggleChecks = [[toggleSpec.file, toggle, STRING.toggleHelp, false], [houseSpec.file, houseToggle, STRING.houseToggleHelp, true]].map(([file, bag, help, kicker]) => {
  for (const [name, value] of Object.entries({activation: 'toggle', enable_in_hold: true, squad_caster: 'one_entity', disable_combat: false, is_default_action: false, target: 'tp_any', range_ignore: true, validate_actions: false, has_speech_code: false, ui_group_position: toggleSpec.ui_group_position})) {
    assert.equal(get(bag, name), value, `${file}: ${name}`);
  }
  assert.equal(lib.fieldAt(bag, ['ui_info', 'screen_name']).value, lib.fieldAt(vanillaRepair, ['ui_info', 'screen_name']).value, `${file}: screen_name`);
  assert.equal(lib.fieldAt(bag, ['ui_info', 'help_text']).value, firstId + help, `${file}: help text`);
  for (const name of ['end_self_actions', 'end_target_actions']) assert.equal(actionsIn(bag, name).length, 0, `${file}: ${name} must be empty`);
  // The house toggle repeats the Repairing kicker above the house while it is on.
  const self = actionsIn(bag, 'start_self_actions');
  assert.deepEqual(self.map(n => n.reference), kicker ? [KICKER] : [], `${file}: start_self_actions`);
  // The message is an integer string ID; the colours, duration and interval are floats.
  if (kicker) assert.deepEqual(Object.keys(kickerFields()).map(name => get(self[0], name)), Object.entries(kickerFields()).map(([name, v]) => typeof v === 'number' && name !== 'message' ? Math.fround(v) : v), `${file}: kicker`);
  const orderActions = checkSearch(bag, 'start_target_actions', `${file} ordering`, {entityTargets: false, unitType: toggleSpec.squad_search.unit_type, radius: toggleSpec.squad_search.radius});
  assert.deepEqual(orderActions.map(n => [n.reference, get(n, 'slot_item')]), [[SLOT_ITEM_APPLY, orderRef]], `${file}: orders the squads inside`);
  assert.equal(short(get(actionsIn(bag, 'start_target_actions')[0], 'target_info').reference), 'allied', `${file}: orders allied squads only`);
  const icons = {on: lib.fieldAt(bag, ['ui_info', 'icon_name']).value, off: get(bag, 'ui_alternate_icon')};
  assert.deepEqual(icons, toggleSpec.icons, `${file}: icons (lit while on)`);
  for (const [state, name] of Object.entries(icons)) {
    assert(name, `${file}: ${state} icon is empty`);
    assert(archiveIcons.has(iconKey(name)), `${file}: ${state} icon ${name} is not in ${toggleSpec.icon_archive}`);
  }
  // Shown exactly when the structure carries the crew mark (and, for houses, a conversion, on the first page).
  for (const owned of subsetsOf([crewMarker, housePageRef, ...conversionRefs]).map(set => new Set(set))) {
    const expected = owned.has(crewMarker) && (bag === toggle || (!owned.has(housePageRef) && conversionRefs.some(ref => owned.has(ref))));
    assert.equal(shows(bag, owned), expected, `${file}: shown with [${[...owned].map(short).join(', ')}]`);
  }
  return {file, icons, help_text: firstId + help, ...(kicker ? {kicker: kickerFields()} : {})};
});
const icons = toggleChecks[0].icons;
assert.deepEqual(lib.canonical(lib.parse(lib.readSource(config.markers.crew)).gameData), lib.canonical(lib.parse(lib.readVanilla(config.markers.template)).gameData), `${config.markers.crew}: copy of ${config.markers.template}`);
const orderBag = lib.field(lib.parse(lib.readSource(config.order.file)).gameData, 'slot_item_bag').value;
for (const [name, value] of Object.entries(config.order.fields)) assert.equal(get(orderBag, name), value, `${config.order.file}: ${name}`);
const structureChecks = structureFiles.map(({relative, kind}) => {
  const builtData = lib.parse(lib.readSource(relative)).gameData;
  const built = strings(lib.fieldAt(builtData, ['ability_ext', 'abilities']).value).map(e => e.value);
  // What a commander node gives the structure (scripts/lib/company-commanders.js: the HQ's resource orders, the bunker's
  // Observation Bunker) is no change of this feature: build-blitzkrieg-vehicles.js --check verifies it.
  const vanillaData = lib.parse(lib.readVanilla(relative)).gameData;
  companyCommanders.regate(relative, vanillaData);
  const before = strings(lib.fieldAt(vanillaData, ['ability_ext', 'abilities']).value).map(e => e.value);
  assert.deepEqual(built.filter(ref => ref !== toggleRef).sort(), before.sort(), `${relative}: vanilla abilities kept`);
  assert.equal(built.filter(ref => ref === toggleRef).length, 1, `${relative}: one Repair toggle`);
  // Everything but the ability list stays vanilla, the health extension included; an HQ's upgrade
  // list also carries the Replacement Depot layer (scripts/lib/base-reinforcement.js), which
  // build-base-reinforcement.js --check verifies, and the US HQ's production list Blitzkrieg's vehicles
  // (scripts/lib/blitzkrieg-vehicles.js), which build-blitzkrieg-vehicles.js --check verifies.
  // The garrison occupants layer (scripts/lib/garrison-occupants.js), which build-garrison-occupants.js --check
  // verifies, goes too.
  const withoutAbilities = data => lib.canonical({entries: garrisonOccupants.strip(relative, blitzkriegVehicles.strip(baseReinforcement.strip(data))).entries.filter(e => e.name !== 'ability_ext')});
  assert.deepEqual(withoutAbilities(builtData), withoutAbilities(vanillaData), `${relative}: only the ability list changes`);
  assert.equal(get(lib.field(builtData, 'health_ext').value, 'can_repair'), true, `${relative}: repairable, so the modifier raises its health`);
  assert(relative.startsWith('ebps/races/'), `${relative}: player structures get the structure toggle`);
  return kind;
});
for (const kind of ['hq', 'bunker_or_nest']) assert(structureChecks.includes(kind), `No ${kind} gets a toggle`);
// Each house has the HQ health settings and differs from vanilla in nothing else: no ability
// (its conversion adds the toggle), no other field, the layers of other features aside.
const houseChecks = houseFiles.map(({relative, panels}) => {
  const builtData = lib.parse(lib.readSource(relative)).gameData;
  const vanillaData = lib.parse(lib.readVanilla(relative)).gameData;
  const expected = structuredClone(vanillaData);
  lib.setField(lib.field(expected, 'building_destruction_ext').value, 'use_panel_health_system', false);
  lib.setField(lib.field(expected, 'health_ext').value, 'can_repair', true);
  const hitpoints = get(get(vanillaData, 'health_ext'), 'hitpoints');
  lib.setField(lib.field(expected, 'health_ext').value, 'hitpoints', panels ? Math.fround(hitpoints * houseHealth.hitpoints_multiplier) : hitpoints);
  // Beside the garrison occupants layer, which build-garrison-occupants.js --check verifies.
  assert.deepEqual(lib.canonical(forwardHqs.stripHouse(garrisonOccupants.strip(relative, structuredClone(builtData)))), lib.canonical(expected), `${relative}: only the HQ health settings change`);
  assert.equal(get(get(builtData, 'building_destruction_ext'), 'use_panel_health_system'), false, `${relative}: no panel health system`);
  assert.equal(get(get(builtData, 'health_ext'), 'can_repair'), true, `${relative}: repairable`);
  assert(relative.startsWith('ebps/environment/') && upgradesOffered(builtData).some(ref => conversionRefs.includes(ref)), `${relative}: a convertible house`);
  return get(get(builtData, 'health_ext'), 'hitpoints');
});
assert.equal(houseChecks.length, structurePlan.houses.length, 'Every convertible house has the HQ health settings');
// Each conversion adds the house toggle and changes nothing else, but for the forward headquarters' part (scripts/lib/forward-hqs.js).
const conversionChecks = houseSpec.conversions.map(relative => {
  const built = upgradeBag(relative);
  const vanillaBag = lib.field(lib.parse(lib.readVanilla(relative)).gameData, 'upgrade_bag').value;
  forwardHqs.applyConversion(relative, vanillaBag);
  const builtActions = liveActions(lib.field(built, 'actions').value);
  const vanillaActions = liveActions(lib.field(vanillaBag, 'actions').value);
  const added = builtActions.filter(node => node.reference === REPLACE);
  assert.deepEqual(added.map(node => ['ability_to_remove', 'ability_to_add', 'apply_to_entities_in_squad', 'requires_removal'].map(name => get(node, name))),
    [['', houseToggleRef, false, false]], `${relative}: adds the house toggle`);
  assert.deepEqual(builtActions.filter(node => node !== added[0]).map(lib.canonical), vanillaActions.map(lib.canonical), `${relative}: vanilla actions kept`);
  const withoutActions = bag => lib.canonical({entries: bag.entries.filter(e => e.name !== 'actions')});
  assert.deepEqual(withoutActions(built), withoutActions(vanillaBag), `${relative}: only the actions change`);
  return {conversion: relative, adds: houseSpec.file};
});
assert.equal(swapsIn(lib.field(upgradeBag(kitSpec.file), 'actions').value).length, 0, 'The kit changes no ability');
// The Expert Engineer's actions stay vanilla: its repair swap is what this feature relies on. Squad
// weapons gives the upgrade requirements only (the British one package of three,
// build-squad-weapons.js).
if (fs.existsSync(path.join(lib.source, config.expert_engineer.file))) {
  const actionsOf = data => lib.canonical(lib.field(lib.field(data, 'upgrade_bag').value, 'actions').value);
  assert.deepEqual(actionsOf(lib.parse(lib.readSource(config.expert_engineer.file)).gameData),
    actionsOf(lib.parse(lib.readVanilla(config.expert_engineer.file)).gameData), 'Expert Engineer actions stay vanilla');
}
// The repair improvements stay vanilla: the gated crews follow them without a swap.
for (const relative of config.improvements.upgrades) assert(!fs.existsSync(path.join(lib.source, relative)), `${relative}: the improvement must stay vanilla`);
const reachedSquads = squadFiles.filter(({relative, unlock}) => unlock === 'kit' && reachedByImprovement(toRef(relative))).map(s => s.relative);
assert(reachedSquads.length > 0, 'No squad that a repair improvement reaches');

// --- Simulation ------------------------------------------------------------------------
// Squad panel: outside exactly one repair button, always a vanilla one; inside none (vanilla
// Repair has no enable_in_hold and crew abilities have no button). Inside and unlocked, exactly
// one mark runs, so a structure shows its toggle and a house shows its toggle only when converted;
// locked, none runs and the toggles stay hidden. Switched on, the squads inside hold the order,
// and exactly one repair runs, at the rate of the vanilla Repair the squad shows outside in the
// same state; off, none. Display requirements are modelled for player upgrades (Pioneer veteran
// repair) and squad upgrades; a swap with requires_removal adds only when the removal happened,
// and never removes an always_on ability the squad owns (measured). A repair improvement bought
// swaps the vanilla repair and opens the improved crew's gate.
const repairRefs = new Set([...config.crew.variants.map(v => toRef(v.vanilla)), 'abilities\\repair_ability_pioneer_vet_3.lua']);
const crewAbilities = new Set([...markRefs, ...crewRefs]);
function buttonShown(ref, state) {
  const bag = abilityBag(ref);
  if (get(bag, 'ui_group_position') === 0) return false;
  if (state.inside && get(bag, 'enable_in_hold') !== true) return false;
  for (const node of requirementsOf(bag)) {
    if (!/display/.test(get(node, 'reason'))) continue;
    const kind = short(node.reference);
    if (kind === 'required_player_upgrade') { if (get(node, 'is_present') !== state.playerUpgrades.has(get(node, 'upgrade_name'))) return false; continue; }
    if (kind === 'required_squad_upgrade') { if (get(node, 'is_present') !== state.squadUpgrades.has(get(node, 'upgrade_name'))) return false; continue; }
    throw new Error(`Unmodelled display requirement ${kind}: ${ref}`);
  }
  return true;
}
function crewHolds(node, state) {
  const kind = short(node.reference);
  if (kind === 'required_in_state') { assert.equal(get(node, 'garrisoned'), true); return state.inside; }
  if (kind === 'required_squad_upgrade') return get(node, 'is_present') === state.squadUpgrades.has(get(node, 'upgrade_name'));
  if (kind === 'required_slot_item') return state.ordered;
  if (kind === 'required_player_upgrade') return get(node, 'is_present') === state.playerUpgrades.has(get(node, 'upgrade_name'));
  if (kind === 'required_binary_expr') {
    const [left, right] = ['requirement_table_1', 'requirement_table_2'].map(name => liveRequirements(get(node, name)).every(n => crewHolds(n, state)));
    assert(['and', 'or'].includes(get(node, 'operation')));
    return get(node, 'operation') === 'and' ? left && right : left || right;
  }
  throw new Error(`Unmodelled crew requirement ${kind}`);
}
const crewRuns = (ref, state) => requirementsOf(abilityBag(ref)).every(node => crewHolds(node, state));
// Measured (probe_pe_improvement, probe_pe_ownership): an upgrade's swap does not remove an
// always_on ability that the squad already owns, so a swap that requires the removal adds nothing.
const alwaysOn = ref => get(abilityBag(ref), 'activation') === 'always_on';
function applySwaps(owned, swaps) {
  for (const {remove, add, strict} of swaps) {
    const removed = remove !== '' && !(owned.has(remove) && alwaysOn(remove)) && owned.delete(remove);
    if (add !== '' && (!strict || removed)) owned.add(add);
  }
}
const eventSwaps = (relative, squadRef) => swapsForSquad(upgradeBag(relative), squadRef);
const permutations = items => items.length <= 1 ? [items] : items.flatMap((item, i) => permutations([...items.slice(0, i), ...items.slice(i + 1)]).map(rest => [item, ...rest]));
const simulation = [];
for (const {relative, unlock} of squadFiles) {
  const squadRef = toRef(relative);
  const unlockRef = UNLOCK[unlock];
  const built = squadAbilities(garrisonOccupants.stripSquad(squadWeapons.strip(lib.parse(lib.readSource(relative)).gameData)));
  // The orders a commander node gives the squad (scripts/lib/company-commanders.js: the Panzergrenadiers' Mark Target) are no change of
  // this feature: build-blitzkrieg-vehicles.js --check verifies them.
  const vanillaData = lib.parse(lib.readVanilla(relative)).gameData;
  companyCommanders.regate(relative, vanillaData);
  const vanillaOwned = squadAbilities(vanillaData);
  assert.deepEqual(built.filter(ref => !vanillaOwned.includes(ref)).sort(), squadPlan(relative, unlock).sort(), `${relative}: added abilities`);
  assert(vanillaOwned.every(ref => built.includes(ref)), `${relative}: a vanilla ability was removed`);
  const initial = built.filter(ref => repairRefs.has(ref) || crewAbilities.has(ref));
  // Player upgrades that gate a vanilla repair's button (Pioneer veteran repair); the improvements
  // are events below, as purchases.
  const gates = [...new Set(initial.filter(ref => repairRefs.has(ref)).flatMap(ref => requirementsOf(abilityBag(ref))
    .filter(n => short(n.reference) === 'required_player_upgrade' && /display/.test(get(n, 'reason'))).map(n => get(n, 'upgrade_name'))))];
  const events = [unlock === 'kit' ? kitSpec.file : config.expert_engineer.file, ...config.improvements.upgrades.filter(file => eventSwaps(file, squadRef).length)];
  let states = 0;
  for (const playerUpgrades of subsetsOf(gates).map(s => new Set(s))) {
    if (initial.filter(ref => repairRefs.has(ref) && buttonShown(ref, {inside: false, playerUpgrades, squadUpgrades: new Set()})).length !== 1) continue; // not a vanilla state
    for (const order of permutations(events)) {
      for (let done = 0; done <= order.length; done++) {
        const owned = new Set(initial);
        const squadUpgrades = new Set();
        const players = new Set(playerUpgrades);
        for (const event of order.slice(0, done)) {
          applySwaps(owned, eventSwaps(event, squadRef));
          if (toRef(event) === unlockRef) squadUpgrades.add(unlockRef);
          if (improvementRefs.includes(toRef(event))) players.add(toRef(event));
        }
        const unlocked = squadUpgrades.has(unlockRef);
        const label = `${relative} after [${order.slice(0, done).join(' > ')}] with [${[...playerUpgrades].join(', ')}]`;
        const outsideRepairs = [...owned].filter(ref => (repairRefs.has(ref) || crewAbilities.has(ref)) && buttonShown(ref, {inside: false, playerUpgrades: players, squadUpgrades}));
        assert.equal(outsideRepairs.length, 1, `${label}: ${outsideRepairs.length} repair buttons outside`);
        assert(repairRefs.has(outsideRepairs[0]), `${label}: the outside repair button is not vanilla`);
        for (const ordered of [false, true]) {
          const inside = {inside: true, playerUpgrades: players, squadUpgrades, ordered};
          assert.equal([...owned].filter(ref => (repairRefs.has(ref) || crewAbilities.has(ref)) && buttonShown(ref, inside)).length, 0, `${label}: a repair button on the squad inside`);
          assert.equal([...owned].filter(ref => crewAbilities.has(ref) && crewRuns(ref, {inside: false, squadUpgrades, ordered, playerUpgrades: players})).length, 0, `${label}: a crew ability runs outside`);
          const marks = [...owned].filter(ref => markRefs.has(ref) && crewRuns(ref, inside));
          assert.equal(marks.length, unlocked ? 1 : 0, `${label}: ${marks.length} marks run inside`);
          const marked = marks.length ? [crewMarker] : [];
          assert.equal(shows(toggle, new Set(marked)), unlocked, `${label}: structure toggle ${unlocked ? 'hidden' : 'shown'}`);
          for (const conversion of conversionRefs) assert.equal(shows(houseToggle, new Set([...marked, conversion])), unlocked, `${label}: converted house toggle ${unlocked ? 'hidden' : 'shown'}`);
          assert.equal(shows(houseToggle, new Set(marked)), false, `${label}: unconverted house shows the toggle`);
          const repairs = [...owned].filter(ref => crewRefs.has(ref) && crewRuns(ref, inside));
          assert.equal(repairs.length, unlocked && ordered ? 1 : 0, `${label}: ${repairs.length} repairs run inside ${ordered ? 'with' : 'without'} the order`);
          if (repairs.length) assert(Math.abs(repairRate(abilityBag(repairs[0]), repairs[0]) - structureHeal(abilityBag(outsideRepairs[0]), outsideRepairs[0]).amount) < 1e-4, `${label}: inside rate differs from outside`);
          states += 1;
        }
      }
    }
  }
  assert(states > 0, `No state simulated: ${relative}`);
  simulation.push({squad: relative, unlock: unlockRef, events: events.length, states_checked: states});
}

const count = list => list.reduce((all, item) => ({...all, [item]: (all[item] ?? 0) + 1}), {});
const report = {
  ok: true, revision: config.revision, base: 'Original Tales of Valor 2.602', mechanism: 'Attribute data, and one SCAR rule where data cannot express the behaviour',
  design: 'A structure or converted house with an unlocked engineer squad inside shows a Repair toggle on its own panel; while it is on, the engineers inside repair it, and at full health the toggle switches itself off. Outside, Repair is vanilla.',
  behaviour: spec.behaviour,
  precedents: spec.precedents,
  marks: markChecks,
  repairs: repairChecks,
  toggle: {file: toggleSpec.file, house_toggle: houseSpec.file, ui_group_position: toggleSpec.ui_group_position, icons, shown_by: config.markers.crew,
    house_toggle_also_needs_one_of: allConversions, house_kicker: houseSpec.kicker, order: config.order.file,
    in_hold_squad_positions: Object.fromEntries([...inHoldPositions].sort((a, b) => a[0] - b[0]))},
  structures: {count: structureFiles.length, by_kind: count(structureChecks), scope: spec.scope_note,
    conversions: conversionChecks, skipped: structurePlan.skipped},
  houses: {count: houseFiles.length, settings: {use_panel_health_system: houseHealth.use_panel_health_system, can_repair: houseHealth.can_repair,
    hitpoints_multiplier: houseHealth.hitpoints_multiplier}, hitpoints: count(houseChecks.map(String)), note: houseHealth.note,
    hitpoints_note: houseHealth.hitpoints_note, writer_note: houseHealth.writer_note},
  scar: {module: scarSpec.module, scarutil: scarutilLib.path, import: moduleImport, after: scarutilLib.importAfter, interval: scarSpec.interval,
    rule: scarSpec.note},
  upgrade: {file: kitSpec.file, munition: kitSpec.munition, seconds: kitSpec.seconds, ui_group_position: kitSpec.ui_group_position},
  improvements: {upgrades: config.improvements.upgrades, gated_crews: gatedCrew, squads_reached: reachedSquads, note: config.improvements.note},
  squads: squadFiles.map(({relative, unlock, added, kitSlot}) => ({file: relative, unlock, abilities_added: added, kit_slot: kitSlot})),
  simulation,
  retired_files: config.retired_files,
  files: files.map(({relative, candidate}) => ({file: relative, sha256: lib.sha(candidate)})),
  data_files: dataFiles.map(({relative, text}) => ({file: relative, sha256: lib.sha(Buffer.from(text, 'latin1'))})),
  strings: localization.featureEntries('garrison-repair'),
  runtime_test: 'python scripts/run-runtime-test.py garrison_repair (tests/runtime/cases/garrison_repair.scar)',
  unverified_engine_assumptions: [
    'replace_ability_action with requires_removal adds only when the removal happened (vanilla Panzer Elite advanced repair); the runtime test covers US Engineers only',
    'The unnamed target-expression flag 0x62E649F3 does not change how an expression evaluates',
  ],
  game_started: false,
};
fs.writeFileSync(reportPath, JSON.stringify(report, null, 2) + '\n');
console.log(JSON.stringify({ok: true, mode: write ? 'source written' : 'source verified', files: files.length, data_files: dataFiles.length,
  marks: markFiles.length, repairs: repairFiles.length, structures: count(structureChecks), conversions: conversionFiles.length,
  houses: houseFiles.length, squads: squadFiles.length,
  simulated_states: simulation.reduce((n, s) => n + s.states_checked, 0), game_started: false}, null, 2));
