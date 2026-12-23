'use strict';
// No reference of Hedgefire may resolve only to Blitzkrieg: the mod must run on a game where Blitzkrieg is
// not installed (docs/blitzkrieg-architecture.md, "Copying from Blitzkrieg", step 6). Headless; changes
// nothing.
//
//   node scripts/check-blitzkrieg-references.js
//
// What it reads:
// - Attribute references: every string value of every RGD file of the mod's attribute source that names
//   an attribute file (*.lua), and every blueprint path in the mod's SCAR and AI scripts. Each must be in
//   the mod source or in the stock attributes (reference/vanilla: the AttribArchive the module mounts).
// - Art and sound names: every other string value of those RGD files, and every printable string of the
//   mod's blueprints (.abp, their model lists resolved from their own folder), models (.rgo, .rgm, whose
//   textures, effects and sounds they name), sounds (.bsc, whose samples they name) and actions (.action,
//   whose effects, sounds and called actions they name), tried as the paths the game looks such names up
//   at: the name itself and the name under art/, art/ui/, art/ui/ingame/, art/models/, art/fx/,
//   art/actions/, art/decals/, art/textures/, sound/ and sound/wav/, with any extension. A unit or
//   vehicle icon also stands for the world symbol and the portrait the game derives from it
//   (symbols/<name>_symbol, portraits/<name>_portrait).
// A name is a reference when one of those paths exists somewhere. It passes when one exists in the mod
// (workspace/Hedgefire) or in what Hedgefire.module mounts from the stock game (its data folders and
// archives, maps aside); it fails when its paths exist only in Blitzkrieg (reference/blitzkrieg for
// attributes, Blitzkrieg's archives for art), also when the stock file of the same path names it too: the
// stock game's own missing file, which Blitzkrieg happens to add (the US command platoon's icon), is
// listed as stock_own and copied like the others. Names that exist nowhere are not references (plan names, engine names, state
// names) and are only counted.
// - Registered names: a unit type, a shared timer, a construction or a hold type is known to the engine only by a file of that name
//   in its registry folder (type_unit_class, shared_timers, ...); a name only Blitzkrieg registers picks no target and shares no timer.
// - Texts: a string's number that neither the stock game's files nor Hedgefire's hold, but Blitzkrieg's do, shows as the bare number ("$18010323 No
//   Range" on the M10's lock and seven others, until 2026-12-23).
// - Munition actions: the hit and deflect actions the engine plays where a mod weapon's round lands,
//   whose names it builds from the weapon's fx_munition_name (see "Munitions" below). Each one Blitzkrieg
//   holds for such a munition must be in the mod or in the stock archives too.
// Without Blitzkrieg installed its archives cannot be listed, so an art name only they hold counts as
// existing nowhere; the output says which case ran.
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const crypto = require('node:crypto');
const lib = require('./lib/rgd-edit');
const {readUcs} = require('./lib/blitzkrieg-copy');

const GAME = path.resolve(lib.kit, '..');
const MOD_DATA = path.join(lib.kit, 'workspace/Hedgefire/Data');
const MODULE = path.join(GAME, 'Hedgefire.module');
const BLITZKRIEG_ATTRIB = ['reference/blitzkrieg/patch/Data/attrib', 'reference/blitzkrieg/base/Data/attrib'].map(p => path.join(lib.kit, p));
const BLITZKRIEG_ARCHIVES = path.join(GAME, 'Blitzkrieg/Archives');
const ROOTS = ['', 'art/', 'art/ui/', 'art/ui/ingame/', 'art/models/', 'art/fx/', 'art/actions/', 'art/decals/', 'art/textures/', 'sound/', 'sound/wav/'];
const ATTRIBUTE_FOLDERS = /^(abilities|ebps|sbps|slot_item|upgrade|weapon|critical|commander_tree|tuning|racebps|stance|ability_type|camouflage_stance_type|critical_type|damage|bags)\//;

// A path as the game compares them: lower case, forward slashes, no "data:" drive, no doubled slashes.
const norm = name => name.replace(/^data:/i, '').replace(/[\\/]+/g, '/').replace(/^\//, '').toLowerCase();
const stem = file => file.replace(/\.[^./]+$/, '');

// The files of an SGA version 4 archive, from its table of contents only (as scripts/inspect-ui-assets.py
// reads it), so a 1 GB archive costs a few megabytes.
function archiveFiles(file) {
  const fd = fs.openSync(file, 'r');
  try {
    const header = Buffer.alloc(184);
    fs.readSync(fd, header, 0, 184, 0);
    assert(header.toString('latin1', 0, 8) === '_ARCHIVE' && header.readUInt32LE(8) === 4, `${file}: not an SGA version 4 archive`);
    const data = Buffer.alloc(header.readUInt32LE(172));
    fs.readSync(fd, data, 0, data.length, 184);
    const digest = crypto.createHash('md5').update('DFC9AF62-FC1B-4180-BC27-11CCE87D3EFF').update(data).digest();
    assert(digest.equals(header.subarray(156, 172)), `${file}: table of contents checksum mismatch`);
    const [dirs, dirCount, files, fileCount, strings] = [data.readUInt32LE(6), data.readUInt16LE(10), data.readUInt32LE(12), data.readUInt16LE(16), data.readUInt32LE(18)];
    const string = offset => data.toString('utf8', strings + offset, data.indexOf(0, strings + offset));
    const parents = new Map();
    for (let i = 0; i < dirCount; i++) {
      const at = dirs + i * 12;
      for (let j = data.readUInt16LE(at + 8); j < data.readUInt16LE(at + 10); j++) parents.set(j, string(data.readUInt32LE(at)));
    }
    return Array.from({length: fileCount}, (_, i) => norm([parents.get(i), string(data.readUInt32LE(files + i * 22))].filter(Boolean).join('/')));
  } finally {
    fs.closeSync(fd);
  }
}

const filesUnder = root => fs.existsSync(root) ? fs.readdirSync(root, {recursive: true, withFileTypes: true})
  .filter(entry => entry.isFile()).map(entry => norm(path.relative(root, path.join(entry.parentPath, entry.name)))) : [];

// A set of paths, and of the same paths without their extensions.
class Place {
  constructor(name) { this.name = name; this.paths = new Set(); this.stems = new Set(); this.sources = []; }
  add(source, files) {
    this.sources.push(source);
    for (const file of files) { this.paths.add(file); this.stems.add(stem(file)); }
  }
  // The first of `candidates` (paths, or stems when `anyExtension`) this place holds.
  find(candidates, anyExtension) { return candidates.find(c => (anyExtension ? this.stems : this.paths).has(c)); }
}

// --- Where art may come from: the mod, what the module mounts from the stock game, Blitzkrieg ----------
function mounted() {
  const folders = [], archives = [];
  let section = '';
  for (const line of fs.readFileSync(MODULE, 'latin1').split(/\r?\n/)) {
    const header = /^\[(.+)\]/.exec(line.trim());
    if (header) { section = header[1].toLowerCase(); continue; }
    const value = /^(folder(?:\.\d+)?|archive\.\d+)\s*=\s*(.+)$/i.exec(line.trim());
    if (!value || !section.startsWith('data:')) continue;
    const relative = value[2].trim();
    if (/^hedgefire\\/i.test(relative) || /\\maps\\/i.test(relative)) continue;  // the mod's own folder; maps hold no art the mod names
    (value[1].toLowerCase().startsWith('archive') ? archives : folders).push(relative);
  }
  return {folders, archives};
}

const mod = new Place('mod');
mod.add('workspace/Hedgefire/Data', filesUnder(MOD_DATA));
const stock = new Place('stock');
const {folders, archives} = mounted();
for (const relative of archives) {
  const file = path.join(GAME, `${relative.replaceAll('\\', '/')}.sga`);
  if (fs.existsSync(file)) stock.add(relative, archiveFiles(file));
}
for (const relative of folders) stock.add(relative, filesUnder(path.join(GAME, relative.replaceAll('\\', '/'))));
const blitzkrieg = new Place('blitzkrieg');
const blitzkriegInstalled = fs.existsSync(BLITZKRIEG_ARCHIVES);
if (blitzkriegInstalled) {
  for (const name of fs.readdirSync(BLITZKRIEG_ARCHIVES).filter(n => n.toLowerCase().endsWith('.sga'))) {
    blitzkrieg.add(`Blitzkrieg/Archives/${name}`, archiveFiles(path.join(BLITZKRIEG_ARCHIVES, name)));
  }
}

// --- Attribute files ------------------------------------------------------------------------------------
const attribFiles = root => new Set(filesUnder(root).filter(file => file.endsWith('.rgd')));
const modAttrib = attribFiles(lib.source);
const stockAttrib = attribFiles(lib.vanilla);
const blitzkriegAttrib = new Set(BLITZKRIEG_ATTRIB.flatMap(root => [...attribFiles(root)]));

const failures = [];
const inherited = new Set();
const counts = {attribute: {mod: 0, stock: 0, blitzkrieg_only: 0, stock_own: 0, nowhere: 0},
  art: {mod: 0, stock: 0, blitzkrieg_only: 0, stock_own: 0, nowhere: 0}};
const nowhere = {attribute: new Set()};

// A name only Blitzkrieg holds: a failure, or the stock file's own missing reference (`stockNames`).
function blitzkriegOnly(kind, from, value, found, stockNames) {
  if (stockNames.has(value)) { counts[kind].stock_own++; inherited.add(`${from}: ${value} (as in the stock file; only Blitzkrieg holds ${found})`); }
  else { counts[kind].blitzkrieg_only++; failures.push(`${from}: ${value} resolves only to Blitzkrieg (${found})`); }
}

function attribute(from, value, stockNames = new Set()) {
  const file = norm(value).replace(/\.lua$/, '') + '.rgd';
  if (modAttrib.has(file)) counts.attribute.mod++;
  else if (stockAttrib.has(file)) counts.attribute.stock++;
  else if (blitzkriegAttrib.has(file)) blitzkriegOnly('attribute', from, value, `attrib/${file}`, stockNames);
  else { counts.attribute.nowhere++; nowhere.attribute.add(file); }
}

// An art or sound name: the paths it may stand for, then where the first of them is. A blueprint's entry
// (`base`, its folder) stands for one path only, relative to that folder.
function art(from, value, base = null, stockNames = new Set()) {
  const name = norm(value);
  if (name.length < 4 || name.length > 260 || /[\r\n\t]/.test(name)) return;  // paths may hold spaces ("g43 sniper rifle")
  const hasExtension = /\.[a-z0-9]{2,4}$/.test(name);
  const candidates = base ? [path.posix.normalize(path.posix.join(base, name))] : ROOTS.map(root => root + name);
  const where = place => place.find(candidates, false) || (!hasExtension && place.find(candidates, true));
  if (where(mod)) counts.art.mod++;
  else if (where(stock)) counts.art.stock++;
  else if (where(blitzkrieg)) blitzkriegOnly('art', from, value, where(blitzkrieg), stockNames);
  else counts.art.nowhere++;
}

// The string values of an RGD file's data.
function stringValues(data, visit) {
  (function walk(table) {
    for (const entry of table.entries ?? []) {
      if (entry.value?.entries) walk(entry.value);
      else if (typeof entry.value === 'string' && entry.value !== '' && entry.name !== '$REF') visit(entry.value);  // $REF names a tool template
    }
  })(data);
}

// A unit or vehicle icon (art/ui/ingame/units/..., vehicles/...) also names the world symbol and the
// portrait the game derives from it (symbols/<name>_symbol, portraits/<name>_portrait): the copied M3
// gun showed "BAD UI" above it when only its icon was copied (run 20261206T141949Z). A stock icon's are
// the stock game's own: what it lacks of them (the Pak 38's portrait, which only Blitzkrieg adds), its own
// units lack too.
const ICON_FAMILY = /^(units|vehicles)[\\/](?:.*[\\/])?([^\\/]+)$/i;
const derived = value => {
  const family = ICON_FAMILY.exec(value);
  if (!family) return [];
  const name = norm(value);
  if (stock.find(ROOTS.map(root => root + name), true)) return [];
  return [`symbols\\${family[2]}_symbol`, `portraits\\${family[2]}_portrait`];
};

const REGISTRIES = [[/^unit_type\d*$/, 'type_unit_class'], [/^shared_timer$/, 'shared_timers'], [/^construction_type$/, 'type_construction'], [/^hold_type$/, 'type_holdable']];
counts.registered = {mod: 0, stock: 0, blitzkrieg_only: 0, nowhere: 0};
function registeredNames(from, table) {
  for (const entry of table.entries ?? []) {
    if (entry.value?.entries) { registeredNames(from, entry.value); continue; }
    const folder = typeof entry.value === 'string' && entry.value && !/[\\.]/.test(entry.value) && REGISTRIES.find(([field]) => field.test(entry.name))?.[1];
    if (!folder) continue;
    const file = `${folder}/${entry.value.toLowerCase()}.rgd`;
    if (modAttrib.has(file)) counts.registered.mod++;
    else if (stockAttrib.has(file)) counts.registered.stock++;
    else if (blitzkriegAttrib.has(file)) { counts.registered.blitzkrieg_only++; failures.push(`${from}: ${entry.name} ${entry.value} is registered only by Blitzkrieg (${file}): config/blitzkrieg-copies.json registered_names`); }
    else counts.registered.nowhere++;
  }
}

const textsOf = folder => new Map((fs.existsSync(folder) ? fs.readdirSync(folder) : []).filter(name => /\.ucs$/i.test(name)).flatMap(name => [...readUcs(path.join(folder, name))]));
const TEXTS = {mod: textsOf(path.join(lib.kit, 'workspace/Hedgefire/Locale/English')), stock: textsOf(path.join(GAME, 'CoH/Engine/Locale/English')), blitzkrieg: textsOf(path.join(GAME, 'Blitzkrieg/Locale/English'))};
const TEXT_FIELD = /(screen_name|ui_name|_txt|_text)$/;
counts.texts = {mod: 0, stock: 0, blitzkrieg_only: 0, nowhere: 0};
function textNumbers(from, table) {
  for (const {name, value} of table.entries ?? []) {
    if (value?.entries) { textNumbers(from, value); continue; }
    if (typeof value !== 'number' || value <= 0 || !TEXT_FIELD.test(name)) continue;
    if (TEXTS.mod.has(value)) counts.texts.mod++;
    else if (TEXTS.stock.has(value)) counts.texts.stock++;
    else if (TEXTS.blitzkrieg.has(value)) { counts.texts.blitzkrieg_only++; failures.push(`${from}: ${name} ${value} is a text of Blitzkrieg's alone ("${TEXTS.blitzkrieg.get(value)}"): config/company-commanders.json stock_texts`); }
    else counts.texts.nowhere++;
  }
}

// RGD files: every string value.
for (const file of modAttrib) {
  const data = lib.parse(fs.readFileSync(path.join(lib.source, file))).gameData;
  const stockNames = new Set();
  if (stockAttrib.has(file)) stringValues(lib.parse(lib.readVanilla(file)).gameData, value => { stockNames.add(value); derived(value).forEach(name => stockNames.add(name)); });
  const from = `attrib/${file}`;
  registeredNames(from, data);
  textNumbers(from, data);
  stringValues(data, value => {
    if (/\.lua$/i.test(value)) return attribute(from, value, stockNames);
    // An attribute file named by its binary file's extension, which no stock file does (none of the
    // stock entity blueprints, 2026-12-10): Blitzkrieg's .50 cal jeep named its machine gun so, and its
    // copy stood unarmed; the name it means is the .lua one (config name fixes).
    if (/\.rgd$/i.test(value) && ATTRIBUTE_FOLDERS.test(norm(value))) {
      failures.push(`${from}: ${value} names an attribute file by its binary extension; the game's names end in .lua`);
      return;
    }
    // An entity, squad, weapon, slot item or critical named without its extension where the file exists:
    // Blitzkrieg's 251 with the Panzerbüchse 41 named its entity so, and the inventory read no entity for it
    // (2026-12-10; config name fixes). Not abilities or upgrades, whose folder names icons share.
    const bare = norm(value);
    if (/^(ebps|sbps|weapon|slot_item|critical|racebps)\//.test(bare) && !/\.[a-z0-9]{2,4}$/.test(bare) && !stockNames.has(value)
      && [modAttrib, stockAttrib, blitzkriegAttrib].some(files => files.has(`${bare}.rgd`))) {
      failures.push(`${from}: ${value} names an attribute file without its extension; the game's names end in .lua`);
      return;
    }
    art(from, value, null, stockNames);
    for (const name of derived(value)) art(from, name, null, stockNames);
  });
}

// SCAR and AI scripts: the blueprint paths they name ("sbps/races/...", with \ or /, with or without .lua).
const scripts = [...mod.paths].filter(file => /\.(scar|ai|lua)$/.test(file));
for (const file of scripts) {
  const text = fs.readFileSync(path.join(MOD_DATA, file), 'latin1');
  for (const [, value] of text.matchAll(/"([A-Za-z0-9_\\/ .-]+)"/g)) {
    if (ATTRIBUTE_FOLDERS.test(norm(value))) attribute(file, value);
  }
}

// Art and sound files: their printable strings; a blueprint's model list is relative to its folder.
for (const file of [...mod.paths].filter(f => /\.(abp|rgo|rgm|bsc|action)$/.test(f))) {
  const data = fs.readFileSync(path.join(MOD_DATA, file));
  if (file.endsWith('.abp')) {
    const entries = [...data.toString('latin1').replace(/--[^\n]*/g, '').matchAll(/"((?:[^"\\]|\\.)*)"/g)].map(m => m[1].replace(/\\(.)/g, '$1'));
    for (const value of new Set(entries)) art(file, value, path.posix.dirname(file));
  } else {
    for (const value of new Set([...data.toString('latin1').matchAll(/[\x20-\x7e]{4,}/g)].map(m => m[0]))) art(file, value);
  }
}

// Munitions: where a weapon's round lands, the engine plays art/actions/weapons/<event>_<munition>_<surface>
// .action (the event hit or deflect, the surface the fx_material_name of what was hit, or the terrain's),
// a name no file holds: it is built from the weapon's fx_munition_name. An action of a mod weapon's
// munition that only Blitzkrieg holds plays nothing without it: the US 81 mm mortar's mortar_heavy landed
// with neither effect nor sound (the owner's scene of 2026-12-07) until scripts/copy-blitzkrieg-art.py
// copied them (config art.munitions). The surfaces are the ones the stock rain hits
// (art/actions/terrain/weather/hit_rain_<surface>.action): the hit materials' fx_material_name values and
// the terrain's own stonebridge. An action file's munition is its name without the event and the
// longest surface it ends with (deflect_shell_artillery_heavy_dirt is shell_artillery_heavy's, which no
// weapon fires, not shell_artillery's). Munitions with no action anywhere are only counted.
const HIT_ACTION = /^art\/actions\/weapons\/(?:hit|deflect)_(.+)\.action$/;
const SURFACES = [...stock.paths].map(file => /^art\/actions\/terrain\/weather\/hit_rain_(.+)\.action$/.exec(file)?.[1])
  .filter(Boolean).sort((a, b) => b.length - a.length);
assert(SURFACES.includes('dirt') && SURFACES.includes('stonebridge'), 'the stock rain actions name no surfaces: the stock archives were not read');
const fxMunition = buffer => {
  const bag = lib.parse(buffer).gameData.entries.find(entry => entry.name === 'weapon_bag')?.value;
  const name = bag?.entries?.find(entry => entry.name === 'fx_munition_name')?.value;
  return typeof name === 'string' && name ? name.toLowerCase() : null;
};
const modMunitions = new Map();  // munition -> the mod's weapon files that fire it
for (const file of [...modAttrib].filter(f => f.startsWith('weapon/'))) {
  const munition = fxMunition(fs.readFileSync(path.join(lib.source, file)));
  if (munition) modMunitions.set(munition, [...(modMunitions.get(munition) ?? []), file]);
}
// A place's weapon actions, by munition: munition -> its action files there.
function munitionActions(place) {
  const actions = new Map();
  for (const file of place.paths) {
    const rest = HIT_ACTION.exec(file)?.[1];
    const surface = rest && SURFACES.find(name => rest.endsWith(`_${name}`));
    if (!surface) continue;
    const munition = rest.slice(0, -surface.length - 1);
    actions.set(munition, [...(actions.get(munition) ?? []), file]);
  }
  return actions;
}
const [modActions, stockActions, blitzkriegActions] = [mod, stock, blitzkrieg].map(munitionActions);
counts.munition = {mod: 0, stock: 0, blitzkrieg_only: 0, stock_own: 0, nowhere: 0};
const munitionNowhere = [];
for (const [munition, weapons] of [...modMunitions].sort(([a], [b]) => a.localeCompare(b))) {
  const held = new Set([...(modActions.get(munition) ?? []), ...(stockActions.get(munition) ?? [])]);
  const missing = (blitzkriegActions.get(munition) ?? []).filter(file => !held.has(file));
  // The stock game's own lack: every weapon firing it is a stock weapon of the same path and munition.
  const stockOwn = weapons.every(file => stockAttrib.has(file) && fxMunition(lib.readVanilla(file)) === munition);
  if (missing.length && stockOwn) { counts.munition.stock_own++; inherited.add(`${weapons[0]}: munition ${munition} (as in the stock file; only Blitzkrieg holds ${missing.length} of its actions)`); }
  else if (missing.length) {
    counts.munition.blitzkrieg_only++;
    failures.push(`${weapons.join(', ')}: munition ${munition} has ${missing.length} actions only Blitzkrieg holds (${missing.slice(0, 2).join(', ')}, ...)`);
  } else if (modActions.has(munition)) counts.munition.mod++;
  else if (stockActions.has(munition)) counts.munition.stock++;
  else { counts.munition.nowhere++; munitionNowhere.push(munition); }
}

// AI functions: every tactic demand and target or tactic filter a mod attribute file names must be
// defined by an AI script of the stock game or the mod (Data/ai): the AI calls it by name, and one it lacks
// stops that AI player's scripts ("Fatal AI Error"; scripts/build-blitzkrieg-ai.js copies Blitzkrieg's). A
// stock attribute file's name is no exception: the stock data names TacticFilter_TrivialReject, which no
// stock script defines, on squads the AI never asks it for, and a squad made able to pick up made the AI
// ask (docs/squad-weapons.md, "The AI's pick-up tactic").
{
  const aiNames = require('./lib/ai-names');
  const defined = new Set([...aiNames.functionsOf(aiNames.archiveScripts([aiNames.STOCK_ARCHIVE])).keys(),
    ...aiNames.functionsOf(aiNames.ownScripts()).keys()]);
  counts.ai_function = {defined: 0, undefined: 0};
  for (const [name, users] of aiNames.namesIn(lib.source)) {
    if (defined.has(name)) counts.ai_function.defined++;
    else {
      counts.ai_function.undefined++;
      failures.push(`${users.slice(0, 3).join(', ')}${users.length > 3 ? ` (+${users.length - 3})` : ''}: AI function ${name} is defined by no AI script of the mod or the stock game (scripts/build-blitzkrieg-ai.js --write copies Blitzkrieg's; one Blitzkrieg lacks too goes in Data/ai/hedgefire_tactics.ai)`);
    }
  }
}

// A name of the stock game's own that no stock archive holds shows BAD UI in the stock game too (the US
// command squad's icon, owner's report, 2026-12-16): Blitzkrieg's file is copied like any other.
for (const entry of inherited) failures.push(`${entry}: copy it (config/blitzkrieg-copies.json art)`);

const result = {
  ok: failures.length === 0,
  design: 'docs/blitzkrieg-architecture.md (Copying from Blitzkrieg, step 6)',
  sources: {
    mod: `workspace/Hedgefire (${mod.paths.size} art files, ${modAttrib.size} attribute files)`,
    stock: `${stock.sources.length} mounted archives and folders (${stock.paths.size} files), reference/vanilla (${stockAttrib.size} attribute files)`,
    blitzkrieg: blitzkriegInstalled ? `${blitzkrieg.sources.length} archives (${blitzkrieg.paths.size} files), reference/blitzkrieg (${blitzkriegAttrib.size} attribute files)`
      : 'archives not installed: an art name only they hold counts as nowhere; reference/blitzkrieg attributes checked',
  },
  references: counts,
  attribute_nowhere: [...nowhere.attribute].sort().slice(0, 20),
  munition_nowhere: munitionNowhere,
  stock_own: [...inherited].sort(),
  failures,
};
console.log(JSON.stringify(result, null, 1));
process.exit(result.ok ? 0 : 1);
