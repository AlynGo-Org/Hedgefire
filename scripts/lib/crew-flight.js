'use strict';
// Crew flight: the team weapon layer (docs/crew-flight.md). A team weapon entity whose last man dies
// when it is abandoned (`make_dead` among `team_weapon_ext.on_abandon_action`'s critical actions,
// while two or more of its roles are required) keeps him instead (`no_action` in its place); the SCAR
// rule of scripts/templates/crew-flight.scar then sends him off the map. Every build that writes such
// an entity applies `apply`: build-crew-flight.js to the stock ones, build-elite-mortar.js to its heavy
// mortar; `build-crew-flight.js --check` verifies every team weapon in the mod source.
const lib = require('./rgd-edit');

const MAKE_DEAD = 'action\\critical_action\\make_dead.lua';
const NO_ACTION = 'action\\critical_action\\no_action.lua';
const optional = (table, name) => table?.entries?.find(entry => entry.name === name)?.value;
const tables = table => (table?.entries ?? []).filter(entry => entry.value?.entries);
const refOf = node => node?.reference ?? optional(node, '$REF') ?? '';

// The number of required roles of a team weapon entity, or 0 for another entity.
function requiredRoles(data) {
  const roles = optional(optional(data, 'team_weapon_ext'), 'role_list');
  return tables(roles).filter(entry => optional(entry.value, 'required') === true).length;
}
// The names of the abandon action's critical actions that kill the last man.
function killing(data) {
  const actions = optional(optional(optional(data, 'team_weapon_ext'), 'on_abandon_action'), 'critical_actions');
  return tables(actions).filter(entry => refOf(entry.value) === MAKE_DEAD).map(entry => entry.name);
}
// True for a team weapon whose last man dies when it is abandoned.
const killsLastMan = data => requiredRoles(data) >= 2 && killing(data).length > 0;

// The layer, in place. Returns the report entry, or null for an entity it leaves alone.
function apply(relative, data) {
  if (!killsLastMan(data)) return null;
  const actions = lib.fieldAt(data, ['team_weapon_ext', 'on_abandon_action', 'critical_actions']).value;
  const replaced = killing(data);
  for (const name of replaced) lib.replaceNode(actions, name, lib.instance(NO_ACTION));
  return {relative, required_roles: requiredRoles(data), replaced};
}

module.exports = {MAKE_DEAD, NO_ACTION, requiredRoles, killing, killsLastMan, apply};
