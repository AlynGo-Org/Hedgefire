; Hedgefire's lobby options in the engine module (docs/game-options.md, "The engine module").
;
; The option table, its value lists, the five new options' values, the ticker's six points and the
; getters' names live in the data section (.hfdata), which scripts/build-engine-dll.py writes from
; config/game-options.json. Routines reach the data and the import slots relative to their own
; address: an anchor (a call to the next instruction, then a pop, or the return address kept on the
; stack), so no routine holds an absolute address. {name} is `register + delta` from the anchor for
; a data symbol or an import slot; {name_d} is `+ delta` or `- delta`, for a routine too.
;
; Option indices: 0 to 6 the stock options (AIDF, RSST, LKTM, CHEA, SLOC, GSPD, VPTK), 7 to 11
; Hedgefire's (HFPC, HFIN, HFIO, HFRS, HFCM), 12 to 19 the Stonewall lobby's (stonewall-options.asm),
; in the order of config/game-options.json.

;@routine set_option 0x300 anchor=5:eax
; The setter (ModDllSetup slot +0xE4, 0x10356470) has found the option and checked the index below
; the option count and the value below its value count; its switch (cmp edi, 6) jumps here for an
; index above the stock seven. edi the index, ecx the value, the setter's stack (edi, esi, ebx and
; ecx saved; ret 8). A new option's value goes to its place in the data section; anything else
; reaches the stock "Unhandled MOD option" message.
    call set_option_pc
set_option_pc:
    pop eax
    cmp edi, 19
    ja set_option_unhandled
    mov dword ptr [eax + edi*4 {values_by_index_d}], ecx
    pop edi
    pop esi
    pop ebx
    pop ecx
    ret 8
set_option_unhandled:
    jmp 0x10356566

;@routine set_ticker 0x340
; The setter's case for the Victory Point Ticker (jump table entry 6, 0x10356537). The stock clamps
; the value to 2, the tuning bag holding three points; the value is already checked below the
; ticker's value count, now six, so it is stored as it is in the setup (+0x720). esi the
; ModDllSetup, ecx the value.
    mov eax, dword ptr [esi + 4]
    mov dword ptr [eax + 0x720], ecx
    pop edi
    pop esi
    pop ebx
    pop ecx
    ret 8

;@routine ticker_value 0x360 anchor=5:eax
; Both returns of Setup_GetVictoryPointTickerOption (0x102A7535, 0x102A7540: fld dword ptr
; [eax + esi*4 + 4]; pop esi; ret) read the points from the tuning bag, which holds three. Here
; they come from the module's six; esi is the value index the setter stored.
    call ticker_value_pc
ticker_value_pc:
    pop eax
    fld dword ptr [eax + esi*4 {tickers_d}]
    pop esi
    ret

;@routine reset_options 0x380 anchor=6:eax
; The game setup's constructor (0x10086A90) zeroes the stock options (+0x708 to +0x724, ebx = 0).
; Its last store (0x10086B66: mov dword ptr [esi + 0x724], ebx) branches here: the five new
; values are zeroed too, 0 being each one's default (its first value). Every register is kept.
; reset_stonewall goes on with the Stonewall lobby's values and the replaced store.
    push eax
    call reset_options_pc
reset_options_pc:
    pop eax
    mov dword ptr [eax {value_hfpc_d}], ebx
    mov dword ptr [eax {value_hfin_d}], ebx
    mov dword ptr [eax {value_hfio_d}], ebx
    mov dword ptr [eax {value_hfrs_d}], ebx
    mov dword ptr [eax {value_hfcm_d}], ebx
    pop eax
    jmp {reset_stonewall}

;@routine get_hfpc 0x3C0 anchor=5:eax
; Setup_GetHedgefirePopCap(): the Population cap option's value index, as a number (fild, as the
; ticker's getter returns its points with fld).
    call get_hfpc_pc
get_hfpc_pc:
    pop eax
    fild dword ptr [eax {value_hfpc_d}]
    ret

;@routine get_hfin 0x3E0 anchor=5:eax
; Setup_GetHedgefireIncome(): the Income option's value index.
    call get_hfin_pc
get_hfin_pc:
    pop eax
    fild dword ptr [eax {value_hfin_d}]
    ret

;@routine get_hfio 0x400 anchor=5:eax
; Setup_GetHedgefireInfantryOnly(): the Infantry only option's value index.
    call get_hfio_pc
get_hfio_pc:
    pop eax
    fild dword ptr [eax {value_hfio_d}]
    ret

;@routine get_hfrs 0x420 anchor=5:eax
; Setup_GetHedgefireReserves(): the Reserves option's value index.
    call get_hfrs_pc
get_hfrs_pc:
    pop eax
    fild dword ptr [eax {value_hfrs_d}]
    ret

;@routine get_hfcm 0x440 anchor=5:eax
; Setup_GetHedgefireCommanders(): the Company Commanders option's value index.
    call get_hfcm_pc
get_hfcm_pc:
    pop eax
    fild dword ptr [eax {value_hfcm_d}]
    ret

;@routine discard_commander_xp 0x460 anchor=5:eax
; After the income event and before conversion to command points, the game already discards
; both balances for a completed tree (0x10243257). Take that branch for HFCM Off as well.
; ESI is the player. The caller tests AL. Every other setup keeps the original query.
    call discard_commander_pc
discard_commander_pc:
    pop eax
    cmp dword ptr [eax {value_hfcm_d}], 1
    jne 0x10242730
    mov al, 1
    ret

;@routine register_getters 0x480 anchor=5:stack
; The end of the Setup_ functions' registration (0x10063D80, a frame on ebp; esi the Lua state,
; edi the registry), after Setup_SetPlayerTeam's (hook at 0x10063EAC). Each getter is registered
; as the stock registers Setup_GetVictoryPointTickerOption, a no-argument number getter too: the C
; function, its name and esi pushed; ebx the place of the temporary binding; the binder
; (0x100203A0, which builds the binding at ebx and returns it, ret 0xC); the binding and esi pushed
; and the registration called on edi; the frame's unwind state set for the call; the temporary
; released. The anchor stays at [esp] while the five run, so every stock esp offset is 4 more here:
; the temporary at +0x4C after three pushes (Setup_SetPlayerTeam's place, +0x48), the unwind state
; at +0x88 after two (+0x84) and at +0x80 after none (+0x7C), with Setup_SetPlayerTeam's state 3.
; Then the smart retreat's two functions (retreat-target.asm) are registered the same way, with the
; binders the stock gives its functions of the same signature: Hedgefire_ClearRetreatPoints(player)
; as Player_ClearPopCapOverride (0x10028AA0, at 0x1006AA4A) and Hedgefire_AddRetreatPoint(entity) as
; Entity_Kill (0x1005EE40, at 0x1005DD4F); each binder builds its binding at ebx, as 0x100203A0 does.
; The last is Hedgefire_PressAbility(entity, ability, flag), with the module's own binder
; (bind_press_ability, press-ability.asm): the stock's of that signature holds its one function's name.
; register_stonewall goes on with the Stonewall lobby's getters and the replaced instructions.
    call register_getters_pc
register_getters_pc:
    mov eax, dword ptr [esp]
    lea ecx, [eax {get_hfpc_d}]
    lea edx, [eax {name_hfpc_d}]
    push ecx
    push edx
    push esi
    lea ebx, [esp + 0x4C]
    call 0x100203A0
    push eax
    push esi
    mov ecx, edi
    mov dword ptr [esp + 0x88], 3
    mov eax, dword ptr [esp + 8]
    call dword ptr [eax {scar_register_d}]
    mov ecx, ebx
    mov dword ptr [esp + 0x80], 0xFFFFFFFF
    mov eax, dword ptr [esp]
    call dword ptr [eax {binding_release_d}]

    mov eax, dword ptr [esp]
    lea ecx, [eax {get_hfin_d}]
    lea edx, [eax {name_hfin_d}]
    push ecx
    push edx
    push esi
    lea ebx, [esp + 0x4C]
    call 0x100203A0
    push eax
    push esi
    mov ecx, edi
    mov dword ptr [esp + 0x88], 3
    mov eax, dword ptr [esp + 8]
    call dword ptr [eax {scar_register_d}]
    mov ecx, ebx
    mov dword ptr [esp + 0x80], 0xFFFFFFFF
    mov eax, dword ptr [esp]
    call dword ptr [eax {binding_release_d}]

    mov eax, dword ptr [esp]
    lea ecx, [eax {get_hfio_d}]
    lea edx, [eax {name_hfio_d}]
    push ecx
    push edx
    push esi
    lea ebx, [esp + 0x4C]
    call 0x100203A0
    push eax
    push esi
    mov ecx, edi
    mov dword ptr [esp + 0x88], 3
    mov eax, dword ptr [esp + 8]
    call dword ptr [eax {scar_register_d}]
    mov ecx, ebx
    mov dword ptr [esp + 0x80], 0xFFFFFFFF
    mov eax, dword ptr [esp]
    call dword ptr [eax {binding_release_d}]

    mov eax, dword ptr [esp]
    lea ecx, [eax {get_hfrs_d}]
    lea edx, [eax {name_hfrs_d}]
    push ecx
    push edx
    push esi
    lea ebx, [esp + 0x4C]
    call 0x100203A0
    push eax
    push esi
    mov ecx, edi
    mov dword ptr [esp + 0x88], 3
    mov eax, dword ptr [esp + 8]
    call dword ptr [eax {scar_register_d}]
    mov ecx, ebx
    mov dword ptr [esp + 0x80], 0xFFFFFFFF
    mov eax, dword ptr [esp]
    call dword ptr [eax {binding_release_d}]

    mov eax, dword ptr [esp]
    lea ecx, [eax {get_hfcm_d}]
    lea edx, [eax {name_hfcm_d}]
    push ecx
    push edx
    push esi
    lea ebx, [esp + 0x4C]
    call 0x100203A0
    push eax
    push esi
    mov ecx, edi
    mov dword ptr [esp + 0x88], 3
    mov eax, dword ptr [esp + 8]
    call dword ptr [eax {scar_register_d}]
    mov ecx, ebx
    mov dword ptr [esp + 0x80], 0xFFFFFFFF
    mov eax, dword ptr [esp]
    call dword ptr [eax {binding_release_d}]

    mov eax, dword ptr [esp]
    lea ecx, [eax {clear_retreat_points_d}]
    lea edx, [eax {name_clear_retreat_points_d}]
    push ecx
    push edx
    push esi
    lea ebx, [esp + 0x4C]
    call 0x10028AA0
    push eax
    push esi
    mov ecx, edi
    mov dword ptr [esp + 0x88], 3
    mov eax, dword ptr [esp + 8]
    call dword ptr [eax {scar_register_d}]
    mov ecx, ebx
    mov dword ptr [esp + 0x80], 0xFFFFFFFF
    mov eax, dword ptr [esp]
    call dword ptr [eax {binding_release_d}]

    mov eax, dword ptr [esp]
    lea ecx, [eax {add_retreat_point_d}]
    lea edx, [eax {name_add_retreat_point_d}]
    push ecx
    push edx
    push esi
    lea ebx, [esp + 0x4C]
    call 0x1005EE40
    push eax
    push esi
    mov ecx, edi
    mov dword ptr [esp + 0x88], 3
    mov eax, dword ptr [esp + 8]
    call dword ptr [eax {scar_register_d}]
    mov ecx, ebx
    mov dword ptr [esp + 0x80], 0xFFFFFFFF
    mov eax, dword ptr [esp]
    call dword ptr [eax {binding_release_d}]

    mov eax, dword ptr [esp]
    lea ecx, [eax {press_ability_d}]
    lea edx, [eax {name_press_ability_d}]
    push ecx
    push edx
    push esi
    lea ebx, [esp + 0x4C]
    call {bind_press_ability}
    push eax
    push esi
    mov ecx, edi
    mov dword ptr [esp + 0x88], 3
    mov eax, dword ptr [esp + 8]
    call dword ptr [eax {scar_register_d}]
    mov ecx, ebx
    mov dword ptr [esp + 0x80], 0xFFFFFFFF
    mov eax, dword ptr [esp]
    call dword ptr [eax {binding_release_d}]

    jmp {register_stonewall}
