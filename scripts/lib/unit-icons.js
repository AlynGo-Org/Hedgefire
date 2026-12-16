'use strict';
// The icon of a unit that would otherwise show another unit's (docs/unit-icons.md; config/unit-icons.json, squads).
// apply(relative, data): sets squad_ui_ext.icon_name of a listed squad, or null. Every build that writes a listed
// squad applies it after that squad's other interface changes: scripts/lib/blitzkrieg-source.js for Blitzkrieg's
// copies, build-veterancy.js and build-blitzkrieg-vehicles.js for stock squads.
// scripts/check-unit-icons.js verifies them and that no two units a player can make share an icon.
const lib = require('./rgd-edit');

const config = lib.readConfig('unit-icons.json');

function apply(relative, data) {
  const icon = config.squads[relative];
  if (!icon) return null;
  lib.setField(lib.field(data, 'squad_ui_ext').value, 'icon_name', icon);
  return {relative, icon};
}

module.exports = {config, apply};
