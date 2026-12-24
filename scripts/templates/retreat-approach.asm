; Hedgefire's engine module: a retreat to a point of the smart retreat ends near it (docs/smart-retreat.md, "Where a retreat ends").
;
; The retreat state (SquadStateRetreat) begins at 0x102B22F0: for an order that names no place it asks the choice (0x10377E90, called at
; 0x102B23E2) for the target, then starts a move to it (0x102B26EA to 0x102B2755). That move ends 13 to 18 m from the target's edge, or 3 to
; 8 m with the state's flag at +0xAC, which the stock sets for an order that names a place. The stock target is a headquarters, whose
; reinforce radius (25 m) covers that; a Barracks' (20 m) does not. With the point's position as the target instead (patch versions 5 to 8) the retreat
; ended nearer, but squads of one or two men stopped half way at a gap in a fence, for the position lies inside the building
; (probe_retreat_size, 2026-12-24).
;
; Assembled by scripts/build-engine-dll.py into the module's .hfcave section; the site: config/engine-patch.json.

;@routine retreat_enter 0xD00 anchor=10:ecx
; In place of the call at 0x102B23E2: its two arguments, the squad and the target, are on the stack (stdcall, the choice takes them off), edi is the
; state. The choice notes in retreat_chosen whether a point of the table became the target (retreat_target); for such a point the flag is
; set, and the state goes on at 0x102B23E7, which reads nothing but esi, edi and the frame.
    call 0x10377E90
    call retreat_enter_pc
retreat_enter_pc:
    pop ecx
    cmp dword ptr [ecx {retreat_chosen_d}], 0
    je retreat_enter_done
    mov byte ptr [edi + 0xAC], 1
retreat_enter_done:
    jmp 0x102B23E7
