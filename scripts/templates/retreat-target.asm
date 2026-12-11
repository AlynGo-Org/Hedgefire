; Hedgefire's engine module: a retreat's target is the nearest reinforcement point that the smart
; retreat publishes (docs/smart-retreat.md, "Revision 2: the engine chooses the point").
;
; The smart retreat's SCAR module (scripts/templates/smart-retreat.scar) publishes each player's active
; reinforcement points through two functions registered with the Setup_ functions
; (register_getters, game-options.asm): Hedgefire_ClearRetreatPoints(player) and
; Hedgefire_AddRetreatPoint(entity). They fill a table in the data section (.hfdata, written by
; scripts/build-engine-dll.py from config/engine-patch.json, `retreat`): a count, the owner of the next
; additions, and up to {retreat_capacity} entries {Player *owner, entity id}. The engine's own choice of
; a retreat's target (0x10377E90) branches to retreat_target, which picks the nearest of them, so the
; path preview and the squad's first step lead there.
;
; Assembled by scripts/build-engine-dll.py into the module's .hfcave section. Every routine reaches the
; data and the import slots relative to its anchor (game-options.asm explains {name} and {name_d}).

;@routine clear_retreat_points 0x700 anchor=5:eax
; Hedgefire_ClearRetreatPoints(player), stdcall with one argument as the stock Player_ClearPopCapOverride
; (0x102A5E00, ret 4): removes the player's entries, keeping the others in their order, and makes the
; player the owner of the points Hedgefire_AddRetreatPoint adds next.
    call clear_retreat_points_pc
clear_retreat_points_pc:
    pop eax
    push ebx
    push esi
    push edi
    push ebp
    mov ebx, dword ptr [esp + 20]               ; the player (four pushes and the return address)
    mov dword ptr [eax {retreat_owner_d}], ebx
    lea esi, [eax {retreat_points_d}]           ; the entry read
    mov edi, esi                                ; the place it is kept at
    mov ecx, dword ptr [eax {retreat_count_d}]
    xor edx, edx                                ; the entries kept
clear_retreat_points_next:
    test ecx, ecx
    jz clear_retreat_points_done
    cmp dword ptr [esi], ebx
    je clear_retreat_points_skip
    mov ebp, dword ptr [esi]
    mov dword ptr [edi], ebp
    mov ebp, dword ptr [esi + 4]
    mov dword ptr [edi + 4], ebp
    add edi, 8
    inc edx
clear_retreat_points_skip:
    add esi, 8
    dec ecx
    jmp clear_retreat_points_next
clear_retreat_points_done:
    mov dword ptr [eax {retreat_count_d}], edx
    pop ebp
    pop edi
    pop esi
    pop ebx
    ret 4

;@routine add_retreat_point 0x780 anchor=5:eax
; Hedgefire_AddRetreatPoint(entity), stdcall with one argument as the stock Entity_Kill (0x102AA1C0,
; ret 4): adds {the owner the last Hedgefire_ClearRetreatPoints set, the entity's id} while the table
; has room. Without an owner, an entity or its controller nothing is added. The id is the one
; EntityController::GetID gives, which retreat_target reads the same way.
    call add_retreat_point_pc
add_retreat_point_pc:
    pop eax
    push esi
    push ebx
    mov esi, eax                                ; the anchor, kept across the call
    mov ebx, dword ptr [esi {retreat_owner_d}]
    test ebx, ebx
    jz add_retreat_point_done
    cmp dword ptr [esi {retreat_count_d}], {retreat_capacity}
    jae add_retreat_point_done
    mov ecx, dword ptr [esp + 12]               ; the entity (two pushes and the return address)
    test ecx, ecx
    jz add_retreat_point_done
    mov ecx, dword ptr [ecx + 0x3C]             ; its EntityController
    test ecx, ecx
    jz add_retreat_point_done
    call dword ptr [esi {controller_id_d}]
    mov ecx, dword ptr [esi {retreat_count_d}]
    lea edx, [esi {retreat_points_d}]
    mov dword ptr [edx + ecx*8], ebx
    mov dword ptr [edx + ecx*8 + 4], eax
    inc ecx
    mov dword ptr [esi {retreat_count_d}], ecx
add_retreat_point_done:
    pop ebx
    pop esi
    ret 4

;@routine retreat_target 0x800 anchor=9:ebp
; The engine's choice of a retreat's target (0x10377E90, stdcall Squad *, ConstTarget *; ret 8) branches
; here. The entities in the table that belong to the squad's owner or to a teammate (the stock ally
; test, 0x10379700, as 0x10377F76 calls it), stand alive (bits 4 and 3 of +0x50) and are not under
; construction (their extension 1 with +0x14 zero, or none), as the stock test at 0x10377D00 asks,
; are the candidates; the one nearest the squad on the ground (x and z)
; becomes the target as its position (ConstTarget::Reset, then Reset(const Vector3f &)), so that the
; retreat ends at the point, well inside its reinforce radius, as the rule's ordered retreats of
; Revision 1 did (with the entity as the target, Reset(entity, 0x18) as the stock sets its own, squads
; stopped up to 21.6 m from a point of 20 m: owner's choice of 2026-12-11; the callers read only the
; target's position: docs/smart-retreat.md, "Where a retreat ends"), and the routine returns 1. The stock choice stands for an empty table (a campaign mission, a
; game before the SCAR module published), a squad without an owner or retreat data, an engineer (its
; retreat_building_types hold one unit type twice, the mark scripts/build-smart-retreat.js gives the
; engineer squads), and when no candidate stands; the six replaced bytes run first. Players by index,
; each player's entities in the engine's order and the first found winning a tie: every machine of a
; network game chooses the same.
;
; Locals (esp after sub esp, 40): +0 the squad's position (x, y, z), +12 the best entity, +16 its
; distance squared, +20 the owner, +24 the players' end, +28 the current player's entities' end, +32
; the current player, +36 the team record the ally test reads ([world + 0x1C8]). The squad is at +60
; and the target at +64 (four registers and the return address above the locals).
    push ebx
    push esi
    push edi
    push ebp
    call retreat_target_pc
retreat_target_pc:
    pop ebp
    sub esp, 40
    cmp dword ptr [ebp {retreat_count_d}], 0
    je retreat_target_stock
    mov ebx, dword ptr [esp + 60]               ; the squad
    test ebx, ebx
    je retreat_target_stock
    mov eax, dword ptr [ebx + 0x4C]             ; its owner
    test eax, eax
    je retreat_target_stock
    mov dword ptr [esp + 20], eax
    push ebx
    call dword ptr [ebp {squad_pbg_d}]          ; GetPropertyBagGroup(squad), stdcall
    test eax, eax
    je retreat_target_stock
    mov esi, eax
    call 0x10012910                             ; its SquadRetreatExtInfo, as 0x10377F06 reads it
    test eax, eax
    je retreat_target_stock
    mov esi, dword ptr [eax + 4]                ; retreat_building_types: begin
    mov edi, dword ptr [eax + 8]                ; and end
retreat_target_types:
    cmp esi, edi
    jae retreat_target_position
    mov eax, dword ptr [esi]
    lea ecx, [esi + 4]
retreat_target_twice:
    cmp ecx, edi
    jae retreat_target_type_next
    cmp dword ptr [ecx], eax
    je retreat_target_stock                     ; one unit type twice: an engineer
    add ecx, 4
    jmp retreat_target_twice
retreat_target_type_next:
    add esi, 4
    jmp retreat_target_types
retreat_target_position:
    mov eax, esp
    push eax
    mov ecx, ebx
    call dword ptr [ebp {squad_position_d}]     ; into +0, by hidden pointer (thiscall, ret 4)
    mov dword ptr [esp + 12], 0
    mov eax, dword ptr [ebp {world_d}]          ; the world, as 0x10377F46 reads it
    mov ecx, dword ptr [eax + 0x1C8]
    mov dword ptr [esp + 36], ecx
    mov ecx, dword ptr [eax + 0x178]            ; the players' end
    mov dword ptr [esp + 24], ecx
    mov esi, dword ptr [eax + 0x174]            ; the players' begin
retreat_target_player:
    cmp esi, dword ptr [esp + 24]
    jae retreat_target_chosen
    mov eax, dword ptr [esi]
    mov dword ptr [esp + 32], eax
    cmp eax, dword ptr [esp + 20]
    je retreat_target_entities                  ; the owner
    mov edi, dword ptr [esp + 20]
    mov ebx, dword ptr [esp + 36]
    call 0x10379700                             ; eax the player, edi the owner, ebx the record
    cmp eax, 2
    jne retreat_target_player_next              ; not a teammate
retreat_target_entities:
    mov ecx, dword ptr [esp + 32]
    call dword ptr [ebp {player_entities_d}]    ; Player::GetEntities const
    mov edi, eax
    mov ecx, edi
    call dword ptr [ebp {entities_end_d}]
    mov dword ptr [esp + 28], eax
    mov ecx, edi
    call dword ptr [ebp {entities_begin_d}]
    mov ebx, eax
retreat_target_entity:
    cmp ebx, dword ptr [esp + 28]
    jae retreat_target_player_next
    mov edi, dword ptr [ebx]
    test edi, edi
    je retreat_target_entity_next
    mov eax, dword ptr [edi + 0x50]
    test eax, 0x10
    je retreat_target_entity_next
    test eax, 8
    je retreat_target_entity_next
    mov ecx, dword ptr [edi + 0x3C]             ; its EntityController
    test ecx, ecx
    je retreat_target_entity_next
    push 1
    call dword ptr [ebp {entity_qi_d}]          ; its extension 1, as 0x10377D70 asks for it
    test eax, eax
    je retreat_target_built
    cmp dword ptr [eax + 0x14], 0
    jne retreat_target_entity_next              ; under construction
retreat_target_built:
    mov ecx, dword ptr [edi + 0x3C]
    call dword ptr [ebp {controller_id_d}]
    mov ecx, dword ptr [ebp {retreat_count_d}]
    lea edx, [ebp {retreat_points_d}]
retreat_target_search:
    test ecx, ecx
    je retreat_target_entity_next
    cmp dword ptr [edx + 4], eax
    jne retreat_target_search_next
    push eax
    mov eax, dword ptr [esp + 36]               ; the current player (+4 for the push)
    cmp dword ptr [edx], eax
    pop eax
    je retreat_target_found
retreat_target_search_next:
    add edx, 8
    dec ecx
    jmp retreat_target_search
retreat_target_found:
    mov ecx, edi
    call dword ptr [ebp {entity_position_d}]    ; eax the position
    fld dword ptr [eax]
    fsub dword ptr [esp]
    fmul st(0), st(0)
    fld dword ptr [eax + 8]
    fsub dword ptr [esp + 8]
    fmul st(0), st(0)
    faddp st(1), st(0)                          ; the distance squared
    cmp dword ptr [esp + 12], 0
    je retreat_target_take
    fld dword ptr [esp + 16]
    fcomip st(0), st(1)                         ; the best so far against this one
    jbe retreat_target_keep
retreat_target_take:
    fstp dword ptr [esp + 16]
    mov dword ptr [esp + 12], edi
    jmp retreat_target_entity_next
retreat_target_keep:
    fstp st(0)
retreat_target_entity_next:
    add ebx, 4
    jmp retreat_target_entity
retreat_target_player_next:
    add esi, 4
    jmp retreat_target_player
retreat_target_chosen:
    mov edi, dword ptr [esp + 12]
    test edi, edi
    je retreat_target_stock
    mov ecx, dword ptr [esp + 64]               ; the target
    call dword ptr [ebp {target_reset_d}]
    mov ecx, edi
    call dword ptr [ebp {entity_position_d}]    ; eax the chosen point's position
    push eax
    mov ecx, dword ptr [esp + 68]               ; the target (+4 for the push)
    call dword ptr [ebp {target_reset_position_d}]  ; Reset(const Vector3f &), thiscall, ret 4
    add esp, 40
    pop ebp
    pop edi
    pop esi
    pop ebx
    mov al, 1
    ret 8
retreat_target_stock:
    add esp, 40
    pop ebp
    pop edi
    pop esi
    pop ebx
    .byte 0x55, 0x8B, 0xEC, 0x83, 0xE4, 0xF8    ; the replaced bytes as they were: push ebp; mov ebp, esp; and esp, -8
    jmp 0x10377E96
