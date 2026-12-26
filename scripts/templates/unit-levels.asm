; Hedgefire's engine module: an upgrade of a squad may stand in a panel of its own (docs/stonewall.md, "The levels").
;
; The in-game bar knows five panels: the command card, the column of upgrades, that of weapon packages, the veterans' and the heroes' (a
; list of Data\game\taskbar.lua names its own, 1 to 5). An upgrade's file can name only the first three (ui_group, read by 0x101C63F0:
; 0, 1, 2). Every other name is 3, "invalid", and such an upgrade fits every list: each shows it in the cell of its number. So the four
; paths of a unit's levels appeared in their own four buttons, over a weapon package and in the command card.
;
; Here "hero_panel" is a name an upgrade may have too, 4 in the file's place; the three functions that tell a list an upgrade's
; panel (0x101CF390, 0x101CF940, 0x101D5DD0) give 5 for it, the heroes' panel, and as before 0 for a name nobody knows (config/engine-patch.json,
; byte_sites). No stock file has this name.

;@routine upgrade_panel 0x16E0
; 0x101C63F0 as 0x101C68A0 calls it: eax a panel's name; its number in eax. "hero_panel" is 4, the rest is asked of the stock function.
    cmp dword ptr [eax], 0x6F726568
    jne upgrade_panel_stock
    cmp dword ptr [eax + 4], 0x6E61705F
    jne upgrade_panel_stock
    cmp dword ptr [eax + 7], 0x006C656E
    jne upgrade_panel_stock
    mov eax, 4
    ret
upgrade_panel_stock:
    jmp 0x101C63F0
