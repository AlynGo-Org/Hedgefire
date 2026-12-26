; Hedgefire's engine module: a match can be left while soldiers who drop their weapon stand in houses (docs/runtime-testing.md, "Crashes").
;
; As a match is left the engine deletes its world, and whoever stands in a house dies with it. A soldier whose death puts a weapon on the
; ground (Volkssturm, Stormtroopers, Panzerjaegers, Rangers, Assault Squads, ...: health_ext.death_actions, action\ability_action\spawn_entity)
; then asks for that weapon, a world that is being deleted makes nothing (EntityManager::CreateEntity, SimEngine.dll 0x100693F0, gives 0), and
; SpawnEntityAction (0x101E3510) hands the 0 on to EntityManager::SpawnEntity, which reads through it: the game crashed on its way out.
; Dumps of runs 20261226T152845Z and T154339Z, SimEngine.dll+0x691d4.

;@routine made_entity 0x1720
; 0x101E35E6, right after the entity was asked for: eax the entity or 0, ecx the world. With none the action ends as it does where its
; file names a thing that does not exist.
    mov edi, eax
    test edi, edi
    je 0x101E3564
    push edi
    add ecx, 4
    jmp 0x101E35EC
