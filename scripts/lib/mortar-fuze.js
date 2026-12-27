'use strict';
// A team mortar whose player switches between two shells (docs/blitzkrieg-weapons.md, "The 120 mm mortar's fuze";
// settings: config/blitzkrieg-copies.json `team.fuzes`, one entry per switch).
//
// Blitzkrieg's switch swaps the gun's own weapon and its barrage's, which stands in a second mount. Swapped in a
// fight, the barrage's new weapon takes the fight's target, fires at it without a pause, and the team obeys no order
// any more, a retreat neither (probe_heavy_mortar_move). Here the barrage with the other shell has a mount of its own
// from the start: the switch swaps the gun's own weapon alone and marks the gun, and of two barrage orders in one cell
// the one that fits the mark shows.
//
// `split(files, fuzes)`: on the copies (path -> {relative, from, original, data}), before the squad layers: the gun's
// mount and room for the mark, the switch, the barrage and its twin, the mark. The layers then give the twin and its
// mount what a squad's ranks give every order and mount of its gun (scripts/lib/veterancy.js).
const assert = require('node:assert/strict');
const lib = require('./rgd-edit');
const {hash} = require(require('node:path').join(lib.places.tools, 'rgd-suite/bundled/rgd-tools/dist/hash'));

const MARK_MODEL = 'upgrade/ability_lock_out.rgd';
const get = (table, name) => table?.entries?.find(entry => entry.name === name)?.value;
const at = (table, route) => route.split('.').reduce(get, table);
const toRef = relative => relative.replaceAll('/', '\\').replace(/\.rgd$/, '.lua');
const mount = index => `hardpoint_0${index}`;
// The first free slot of a numbered table: the engine reads some of them up to the first empty one.
const byName = (a, b) => (a.name < b.name ? -1 : 1);
const free = (table, kind) => table.entries.filter(entry => new RegExp(`${kind}\\.lua$`).test(entry.value?.reference ?? '')).sort(byName)[0];

function condition(mark, present) {
  const node = lib.instance('requirements\\required_entity_upgrade.lua');
  lib.setField(node, 'upgrade_name', toRef(mark));
  lib.setField(node, 'is_present', present);
  lib.setField(node, 'reason', 'usage_and_display');
  return node;
}
function ask(data, mark, present, relative) {
  const slot = free(at(data, 'ability_bag.requirements'), 'required_none');
  assert(slot, `${relative}: no free requirement for the fuze`);
  slot.value = condition(mark, present);
}

function split(files, fuzes) {
  for (const [name, fuze] of Object.entries(fuzes)) {
    const [gun, order, barrage] = [fuze.gun, name, fuze.barrage].map(relative => {
      assert(files.has(relative), `config/blitzkrieg-copies.json team.fuzes: ${relative} is no copy of the teams`);
      return files.get(relative);
    });

    // The gun: the barrage's mount again for the other shell, the order, and room for a mark.
    const mounts = at(gun.data, 'combat_ext.hardpoints');
    const [from, to] = [fuze.mount, fuze.own_mount].map(index => lib.field(mounts, mount(index)));
    const weapons = table => at(table, 'weapon_table').entries.filter(entry => get(entry.value, 'weapon')).sort(byName);
    assert.equal(weapons(to.value).length, 0, `${fuze.gun}: mount ${fuze.own_mount} is taken`);
    to.value = structuredClone(from.value);
    const [plain, other] = weapons(to.value);
    assert(plain && other, `${fuze.gun}: mount ${fuze.mount} holds no second shell`);
    lib.setField(plain.value, 'weapon', get(other.value, 'weapon'));
    lib.setField(other.value, 'weapon', '');
    for (const extension of ['upgrade_apply_ext', 'upgrade_ext']) {
      if (!get(gun.data, extension)) gun.data.entries.push({name: extension, hash: hash(extension), type: 100, value: lib.instance(`ebpextensions\\${extension}.lua`)});
    }
    const orders = at(gun.data, 'ability_ext.abilities').entries.filter(entry => /^ability_\d+$/.test(entry.name));
    const slot = orders.sort(byName).find(entry => !entry.value);
    assert(slot, `${fuze.gun}: no free order`);
    slot.value = toRef(fuze.own_barrage);

    // The switch: the barrage's mount stays as it is, the gun is marked.
    for (const [side, action] of [['start', 'upgrade_add'], ['end', 'upgrade_remove']]) {
      const swaps = at(order.data, `ability_bag.action_list.${side}_target_actions`);
      const swap = swaps.entries.find(entry => /change_weapon\.lua$/.test(entry.value?.reference ?? '') && get(entry.value, 'hardpoint') === fuze.mount);
      const nothing = free(swaps, 'no_action');
      assert(swap && nothing, `${name}: its ${side} swaps nothing in mount ${fuze.mount}`);
      swap.value = structuredClone(nothing.value);
      const own = free(at(order.data, `ability_bag.action_list.${side}_self_actions`), 'no_action');
      assert(own, `${name}: no free action at its ${side}`);
      own.value = lib.instance(`action\\ability_action\\${action}.lua`);
      lib.setField(own.value, 'upgrade', toRef(fuze.mark));
    }
    const markFile = lib.readVanilla(MARK_MODEL);
    files.set(fuze.mark, {relative: fuze.mark, from: MARK_MODEL, original: markFile, data: lib.parse(markFile).gameData, gates: 0, dropped: []});

    // The barrage and its twin.
    const twin = structuredClone(barrage.data);
    const fire = at(twin, 'ability_bag.action_list.start_target_actions').entries.find(entry => /artillery_attack\.lua$/.test(entry.value?.reference ?? ''));
    assert(fire && get(fire.value, 'use_hardpoint') === fuze.mount, `${fuze.barrage}: it does not fire mount ${fuze.mount}`);
    lib.setField(fire.value, 'use_hardpoint', fuze.own_mount);
    ask(twin, fuze.mark, true, fuze.own_barrage);
    ask(barrage.data, fuze.mark, false, fuze.barrage);
    files.set(fuze.own_barrage, {...barrage, relative: fuze.own_barrage, data: twin, gates: 0, dropped: []});
  }
}

module.exports = {split};
