'use strict';
// Check the panel of every building an army of a skirmish can have (docs/blitzkrieg-architecture.md, the taskbar), read from the workspace over the stock data
// (scripts/lib/ai-content.js): two buttons of one cell that can show at once are refused, for only one of them is seen (the forward Airborne HQ's
// armoured jeep and 57 mm, 2026-12-24), and an order in a cell below 5, where the taskbar's screen has no button for one. Whether two can: their conditions on being shown are tried together with every state of what they ask for (a page,
// a thing that stands), with each company chosen in turn (before that Blitzkrieg shows one of the units two companies have in its place); a research that
// is bought has no button any more (two researches of one cell are the steps of one, each in the place of the last), one page is open at a time, and an upgrade the building can never hold counts as absent.
// The converted houses, whose squads fill the cells 1, 2, 3, 4, 6, 7, 9 and on in order: whatever the company and its nodes, at most five on the first page and six
// on the second (config/forward-hqs.json), for a squad inside shows its orders in cells 9 to 11 and garrison repair's button stands in 7 of the first.
//   node scripts/check-building-panels.js
const fs = require('node:fs');
const path = require('node:path');
const lib = require('./lib/rgd-edit');
const {RACES, read, at, inventory} = require('./lib/ai-content');
const companies = Object.fromEntries(Object.entries(require('./lib/company-commanders').config.armies).map(([army, spec]) => [army, spec.companies.map(company => `player_upgrade upgrade/${company}.rgd`)]));

// Never held in a skirmish: another army's company, Blitzkrieg's joke squad's upgrade, which nothing gives.
const never = race => name => name === 'player_upgrade upgrade/donkey_upgrade.rgd' || Object.entries(companies).some(([army, list]) => army !== race && list.includes(name));
// The British trucks' own marks and two stock researches, which stand at the cells of stock squads in the stock game too and are never seen.
const SILENT = /commonwealth_building_(economy|speed)_upgrade|commonwealth_building_enable_/;
const get = (table, name) => table?.entries?.find(entry => entry.name === name)?.value;
const toRelative = ref => ref.replaceAll('\\', '/').replace(/\.lua$/i, '.rgd').toLowerCase();
const refs = table => (table?.entries ?? []).filter(entry => entry.name !== '$REF' && typeof entry.value === 'string' && entry.value).map(entry => toRelative(entry.value));
const conditions = table => (table?.entries ?? []).map(entry => entry.value).filter(value => value?.entries && !/required_none/.test(value.reference));

// A condition as a function of a state, and the atoms it asks about; conditions that do not hide the button are none.
const NEVER = 'never', shows = value => /display/.test(get(value, 'reason') ?? '');
function formula(value, atoms, holdable) {
  const kind = value.reference.replace(/^requirements\\|\.lua$/g, '');
  const both = table => conditions(table).map(inner => formula(inner, atoms, holdable));
  if (kind === 'required_unary_expr') {
    const inner = both(get(value, 'requirement_table'));
    return state => !inner.every(one => one(state));
  }
  if (kind === 'required_binary_expr') {
    const [one, other] = [both(get(value, 'requirement_table_1')), both(get(value, 'requirement_table_2'))];
    const either = get(value, 'operation') === 'or';
    return state => (either ? one.every(f => f(state)) || other.every(f => f(state)) : one.every(f => f(state)) && other.every(f => f(state)));
  }
  const upgrade = get(value, 'upgrade_name');
  const name = upgrade ? toRelative(upgrade) : String(get(value, 'entity_blueprint_name') || get(value, 'squad_name') || get(value, 'slot_item') || get(value, 'unit_type') || JSON.stringify(value.entries.map(entry => entry.value)));
  const atom = `${kind.replace('required_', '')} ${name}`;
  const present = get(value, 'is_present') !== false && get(value, 'max_owned') !== 0 && get(value, 'max_completed') !== 0;
  if (kind === 'required_entity_upgrade' && !holdable.has(name)) return () => !present;
  atoms.add(atom);
  return state => { const held = state.has(atom); return held === null || held === present; };
}

const PAGE = /ability_lock_out_submenue\.rgd$|hedgefire_weapons_page_/, OPEN = 'entity_upgrade upgrade/hedgefire_weapons_open.rgd';
const FIRST_ORDER_CELL = 5, low = [];
function panel(building) {
  const data = read(building);
  const orders = refs(at(data, 'ability_ext.abilities')), research = [...refs(at(data, 'upgrade_ext.standard_upgrades')), ...refs(at(data, 'upgrade_ext.addon_upgrades'))];
  const holdable = new Set([...research, ...refs(at(data, 'upgrade_apply_ext.upgrade_table'))]);
  // A page a button of the building opens, as an upgrade its ability adds.
  for (const order of orders) (function walk(table) {
    for (const entry of table?.entries ?? []) {
      if (entry.value?.entries) walk(entry.value);
      else if (typeof entry.value === 'string' && /^upgrade\\/.test(entry.value)) holdable.add(toRelative(entry.value));
    }
  })(at(read(order), 'ability_bag.action_list'));
  const buttons = [];
  const add = (name, cell, table) => {
    if (!(cell > 0)) return;
    const atoms = new Set();
    const asked = conditions(table).filter(shows).map(value => formula(value, atoms, holdable));
    if (name.startsWith('upgrade/')) {
      const bought = `${at(read(name), 'upgrade_bag.owner_type') === 'player' ? 'player' : 'entity'}_upgrade ${name}`;
      atoms.add(bought);
      asked.push(state => !state.has(bought));
    }
    buttons.push({name, cell, atoms, shown: state => asked.every(one => one(state))});
  };
  for (const squad of refs(at(data, 'spawner_ext.squad_table'))) add(squad, at(read(squad), 'squad_ui_ext.ui_group_position'), at(read(squad), 'squad_requirement_ext.requirement_table'));
  for (const order of orders) {
    if (at(read(order), 'ability_bag.activation') === 'always_on') continue;
    const cell = at(read(order), 'ability_bag.ui_group_position');
    if (cell > 0 && cell < FIRST_ORDER_CELL) low.push(`${building}: ${order} stands in cell ${cell}, where no order shows`);
    add(order, cell, at(read(order), 'ability_bag.requirements'));
  }
  // One without an icon has no button (the British trucks' marks).
  for (const upgrade of research) if (at(read(upgrade), 'upgrade_bag.ui_info.icon_name') && !SILENT.test(upgrade)) add(upgrade, at(read(upgrade), 'upgrade_bag.ui_group_position'), at(read(upgrade), 'upgrade_bag.requirements'));
  return buttons;
}
function together(one, other, race) {
  const atoms = [...new Set([...one.atoms, ...other.atoms])].filter(atom => !companies[race].includes(atom));
  if (atoms.length > 16) return [`${atoms.length} conditions`];
  for (const company of companies[race]) for (let bits = 0; bits < 2 ** atoms.length; bits++) {
    const state = new Set([company, ...atoms.filter((atom, i) => bits & (1 << i))]);
    if ([...state].some(never(race))) continue;
    const pages = [...state].filter(atom => atom.startsWith('entity_upgrade ') && PAGE.test(atom));
    if (pages.length > 1 || (atoms.includes(OPEN) && state.has(OPEN) !== pages.some(atom => /hedgefire_weapons_page_/.test(atom)))) continue;
    if (one.shown(state) && other.shown(state)) return state;
  }
  return false;
}

// Two squads of a stock building that the stock game has at one cell (the Staghound, a reward in the Command Tank's place) are its own affair.
const stockCell = squad => {
  const file = path.join(lib.vanilla, squad);
  return fs.existsSync(file) ? at(lib.parse(fs.readFileSync(file)).gameData, 'squad_ui_ext.ui_group_position') : null;
};
const stockPair = (one, other) => [one, other].every(name => name.startsWith('sbps/')) && stockCell(one) !== null && stockCell(one) === stockCell(other);

const failures = [], seen = new Set();
let count = 0;
for (const race of Object.keys(RACES)) {
  const found = inventory(race);
  for (const building of found.makers.filter(relative => relative.startsWith('ebps/races/'))) {
    if (seen.has(building)) continue;
    seen.add(building);
    count++;
    const buttons = panel(building);
    buttons.forEach((one, i) => buttons.slice(i + 1).forEach(other => {
      if (one.cell !== other.cell || one.name === other.name || [one, other].every(button => button.name.startsWith('upgrade/')) || stockPair(one.name, other.name)) return;
      const state = together(one, other, race);
      if (state !== false) failures.push(`${building}: ${one.name} and ${other.name} share cell ${one.cell}${state?.size ? ` (${[...state].join(', ')})` : ''}`);
    }));
  }
}
// The houses: the most squads a page can show, with a company or none and any other condition met.
const HOUSES = require('./lib/forward-hqs').config, ROOM = {1: 5, 2: 6, airborne: 3}, AIRBORNE = 'player_upgrade upgrade/allied_airborne.rgd';
const anything = known => ({has: atom => (known.has(atom) ? known.get(atom) : /[\/_]sp_|^unit_type (barracks|hq)$/.test(atom) ? false : null)});
for (const [race, blueprint] of Object.entries(RACES)) {
  const lists = HOUSES.houses[`racebps/${blueprint}.rgd`];
  for (const [style, squads] of Object.entries(lists ?? {})) for (const company of [null, ...companies[race]]) for (const [page, held] of [...(company === AIRBORNE ? [['airborne', [HOUSES.conversions.airborne]]] : []), ['1', [HOUSES.conversions.house]], ['2', [HOUSES.conversions.house, HOUSES.page_mark]]]) {
    const holdable = new Set([HOUSES.conversions.house, HOUSES.conversions.airborne, HOUSES.conversions.medical, HOUSES.page_mark]);
    const known = new Map([...[...holdable].map(name => [`entity_upgrade ${name}`, held.includes(name)]), ...companies[race].map(name => [name, name === company])]);
    const shown = squads.filter(squad => conditions(at(read(squad), 'squad_requirement_ext.requirement_table')).filter(shows).map(value => formula(value, new Set(), holdable)).every(one => one(anything(known))));
    if (shown.length > ROOM[page]) failures.push(`${race} ${style}, ${company ?? 'no company'}, page ${page} of a converted house: ${shown.length} squads, room for ${ROOM[page]} (${shown.map(squad => path.basename(squad, '.rgd')).join(', ')})`);
  }
}
failures.push(...low);
console.log(JSON.stringify({ok: !failures.length, buildings: count, failures}, null, 1));
if (failures.length) process.exitCode = 1;
