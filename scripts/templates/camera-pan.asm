; The match camera gets key down/up events after the UI. Keep the event itself
; intact, in particular for chat, and let the stock camera match its own arrows.
; ebx = controller, edi = event, [esp+10h] = stock down flag, ZF = key down.
;@routine camera_pan 0x680
    sete al
    mov byte ptr [esp + 0x10], al
    mov ecx, dword ptr [edi + 8]
    mov edx, 1
    cmp ecx, 0x80
    jb pan_letter
    cmp ecx, 0x83
    jbe pan_candidate
    jmp pan_stock
pan_letter:
    inc edx
    cmp ecx, 0x57
    je pan_up
    cmp ecx, 0x53
    je pan_down
    cmp ecx, 0x41
    je pan_left
    cmp ecx, 0x44
    jne pan_stock
    mov ecx, 0x83
    jmp pan_candidate
pan_up:
    mov ecx, 0x80
    jmp pan_candidate
pan_down:
    mov ecx, 0x81
    jmp pan_candidate
pan_left:
    mov ecx, 0x82
pan_candidate:
    push edx
    push ecx
    call {pan_active}
    pop ecx
    pop edx
    jne pan_stock
    cmp byte ptr [esp + 0x10], 0
    je pan_lookup
    cmp edx, 1
    je pan_lookup
    push edx
    push ecx
    call {pan_modifier}
    pop ecx
    pop edx
    test al, al
    jne pan_stock
pan_lookup:
    ; A local event with only the key field read by the stock matcher.
    push edx
    push ecx
    push 0
    push 0
    mov esi, 10
pan_next:
    mov edx, dword ptr [ebx + 4]
    push esp
    call 0x9063B0
    test al, al
    jne pan_found
    inc esi
    cmp esi, 14
    jb pan_next
    add esp, 16
    jmp pan_stock
pan_found:
    add esp, 12
    pop edx
    ; Stock actions 10..13 set flags 2,3,0,1. The camera reads nonzero,
    ; and clears the whole byte on reset. Use bit 0 for the arrow, bit 1 for
    ; its letter so releasing one does not cancel the other. On key-up always
    ; release our own bit, even if a modifier was pressed in the meantime.
    and esi, 3
    mov ecx, dword ptr [ebx]
    cmp byte ptr [ecx + 0x11], 0
    je pan_stock
    mov eax, dword ptr [ecx + 0x14]
    movzx eax, byte ptr [eax + esi + 0x478]
    cmp byte ptr [esp + 0x10], 0
    jne pan_press
    test eax, edx
    jz pan_stock
    xor eax, edx
    jmp pan_apply
pan_press:
    or eax, edx
pan_apply:
    mov edi, ecx
    push eax
    push esi
    call 0x6F4560
    jmp 0x6F3D0C
pan_stock:
    mov edx, dword ptr [ebx + 4]
    mov al, byte ptr [esp + 0x10]
    jmp 0x6F3CEB

;@routine pan_modifier 0x7C0 anchor=6:esi
    push esi
    call pan_pc
pan_pc:
    pop esi
    push 0x84
    call dword ptr [{key_pressed}]
    test al, al
    jne pan_return
    push 0x86
    call dword ptr [{key_pressed}]
pan_return:
    pop esi
    ret

;@routine pan_active 0x800 anchor=6:esi
; The setup interface can be gone by the time the match begins. FindMod
; compares the active module name at +0x28 as a wide string. ZF = exact match.
    push esi
    call active_pc
active_pc:
    pop esi
    call dword ptr [{mod_interface}]
    mov ecx, eax
    call dword ptr [{active_mod}]
    test eax, eax
    jz active_none
    add eax, 0x28
    lea edx, [{camera_module}]
    push edx
    push eax
    call dword ptr [{compare_wide}]
    add esp, 8
    test eax, eax
    pop esi
    ret
active_none:
    inc eax
    pop esi
    ret
