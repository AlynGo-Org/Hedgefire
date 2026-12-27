; Hedgefire's engine module: what tells one release from another when two players meet (docs/release.md, "Who may join whom").
;
; A host lets in only a guest whose engine module has the fingerprint of his own. The module works it out itself (0x10357430): a checksum over every
; attribute of the game and, in the stock file only with -archiveOnly on the command line, over the scripts under Data\scar and Data\scenarios. Here the
; scripts are always part of it (config/engine-patch.json: byte_sites, 0x10353DA8), of the scenarios those of the mod's own maps alone (pointer_sites,
; 0x10353EC0), so that two friends may have different maps of their own. This routine adds the module itself: a stamp of its own build, four bytes of
; the finished file's SHA-256 (scripts/build-engine-dll.py), for the checksum does not look at it.

;@routine module_fingerprint 0x1860
; 0x1035746E, where the checksum comes back in eax: it goes into esi, as the replaced instructions have it, with the stamp folded in, and ecx is the
; checksum's block again, one place further here.
    mov esi, eax
    xor esi, {module_stamp}
    lea ecx, [esp + 8]
    ret
