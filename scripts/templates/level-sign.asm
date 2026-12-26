; Hedgefire's engine module: a unit's level has a picture of its own in Stonewall (docs/stonewall.md, "The sign of a level").
;
; A squad can have a number beside its sign (a script's UI_SetSquadSpecialLevel, +0x3D4 of the squad's interface part, -1 for none): Assault's
; heroes and Panzerkrieg's tanks have one. The function that draws it, 0x10156F30, writes the number into a text and shows a group with it and
; a box, black with a yellow line. In Stonewall every unit has a level, to 99, and each level a picture: a shield with its number and its stars.
;
; Stonewall's script adds 100 to its level (config/engine-patch.json, level_sign.added), and so asks for the picture: a widget of
; Hedgefire's own decorators screens (scripts/lib/level-sign.js), one for squads and one for vehicles, takes it and is shown, and the function
; goes on as for a unit without a number. For every other number, and for none, the widget is hidden, since a unit's place on
; the screen goes to another unit later, and the function goes on as ever: Assault and Panzerkrieg, which run on this module and
; these screens too, look as they always did.
;
; UI::WidgetProxy, 0xD0 bytes: made, bound to a name under another widget (that widget, the name, false; ret 12), SetTexture (the picture,
; relative to art\ui, the art object's name, true; ret 12), SetVisible (ret 4), ended; all thiscall, all as the function itself calls them.

;@routine level_sign 0x1780 anchor=6:ebx
; 0x1015704B, where the function reads the level: edx the squad's interface part, edi the widget of the unit's whole decorator, [ebp + 0x18] the
; name of the number's group, "squad_..." or "vehicle_...". In eax the level, as the replaced instruction leaves it, or -1, which hides
; that group; ecx and edx are lost, which the function does not read again.
    push ebx
    call level_sign_pc
level_sign_pc:
    pop ebx
    push esi
    mov esi, dword ptr [edx + 0x3D4]
    sub esp, 0xD4
    mov ecx, esp
    call dword ptr [{widget}]
    push 0
    lea eax, [{level_squad}]
    mov ecx, dword ptr [ebp + 0x18]
    cmp byte ptr [ecx], 0x73
    je level_sign_bind
    lea eax, [{level_vehicle}]
level_sign_bind:
    push eax
    push edi
    lea ecx, [esp + 0xC]
    call dword ptr [{widget_bind}]
    mov eax, esi
    sub eax, {level_added}
    jle level_sign_none
    or esi, 0xFFFFFFFF
    cmp eax, 99
    jbe level_sign_digits
    mov eax, 99
level_sign_digits:
    xor edx, edx
    mov ecx, 10
    div ecx
    add al, 0x30
    mov byte ptr [{level_tens}], al
    add dl, 0x30
    mov byte ptr [{level_units}], dl
    push 1
    lea eax, [{level_art}]
    push eax
    lea eax, [{level_picture}]
    push eax
    lea ecx, [esp + 0xC]
    call dword ptr [{widget_texture}]
    push 1
    jmp level_sign_show
level_sign_none:
    push 0
level_sign_show:
    lea ecx, [esp + 4]
    call dword ptr [{widget_show}]
    mov ecx, esp
    call dword ptr [{widget_end}]
    add esp, 0xD4
    mov eax, esi
    pop esi
    pop ebx
    ret
