'use strict';
// Weapon production: the shop layer. Design: docs/weapon-production.md; settings:
// config/weapon-production.json.
//
// `apply(relative, data)` changes one file in place and returns what it did, or null for a file the
// feature does not touch:
// - a shop building (`shops[].buildings`): its page buttons, one per page (config `pages`), and Back go
//   into free `ability_ext.abilities` slots and its stand-ins into `spawner_ext.squad_table`, in new
//   `squad_NN` entries past the stock ten where needed (Blitzkrieg's Krieg Barracks lists nineteen);
// - a button the shop offers itself (`shops[].own`): one requirement, the open mark absent, reason
//   display, hides it while any page is open (Blitzkrieg pattern 2, as its building submenu gates
//   squads on its one submenu mark). Every page button adds the open mark beside its page's own mark,
//   so a button needs one requirement slot whatever the number of pages (two of the British truck's
//   squads have only three free). A squad in `shops[].menu_cells` also leaves the stock build menu
//   for a cell of its own;
// - a team building (`team_buildings[].entities`): its crewed teams (`teams`, Blitzkrieg's copies) into
//   `spawner_ext.squad_table`, after its own squads (owner, 2026-12-07: the shops make no people). The
//   build that copies a team gives its squad the team's requirements and cell (`applyTeamGate`).
// Every build that writes one of these files applies it before encoding: build-veterancy.js,
// build-squad-weapons.js, build-base-reinforcement.js, build-garrison-repair.js and
// build-elite-mortar.js to theirs, build-weapon-production.js to the rest; its `--check` verifies
// every one in the mod source.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const lib = require('./rgd-edit');
const {hash} = require(path.join(lib.places.tools, 'rgd-suite/bundled/rgd-tools/dist/hash'));

const config = lib.readConfig('weapon-production.json');
// The pages in the settings' order, and the two unlock steps (shops[].unlocks) their `steps` name.
const PAGES = Object.keys(config.pages);
const STEPS = ['first', 'second'];
const ENTITY_UPGRADE = 'requirements\\required_entity_upgrade.lua';
const REQUIRED_NONE = 'requirements\\required_none.lua';
const toRef = relative => relative.replace(/\.rgd$/, '.lua').replaceAll('/', '\\');
const toRelative = ref => ref.replaceAll('\\', '/').replace(/\.lua$/, '.rgd');
const tables = table => (table?.entries ?? []).filter(entry => entry.value?.entries);
const slotNumber = name => Number(/_(\d+)$/.exec(name ?? '')?.[1]);

const markRelative = page => `upgrade/hedgefire_weapons_page_${page}.rgd`;
// The mark every page button adds beside its page's own: some page is open.
const OPEN_MARK = 'upgrade/hedgefire_weapons_open.rgd';
// A page button, in the main mode at its page's cell, opens its page; Back, at config.back_cell on every
// page of every shop, closes whichever page is open (owner, 2026-12-07).
const pageButtonRelative = (list, page, cell) => `abilities/hedgefire_weapons_page_${page}_${list}_${cell}.rgd`;
const BACK = 'abilities/hedgefire_weapons_back.rgd';
const standinSquad = (army, id) => `sbps/races/${army}/${config.standin.folder}/hedgefire_weapon_${id}.rgd`;
const standinEntity = (army, id) => `ebps/races/${army}/${config.standin.folder}/hedgefire_weapon_${id}.rgd`;
const groundRelative = weapon => weapon.ground ?? `ebps/gameplay/props/hedgefire_${weapon.id}_item.rgd`;
// Any mark of this layer, past pages included, so that stripping a file also removes the gates of an
// earlier layout (the two pages anti-tank and infantry before 2026-12-06).
const MARK = /^upgrade\\hedgefire_weapons_(page_[a-z_]+|open)\.lua$/;
const BUTTON = /^abilities\\hedgefire_weapons_(page_[a-z_]+_\d+|back)\.lua$/;
const STANDIN = new RegExp(`\\\\${config.standin.folder}\\\\hedgefire_weapon_[a-z0-9_]+\\.lua$`);
// The crewed teams (config teams, Blitzkrieg's copies), each made by its army's production building of
// its kind (config team_buildings), and the squads an earlier version of the layer put in a shop (config
// retired_squads, the shops' heavy weapons page's teams until 2026-12-07 among them): strip takes them
// out of every layer file, and apply puts each team back in its building alone.
const TEAM_SQUADS = new Set([...config.teams.map(team => team.squad), ...(config.retired_squads ?? [])]
  .map(squad => squad.replace(/\.rgd$/, '.lua').replaceAll('/', '\\')));
// A ground version's model: the prop's name, and as the entity's box the prop's own (its .sua), so the mouse finds
// it where it lies. The props are Hedgefire's (scripts/build-ground-weapon-models.py).
function layDown(data, animator) {
  const blueprint = lib.field(data, 'entity_blueprint_ext').value;
  lib.setField(blueprint, 'animator', animator);
  const box = fs.readFileSync(path.join(lib.places.source, 'Hedgefire/Data/art/models', `${animator.replaceAll('\\', '/').toLowerCase()}.sua`), 'latin1');
  const values = [...box.matchAll(/([xyz]) = (-?[\d.]+)/g)];
  assert.equal(values.length, 6, `${animator}: a box of two vectors`);
  values.forEach(([, axis, value], i) => lib.setField(lib.fieldAt(blueprint, ['simbox', i < 3 ? 'offset' : 'scale']).value, axis, Math.fround(Number(value))));
}
// The squad a weapon's button makes: its stand-in.
const madeSquad = (shop, weapon) => standinSquad(shop.army, weapon.id);

const shopOf = relative => config.shops.find(shop => shop.buildings.includes(relative)) ?? null;
const ownerOf = relative => config.shops.find(shop => shop.own.includes(relative)) ?? null;
// The teams a production building makes, by any of its entity blueprints.
const teamsIn = relative => config.teams.filter(team => config.team_buildings[team.building].entities.includes(relative));
// Every file the layer touches: shop buildings, own buttons and team buildings.
const layerFiles = () => [...new Set([...config.shops.flatMap(shop => [...shop.buildings, ...shop.own]),
  ...Object.values(config.team_buildings).flatMap(building => building.entities)])].sort();
for (const team of config.teams) {
  const building = config.team_buildings[team.building];
  assert(building, `${team.id}: no team building ${team.building}`);
  assert.equal(building.army, team.army, `${team.id}: a ${team.army} team in a ${building.army} building`);
  assert(config.shops.some(shop => shop.army === team.army), `${team.id}: no shop gives ${team.army} its unlock steps`);
}
for (const relative of Object.values(config.team_buildings).flatMap(building => building.entities)) {
  assert(!shopOf(relative) && !ownerOf(relative), `${relative}: a team building is no shop and no shop's own button`);
}

// The cells free for weapons on a page of `shop`: every cell but Back's (config.back_cell), the rally
// point (12) and a control the building always shows (`skip_cells`). The page buttons and the shop's
// own buttons are hidden while a page is open and leave their cells to its weapons.
function freeCells(shop) {
  const taken = new Set([...(shop.skip_cells ?? []), config.back_cell, 12]);
  return Array.from({length: 12}, (_, i) => i + 1).filter(cell => !taken.has(cell));
}

// The weapons a shop sells, page by page in the settings' order, each with the cell it asks for: its
// page's free cells in order.
function weaponsOf(shop) {
  const sold = config.weapons.filter(w => w.list === shop.list && (!w.armies || w.armies.includes(shop.army)));
  for (const weapon of sold) assert(PAGES.includes(weapon.page) && !weapon.squad, `${weapon.id}: no page ${weapon.page}, or a team among the weapons`);
  const free = freeCells(shop);
  return PAGES.flatMap(page => {
    return sold.filter(w => w.page === page).map((weapon, i) => {
      assert(i < free.length, `${shop.army}: the ${page} page has more weapons than free cells`);
      return {...weapon, cell: free[i]};
    });
  });
}

function entityUpgrade(relative, present, reason) {
  const node = lib.instance(ENTITY_UPGRADE);
  lib.setField(node, 'upgrade_name', toRef(relative));
  lib.setField(node, 'is_present', present);
  lib.setField(node, 'reason', reason);
  return node;
}

const PLAYER_UPGRADE = 'requirements\\required_player_upgrade.lua';
const STRUCTURE = 'requirements\\required_structure.lua';
const ENTITY = 'requirements\\required_entity.lua';
const EITHER = 'requirements\\required_binary_expr.lua';

// One unlock step (config shops[].unlocks.<page>) as a requirement with reason usage: the stand-in's
// button shows greyed out with the engine's text for the requirement and cannot be queued, as a stock
// unit's button behind its building or research.
function unlockNode(step) {
  const node = kind => {
    const made = lib.instance(kind);
    lib.setField(made, 'reason', 'usage');
    return made;
  };
  if (step.requirement === 'player_upgrade') {
    const made = node(PLAYER_UPGRADE);
    lib.setField(made, 'upgrade_name', toRef(step.upgrade));
    return made;
  }
  if (step.requirement === 'structure') {
    const made = node(STRUCTURE);
    lib.setField(made, 'structure_name', toRef(step.structure));
    return made;
  }
  assert.equal(step.requirement, 'entity', `unknown unlock requirement ${step.requirement}`);
  const entity = relative => {
    const made = node(ENTITY);
    lib.setField(made, 'entity_blueprint_name', toRef(relative));
    return made;
  };
  if (step.entities.length === 1) return entity(step.entities[0]);
  // Either of two, as the stock Panzer Elite Kommands need either company.
  assert.equal(step.entities.length, 2, 'an entity unlock names one entity, or two for either');
  return eitherNode(step.entities.map(entity));
}
function eitherNode(nodes) {
  const either = lib.instance(EITHER);
  lib.setField(either, 'reason', 'usage');
  lib.setField(either, 'operation', 'or');
  nodes.forEach((node, i) => lib.replaceNode(lib.field(either, `requirement_table_${i + 1}`).value, 'required_1', node));
  return either;
}

// The unlock nodes of a stand-in on `page`: one per step the page needs (config pages[].steps; the
// rifles and machine gun pages the first, the anti-tank and heavy weapons pages both).
function unlockNodes(shop, page) {
  return config.pages[page].steps.map(step => unlockNode(shop.unlocks[step]));
}

// Put `node` in the first required_none slot of a requirement table.
function putRequirement(requirements, node, relative) {
  const free = tables(requirements).filter(e => e.value.reference === REQUIRED_NONE).sort((a, b) => slotNumber(a.name) - slotNumber(b.name))[0];
  assert(free, `${relative}: no free requirement slot`);
  lib.replaceNode(requirements, free.name, node);
}

function requirementsOf(relative, data) {
  if (relative.startsWith('sbps/')) return lib.fieldAt(data, ['squad_requirement_ext', 'requirement_table']).value;
  if (relative.startsWith('upgrade/')) return lib.fieldAt(data, ['upgrade_bag', 'requirements']).value;
  if (relative.startsWith('abilities/')) return lib.fieldAt(data, ['ability_bag', 'requirements']).value;
  throw new Error(`${relative}: no requirement table known for this kind of file`);
}

// Put a string in the first empty `<prefix>NN` entry, or in a new one after the last.
function putString(table, prefix, value, relative) {
  const named = table.entries.filter(entry => entry.name?.startsWith(prefix) && slotNumber(entry.name));
  const free = named.filter(entry => entry.value === '').sort((a, b) => slotNumber(a.name) - slotNumber(b.name))[0];
  if (free) { free.value = value; return free.name; }
  assert(named.length, `${relative}: no ${prefix} entry to follow`);
  const name = `${prefix}${String(Math.max(...named.map(entry => slotNumber(entry.name))) + 1).padStart(2, '0')}`;
  table.entries.push({name, hash: hash(name), type: named[0].type, value});
  return name;
}

// The building's ability table. A building without one (the US Supply Yard) first gets the stock
// ability extension, as Blitzkrieg gave the US Motor Pool one for its submenu toggle (the abilities
// of this layer are the page buttons and Back).
function abilityTable(data) {
  if (!data.entries.some(entry => entry.name === 'ability_ext')) {
    data.entries.push({name: 'ability_ext', hash: hash('ability_ext'), type: 100, value: lib.instance('ebpextensions\\ability_ext.lua')});
  }
  return lib.fieldAt(data, ['ability_ext', 'abilities']).value;
}

function applyShop(relative, data) {
  const shop = shopOf(relative);
  const abilities = abilityTable(data);
  const buttons = [...PAGES.map(page => pageButtonRelative(shop.list, page, shop.cells[page])), BACK]
    .map(button => putString(abilities, 'ability_', toRef(button), relative));
  const squads = lib.fieldAt(data, ['spawner_ext', 'squad_table']).value;
  const standins = weaponsOf(shop).map(weapon => putString(squads, 'squad_', toRef(madeSquad(shop, weapon)), relative));
  return {relative, kind: 'shop', buttons, standins};
}

// The requirements a stand-in's squad carries: its page's mark present (reason display: the button shows
// only while the page is open), the shop's weapon requirement, and the unlock steps its page needs
// (reason usage); nothing else.
function weaponNodes(shop, weapon) {
  const nodes = [entityUpgrade(markRelative(weapon.page), true, 'display')];
  if (shop.weapon_requirement) nodes.push(entityUpgrade(shop.weapon_requirement, true, 'usage'));
  nodes.push(...unlockNodes(shop, weapon.page));
  return nodes;
}
function onlyRequirements(requirements, nodes, relative) {
  for (const slot of tables(requirements)) lib.replaceNode(requirements, slot.name, lib.instance(REQUIRED_NONE));
  for (const node of nodes) putRequirement(requirements, node, relative);
}

// The requirements a team's squad carries (owner, 2026-12-07): its building in supply, as every stock
// squad (the stock required_in_territory, the 57 mm gun's own node); the building's own requirement
// (team_buildings[].requirement: the British truck set up, as its Sappers); in a building with
// Blitzkrieg's vehicle submenu, its main page (team_buildings[].page_mark absent, reason display:
// scripts/lib/blitzkrieg-vehicles.js); and both unlock steps of its army (shops[].unlocks), reason usage;
// nothing else, Blitzkrieg's own gates and caps included. A team a commander tree's node calls in as well
// (teams[].or_node) takes that node in place of each step: the engine drops no squad whose own requirements fail.
// A team that is a node's research (teams[].node, with the company it belongs to) needs that node besides, and shows
// only to that company, as in Blitzkrieg.
function teamNodes(team) {
  const shop = config.shops.find(candidate => candidate.army === team.army);
  const building = config.team_buildings[team.building];
  const nodes = [lib.instance('requirements\\required_in_territory.lua')];
  if (building.requirement) nodes.push(entityUpgrade(building.requirement, true, 'usage'));
  if (building.page_mark) nodes.push(entityUpgrade(building.page_mark, false, 'display'));
  const node = () => unlockNode({requirement: 'player_upgrade', upgrade: team.or_node});
  nodes.push(...STEPS.map(step => unlockNode(shop.unlocks[step])).map(step => (team.or_node ? eitherNode([step, node()]) : step)));
  if (team.node) {
    const company = unlockNode({requirement: 'player_upgrade', upgrade: team.company});
    lib.setField(company, 'reason', 'usage_and_display');
    nodes.push(company, unlockNode({requirement: 'player_upgrade', upgrade: team.node}));
  }
  return nodes;
}
// A team, as the build that copies it applies this layer (`team` from config teams): the team's
// requirements in place of every requirement the squad had, and its button in its building's cell,
// not in a build menu.
function applyTeamGate(team, data) {
  onlyRequirements(lib.fieldAt(data, ['squad_requirement_ext', 'requirement_table']).value, teamNodes(team), team.squad);
  const ui = lib.field(data, 'squad_ui_ext').value;
  lib.setField(ui, 'ui_group_position', team.cell);
  lib.setField(ui, 'use_production_build_menu', false);
  return {relative: team.squad, kind: 'team', building: team.building, cell: team.cell};
}

// A team building: its teams in its squad table, after its own squads.
function applyTeamBuilding(relative, data) {
  const squads = lib.fieldAt(data, ['spawner_ext', 'squad_table']).value;
  const teams = teamsIn(relative).map(team => putString(squads, 'squad_', toRef(team.squad), relative));
  return {relative, kind: 'team building', teams};
}

// The reason of a page gate: display for squads and upgrades, as Blitzkrieg gates its submenu's
// squads (both hid in game, probe run 20261202T104827Z); usage_and_display for abilities, whose
// display-only gate did not hide them in the same run.
const gateReason = relative => relative.startsWith('abilities/') ? 'usage_and_display' : 'display';

function applyGate(relative, data) {
  putRequirement(requirementsOf(relative, data), entityUpgrade(OPEN_MARK, false, gateReason(relative)), relative);
  // A squad that the stock game lists in the shop's build menu takes a cell of its own instead
  // (shops[].menu_cells): with no item left in it, the building shows no build menu button, which no
  // requirement hides on a page (owner, 2026-12-07; docs/weapon-production.md, "1. Pages").
  const cell = ownerOf(relative).menu_cells?.[relative];
  if (cell !== undefined) {
    const ui = lib.field(data, 'squad_ui_ext').value;
    lib.setField(ui, 'use_production_build_menu', false);
    lib.setField(ui, 'ui_group_position', cell);
  }
  return {relative, kind: 'own button'};
}

function apply(relative, data) {
  if (shopOf(relative)) return applyShop(relative, data);
  if (ownerOf(relative)) return applyGate(relative, data);
  if (teamsIn(relative).length) return applyTeamBuilding(relative, data);
  return null;
}

// The data without this layer: its strings emptied, its requirements back to required_none.
function strip(data) {
  const copy = structuredClone(data);
  const walk = table => {
    for (const entry of table.entries ?? []) {
      if (typeof entry.value === 'string' && (BUTTON.test(entry.value) || STANDIN.test(entry.value) || TEAM_SQUADS.has(entry.value))) entry.value = '';
      if (entry.value?.entries) {
        if (entry.value.reference === ENTITY_UPGRADE && MARK.test(entry.value.entries.find(e => e.name === 'upgrade_name')?.value ?? '')) {
          entry.value = lib.instance(REQUIRED_NONE);
        } else walk(entry.value);
      }
    }
  };
  walk(copy);
  return copy;
}

module.exports = {config, PAGES, STEPS, OPEN_MARK, BACK, toRef, toRelative, markRelative, pageButtonRelative, standinSquad, standinEntity, groundRelative,
  madeSquad, shopOf, ownerOf, teamsIn, layerFiles, freeCells, weaponsOf, entityUpgrade, unlockNode, unlockNodes, putRequirement, requirementsOf, gateReason,
  weaponNodes, onlyRequirements, teamNodes, applyTeamGate, apply, strip, putString, abilityTable, layDown};
