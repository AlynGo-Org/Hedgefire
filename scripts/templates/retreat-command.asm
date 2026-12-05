; Hedgefire's engine module: a retreating squad takes a new retreat order (docs/smart-retreat.md).
;
; The stock squad state SquadStateRetreat swallows every command while a squad retreats: its command
; filter, vtable slot +0x10 (vtable 0x104ADD74, the function at 0x102B19D0: mov al, 1; ret 8),
; returns true for any command, so neither Cmd_Retreat to a point, Cmd_Stop nor Cmd_Move changes a
; retreat once it has begun (probe_retreat_states, runs 20261205T214534Z and 214745Z). With the slot
; returning false a squad already retreating took a retreat to a point and kept the retreat state,
; but took a move and a stop order too (run 20261205T215253Z). This filter lets a new retreat order
; through (SCMD_Retreat, 63) and swallows every other command as the stock state does, so a player
; still cannot stop or turn a retreating squad, and the smart retreat rule can send it to the nearest
; reinforcement point.
;
; Assembled by scripts/build-engine-dll.py into the module's .hfcave section; config/engine-patch.json
; points the vtable slot at it (pointer_sites). Calling convention as the stock filter: thiscall,
; ecx = the state, [esp + 4] = the command (its id the first field, as the move state's own filter
; reads it at 0x102B9018), [esp + 8] a second argument; returns al; ret 8.

;@routine retreat_command 0x2A0
    mov eax, dword ptr [esp + 4]        ; the command
    cmp dword ptr [eax], 63             ; SCMD_Retreat?
    je retreat_order
    mov al, 1                           ; any other command: swallowed, as the stock filter does
    ret 8
retreat_order:
    xor eax, eax                        ; a retreat order: not swallowed, the squad takes it
    ret 8
