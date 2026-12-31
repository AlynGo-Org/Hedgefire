-- From the repository root: local/tools/lua50/lua50.exe tests/headless/weapon_delivery.lua
-- Exercise the delivery rule, including a viewer without a player, a disconnected buyer and a computer that
-- lives on another machine of a network game.
function Scar_AddInit() end
dofile("scripts/templates/weapon-production.scar")
local data = Hedgefire_WeaponProduction
data.offsets, data.edge_inset = {{1, 0}}, 1
local viewer, ai, here, sounds, drops = nil, false, true, 0, 0
function Game_HasLocalPlayer() return viewer ~= nil end
function Game_GetLocalPlayer() assert(viewer, "no local player") return viewer end
-- The engine's two questions: the player's own field, which every machine of a network game has, and the
-- computer itself, which lives on one of them alone.
function AI_IsAIPlayer() return ai end
function AI_IsEnabled() return ai and here end
function Player_GetID(player) return player end
function Hedgefire_WeaponProduction_Shop() end
function Hedgefire_WeaponProduction_Anchor() return {x=0, y=0, z=0} end
function Hedgefire_WeaponProduction_Hand() return true end
function Squad_GetPosition() end
function Squad_Destroy() end
function EGroup_CreateIfNotFound() end
function EGroup_Clear() end
function World_GetWidth() return 100 end
function World_GetLength() return 100 end
function World_Pos() end
function Util_CreateEntities() drops = drops + 1 end
function Sound_Play2D(path)
	assert(path == "UI/Operations/Assault/weapon_upgrade")
	assert(data.made == 3 and drops == 3, "the buyer must hear the cue after the drop")
	sounds = sounds + 1
end
local function deliver()
	Hedgefire_WeaponProduction_Deliver(1, {}, {}, {})
end
deliver() -- viewer without a local player
viewer = 2
deliver() -- another player
viewer = 1
deliver() -- buyer
ai = true
deliver() -- AI took over
assert(data.made == 4 and drops == 3 and data.by_player[1].handed == 1 and sounds == 1)
here, viewer = false, 2
deliver() -- the same computer's weapon, on a machine it does not live on
assert(drops == 3 and data.by_player[1].handed == 2, "a computer's weapon lies on the ground where the computer is another machine's: the match falls out of step")
assert(sounds == 1)
print("Five deliveries, one cue for the local human buyer, a computer's weapon handed over on every machine.")
