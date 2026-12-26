; --- The Stonewall maps' rows (docs/stonewall.md) ----------------------------------------------------------------
; Rows 8 to 15 are the eight options of a Stonewall map (match category 2), drawn in the places of the ordinary eight. A holder's
; second virtual function shows or hides its widget (one argument, which the function removes). The panel lies at +0x12F0 of the
; form that keeps the map's match category at +0x6130, so that the panel finds it at +0x4E40.

;@routine stonewall_rows 0x200
; 0x836AB0 at 0x836B2F, where the match categories 2, 4 and 5 hide every row: esi the panel, eax the category, the function's own
; argument at [esp + 0x6C]. For category 2 the Stonewall rows show then: every label, the dropdowns for the host and the texts for
; the others, and the rows' values as the stock code gives them for the other categories. ebx, ebp and edi are free here.
    push eax
    push 0
    mov edi, esi
    call 0x834FA0
    pop eax
    cmp eax, 2
    jne stonewall_rows_end
    call 0x45A9E0
    mov edx, dword ptr [eax]
    mov ecx, eax
    call dword ptr [edx + 0x54]
    mov edx, dword ptr [eax]
    mov ecx, eax
    call dword ptr [edx + 0x6C]
    movzx ebx, al
    lea edi, [esi + {second_labels}]
    lea ebp, [esi + {second_combos}]
    push {second_rows}
stonewall_rows_next:
    push 1
    mov ecx, edi
    mov edx, dword ptr [ecx]
    call dword ptr [edx + 4]
    mov eax, ebx
    xor eax, 1
    push eax
    lea ecx, [edi + {labels_to_texts}]
    mov edx, dword ptr [ecx]
    call dword ptr [edx + 4]
    push ebx
    mov ecx, ebp
    mov edx, dword ptr [ecx]
    call dword ptr [edx + 4]
    add edi, 0xD0
    add ebp, 0x270
    dec dword ptr [esp]
    jne stonewall_rows_next
    pop eax
    mov ecx, dword ptr [esp + 0x6C]
    push ecx
    push esi
    test ebx, ebx
    je stonewall_rows_client
    call 0x836770
    jmp stonewall_rows_end
stonewall_rows_client:
    call 0x8368C0
stonewall_rows_end:
    jmp 0x836B38

;@routine hide_second_rows 0x2A0
; 0x836AB0 at 0x836D54, categories 0 and 1, after the loop over the ordinary rows: esi the panel. The Stonewall rows, which the
; call that shows every row has shown too, are hidden; then the replaced instruction and back.
    push ebx
    push edi
    push ebp
    mov ebx, {second_rows}
    lea edi, [esi + {second_labels}]
    lea ebp, [esi + {second_combos}]
hide_second_rows_next:
    push 0
    mov ecx, edi
    mov edx, dword ptr [ecx]
    call dword ptr [edx + 4]
    push 0
    lea ecx, [edi + {labels_to_texts}]
    mov edx, dword ptr [ecx]
    call dword ptr [edx + 4]
    push 0
    mov ecx, ebp
    mov edx, dword ptr [ecx]
    call dword ptr [edx + 4]
    add edi, 0xD0
    add ebp, 0x270
    dec ebx
    jne hide_second_rows_next
    pop ebp
    pop edi
    pop ebx
    mov eax, dword ptr [esi + 0x1468]
    jmp 0x836D5A

;@routine ticker_choice 0x320
; 0x836770 (select each row's value) at 0x8367F2: the ticker's dropdown and label show when the first victory condition is chosen
; (zero at [esp + 0x14]; the sete after it reads the flag). On a Stonewall map (category 2) the flag says no. The panel is the
; function's first argument, [esp + 0x68]; edx is loaded again after it.
    mov edx, dword ptr [esp + 0x68]
    cmp dword ptr [edx + 0x4E40], 2
    je ticker_choice_hidden
    cmp dword ptr [esp + 0x14], 0
    jmp 0x8367F7
ticker_choice_hidden:
    or edx, 1
    jmp 0x8367F7

;@routine ticker_text 0x350
; 0x8368C0 (write each row's value as text) at 0x83699F: the same for the ticker's text and label; the condition at [esp + 0x10], the
; panel at [esp + 0x90].
    mov edx, dword ptr [esp + 0x90]
    cmp dword ptr [edx + 0x4E40], 2
    je ticker_text_hidden
    cmp dword ptr [esp + 0x10], 0
    jmp 0x8369A4
ticker_text_hidden:
    or edx, 1
    jmp 0x8369A4
