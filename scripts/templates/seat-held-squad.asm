; Hedgefire: seat a held squad again after a reinforcement soldier joined it (docs/base-reinforcement.md).
; Assembled by scripts/build-engine-dll.py at the start of the .hfcave section, after the hook at
; 0x101D0F6D jumped here. Position independent: the import slots are read relative to get_pc.
; Registers and flags are restored before the three replaced instructions run again.
; The build removes every ';' comment before assembling: Keystone reads ';' as a statement separator.
; {group_begin} and {group_end} become ebp-relative operands, {back} the return address.
;
; edi = the squad. If it is held: the holder entity (0x1037CBD0) and its HoldExt (0x10014590); begin
; the exit (0x102F9F90); release every member (0x102F9EF0); remove the squad from the hold's books
; (0x102FA2B0); load it again at once (0x102FA7D0), which seats every member, the new one too.
    pushal
    pushfd
    call get_pc
get_pc:
    pop ebp
    mov eax, edi
    call 0x1037CBD0
    test eax, eax
    je done
    call 0x10014590
    test eax, eax
    je done
    mov esi, eax
    sub esp, 16
    xor eax, eax
    mov dword ptr [esp], eax
    mov dword ptr [esp + 4], eax
    mov dword ptr [esp + 8], eax
    mov dword ptr [esp + 12], eax
    mov eax, esp
    push eax
    push esi
    mov ebx, edi
    call 0x102F9F90
    or ecx, 0xffffffff
    test eax, eax
    je have_exit
    mov ecx, dword ptr [eax + 0x3c]
have_exit:
    mov dword ptr [esp + 12], ecx
    lea ecx, [edi + 0x74]
    mov edx, dword ptr [{group_begin}]
    call edx
    mov dword ptr [esp + 4], eax
    lea ecx, [edi + 0x74]
    mov edx, dword ptr [{group_end}]
    call edx
    mov dword ptr [esp + 8], eax
release_loop:
    mov eax, dword ptr [esp + 4]
    cmp eax, dword ptr [esp + 8]
    je released
    push 1
    push 0
    push dword ptr [esp + 20]
    push dword ptr [eax]
    call 0x102F9EF0
    add dword ptr [esp + 4], 4
    jmp release_loop
released:
    push edi
    mov ecx, esi
    call 0x102FA2B0
    mov dword ptr [esp], 0x3F800000
    xor eax, eax
    mov dword ptr [esp + 4], eax
    mov dword ptr [esp + 8], eax
    mov dword ptr [esp + 12], eax
    mov eax, esp
    push 1
    push 0
    push eax
    mov ecx, edi
    mov edx, esi
    call 0x102FA7D0
    add esp, 16
done:
    popfd
    popal
    mov eax, dword ptr [edi + 0x4c]
    push ecx
    lea ebx, [esp + 0x10]
    jmp {back}
