; Hedgefire's executable: the lobby's option panel with eight rows (docs/game-options.md,
; "The executable"; sites in config/executable-patch.json).
;
; OnlineOptionsPanel (esi or edi in its methods) keeps three rows of widget holders: labels at
; +0x18, dropdowns at +0x288, texts at +0x9D8. The build grows the GameSetupForm that holds the panel
; and puts eight rows right after it, at the panel's +{labels}, +{combos} and +{texts} ({rows} each,
; strides 0xD0, 0x270, 0xD0). These routines make and destroy those rows and stand in for the two
; 3-byte instructions that cannot take the new offsets in place. The stock rows stay made and unused.
;
; The holders are made and destroyed with the stock vector iterators, which take their arguments on
; the stack and remove them (stdcall): 0x5F7D5C (pointer, size, count, constructor, destructor) and
; 0x5F7CF2 (pointer, size, count, destructor). Branches are relative; the one import slot a routine
; reads is reached from its anchor, so no routine holds an absolute address.

;@routine construct_rows 0x000 anchor=5:eax
; OnlineOptionsPanel's constructor (0x8354C0) at 0x835553, after its three vector constructions:
; esi the panel, edi the label constructor, ebp the label destructor, ebx the dropdown constructor.
; The dropdown destructor's slot is read from the anchor and stays on the stack as the dropdowns'
; last argument. eax, ecx and edx are free here.
    call construct_rows_pc
construct_rows_pc:
    pop eax
    push dword ptr [{combo_dtor}]
    push ebp
    push edi
    push {rows}
    push 0xD0
    lea eax, [esi + {labels}]
    push eax
    call 0x5F7D5C
    push ebx
    push {rows}
    push 0x270
    lea eax, [esi + {combos}]
    push eax
    call 0x5F7D5C
    push ebp
    push edi
    push {rows}
    push 0xD0
    lea eax, [esi + {texts}]
    push eax
    call 0x5F7D5C
    lea ecx, [esi + 0xC48]
    jmp 0x835559

;@routine destroy_rows 0x080
; OnlineOptionsPanel's destructor (0x435D50) at 0x435E1B, after its other members and before its
; three vector destructions: esi the panel, edi the label destructor, ebx the dropdown destructor.
; The eight rows go in the reverse order of their making; then the replaced pushes (the stock texts'
; destruction) and back. eax is free here.
    push edi
    push {rows}
    push 0xD0
    lea eax, [esi + {texts}]
    push eax
    call 0x5F7CF2
    push ebx
    push {rows}
    push 0x270
    lea eax, [esi + {combos}]
    push eax
    call 0x5F7CF2
    push edi
    push {rows}
    push 0xD0
    lea eax, [esi + {labels}]
    push eax
    call 0x5F7CF2
    push edi
    push 3
    push 0xD0
    jmp 0x435E23

;@routine fill_labels 0x100
; 0x835350 (fill each row from the id list) at 0x835379: edi the panel, eax its dropdowns (0x835373
; already points at the new ones). The labels' pointer, then the replaced store and back.
    add edi, {labels}
    mov dword ptr [esp + 0x14], eax
    jmp 0x835380

;@routine select_labels 0x120
; 0x836770 (select each row's value) at 0x8367D3: esi the panel, eax a value to store. The labels'
; pointer, then the replaced store and back; 0x8367DA moves esi to the new dropdowns.
    lea ebp, [esi + {labels}]
    mov dword ptr [esp + 0x14], eax
    jmp 0x8367DA

;@routine session_rows 0x140
; 0x883550, which makes the lobby session's option list, at 0x8835CF (mov edx, 3, the list's size):
; ebp the engine module's DLLSetupInterface. Hedgefire's options go into the list only when the
; loaded module has them, told by its option count (slot +0xC0: 12 in Hedgefire's module, 7 in the
; stock WW2Mod.dll, which ends the start of a skirmish whose list holds options it does not know:
; "Mod failed validation: 16"). edx the list's size, ecx kept, then back.
    push eax
    push ecx
    mov eax, dword ptr [ebp]
    mov ecx, ebp
    call dword ptr [eax + 0xC0]
    pop ecx
    cmp eax, {module_options}
    mov edx, {rows}
    jae session_rows_all
    mov edx, {stock_rows}
session_rows_all:
    pop eax
    jmp 0x8835D4

;@routine session_loop_end 0x180
; 0x883550's loop over the id list, at 0x88361E (cmp esi, 0Ch; mov [ebx+4], eax; jb 0x8835F0): the
; replaced store, then the loop runs for as many pairs as session_rows gave the list, read from the
; list itself (its data and end pointers at [esp+48h] and [esp+4Ch]); edi is the next pair's byte
; offset. edx is reloaded by the loop and cleared after it.
    mov dword ptr [ebx + 4], eax
    mov edx, dword ptr [esp + 0x4C]
    sub edx, dword ptr [esp + 0x48]
    cmp edi, edx
    jb 0x8835F0
    jmp 0x883626
