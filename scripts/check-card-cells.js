'use strict';
// Check the command card of every squad an army of a skirmish can have (docs/blitzkrieg-remaining.md, group 2; the cells:
// config/command-cards.json), read from the workspace over the stock data (scripts/lib/ai-content.js). Refused:
// - an order in a cell below 5: the taskbar's screen has no button for it there (docs/blitzkrieg-architecture.md);
// - an order over a build menu of the card's first page. The layout (scripts/build-command-card.py) puts a squad's menus in cells 6, 7
//   and 10 on both pages, and an order lies over a menu: Hold Position over the Combat Engineers' (2026-12-22), the Drop buttons over the
//   second menu of four builders. On the second page it may, for the first has the menu;
// - anything in the cell of the demolitions, which the layout holds in cell 10 whatever the squad's files say, or in the page button's: the
//   Pioneers' page button lay under their demolitions, and nothing led back to the first page (2026-12-23);
// - two orders of one cell and page that both always show, of which one is never seen (ten vehicles' smoke, lockdown or self repair until
//   2026-12-23), but for the pairs of config/command-cards.json same_cell.
//   node scripts/check-card-cells.js
const {RACES, read, at, inventory} = require('./lib/ai-content');
const {config, MENU_CELLS, menusOf} = require('./lib/command-cards');

const CHARGE_CELL = 10, FIRST_ORDER_CELL = 5;
const MARK = 'ability_lock_out_submenue.lua', PAGE_BUTTON = /squad_submenue/;
const get = (table, name) => table?.entries?.find(entry => entry.name === name)?.value;
const toRelative = ref => ref.replaceAll('\\', '/').replace(/\.lua$/i, '.rgd').toLowerCase();
const upgradeOf = requirement => String(get(requirement, 'upgrade_name') ?? '');
const conditions = requirements => (requirements?.entries ?? []).map(entry => entry.value).filter(value => value?.entries);

// The pages a button shows on: those its requirements leave (the mark of the second page there, or not there).
function pages(requirements) {
  const page = conditions(requirements).find(value => upgradeOf(value).endsWith(MARK));
  return page ? [get(page, 'is_present') === false ? 1 : 2] : [1, 2];
}
const SAME_CELL = config.same_cell.map(pair => new Set(pair));
// A button without a condition on its being shown, the page aside.
const alwaysShows = requirements => !conditions(requirements).some(value => /display/.test(get(value, 'reason') ?? '') && !upgradeOf(value).endsWith(MARK));
// A button that asks for a mark of the campaign (sp_dummy) never shows in a skirmish.
const neverShows = requirements => conditions(requirements).some(value => /[\\/]sp_\w+\.lua$/.test(upgradeOf(value)) && get(value, 'is_present') !== false);

function problems(squad, orders) {
  const men = (at(read(squad), 'squad_loadout_ext.unit_list')?.entries ?? []).map(row => at(row.value, 'type.type')).filter(Boolean).map(toRelative);
  const buttons = MENU_CELLS.slice(0, menusOf(men.map(read))).map((cell, i) => ({cell, pages: [1], name: `build menu ${i + 1}`, alone: true}));
  const charge = get(get(read(squad), 'squad_plant_demolition_ext'), 'requirements');
  if (charge && !neverShows(charge)) buttons.push({cell: CHARGE_CELL, pages: pages(charge), name: 'the demolitions', alone: true});
  const found = [];
  for (const order of orders) {
    const bag = get(read(order), 'ability_bag');
    const cell = get(bag, 'ui_group_position');
    // (Below 1, or for the AI alone: a truck's setting up, the Rangers' truck's unloading.)
    if (!(cell > 0) || /_ai\.rgd$/.test(order) || neverShows(get(bag, 'requirements'))) continue;
    if (cell < FIRST_ORDER_CELL) found.push(`${squad}: ${order} stands in cell ${cell}, where no order shows`);
    buttons.push({cell, pages: pages(get(bag, 'requirements')), name: order, alone: PAGE_BUTTON.test(order), always: alwaysShows(get(bag, 'requirements'))});
  }
  buttons.forEach((one, i) => buttons.slice(i + 1).forEach(other => {
    const shared = one.pages.filter(page => other.pages.includes(page));
    const hides = one.alone || other.alone || (one.always && other.always && !SAME_CELL.some(pair => pair.has(one.name) && pair.has(other.name)));
    if (hides && one.cell === other.cell && shared.length) found.push(`${squad}: ${one.name} and ${other.name} share cell ${one.cell}, page ${shared.join(' and ')}`);
  }));
  return found;
}

const failures = [], squads = new Set();
for (const race of Object.keys(RACES)) {
  for (const [squad, orders] of Object.entries(inventory(race).abilities)) {
    if (squads.has(squad)) continue;
    squads.add(squad);
    failures.push(...problems(squad, orders));
  }
}
console.log(JSON.stringify({ok: !failures.length, squads: squads.size, failures}, null, 1));
if (failures.length) process.exitCode = 1;
