; The four house buttons and the selection panel already have an icon for each squad.
; Draw the level in its own art layer. Leave the stock squad count and button hit area alone.
;@routine house_level 0x18A0
; The house refresh passes the squad in ECX and its icon in EBX.
    pushad
    mov edi, ebx
    mov eax, ecx
    call {badge_level}
    popad
    jmp 0x1015ADA0

;@routine panel_level 0x18C0
; Only the main badge has the count flag. Ignore shadow and selection overlays.
    test byte ptr [esi + 0x470], 4
    jz panel_count
    pushad
    lea edi, [esi + 0xF0]
    call {badge_level}
    popad
panel_count:
    jmp 0x1015D960

;@routine badge_level 0x1900 anchor=5:ebx
; EAX squad, EDI button. A reused button must also drop its old shield.
    call badge_level_pc
badge_level_pc:
    pop ebx
    test eax, eax
    jz badge_level_none
    mov ecx, dword ptr [eax + 0x48]
    test ecx, ecx
    jz badge_level_none
    push 0xD
    call dword ptr [{qi_slot}]
    test eax, eax
    jz badge_level_none
    mov eax, dword ptr [eax + 0x3D4]
    sub eax, {level_added}
    cmp eax, 1
    jl badge_level_none
    cmp eax, 99
    ja badge_level_none
    xor edx, edx
    mov ecx, 10
    div ecx
    add al, 0x30
    mov byte ptr [{level_tens}], al
    add dl, 0x30
    mov byte ptr [{level_units}], dl
    push 1
    lea eax, [{level_art}]
    push eax
    lea eax, [{level_picture}]
    push eax
    mov ecx, edi
    call dword ptr [{widget_texture}]
    mov eax, 1
    jmp badge_level_visibility
badge_level_none:
    xor eax, eax
badge_level_visibility:
    lea edx, [{level_art}]
    push edx
    push eax
    mov ecx, edi
    call dword ptr [{widget_art_visible}]
    ret
