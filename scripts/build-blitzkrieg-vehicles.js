'use strict';
// Blitzkrieg's vehicles in Hedgefire (docs/blitzkrieg-vehicles.md, "Design (2026-12-09)"): for every squad
// of the inventory (config/blitzkrieg-vehicles.json, written by scripts/inventory-blitzkrieg-vehicles.js)
// that the stock game lacks, Blitzkrieg's squad with every attribute file it names that only Blitzkrieg
// holds, recursively (the copier of scripts/lib/blitzkrieg-copy.js, which the team weapons share), with
// the owner's gates of 2026-12-09, on the stock scale against its reference, and with the squad layers;
// the reward medals that grant a gated upgrade; their strings.
//
//   node scripts/build-blitzkrieg-vehicles.js --write   write the copies, the strings and the report
//   node scripts/build-blitzkrieg-vehicles.js --check   verify the mod source matches the plan
//
// Gates (context.gate of the copier): a binary expression is looked into; a requirement on a node of
// Blitzkrieg's commander trees stays: every army's trees are built (scripts/lib/company-commanders.js), and the
// pattern of the nodes of none names its doctrine instead (config commander_node_pattern); one on
// research a building of the inventory sells, research sold elsewhere (research_elsewhere), a reward's
// upgrade (rewards) or a building's submenu marker stays, and the walk copies what it names, as does one on
// files the copies bring anyway (a second pass); any other requirement on Blitzkrieg-only state goes, as one of
// Blitzkrieg's gates Hedgefire lacks the state of: from a table of requirements it holds, from an OR it goes as a
// branch that never holds; each is listed in the report.
// Scale (design item 5): the copy's entity takes each number of config scale.entity as Blitzkrieg's own
// times the stock reference's over Blitzkrieg's version of the reference (the reference squad's entity,
// or for one number the squad config number_references gives); every weapon this build copied takes the
// shared weapon scale against its reference of config weapon_references (the first pattern its Blitzkrieg
// path matches). A file the mod already holds (a team's copy, written by scripts/build-blitzkrieg-weapons.js,
// which these copies layer over) is used as it is, never scaled twice.
// The Company Commander trees of the armies built (docs/company-commanders.md, config/company-commanders.json,
// scripts/lib/company-commanders.js) come by the same copier after the vehicles: the trees, their nodes and what the
// nodes open, with the same gates (a node of a built army is Hedgefire's state and stays) and the same stock scale.
// The buildings take the squads through the building layer (scripts/lib/blitzkrieg-vehicles.js); the art
// the copies name comes from scripts/copy-blitzkrieg-art.py.
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const lib = require('./lib/rgd-edit');
const localization = require('./lib/localization');
const veterancy = require('./lib/veterancy');
const squadWeapons = require('./lib/squad-weapons');
const weaponProduction = require('./lib/weapon-production');
const blitzkriegVehicles = require('./lib/blitzkrieg-vehicles');
const garrisonOccupants = require('./lib/garrison-occupants');
const unitIcons = require('./lib/unit-icons');
const companyCommanders = require('./lib/company-commanders');
const commandCards = require('./lib/command-cards');
const buildMenus = require('./lib/build-menus');
const forwardHqs = require('./lib/forward-hqs');
const {createCopier, readUcs, eachString, sameUpgrade, tables} = require('./lib/blitzkrieg-copy');
const {createSource} = require('./lib/blitzkrieg-source');
const {hash} = require(path.join(lib.places.tools, 'rgd-suite/bundled/rgd-tools/dist/hash'));

const args = process.argv.slice(2);
assert(args.length === 1 && ['--write', '--check'].includes(args[0]), 'Use --write or --check');
const write = args[0] === '--write';
const copies = lib.readConfig('blitzkrieg-copies.json');
const config = lib.readConfig('blitzkrieg-vehicles.json');
const REPORT = path.join(lib.kit, 'reports/blitzkrieg-vehicles-verification.json');
const {toRef, toRelative, bkFile, stockHas, readBk, copyPath, get, leaf, setLeaf, scale, referenceBags, applyLayers} = createSource(copies);
const previous = fs.existsSync(REPORT) ? JSON.parse(fs.readFileSync(REPORT, 'utf8')) : null;
const previousFiles = new Map((previous?.files ?? []).map(item => [item.file, item.sha256]));
const round = value => Math.round(value * 1e4) / 1e4;
const kindOf = node => path.posix.basename(toRelative(node.reference ?? ''), '.rgd');

// --- Gates ------------------------------------------------------------------------------------------------
const kept = new Set([...config.inventory.flatMap(entry => entry.research), ...Object.keys(config.research_elsewhere ?? {}),
  ...Object.keys(config.research_more ?? {}),
  ...Object.keys(config.rewards ?? {}), ...Object.values(companyCommanders.config.armies).flatMap(army => Object.keys(army.rewards ?? {}))]);
const SUBMENU = /submen/i;
const droppedGates = [];
// A node of Blitzkrieg's commander trees of an army whose trees are not built stands for its doctrine: the stock
// doctrine upgrade its name begins with (allied_armor_21 the Armor Company; config commander_node_pattern,
// which the inventory reads too). Blitzkrieg gives its own nodes the stock nodes' names too (its
// allied_armor_00 is "Research: M4A3(76)W Sherman", the stock one "Raid"), so every node a copy's gate names
// is Blitzkrieg's, whether or not a stock file has its name.
const TREE_NODE = new RegExp(config.commander_node_pattern);
const doctrineOf = upgrade => {
  const match = TREE_NODE.exec(upgrade);
  return match && stockHas(`${match[1]}.rgd`) ? `${match[1]}.rgd` : null;
};
// The vehicles' own state, which the walk copies with them: their squad and entity upgrades, their slot
// items, their squads (a limit of one Calliope).
const OWN_STATE = new Set(['required_squad_upgrade', 'required_entity_upgrade', 'required_slot_item', 'required_squad']);
function gate(node, inOr = false) {
  const kind = kindOf(node);
  // A binary expression, and a table of requirements whatever it is labelled (Blitzkrieg's Hellcat squad
  // labels its whole requirement table required_player_upgrade), are looked into.
  if (kind === 'required_binary_expr' || (node.entries ?? []).some(entry => /^required_\d+$/.test(entry.name ?? ''))) return 'recurse';
  const named = get(node, 'upgrade_name');
  const upgrade = typeof named === 'string' && named ? toRelative(named) : null;
  if (kind === 'required_player_upgrade' && upgrade) {
    if (companyCommanders.nodeArmy(upgrade)) return 'keep';
    const doctrine = doctrineOf(upgrade);
    if (doctrine) {
      lib.setField(node, 'upgrade_name', toRef(doctrine));
      return 'keep';
    }
    if (kept.has(upgrade)) return 'keep';
  }
  if (OWN_STATE.has(kind) || (upgrade && SUBMENU.test(upgrade))) return 'keep';
  const names = [];
  eachString(node, entry => { if (/\.lua$/i.test(entry.value)) names.push(toRelative(entry.value)); });
  // A gate on state Hedgefire never has is one of Blitzkrieg's that Hedgefire lacks, and goes (the owner's decision
  // of 2026-12-09: Blitzkrieg's gates "as far as Hedgefire has their state"): from a table of requirements, all of
  // which must hold, a gone one holds (the Panzer Elite Logistik Kompanie's research, which Blitzkrieg ties to its
  // own research building); from an OR it goes as that branch, which never holds. Made always met there, it lifted
  // the OR's limit: the Wehrmacht fire direction ability, "own a Grille, a howitzer or an 88", and the British
  // Victor target held with none of them (found 2026-12-10). A branch of an OR that asks the state's absence would
  // hold rather than go: none is known, and the build fails on one.
  const absent = kind === 'required_unary_expr' || get(node, 'is_present') === false || get(node, 'max_owned') === 0;
  assert(!(inOr && absent), `a branch of an OR asks the absence of Blitzkrieg-only state (${names.join(', ')}): decide it by hand`);
  droppedGates.push({requirement: kind, names, verdict: inOr ? 'never met (a branch of an OR)' : 'always met'});
  return inOr ? 'never' : 'drop';
}

// --- The copies ---------------------------------------------------------------------------------------------
// Army by army, in config buildings' order (the US first), so that an army added later takes string ids
// after the earlier armies' and leaves their files as they were: its squads, the reward medals that grant an
// upgrade its squads' gates name, its submenu toggles.
// Blitzkrieg's submenu toggle of each building that has one (the inventory's `submenu`), with Hedgefire's
// toggle icons (config submenu_icons; docs/blitzkrieg-architecture.md, "Rules for future features": a
// toggle that opens a submenu shows a right arrow while off and the stock back button while on). A toggle
// in a weapon shop's building (the British HQ truck) hides while a shop page is open, so that the vehicles
// and a page's weapons never show together (the shop's page buttons hide on the submenu:
// config/weapon-production.json shops[].page_mark).
const shopBuildings = new Set(weaponProduction.config.shops.flatMap(shop => shop.buildings));
function copyAll(gatePolicy) {
  const copier = createCopier({bkFile, readBk, stockHas, copyPath, toRef, toRelative, gate: gatePolicy,
    // A file this build wrote before is not the mod's own: the walk copies it again.
    modHas: relative => !previousFiles.has(relative) && fs.existsSync(path.join(lib.source, relative)),
    defaultResolve: veterancy.defaultResolve, firstStringId: localization.firstId('blitzkrieg-vehicles'),
    ucs: readUcs(path.join(lib.places.game, copies.team.ucs)),
    // The teams' fixes and drops (config/blitzkrieg-copies.json team) and the vehicles' own.
    references: new Map(Object.entries({...copies.team.references, ...config.name_fixes}).map(([wrong, meant]) => [wrong.toLowerCase(), meant])),
    drop: [...copies.team.drop, ...config.drop].map(pattern => new RegExp(pattern)),
    // Stock files Blitzkrieg's version of which the copies take, under the stock prefix (config blitzkrieg_versions).
    edit: companyCommanders.changeNode,
    fromBlitzkrieg: new Set([...Object.keys(config.blitzkrieg_versions ?? {}), ...companyCommanders.fromBlitzkrieg])});
  const {copy} = copier;
  const copyToggle = ability => copy(ability, null, data => {
    const bag = lib.field(data, 'ability_bag').value;
    lib.setField(lib.field(bag, 'ui_info').value, 'icon_name', config.submenu_icons.on);
    lib.setField(bag, 'ui_alternate_icon', config.submenu_icons.off);
    if (config.inventory.some(entry => entry.submenu.includes(ability) && shopBuildings.has(entry.building))) {
      weaponProduction.putRequirement(lib.field(bag, 'requirements').value,
        weaponProduction.entityUpgrade(weaponProduction.OPEN_MARK, false, 'usage_and_display'), ability);
    }
  });
  const squads = [];
  const rewards = [];
  const toggles = [];
  const armies = Object.keys(config.buildings).map(army => ({army, entries: config.inventory.filter(entry => entry.army === army)}));
  const copySquads = ({army, entries}, crew) => {
    for (const entry of entries) {
      for (const squad of entry.squads) {
        if (squad.stock || Boolean(squad.crew) !== crew) continue;
        // A stock path Blitzkrieg fields otherwise (the British Staghound and AVRE) is copied from Blitzkrieg's
        // version (`from`) under the stock prefix, the inventory's `file`.
        const copied = copy(squad.from ?? squad.file, null);
        assert.equal(copied, squad.file, `${squad.from ?? squad.file}: copied to ${copied}, the inventory places ${squad.file}`);
        // One squad in two buildings (the British HQ truck's two forms) is one copy.
        if (squads.some(other => other.copy === copied)) continue;
        squads.push({...squad, army, building: entry.building, copy: copied, reference: config.references[squad.file]});
      }
    }
  };
  for (const {army, entries} of armies) {
    copySquads({army, entries}, false);
    const named = new Set(entries.flatMap(entry => entry.squads.flatMap(squad => squad.gates.map(gate => gate.upgrade))));
    for (const [upgrade, medals] of Object.entries(config.rewards ?? {}).filter(([upgrade]) => named.has(upgrade))) {
      for (const medal of medals) rewards.push({upgrade, medal, copy: copy(medal, null)});
    }
    // A toggle two armies' buildings share (the US one in the British Field Support truck) is one copy.
    for (const ability of [...new Set(entries.flatMap(entry => entry.submenu))]) {
      const copied = copyToggle(ability);
      if (!toggles.includes(copied)) toggles.push(copied);
    }
  }
  // The Tank Commanders (config crew_squads; docs/tank-commander.md) after every vehicle, so that the vehicles' string
  // ids stay as they were; and the kind of experience the tanks share with them, which the copies name as a type only.
  for (const army of armies) copySquads(army, true);
  for (const relative of config.crew_files ?? []) copy(relative, null);
  // The Company Commander trees, last.
  for (const seed of companyCommanders.seeds()) {
    // A Blitzkrieg file another build already wrote (the teams' tankmoving_penalties, which the stock tanks' orders name too) is theirs.
    for (const relative of [...seed.trees, ...seed.abilities, ...seed.orders, ...seed.entities]) {
      if (!stockHas(relative) && copier.kindOf(relative) === 'known') continue;
      // A stock file Blitzkrieg leaves as it is (the smoke launcher a stock tank's order names) is the stock game's.
      if (stockHas(relative) && !bkFile(relative)) continue;
      copy(relative, null);
    }
    for (const medals of Object.values(companyCommanders.config.armies[seed.army].rewards ?? {})) for (const medal of medals) copy(medal, null);
  }
  // The buildings' research (config research_more), which no copy's gate need name.
  // One the stock game has a file of, which it never sells (Level 3 Production), is named as the copy of Blitzkrieg's.
  for (const relative of Object.keys(config.research_more ?? {})) {
    const source = path.posix.join(path.posix.dirname(relative), path.posix.basename(relative).replace(copies.stock_prefix, ''));
    if (!stockHas(relative)) assert.equal(copy(source, null), relative, `config research_more: ${relative}`);
  }
  return {copier, squads, rewards, toggles};
}
// Two passes. The gate policy sees a requirement before the walk knows what the copies bring, so a condition
// on a Blitzkrieg file the copies bring anyway (the fire direction ability's Grille, the one retreat point a
// Feldwebel may place) read as Blitzkrieg-only state. The first pass finds what the copies bring; in the
// second, a requirement that names only such files is Hedgefire's state and stays (found 2026-12-10).
const brought = new Set(copyAll(gate).copier.files.keys());
droppedGates.length = 0;
const namesOnlyBrought = node => {
  const names = [];
  eachString(node, entry => { if (/\.lua$/i.test(entry.value)) names.push(toRelative(entry.value)); });
  // (A stock path whose Blitzkrieg version the copies take is one: the Commando Glider the Commandos gather at.)
  const blitzkriegOnly = names.filter(name => bkFile(name) && (!stockHas(name) || companyCommanders.fromBlitzkrieg.includes(name)));
  return blitzkriegOnly.length > 0 && blitzkriegOnly.every(name => brought.has(copyPath(name)));
};
const {copier, squads, rewards, toggles} = copyAll((node, inOr) => namesOnlyBrought(node) ? 'keep' : gate(node, inOr));
const {files, resolve, strings, nowhere} = copier;
assert.deepEqual(rewards.map(reward => reward.upgrade).sort(), Object.keys(config.rewards ?? {}).sort(), 'every reward is named by its army\'s squads');
assert.equal(nowhere.length, 0, `References to files that are nowhere (give each its file in config/blitzkrieg-copies.json team.references):\n${nowhere.join('\n')}`);

// A modifier on a type of unit whose type was emptied (a file Blitzkrieg never shipped) goes whole, so that it does not
// reach what it never named: the Defensive Operations node's two emplacements that are nowhere.
const emptiedModifiers = [];
for (const file of files.values()) {
  if (!file.dropped.length || !companyCommanders.nodeArmy(file.relative)) continue;
  (function walk(table) {
    for (const entry of table.entries ?? []) {
      if (!entry.value?.entries) continue;
      const typed = /^apply_to_(entity|squad|weapon)_type$/.test(get(entry.value, 'application_type') ?? '');
      if (typed && get(entry.value, 'target_type_name') === '') {
        emptiedModifiers.push(`${file.relative}: ${entry.name}`);
        entry.value = lib.instance('modifiers\\no_modifier.lua');
      } else walk(entry.value);
    }
  })(file.data);
}

const likeAction = (entries, action) => {
  const beside = entries.find(other => /no_action\.lua$/.test(other.value?.reference ?? ''));
  if (!beside) return null;
  beside.value = structuredClone(action.value);
  const modifiers = get(beside.value, 'modifiers').entries.filter(other => other.value?.entries);
  for (const other of modifiers) other.value = lib.instance('modifiers\\no_modifier.lua');
  return modifiers[0];
};

// What a node (or a research of config research_more) changes on a type of unit it changes on Hedgefire's copy of that unit too, where a building makes the copy beside
// the stock one (the Panzer IV and the Ostwind of the Sturm Armory, the British Staghound): the same modifier or action again, in
// a free slot of its table; where the modifiers fill theirs (the Blitzkrieg Assault's sixteen vehicles), in a like action beside theirs;
// where a node's own actions fill its table (the Panzer Elite's Experienced Tank Crews, sixteen vehicles), in a new entry after the last.
const appended = (table, entry) => {
  const prefix = entry.name.match(/^(.*?)\d+$/)?.[1];
  if (!prefix || prefix.startsWith('0x')) return null;
  const taken = new Set(table.entries.map(other => other.hash));
  let number = 1;
  while (taken.has(hash(`${prefix}${String(number).padStart(2, '0')}`))) number += 1;
  const name = `${prefix}${String(number).padStart(2, '0')}`;
  const added = {name, hash: hash(name), type: entry.type, value: null};
  table.entries.push(added);
  return added;
};
const twinTargets = [];
for (const file of files.values()) {
  if (!companyCommanders.nodeArmy(file.relative) && !config.research_more?.[file.from]) continue;
  const aimed = value => ['target_type_name', 'entity_type', 'squad_type'].map(name => [name, get(value, name)]).find(([, named]) => typeof named === 'string' && named);
  // Units config node_changes `reaches` adds to what a node's reinforcement reaches: the bunker a Wehrmacht player starts with.
  const also = Object.assign({}, ...Object.values(companyCommanders.config.armies).map(spec => spec.node_changes?.[file.from]?.reaches ?? {}));
  const freeIn = (entries, name) => entries.find(other => other.name.startsWith(name.replace(/\d+$/, '')) && /(no_modifier|no_action)\.lua$/.test(other.value?.reference ?? ''));
  (function walk(table, action = null, actions = null) {
    const entries = table.entries ?? [];
    const named = new Set(entries.filter(entry => entry.value?.entries && aimed(entry.value)).map(entry => toRelative(aimed(entry.value)[1])));
    for (const entry of [...entries]) {
      if (!entry.value?.entries) continue;
      const aim = aimed(entry.value);
      if (!aim) { walk(entry.value, ...(entry.name === 'modifiers' ? [action, actions] : [entry, entries])); continue; }
      const unit = toRelative(aim[1]);
      const twin = [path.posix.join(path.posix.dirname(unit), copies.stock_prefix + path.posix.basename(unit)), ...(also[unit] ?? [])]
        .find(other => (files.has(other) || also[unit]?.includes(other)) && !named.has(other));
      if (!twin || (also[unit]?.includes(twin) && !/reinforce_radius/.test(entry.value.reference))) continue;
      const free = freeIn(entries, entry.name) ?? (action ? likeAction(actions, action) : null) ?? appended(table, entry);
      assert(free, `${file.relative}: no free slot to change ${twin} as well`);
      free.value = structuredClone(entry.value);
      lib.setField(free.value, aim[0], toRef(twin));
      twinTargets.push({node: file.relative, unit, twin});
    }
  })(file.data);
}

// An order refused to a squad that holds an item Hedgefire left out (config drop: Blitzkrieg's retreat item) is refused to none: asked of no
// item at all, the engine refuses it to every squad (the officer's binoculars, 2026-12-18).
for (const file of files.values()) {
  if (!file.dropped.some(name => name.startsWith('slot_item/'))) continue;
  (function walk(table) {
    for (const entry of table.entries ?? []) {
      if (!entry.value?.entries) continue;
      if (entry.value.reference === 'requirements\\required_slot_item.lua' && get(entry.value, 'slot_item') === '' && get(entry.value, 'max_owned') === 0) entry.value = lib.instance('requirements\\required_none.lua');
      else walk(entry.value);
    }
  })(file.data);
}

// A structure's conditions stand in the first slots of its table: one in the fourth behind three empty ones is not asked (the emplaced
// le.IG 18, which Blitzkrieg's half-track sets up without the second phase; defences, 2026-12-23).
for (const spec of Object.values(companyCommanders.config.armies)) for (const relative of spec.entities) {
  const slots = tables(get(get(files.get(companyCommanders.copyPath(relative))?.data, 'requirement_ext'), 'requirement_table')).sort((a, b) => (a.name < b.name ? -1 : 1));
  const asked = slots.filter(entry => entry.value.reference !== 'requirements\\required_none.lua').map(entry => entry.value);
  slots.forEach((entry, i) => { entry.value = asked[i] ?? lib.instance('requirements\\required_none.lua'); });
}

// Squads, structures and research Blitzkrieg shows under another's name get their own (config company-commanders.json names).
for (const spec of Object.values(companyCommanders.config.armies)) for (const [relative, text] of Object.entries(spec.names ?? {})) {
  assert(files.has(relative), `config company-commanders.json names: ${relative} is no copy`);
  const {data} = files.get(relative);
  const route = [['squad_ui_ext'], ['ui_ext'], ['upgrade_bag', 'ui_info']].find(at => at.reduce(get, data));
  lib.setField(lib.fieldAt(data, route).value, 'screen_name', copier.ownString(text));
}
// And those it describes as another unit or with what it does not bring (config helps): a squad's, an order's or a node's help.
const HELP_AT = [['squad_ui_ext'], ['ui_ext'], ['ability_bag', 'ui_info'], ['upgrade_bag', 'ui_info']];
for (const spec of Object.values(companyCommanders.config.armies)) for (const [relative, text] of Object.entries(spec.helps ?? {})) {
  const copied = files.get(companyCommanders.copyPath(relative)) ?? files.get(relative);
  assert(copied, `config company-commanders.json helps: ${relative} is no copy`);
  const route = HELP_AT.find(at => at.reduce((table, name) => get(table, name), copied.data));
  assert(route, `config company-commanders.json helps: ${relative} has no help text`);
  lib.setField(lib.fieldAt(copied.data, route).value, 'help_text', copier.ownString(text));
}

// What an order takes to stand beside the orders of its unit in Hedgefire: a cell the unit has free, a timer of its own, a text that tells what it does where
// Blitzkrieg's is another order's (config company-commanders.json order_changes: a field of the ability's bag by its route, a text by its stock id or in words).
const TEXT_FIELD = /(^|\.)(screen_name|help_text|extra_text|ui_name|ui_usage_txt)$/;
for (const spec of Object.values(companyCommanders.config.armies)) for (const [order, changes] of Object.entries(spec.order_changes ?? {})) {
  const file = files.get(companyCommanders.copyPath(order));
  assert(file, `config company-commanders.json order_changes: ${order} is no copy`);
  for (const [route, value] of Object.entries(changes)) {
    const names = ['ability_bag', ...route.split('.')];
    lib.setField(lib.fieldAt(file.data, names.slice(0, -1)).value, names.at(-1), typeof value === 'string' && TEXT_FIELD.test(route) ? copier.ownString(value) : value);
  }
}
// Blitzkrieg shows some of them on a second page of the unit's orders, which the stock unit has no button for (the
// Captain's Victor Target for the mortars): that condition goes, and they stand on its one page.
// And an order that names its node alone, not the doctrine, shows once the node is bought: Blitzkrieg has an officer of his own per
// doctrine, where Hedgefire's stands in all three.
const SQUAD_PAGE = 'upgrade\\ability_lock_out_submenue.lua';
const namesUpgrade = (node, wanted) => node.reference === 'requirements\\required_player_upgrade.lua' && Boolean(get(node, 'upgrade_name')) && wanted(toRelative(get(node, 'upgrade_name')));
for (const spec of Object.values(companyCommanders.config.armies)) for (const order of new Set(Object.values(spec.added_orders ?? {}).flat())) {
  if (companyCommanders.paged(order)) continue;
  // An order another build wrote (the teams' tankmoving_penalties) keeps its own requirements.
  if (!files.has(companyCommanders.copyPath(order))) continue;
  const requirements = lib.fieldAt(files.get(companyCommanders.copyPath(order)).data, ['ability_bag', 'requirements']).value;
  for (const entry of tables(requirements)) {
    if (entry.value.reference === 'requirements\\required_squad_upgrade.lua' && get(entry.value, 'upgrade_name') === SQUAD_PAGE) entry.value = lib.instance('requirements\\required_none.lua');
  }
  const doctrines = new Set(spec.companies.map(company => `upgrade/${company}.rgd`));
  if (tables(requirements).some(entry => namesUpgrade(entry.value, upgrade => doctrines.has(upgrade)) && /display/.test(get(entry.value, 'reason')))) continue;
  for (const entry of tables(requirements)) if (namesUpgrade(entry.value, upgrade => companyCommanders.nodeArmy(upgrade) !== null)) lib.setField(entry.value, 'reason', 'usage_and_display');
}

// An order to gather shows while the officer, the glider or the point it leads to stands, and an officer's order to set a point while none does, so that
// the two take turns in one cell (Blitzkrieg greys them): the condition on the thing is one on the button too. The point an officer may not set twice is
// the one his order sets: Blitzkrieg's Luftwaffe command squad names the other company's, and could set one after another. Its line of use is the stock one for
// a place: Blitzkrieg's tells the player to throw a grenade.
const STANDS = /^abilities\/(retreat_to_|\w+_place_retreat_point)/;
const USE_AT_A_PLACE = 90150;
for (const file of files.values()) {
  if (!STANDS.test(file.from)) continue;
  const asked = tables(lib.fieldAt(file.data, ['ability_bag', 'requirements']).value).filter(entry => /required_(entity|binary_expr|unary_expr)\.lua$/.test(entry.value.reference ?? ''));
  assert(asked.length, `${file.from}: asks for nothing that stands`);
  for (const entry of asked) lib.setField(entry.value, 'reason', 'usage_and_display');
  if (!/_place_retreat_point/.test(file.from)) continue;
  lib.setField(lib.field(file.data, 'ability_bag').value, 'ui_usage_txt', USE_AT_A_PLACE);
  const sets = new Set();
  (function walk(table) {
    for (const entry of tables(table)) {
      if (/spawn_entity\.lua$/.test(entry.value.reference ?? '')) sets.add(get(entry.value, 'entity_blueprint'));
      walk(entry.value);
    }
  })(lib.fieldAt(file.data, ['ability_bag', 'action_list']).value);
  const barred = asked.filter(entry => /unary/.test(entry.value.reference)).flatMap(entry => tables(get(entry.value, 'requirement_table'))).filter(entry => /required_entity\.lua$/.test(entry.value.reference ?? ''));
  assert(sets.size === 1 && barred.length === 1, `${file.from}: sets ${sets.size} things and asks that ${barred.length} do not stand`);
  lib.setField(barred[0].value, 'entity_blueprint_name', [...sets][0]);
}

// An upgrade a node opens asks for no more men than its stock squad has (the Pioneers' MP40s: Blitzkrieg's four, the stock two).
for (const spec of Object.values(companyCommanders.config.armies)) for (const [unit, upgrades] of Object.entries(spec.added_upgrades ?? {})) {
  if (!unit.startsWith('sbps/')) continue;
  const men = tables(get(get(lib.parse(lib.readVanilla(unit)).gameData, 'squad_loadout_ext'), 'unit_list')).filter(row => get(get(row.value, 'type'), 'type')).reduce((sum, row) => sum + (get(row.value, 'num') ?? 1), 0);
  for (const upgrade of upgrades.filter(one => files.has(companyCommanders.copyPath(one)))) for (const entry of tables(lib.fieldAt(files.get(companyCommanders.copyPath(upgrade)).data, ['upgrade_bag', 'requirements']).value)) {
    if (entry.value.reference === 'requirements\\required_number_of_squad_members.lua' && get(entry.value, 'number_of_members') > men) lib.setField(entry.value, 'number_of_members', men);
  }
}

// The infantry's cards (scripts/lib/command-cards.js): where Blitzkrieg's orders and packages stand, and the variants of an order one unit
// shows elsewhere than the others.
for (const [order, card] of Object.entries(commandCards.config.copies)) {
  const file = files.get(companyCommanders.copyPath(order));
  assert(file, `config command-cards.json copies: ${order} is no copy of this build`);
  commandCards.setCard(commandCards.bagOf(file.data), card, order);
}
const cardVariants = commandCards.variantFiles(order => {
  const copied = files.get(companyCommanders.copyPath(order)) ?? files.get(order);
  if (copied && !stockHas(copied.relative)) return {source: copied.from, original: copied.original, data: structuredClone(copied.data)};
  if (!stockHas(order)) return {source: order, original: lib.readSource(order), data: structuredClone(lib.parse(lib.readSource(order)).gameData)};
  return {source: null, original: lib.readVanilla(order), data: companyCommanders.stockOrder(order)};
});
// The copied squads and soldiers whose card the settings change (the stock ones': scripts/lib/company-commanders.js), those with added orders (config officers.json)
// with these first.
for (const file of files.values()) if (!stockHas(file.relative)) companyCommanders.regate(file.relative, file.data) ?? commandCards.applyUnit(file.relative, file.data);
// The converted houses' page button and the Airborne Company's conversion (scripts/lib/forward-hqs.js).
forwardHqs.applyToggle(files.get(forwardHqs.config.page_toggle).data, config.submenu_icons);
forwardHqs.applyAirborne(files.get(forwardHqs.config.conversions.airborne).data);
// And the copied builders' and structures' build menus.
for (const file of files.values()) if (!stockHas(file.relative)) buildMenus.apply(file.relative, file.data);
for (const name of buildMenus.names()) assert(stockHas(name) || files.has(name), `config defences-and-research.json menus: ${name} is no file of the mod`);
// A squad that holds its position never retreats unless its retreat ends the order, which Blitzkrieg forgot on three of its squads that
// have it (the airborne medics and scouts, the Wehrmacht field medics; found 2026-12-23).
for (const file of files.values()) {
  if (!file.relative.startsWith('sbps/') || stockHas(file.relative)) continue;
  const holds = (get(get(file.data, 'squad_ability_ext'), 'abilities')?.entries ?? []).filter(entry => typeof entry.value === 'string')
    .map(entry => toRelative(entry.value)).filter(order => /^abilities\/hold_ground/.test(order));
  const retreat = get(get(file.data, 'squad_retreat_ext'), 'actions');
  for (const order of retreat ? holds : []) {
    if (tables(retreat).some(entry => toRelative(get(entry.value, 'ability_to_stop') ?? '') === order)) continue;
    const free = tables(retreat).find(entry => /no_action\.lua$/.test(entry.value.reference ?? ''));
    assert(free, `${file.relative}: no free action to end ${order} as it retreats`);
    const stop = lib.instance('action\\ability_action\\stop_ability_action.lua');
    lib.setField(stop, 'ability_to_stop', toRef(order));
    free.value = stop;
  }
}

// A limit on how many a player owns names the squad itself: a copy under the stock prefix names its stock twin, which nobody
// makes there, so that the limit never held (found 2026-12-17: the AVRE, the Staghound, the Tiger aces).
for (const file of files.values()) {
  if (!file.relative.startsWith('sbps/') || !path.posix.basename(file.relative).startsWith(copies.stock_prefix)) continue;
  const twin = toRef(path.posix.join(path.posix.dirname(file.relative), path.posix.basename(file.relative).slice(copies.stock_prefix.length)));
  (function walk(table) {
    for (const entry of table.entries ?? []) {
      if (entry.value?.entries) walk(entry.value);
      else if (entry.name === 'squad_name' && typeof entry.value === 'string' && entry.value.toLowerCase() === twin.toLowerCase()) entry.value = toRef(file.relative);
    }
  })(get(file.data, 'squad_requirement_ext') ?? {});
}

// The gates on a tree node whose name a stock file also has (the gate above saw only Blitzkrieg-only state):
// each the node's doctrine as well (the owner's decision of 2026-12-09: choosing the doctrine is enough),
// but a node Blitzkrieg keeps as the stock one (its version has the stock node's screen name: the British
// royal_engineers_11), which Hedgefire's stock tree holds, stays: its state is Hedgefire's.
const treeNodes = [];
const stockNodes = [];
const isStockNode = upgrade => stockHas(upgrade)
  && sameUpgrade(lib.parse(lib.readVanilla(upgrade)).gameData, lib.parse(bkFile(upgrade) ? readBk(upgrade) : lib.readVanilla(upgrade)).gameData);
for (const file of files.values()) {
  (function walk(table) {
    for (const entry of table.entries ?? []) {
      if (!entry.value?.entries) continue;
      const node = entry.value;
      const named = node.reference === 'requirements\\required_player_upgrade.lua' ? get(node, 'upgrade_name') : null;
      const upgrade = typeof named === 'string' && named ? toRelative(named) : null;
      if (upgrade && companyCommanders.nodeArmy(upgrade)) { walk(node); continue; }
      if (upgrade && TREE_NODE.test(upgrade) && isStockNode(upgrade)) stockNodes.push({file: file.relative, node: upgrade});
      else if (upgrade && TREE_NODE.test(upgrade)) {
        const doctrine = doctrineOf(upgrade);
        assert(doctrine, `${file.relative}: no doctrine for the tree node ${upgrade} (config commander_node_pattern)`);
        lib.setField(node, 'upgrade_name', toRef(doctrine));
        treeNodes.push({file: file.relative, node: upgrade, doctrine});
      }
      walk(node);
    }
  })(file.data);
}

// --- Research of one company --------------------------------------------------------------------------------
// Research that opens a thing of one company alone shows to that company (config research_companies: the US mines, whose M1A1 mine is
// Hedgefire's stock mine, so that the research opens the Armor Company's Teller mine).
for (const [research, company] of Object.entries(config.research_companies ?? {})) {
  const file = files.get(research);
  assert(file, `config research_companies: ${research} is no copy of this build`);
  const free = tables(lib.fieldAt(file.data, ['upgrade_bag', 'requirements']).value).find(entry => entry.value.reference === 'requirements\\required_none.lua');
  free.value = lib.instance('requirements\\required_player_upgrade.lua');
  lib.setField(free.value, 'upgrade_name', toRef(company));
  lib.setField(free.value, 'reason', 'usage_and_display');
}

// --- Display gates ------------------------------------------------------------------------------------------
// Two squads Blitzkrieg gives one cell show as alternatives, by doctrine or reward; where a doctrine shows
// both, one button would cover the other (the Royal Engineers see the Achilles and the Royal Artillery's
// Churchill in the Armoured Command truck's cell 4). config display_gates: per copied squad, the player
// upgrades that hide its button (a requirement on the upgrade absent, reason display).
const displayGates = [];
for (const [squad, upgrades] of Object.entries(config.display_gates ?? {})) {
  const file = files.get(squad);
  assert(file, `config display_gates: ${squad} is no copy of this build`);
  const requirements = lib.fieldAt(file.data, ['squad_requirement_ext', 'requirement_table']).value;
  for (const upgrade of upgrades) {
    const node = lib.instance('requirements\\required_player_upgrade.lua');
    lib.setField(node, 'upgrade_name', toRef(upgrade));
    lib.setField(node, 'is_present', false);
    lib.setField(node, 'reason', 'display');
    weaponProduction.putRequirement(requirements, node, squad);
    displayGates.push({squad, hidden_by: upgrade});
  }
}

// --- The stock scale ----------------------------------------------------------------------------------------
// The data of a squad's vehicle: the entity of its first loadout row.
const entityOf = (squadData, read) => {
  const row = tables(get(get(squadData, 'squad_loadout_ext'), 'unit_list')).map(entry => get(get(entry.value, 'type'), 'type')).find(Boolean);
  assert(row, 'a squad without a loadout entity');
  return toRelative(row);
};
const stockData = relative => lib.parse(lib.readVanilla(relative)).gameData;
const bkData = relative => lib.parse(bkFile(relative) ? readBk(relative) : lib.readVanilla(relative)).gameData;
// A ratio needs the number on both sides of its reference: a number whose reference is 0 in either game
// (the stock CCKW truck costs no manpower) takes the reference config number_references gives it.
const noRatio = [];
const scaledEntities = new Map();  // copy path -> the squad that scaled it
const NOT_COPIED = 'the entity is no copy of this build';
// The numbers of one entity of a squad, by the squad's reference; config number_references gives another reference for a number, or null to keep
// Blitzkrieg's (no stock vehicle has it: none costs munitions), by the squad or, before it, by the man (an officer's guards have the health of their kind).
function scaleEntity(squad, entity, routes) {
  const file = files.get(entity);
  scaledEntities.set(entity, squad.file);
  assert(squad.reference && stockHas(squad.reference), `${squad.file}: config references names no stock squad for it`);
  const changes = {};
  const references = {};
  const own_references = {...(config.number_references?.[squad.file] ?? {}), ...(config.number_references?.[entity] ?? {})};
  for (const route of routes) {
    const own = leaf(file.data, route);
    if (typeof own !== 'number' || own === 0) continue;
    const reference = route in own_references ? own_references[route] : squad.reference;
    if (reference === null) { references[route] = null; continue; }
    const referenceEntity = entityOf(stockData(reference));
    const stock = leaf(stockData(referenceEntity), route);
    const theirs = leaf(bkData(referenceEntity), route);
    if (!stock || !theirs) { noRatio.push(`${squad.file} ${route}: ${reference} has ${stock} in the stock data, ${theirs} in Blitzkrieg's`); continue; }
    if (reference !== squad.reference) references[route] = reference;
    const value = own * stock / theirs;
    setLeaf(file.data, route, Math.fround(value));
    if (round(own) !== round(value)) changes[route] = [round(own), round(value)];
  }
  return {reference: squad.reference, ...(Object.keys(references).length ? {number_references: references} : {}), changes};
}
for (const squad of squads) {
  const {data} = files.get(squad.copy);
  const routes = [...config.scale.entity, ...(squad.crew ? config.scale.crew : [])];
  squad.entity = entityOf(data);
  squad.scale = !files.has(squad.entity) ? NOT_COPIED : scaledEntities.has(squad.entity) ? {scaled_by: scaledEntities.get(squad.entity)} : scaleEntity(squad, squad.entity, routes);
  // The squad's other men too (a leader, a loader, an officer's guards): until 2026-12-24 only the first kind was scaled, so that the anti-tank squad's
  // loaders had Blitzkrieg's 80 hit points beside their gunners' 61.
  const others = [...new Set(tables(get(get(data, 'squad_loadout_ext'), 'unit_list')).map(row => get(get(row.value, 'type'), 'type')).filter(Boolean).map(toRelative))]
    .filter(entity => /\/soldiers\//.test(entity) && entity !== squad.entity && files.has(entity) && !scaledEntities.has(entity));
  if (others.length) squad.others = Object.fromEntries(others.map(entity => [entity, scaleEntity(squad, entity, routes).changes]));
}
// What the commander trees brought, on the same scale (config company-commanders.json armies[].references): a squad's
// entity against its stock reference squad's, the pricing of a soldier by his squad's; an emplacement's against a stock
// emplacement. null keeps Blitzkrieg's numbers (nothing stock does that, or the squad only serves a gun).
const treeScales = [];
const unscaled = [];
const treeReferences = new Map(Object.values(companyCommanders.config.armies).flatMap(army => Object.entries(army.references)));
// Whoever the walk met them by: a vehicle's gate names a node, and the node the squads it changes (found 2026-12-17).
const placedSquads = new Set(squads.map(squad => squad.copy));
for (const relative of [...files.keys()].filter(name => /^(sbps|ebps)\//.test(name) && !placedSquads.has(name)).sort()) {
  const isSquad = relative.startsWith('sbps/');
  if (!isSquad && !/\/buildings\//.test(relative) && !treeReferences.has(relative)) continue;
  if (/\/heavy_weapon_capture_/.test(relative)) continue;
  if (!treeReferences.has(relative)) { unscaled.push(relative); continue; }
  // {reference, numbers}: another reference for single numbers (the Pantherturm: a bunker's health, an emplacement's price), null for
  // Blitzkrieg's own, or the number itself (road blocks, which the stock game gives away).
  const named = treeReferences.get(relative);
  const reference = named?.reference ?? named;
  if (reference === null) { treeScales.push({file: relative, kept: true}); continue; }
  const entities = isSquad ? [...new Set(tables(get(get(files.get(relative).data, 'squad_loadout_ext'), 'unit_list'))
    .map(entry => get(get(entry.value, 'type'), 'type')).filter(Boolean).map(toRelative))] : [relative];
  for (const entity of entities) {
    const file = files.get(entity);
    // A soldier the production buildings' squads brought first (the Commandos', by the Field Support Truck's) counts too.
    if (!file) { treeScales.push({file: relative, entity, scale: NOT_COPIED}); continue; }
    if (scaledEntities.has(entity)) { treeScales.push({file: relative, entity, scale: {scaled_by: scaledEntities.get(entity)}}); continue; }
    scaledEntities.set(entity, relative);
    const changes = {};
    for (const route of [...config.scale.entity, ...config.scale.crew]) {
      const from = named?.numbers && route in named.numbers ? named.numbers[route] : reference;
      if (from === null) continue;
      if (typeof from === 'number') { changes[route] = [leaf(file.data, route), from]; setLeaf(file.data, route, from); continue; }
      const referenceEntity = isSquad ? entityOf(stockData(from)) : from;
      const own = leaf(file.data, route);
      const stock = leaf(stockData(referenceEntity), route);
      const theirs = leaf(bkData(referenceEntity), route);
      if (typeof own !== 'number' || own === 0 || !stock || !theirs) continue;
      const value = own * stock / theirs;
      setLeaf(file.data, route, Math.fround(value));
      if (round(own) !== round(value)) changes[route] = [round(own), round(value)];
    }
    treeScales.push({file: relative, entity, reference, changes});
  }
}
// A node that changes a price by so many points changes it by Blitzkrieg's share of it (config node_changes scaled_costs): 100
// manpower off a bunker of 550 is 27 off the stock bunker of 150; an upgrade's price likewise (the Panzer Elite's cheaper weapons).
const scaledCosts = [];
for (const spec of Object.values(companyCommanders.config.armies)) for (const [node, change] of Object.entries(spec.node_changes ?? {})) {
  if (!change.scaled_costs) continue;
  (function walk(table) {
    for (const entry of table.entries ?? []) {
      if (!entry.value?.entries) continue;
      const [, upgrade, cost] = /^modifiers\\(upgrade_)?cost_(manpower|fuel|munition)_modifier\.lua$/.exec(entry.value.reference ?? '') ?? [];
      const target = cost && get(entry.value, 'target_type_name');
      if (!target || get(entry.value, 'usage_type') !== 'addition' || !get(entry.value, 'value')) { walk(entry.value); continue; }
      const route = `${upgrade ? 'upgrade_bag' : 'cost_ext'}.time_cost.cost.${cost}`;
      const relative = toRelative(target);
      const modFile = path.join(lib.source, relative);
      const mine = leaf(files.get(relative)?.data ?? (stockHas(relative) ? stockData(relative) : lib.parse(fs.readFileSync(modFile)).gameData), route);
      const theirs = leaf(bkData(files.get(relative)?.from ?? relative), route);
      const own = get(entry.value, 'value');
      const value = theirs ? Math.round(own * mine / theirs) : own;
      lib.setField(entry.value, 'value', value);
      if (value !== own) scaledCosts.push({node, target: relative, cost, change: [round(own), value]});
    }
  })(files.get(companyCommanders.copyPath(node)).data);
}
assert.equal(unscaled.length, 0, `Squads and emplacements of the commander trees without a reference (config/company-commanders.json references):\n${unscaled.join('\n')}`);
assert.equal(noRatio.length, 0, `Numbers without a ratio (give each a reference in config/blitzkrieg-vehicles.json number_references):\n${noRatio.join('\n')}`);

// A call for troops brings no squad dearer than its budget (points_total), and says nothing: the Combat Support's 500 for an Urban
// Assault Squad of 360 in Blitzkrieg, 510 on the stock scale (found 2026-12-17). Its budget grows by the same share.
const squadPrice = (squadData, read) => tables(get(get(squadData, 'squad_loadout_ext'), 'unit_list')).reduce((sum, row) => {
  const entity = get(get(row.value, 'type'), 'type');
  return entity ? sum + (get(row.value, 'num') ?? 1) * (leaf(read(toRelative(entity)), 'cost_ext.time_cost.cost.manpower') ?? 0) : sum;
}, 0);
const here = relative => files.get(relative)?.data ?? (fs.existsSync(path.join(lib.source, relative)) ? lib.parse(fs.readFileSync(path.join(lib.source, relative))).gameData : stockData(relative));
// An emplacement holds the squad it comes with: the squad's hold type is one the structure takes, and its gun is none that builders put up by
// itself. Else the gun stands beside an empty emplacement (the stock crews of the 105 mm, the 88 mm and the Flakvierling, 2026-12-17 to 23).
for (const file of files.values()) {
  const takes = (get(get(file.data, 'hold_ext'), 'acceptable_types')?.entries ?? []).filter(entry => entry.name !== '$REF').map(entry => path.win32.basename(String(entry.value), '.lua'));
  const crews = [];
  (function walk(table) {
    for (const {name, value} of table?.entries ?? []) {
      if (value?.entries) walk(value);
      else if (name === 'squad_blueprint' && value) crews.push(toRelative(value));
    }
  })(get(get(file.data, 'construction_ext'), 'on_construction_actions'));
  if (!takes.length) continue;
  for (const crew of crews) {
    const squad = here(crew);
    const held = get(get(squad, 'squad_holdable_ext'), 'hold_type');
    assert(takes.includes(held), `${file.relative}: its squad ${crew} holds ${held || 'nothing'}, the structure takes ${takes.filter(Boolean).join(', ')}: name Blitzkrieg's squad and gun in from_blitzkrieg`);
    const gun = here(toRelative(get(get(tables(get(get(squad, 'squad_loadout_ext'), 'unit_list'))[0].value, 'type'), 'type')));
    assert(!get(get(gun, 'construction_ext'), 'on_construction_squad'), `${file.relative}: the gun of its squad ${crew} is one builders put up by itself`);
  }
}

const budgets = [];
for (const file of files.values()) {
  if (!file.relative.startsWith('abilities/')) continue;
  (function walk(table) {
    for (const entry of table.entries ?? []) {
      if (!entry.value?.entries) continue;
      if (entry.value.reference !== 'action\\ability_action\\reinforcements_action.lua') { walk(entry.value); continue; }
      const budget = get(entry.value, 'points_total');
      const called = (get(entry.value, 'squad_table')?.entries ?? []).filter(slot => /^squad_\d+$/.test(slot.name) && slot.value).map(slot => toRelative(slot.value));
      const share = Math.max(1, ...called.map(squad => {
        const mine = squadPrice(here(squad), here);
        const theirs = squadPrice(bkData(files.get(squad)?.from ?? squad), bkData);
        return mine > budget && theirs > 0 && theirs <= budget ? mine / theirs : 1;
      }));
      if (share === 1) continue;
      lib.setField(entry.value, 'points_total', Math.ceil(budget * share));
      budgets.push({ability: file.relative, squads: called, budget: [budget, Math.ceil(budget * share)]});
    }
  })(file.data);
}

// Every weapon this build copied, wherever a copy names it (a hardpoint, an upgrade's add_weapon, the slot
// item an ammunition ability gives, a barrage, a wreck's cook-off): the shared weapon scale against the
// reference of the first config weapon_references entry its Blitzkrieg path matches, a weapon both games
// hold, so that the ratio is Blitzkrieg's own; `ranges` names the stock weapon whose ranges it takes, or
// null to keep Blitzkrieg's (absent: the reference's); `range_factor` multiplies them after (a long-range
// mode reaches as much farther than its gun as in Blitzkrieg); a null reference keeps Blitzkrieg's numbers
// (no stock weapon does that). A weapon a team's copy holds is the team's, scaled there.
const weapons = [];
const unreferenced = [];
const misfit = [];
for (const file of [...files.values()].filter(item => item.relative.startsWith('weapon/')).sort((a, b) => a.relative.localeCompare(b.relative))) {
  const entry = config.weapon_references.find(item => new RegExp(item.pattern).test(file.from));
  if (!entry) { unreferenced.push(file.from); continue; }
  if (entry.reference === null) { weapons.push({weapon: file.relative, kept: 'no stock weapon of its role'}); continue; }
  for (const reference of [entry.reference, entry.ranges].filter(Boolean)) {
    assert(stockHas(reference) && bkFile(reference), `${entry.pattern}: ${reference} must be a stock weapon Blitzkrieg holds too`);
  }
  const ranges = entry.ranges === null ? null : referenceBags(entry.ranges ?? entry.reference).stock;
  const scaled = scale(lib.field(file.data, 'weapon_bag').value, referenceBags(entry.reference), ranges, entry.range_factor ?? 1);
  // A reference that hits otherwise (an area round against a direct hit) leaves the damage on Blitzkrieg's
  // scale: every vehicle weapon takes one that hits as it does.
  if (scaled.ratios?.hit_alike === false) misfit.push(`${file.from}: ${entry.reference} does not hit as it does`);
  weapons.push({weapon: file.relative, reference: entry.reference, ...(entry.ranges !== undefined ? {ranges: entry.ranges} : {}),
    ...(entry.range_factor ? {range_factor: entry.range_factor} : {}), ...scaled});
}
assert.equal(misfit.length, 0, `Weapon references that hit otherwise (config/blitzkrieg-vehicles.json weapon_references):\n${misfit.join('\n')}`);
assert.equal(unreferenced.length, 0, `Weapons without a reference (config/blitzkrieg-vehicles.json weapon_references):\n${unreferenced.join('\n')}`);
const unusedPatterns = config.weapon_references.filter(item => ![...files.values()].some(file => file.relative.startsWith('weapon/') && new RegExp(item.pattern).test(file.from)));
assert.equal(unusedPatterns.length, 0, `weapon_references entries no copy matches: ${unusedPatterns.map(item => item.pattern).join(', ')}`);

// --- Veterancy icons ----------------------------------------------------------------------------------------
// The copies' ranks 1 to 3 show their army's stock vehicle icons (icon, taskbar icon and kicker: config
// veterancy_icon_squads), as every Hedgefire vehicle does: Blitzkrieg's own textures
// (odds/veterancy_gnrc_vehicle_lv3_4, even the British kicker on a US tank) have no ranks 4 and 5, which the
// veterancy layer adds from the stock family. Not the scale reference's: the British vehicles show none.
// An army outside Hedgefire's veterancy scope (the British, whose officers alone earn ranks: docs/veterancy.md)
// gives its copies the whole rank table of its stock vehicle instead, as every vehicle of that army in
// Hedgefire: Blitzkrieg's British vehicles earn combat ranks 1 to 4, the stock ones none (plan
// docs/plans/2026-12-10-blitzkrieg-vehicles-british.md, ruling 7).
const RANK_ICONS = ['icon_name', 'taskbar_icon_name', 'kicker_icon_name'];
const veterancyIcons = [];
// A Tank Commander keeps his own ranks, an officer's (the British too): they are what his tank gains from him.
const treeVehicles = [...files.keys()].filter(relative => !placedSquads.has(relative)).map(relative => ({copy: relative, army: /^sbps\/races\/([^/]+)\/vehicles\//.exec(relative)?.[1]})).filter(item => item.army);
for (const squad of [...squads.filter(item => !item.crew), ...treeVehicles]) {
  const iconSquad = config.veterancy_icon_squads?.[squad.army];
  assert(iconSquad && stockHas(iconSquad), `${squad.army}: config veterancy_icon_squads names no stock squad`);
  const ranks = get(get(files.get(squad.copy).data, 'squad_veterancy_ext'), 'veterancy_rank_info');
  const stockRanks = get(get(stockData(iconSquad), 'squad_veterancy_ext'), 'veterancy_rank_info');
  if (!ranks || !stockRanks) continue;
  if (!veterancy.config.scope.races.includes(squad.army)) {
    lib.field(lib.field(files.get(squad.copy).data, 'squad_veterancy_ext').value, 'veterancy_rank_info').value = structuredClone(stockRanks);
    veterancyIcons.push({squad: squad.copy, ranks: `the whole table of ${iconSquad}`});
    continue;
  }
  for (const name of ['veterancy_rank_01', 'veterancy_rank_02', 'veterancy_rank_03']) {
    const rank = get(ranks, name);
    const stock = get(stockRanks, name);
    if (!rank || !stock) continue;
    for (const field of RANK_ICONS) {
      const value = get(stock, field);
      if (typeof value === 'string' && get(rank, field) !== value) {
        veterancyIcons.push({squad: squad.copy, rank: name, field, from: get(rank, field), to: value});
        lib.setField(rank, field, value);
      }
    }
  }
}

// The squads of the commander trees keep their own ranks; one whose ranks show no icon (the Airborne's medic) shows its
// army's line infantry's (config company-commanders.json rank_icon_squad).
const LINE_SQUADS = new Map(Object.entries(companyCommanders.config.armies).map(([army, spec]) => [army, spec.rank_icon_squad]));
for (const file of files.values()) {
  const line = LINE_SQUADS.get(/^sbps\/races\/([^/]+)\/soldiers\//.exec(file.relative)?.[1]);
  const ranks = line && get(get(file.data, 'squad_veterancy_ext'), 'veterancy_rank_info');
  if (!ranks) continue;
  const stockRanks = get(get(stockData(line), 'squad_veterancy_ext'), 'veterancy_rank_info');
  for (const name of ['veterancy_rank_01', 'veterancy_rank_02', 'veterancy_rank_03']) {
    const rank = get(ranks, name);
    if (!rank || !get(rank, 'experience_value')) continue;
    for (const field of RANK_ICONS) {
      const value = get(get(stockRanks, name), field);
      if (get(rank, field) !== '' || typeof value !== 'string' || !value) continue;
      veterancyIcons.push({squad: file.relative, rank: name, field, from: '', to: value});
      lib.setField(rank, field, value);
    }
  }
}

// A hidden support building still enables the taskbar's armory shortcut. Only the
// listed squad purchases and orders may use a Stonewall HQ in place of that building.
for (const side of Object.values(lib.readConfig('stonewall.json').sides)) {
  for (const relative of side.base_orders) {
    const data = files.get(relative).data;
    const bag = get(data, relative.startsWith('upgrade/') ? 'upgrade_bag' : 'ability_bag');
    const slots = get(bag, 'requirements').entries.filter(entry =>
      entry.value?.reference === 'requirements\\required_structure.lua' && get(entry.value, 'structure_name') === toRef(side.base));
    assert.equal(slots.length, 1, `${relative}: expected one support building requirement`);
    const normal = slots[0].value;
    const hq = structuredClone(normal);
    lib.setField(hq, 'structure_name', toRef(side.headquarters.file));
    const either = lib.instance('requirements\\required_binary_expr.lua');
    lib.setField(either, 'operation', 'or');
    lib.setField(either, 'reason', get(normal, 'reason'));
    lib.replaceNode(get(either, 'requirement_table_1'), 'required_1', normal);
    lib.replaceNode(get(either, 'requirement_table_2'), 'required_1', hq);
    slots[0].value = either;
  }
}

// --- The squad layers, then the bytes ----------------------------------------------------------------------
const layers = [];
for (const file of files.values()) {
  const applied = applyLayers(file.relative, file.data, resolve);
  if (applied.length) layers.push({file: file.relative, layers: applied});
}
const planned = [...files.values()].map(({relative, from, original, data, gates}) => ({relative, from, candidate: lib.rebuild(original, data), gates}));
// The construction types the copies name that only Blitzkrieg defines (type_construction: an empty file whose name is the type): without
// one, a builder's menu of that type and what it holds are not there (the 101st's engineers' M2 mine, the Gebirgsjaeger's S-mine, the
// sabotage squad's Teller mine; found 2026-12-18, company_commanders_panzer_elite).
const constructionTypes = new Set();
for (const file of files.values()) {
  (function walk(table) {
    for (const entry of table.entries ?? []) {
      if (entry.value?.entries) walk(entry.value);
      else if (entry.name === 'construction_type' && typeof entry.value === 'string' && entry.value) constructionTypes.add(entry.value.toLowerCase());
    }
  })(file.data);
}
for (const type of [...constructionTypes].sort()) {
  const relative = `type_construction/${type}.rgd`;
  if (stockHas(relative) || buildMenus.types.includes(type)) continue;
  assert(bkFile(relative), `${relative}: a copy names a construction type neither the stock game nor Blitzkrieg defines`);
  planned.push({relative, from: relative, candidate: readBk(relative), gates: 0});
}

// Hedgefire's own menus (config defences-and-research.json menus.types), empty files as the stock ones.
for (const type of buildMenus.types) planned.push({relative: `type_construction/${type}.rgd`, from: null, candidate: lib.readVanilla('type_construction/tp_construction_engineer_basic.rgd'), gates: 0});

// The unit types and shared timers the mod's files name that only Blitzkrieg registers (config blitzkrieg-copies.json registered_names).
for (const folder of ['type_unit_class', 'shared_timers']) for (const name of copies.registered_names[folder]) {
  const relative = `${folder}/${name}.rgd`;
  assert(!stockHas(relative) && bkFile(relative), `${relative}: config registered_names: the stock game has it, or Blitzkrieg has not`);
  if (!files.has(relative)) planned.push({relative, from: relative, candidate: readBk(relative), gates: 0});
}

// --- Stock files ----------------------------------------------------------------------------------------------
// A stock squad Blitzkrieg makes buildable, or a copy whose vehicle is a stock entity, whose stock entity has
// no price where Blitzkrieg's version of it has one (the CCKW truck and the Wehrmacht's Opel Blitz: no player
// builds them in the stock game; the King Tiger of Blitzkrieg's Tiger ace: the stock game calls it in, at no
// fuel and no time) takes Blitzkrieg's on the stock scale: per number, config stock_prices names the reference
// squad of its ratio; any other number keeps the stock entity's. The build fails on such a squad whose entity
// lacks a number Blitzkrieg's has and that stock_prices does not price. An entity two squads field (the Panzer
// Elite's stock Panzer IV: Blitzkrieg's Tank Hunter Panzer IV and its copy of the stock squad) is priced once,
// by the first.
const stockSquads = config.inventory.flatMap(entry => entry.squads.filter(squad => squad.stock).map(squad => squad.file));
const stockEntities = [...stockSquads.map(squad => ({squad, entity: entityOf(stockData(squad))})),
  ...squads.filter(squad => squad.scale === NOT_COPIED && stockHas(squad.entity)).map(squad => ({squad: squad.file, entity: squad.entity}))]
  .filter((item, index, all) => all.findIndex(other => other.entity === item.entity) === index);
const priced = [];
for (const {squad, entity} of stockEntities) {
  const routes = config.scale.entity.filter(route => !leaf(stockData(entity), route) && leaf(bkData(entity), route));
  const prices = config.stock_prices?.[squad] ?? {};
  assert.deepEqual(Object.keys(prices).sort(), routes.sort(), `${squad}: config stock_prices must price ${routes.join(', ') || 'nothing'}`);
  if (!routes.length) continue;
  const original = lib.readVanilla(entity);
  const data = structuredClone(lib.parse(original).gameData);
  const changes = {};
  for (const route of routes) {
    const referenceEntity = entityOf(stockData(prices[route]));
    const stock = leaf(stockData(referenceEntity), route);
    const theirs = leaf(bkData(referenceEntity), route);
    assert(stock && theirs, `${squad} ${route}: ${prices[route]} has ${stock} in the stock data, ${theirs} in Blitzkrieg's`);
    const value = leaf(bkData(entity), route) * stock / theirs;
    setLeaf(data, route, Math.fround(value));
    changes[route] = [leaf(bkData(entity), route), round(value), prices[route]];
  }
  applyLayers(entity, data, resolve);
  planned.push({relative: entity, from: null, candidate: lib.rebuild(original, data), gates: 0});
  priced.push({squad, entity, changes});
}
// The stock files around the commander trees (scripts/lib/company-commanders.js): the race blueprints and the points'
// prices, this build's alone. The stock files that ask for a stock node come with the building layer's below.
for (const relative of commandCards.config.marks.files) planned.push({relative, from: null, candidate: lib.readVanilla(commandCards.config.marks.template), gates: 0});
for (const {relative, template} of forwardHqs.marks()) planned.push({relative, from: null, candidate: fs.existsSync(path.join(lib.vanilla, template)) ? lib.readVanilla(template) : readBk(template), gates: 0});
for (const {relative, from, original, data} of cardVariants) planned.push({relative, from, candidate: lib.rebuild(original, data), gates: 0});
for (const {relative, data} of companyCommanders.stockFiles()) planned.push({relative, from: null, candidate: lib.rebuild(lib.readVanilla(relative), data), gates: 0});
// The building layer's files no other build writes (scripts/lib/blitzkrieg-vehicles.js): the mod source
// lacks them or holds the stock bytes or this build's earlier output (the Tank Depot). Each the stock file
// with every layer that reaches it.
function writtenHere(relative) {
  if (!stockHas(relative)) return false;
  const filename = path.join(lib.source, relative);
  if (!fs.existsSync(filename)) return true;
  const current = fs.readFileSync(filename);
  return current.equals(lib.readVanilla(relative)) || previousFiles.get(relative) === lib.sha(current);
}
const placedFiles = blitzkriegVehicles.layerFiles();
const plannedAlready = new Set(planned.map(file => file.relative));
for (const relative of placedFiles.filter(relative => !plannedAlready.has(relative) && writtenHere(relative))) {
  const original = lib.readVanilla(relative);
  const data = structuredClone(lib.parse(original).gameData);
  if (relative.startsWith('sbps/')) assert(!squadWeapons.inScope(relative, data) && !veterancy.plan(relative, data), `${relative}: a squad layer applies, so its build must write it`);
  weaponProduction.apply(relative, data);
  blitzkriegVehicles.apply(relative, data);
  garrisonOccupants.applySquad(relative, data);
  unitIcons.apply(relative, data);
  planned.push({relative, from: null, candidate: lib.rebuild(original, data), gates: 0});
}

// --- Write or verify ----------------------------------------------------------------------------------------
if (write) {
  for (const file of planned) {
    const filename = path.join(lib.source, file.relative);
    const earlier = fs.existsSync(filename) && lib.sha(fs.readFileSync(filename)) === previousFiles.get(file.relative) ? [fs.readFileSync(filename)] : [];
    lib.writeSource(file.relative, file.candidate, earlier);
  }
  const plannedPaths = new Set(planned.map(file => file.relative));
  for (const [relative, sha] of previousFiles) {
    const filename = path.join(lib.source, relative);
    if (plannedPaths.has(relative) || !fs.existsSync(filename) || lib.sha(fs.readFileSync(filename)) !== sha) continue;
    fs.unlinkSync(filename);
  }
  localization.writeFeatureStrings('blitzkrieg-vehicles', strings, previous?.strings ? [previous.strings] : []);
  localization.writeFeatureStrings('defences', buildMenus.texts, previous?.menu_texts ? [previous.menu_texts] : []);
  localization.writeFeatureStrings('commander-texts', companyCommanders.texts, previous?.stock_texts ? [previous.stock_texts] : []);
}
const failures = [];
for (const file of planned) {
  const filename = path.join(lib.source, file.relative);
  if (!fs.existsSync(filename) || !fs.readFileSync(filename).equals(file.candidate)) failures.push(`Source differs from the plan: ${file.relative}`);
}
try { localization.checkFeatureStrings('blitzkrieg-vehicles', strings); localization.checkFeatureStrings('defences', buildMenus.texts); localization.checkFeatureStrings('commander-texts', companyCommanders.texts); } catch (error) { failures.push(error.message); }
// Every file of the building layer in the mod source carries it, whoever wrote it (another build's file
// fails the check, not this build's own output, which the report records for the next run either way).
const layerFailures = [];
for (const relative of placedFiles) {
  const filename = path.join(lib.source, relative);
  if (!fs.existsSync(filename)) { layerFailures.push(`${relative}: not in the mod source`); continue; }
  const current = lib.parse(fs.readFileSync(filename)).gameData;
  // A squad this layer places nowhere (a weapon team, which its own build keeps on the main page) keeps its page mark.
  const placedHere = !relative.startsWith('sbps/') || blitzkriegVehicles.places().has(relative);
  const again = placedHere ? blitzkriegVehicles.strip(structuredClone(current), relative) : forwardHqs.strip(relative, structuredClone(current));
  blitzkriegVehicles.apply(relative, again);
  if (JSON.stringify(lib.canonical(again)) !== JSON.stringify(lib.canonical(current))) layerFailures.push(`${relative} lacks the Blitzkrieg vehicles layer: rebuild the feature that writes it`);
}
// Blitzkrieg's conditions on the stock squads it makes buildable (the owner's decision of 2026-12-09): each
// one's structure requirements in the mod source are Blitzkrieg's; config stock_requirements adds what the
// stock file lacks (the CCKW truck's Barracks, which the tester's HQ panel showed missing on 2026-12-10).
const squadRequirements = data => data.entries.find(entry => entry.name === 'squad_requirement_ext')?.value?.entries
  .find(entry => entry.name === 'requirement_table')?.value;
for (const squad of stockSquads) {
  const filename = path.join(lib.source, squad);
  const mine = blitzkriegVehicles.structuresIn(squadRequirements(fs.existsSync(filename) ? lib.parse(fs.readFileSync(filename)).gameData : stockData(squad)));
  const theirs = blitzkriegVehicles.structuresIn(squadRequirements(bkData(squad)));
  if (JSON.stringify(mine) !== JSON.stringify(theirs)) {
    layerFailures.push(`${squad} requires ${mine.join(', ') || 'no structure'}, Blitzkrieg's ${theirs.join(', ') || 'none'}: config stock_requirements, then rebuild the feature that writes it`);
  }
}
// Each building's panel: every squad and button with its cell and page.
const layouts = [...blitzkriegVehicles.buildings.keys()].map(building => {
  const placed = blitzkriegVehicles.layout(building);
  const row = ([relative, place]) => ({file: relative, cell: place.cell, ...(place.page ? {page: place.page} : {}), kind: place.kind,
    ...(place.moved ? {moved_from: place.from} : {})});
  return {building, submenu: placed.submenu, squads: [...placed.squads].map(row).sort((a, b) => a.page.localeCompare(b.page) || a.cell - b.cell),
    buttons: [...placed.buttons].map(row).sort((a, b) => a.cell - b.cell)};
});

const report = {
  ok: !failures.length && !layerFailures.length, design: 'docs/blitzkrieg-vehicles.md', settings: 'config/blitzkrieg-vehicles.json',
  layouts, toggles, stock_prices: priced,
  squads: squads.map(({file, army, building, cell, page, copy: copied, entity, scale: scaled, others}) => ({file, army, building, cell, page, copy: copied, entity, scale: scaled, ...(others ? {others} : {})})),
  tree_scales: treeScales, scaled_costs: scaledCosts, budgets, emptied_modifiers: emptiedModifiers, twin_targets: twinTargets,
  weapons, rewards, dropped_gates: droppedGates, tree_nodes: treeNodes, stock_nodes: stockNodes, display_gates: displayGates, veterancy_icons: veterancyIcons, layers,
  files: planned.map(file => ({file: file.relative, from: file.from, gates: file.gates, sha256: lib.sha(file.candidate)})),
  strings: localization.featureEntries('blitzkrieg-vehicles'), menu_texts: localization.featureEntries('defences'), stock_texts: localization.featureEntries('commander-texts'), failures: [...failures, ...layerFailures],
};
if (write && !failures.length) fs.writeFileSync(REPORT, JSON.stringify(report, null, 2) + '\n');
if (failures.length || layerFailures.length) {
  console.error([...failures, ...layerFailures].map(failure => `FAIL ${failure}`).join('\n'));
  process.exit(1);
}
console.log(JSON.stringify({ok: true, mode: write ? 'source written' : 'source verified', squads: squads.length, rewards: rewards.length,
  files: planned.length, strings: strings.length, dropped_gates: droppedGates.length}, null, 2));
