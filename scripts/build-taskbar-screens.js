'use strict';
// The in-game bar with four buttons more: the paths a Stonewall unit's points are spent on (docs/stonewall.md, "The levels").
// taskbar.screen (4:3) and taskbar_widescreen.screen of WW2Art.sga, each with one new group, `group_promotions`, of four copies of the stock
// upgrade button. They stand beside the pictures of the selected units, where the stock bar is empty; on the narrow bar, which has no such place,
// above that panel. scripts/build-command-card.py binds them; without a unit that has a point to spend they do not show.
// Each squad icon also has a separate art layer for its Stonewall level (scripts/lib/level-sign.js).
//
//   node scripts/build-taskbar-screens.js --write | --check
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const lua = require(require('./lib/places').tools + '/ui-validation/node_modules/luaparse');

const places = require('./lib/places');
const levelSign = require('./lib/level-sign');
const {kit} = places;
const {SgaArchive} = require(path.join(places.tools, 'rgd-suite/bundled/rgd-tools/dist/sga'));
const TARGET = path.join(places.source, 'Hedgefire/Data/art/ui/screens');
const PARSE = {luaVersion: '5.1', encodingMode: 'pseudo-latin1', ranges: true, comments: false};
const MODEL = 'upgrade_button_01';
const AFTER = 'GROUP_upgrades'; // the group the new one follows, so that it is drawn over the panel
const NAME = 'promotion_button_';
// The upper left corner of each button and a button's size, in parts of the screen.
const SCREENS = {
  'taskbar_widescreen.screen': {size: [0.0250, 0.0474], places: [[0.6752, 0.8920], [0.7008, 0.8920], [0.6752, 0.9410], [0.7008, 0.9410]]},
  'taskbar.screen': {size: [0.0355, 0.0505], places: [[0.5330, 0.7560], [0.5695, 0.7560], [0.6060, 0.7560], [0.6425, 0.7560]]},
};
const BUTTONS = 4;

function value(node) {
  if (node.type === 'TableConstructorExpression') {
    if (node.fields.some(x => x.type !== 'TableValue')) return Object.fromEntries(node.fields.map(x => [x.key.name ?? x.key.value, value(x.value)]));
    return node.fields.map(x => value(x.value));
  }
  if (node.type === 'UnaryExpression' && node.operator === '-') return -value(node.argument);
  return node.value;
}
const field = (table, key) => table.fields.find(x => x.key?.name === key);
const list = table => table.fields.filter(x => x.type === 'TableValue').map(x => x.value);
const screenOf = ast => ast.body.find(x => x.type === 'AssignmentStatement' && x.variables[0].name === 'Screen').init[0];
const number = item => item.toFixed(5);

function widgets(ast) {
  const found = new Map();
  (function walk(node) {
    const name = field(node, 'name')?.value.value;
    if (name) found.set(name, node);
    for (const child of field(node, 'Children') ? list(field(node, 'Children').value) : []) walk(child);
  })(field(screenOf(ast), 'Widgets').value);
  return found;
}

function build(source, {size, places}) {
  const stock = widgets(lua.parse(source, PARSE));
  const model = stock.get(MODEL), after = stock.get(AFTER);
  assert(model && after && !stock.has('group_promotions'), 'the stock bar has changed');
  const [left, top] = [Math.min(...places.map(place => place[0])), Math.min(...places.map(place => place[1]))];
  const [right, bottom] = [Math.max(...places.map(place => place[0])) + size[0], Math.max(...places.map(place => place[1])) + size[1]];
  let id = Math.max(...[...source.matchAll(/\bID = (\d+)/g)].map(match => Number(match[1])));
  // A copy of the model: its name, place and size, no alignment to its group, art ids of its own.
  const cuts = {name: item => JSON.stringify(item.name), position: item => `{ ${number(item.place[0] - left)}, ${number(item.place[1] - top)} }`, size: () => `{ ${number(size[0])}, ${number(size[1])} }`};
  const button = place => {
    let text = source.slice(...model.range);
    const edits = Object.entries(cuts).map(([key, write]) => ({range: field(model, key).value.range, text: write(place)}));
    const align = field(model, 'xAlignToParent');
    if (align) edits.push({range: [align.range[0], source.indexOf(',', align.range[1]) + 1], text: ''});
    for (const {range, text: replacement} of edits.sort((a, b) => b.range[0] - a.range[0])) text = text.slice(0, range[0] - model.range[0]) + replacement + text.slice(range[1] - model.range[0]);
    return text.replace(/\bID = \d+/g, () => `ID = ${++id}`);
  };
  const buttons = places.map((place, i) => button({name: `${NAME}${String(i + 1).padStart(2, '0')}`, place}));
  const group = `,\r\n{\r\ntype = "Group",\r\nname = "group_promotions",\r\nChildren =\r\n{\r\n${buttons.join(',\r\n')},\r\n},\r\nHitArea = { },\r\nPresentation = { },\r\nstyle = { "DefaultStyles", "defStyleGroup" },\r\n`
    + `position = { ${number(left)}, ${number(top)} },\r\nsize = { ${number(right - left)}, ${number(bottom - top)} },\r\n}`;
  const output = source.slice(0, after.range[1]) + group + source.slice(after.range[1]);
  // The proof: everything of the stock bar is there as it was, and the four buttons besides, each a model with a place of its own.
  const made = widgets(lua.parse(output, PARSE));
  assert.equal(made.size, stock.size + 1 + BUTTONS);
  for (const [name, node] of stock) if (!field(node, 'Children')) assert.deepEqual(value(made.get(name)), value(node), `${name} has changed`);
  const ids = [...output.matchAll(/\bID = (\d+)/g)].map(match => match[1]);
  assert.equal(ids.length - new Set(ids).size, [...source.matchAll(/\bID = (\d+)/g)].length - new Set([...source.matchAll(/\bID = (\d+)/g)].map(match => match[1])).size, 'an art id is used twice');
  return levelSign.badges(output, false);
}

const args = process.argv.slice(2);
assert(args.length === 1 && ['--write', '--check'].includes(args[0]), 'Use --write or --check');
const archive = new SgaArchive(path.join(places.game, 'WW2/Archives/WW2Art.sga'));
const files = new Map(archive.listFiles().map(file => [file.path.replaceAll('\\', '/').toLowerCase(), file.path]));
const failures = [];
for (const [name, settings] of Object.entries(SCREENS)) {
  const wanted = Buffer.from(build(archive.extractFile(files.get(`data/art/ui/screens/${name}`)).toString('latin1'), settings), 'latin1');
  const target = path.join(TARGET, name);
  if (args[0] === '--write') fs.writeFileSync(target, wanted);
  if (!fs.existsSync(target) || !fs.readFileSync(target).equals(wanted)) failures.push(`${name} differs from the generated buttons and level badges: run --write`);
}
if (failures.length) { console.error(failures.map(failure => `FAIL ${failure}`).join('\n')); process.exit(1); }
console.log(JSON.stringify({ok: true, screens: Object.keys(SCREENS).length, buttons: BUTTONS}));
