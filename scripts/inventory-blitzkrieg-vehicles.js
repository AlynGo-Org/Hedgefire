'use strict';
// Blitzkrieg's vehicles for Hedgefire (docs/blitzkrieg-vehicles.md, "Design (2026-12-09)", item 1): the
// squads each of Blitzkrieg's production buildings makes that Hedgefire's version of the building lacks,
// with each squad's cell, page and gates, and the research the gates name with the building that sells
// it. Reads local/reference/blitzkrieg (the patch layer over the base) against the stock buildings (the mod
// source's carry this feature's layer, scripts/lib/blitzkrieg-vehicles.js) and writes the `inventory`,
// `research_elsewhere`, `rewards` and `panel_cells` (Blitzkrieg's command cell of each research and
// submenu toggle the layout places) of config/blitzkrieg-vehicles.json; the hand-set parts of that file
// (`buildings`, `commander_node_pattern`, `references`, `research_more`) are read and
// checked, never written.
//
//   node scripts/inventory-blitzkrieg-vehicles.js           write the inventory
//   node scripts/inventory-blitzkrieg-vehicles.js --check   verify it matches the reference data
//
// Out: towed guns (a squad whose loadout names a team weapon: row 2 of the requests of 2026-12-07 placed
// them), infantry (a squad whose first loadout entity is no vehicle: Blitzkrieg's British trucks list eight
// infantry squads; row 5 is vehicles) but the Tank Commanders of config crew_squads (docs/tank-commander.md), whom
// a building of config buildings marked `crew_only` gives alone, and a squad the building already makes in Hedgefire. Every path is
// lower case, as the building layer compares them (Blitzkrieg spells some in mixed case: C15TA_...).
// A stock squad Blitzkrieg makes in a building is placed as the stock file when Blitzkrieg's version of it
// requires what the stock file does (but for its page mark and the structure config stock_requirements
// adds); otherwise Blitzkrieg's version is copied under the stock prefix, as Blitzkrieg's own `_build`
// squads copy stock vehicles, so the stock squad keeps its stock role (the British Staghound its reward,
// the AVRE its call-in): `from` is Blitzkrieg's path, `file` the copy's. So is one another stock building
// makes at another cell than Blitzkrieg's here, as one file holds one cell (the Wehrmacht motorcycle).
// A building of config added_submenus gets that submenu toggle though Blitzkrieg's has none, and its
// Blitzkrieg squads the main page (the building layer puts its own squads on the submenu). Loadouts are read
// through config name_fixes, as the copier reads every name. A squad of config squad_buildings stands in the buildings it names
// instead of Blitzkrieg's; a stock squad of config blitzkrieg_squads (a campaign's) is copied from Blitzkrieg; config squad_cells and squad_pages give a squad a cell and a page other than Blitzkrieg's, button_cells a
// submenu toggle.
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const lib = require('./lib/rgd-edit');
const {sameUpgrade} = require('./lib/blitzkrieg-copy');
const companyCommanders = require('./lib/company-commanders');

const check = process.argv.includes('--check');
const CONFIG = path.join(lib.kit, 'config/blitzkrieg-vehicles.json');
const config = JSON.parse(fs.readFileSync(CONFIG, 'utf8'));
const COPIES = JSON.parse(fs.readFileSync(path.join(lib.kit, 'config/blitzkrieg-copies.json'), 'utf8'));
const BK_LAYERS = ['patch', 'base'].map(layer => path.join(lib.places.reference, 'blitzkrieg', layer, 'Data/attrib'));
const SUBMENU = /submen/i;
const get = (table, name) => table?.entries?.find(entry => entry.name === name)?.value;
const tables = table => (table?.entries ?? []).filter(entry => entry.value?.entries);
const toRelative = ref => ref.replaceAll('\\', '/').replace(/\.lua$/, '.rgd').toLowerCase();
const short = ref => path.posix.basename(toRelative(ref), '.rgd');

const bkFile = relative => BK_LAYERS.map(layer => path.join(layer, relative)).find(file => fs.existsSync(file)) ?? null;
const bkData = relative => { const file = bkFile(relative); return file ? lib.parse(fs.readFileSync(file)).gameData : null; };
const stockHas = relative => fs.existsSync(path.join(lib.vanilla, relative));
// Hedgefire's version of a file: the mod source's, else stock.
const ownData = relative => {
  const own = path.join(lib.source, relative);
  if (fs.existsSync(own)) return lib.parse(fs.readFileSync(own)).gameData;
  return stockHas(relative) ? lib.parse(lib.readVanilla(relative)).gameData : null;
};
// Blitzkrieg's file where it has one, else Hedgefire's (a stock squad Blitzkrieg lists unchanged).
const anyData = relative => bkData(relative) ?? ownData(relative);

const listed = data => (get(get(data, 'spawner_ext'), 'squad_table')?.entries ?? [])
  .filter(entry => typeof entry.value === 'string' && entry.value.endsWith('.lua')).map(entry => toRelative(entry.value));
const upgradesOf = data => tables(get(data, 'upgrade_ext')).flatMap(table => table.value.entries)
  .filter(entry => typeof entry.value === 'string' && entry.value.endsWith('.lua')).map(entry => toRelative(entry.value));
const abilitiesOf = data => (get(get(data, 'ability_ext'), 'abilities')?.entries ?? [])
  .filter(entry => typeof entry.value === 'string' && entry.value.endsWith('.lua')).map(entry => toRelative(entry.value));

// Names Blitzkrieg gives that no file answers, read as the file each means (config name_fixes, which the
// copier applies too): the 251 with the Panzerbüchse 41 names its entity without the extension.
const NAME_FIXES = new Map(Object.entries(config.name_fixes ?? {}).map(([wrong, meant]) => [wrong.toLowerCase(), meant]));
const fixed = ref => NAME_FIXES.get(ref.toLowerCase()) ?? ref;
// Whether a squad's loadout names a team weapon (a towed gun's squad).
const loadout = squad => tables(get(get(squad, 'squad_loadout_ext'), 'unit_list'))
  .map(row => get(get(row.value, 'type'), 'type')).filter(Boolean).map(ref => toRelative(fixed(ref)));
const towed = squad => loadout(squad).some(entity => get(anyData(entity), 'team_weapon_ext'));
// Whether a squad is a vehicle: its first loadout entity's unit types name `vehicle` (no infantry entity's
// does, read 2026-12-10).
const isVehicle = squad => (get(get(anyData(loadout(squad)[0] ?? ''), 'type_ext'), 'unit_type_list')?.entries ?? [])
  .some(entry => entry.value === 'vehicle');

// A squad's requirement nodes as text, field by field (nested ones inside their parent), for comparing
// Blitzkrieg's version of a stock squad with the stock file: without required_none, the page mark and the
// structure `leave` names (config stock_requirements, which the building layer adds).
function requirementText(table, leave) {
  const text = node => `${node.reference}{${(node.entries ?? []).filter(entry => entry.name !== 'ui_name')
    .map(entry => `${entry.name}=${entry.value?.entries ? text(entry.value) : typeof entry.value === 'string' ? toRelative(entry.value) : entry.value}`)
    .sort().join(',')}}`;
  return tables(table).map(entry => entry.value).filter(node => {
    const kind = short(node.reference ?? '');
    if (kind === 'required_none') return false;
    if (kind === 'required_entity_upgrade' && SUBMENU.test(toRelative(get(node, 'upgrade_name') ?? ''))) return false;
    return !(kind === 'required_structure' && toRelative(get(node, 'structure_name') ?? '') === leave);
  }).map(text).sort();
}
const requirementsAlike = relative => {
  const table = data => get(get(data, 'squad_requirement_ext'), 'requirement_table');
  const leave = config.stock_requirements?.[relative]?.structure ?? null;
  return JSON.stringify(requirementText(table(bkData(relative)), leave))
    === JSON.stringify(requirementText(table(lib.parse(lib.readVanilla(relative)).gameData), leave));
};
// Where a copy of a stock path goes (scripts/lib/blitzkrieg-source.js copyPath).
const copyPath = relative => path.posix.join(path.posix.dirname(relative), COPIES.stock_prefix + path.posix.basename(relative));
// The stock entities whose production lists name a squad. One squad file holds one cell
// (squad_ui_ext.ui_group_position): a stock squad Blitzkrieg makes in a building at another cell than the one
// another stock building makes it at is copied, so the stock squad keeps its cell there (the Wehrmacht
// motorcycle and Schwimmwagen: the stock Quarters' at cell 1, Blitzkrieg's HQ's at 2, where they would have
// stood on the Quarters' Volksgrenadiers).
let stockEntities = null;
function stockMakers(squad) {
  if (!stockEntities) {
    const root = path.join(lib.vanilla, 'ebps');
    stockEntities = fs.readdirSync(root, {recursive: true}).filter(file => file.endsWith('.rgd'))
      .map(file => ({relative: `ebps/${file.replaceAll('\\', '/')}`.toLowerCase(), buffer: fs.readFileSync(path.join(root, file))}))
      .map(entry => ({...entry, text: entry.buffer.toString('latin1').toLowerCase()}));
  }
  const name = path.posix.basename(squad, '.rgd');
  return stockEntities.filter(entry => entry.text.includes(name) && listed(lib.parse(entry.buffer).gameData).includes(squad))
    .map(entry => entry.relative);
}
const cellOf = data => get(get(data, 'squad_ui_ext'), 'ui_group_position');
const elsewhereAtAnotherCell = (relative, building, cell) =>
  cellOf(lib.parse(lib.readVanilla(relative)).gameData) !== cell && stockMakers(relative).some(maker => maker !== building);

// A squad's gates: every requirement but required_none, with the upgrade it names and its reason.
function gatesOf(squad) {
  const out = [];
  for (const entry of tables(get(get(squad, 'squad_requirement_ext'), 'requirement_table'))) {
    const node = entry.value;
    const kind = short(node.reference ?? '');
    if (kind === 'required_none') continue;
    const upgrade = get(node, 'upgrade_name');
    out.push({kind, ...(upgrade ? {upgrade: toRelative(upgrade)} : {}), present: get(node, 'is_present') !== false, reason: get(node, 'reason')});
  }
  return out.sort((a, b) => `${a.kind}${a.upgrade}`.localeCompare(`${b.kind}${b.upgrade}`));
}
const pageOf = gates => {
  const marker = gates.find(gate => gate.kind === 'required_entity_upgrade' && SUBMENU.test(gate.upgrade ?? '') && /display/.test(gate.reason ?? ''));
  return marker ? (marker.present ? 'sub' : 'main') : 'both';
};

// Every node of Blitzkrieg's commander trees a squad's requirements name, nested ones included (config
// commander_node_pattern, which the vehicles build reads too). Blitzkrieg gives its own nodes the stock
// nodes' names too (its allied_armor_00 is "Research: M4A3(76)W Sherman", the stock one "Raid"), so a node
// counts whether or not a stock file has its name.
const TREE_NODE = new RegExp(config.commander_node_pattern);
// A node Blitzkrieg keeps as the stock one (the same screen name: its royal_engineers_11) is Hedgefire's
// state and needs no doctrine (scripts/lib/blitzkrieg-copy.js sameUpgrade); so is every node of an army whose trees
// are built (scripts/lib/company-commanders.js).
const stockNode = relative => companyCommanders.nodeArmy(relative) !== null || stockHas(relative) && sameUpgrade(lib.parse(lib.readVanilla(relative)).gameData, bkData(relative) ?? lib.parse(lib.readVanilla(relative)).gameData);
const nodes = new Set();
function treeNodes(table) {
  for (const entry of tables(table)) {
    const named = get(entry.value, 'upgrade_name');
    if (typeof named === 'string' && TREE_NODE.test(toRelative(named)) && !stockNode(toRelative(named))) nodes.add(toRelative(named));
    treeNodes(entry.value);
  }
}

const CREW = new Set(config.crew_squads ?? []);
const inventory = [];
for (const [army, buildings] of Object.entries(config.buildings)) {
  for (const building of buildings) {
    const theirs = bkData(building.file);
    assert(theirs, `${building.file}: not in Blitzkrieg's layers`);
    // The stock building: the mod source's lists the vehicles this feature adds.
    assert(stockHas(building.file), `${building.file}: no stock building`);
    const ours = lib.parse(lib.readVanilla(building.file)).gameData;
    const have = new Set(listed(ours));
    // A submenu Hedgefire adds where Blitzkrieg's building has none (config added_submenus): Blitzkrieg's squads,
    // shown on its only page, keep the main page.
    const added = config.added_submenus?.[building.file] ?? null;
    const squads = [];
    // A squad another building makes in Hedgefire than in Blitzkrieg (config squad_buildings), for want of a cell in its own.
    const moved = config.squad_buildings ?? {};
    const makes = [...listed(theirs).filter(relative => !moved[relative]), ...Object.keys(moved).filter(relative => moved[relative].includes(building.file))];
    for (const relative of makes) {
      if (have.has(relative)) continue;
      const squad = anyData(relative);
      assert(squad, `${building.file}: ${relative} is nowhere`);
      const crew = CREW.has(relative);
      if (!crew && (building.crew_only || towed(squad) || !isVehicle(squad))) continue;
      treeNodes(get(get(squad, 'squad_requirement_ext'), 'requirement_table'));
      const gates = gatesOf(squad);
      const stock = stockHas(relative);
      const cell = config.squad_cells?.[relative] ?? cellOf(squad);
      const copied = stock && (config.blitzkrieg_squads?.[relative] || !requirementsAlike(relative) || elsewhereAtAnotherCell(relative, building.file, cell));
      const placed = copied ? {file: copyPath(relative), from: relative, stock: false} : {file: relative, stock};
      const page = config.squad_pages?.[relative] ?? pageOf(gates);
      squads.push({...placed, ...(crew ? {crew} : {}), cell, page: added && page === 'both' ? 'main' : page,
        gates: gates.filter(gate => !(SUBMENU.test(gate.upgrade ?? '') && gate.kind === 'required_entity_upgrade'))});
    }
    // The research this building sells in Blitzkrieg that a gate of its squads names.
    const named = new Set(squads.flatMap(squad => squad.gates.map(gate => gate.upgrade)).filter(Boolean));
    const research = upgradesOf(theirs).filter(relative => !stockHas(relative) && named.has(relative));
    const submenu = building.crew_only ? [] : abilitiesOf(theirs).filter(relative => SUBMENU.test(relative));
    if (added) {
      assert(!submenu.length, `${building.file}: Blitzkrieg's building has a submenu toggle already; config added_submenus would add a second`);
      submenu.push(added);
    }
    inventory.push({army, building: building.file, squads, research, submenu});
  }
}

// The hand-set parts: a reference for each squad, a doctrine for each commander node the gates name.
const problems = [];
for (const squad of CREW) if (!inventory.some(entry => entry.squads.some(item => (item.from ?? item.file) === squad))) problems.push(`${squad}: no building of config buildings makes it (config crew_squads)`);
for (const entry of inventory) {
  for (const squad of entry.squads) {
    if (!squad.stock && !config.references?.[squad.file]) problems.push(`${squad.file}: no reference (config references)`);
  }
}
for (const node of nodes) problems.push(`${node}: a node of no army whose trees are built (config/company-commanders.json armies)`);
for (const [squad, reference] of Object.entries(config.references ?? {})) {
  // Blitzkrieg's game is its layers over the stock data, so a stock squad is in both.
  if (!stockHas(reference)) problems.push(`${squad}: its reference ${reference} is no stock squad`);
}

// Research a gate names that no building of the inventory sells: where Blitzkrieg sells it, if anywhere. Only a
// gate that asks the upgrade's presence needs a seller: one that asks its absence holds while nobody sells it
// (the Panzer Elite's short Panzer IVs and Panzer III N ask the absence of upgrade_panzer_elite_stug, which no
// building sells and no reward grants).
const sold = new Set(inventory.flatMap(entry => entry.research));
const gated = [...new Set(inventory.flatMap(entry => entry.squads.flatMap(squad => squad.gates.filter(gate => gate.present).map(gate => gate.upgrade))))]
  .filter(relative => relative && !stockHas(relative) && !nodes.has(relative) && companyCommanders.nodeArmy(relative) === null && !sold.has(relative)).sort();
const sellers = {};
if (gated.length) {
  const walk = folder => fs.readdirSync(folder, {withFileTypes: true}).flatMap(entry => entry.isDirectory() ? walk(path.join(folder, entry.name))
    : entry.name.endsWith('.rgd') ? [path.join(folder, entry.name)] : []);
  const seen = new Set();
  for (const layer of BK_LAYERS) {
    for (const file of walk(path.join(layer, 'ebps'))) {
      const relative = path.relative(layer, file).replaceAll('\\', '/');
      if (seen.has(relative)) continue;
      seen.add(relative);
      const upgrades = upgradesOf(lib.parse(fs.readFileSync(file)).gameData);
      for (const upgrade of gated) if (upgrades.includes(upgrade)) (sellers[upgrade] ??= []).push(relative);
    }
  }
}
// A reward medal (medals/, the stock reward units' mechanism: the player picks it for his army, and the
// game grants its upgrade) that grants a gated upgrade no building sells.
const MEDAL_UPGRADE = '0x68209F28';
const rewards = {};
const medalFolders = BK_LAYERS.map(layer => path.join(layer, 'medals')).filter(folder => fs.existsSync(folder));
const medalSeen = new Set();
for (const folder of medalFolders) {
  for (const name of fs.readdirSync(folder).filter(file => file.endsWith('.rgd')).sort()) {
    if (medalSeen.has(name)) continue;
    medalSeen.add(name);
    const bag = get(lib.parse(fs.readFileSync(path.join(folder, name))).gameData, 'medal_bag');
    const granted = bag?.entries?.find(entry => entry.name === MEDAL_UPGRADE)?.value;
    if (typeof granted === 'string' && gated.includes(toRelative(granted))) (rewards[toRelative(granted)] ??= []).push(`medals/${name}`);
  }
}
for (const upgrade of gated) if (!sellers[upgrade] && !rewards[upgrade]) problems.push(`${upgrade}: a gate names it and no Blitzkrieg building sells it, nor any reward grants it`);

// Blitzkrieg's command cell of each research and submenu toggle the buildings get (the building layer
// places each there where the panel leaves it free).
const panelCells = {};
const placed = [...inventory.flatMap(entry => [...entry.research, ...entry.submenu]), ...Object.keys(sellers), ...Object.keys(config.research_more ?? {})];
for (const relative of [...new Set(placed)].sort()) {
  // A copy under the stock prefix is read where Blitzkrieg has it.
  const data = bkData(relative) ?? bkData(relative.replace(COPIES.stock_prefix, ''));
  assert(data, `${relative}: not in Blitzkrieg's layers`);
  const bag = get(data, relative.startsWith('abilities/') ? 'ability_bag' : 'upgrade_bag');
  panelCells[relative] = config.button_cells?.[relative] ?? get(bag, 'ui_group_position');
}

const text = JSON.stringify(inventory, null, 1);
if (check) {
  const ok = JSON.stringify(config.inventory, null, 1) === text && JSON.stringify(config.research_elsewhere) === JSON.stringify(sellers)
    && JSON.stringify(config.rewards) === JSON.stringify(rewards) && JSON.stringify(config.panel_cells) === JSON.stringify(panelCells);
  console.log(JSON.stringify({ok: ok && !problems.length, inventory: ok ? 'matches' : 'differs; run without --check', problems}, null, 1));
  process.exit(ok && !problems.length ? 0 : 1);
}
config.inventory = inventory;
config.research_elsewhere = sellers;
config.rewards = rewards;
config.panel_cells = panelCells;
fs.writeFileSync(CONFIG, JSON.stringify(config, null, 2) + '\n');
console.log(JSON.stringify({ok: !problems.length, squads: inventory.reduce((n, e) => n + e.squads.length, 0),
  research: [...sold], research_elsewhere: sellers, rewards, commander_nodes: [...nodes], problems}, null, 1));
process.exit(problems.length ? 1 : 0);
