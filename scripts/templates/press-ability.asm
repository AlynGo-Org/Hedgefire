; Hedgefire's engine module: a script presses one of the local player's own ability buttons
; (docs/menu-reset.md).
;
; The stock Command_EntityAbility runs its command at once in this machine's simulation, so a script may
; call it only on every machine alike. What only one machine knows, such as the local player's selection,
; has to reach the others as a click does: as a command of the local player that the interface sends to
; every machine, which each then runs at the same moment. Hedgefire_PressAbility(entity, ability, flag),
; registered with the Setup_ functions (register_getters, game-options.asm), does what the command
; panel's click does (0x101A45F0): the same command, the same custom data, the same send.
;
; The interface's command sender is an object made once a game (0x101AAC3A to 0x101AAC86); keep_sender
; notes it in the data section as it is made. Engine functions (WW2Mod.dll 2.602):
;   0x1011451E operator new (cdecl), 0x10048090 the command's custom data (edi the command, esi its
;   source: the ability's id, 4 bytes, then one byte, 0 for a click)
; Assembled by scripts/build-engine-dll.py into the module's .hfcave section (game-options.asm explains
; {name} and {name_d}).

;@routine keep_sender 0xA00 anchor=5:eax
; The game interface's construction (0x101AAA30) has made its command sender, esi (0 when it could not),
; and is about to put it in its place (hook at 0x101AAC7E: mov eax, [ebp + 8]; mov ecx, [eax + 0xC]).
; eax and ecx are free there.
    call keep_sender_pc
keep_sender_pc:
    pop eax
    mov dword ptr [eax {sender_d}], esi
    mov eax, dword ptr [ebp + 8]
    mov ecx, dword ptr [eax + 0xC]
    jmp 0x101AAC84

;@routine press_ability 0xA40 anchor=5:eax
; Hedgefire_PressAbility(entity, ability, flag), stdcall, the ability passed by value as a
; {vtable, PropertyBagGroup *} pair, as the stock Entity_StopAbility (0x102A9EB0, ret 0x10) takes it.
; Nothing happens without a sender, an entity or an ability. Stack after the pushes and the custom data:
; +0 the data (8 bytes), +8 ebx, +12 edi, +16 esi, +20 the return address, +24 the entity, +28 the
; pair's vtable, +32 its group, +36 the flag.
    call press_ability_pc
press_ability_pc:
    pop eax
    push esi
    push edi
    push ebx
    sub esp, 8
    mov ebx, dword ptr [eax {sender_d}]
    test ebx, ebx
    je press_ability_done
    mov ecx, dword ptr [esp + 24]
    test ecx, ecx
    je press_ability_done
    mov edx, dword ptr [esp + 32]
    test edx, edx
    je press_ability_done
    mov edx, dword ptr [edx + 0x5C]             ; the ability's id, as 0x102AB236 reads it
    mov dword ptr [esp], edx
    mov edx, dword ptr [esp + 36]
    and edx, 0xFF
    mov dword ptr [esp + 4], edx
    push ecx                                    ; the entity
    push dword ptr [ebx + 4]                    ; the sender's player, the local one
    push 0
    push 0x11                                   ; an entity's ability
    call dword ptr [eax {command_entity_d}]     ; WorldDoCommandEntity, stdcall: the command
    test eax, eax
    je press_ability_done
    mov edi, eax
    mov esi, esp
    call 0x10048090
    mov edx, dword ptr [ebx]
    push edi
    mov ecx, ebx
    call dword ptr [edx + 0xD0]                 ; the sender's send, thiscall, ret 4
press_ability_done:
    add esp, 8
    pop ebx
    pop edi
    pop esi
    ret 0x10

;@routine bind_press_ability 0xAC0 anchor=5:eax
; The binding of a script function (entity, ability, boolean), built at ebx and returned in eax, as the
; stock builds Entity_StopAbility's (0x100603A0), with the name and the function as arguments, as its
; binders of other signatures take them (0x1005EE40): stdcall (Lua state, name, function), ret 0xC.
    call bind_press_ability_pc
bind_press_ability_pc:
    pop eax
    push esi
    push edi
    mov edi, eax
    push 0x18
    call 0x1011451E
    add esp, 4
    mov esi, eax
    test esi, esi
    je bind_press_ability_made
    push dword ptr [esp + 16]                   ; the name
    push dword ptr [esp + 16]                   ; the Lua state
    mov ecx, esi
    call dword ptr [edi {binding_base_d}]       ; LuaBinding::ObjInternalBase(LuaConfig *, const char *)
    lea eax, [edi {binding_ability_vtable_d}]
    mov dword ptr [esi], eax
    mov eax, dword ptr [esp + 20]               ; the function
    mov dword ptr [esi + 0x10], eax
    lea eax, [edi {binding_ability_call_d}]
    mov dword ptr [esi + 0x14], eax
bind_press_ability_made:
    push esi
    mov ecx, ebx
    call dword ptr [edi {binding_object_d}]     ; LuaBinding::Obj(ObjInternalBase *)
    mov eax, ebx
    pop edi
    pop esi
    ret 0xC
