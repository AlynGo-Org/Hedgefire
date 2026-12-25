; Hedgefire's executable: the loader of the link layer (docs/rustdesk-play.md, "Loading it"; site and path in
; config/executable-patch.json, "net").

;@routine load_net 0x1A0 anchor=5:eax
; WinTransport's start (0x4E13F0) at 0x4E1538, between the two arguments of WSAStartup: the place for its answer
; is pushed, the version not yet. LoadLibraryA keeps ebx, esi, edi, ebp and the stack; eax, ecx and edx are free
; here, for the call that follows loses them too. A library that is loaded already is only counted again; one that
; is missing, blocked or unwilling gives 0, which nothing asks about: the game plays on as without it.
    call load_net_pc
load_net_pc:
    pop eax
    lea ecx, [{net_library}]
    push ecx
    call dword ptr [{load_library}]
    push 0x202
    jmp 0x4E153D
