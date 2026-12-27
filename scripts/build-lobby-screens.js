'use strict';
// Hedgefire's lobby screen: the stock onlinegamesetup.screen (RelicOnline.sga), which the Skirmish and
// LAN lobby shows ("OnlineGameSetup"), with eight option rows instead of three (docs/game-options.md,
// "The lobby layouts"). Hedgefire's executable binds rows cboOption%u, txtOption%u and lblOption%u for
// u = 0 to 15 (config/executable-patch.json); this screen draws them. Rows 0 to 7 are the ordinary lobby's;
// rows 8 to 15, the settings of a Stonewall map, stand in the same eight places, and the executable shows one
// set or the other.
//
// The rules panel sits on the bottom bar, so it grows upward by the five new rows, at the stock row
// spacing. The map information above it makes the room: the map image at a smaller size with its
// two lines and the MAP INFO button beside it instead of below. Everything else stays stock. Rows
// 3 to 15 are copies of row 1 (the lowest stock row), renamed, with art ids of their own.
//
//   node scripts/build-lobby-screens.js           write the screen
//   node scripts/build-lobby-screens.js --check   rebuild and compare with the mod source
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const lua = require(require('./lib/places').tools + '/ui-validation/node_modules/luaparse');

const places = require('./lib/places');
const {kit} = places;
const ORIGINAL = path.join(places.reference, 'ui-originals/RelicOnline/Data/art/ui/screens/onlinegamesetup.screen');
const TARGET = path.join(places.source, 'Hedgefire/Data/art/ui/screens/onlinegamesetup.screen');
// Where each row's dropdown opens (its arrow), in fractions of the window's client area, for the
// runtime runner's lobby check (scripts/run-runtime-test.py --lobby).
const REPORT = path.join(kit, 'reports/lobby-screens.json');
const PARSE = {luaVersion: '5.1', encodingMode: 'pseudo-latin1', ranges: true, comments: false};
const lobby = JSON.parse(fs.readFileSync(path.join(kit, 'config/executable-patch.json'), 'utf8')).lobby;
const ROWS = lobby.rows;
const SHOWN = lobby.shown_rows; // rows of one set, the places on the panel
const STOCK_ROWS = lobby.stock_rows;
// The map image's new height, in screen heights (stock 0.2326): the most that leaves the rules panel's
// bottom where the stock one is.
const MAP_IMAGE_HEIGHT = 0.16;
// The rows on screen from the top: the stock order (2, 0, 1), then the new ones; the second set in its own order.
const ROW_ORDER = [2, 0, 1, ...Array.from({length: SHOWN - STOCK_ROWS}, (_, i) => STOCK_ROWS + i)];
const SECOND_ORDER = Array.from({length: ROWS - SHOWN}, (_, i) => SHOWN + i);
const placeOf = row => (row < SHOWN ? ROW_ORDER.indexOf(row) : SECOND_ORDER.indexOf(row));
const LAST_STOCK_ROW = 1;
const ROW_NAME = /(txt|lbl|cbo)Option1(?![0-9])/g; // for replace: every row 1 name in a copy
const IS_ROW_NAME = /(txt|lbl|cbo)Option1(?![0-9])/;
// Art pieces by id: the map's and the rules' frames ("frames" fills, "frames_top" borders) and the
// line under the map image.
const ART = {mapFill: 999660, rulesFill: 2101481, mapFrame: 999683, rulesFrame: 2101319, mapLine: 861068};
const ASPECT = 1.77778; // the screen's native_aspect: a square has width = height / ASPECT

const round = value => Number(value.toFixed(5));
const text = value => round(value).toFixed(5);

// ---------------------------------------------------------------------------------------------
// Reading the stock screen: widgets by name, their absolute positions, art pieces by id.

function value(node) {
  if (node.type === 'TableConstructorExpression') {
    if (node.fields.some(x => x.type !== 'TableValue')) return Object.fromEntries(node.fields.map(x => [x.key.name ?? x.key.value, value(x.value)]));
    return node.fields.map(x => value(x.value));
  }
  if (node.type === 'UnaryExpression' && node.operator === '-') return -value(node.argument);
  if (['StringLiteral', 'NumericLiteral', 'BooleanLiteral', 'NilLiteral'].includes(node.type)) return node.value;
  throw new Error(`Unexpected Lua data node: ${node.type}`);
}
const field = (table, key) => table.fields.find(x => x.key?.name === key)?.value;
const list = table => table.fields.filter(x => x.type === 'TableValue').map(x => x.value);
const assignment = (ast, name) => ast.body.find(x => x.type === 'AssignmentStatement' && x.variables[0].name === name).init[0];

function index(ast) {
  // Every widget of Screen.Widgets by name, with its parent's absolute origin. A name used twice
  // (TooltipLabel, in every widget with a tooltip) is kept as ambiguous and may not be looked up.
  const found = new Map();
  (function walk(node, origin) {
    const [x, y] = field(node, 'position') ? value(field(node, 'position')) : [0, 0];
    const name = field(node, 'name')?.value;
    if (name) found.set(name, found.has(name) ? null : {node, origin, abs: [origin[0] + x, origin[1] + y]});
    for (const child of field(node, 'Children') ? list(field(node, 'Children')) : []) walk(child, [origin[0] + x, origin[1] + y]);
  })(field(assignment(ast, 'Screen'), 'Widgets'), [0, 0]);
  return {
    has: name => found.get(name) !== undefined,
    get(name) {
      assert(found.get(name), found.has(name) ? `widget ${name} appears more than once` : `no widget ${name}`);
      return found.get(name);
    },
  };
}

function artPiece(widget, id) {
  const piece = list(field(field(widget.node, 'Presentation'), 'Art')).find(art => field(art, 'ID')?.value === id);
  assert(piece, `art ${id} not found`);
  return piece;
}

// ---------------------------------------------------------------------------------------------
// The layout: every new position, in screen units, from the stock positions.

function layout(widgets) {
  const at = name => widgets.get(name);
  const own = name => value(field(at(name).node, 'position'));
  const size = name => value(field(at(name).node, 'size'));
  const frames = at('frames'), framesTop = at('frames_top');
  const box = (widget, id) => {
    // An art piece's absolute box: its position and size are fractions of its widget's size.
    const piece = artPiece(widget, id);
    const [w, h] = value(field(widget.node, 'size'));
    const [px, py] = value(field(piece, 'position'));
    const [sw, sh] = value(field(piece, 'size'));
    return {x: widget.abs[0] + px * w, y: widget.abs[1] + py * h, w: sw * w, h: sh * h, unit: [w, h], origin: widget.abs};
  };
  const map = box(framesTop, ART.mapFrame);
  const rules = box(framesTop, ART.rulesFrame);
  const image = {x: at('artMapImage').abs[0], y: at('artMapImage').abs[1], w: size('artMapImage')[0], h: size('artMapImage')[1]};
  const margin = image.y - map.y; // the stock margin above the image, kept around it
  const pitch = (own(`txtOption${LAST_STOCK_ROW}`)[1] - own('txtOption2')[1]) / 2;
  const growth = (SHOWN - STOCK_ROWS) * pitch;

  // The map block: the image at the left, its two lines, the line and the MAP INFO button beside it.
  const scale = MAP_IMAGE_HEIGHT / image.h;
  const newImage = {x: map.x + margin / ASPECT, y: image.y, w: image.w * scale, h: MAP_IMAGE_HEIGHT};
  const column = {x: newImage.x + newImage.w + 2 * margin / ASPECT};
  column.w = map.x + map.w - margin / ASPECT - column.x;
  const linePitch = at('txtLblMaxPlayers').abs[1] - at('txtLblMapSize').abs[1];
  const lineHeight = size('txtLblMapSize')[1];
  const button = size('btnInstructions');
  const lineArt = box(framesTop, ART.mapLine);
  const gap = 0.008;
  const stack = linePitch + lineHeight + gap + lineArt.h + gap + button[1];
  const first = newImage.y + (newImage.h - stack) / 2;
  const half = column.w / 2;
  const lines = {
    txtLblMapSize: [column.x, first, half - gap], txtMapSize: [column.x + half, first, half],
    txtLblMaxPlayers: [column.x, first + linePitch, half - gap], txtMapMaxPlayers: [column.x + half, first + linePitch, half],
  };
  const lineY = first + linePitch + lineHeight + gap;
  const buttonAt = [column.x + (column.w - button[0]) / 2, lineY + lineArt.h + gap];
  const mapBottom = newImage.y + newImage.h + margin;
  const titleGap = at('btnInstructions').abs[1] - (map.y + map.h);
  const shift = mapBottom + titleGap - at('GameRulesTitle').abs[1];
  const infoTitle = newImage.y + (at('MapInfoTitle').abs[1] - image.y) * scale;
  return {map, rules, image, newImage, column, lines, lineY, lineArt, buttonAt, mapBottom, shift, growth, pitch, infoTitle, frames, framesTop, box};
}

// ---------------------------------------------------------------------------------------------
// The edits, made twice: on the text (the file written) and on the stock's data (the proof).

function build(source) {
  const ast = lua.parse(source, PARSE);
  const widgets = index(ast);
  const L = layout(widgets);
  const edits = [];
  const expected = value(assignment(ast, 'Screen'));
  const expectedTools = value(assignment(ast, 'ToolInfo'));
  const byName = new Map();
  (function walk(widget) { if (widget.name) byName.set(widget.name, widget); for (const child of widget.Children || []) walk(child); })(expected.Widgets);

  const setNumber = (node, number) => edits.push({start: node.range[0], end: node.range[1], text: text(number)});
  const setPair = (name, key, x, y) => {
    // position or size of a widget: x and/or y (null keeps the stock number)
    const pair = list(field(widgets.get(name).node, key));
    if (x !== null) { setNumber(pair[0], x); byName.get(name)[key][0] = round(x); }
    if (y !== null) { setNumber(pair[1], y); byName.get(name)[key][1] = round(y); }
  };
  const relative = name => widgets.get(name).origin; // its parent's absolute origin
  const setArt = (group, id, key, x, y) => {
    const pair = list(field(artPiece(group, id), key));
    const piece = byName.get(field(group.node, 'name').value).Presentation.Art.find(art => art.ID === id);
    if (x !== null) { setNumber(pair[0], x); piece[key][0] = round(x); }
    if (y !== null) { setNumber(pair[1], y); piece[key][1] = round(y); }
  };
  const [frameUnitX, frameUnitY] = value(field(L.framesTop.node, 'size'));
  const [fillUnitX, fillUnitY] = value(field(L.frames.node, 'size'));

  // The map block.
  for (const name of ['artMapImage', 'artMapImage_2']) {
    const [ox, oy] = relative(name);
    setPair(name, 'position', L.newImage.x - ox, L.newImage.y - oy);
    setPair(name, 'size', L.newImage.w, L.newImage.h);
  }
  for (const [name, [x, y, w]] of Object.entries(L.lines)) {
    const [ox, oy] = relative(name);
    setPair(name, 'position', x - ox, y - oy);
    setPair(name, 'size', w, null);
  }
  setPair('btnInstructions', 'position', L.buttonAt[0] - relative('btnInstructions')[0], L.buttonAt[1] - relative('btnInstructions')[1]);
  setPair('MapInfoTitle', 'position', null, L.infoTitle - relative('MapInfoTitle')[1]);
  // The map group's box takes the clicks over it: it ends with the map frame, or it would swallow
  // the clicks of the rows moved up under it (the first lobby check lost three dropdowns so).
  setPair('MapGroup', 'size', null, L.mapBottom - widgets.get('MapGroup').abs[1]);
  const mapHeight = L.mapBottom - L.map.y;
  setArt(L.framesTop, ART.mapFrame, 'size', null, mapHeight / frameUnitY);
  setArt(L.frames, ART.mapFill, 'size', null, mapHeight / fillUnitY);
  setArt(L.framesTop, ART.mapLine, 'position', (L.column.x - L.framesTop.abs[0]) / frameUnitX, (L.lineY - L.framesTop.abs[1]) / frameUnitY);
  setArt(L.framesTop, ART.mapLine, 'size', L.column.w / frameUnitX, null);

  // The rules block: up by the shift; the weather row also down by the new rows; the frames longer.
  const moved = ['GameRulesTitle', 'txtWinCondition', 'lblWinCondition', 'cboWinCondition',
    ...[0, 1, 2].flatMap(row => [`txtOption${row}`, `lblOption${row}`, `cboOption${row}`])];
  for (const name of moved) setPair(name, 'position', null, byName.get(name).position[1] + L.shift);
  for (const name of ['txtOptionWeather', 'lblOptionWeather', 'cboOptionWeather']) {
    setPair(name, 'position', null, byName.get(name).position[1] + L.shift + L.growth);
  }
  for (const [group, id, unit] of [[L.framesTop, ART.rulesFrame, frameUnitY], [L.frames, ART.rulesFill, fillUnitY]]) {
    const piece = byName.get(field(group.node, 'name').value).Presentation.Art.find(art => art.ID === id);
    setArt(group, id, 'position', null, piece.position[1] + L.shift / unit);
    setArt(group, id, 'size', null, piece.size[1] + L.growth / unit);
  }

  // The new rows: copies of the last stock row's three widgets, each inserted after its original.
  let nextId = Math.max(...[...source.matchAll(/\bID = (\d+)/g)].map(m => Number(m[1]))) + 1;
  const lastRowY = byName.get(`txtOption${LAST_STOCK_ROW}`).position[1]; // already moved up above
  const group = byName.get('grpMissionMapInfo');
  for (const kind of ['txt', 'lbl', 'cbo']) {
    const original = widgets.get(`${kind}Option${LAST_STOCK_ROW}`).node;
    const originalText = source.slice(original.range[0], original.range[1]);
    const ids = [...originalText.matchAll(/\bID = (\d+)/g)];
    const position = list(field(original, 'position'))[1].range.map(at => at - original.range[0]);
    const separator = source.slice(source.lastIndexOf('\n', original.range[0]) + 1, original.range[0]);
    let inserted = '';
    for (let row = STOCK_ROWS; row < ROWS; row++) {
      const y = lastRowY + (placeOf(row) - placeOf(LAST_STOCK_ROW)) * L.pitch;
      let copy = originalText.slice(0, position[0]) + text(y) + originalText.slice(position[1]);
      const newIds = ids.map(() => nextId++);
      let i = 0;
      copy = copy.replace(/\bID = (\d+)/g, () => `ID = ${newIds[i++]}`).replace(ROW_NAME, `$1Option${row}`);
      inserted += `,\r\n${separator.replace(/[^\t ]/g, '')} \r\n${separator}${copy}`;
      // The same copy in the proof: renamed, renumbered in the same order, moved.
      const data = structuredClone(byName.get(`${kind}Option${LAST_STOCK_ROW}`));
      let j = 0;
      (function renumber(node) {
        if (Array.isArray(node)) { node.forEach(renumber); return; }
        if (!node || typeof node !== 'object') return;
        for (const [key, item] of Object.entries(node)) {
          if (key === 'ID' && typeof item === 'number') node[key] = newIds[j++];
          else if (typeof item === 'string') node[key] = item.replace(ROW_NAME, `$1Option${row}`);
          else renumber(item);
        }
      })(data);
      data.position[1] = round(y);
      const before = byName.get(`${kind}Option${row === STOCK_ROWS ? LAST_STOCK_ROW : row - 1}`);
      group.Children.splice(group.Children.indexOf(before) + 1, 0, data);
      byName.set(`${kind}Option${row}`, data);
    }
    edits.push({start: original.range[1], end: original.range[1], text: inserted});
  }

  // The editor's widget list (ToolInfo.WidgetInfo): each row 1 entry gets its copies after it.
  const info = field(assignment(ast, 'ToolInfo'), 'WidgetInfo');
  const infoData = expectedTools.WidgetInfo;
  for (const entry of list(info).filter(item => IS_ROW_NAME.test(field(item, 'name').value))) {
    const entryText = source.slice(entry.range[0], entry.range[1]);
    const separator = source.slice(source.lastIndexOf('\n', entry.range[0]) + 1, entry.range[0]);
    const name = field(entry, 'name').value;
    let inserted = '';
    const data = infoData.find(item => item.name === name);
    let after = infoData.indexOf(data);
    for (let row = STOCK_ROWS; row < ROWS; row++) {
      inserted += `,\r\n${separator.replace(/[^\t ]/g, '')} \r\n${separator}${entryText.replace(ROW_NAME, `$1Option${row}`)}`;
      infoData.splice(++after, 0, {...structuredClone(data), name: name.replace(ROW_NAME, `$1Option${row}`)});
    }
    edits.push({start: entry.range[1], end: entry.range[1], text: inserted});
  }

  let output = source;
  for (const edit of edits.sort((a, b) => b.start - a.start || b.end - a.end)) {
    output = output.slice(0, edit.start) + edit.text + output.slice(edit.end);
  }
  return {output, expected, expectedTools, layout: L};
}

// ---------------------------------------------------------------------------------------------
// Checks: the written screen is the stock one with exactly these edits, and nothing overlaps.

function verify(result) {
  const ast = lua.parse(result.output, PARSE);
  assert.deepStrictEqual(value(assignment(ast, 'Screen')), result.expected, 'the screen differs from the stock one beyond the planned edits');
  assert.deepStrictEqual(value(assignment(ast, 'ToolInfo')), result.expectedTools, 'the editor info differs beyond the new rows');
  const widgets = index(ast);
  const L = layout(widgets);
  const top = name => widgets.get(name).abs[1];
  const height = name => value(field(widgets.get(name).node, 'size'))[1];
  const rules = L.box(widgets.get('frames_top'), ART.rulesFrame);
  const map = L.box(widgets.get('frames_top'), ART.mapFrame);
  const stockRules = layout(index(lua.parse(fs.readFileSync(ORIGINAL, 'latin1'), PARSE))).rules;
  // Rows from the top: win condition, the eight rows of a set, weather; each below the last, inside the panel.
  const setOf = order => ['WinCondition', ...order.map(row => `Option${row}`), 'OptionWeather'];
  assert.equal(SECOND_ORDER.length, SHOWN, 'the second set does not fill the places of the first');
  for (const set of [setOf(ROW_ORDER), setOf(SECOND_ORDER)]) {
    let floor = rules.y;
    for (const row of set) {
      for (const kind of ['txt', 'lbl', 'cbo']) {
        assert(top(`${kind}${row}`) >= floor - 1e-9, `${kind}${row} overlaps the row above it`);
        assert(top(`${kind}${row}`) + height(`${kind}${row}`) <= rules.y + rules.h + 1e-9, `${kind}${row} leaves the rules panel`);
      }
      floor = top(`cbo${row}`) + height(`cbo${row}`);
    }
  }
  const rows = [...setOf(ROW_ORDER), ...SECOND_ORDER.map(row => `Option${row}`)];
  assert(rules.y + rules.h <= stockRules.y + stockRules.h + 1e-9, 'the rules panel reaches lower than the stock one');
  // No other widget of the column reaches into the rules panel, where its box would take the clicks.
  const panel = new Set(['GameRulesTitle', ...rows.flatMap(row => ['txt', 'lbl', 'cbo'].map(kind => `${kind}${row}`))]);
  for (const child of list(field(widgets.get('grpMissionMapInfo').node, 'Children'))) {
    const name = field(child, 'name')?.value;
    if (!name || panel.has(name)) continue;
    const [, y] = widgets.get(name).abs;
    const [, h] = field(child, 'size') ? value(field(child, 'size')) : [0, 0];
    assert(y + h <= rules.y + 1e-9, `${name} reaches into the rules panel`);
  }
  assert(top('GameRulesTitle') >= map.y + map.h && top('GameRulesTitle') + height('GameRulesTitle') <= rules.y + 1e-9, 'the title is not between the panels');
  // The map block: the image and the column beside it, all inside the map frame.
  const image = widgets.get('artMapImage');
  const imageSize = value(field(image.node, 'size'));
  for (const name of ['txtLblMapSize', 'txtMapSize', 'txtLblMaxPlayers', 'txtMapMaxPlayers', 'btnInstructions']) {
    const [x, y] = widgets.get(name).abs;
    const [w, h] = value(field(widgets.get(name).node, 'size'));
    assert(x >= image.abs[0] + imageSize[0], `${name} overlaps the map image`);
    assert(x + w <= map.x + map.w + 1e-9 && y >= map.y && y + h <= map.y + map.h + 1e-9, `${name} leaves the map frame`);
  }
  assert(image.abs[1] + imageSize[1] <= map.y + map.h + 1e-9, 'the map image leaves its frame');
  // Each dropdown's arrow: its button (btn_<combo>) runs from its x to the combo's right edge.
  const arrowOf = row => {
    const combo = widgets.get(`cbo${row}`);
    const [w, h] = value(field(combo.node, 'size'));
    let button = null;
    (function find(node) {
      if (button || !node || typeof node !== 'object') return;
      if (node.type === 'TableConstructorExpression' && field(node, 'name')?.value === `btn_cbo${row}`) { button = node; return; }
      for (const item of Object.values(node)) if (item && typeof item === 'object') find(item);
    })(combo.node);
    assert(button, `cbo${row} has no button`);
    const [bx] = value(field(button, 'position'));
    return {widget: `cbo${row}`, arrow: [round(combo.abs[0] + bx + (w - bx) / 2), round(combo.abs[1] + h / 2)]};
  };
  const arrows = setOf(ROW_ORDER).filter(row => row !== 'OptionWeather').map(arrowOf);
  const stonewall = SECOND_ORDER.map(row => arrowOf(`Option${row}`));
  return {rows: rows.length, rulesTop: rules.y, rulesBottom: rules.y + rules.h, mapBottom: map.y + map.h, image: imageSize, arrows, stonewall};
}

function report(facts) {
  return JSON.stringify({
    note: 'Written by scripts/build-lobby-screens.js: the lobby\'s dropdowns from the top (the ordinary lobby\'s, then a Stonewall map\'s in the same places), each with the point of its arrow in fractions of the window\'s client area (the screen stretches to the window). Read by scripts/run-runtime-test.py --lobby.',
    screen: 'art/ui/screens/onlinegamesetup.screen',
    dropdowns: facts.arrows,
    stonewall_dropdowns: facts.stonewall,
  }, null, 2) + '\n';
}

function main(argv) {
  const source = fs.readFileSync(ORIGINAL, 'latin1');
  const result = build(source);
  const facts = verify(result);
  if (argv.includes('--check')) {
    const current = fs.existsSync(TARGET) ? fs.readFileSync(TARGET, 'latin1') : null;
    const currentReport = fs.existsSync(REPORT) ? fs.readFileSync(REPORT, 'utf8') : null;
    if (current !== result.output || currentReport !== report(facts)) {
      console.error(`${path.relative(kit, TARGET)} or ${path.relative(kit, REPORT)} differs from the build: run without --check`);
      return 1;
    }
    console.log(`${path.relative(kit, TARGET)} matches the build`);
    return 0;
  }
  fs.mkdirSync(path.dirname(TARGET), {recursive: true});
  fs.writeFileSync(TARGET, result.output, 'latin1');
  fs.writeFileSync(REPORT, report(facts));
  console.log(`Wrote ${path.relative(kit, TARGET)}: ${facts.rows} rows, rules panel ${facts.rulesTop.toFixed(4)} to ${facts.rulesBottom.toFixed(4)}, map frame to ${facts.mapBottom.toFixed(4)}, map image ${facts.image.map(v => v.toFixed(4)).join(' x ')}`);
  return 0;
}

if (require.main === module) process.exitCode = main(process.argv.slice(2));
module.exports = {build, verify, layout, index, ORIGINAL, TARGET};
