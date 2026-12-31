'use strict';
// The sign of a unit's level in Stonewall, in the middle under the unit's own sign (docs/stonewall.md, "The sign of a level").
//
// The game can show a number beside a unit's sign (a script's UI_SetSquadSpecialLevel), as it does for Assault's heroes and Panzerkrieg's tanks: art/ui/screens/decorators.screen
// and its widescreen twin have a group for it, one for squads and one for vehicles. Those stay as they are. `place()` adds after each of them one picture of its own, of the size and
// in the place that config/stonewall-levels.json `sign` gives. It is hidden until the engine module shows it with the picture of the level (scripts/templates/level-sign.asm;
// its names: config/engine-patch.json `level_sign`). It has no hit area: a click goes through it to what lies under it.
// scripts/build-veterancy.js writes the two screens, whose fourth and fifth marks are scripts/lib/path-marks.js.
const assert = require('node:assert/strict');
const path = require('node:path');
const lib = require('./rgd-edit');
const {lua} = require('./path-marks');

const SIGN = lib.readConfig('stonewall-levels.json').sign;
const {picture: PICTURE, art: ART, squad, vehicle} = lib.readConfig('engine-patch.json').level_sign;
const SIGNS = [
  {name: squad, after: 'squad_decorator_operations_level', bar: 'squad_decorator_health', under: SIGN.under_squad},
  {name: vehicle, after: 'vehicle_decorator_operations_level', bar: 'vehicle_health_bar', under: SIGN.under_vehicle},
];
const HEIGHT = 1080, WIDTH = {'decorators.screen': 1440, 'decorators_widescreen.screen': 1920}; // the screen each file is made for, in pixels

const pair = (x, y) => `{ ${x.toFixed(5)}, ${y.toFixed(5)}, }`;
const widget = (ast, name, label) => lua.one(lua.tablesNamed(ast, 'name', name).filter(table => lua.field(table, 'position')), `${label} ${name}`);
const values = ast => ast.body.filter(part => part.type === 'AssignmentStatement').map(part => lua.value(part.init[0]));

// The screen `text` (latin-1) with the two signs in it. `file`: its path, whose name tells for which form of screen it is.
function place(text, file) {
  const width = WIDTH[path.posix.basename(file)];
  assert(width, `${file}: not a decorators screen`);
  const ast = lua.parse(text), texture = `art\\ui\\${PICTURE.replace(/00$/, '01')}`.replaceAll('\\', '\\\\');
  let id = Math.max(...[...text.matchAll(/\bID = (\d+)/g)].map(match => Number(match[1])));
  const added = SIGNS.map(sign => {
    const [[x, y], [length]] = ['position', 'size'].map(name => lua.value(lua.field(widget(ast, sign.bar, file), name)));
    const size = [SIGN.size / width, SIGN.size / HEIGHT];
    const art = `{ type = "Graphic", nameID = "${ART}", shadermode = 0, texture = "${texture}", ID = ${++id}, states = { "Normal", "Active", "Hover", "Disabled", }, }`;
    return {at: widget(ast, sign.after, file).range[1], text: `, { type = "ArtLabel", name = "${sign.name}", visible = false, style = { "DefaultStyles", "defStyleLabel", }, `
      + `position = ${pair(x + (length - size[0]) / 2, y + sign.under / HEIGHT)}, size = ${pair(...size)}, HitArea = { }, Presentation = { Art = { ${art}, }, }, }`};
  });
  let out = text;
  for (const {at, text: sign} of added.sort((one, other) => other.at - one.at)) out = out.slice(0, at) + sign + out.slice(at);
  // The proof: without the two signs the screen is the one it was.
  const made = lua.parse(out), names = SIGNS.map(sign => sign.name);
  for (const name of names) widget(made, name, file);
  const without = node => {
    if (Array.isArray(node)) return node.filter(item => !names.includes(item?.name)).map(without);
    return node && typeof node === 'object' ? Object.fromEntries(Object.entries(node).map(([key, item]) => [key, without(item)])) : node;
  };
  assert.deepEqual(without(values(made)), values(ast), `${file}: only the signs of a level may be new`);
  return badges(out, true);
}

// A badge in a building or in the selection panel belongs to one squad, even when several
// squads of the same kind are present. Give its existing button one extra graphic only.
// The button's hit area, weapon icon, squad count and health bar retain their stock geometry.
function badges(text, building) {
  const ast = lua.parse(text);
  const buttons = lua.tablesNamed(lua.root(ast, 'Screen'), 'type', 'Button').filter(button => {
    const name = lua.string(lua.field(button, 'name'));
    return building ? /^garrisoned_unit_0[1-4]_icon$/.test(name) : /^(selection_max_unit_\d\d_icon|squad_icon)$/.test(name);
  });
  assert.equal(buttons.length, building ? 4 : 11);
  let id = Math.max(...[...text.matchAll(/\bID = (\d+)/g)].map(match => Number(match[1])));
  const changes = buttons.map(button => {
    const art = lua.field(lua.field(button, 'Presentation'), 'Art');
    const count = lua.one(lua.tablesNamed(art, 'nameID', 'number'), 'badge count');
    // Both kinds of button clip their graphics. Keep the whole shield within the
    // lower-left corner and leave the headcount in the upper-right readable.
    const scale = building ? 0.53 : 0.44;
    const corner = [0, 0.99 - scale];
    const entry = `{ type = "Graphic", nameID = "${ART}", shadermode = 0, ID = ${++id}, texture = "", `
      + `position = ${pair(...corner)}, size = ${pair(scale, scale)}, states = { "Normal", "Active", "Hover", "Disabled", }, }, `;
    return {at: count.range[0], entry};
  });
  let out = text;
  for (const {at, entry} of changes.sort((a, b) => b.at - a.at)) out = out.slice(0, at) + entry + out.slice(at);
  const check = lua.parse(out);
  const added = lua.tablesNamed(lua.root(check, 'Screen'), 'nameID', ART).filter(node => lua.string(lua.field(node, 'texture')) === '');
  assert.equal(added.length, buttons.length);
  for (const node of added) {
    const graphic = lua.value(node);
    assert.equal(graphic.type, 'Graphic');
    assert(graphic.size.every((size, i) => size > 0 && graphic.position[i] >= 0 && graphic.position[i] + size <= 1));
  }
  return out;
}

module.exports = {place, badges};
