; --- The lobby's places (docs/game-options.md, "The lobby's places") ---------------------------------------------------
; A place of the lobby is a record of 0x58 bytes: its number, +4 its kind (0 open or a person's, 1 closed, 2 a computer's), +8 the
; person's id (64 bits), +0x3A the army, +0x3B a computer's level. The first four places are one side's, the next four the other's.
; The settings of a map (its .options) say at +0xC51 that the people keep to one side (humans_locked_to_same_team: Stonewall), at
; +0xC5B that nobody changes a computer (disallow_ai_changes: Panzerkrieg, Assault), at +0xC54 its kind of operation. With the first
; of them the stock code takes every computer for the enemy: "Locked Computer Player", with "Move team to this side" as its menu's
; only entry. In Hedgefire computers may stand beside the people, whose rows say their level and have the ordinary menu.

;@routine swap_levels 0x390
; 0x472BB0 (two places exchange their content) at 0x472D89: edi points at the list's beginning, ebx and ecx are the two places'
; offsets in it. The stock code exchanges the kinds, not the levels, so that every computer that changed sides became an easy one.
; Where a place holds no computer its level is 0 (0x4AAED0). eax and edx are free here.
    mov edi, dword ptr [edi]
    mov al, byte ptr [ebx + edi + 0x3B]
    mov dl, byte ptr [ecx + edi + 0x3B]
    mov byte ptr [ebx + edi + 0x3B], dl
    mov byte ptr [ecx + edi + 0x3B], al
    mov eax, dword ptr [esp + 0x10]
    jmp 0x472D8F

;@routine person_beside 0x3C0
; eax a place, ecx and edx the first of the session's places and the end of their list: whether a person sits on the place's side.
; The zero flag is clear when one does. ecx and edx are lost.
    push esi
    mov eax, dword ptr [eax]
    and eax, 4
    imul eax, eax, 0x58
    add ecx, eax
    mov esi, 4
person_beside_next:
    cmp ecx, edx
    jae person_beside_none
    cmp dword ptr [ecx + 4], 0
    jne person_beside_step
    mov eax, dword ptr [ecx + 8]
    or eax, dword ptr [ecx + 0xC]
    jne person_beside_end
person_beside_step:
    add ecx, 0x58
    dec esi
    jne person_beside_next
person_beside_none:
    xor eax, eax
person_beside_end:
    pop esi
    ret

;@routine player_row 0x400
; 0x832D50 (a row of the lobby's list) at 0x8330C2, a computer's: ebx its place, the places from [esp + 0x300] to [esp + 0x304],
; a copy of the map's settings at [esp + 0x47C]. Beside a person the copy forgets that the people keep to one side, by which the
; row's text is chosen; then the replaced compare. eax, ecx and edx are free here and in the next two.
    mov eax, ebx
    mov ecx, dword ptr [esp + 0x300]
    mov edx, dword ptr [esp + 0x304]
    call {person_beside}
    je player_row_end
    mov byte ptr [esp + 0x10CD], 0
player_row_end:
    cmp byte ptr [esp + 0x10D7], 0
    jmp 0x8330CA

;@routine details_row 0x440
; 0x831D70 (a row of a game's details, beside the list of games to join) at 0x83222B: ebp the place, the session's data at
; [esp + 0xED8] with the places at +0xB4 and +0xB8, the copy of the map's settings at [esp + 0x23C].
    mov eax, ebp
    mov ecx, dword ptr [esp + 0xED8]
    mov edx, dword ptr [ecx + 0xB8]
    mov ecx, dword ptr [ecx + 0xB4]
    call {person_beside}
    je details_row_end
    mov byte ptr [esp + 0xE8D], 0
details_row_end:
    cmp byte ptr [esp + 0xE97], 0
    jmp 0x832233

;@routine row_menu 0x480
; 0x833C60 (a click on a row) at 0x833EBD, a computer's: esi its place, the places from [esp + 0x1D4] to [esp + 0x1D8], the copy of
; the map's settings at [esp + 0x350], which the menu (0x833AC0) and its title are made from; [esp + 0x12] says who the host is.
    mov eax, esi
    mov ecx, dword ptr [esp + 0x1D4]
    mov edx, dword ptr [esp + 0x1D8]
    call {person_beside}
    je row_menu_end
    mov byte ptr [esp + 0xFA1], 0
row_menu_end:
    cmp byte ptr [esp + 0x12], 0
    jmp 0x833EC2

;@routine hedgefire_module 0x4C0 anchor=6:esi
; Whether the loaded engine module is Hedgefire's, told by its option count as in session_rows: the carry flag is clear when it is.
; eax, ecx and edx are lost.
    push esi
    call hedgefire_module_pc
hedgefire_module_pc:
    pop esi
    call dword ptr [{mod_interface}]
    mov ecx, eax
    call dword ptr [{setup_interface}]
    test eax, eax
    je hedgefire_module_none
    mov edx, dword ptr [eax]
    mov ecx, eax
    call dword ptr [edx + 0xC0]
    cmp eax, {module_options}
    pop esi
    ret
hedgefire_module_none:
    pop esi
    stc
    ret

;@routine merged_side 0x500
; eax a map's match category: whether a side stands for both its armies, so that its flag is the one of the two (0x892C50): the stock
; game's Panzerkrieg (3), and Stonewall (2) in Hedgefire. The answer is in al, in dl and in the zero flag, set for yes. ecx is lost.
    cmp eax, 3
    je merged_side_yes
    cmp eax, 2
    jne merged_side_no
    call {hedgefire_module}
    jb merged_side_no
merged_side_yes:
    mov al, 1
    mov dl, 1
    cmp al, dl
    ret
merged_side_no:
    xor eax, eax
    xor edx, edx
    cmp eax, 1
    ret

;@routine merged_details_computer 0x530
; 0x831D70 at 0x83227A: a computer's flag among a game's details, the category in edi.
    mov eax, edi
    jmp {merged_side}

;@routine merged_details_person 0x540
; 0x831D70 at 0x831FE6: a person's flag there, the category at [esp + 0x80] of the caller; the sete after it reads the zero flag.
    mov eax, dword ptr [esp + 0x84]
    jmp {merged_side}

;@routine merged_loading 0x550
; 0x8B02C0 (a player's row on the loading screen) at 0x8B067C, the category at [esp + 0x78] of the caller; its sete reads the zero flag.
    mov eax, dword ptr [esp + 0x7C]
    jmp {merged_side}

;@routine show_label 0x560 anchor=6:ebp
; Shows or hides (edi 1 or 0) the widget named at ebx, on the screen of the form that holds the panel esi: through a label holder of
; 0xD0 bytes made for the moment, as the stock code makes them (0x890C40 names the screen the same way). eax, ecx and edx are lost.
    push ebp
    call show_label_pc
show_label_pc:
    pop ebp
    sub esp, 0xD0
    mov ecx, esp
    call dword ptr [{label_ctor}]
    mov eax, dword ptr [esi + 4]
    add eax, 0x24
    lea ecx, [eax + 0x10]
    cmp dword ptr [eax + 0x14], ecx
    je show_label_short
    mov eax, dword ptr [eax]
show_label_short:
    push ebx
    push eax
    lea ecx, [esp + 8]
    call dword ptr [{bind_widget}]
    push edi
    lea ecx, [esp + 4]
    mov edx, dword ptr [ecx]
    call dword ptr [edx + 4]
    mov ecx, esp
    call dword ptr [{label_dtor}]
    add esp, 0xD0
    pop ebp
    ret

;@routine merged_names 0x5D0 anchor=14:ebp
; 0x833750 (the lobby's list) at 0x833905, once the map's settings are read at [esp + 0x1B0]: esi the list with the sides' two headings
; at +0x538 and +0x608, their texts at [esp + 0x10] ("Allies") and [esp + 0x28] ("Axis"), bl whether the first four places are the Axis'.
; On a Stonewall map of Hedgefire a side is called by its two armies, and the heading of the column beside it makes room for the
; longer name. Everything is as before the site at the end, but for the replaced store.
    mov byte ptr [esp + 0xE3C], 3
    pushad
    call merged_names_pc
merged_names_pc:
    pop ebp
    mov edi, dword ptr [esp + 0xE24]
    call 0x8916E0
    xor edi, edi
    cmp eax, 2
    jne merged_names_column
    call {hedgefire_module}
    jb merged_names_column
    inc edi
    lea eax, [esp + 0x30]
    push eax
    push {allies_name}
    call dword ptr [{get_string}]
    lea eax, [esp + 0x48]
    push eax
    push {axis_name}
    call dword ptr [{get_string}]
    lea eax, [esi + 0x538]
    lea edx, [esi + 0x608]
    test bl, bl
    je merged_names_set
    xchg eax, edx
merged_names_set:
    push edx
    mov ecx, eax
    lea eax, [esp + 0x34]
    push eax
    call dword ptr [{set_text}]
    pop ecx
    lea eax, [esp + 0x48]
    push eax
    call dword ptr [{set_text}]
merged_names_column:
    xor edi, 1
    lea ebx, [{column_label}]
    call {show_label}
    lea ebx, [{column_label_2}]
    call {show_label}
    popad
    jmp 0x83390D
