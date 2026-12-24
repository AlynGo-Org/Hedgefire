'use strict';
// Blitzkrieg's Company Commander trees (docs/company-commanders.md; settings: config/company-commanders.json): what
// is Hedgefire's own about them. The trees, their nodes and what the nodes open are copied by
// scripts/build-blitzkrieg-vehicles.js, whose copier, gates and stock scale they share; this library names them and
// changes the stock files around them.
//
// nodeArmy(upgrade): the army of a tree node (Blitzkrieg's path or its copy's) whose trees are built, else null: such a
//   node is Hedgefire's state, and a gate that names it stays; the nodes of the other armies' trees stand for their
//   doctrine until their trees come (config/blitzkrieg-vehicles.json commander_node_pattern; all four armies' trees are built since
//   2026-12-18).
// fromBlitzkrieg: the stock paths whose Blitzkrieg version the copies take, under the stock prefix: the trees, the
//   nodes, the army-wide abilities and config from_blitzkrieg.
// seeds(): per army, what the build copies: its trees (and with them their nodes), abilities, the orders its nodes open on
//   stock units, and entities.
// stockFiles(resolvePath): the stock files this feature alone writes, changed: each army's race blueprint (its trees, the
//   army-wide abilities, the limit of command points, what its converted houses make), the doctrine upgrades that grant something (config
//   doctrine_grants) and the tuning table of the points' prices.
// regate(relative, data): a stock file around the trees, null for another file. Of config regates: a requirement on a stock
//   node names Blitzkrieg's node that opens the same, or its company where Blitzkrieg asks for the doctrine alone; with null, where
//   Blitzkrieg asks for nothing, the requirement goes (a slot of the table itself). Of config node_abilities: an order (or an upgrade) the stock game gives
//   freely and Blitzkrieg behind a node takes that requirement (shown once it holds). Of config added_orders: a unit takes the orders a
//   node opens on it (a soldier, a building or a squad), of added_weapons the weapon one fires, of added_upgrades the upgrades a node opens, and of
//   added_actions what such an upgrade does where the unit itself holds it, of added_types and added_extensions (the stock tanks and infantry) the
//   unit types and extensions of Blitzkrieg's version it lacks, of stopped_orders the orders Blitzkrieg ends where the unit retreats or boards, of takes what a
//   stock file takes from Blitzkrieg's version of it, by table and slot (the retreat to the Captain), of hold_items the item a structure gives the squad inside; a stock squad a node lets take points gets Blitzkrieg's extension
//   for it. The build menus (scripts/lib/build-menus.js). Applied twice it changes nothing more. scripts/lib/blitzkrieg-vehicles.js calls it in its apply;
//   build-crew-flight.js (the guns) and build-ai-usage.js (the stock orders it writes) call it themselves.
// gateSquad(relative, data): a stock squad of config node_squads, which its building makes freely in the stock game and
//   Blitzkrieg behind a node (the M10, the Crocodile): the requirement of Blitzkrieg's version that names the nodes, in a
//   free slot; null for another file. Applied twice it changes nothing more. scripts/lib/blitzkrieg-vehicles.js calls it
//   in its apply, which every build that writes a squad runs.
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const lib = require('./rgd-edit');
const commandCards = require('./command-cards');
const buildMenus = require('./build-menus');
const localization = require('./localization');
const forwardHqs = require('./forward-hqs');

const config = lib.readConfig('company-commanders.json');
// Blitzkrieg's orders on the stock tanks (docs/blitzkrieg-remaining.md, group 1; config/stock-tank-orders.json): additions to stock units as
// a node's are, kept in a file of their own and joined to their army's here, so that the same build writes and checks them. The infantry's
// (group 2; config/stock-infantry-orders.json) the same way; its orders and the officers' keep the page of the card Blitzkrieg shows them on (config/command-cards.json).
// The defences and the building research (groups 5 and 6; config/defences-and-research.json) too, with structures of their own and their references, and the
// officers with the squads' orders to gather at them (group 4; config/officers.json).
const TANK_KINDS = ['added_orders', 'added_upgrades', 'added_weapons', 'applied_upgrades', 'added_actions', 'added_types', 'added_extensions', 'stopped_orders'];
const infantryOrders = new Set();
const byStockPath = new Set();  // additions that are the stock file itself, though Blitzkrieg changed it
for (const name of ['stock-tank-orders.json', 'stock-infantry-orders.json', 'defences-and-research.json', 'officers.json']) for (const [army, spec] of Object.entries(lib.readConfig(name).armies)) {
  const into = config.armies[army];
  assert(into, `config/${name}: no army ${army} in config/company-commanders.json`);
  if (['stock-infantry-orders.json', 'officers.json'].includes(name)) for (const order of Object.values(spec.added_orders ?? {}).flat()) infantryOrders.add(order);
  into.from_blitzkrieg.push(...(spec.from_blitzkrieg ?? []));
  into.entities.push(...(spec.entities ?? []));
  for (const kind of ['references', 'order_changes', 'names', 'helps', 'regates', 'node_changes', 'takes', 'hold_items']) {
    for (const [file, value] of Object.entries(spec[kind] ?? {})) {
      into[kind] ??= {};
      assert(!(file in into[kind]), `config/${name} ${kind}: ${file} is in config/company-commanders.json`);
      into[kind][file] = value;
    }
  }
  for (const file of spec.by_stock_path ?? []) byStockPath.add(file);
  for (const kind of TANK_KINDS) {
    for (const [file, added] of Object.entries(spec[kind] ?? {})) {
      into[kind] ??= {};
      if (Array.isArray(added)) into[kind][file] = [...new Set([...(into[kind][file] ?? []), ...added])];
      else into[kind][file] = {...(into[kind][file] ?? {}), ...added};
    }
  }
}
const COPIES = lib.readConfig('blitzkrieg-copies.json');
const LAYERS = COPIES.layers.map(layer => path.join(lib.kit, layer));
const get = (table, name) => table?.entries?.find(entry => entry.name === name)?.value;
const toRef = relative => relative.replace(/\.rgd$/, '.lua').replaceAll('/', '\\');
const toRelative = ref => ref.replaceAll('\\', '/').replace(/\.lua$/, '.rgd').toLowerCase();
const stockHas = relative => fs.existsSync(path.join(lib.vanilla, relative));
const copyPath = relative => stockHas(relative)
  ? path.posix.join(path.posix.dirname(relative), COPIES.stock_prefix + path.posix.basename(relative)) : relative;
// What an added order, upgrade or weapon names: a stock file Blitzkrieg leaves as it is (the smoke launcher) by its own path, else the copy.
const addedPath = relative => (byStockPath.has(relative) || stockHas(relative) && !blitzkrieg(relative) ? relative : copyPath(relative));
const blitzkrieg = relative => {
  const file = LAYERS.map(layer => path.join(layer, relative)).find(name => fs.existsSync(name));
  return file ? lib.parse(fs.readFileSync(file)).gameData : null;
};

const armies = Object.entries(config.armies);
const patterns = armies.flatMap(([army, spec]) => spec.companies.map(company => ({army, pattern: new RegExp(config.node_pattern.replace('%s', company))})));
const nodeArmy = upgrade => patterns.find(item => item.pattern.test(upgrade))?.army ?? null;
// A company is named by its doctrine upgrade; its tree file too, but for the two of config trees.
const treeNames = new Map(armies.flatMap(([, spec]) => Object.entries(spec.trees ?? {})));
const treeOf = company => `commander_tree/${treeNames.get(company) ?? company}_tree.rgd`;
// The nodes of a tree, in its rows; a slot that names no file (the Royal Canadian Artillery's seventeenth) is none.
function nodesOf(company) {
  const bag = get(blitzkrieg(treeOf(company)), 'commander_tree_bag');
  return bag.entries.filter(entry => /^upgrade_row\d\d_col\d\d$/.test(entry.name) && entry.value)
    .map(entry => ({slot: entry.name, upgrade: toRelative(entry.value)})).filter(node => blitzkrieg(node.upgrade))
    .sort((a, b) => (a.slot < b.slot ? -1 : 1));
}
// The Blitzkrieg files an added action names (the motor pools' ammunition support item), which the copies must bring.
const actionFiles = spec => Object.entries(spec.added_actions ?? {}).flatMap(([unit, kinds]) => Object.entries(kinds).flatMap(([kind, slots]) => slots.flatMap(slot => {
  const names = [];
  (function walk(table) {
    for (const entry of table?.entries ?? []) {
      if (entry.value?.entries) walk(entry.value);
      else if (typeof entry.value === 'string' && /\.lua$/i.test(entry.value) && entry.name !== '$REF') names.push(toRelative(entry.value));
    }
  })(get(['action_apply_ext', 'actions', kind].reduce(get, blitzkrieg(unit)), slot));
  return names.filter(name => !stockHas(name));
})));
const seeds = () => armies.map(([army, spec]) => ({army, trees: spec.companies.map(treeOf),
  nodes: spec.companies.flatMap(company => nodesOf(company).map(node => node.upgrade)), abilities: spec.abilities,
  orders: [...new Set([...Object.values(spec.added_orders ?? {}).flat(), ...Object.values(spec.added_weapons ?? {}).flatMap(Object.values),
    ...Object.values(spec.added_upgrades ?? {}).flat(), ...Object.values(spec.applied_upgrades ?? {}).flat().filter(upgrade => !commandCards.config.marks.files.includes(upgrade)), ...actionFiles(spec)])].filter(relative => !byStockPath.has(relative)), entities: spec.entities}));
// Whether a stock node's tree went, replaced by Blitzkrieg's: nobody can buy it any more.
const replacedNode = upgrade => nodeArmy(upgrade) !== null && copyPath(upgrade) !== upgrade;
// What config node_changes takes out of a node before the copier walks it, so that nothing is copied for it: the types of units
// named in `without`, which Hedgefire fields nowhere. A modifier on one goes, and so does a whole action on one.
function changeNode(node, data) {
  const without = new Set(armies.flatMap(([, spec]) => spec.node_changes?.[node]?.without ?? []));
  if (!without.size) return;
  const left = new Set(without);
  (function walk(table) {
    for (const entry of table.entries ?? []) {
      if (!entry.value?.entries) continue;
      const named = ['target_type_name', 'entity_type', 'squad_type'].map(name => get(entry.value, name)).find(value => typeof value === 'string' && value && without.has(toRelative(value)));
      if (!named) { walk(entry.value); continue; }
      left.delete(toRelative(named));
      entry.value = lib.instance(get(entry.value, 'target_type_name') === named ? 'modifiers\\no_modifier.lua' : 'action\\upgrade_action\\no_action.lua');
    }
  })(data);
  assert.equal(left.size, 0, `${node}: config node_changes names units it does not: ${[...left].join(', ')}`);
}
const fromBlitzkrieg = [...new Set(armies.flatMap(([, spec]) => [...spec.companies.map(treeOf),
  ...spec.companies.flatMap(company => nodesOf(company).map(node => node.upgrade)), ...spec.abilities, ...spec.from_blitzkrieg]))].filter(stockHas);

const stockData = relative => structuredClone(lib.parse(lib.readVanilla(relative)).gameData);
const CAPTURE = 'squad_capture_strategic_point_ext';
function stockFiles() {
  const files = [];
  for (const [army, spec] of armies) {
    const data = stockData(spec.race);
    const bag = lib.field(data, 'race_bag').value;
    const trees = bag.entries.filter(entry => /^company_commander_tree_\d+$/.test(entry.name));
    for (const company of spec.companies) {
      const slot = trees.find(entry => toRelative(entry.value) === treeOf(company));
      assert(slot, `${spec.race}: no commander tree ${company}`);
      slot.value = toRef(copyPath(treeOf(company)));
    }
    const table = lib.field(bag, 'abilities').value;
    const slots = table.entries.filter(entry => /^ability_\d+$/.test(entry.name)).sort((a, b) => Number(a.name.slice(8)) - Number(b.name.slice(8)));
    for (const gone of spec.stock_abilities) {
      const slot = slots.find(entry => toRelative(entry.value) === gone);
      assert(slot, `${spec.race}: no army-wide ability ${gone}`);
      slot.value = '';
    }
    for (const ability of spec.abilities) {
      const free = slots.find(entry => entry.value === '');
      assert(free, `${army}: no free slot for ${ability}`);
      free.value = toRef(copyPath(ability));
    }
    lib.setField(lib.field(bag, 'resource_max_cap').value, 'command', config.command_limit);
    forwardHqs.applyRace(spec.race, data);
    files.push({relative: spec.race, data});
    // What choosing a company gives in Blitzkrieg (the Royal Commandos' glider lands with a Sten squad until the player says otherwise).
    for (const [doctrine, upgrades] of Object.entries(spec.doctrine_grants ?? {})) {
      const chosen = stockData(doctrine);
      const actions = lib.fieldAt(chosen, ['upgrade_bag', 'actions']).value;
      for (const upgrade of upgrades) {
        const free = actions.entries.find(entry => entry.value?.reference === 'action\\upgrade_action\\no_action.lua');
        assert(free, `${doctrine}: no free action slot`);
        free.value = lib.instance('action\\ability_action\\upgrade_add.lua');
        lib.setField(free.value, 'upgrade', toRef(upgrade));
      }
      files.push({relative: doctrine, data: chosen});
    }
  }
  const data = stockData(config.tuning.file);
  const route = config.tuning.table.split('.');
  const table = lib.fieldAt(data, route).value;
  const theirs = route.reduce(get, blitzkrieg(config.tuning.file));
  for (const entry of table.entries) if (typeof entry.value === 'number') entry.value = get(theirs, entry.name);
  files.push({relative: config.tuning.file, data});
  return files;
}

const regates = new Map(armies.flatMap(([, spec]) => Object.entries(spec.regates)));
const doctrines = new Set(armies.flatMap(([, spec]) => spec.companies.map(company => `upgrade/${company}.rgd`)));
const nodeAbilities = new Set(armies.flatMap(([, spec]) => spec.node_abilities ?? []));
const addedOrders = new Map(armies.flatMap(([, spec]) => Object.entries(spec.added_orders ?? {})));
const addedUpgrades = new Map(armies.flatMap(([, spec]) => Object.entries(spec.added_upgrades ?? {})));
const addedActions = new Map(armies.flatMap(([, spec]) => Object.entries(spec.added_actions ?? {})));
// The unit types Blitzkrieg's version of a stock unit has and the stock one lacks, which Blitzkrieg's abilities choose their targets
// by (the Panzer Elite's 150 mm resupply its Hummels); and an extension the stock unit lacks (the Tiger's reinforcing of infantry).
const addedTypes = new Map(armies.flatMap(([, spec]) => Object.entries(spec.added_types ?? {})));
const addedExtensions = new Map(armies.flatMap(([, spec]) => Object.entries(spec.added_extensions ?? {})));
// The orders Blitzkrieg's version of a unit ends as it retreats (a squad's squad_retreat_ext) or as a squad boards it (a carrier's
// hold_ext): without it a squad that holds its position never retreats (seen 2026-12-22).
const stoppedOrders = new Map(armies.flatMap(([, spec]) => Object.entries(spec.stopped_orders ?? {})));
const takes = new Map(armies.flatMap(([, spec]) => Object.entries(spec.takes ?? {})));
// The item a structure gives a squad while it is inside (config hold_items: the slit trenches', which opens the thrown mine).
const holdItems = new Map(armies.flatMap(([, spec]) => Object.entries(spec.hold_items ?? {})));
const added = relative => takes.has(relative) || addedOrders.has(relative) || addedUpgrades.has(relative) || addedActions.has(relative) || capturers.has(relative) || appliedUpgrades.has(relative)
  || addedTypes.has(relative) || addedExtensions.has(relative) || stoppedOrders.has(relative) || holdItems.has(relative);
const addedWeapons = new Map(armies.flatMap(([, spec]) => Object.entries(spec.added_weapons ?? {})));
// An upgrade a squad holds from the start in Blitzkrieg (squad_upgrade_apply_ext: the M10's HVAP rounds).
const appliedUpgrades = new Map(armies.flatMap(([, spec]) => Object.entries(spec.applied_upgrades ?? {})));
// The stock squads a node lets take points (Blitzkrieg Assault! names the stock Panzer IV, StuG IV, Panther and Ostwind), and which lack
// the extension that lets a squad take one: Blitzkrieg gives its version of each the extension and the action that switches it off as
// the squad comes, which the node switches on again.
const capturers = new Map();
const switchesCapture = table => (table?.entries ?? []).some(entry => entry.value?.reference === 'modifiers\\capture_enable_squad_modifier.lua' || switchesCapture(entry.value));
for (const [army, spec] of armies) for (const company of spec.companies) for (const node of nodesOf(company)) {
  (function walk(table) {
    for (const entry of table?.entries ?? []) {
      if (!entry.value?.entries) continue;
      const target = entry.value.reference === 'modifiers\\capture_enable_squad_modifier.lua' ? get(entry.value, 'target_type_name') : null;
      if (!target) { walk(entry.value); continue; }
      const squad = toRelative(target);
      if (!stockHas(squad) || get(stockData(squad), CAPTURE)) continue;
      const theirs = blitzkrieg(squad)?.entries.find(item => item.name === CAPTURE);
      const off = get(get(get(blitzkrieg(squad), 'squad_action_apply_ext'), 'actions'), 'ability_actions')?.entries.find(item => switchesCapture(item.value));
      assert(!theirs || off, `${squad}: Blitzkrieg's version takes points from the start`);
      // A stock squad without actions on its coming (the Staghound) takes Blitzkrieg's list with that action alone.
      const list = blitzkrieg(squad).entries.find(item => item.name === 'squad_action_apply_ext');
      if (theirs) capturers.set(squad, {extension: theirs, off: off.value, list});
    }
  })(blitzkrieg(node.upgrade));
}
function regate(relative, data) {
  if (capturers.has(relative) && !get(data, CAPTURE)) {
    data.entries.push(structuredClone(capturers.get(relative).extension));
    if (!get(data, 'squad_action_apply_ext')) {
      const list = structuredClone(capturers.get(relative).list);
      (function empty(table) {
        for (const entry of table.entries ?? []) {
          if (!entry.value?.entries) continue;
          if (/^action\\/.test(entry.value.reference ?? '')) entry.value = lib.instance('action\\ability_action\\no_action.lua');
          else empty(entry.value);
        }
      })(list.value);
      data.entries.push(list);
    }
    const actions = lib.fieldAt(data, ['squad_action_apply_ext', 'actions', 'ability_actions']).value;
    const free = actions.entries.find(entry => /no_action\.lua$/.test(entry.value?.reference ?? ''));
    assert(free, `${relative}: no free action for the capture switch`);
    free.value = structuredClone(capturers.get(relative).off);
  }
  if (takes.has(relative)) takeParts(relative, data);
  if (addedOrders.has(relative)) addOrders(relative, data);
  if (addedUpgrades.has(relative)) addUpgrades(relative, data);
  if (appliedUpgrades.has(relative)) applyUpgrades(relative, data);
  if (addedActions.has(relative)) addActions(relative, data);
  if (addedTypes.has(relative)) addTypes(relative, data);
  if (addedExtensions.has(relative)) addExtensions(relative, data);
  if (stoppedOrders.has(relative)) stopOrders(relative, data);
  if (holdItems.has(relative)) holdItem(relative, data);
  const carded = [commandCards.edit(relative, data), commandCards.applyUnit(relative, data), buildMenus.apply(relative, data)].some(Boolean);
  if (nodeAbilities.has(relative)) gateAbility(relative, data);
  const map = regates.get(relative);
  if (!map) return added(relative) || carded || nodeAbilities.has(relative) ? {relative, kind: 'commander node'} : null;
  let moved = 0;
  const named = node => toRelative(get(node, 'upgrade_name') ?? '');
  const targetOf = node => (doctrines.has(map[node]) ? map[node] : copyPath(map[node]));
  const placed = new Set(Object.keys(map).filter(node => map[node] !== null).map(targetOf));
  const dropped = Object.keys(map).filter(node => map[node] === null);
  (function walk(table, inExpression) {
    for (const entry of table.entries ?? []) {
      if (!entry.value?.entries) continue;
      const node = named(entry.value);
      if (map[node] === null) {
        assert(!inExpression && /^required_\d+$/.test(entry.name), `${relative}: asks for ${node}, which config regates drops, inside an expression`);
        entry.value = lib.instance('requirements\\required_none.lua');
        moved++;
      } else if (map[node]) {
        lib.setField(entry.value, 'upgrade_name', toRef(targetOf(node)));
        moved++;
      } else if (placed.has(node)) moved++;
      else walk(entry.value, inExpression || /^required_/.test(entry.name));
    }
  })(data, false);
  assert(moved || dropped.length === Object.keys(map).length, `${relative}: asks for no stock node of config regates`);
  return {relative, kind: 'commander node'};
}

function addOrders(relative, data) {
  const table = lib.fieldAt(data, [relative.startsWith('sbps/') ? 'squad_ability_ext' : 'ability_ext', 'abilities']).value;
  for (const order of addedOrders.get(relative)) {
    const ref = toRef(addedPath(order));
    if (table.entries.some(entry => entry.value === ref) || commandCards.holdsVariant(relative, order, table)) continue;
    const free = table.entries.find(entry => /^ability_\d+$/.test(entry.name) && entry.value === '');
    assert(free, `${relative}: no free slot for ${order}`);
    free.value = ref;
  }
  // The weapon such an order fires, in the mount it names (Blitzkrieg's own mount, its weapon the copy); or, named
  // "hardpoint_NN.weapon_NN", in one weapon of a mount the unit keeps (the stock tanks' high explosive and direct fire guns beside the
  // main gun, as Blitzkrieg's tanks hold them: config/stock-tank-orders.json).
  for (const [place, weapon] of Object.entries(addedWeapons.get(relative) ?? {})) {
    const [mount, slot] = place.split('.');
    const mounts = lib.fieldAt(data, ['combat_ext', 'hardpoints']).value;
    const theirMount = get(get(get(blitzkrieg(relative), 'combat_ext'), 'hardpoints'), mount);
    const ref = toRef(addedPath(weapon));
    if (slot) {
      const table = get(get(mounts, mount), 'weapon_table');
      const theirs = structuredClone(get(get(theirMount, 'weapon_table'), slot));
      assert(table && theirs, `${relative}: no ${place} in its mounts or Blitzkrieg's`);
      assert(!get(get(table, slot), 'weapon') || get(get(table, slot), 'weapon') === ref, `${relative}: ${place} holds ${get(get(table, slot), 'weapon')}`);
      lib.setField(theirs, 'weapon', ref);
      lib.replaceNode(table, slot, theirs);
      continue;
    }
    const named = get(get(get(mounts, mount), 'weapon_table'), 'weapon_01');
    assert(!get(named, 'weapon') || get(named, 'weapon') === ref, `${relative}: ${mount} holds ${get(named, 'weapon')}`);
    const theirs = structuredClone(theirMount);
    lib.setField(get(get(theirs, 'weapon_table'), 'weapon_01'), 'weapon', ref);
    lib.replaceNode(mounts, mount, theirs);
  }
}
// An upgrade a node opens on a stock unit or building, in a free slot of its list.
function addUpgrades(relative, data) {
  const table = lib.fieldAt(data, relative.startsWith('sbps/') ? ['squad_upgrade_ext', 'upgrades'] : ['upgrade_ext', 'standard_upgrades']).value;
  for (const upgrade of addedUpgrades.get(relative)) {
    const ref = toRef(addedPath(upgrade));
    if (table.entries.some(entry => entry.value === ref)) continue;
    const free = table.entries.find(entry => /^upgrade_\d+$/.test(entry.name) && entry.value === '');
    assert(free, `${relative}: no free slot for ${upgrade}`);
    free.value = ref;
  }
}
// An upgrade a squad holds as it comes, in a free slot of its list.
function applyUpgrades(relative, data) {
  const table = lib.fieldAt(data, ['squad_upgrade_apply_ext', 'upgrades']).value;
  for (const upgrade of appliedUpgrades.get(relative)) {
    const ref = toRef(addedPath(upgrade));
    if (table.entries.some(entry => entry.value === ref)) continue;
    const free = table.entries.find(entry => /^upgrade_\d+$/.test(entry.name) && entry.value === '');
    assert(free, `${relative}: no free slot for ${upgrade}`);
    free.value = ref;
  }
}
// What such an upgrade does, where the unit itself holds it: Blitzkrieg's action of that slot, the slot empty in the stock file.
function addActions(relative, data) {
  // A stock unit without actions of its own (the US motor pools) takes Blitzkrieg's list with every action emptied first.
  if (!get(data, 'action_apply_ext')) {
    const list = structuredClone(blitzkrieg(relative).entries.find(item => item.name === 'action_apply_ext'));
    (function empty(table) {
      for (const entry of table.entries ?? []) {
        if (!entry.value?.entries) continue;
        if (/^action\\/.test(entry.value.reference ?? '')) entry.value = lib.instance('action\\ability_action\\no_action.lua');
        else empty(entry.value);
      }
    })(list.value);
    data.entries.push(list);
  }
  for (const [kind, slots] of Object.entries(addedActions.get(relative))) for (const slot of slots) {
    const route = ['action_apply_ext', 'actions', kind];
    const table = lib.fieldAt(data, route).value;
    const theirs = structuredClone(get(route.reduce(get, blitzkrieg(relative)), slot));
    assert(theirs, `${relative}: Blitzkrieg's version has no ${kind} ${slot}`);
    toCopies(theirs);
    const held = get(table, slot);
    assert(/no_action\.lua$/.test(held?.reference ?? '') || JSON.stringify(lib.canonical(held)) === JSON.stringify(lib.canonical(theirs)), `${relative}: ${kind} ${slot} is taken`);
    lib.replaceNode(table, slot, theirs);
  }
}
// A unit type Blitzkrieg's version has, in a free slot of the list; the stock unit keeps its own (config/stock-tank-orders.json rulings).
function addTypes(relative, data) {
  const table = lib.fieldAt(data, ['type_ext', 'unit_type_list']).value;
  const theirs = (get(get(blitzkrieg(relative), 'type_ext'), 'unit_type_list')?.entries ?? []).map(entry => entry.value);
  for (const type of addedTypes.get(relative)) {
    assert(theirs.includes(type), `${relative}: Blitzkrieg's version is no ${type}`);
    if (table.entries.some(entry => /^unit_type\d+$/.test(entry.name) && entry.value === type)) continue;
    const free = table.entries.find(entry => /^unit_type\d+$/.test(entry.name) && entry.value === '');
    assert(free, `${relative}: no free slot for the type ${type}`);
    free.value = type;
  }
}
// An extension the stock unit lacks, as Blitzkrieg's version holds it, or, written "NAME from FILE", another unit of Blitzkrieg's (whose
// part the stock unit plays: the Tank Busters' own soldier).
function addExtensions(relative, data) {
  for (const extension of addedExtensions.get(relative)) {
    const [name, source = relative] = extension.split(' from ');
    const theirs = blitzkrieg(source)?.entries.find(entry => entry.name === name);
    assert(theirs, `${source}: Blitzkrieg's version has no ${name}`);
    const held = data.entries.find(entry => entry.name === name);
    if (held) {
      const wanted = structuredClone(theirs);
      toCopies(wanted.value);
      assert.equal(JSON.stringify(lib.canonical(held.value)), JSON.stringify(lib.canonical(wanted.value)), `${relative}: holds a ${name} of its own`);
      continue;
    }
    const copy = structuredClone(theirs);
    toCopies(copy.value);
    data.entries.push(copy);
  }
}
// What a stock file takes from Blitzkrieg's version of it, each in a free slot of the same table.
function takeParts(relative, data) {
  for (const [route, slots] of Object.entries(takes.get(relative))) for (const slot of slots) {
    const table = lib.fieldAt(data, route.split('.')).value;
    const theirs = structuredClone(get(route.split('.').reduce(get, blitzkrieg(relative)), slot));
    assert(theirs, `${relative}: Blitzkrieg's version has no ${route} ${slot}`);
    toCopies(theirs);
    const wanted = JSON.stringify(lib.canonical(theirs));
    if (table.entries.some(entry => entry.value?.entries && JSON.stringify(lib.canonical(entry.value)) === wanted)) continue;
    const free = table.entries.find(entry => /(required_none|no_action)\.lua$/.test(entry.value?.reference ?? ''));
    assert(free, `${relative}: no free slot in ${route} for Blitzkrieg's ${slot}`);
    free.value = theirs;
  }
}
// The item goes with being inside, as Blitzkrieg's own trucks give theirs (aboard 1, on foot 0: probe_shared_cell, 2026-12-24). Its trenches give it to a
// soldier within 1 m of their middle, which reached nobody inside, and an item given so stays with a squad that walks on.
function holdItem(relative, data) {
  const item = toRef(holdItems.get(relative));
  for (const entry of get(get(get(data, 'action_apply_ext'), 'actions'), 'ability_actions')?.entries ?? []) {
    if (/\\target\.lua$/.test(entry.value?.reference ?? '') && JSON.stringify(entry.value).includes(JSON.stringify(item).slice(1, -1))) entry.value = lib.instance('action\\ability_action\\no_action.lua');
  }
  const table = lib.fieldAt(data, ['hold_ext', 'on_loaded_squad_actions', 'critical_actions']).value;
  const slots = table.entries.filter(entry => /^action_\d+$/.test(entry.name)).sort((a, b) => (a.name < b.name ? -1 : 1));
  if (slots.some(entry => get(entry.value, 'slot_item') === item)) return;
  const free = slots.find(entry => /no_action\.lua$/.test(entry.value?.reference ?? ''));
  assert(free, `${relative}: no free action for the item its men hold`);
  free.value = lib.instance('action\\critical_action\\slot_item_apply.lua');
  lib.setField(free.value, 'slot_item', item);
}
// The end of an order, in a free action of the table where Blitzkrieg's version has it.
function stopOrders(relative, data) {
  const STOP = 'action\\ability_action\\stop_ability_action.lua';
  for (const order of stoppedOrders.get(relative)) {
    let placed = 0;
    (function walk(theirs, route) {
      for (const entry of theirs.entries ?? []) {
        if (!entry.value?.entries) continue;
        if (entry.value.reference !== STOP || toRelative(get(entry.value, 'ability_to_stop')) !== order) { walk(entry.value, [...route, entry.name]); continue; }
        placed++;
        const table = lib.fieldAt(data, route).value;
        const ref = toRef(addedPath(order));
        if (table.entries.some(held => held.value?.reference === STOP && get(held.value, 'ability_to_stop') === ref)) continue;
        const free = table.entries.find(held => /no_action\.lua$/.test(held.value?.reference ?? ''));
        assert(free, `${relative}: no free action to end ${order}`);
        const node = structuredClone(entry.value);
        lib.setField(node, 'ability_to_stop', ref);
        free.value = node;
      }
    })(blitzkrieg(relative), []);
    assert(placed, `${relative}: Blitzkrieg's version does not end ${order}`);
  }
}
function gateAbility(relative, data) {
  const bag = relative.startsWith('upgrade/') ? 'upgrade_bag' : 'ability_bag';
  const requirements = lib.fieldAt(data, [bag, 'requirements']).value;
  const slots = requirements.entries.filter(entry => /^required_\d+$/.test(entry.name)).sort((a, b) => (a.name < b.name ? -1 : 1));
  if (slots.some(entry => namesNode(entry.value))) return;
  const gates = get(get(blitzkrieg(relative), bag), 'requirements').entries.filter(entry => entry.value?.entries && namesNode(entry.value)).map(entry => structuredClone(entry.value));
  assert(gates.length, `${relative}: Blitzkrieg's version asks for no node`);
  for (const gate of gates) {
    toCopies(gate);
    lib.setField(gate, 'reason', 'usage_and_display');
    const free = slots.find(entry => entry.value.reference === 'requirements\\required_none.lua');
    assert(free, `${relative}: no free requirement slot`);
    free.value = gate;
  }
}
// Blitzkrieg's texts on what a stock file takes from its version (config stock_texts), by their number, as Hedgefire's.
const texts = Object.values(config.stock_texts);
const textIds = new Map(Object.keys(config.stock_texts).map((id, i) => [Number(id), localization.firstId('commander-texts') + i]));
// The nodes a requirement of Blitzkrieg's names, as Hedgefire's copies, and its texts.
function toCopies(table) {
  for (const entry of table.entries ?? []) {
    if (entry.value?.entries) toCopies(entry.value);
    else if (typeof entry.value === 'string' && /\.lua$/.test(entry.value) && nodeArmy(toRelative(entry.value))) entry.value = toRef(copyPath(toRelative(entry.value)));
    else if (textIds.has(entry.value)) entry.value = textIds.get(entry.value);
  }
}

const nodeSquads = new Set(armies.flatMap(([, spec]) => spec.node_squads));
// Of config doctrine_gates, such a squad takes Blitzkrieg's requirements on the army's doctrines too, so that its button shows to
// the one that can ever make it.
const doctrineGated = new Map(armies.flatMap(([, spec]) => (spec.doctrine_gates ?? []).map(squad => [squad, new Set(spec.companies.map(company => `upgrade/${company}.rgd`))])));
const namesNode = table => (table.entries ?? []).some(entry => entry.value?.entries ? namesNode(entry.value)
  : typeof entry.value === 'string' && /\.lua$/.test(entry.value) && nodeArmy(toRelative(entry.value)) !== null);
function gateSquad(relative, data) {
  if (!nodeSquads.has(relative)) return null;
  const requirements = lib.fieldAt(data, ['squad_requirement_ext', 'requirement_table']).value;
  const slots = requirements.entries.filter(entry => /^required_\d+$/.test(entry.name)).sort((a, b) => (a.name < b.name ? -1 : 1));
  if (slots.some(entry => namesNode(entry.value))) return {relative, kind: 'commander node'};
  const theirs = get(get(blitzkrieg(relative), 'squad_requirement_ext'), 'requirement_table');
  const doctrines = doctrineGated.get(relative);
  const asksDoctrine = table => typeof get(table, 'upgrade_name') === 'string' && get(table, 'upgrade_name') !== '' && Boolean(doctrines?.has(toRelative(get(table, 'upgrade_name'))));
  assert(theirs.entries.some(entry => entry.value?.entries && namesNode(entry.value)), `${relative}: Blitzkrieg's version asks for no node`);
  const gates = theirs.entries.filter(entry => entry.value?.entries && (namesNode(entry.value) || asksDoctrine(entry.value))).map(entry => structuredClone(entry.value));
  for (const gate of gates) {
    toCopies(gate);
    const free = slots.find(entry => entry.value.reference === 'requirements\\required_none.lua');
    assert(free, `${relative}: no free requirement slot`);
    free.value = gate;
  }
  return {relative, kind: 'commander node'};
}

// Whether an order keeps the page Blitzkrieg shows it on: the infantry's, whose stock squads have a page button; the others' one page takes it.
const paged = order => infantryOrders.has(order) || commandCards.config.copies[order]?.page !== undefined;
// A variant's own source: the stock order with what this library changes in it.
const stockOrder = relative => { const data = stockData(relative); regate(relative, data); return data; };

module.exports = {texts, paged, stockOrder, gateSquad, changeNode, replacedNode, nodeSquadFiles: () => [...nodeSquads].sort(), config, nodeArmy, nodesOf, treeOf, seeds, fromBlitzkrieg, stockFiles, regate, regateFiles: () => [...new Set([...takes.keys(), ...regates.keys(), ...nodeAbilities, ...addedOrders.keys(), ...addedUpgrades.keys(), ...addedActions.keys(), ...capturers.keys(), ...appliedUpgrades.keys(), ...addedTypes.keys(), ...addedExtensions.keys(), ...stoppedOrders.keys(), ...holdItems.keys(), ...commandCards.files(), ...buildMenus.files()])].sort(), copyPath};
