; After Plat::Input::GetComboKeyFromName and before both the order and
; its display text are built. ComboKey is a count followed by up to four
; InputKeys. An existing modified key (including either ping) stays intact.
;@routine camera_orders 0x19A0
    cmp dword ptr [eax], 1
    jne order_ready
    mov ecx, dword ptr [eax + 4]
    cmp ecx, 0x57
    je order_alt
    cmp ecx, 0x41
    je order_alt
    cmp ecx, 0x53
    je order_alt
    cmp ecx, 0x44
    jne order_ready
order_alt:
    mov dword ptr [eax + 8], ecx
    mov dword ptr [eax + 4], 0x86
    mov dword ptr [eax], 2
order_ready:
    mov ecx, dword ptr [eax]
    test ecx, ecx
    mov dword ptr [esp + 0x14], ecx
    jmp 0x1017A5DD
