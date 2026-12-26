; The eight options of the Stonewall lobby in the engine module (docs/stonewall.md, docs/game-options.md): their defaults, their getters
; and the getters' registration. They follow Hedgefire's five in the option table (indices 12 to 19) and their values follow in the data
; section; the setter (set_option, game-options.asm) stores both kinds.

;@routine reset_stonewall 0x1000 anchor=6:eax
; The end of reset_options: the eight values take their defaults (config/game-options.json, stonewall). Every register is kept; then the
; replaced store of the game setup's constructor (0x10086B66) and back.
    push eax
    call reset_stonewall_pc
reset_stonewall_pc:
    pop eax
    mov dword ptr [eax {value_swwv_d}], {default_swwv}
    mov dword ptr [eax {value_swen_d}], {default_swen}
    mov dword ptr [eax {value_swst_d}], {default_swst}
    mov dword ptr [eax {value_swne_d}], {default_swne}
    mov dword ptr [eax {value_swpr_d}], {default_swpr}
    mov dword ptr [eax {value_swin_d}], {default_swin}
    mov dword ptr [eax {value_swxi_d}], {default_swxi}
    mov dword ptr [eax {value_swev_d}], {default_swev}
    pop eax
    mov dword ptr [esi + 0x724], ebx
    jmp 0x10086B6C

;@routine get_swwv 0x1080 anchor=5:eax
; Setup_GetHedgefireStonewallWaves(): the value's index of "Waves".
    call get_swwv_pc
get_swwv_pc:
    pop eax
    fild dword ptr [eax {value_swwv_d}]
    ret

;@routine get_swen 0x10A0 anchor=5:eax
; Setup_GetHedgefireStonewallEnding(): the value's index of "Ending".
    call get_swen_pc
get_swen_pc:
    pop eax
    fild dword ptr [eax {value_swen_d}]
    ret

;@routine get_swst 0x10C0 anchor=5:eax
; Setup_GetHedgefireStonewallStyle(): the value's index of "Attacks".
    call get_swst_pc
get_swst_pc:
    pop eax
    fild dword ptr [eax {value_swst_d}]
    ret

;@routine get_swne 0x10E0 anchor=5:eax
; Setup_GetHedgefireStonewallEnemies(): the value's index of "Enemies".
    call get_swne_pc
get_swne_pc:
    pop eax
    fild dword ptr [eax {value_swne_d}]
    ret

;@routine get_swpr 0x1100 anchor=5:eax
; Setup_GetHedgefireStonewallPreparation(): the value's index of "Preparation".
    call get_swpr_pc
get_swpr_pc:
    pop eax
    fild dword ptr [eax {value_swpr_d}]
    ret

;@routine get_swin 0x1120 anchor=5:eax
; Setup_GetHedgefireStonewallIncome(): the value's index of "Base income".
    call get_swin_pc
get_swin_pc:
    pop eax
    fild dword ptr [eax {value_swin_d}]
    ret

;@routine get_swxi 0x1140 anchor=5:eax
; Setup_GetHedgefireStonewallExtraIncome(): the value's index of "Extra income".
    call get_swxi_pc
get_swxi_pc:
    pop eax
    fild dword ptr [eax {value_swxi_d}]
    ret

;@routine get_swev 0x1160 anchor=5:eax
; Setup_GetHedgefireStonewallEvents(): the value's index of "Events and missions".
    call get_swev_pc
get_swev_pc:
    pop eax
    fild dword ptr [eax {value_swev_d}]
    ret

;@routine register_stonewall 0x1180 anchor=8:stack
; The end of register_getters (game-options.asm), whose anchor still lies at [esp] and gives its place to this routine's: the eight getters
; are registered as the five are there, at the same stack offsets. Then the replaced end of the stock registration.
    add esp, 4
    call register_stonewall_pc
register_stonewall_pc:
    mov eax, dword ptr [esp]
    lea ecx, [eax {get_swwv_d}]
    lea edx, [eax {name_swwv_d}]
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
    lea ecx, [eax {get_swen_d}]
    lea edx, [eax {name_swen_d}]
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
    lea ecx, [eax {get_swst_d}]
    lea edx, [eax {name_swst_d}]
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
    lea ecx, [eax {get_swne_d}]
    lea edx, [eax {name_swne_d}]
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
    lea ecx, [eax {get_swpr_d}]
    lea edx, [eax {name_swpr_d}]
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
    lea ecx, [eax {get_swin_d}]
    lea edx, [eax {name_swin_d}]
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
    lea ecx, [eax {get_swxi_d}]
    lea edx, [eax {name_swxi_d}]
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
    lea ecx, [eax {get_swev_d}]
    lea edx, [eax {name_swev_d}]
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

    add esp, 4
    mov ecx, dword ptr [esp + 0x74]
    pop edi
    pop esi
    mov al, 1
    jmp 0x10063EB4
