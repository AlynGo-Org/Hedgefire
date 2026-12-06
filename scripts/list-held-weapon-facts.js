'use strict';
// Attribute facts for held weapon models (docs/held-weapon-models.md), printed as JSON for
// scripts/build-held-weapon-models.py. Reads the mod source where it has a file, else stock; changes
// nothing.
//
//   node scripts/list-held-weapon-facts.js
//
// - items: every slot item a shop sells (config/weapon-production.json, weapons[].items), with the
//   weapon it gives and that weapon's anim_table: the animator variable that shows the weapon's model
//   (visibility_name) and the one its animations follow (state_name).
// - animators: the animator of every soldier of every infantry squad that can pick items up (the
//   squad weapons scope: squad_item_slot_ext can_pick_up with slots), with those squads.
const fs = require('node:fs');
const path = require('node:path');
const lib = require('./lib/rgd-edit');
const squadWeapons = require('./lib/squad-weapons');

const optional = (table, name) => table?.entries?.find(entry => entry.name === name)?.value;
const tables = table => (table?.entries ?? []).filter(entry => entry.value?.entries);
const toRelative = ref => ref.replaceAll('\\', '/').replace(/\.lua$/, '.rgd');
const weaponProduction = lib.readConfig('weapon-production.json');

// The heavy weapons page's teams (a `squad`, no items) are made as squads, not held.
const items = [...new Set(weaponProduction.weapons.flatMap(weapon => weapon.items ?? []))].sort().map(item => {
  const bag = optional(squadWeapons.fileData(item), 'slot_item_bag');
  const weapon = toRelative(optional(optional(bag, 'weapon'), 'weapon') ?? '');
  const data = weapon ? squadWeapons.fileData(weapon) : null;
  const anim = optional(optional(data, 'weapon_bag'), 'anim_table');
  return {item, weapon, visibility: optional(anim, 'visibility_name') ?? '', state: optional(anim, 'state_name') ?? '',
    variety: optional(anim, 'variety_name') ?? ''};
});

function rgdFiles(root, folder) {
  const start = path.join(root, folder);
  if (!fs.existsSync(start)) return [];
  return fs.readdirSync(start, {recursive: true}).filter(name => name.endsWith('.rgd'))
    .map(name => `${folder}/${name.replaceAll('\\', '/')}`);
}
const squads = [...new Set([...rgdFiles(lib.vanilla, 'sbps'), ...rgdFiles(lib.source, 'sbps')])].sort();
const animators = new Map();
for (const squad of squads) {
  const data = squadWeapons.fileData(squad);
  if (!squadWeapons.inScope(data)) continue;
  for (const row of tables(optional(optional(data, 'squad_loadout_ext'), 'unit_list')).map(entry => entry.value)) {
    const ebps = optional(optional(row, 'type'), 'type');
    if (!ebps) continue;
    const entity = squadWeapons.fileData(toRelative(ebps));
    const animator = optional(optional(entity, 'entity_blueprint_ext'), 'animator');
    if (!animator) continue;
    const key = animator.replaceAll('/', '\\').toLowerCase();
    if (!animators.has(key)) animators.set(key, {animator: key, squads: new Set(), soldiers: new Set()});
    animators.get(key).squads.add(squad);
    animators.get(key).soldiers.add(toRelative(ebps));
  }
}
console.log(JSON.stringify({
  items,
  animators: [...animators.values()].sort((a, b) => a.animator.localeCompare(b.animator))
    .map(entry => ({animator: entry.animator, squads: [...entry.squads].sort(), soldiers: [...entry.soldiers].sort()})),
}, null, 1));
