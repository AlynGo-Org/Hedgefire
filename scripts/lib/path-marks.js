'use strict';
// The fourth and fifth Panzer Elite path marks above a squad (docs/veterancy.md).
//
// A Panzer Elite squad shows one mark above its head for each path level it has chosen, and a
// flashing indicator where the next mark goes while it may choose one. In the stock game these are
// art objects of the squad and vehicle decorators in art/ui/screens/decorators.screen and its
// widescreen twin (`upgrade01` to `upgrade03` for the marks, `upgrade_indicator01` to `03` for the
// indicator), switched on by the `ui_decorator_action` of the path upgrades and of the rank
// entries, and animations in art/ui/animations/decorators.lua (`squad_upgrade_flash1` to `3` and
// `vehicle_upgrade_flash1` to `3`) that flash the indicator.
//
// `files()` returns those three files with a fourth and fifth of each added. The stock marks stand
// two on a row with the third centred below them; marks 4 and 5 go left and right of mark 3 on its
// row, as far from it as mark 2 is from mark 1, so level 5 shows two marks over three. A new art
// object is a copy of mark 3 (indicator 3) with its own name, position and ID; a new animation is a
// copy of the level-3 one bound to the new indicator. Nothing else in the files changes, which
// `files()` verifies by parsing its output. Stock sources: local/reference/ui-originals/WW2Art (from
// WW2\Archives\WW2Art.sga, extracted with the Sga reader of scripts/inspect-ui-assets.py).
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const lib = require('./rgd-edit');
const lua = require(path.join(lib.places.tools, 'ui-validation/node_modules/luaparse'));

const STOCK = path.join(lib.places.reference, 'ui-originals/WW2Art');
const TARGET = path.join(lib.places.source, 'Hedgefire/Data');
const SCREENS = ['art/ui/screens/decorators.screen', 'art/ui/screens/decorators_widescreen.screen'];
const ANIMATIONS = 'art/ui/animations/decorators.lua';
const DECORATORS = {squad_decorator_ui: 'squad', vehicle_decorator_ui: 'vehicle'};
const NEW_LEVELS = [4, 5];
const OPTIONS = {luaVersion: '5.1', encodingMode: 'pseudo-latin1', ranges: true, comments: false};

const parse = text => lua.parse(text, OPTIONS);
const field = (table, key) => table?.fields?.find(f => f.key?.name === key)?.value;
const array = table => (table?.fields ?? []).filter(f => f.type === 'TableValue').map(f => f.value);
const string = node => node?.type === 'StringLiteral' ? node.value : undefined;
function value(node) {
  if (node.type === 'TableConstructorExpression') {
    if (node.fields.some(f => f.type !== 'TableValue')) return Object.fromEntries(node.fields.map(f => [f.key.name ?? f.key.value, value(f.value)]));
    return node.fields.map(f => value(f.value));
  }
  if (node.type === 'UnaryExpression' && node.operator === '-') return -value(node.argument);
  if (['StringLiteral', 'NumericLiteral', 'BooleanLiteral', 'NilLiteral'].includes(node.type)) return node.value;
  throw new Error(`Unexpected Lua data node: ${node.type}`);
}
const root = (ast, name) => ast.body.find(s => s.type === 'AssignmentStatement' && s.variables[0].name === name).init[0];
// Every table in `node` (itself included) whose `key` field is the string `wanted`.
function tablesNamed(node, key, wanted, found = []) {
  if (!node || typeof node !== 'object') return found;
  if (node.type === 'TableConstructorExpression' && string(field(node, key)) === wanted) found.push(node);
  for (const child of Object.values(node)) {
    if (Array.isArray(child)) child.forEach(c => tablesNamed(c, key, wanted, found));
    else if (child && typeof child === 'object' && child.type) tablesNamed(child, key, wanted, found);
  }
  return found;
}
const one = (list, label) => { assert.equal(list.length, 1, `${label}: ${list.length} found`); return list[0]; };

// `text` with replacements [{node, text}] made inside the source range of `element`.
function copyOf(text, element, replacements) {
  let copy = text.slice(element.range[0], element.range[1]);
  for (const {node, text: replacement} of replacements.sort((a, b) => b.node.range[0] - a.node.range[0])) {
    const start = node.range[0] - element.range[0];
    const end = node.range[1] - element.range[0];
    copy = copy.slice(0, start) + replacement + copy.slice(end);
  }
  return copy;
}
// Insert `copies` after `last`, each preceded by the stock separator between two array elements.
function insertAfter(text, elements, last, copies) {
  const index = elements.indexOf(last);
  assert(index > 0, 'An element before the last one gives the separator');
  const separator = text.slice(elements[index - 1].range[1], last.range[0]);
  assert(/^,\s*$/.test(separator), `Unexpected separator ${JSON.stringify(separator)}`);
  return {at: last.range[1], text: copies.map(copy => separator + copy).join('')};
}
function applyEdits(text, edits) {
  for (const edit of edits.sort((a, b) => b.at - a.at)) text = text.slice(0, edit.at) + edit.text + text.slice(edit.at);
  return text;
}

// --- Screens ----------------------------------------------------------------------------------
function addMarks(text, label) {
  const ast = parse(text);
  const ids = [...text.matchAll(/\bID = (\d+)/g)].map(m => Number(m[1]));
  let nextId = Math.max(...ids) + 1;
  const edits = [];
  const added = [];
  for (const widgetName of Object.keys(DECORATORS)) {
    const widget = one(tablesNamed(ast, 'name', widgetName).filter(t => field(t, 'Presentation')), `${label} ${widgetName}`);
    const art = array(field(field(widget, 'Presentation'), 'Art'));
    const byName = new Map(art.map(element => [string(field(element, 'nameID')), element]));
    const copies = [];
    const stockSix = [];
    for (const prefix of ['upgrade', 'upgrade_indicator']) {
      const [first, second, third] = [1, 2, 3].map(n => byName.get(`${prefix}0${n}`));
      assert(first && second && third, `${label} ${widgetName}: ${prefix}01 to 03`);
      for (const level of NEW_LEVELS) assert(!byName.has(`${prefix}0${level}`), `${label} ${widgetName}: ${prefix}0${level} exists`);
      stockSix.push(first, second, third);
      const position = element => array(field(element, 'position'));
      const size = element => value(field(element, 'size'));
      const [x1, y1] = position(first).map(value);
      const [x2, y2] = position(second).map(value);
      const [x3, y3] = position(third).map(value);
      const centre = (element, x) => x + size(element)[0] / 2;
      assert(Math.abs(y1 - y2) < 1e-6 && y3 > y1, `${label} ${widgetName}: ${prefix} marks 1 and 2 on a row, 3 below`);
      assert(Math.abs(centre(third, x3) - (centre(first, x1) + centre(second, x2)) / 2) < 0.01, `${label} ${widgetName}: ${prefix} mark 3 centred`);
      const step = x2 - x1;
      for (const [index, level] of NEW_LEVELS.entries()) {
        const name = `${prefix}0${level}`;
        const x = x3 + (index === 0 ? -step : step);
        assert(x >= 0 && x + size(third)[0] <= 1.0001, `${label} ${widgetName}: ${name} stays inside the decorator`);
        const id = nextId++;
        copies.push(copyOf(text, third, [
          {node: field(third, 'nameID'), text: `"${name}"`},
          {node: position(third)[0], text: x.toFixed(5)},
          {node: field(third, 'ID'), text: String(id)},
        ]));
        added.push({widget: widgetName, name, position: [Number(x.toFixed(5)), y3], size: size(third), id});
      }
    }
    const last = stockSix.reduce((a, b) => art.indexOf(a) > art.indexOf(b) ? a : b);
    edits.push(insertAfter(text, art, last, copies));
  }
  const patched = applyEdits(text, edits);
  // The output is the stock screen plus exactly these art objects.
  const patchedAst = parse(patched);
  const before = value(root(ast, 'Screen'));
  const after = value(root(patchedAst, 'Screen'));
  const names = new Set(added.map(a => a.name));
  const strip = node => {
    if (Array.isArray(node)) return node.filter(n => !(n && typeof n === 'object' && names.has(n.nameID) && added.some(a => a.id === n.ID))).map(strip);
    if (node && typeof node === 'object') return Object.fromEntries(Object.entries(node).map(([k, v]) => [k, strip(v)]));
    return node;
  };
  assert.deepEqual(strip(after), before, `${label}: only the new path marks may change`);
  for (const item of added) {
    const widget = one(tablesNamed(patchedAst, 'name', item.widget).filter(t => field(t, 'Presentation')), item.widget);
    const element = one(array(field(field(widget, 'Presentation'), 'Art')).filter(e => string(field(e, 'nameID')) === item.name), item.name);
    assert.deepEqual(value(field(element, 'position')), item.position);
    assert.equal(value(field(element, 'ID')), item.id);
  }
  const patchedIds = new Set([...patched.matchAll(/\bID = (\d+)/g)].map(m => Number(m[1])));
  assert.equal(patchedIds.size, new Set(ids).size + added.length, `${label}: the new IDs are unique`);
  return {patched, added};
}

// --- Animations -------------------------------------------------------------------------------
function addFlashes(text) {
  const ast = parse(text);
  const list = root(ast, 'Animations');
  const animations = array(list);
  const byName = new Map(animations.map(a => [string(field(a, 'name')), a]));
  const edits = [];
  const added = [];
  for (const [widget, kind] of Object.entries(DECORATORS)) {
    const third = byName.get(`${kind}_upgrade_flash3`);
    assert(third, `${kind}_upgrade_flash3`);
    const binding = one(tablesNamed(third, 'nodeType', 'Art'), `${kind}_upgrade_flash3 art binding`);
    assert.equal(string(field(binding, 'name')), 'upgrade_indicator03');
    one(tablesNamed(third, 'name', widget), `${kind}_upgrade_flash3 bound to ${widget}`);
    const copies = [];
    for (const level of NEW_LEVELS) {
      const name = `${kind}_upgrade_flash${level}`;
      assert(!byName.has(name), `${name} exists`);
      copies.push(copyOf(text, third, [
        {node: field(third, 'name'), text: `"${name}"`},
        {node: field(binding, 'name'), text: `"upgrade_indicator0${level}"`},
      ]));
      added.push({name, widget, art: `upgrade_indicator0${level}`});
    }
    edits.push(insertAfter(text, animations, third, copies));
  }
  const patched = applyEdits(text, edits);
  const before = value(list);
  const after = value(root(parse(patched), 'Animations'));
  const names = new Set(added.map(a => a.name));
  assert.deepEqual(after.filter(a => !names.has(a.name)), before, 'Only the new flashes may change');
  for (const item of added) {
    const animation = one(after.filter(a => a.name === item.name), item.name);
    const stockThird = before.find(a => a.name === item.name.replace(/\d$/, '3'));
    const expected = structuredClone(stockThird);
    expected.name = item.name;
    expected.Elements[0].Binding.find(b => b.nodeType === 'Art').name = item.art;
    assert.deepEqual(animation, expected, `${item.name} is the level-3 flash on its own indicator`);
  }
  return {patched, added};
}

// --- Interface --------------------------------------------------------------------------------
const read = relative => fs.readFileSync(path.join(STOCK, relative), 'latin1');

// The three files with the new marks: [{relative (under Data/), candidate (Buffer), added}].
function files() {
  const result = SCREENS.map(relative => {
    const {patched, added} = addMarks(read(relative), relative);
    return {relative, candidate: Buffer.from(patched, 'latin1'), added};
  });
  const {patched, added} = addFlashes(read(ANIMATIONS));
  result.push({relative: ANIMATIONS, candidate: Buffer.from(patched, 'latin1'), added});
  return result;
}

// For checks: the art objects of each decorator in a screen, and each flash's widget and art.
function artObjects(buffer) {
  const ast = parse(buffer.toString('latin1'));
  return new Map(Object.keys(DECORATORS).map(widgetName => {
    const widget = one(tablesNamed(ast, 'name', widgetName).filter(t => field(t, 'Presentation')), widgetName);
    return [widgetName, new Set(array(field(field(widget, 'Presentation'), 'Art')).map(e => string(field(e, 'nameID'))))];
  }));
}
function flashes(buffer) {
  const animations = value(root(parse(buffer.toString('latin1')), 'Animations'));
  return new Map(animations.map(a => {
    const binding = a.Elements?.[0]?.Binding ?? [];
    return [a.name, {widget: binding.find(b => b.nodeType === 'Widget' && b.name)?.name, art: binding.find(b => b.nodeType === 'Art')?.name}];
  }));
}

module.exports = {files, artObjects, flashes, TARGET, SCREENS, ANIMATIONS, DECORATORS, NEW_LEVELS, lua: {parse, field, array, string, value, root, tablesNamed, one}};
