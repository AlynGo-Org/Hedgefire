; Hedgefire's engine module: every unit speaks with the voice of its own army (docs/unit-voices.md).
;
; A voice's file is named after its army, its speaker and what is said (cb_cmd_sel_...: British, commando, selected). The stock engine
; takes the army from the player: it looks a unit's voice code, two letters of its blueprint (speaker_specific, speaker_generic), up
; in the list of its player's army (Data\game\speechtuning.lua, "characters"), and puts that army's letter and folder before the
; name. A unit of another army is mute then, or speaks with another accent where both lists have the code.
;
; Here a code may name its army with a third letter, the one that army's files begin with (race_path.speech_code: l, x, c or p). A code
; without one belongs to its player's army, unless that army does not know it and the other army of the side does: then the letter is
; written into the code where the game keeps it, for the whole run, and is right for every player who has such a unit.
;
; Engine functions and data (WW2Mod.dll 2.602): 0x10147820 the lists' lookup (ecx the code; out, player, seed, kinds of speech),
; 0x10005B00 a code in one army's list (edx the list, the code on the stack; edx back when it is not there), 0x1014B290 a code's
; number among the 87 the engine knows (esi the code), 0x100051B0 a squad blueprint's interface part (eax in and out; the squad's own
; code at +0xA88), 0x10003990 an army's blueprint (eax in and out: +0x5E1 its folder, +0x6FC the code of its letter), [0x105D4D68] the
; speech settings (+0x5C754 the lists in the order of the armies' blueprints, 24 bytes each, +0x5C758 their number). A player has his
; army's number at +0x1F4 and its blueprint at +0x1FC. A code is {up to three letters, their address, the next code}. A speaker (0x38
; bytes) keeps the unit's own code at +0x18, its kind at +0x28 (0 a soldier, 1 a squad, 2 a player), the soldier at +0x34.
; Assembled by scripts/build-engine-dll.py into the module's .hfcave section (game-options.asm explains {name} and {name_d}).

;@routine army_of_letter 0x1400 anchor=6:ebx
; al a letter: the blueprint of the army whose voices begin with it in eax and its number in edx, or 0 in eax. ecx is lost.
    push ebx
    call army_of_letter_pc
army_of_letter_pc:
    pop ebx
    push esi
    push edi
    movzx edi, al
    xor esi, esi
    test edi, edi
    je army_of_letter_none
army_of_letter_next:
    call dword ptr [{group_manager}]
    mov ecx, eax
    push 6
    call dword ptr [{group_count}]
    cmp esi, eax
    jae army_of_letter_none
    call dword ptr [{group_manager}]
    mov ecx, eax
    push esi
    push 6
    call dword ptr [{group_at}]
    test eax, eax
    je army_of_letter_step
    call 0x10003990
    test eax, eax
    je army_of_letter_step
    cmp dword ptr [eax + 0x6FC], edi
    je army_of_letter_end
army_of_letter_step:
    inc esi
    jmp army_of_letter_next
army_of_letter_none:
    xor eax, eax
army_of_letter_end:
    mov edx, esi
    pop edi
    pop esi
    pop ebx
    ret

;@routine squad_letter 0x1460 anchor=6:ebx
; eax a soldier: the third letter of his squad's own voice code in eax, 0 when he has no squad. ecx and edx are lost.
    push ebx
    call squad_letter_pc
squad_letter_pc:
    pop ebx
    mov eax, dword ptr [eax + 0x38]
    test eax, eax
    je squad_letter_end
    push eax
    call dword ptr [{squad_pbg}]
    test eax, eax
    je squad_letter_end
    call 0x100051B0
    test eax, eax
    je squad_letter_end
    movzx eax, byte ptr [eax + 0xA8A]
squad_letter_end:
    pop ebx
    ret

;@routine speaker_army 0x14A0
; eax a speaker: the blueprint of the army whose voice it has, 0 for its player's own. ecx and edx are lost.
    push esi
    mov esi, eax
    movzx eax, byte ptr [esi + 0x1A]
    call {army_of_letter}
    test eax, eax
    jne speaker_army_end
    cmp dword ptr [esi + 0x28], 0
    jne speaker_army_end
    mov eax, dword ptr [esi + 0x34]
    test eax, eax
    je speaker_army_end
    call {squad_letter}
    call {army_of_letter}
speaker_army_end:
    pop esi
    ret

;@routine voice_known 0x14E0 anchor=6:ebx
; eax an army's number, ecx a code: the zero flag is clear when that army's list has it. eax and edx are lost.
    push ebx
    call voice_known_pc
voice_known_pc:
    pop ebx
    push ecx
    mov edx, dword ptr [{speech_tuning}]
    cmp eax, dword ptr [edx + 0x5C758]
    jae voice_known_none
    lea eax, [eax + eax*2]
    mov edx, dword ptr [edx + 0x5C754]
    lea edx, [edx + eax*8]
    push ecx
    call 0x10005B00
    cmp eax, edx
    pop ecx
    pop ebx
    ret
voice_known_none:
    pop ecx
    pop ebx
    cmp eax, eax
    ret

;@routine voice_table 0x1520 anchor=6:ebx
; The lookup (0x10147820) at 0x1014784C, in place of mov eax, [ebp + 0x1F4]: ecx the unit's code, ebp its player. eax becomes the
; number of the army whose list is read, ecx the code to look for in it, without its third letter. edx is lost.
    push ebx
    call voice_table_pc
voice_table_pc:
    pop ebx
    push esi
    mov esi, ecx
    movzx eax, byte ptr [esi + 2]
    call {army_of_letter}
    test eax, eax
    jne voice_table_named
    mov eax, dword ptr [ebp + 0x1F4]
    mov ecx, esi
    call {voice_known}
    jne voice_table_own
    ; The other army of his side: l and c, x and p.
    mov ecx, dword ptr [ebp + 0x1FC]
    test ecx, ecx
    je voice_table_own
    movzx ecx, byte ptr [ecx + 0x6FC]
    mov al, 0x63
    cmp cl, 0x6C
    je voice_table_other
    mov al, 0x6C
    cmp cl, 0x63
    je voice_table_other
    mov al, 0x70
    cmp cl, 0x78
    je voice_table_other
    mov al, 0x78
    cmp cl, 0x70
    jne voice_table_own
voice_table_other:
    call {army_of_letter}
    test eax, eax
    je voice_table_own
    push eax
    push edx
    mov eax, edx
    mov ecx, esi
    call {voice_known}
    pop edx
    pop eax
    je voice_table_own
    mov al, byte ptr [eax + 0x6FC]
    mov byte ptr [esi + 2], al
voice_table_named:
    mov eax, dword ptr [esi]
    and eax, 0xFFFF
    lea ecx, [{voice_key}]
    mov dword ptr [ecx], eax
    mov dword ptr [ecx + 4], ecx
    mov dword ptr [ecx + 8], 0
    mov eax, edx
    pop esi
    pop ebx
    ret
voice_table_own:
    mov ecx, esi
    pop esi
    pop ebx
    mov eax, dword ptr [ebp + 0x1F4]
    ret

;@routine soldier_voice 0x15C0 anchor=6:ebx
; A soldier's own chatter (0x101479C0) at 0x10147AFF and 0x10147B50, in place of the lookup: ecx his code, the soldier at the
; caller's [esp + 0x54]. In a squad with another army's voice he has that army's too: the lookup gets his code with its letter.
    push ebx
    call soldier_voice_pc
soldier_voice_pc:
    pop ebx
    push ecx
    mov eax, dword ptr [esp + 0x60]
    call {squad_letter}
    push eax
    call {army_of_letter}
    pop edx
    pop ecx
    test eax, eax
    je soldier_voice_own
    shl edx, 16
    mov eax, dword ptr [ecx]
    and eax, 0xFFFF
    or eax, edx
    lea ecx, [{soldier_key}]
    mov dword ptr [ecx], eax
    mov dword ptr [ecx + 4], ecx
    mov dword ptr [ecx + 8], 0
soldier_voice_own:
    pop ebx
    jmp 0x10147820

;@routine voice_letter 0x1620
; The making of a voice's name (0x10180120) at 0x1018027D, in place of add eax, 0x6FC: esi the speaker, eax its player's army. eax
; becomes the address of the letter's code. ecx and edx are free there.
    push eax
    mov eax, esi
    call {speaker_army}
    pop ecx
    test eax, eax
    jne voice_letter_other
    mov eax, ecx
voice_letter_other:
    add eax, 0x6FC
    ret

;@routine voice_folder 0x1640
; The same function at 0x10180377, in place of add eax, 0x5E1: edi the speaker, eax its player's army. eax becomes the address of the
; folder's name. ecx and edx are free there.
    push eax
    mov eax, edi
    call {speaker_army}
    pop ecx
    test eax, eax
    jne voice_folder_other
    mov eax, ecx
voice_folder_other:
    add eax, 0x5E1
    ret

;@routine plain_code 0x1660
; edx the letters of a code: without the third when it is an army's (c, l, p, x). Every other register is kept.
    cmp edx, 0x780000
    jae plain_code_last
    cmp edx, 0x6C0000
    jb plain_code_british
    cmp edx, 0x6D0000
    jb plain_code_cut
    cmp edx, 0x700000
    jb plain_code_end
    cmp edx, 0x710000
    jb plain_code_cut
    ret
plain_code_british:
    cmp edx, 0x630000
    jb plain_code_end
    cmp edx, 0x640000
    jb plain_code_cut
    ret
plain_code_last:
    cmp edx, 0x790000
    jae plain_code_end
plain_code_cut:
    and edx, 0xFFFF
plain_code_end:
    ret

;@routine voice_number 0x16B0
; A code's number (0x1014B290) at 0x1014B29A, in place of add ecx, 0x5C340 (the first of the codes the engine knows): edx the code's
; letters. The letter of an army is no part of the name. eax (0) and ecx are kept.
    add ecx, 0x5C340
    jmp {plain_code}

;@routine squad_number 0x16C0
; The same search, written out in 0x10180740 at 0x10180AE2, in place of mov edx, [esi + 0xA88]: esi a squad blueprint's interface part.
    mov edx, dword ptr [esi + 0xA88]
    jmp {plain_code}
