; Hedgefire's engine module: every machine knows how strong a computer player is (docs/stonewall.md, "Computer teammates").
;
; A computer lives on one machine alone, and a script's AI_GetDifficulty (0x10329E20) asks that computer: on every other machine of a
; network game there is none, and the question ended with an error. The level itself is known to all: the game's setup writes it into the
; player at +0x1E0 (0x10242370, -1 for a person), and the computer reads it there as it is made (0x1034C90C, 2 where none was set).
; The mode's scripts run on every machine and go by the level, so that all of them have to hear the same.

;@routine computer_level 0x1740
; 0x10329E4D, where no computer of this machine leads the player in esi: his level from the setup; the usual one (2) for a person whose
; computer another machine has taken over (his AI type at +0x858 is set on all of them); the stock error for a person.
    mov eax, dword ptr [esi + 0x1E0]
    test eax, eax
    jge computer_level_known
    cmp dword ptr [esi + 0x858], 0
    je computer_level_stock
    mov eax, 2
computer_level_known:
    pop esi
    ret 4
computer_level_stock:
    mov edx, dword ptr [esi]
    mov eax, dword ptr [edx + 8]
    mov ecx, esi
    jmp 0x10329E54
