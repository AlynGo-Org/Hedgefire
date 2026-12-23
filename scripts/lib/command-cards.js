'use strict';
// The infantry's command cards (docs/blitzkrieg-remaining.md, group 2; settings: config/command-cards.json): in which cell of its
// squad's card an order or a package stands, and on which of the two pages Blitzkrieg gives such a card (its "Special Abilities"
// button marks the squad with upgrade/ability_lock_out_submenue; an order is shown while the mark is there, or while it is not).
//
// setCard(bag, card): an ability or upgrade bag at `cell`, on `page` 1 or 2 (0: both), shown only with one of `shown_with` (upgrades of
//   the squad or the player; the page button of a squad whose second page may be empty), not with `hidden_with`; `held`: with a weapon in hand instead
//   of the package Blitzkrieg asks for.
// edit(relative, data): what the settings change in a file that keeps its name (`cells`), true when they name it. Applied twice it
//   changes nothing more.
// applyUnit(relative, data): of a squad or a soldier, the orders `removed` go and those of `variants` give place to their variant, a
//   copy at a cell of its own (`as` tells two of one order and cell apart); true when the settings name the unit.
// variantFiles(sourceOf): the variants, [{relative, from, data}], each from what sourceOf(order) returns.
// variants(): which order each variant stands for.
// files(): the stock files `cells` and the units' settings change (a copied unit is scripts/build-blitzkrieg-vehicles.js's).
const assert = require('node:assert/strict');
const path = require('node:path');
const fs = require('node:fs');
const lib = require('./rgd-edit');

const config = lib.readConfig('command-cards.json');
const MARK = 'upgrade\\ability_lock_out_submenue.lua';
// Where the card shows a squad's build menus, the first to the third (scripts/build-command-card.py), on both pages; and how many it shows of a
// squad of these men, each with its menus' count: those every one of them has. A machine gun team's gun and the Commando Captain build
// nothing, and their squads have no menu (ui_build_menus, 2026-12-23).
const MENU_CELLS = [6, 7, 10];
const menusOf = men => {
  const counts = men.map(man => (get(get(man, 'engineer_ext'), 'construction_menus')?.entries ?? []).filter(entry => get(entry.value, 'construction_type')).length);
  return counts.length ? Math.min(...counts) : 0;
};
const NONE = 'requirements\\required_none.lua';
const get = (table, name) => table?.entries?.find(entry => entry.name === name)?.value;
const toRef = relative => relative.replace(/\.rgd$/, '.lua').replaceAll('/', '\\');
const toRelative = ref => ref.replaceAll('\\', '/').replace(/\.lua$/, '.rgd').toLowerCase();
const bagOf = data => get(data, 'ability_bag') ?? get(data, 'upgrade_bag');

function squadUpgrade(upgrade, present) {
  const node = lib.instance('requirements\\required_squad_upgrade.lua');
  lib.setField(node, 'upgrade_name', upgrade);
  lib.setField(node, 'is_present', present);
  lib.setField(node, 'reason', 'usage_and_display');
  return node;
}
function shownWith(condition) {
  if (condition.squad) return squadUpgrade(toRef(condition.squad), true);
  const node = lib.instance('requirements\\required_player_upgrade.lua');
  lib.setField(node, 'upgrade_name', toRef(condition.player));
  lib.setField(node, 'reason', 'usage_and_display');
  return node;
}
// One of the conditions holds: Blitzkrieg's own form, a binary expression of two tables, nested for more than two.
function anyOf(nodes) {
  if (nodes.length === 1) return nodes[0];
  const either = lib.instance('requirements\\required_binary_expr.lua');
  lib.setField(either, 'operation', 'or');
  lib.setField(either, 'reason', 'usage_and_display');
  lib.replaceNode(lib.field(either, 'requirement_table_1').value, 'required_1', nodes[0]);
  lib.replaceNode(lib.field(either, 'requirement_table_2').value, 'required_1', anyOf(nodes.slice(1)));
  return either;
}
const slotsOf = bag => lib.field(bag, 'requirements').value.entries.filter(entry => /^required_\d+$/.test(entry.name)).sort((a, b) => (a.name < b.name ? -1 : 1));
const namesMark = node => node?.reference === 'requirements\\required_squad_upgrade.lua' && get(node, 'upgrade_name') === MARK;

function setCard(bag, card, name) {
  if (card.cell !== undefined) lib.setField(bag, 'ui_group_position', card.cell);
  const put = (node, held) => {
    const slot = held ?? slotsOf(bag).find(entry => entry.value.reference === NONE);
    assert(slot, `${name}: no free requirement slot for its card`);
    slot.value = node;
  };
  if (card.page !== undefined) {
    const held = slotsOf(bag).find(entry => namesMark(entry.value));
    if (card.page === 0) { if (held) held.value = lib.instance(NONE); }
    else put(squadUpgrade(MARK, card.page === 2), held);
  }
  if (card.held) {
    // Blitzkrieg asks for the package a squad bought; Hedgefire's packages are sold again and again and leave no mark on the squad: the weapon.
    const held = slotsOf(bag).find(entry => entry.value.reference === 'requirements\\required_squad_upgrade.lua' && get(entry.value, 'upgrade_name') === toRef(card.held.package)
      || get(entry.value, 'slot_item') === toRef(card.held.item));
    assert(held, `${name}: asks for no ${card.held.package}`);
    const node = lib.instance('requirements\\required_slot_item.lua');
    lib.setField(node, 'slot_item', toRef(card.held.item));
    lib.setField(node, 'min_owned', 1);
    lib.setField(node, 'display_requirement', true);
    lib.setField(node, 'reason', 'usage_and_display');
    held.value = node;
  }
  if (card.hidden_with) {
    const held = slotsOf(bag).find(entry => entry.value.reference === 'requirements\\required_squad_upgrade.lua' && get(entry.value, 'upgrade_name') === toRef(card.hidden_with));
    put(squadUpgrade(toRef(card.hidden_with), false), held);
  }
  if (card.shown_with) {
    const node = anyOf(card.shown_with.map(shownWith));
    const text = JSON.stringify(lib.canonical(node));
    const slots = slotsOf(bag);
    // The order's own condition of that kind (Blitzkrieg's page button names the doctrines whose page it opens) gives place to it.
    if (!slots.some(entry => JSON.stringify(lib.canonical(entry.value)) === text)) put(node, card.replaces ? slots.find(entry => entry.value.reference === card.replaces.replaceAll('/', '\\')) : undefined);
  }
}

function edit(relative, data) {
  const card = config.cells[relative];
  if (!card) return false;
  setCard(bagOf(data), card, relative);
  return true;
}

const variantName = (order, card) => path.posix.join(path.posix.dirname(order),
  `hedgefire_card_${path.posix.basename(order, '.rgd').replace(/^hedgefire_bk_/, '')}_${card.cell}${card.page ? `_p${card.page}` : ''}${card.as ? `_${card.as}` : ''}.rgd`);
const units = new Set([...Object.keys(config.removed), ...Object.keys(config.variants)]);
const TABLES = [['squad_ability_ext', 'abilities'], ['ability_ext', 'abilities'], ['squad_upgrade_ext', 'upgrades']];
function applyUnit(relative, data) {
  if (!units.has(relative)) return false;
  const lists = TABLES.map(route => route.reduce(get, data)).filter(Boolean);
  for (const order of config.removed[relative] ?? []) for (const list of lists) for (const entry of list.entries) {
    if (typeof entry.value === 'string' && entry.name !== '$REF' && toRelative(entry.value) === order) entry.value = '';
  }
  for (const [order, card] of Object.entries(config.variants[relative] ?? {})) {
    const variant = toRef(variantName(order, card));
    const held = lists.flatMap(list => list.entries).filter(entry => typeof entry.value === 'string' && entry.name !== '$REF');
    const slots = held.filter(entry => toRelative(entry.value) === order);
    assert(slots.length || held.some(entry => entry.value === variant), `${relative}: config command-cards.json variants: it has no ${order}`);
    for (const slot of slots) slot.value = variant;
  }
  return true;
}

function variantFiles(sourceOf) {
  const made = new Map();
  for (const orders of Object.values(config.variants)) for (const [order, card] of Object.entries(orders)) {
    const relative = variantName(order, card);
    const {source, original, data} = sourceOf(order);
    setCard(bagOf(data), card, relative);
    const text = JSON.stringify(lib.canonical(data));
    assert(!made.has(relative) || made.get(relative).text === text, `${relative}: two variants of one name`);
    made.set(relative, {relative, from: source, original, data, text});
  }
  return [...made.values()];
}

// Whether an order shows on the second page alone.
const onSecondPage = bag => slotsOf(bag).some(entry => namesMark(entry.value) && get(entry.value, 'is_present') === true && /display/.test(get(entry.value, 'reason') ?? ''));

// Whether a unit's list holds its variant of an order already (an addition applied twice must not bring the order back beside it).
const holdsVariant = (relative, order, table) => { const card = config.variants[relative]?.[order]; return Boolean(card) && table.entries.some(entry => entry.value === toRef(variantName(order, card))); };
// Variant file -> the order it stands for.
const variants = () => new Map(Object.values(config.variants).flatMap(orders => Object.entries(orders).map(([order, card]) => [variantName(order, card), order])));

module.exports = {config, MENU_CELLS, menusOf, holdsVariant, variants, onSecondPage, MARK, setCard, edit, applyUnit, variantFiles, variantName, namesMark, get, bagOf,
  files: () => [...new Set([...Object.keys(config.cells), ...units])].filter(relative => fs.existsSync(path.join(lib.vanilla, relative))).sort()};
