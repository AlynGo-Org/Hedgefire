; Hedgefire's engine routines for reinforcement from inside (docs/base-reinforcement.md).
; Assembled by scripts/build-engine-dll.py into the new .hfcave section of the engine module.
;
; Each routine starts with a `;@routine <name> <offset> [anchor=<n>]` line: it is assembled at
; the section's start + offset. A routine that reads an import slot finds its own address first
; (call/pop) and reads the slot relative to it, because the module has a dynamic base (ASLR) and
; patched code may carry no absolute address. `anchor` is where that address points, counted from
; the routine's start; the build turns {qi_slot}, {cast_slot}, {group_begin} and {group_end} into
; operands such as `ebp - 0x26088b` measured from it. {room} is the address of the room routine.
; The build removes every ';' comment before assembling: Keystone reads ';' as a statement separator.
;
; Engine functions (WW2Mod.dll 2.602, preferred base 0x10000000):
;   0x1037CBD0 HolderOf(eax = squad) -> holder entity, or 0 when the squad's hold state is 1 (outside)
;   0x10014590 HoldExtOf(eax = entity) -> the entity's HoldExt (extension 0x11)
;   0x102F9F90 BeginExit(ebx = squad; holdExt, &position), 0x102F9EF0 ReleaseEntity(esi = holdExt;
;              entity, exit, 0, 1), 0x102FA2B0 RemoveSquad(ecx = holdExt; squad),
;   0x102FA7D0 InstantLoad(ecx = squad, edx = holdExt; &params, 0, 1)
;   0x102560B0 SlotsOfOthers(holdData, squad): slots the hold's other squads use (stdcall)
;   0x10255C60 SlotsOf(eax = squad): slots the squad uses
;   0x10030300 AttributesOf(esi = attribute object) -> the hold's attributes: num_slots at +4
; A squad's hold state is extension 0xC's +0x2c: 1 outside, 3 leaving (BeginExit sets it), anything
; else held; its holder entity is at +0x24. A squad ordered out walks to the exit for about a second
; before BeginExit; meanwhile its active state (the SquadController's +0x20c, virtual +4, as
; Squad_GetActiveCommand reads it) is SQUADSTATEID_Unload (9), or HoldUnload (10).

;@routine seat 0x000 anchor=7
; After a reinforcement soldier joined a squad (hook at 0x101D0F6D, right after the spawn call in
; slot +0x54 of SquadReinforceProductionItem; edi = the squad): if the squad is held, not ordered
; out and not leaving, take the steps of the engine's own instant unload (0x102FA6C0) without its move order,
; then the instant load, which seats every member, the new one too. A squad that is ordered out
; or leaving its hold is left alone: the new soldier joins it outside.
    pushal
    pushfd
    call get_pc
get_pc:
    pop ebp
    mov eax, dword ptr [edi + 0x48]
    test eax, eax
    je done
    mov ecx, dword ptr [eax + 0x20c]
    test ecx, ecx
    je seat_not_unloading
    mov edx, dword ptr [ecx]
    call dword ptr [edx + 4]
    cmp eax, 9
    je done
    cmp eax, 10
    je done
seat_not_unloading:
    mov ecx, dword ptr [edi + 0x48]
    push 0xc
    mov edx, dword ptr [{qi_slot}]
    call edx
    test eax, eax
    je done
    cmp dword ptr [eax + 0x2c], 3
    je done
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
    jmp 0x101D0F75

;@routine room 0x140 anchor=6
; Has the squad's hold room for one soldier more? eax = the squad; returns al = 1 (room, or the
; squad is not held, ordered out or leaving) or 0 (full). Every other register is kept.
    push ebp
    call room_pc
room_pc:
    pop ebp
    push ebx
    push ecx
    push edx
    push esi
    push edi
    mov edi, eax
    mov eax, dword ptr [edi + 0x48]
    test eax, eax
    je room_yes
    mov ecx, dword ptr [eax + 0x20c]
    test ecx, ecx
    je room_not_unloading
    mov edx, dword ptr [ecx]
    call dword ptr [edx + 4]
    cmp eax, 9
    je room_yes
    cmp eax, 10
    je room_yes
room_not_unloading:
    mov ecx, dword ptr [edi + 0x48]
    push 0xc
    mov edx, dword ptr [{qi_slot}]
    call edx
    test eax, eax
    je room_yes
    cmp dword ptr [eax + 0x2c], 3
    je room_yes
    mov eax, edi
    call 0x1037CBD0
    test eax, eax
    je room_yes
    call 0x10014590
    test eax, eax
    je room_yes
    mov esi, dword ptr [eax + 0x24]
    test esi, esi
    je room_yes
    mov eax, dword ptr [esi + 0x10]
    test eax, eax
    je room_yes
    push eax
    mov edx, dword ptr [{cast_slot}]
    call edx
    test eax, eax
    je room_yes
    push esi
    mov esi, eax
    call 0x10030300
    pop esi
    test eax, eax
    je room_yes
    mov ebx, dword ptr [eax + 4]
    push edi
    push esi
    call 0x102560B0
    push eax
    mov eax, edi
    call 0x10255C60
    pop ecx
    add eax, ecx
    inc eax
    cmp eax, ebx
    ja room_no
room_yes:
    mov eax, 1
    jmp room_end
room_no:
    xor eax, eax
room_end:
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    pop ebp
    ret

;@routine check 0x200
; The item's check (slot +0x50), reached from 0x101D06A8 when the squad (edi) is held: refuse as
; the stock test did (0x101D0785) only when the hold has no room; otherwise go on at 0x101D06AE.
    mov eax, edi
    call {room}
    test al, al
    jne 0x101D06AE
    jmp 0x101D0785

;@routine produce 0x220
; The item's can-produce test (slot +0x40), reached from 0x101D082B when the squad (ebx) is held:
; refuse as the stock test did (0x101D092C) only when the hold has no room; otherwise go on at
; 0x101D0831.
    mov eax, ebx
    call {room}
    test al, al
    jne 0x101D0831
    jmp 0x101D092C

;@routine spawn 0x240
; The spawn (0x101D09A0), reached from 0x101D09E9 with the squad's hold extension in eax and the
; squad in ebp: a squad that is not held spawns its soldier as before (0x101D09F2); a held squad
; does too when its hold has room. The spawn fails as the stock test made it fail for every held
; squad (eax 0, 0x101D0ECE; the engine cancels and refunds the order) when the hold is full, or
; when the squad is being ordered out: a soldier that joins it outside then stalls the unload, the
; others waiting at the exit (probe_reinforce_held_timing, run 20261201T073759Z).
    cmp dword ptr [eax + 0x24], 0
    je spawn_go
    push eax
    push ecx
    push edx
    mov eax, dword ptr [ebp + 0x48]
    test eax, eax
    je spawn_room
    mov ecx, dword ptr [eax + 0x20c]
    test ecx, ecx
    je spawn_room
    mov edx, dword ptr [ecx]
    call dword ptr [edx + 4]
    cmp eax, 9
    je spawn_refuse
    cmp eax, 10
    je spawn_refuse
spawn_room:
    mov eax, ebp
    call {room}
    test al, al
    pop edx
    pop ecx
    pop eax
    jne spawn_go
    xor eax, eax
    jmp 0x101D0ECE
spawn_refuse:
    pop edx
    pop ecx
    pop eax
    xor eax, eax
    jmp 0x101D0ECE
spawn_go:
    jmp 0x101D09F2
