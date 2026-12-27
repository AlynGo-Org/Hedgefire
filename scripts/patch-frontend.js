'use strict';
// Add a background to the actual Tales of Valor FE screen, preserving live controls.
const fs = require('fs');
const path = require('path');
const assert = require('assert');
const lua = require(require('./lib/places').tools + '/ui-validation/node_modules/luaparse');
const places = require('./lib/places');
const {kit} = places;
const originalPath = path.join(places.reference, 'ui-originals/Engine/art/ui/screens/fe_mm_01.screen');
const targetPath = path.join(places.source, 'Hedgefire/Data/art/ui/screens/fe_mm_01.screen');
const options = { luaVersion: '5.1', encodingMode: 'pseudo-latin1', ranges: true, comments: false };
const portraits = ['art_Brits', 'art_USA', 'art_German', 'art_DLC2_usa', 'art_DLC3_german', 'art_character_TOV'];
const field = (table, key) => table.fields.find(x => x.key?.name === key)?.value;
const array = table => table.fields.filter(x => x.type === 'TableValue').map(x => x.value);
function root(ast) { return ast.body.find(x => x.type === 'AssignmentStatement' && x.variables[0].name === 'Screen').init[0]; }
function children(ast) { return array(field(field(root(ast), 'Widgets'), 'Children')); }
function value(ast) {
  if (ast.type === 'TableConstructorExpression') {
    if (ast.fields.some(x => x.type !== 'TableValue')) return Object.fromEntries(ast.fields.map(x => [x.key.name ?? x.key.value, value(x.value)]));
    return ast.fields.map(x => value(x.value));
  }
  if (ast.type === 'UnaryExpression' && ast.operator === '-') return -value(ast.argument);
  if (['StringLiteral', 'NumericLiteral', 'BooleanLiteral', 'NilLiteral'].includes(ast.type)) return ast.value;
  throw new Error(`Unexpected Lua data node: ${ast.type}`);
}
function widgetCount(node) {
  if (!node || typeof node !== 'object') return 0;
  return (node.type && node.name ? 1 : 0) + Object.values(node).reduce((n, child) => n + widgetCount(child), 0);
}
const source = fs.readFileSync(originalPath, 'utf8');
const original = lua.parse(source, options);
const widgets = children(original);
const byName = new Map(widgets.map(x => [field(x, 'name')?.value, x]));
const background = field(byName.get('bg_new'), 'Presentation');
assert.strictEqual(background.fields.length, 0, 'Expected the original empty background label');
const presentation = `{
  Art = {
    {
      type = "Graphic",
      shadermode = 0,
      texture = "art\\\\ui\\\\textures\\\\hedgefire\\\\menu",
      ID = 4187750,
      states = { "Normal", "Active", "Hover", "Disabled" },
    },
  },
}`;
const edits = [{ start: background.range[0], end: background.range[1], text: presentation }];
for (const name of portraits) {
  const art = array(field(field(byName.get(name), 'Presentation'), 'Art'));
  const textures = art.map(x => field(x, 'texture')).filter(Boolean);
  assert.strictEqual(textures.length, 1, name);
  edits.push({ start: textures[0].range[0], end: textures[0].range[1], text: '"art\\\\ui\\\\textures\\\\hedgefire\\\\empty"' });
}
let patched = source;
for (const edit of edits.sort((a, b) => b.start - a.start)) patched = patched.slice(0, edit.start) + edit.text + patched.slice(edit.end);
const parsed = lua.parse(patched, options);
const baseline = value(root(original));
const modified = value(root(parsed));
const oldWidgets = new Map(baseline.Widgets.Children.map(x => [x.name, x]));
const newWidgets = new Map(modified.Widgets.Children.map(x => [x.name, x]));
assert.strictEqual(newWidgets.get('bg_new').Presentation.Art[0].texture, 'art\\ui\\textures\\hedgefire\\menu');
for (const name of portraits) assert.strictEqual(newWidgets.get(name).Presentation.Art[0].texture, 'art\\ui\\textures\\hedgefire\\empty');
const proof = structuredClone(modified);
for (const widget of proof.Widgets.Children) {
  if (widget.name === 'bg_new' || portraits.includes(widget.name)) widget.Presentation = structuredClone(oldWidgets.get(widget.name).Presentation);
}
assert.deepStrictEqual(proof, baseline, 'Only background presentation and six portrait textures may change');
fs.mkdirSync(path.dirname(targetPath), { recursive: true });
fs.writeFileSync(targetPath, patched);
const report = { ok: true, actualRuntimeScreen: 'FE_mm_01', source: 'Engine/Archives/Engine.sga',
  parsedLua: true, widgetCount: widgetCount(baseline), widgetsAndHitAreasUnchanged: true,
  originalTitleLogoRetained: true, replacedPortraitLayers: portraits,
  backgroundTexture: 'art/ui/textures/hedgefire/menu', gameModifiedOrStarted: false };
fs.writeFileSync(path.join(kit, 'reports/frontend-structure-verification.json'), JSON.stringify(report, null, 2));
console.log(JSON.stringify(report, null, 2));
