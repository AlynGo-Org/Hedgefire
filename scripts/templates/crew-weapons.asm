; Hedgefire's engine module: a picked-up weapon goes to a free man of a crew, never to the gun or to a man
; serving it (docs/squad-weapons.md, "Crews at their gun").
;
; The engine keeps a squad's weapons in its item list (SquadItemSlotExt, extension 5, the list at +0x14:
; begin +0x18, end +0x1C; an item's holder at +0xC, 0 while it waits for a free man). It hands a weapon to
; the first member of the squad without one, and a gun is a member of its crew's squad (TeamWeaponExt,
; extension 0x30): the gun itself took the first weapon in place of its own, and its crew, whose place and
; poses follow the gun's weapon, stood beside it with empty hands and after an attack order walked away
; from it (the owner's report, 2026-12-16; probe_gun_crew_control). The next two went to the men serving
; it (TeamWeaponUserExt, extension 0x2F, its state at +0x14: 0 not serving), whose weapon is put away as
; they take their place, and the free man got none. No stock or Blitzkrieg crew can pick a weapon up, so
; their game never meets it.
;
; So neither counts as a free man: the weapons wait in the list for the crew's other men, as the engine
; lets a squad's spare weapons wait for men who join, and the gun's men take one when they leave it.
; Engine functions (WW2Mod.dll 2.602):
;   0x10260030 a member leaves the list (eax the member; stdcall list, 0, 0; ret 0xC): his weapon goes to
;     another free man, else it waits
;   0x1025F4C0 a member joins it (ecx the list, stdcall the member, ret 4): he takes the first waiting
;     weapon
;   0x1028D640 his weapons in hand or put away (eax the man, stdcall the flag, ret 4)
; Assembled by scripts/build-engine-dll.py into the module's .hfcave section (game-options.asm explains
; {name} and {name_d}).

;@routine free_man 0xB40 anchor=7:ecx
; The search for a weapon's holder (0x1025F6D0) has a member of the squad, ebx, and his combat extension,
; eax (hook at 0x1025F771: test eax, eax; je 0x1025F7DA, the next member; call 0x1030FE60, his hardpoint).
    push eax
    push esi
    call free_man_pc
free_man_pc:
    pop ecx
    mov esi, ecx
    cmp dword ptr [esp + 4], 0
    je free_man_next
    mov ecx, dword ptr [ebx + 0x3C]             ; the controller, read by the search already
    push 0x30
    call dword ptr [esi {entity_qi_d}]
    test eax, eax
    jne free_man_next                           ; the gun
    mov ecx, dword ptr [ebx + 0x3C]
    push 0x2F
    call dword ptr [esi {entity_qi_d}]
    test eax, eax
    je free_man_free
    cmp dword ptr [eax + 0x14], 0
    jne free_man_next                           ; a man serving it
free_man_free:
    pop esi
    pop eax
    call 0x1030FE60
    jmp 0x1025F77A
free_man_next:
    pop esi
    pop eax
    jmp 0x1025F7DA

;@routine crew_tick 0xBA0 anchor=5:edx
; A crewman's update (0x102EAC70, esi his TeamWeaponUserExt), each tick: serving, he hands a weapon he
; holds back to the squad (he took his place with it, or a loaded game gave it to him), and his own
; weapon, in his hands again, is put away as it was when he took his place.
    call crew_tick_pc
crew_tick_pc:
    pop edx
    push ebx
    push edi
    cmp dword ptr [esi + 0x14], 0
    je crew_tick_done
    mov edi, dword ptr [esi + 0x10]
    test edi, edi
    je crew_tick_done
    mov eax, dword ptr [edi + 0x38]             ; his squad
    test eax, eax
    je crew_tick_done
    mov ecx, dword ptr [eax + 0x48]             ; its controller
    test ecx, ecx
    je crew_tick_done
    push 5
    call dword ptr [edx {qi_slot_d}]
    test eax, eax
    je crew_tick_done
    lea ebx, [eax + 0x14]
    mov ecx, dword ptr [ebx + 0x18]
crew_tick_item:
    cmp ecx, dword ptr [ebx + 0x1C]
    je crew_tick_done
    mov eax, dword ptr [ecx]
    add ecx, 4
    test eax, eax
    je crew_tick_item
    cmp dword ptr [eax + 0xC], edi
    jne crew_tick_item
    push 0
    push 0
    push ebx
    mov eax, edi
    call 0x10260030
    push 0
    mov eax, edi
    call 0x1028D640
crew_tick_done:
    pop edi
    pop ebx
    push ebp
    mov ebp, esp
    and esp, 0xFFFFFFF8
    mov eax, dword ptr [esi + 0x14]
    jmp 0x102EAC79

;@routine crew_leaves 0xC20 anchor=5:edx
; The end of leaving a gun (0x102EAB60, ebp the man's TeamWeaponUserExt; hook at 0x102EAC57: mov byte
; [ebp + 0x40], 0; mov dword [ebp + 0x14], 0, the state; then pop ebp; pop ecx; ret 4): a living man who
; served it and holds nothing takes a waiting weapon.
    call crew_leaves_pc
crew_leaves_pc:
    pop edx
    mov eax, dword ptr [ebp + 0x14]
    mov byte ptr [ebp + 0x40], 0
    mov dword ptr [ebp + 0x14], 0
    test eax, eax
    je crew_leaves_end
    push ebx
    push edi
    mov edi, dword ptr [ebp + 0x10]
    test edi, edi
    je crew_leaves_done
    test byte ptr [edi + 0x50], 0x10            ; in play, as the search asks (0x1025F757)
    je crew_leaves_done
    mov eax, dword ptr [edi + 0x38]
    test eax, eax
    je crew_leaves_done
    mov ecx, dword ptr [eax + 0x48]
    test ecx, ecx
    je crew_leaves_done
    push 5
    call dword ptr [edx {qi_slot_d}]
    test eax, eax
    je crew_leaves_done
    lea ebx, [eax + 0x14]
    xor edx, edx                                ; a waiting weapon found
    mov ecx, dword ptr [ebx + 0x18]
crew_leaves_item:
    cmp ecx, dword ptr [ebx + 0x1C]
    je crew_leaves_items
    mov eax, dword ptr [ecx]
    add ecx, 4
    test eax, eax
    je crew_leaves_item
    cmp dword ptr [eax + 0xC], edi
    je crew_leaves_done                         ; he holds one
    cmp dword ptr [eax + 0xC], 0
    jne crew_leaves_item
    mov edx, 1
    jmp crew_leaves_item
crew_leaves_items:
    test edx, edx
    je crew_leaves_done
    push edi
    mov ecx, ebx
    call 0x1025F4C0
crew_leaves_done:
    pop edi
    pop ebx
crew_leaves_end:
    jmp 0x102EAC62

;@routine member_joins 0xCC0 anchor=6:edx
; A member joins the squad's list (0x1025F4C0, ecx the list, the member on the stack; hook at its first two
; instructions, push -1; mov eax, fs:[0]): a gun, which joins its crew's squad each time it is set up, takes
; no waiting weapon.
    push ecx
    call member_joins_pc
member_joins_pc:
    pop edx
    mov eax, dword ptr [esp + 8]
    test eax, eax
    je member_joins_stock
    mov ecx, dword ptr [eax + 0x3C]
    test ecx, ecx
    je member_joins_stock
    push 0x30
    call dword ptr [edx {entity_qi_d}]
    test eax, eax
    je member_joins_stock
    pop ecx
    ret 4
member_joins_stock:
    pop ecx
    push -1
    mov eax, dword ptr fs:[0]
    jmp 0x1025F4C8
