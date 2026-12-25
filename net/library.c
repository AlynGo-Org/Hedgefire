/* HedgefireNet.dll: stands behind the two Winsock calls of the game's transport, sendto and recvfrom, so that its
   datagrams also travel over TCP links, which RustDesk's tunnels can carry (docs/rustdesk-play.md). The engine above
   changes nothing and knows nothing of it: a friend is an address like any other.

   RelicCOH.exe loads it as its transport starts (scripts/templates/net-loader.asm). If anything here does not fit, the
   library refuses to load and the game goes on as it was. Everything happens inside the game's own calls, which its
   network thread makes every 10 ms; there is no thread here, and no call that waits. */
#include <winsock2.h>
#include <windows.h>
#include <string.h>

#include "links.h"

/* The game's transport, WinTransport, in RelicCOH.exe 2.602 to 2.604. The executable's other user of these two calls,
   Relic's old online service, keeps Winsock's own. */
enum { TRANSPORT_FROM = 0xE0000, TRANSPORT_TO = 0xE4000 };

/* The executable asks Winsock for the two by these numbers, which have been theirs since Winsock 1.1, and not by name. */
enum { RECVFROM = 17, SENDTO = 20 };

typedef int(WSAAPI *SendTo)(SOCKET, const char *, int, int, const struct sockaddr *, int);
typedef int(WSAAPI *RecvFrom)(SOCKET, char *, int, int, struct sockaddr *, int *);

static SendTo next_sendto;     /* what stood in the game's import table before: Winsock, or another program's hook */
static RecvFrom next_recvfrom;
static uintptr_t image;
static CRITICAL_SECTION one_at_a_time;

static bool from_transport(void *caller) {
    uintptr_t at = (uintptr_t)caller - image;
    return at >= TRANSPORT_FROM && at < TRANSPORT_TO;
}

static uint64_t milliseconds(void) {
    static LARGE_INTEGER frequency;
    LARGE_INTEGER count;
    if (!frequency.QuadPart) QueryPerformanceFrequency(&frequency);
    QueryPerformanceCounter(&count);
    return (uint64_t)count.QuadPart / ((uint64_t)frequency.QuadPart / 1000);
}

static int WSAAPI link_sendto(SOCKET s, const char *data, int size, int flags, const struct sockaddr *to, int length) {
    HfWay way = HF_NOT_OURS;
    if (from_transport(__builtin_return_address(0)) && to && to->sa_family == AF_INET && size > 0 && size <= HF_DATAGRAM_MAX) {
        EnterCriticalSection(&one_at_a_time);
        way = hf_links_send(ntohl(((const struct sockaddr_in *)to)->sin_addr.s_addr), data, size, milliseconds());
        LeaveCriticalSection(&one_at_a_time);
    }
    if (way == HF_TAKEN) return size;
    int sent = next_sendto(s, data, size, flags, to, length);
    return sent < 0 && way == HF_ALSO_OURS ? size : sent; /* a PC without a network still reaches its friends */
}

static int WSAAPI link_recvfrom(SOCKET s, char *data, int room, int flags, struct sockaddr *from, int *length) {
    if (from_transport(__builtin_return_address(0)) && from && length && *length >= (int)sizeof(struct sockaddr_in)) {
        static uint64_t polled;
        uint32_t ip = 0;
        EnterCriticalSection(&one_at_a_time);
        int size = hf_links_take(data, room, &ip);
        uint64_t now = milliseconds();
        if (size < 0 && now != polled) {
            polled = now;
            hf_links_poll(now);
            size = hf_links_take(data, room, &ip);
        }
        LeaveCriticalSection(&one_at_a_time);
        if (size >= 0) {
            struct sockaddr_in friend = {0};
            friend.sin_family = AF_INET;
            friend.sin_port = htons(HF_GAME_PORT);
            friend.sin_addr.s_addr = htonl(ip);
            memcpy(from, &friend, sizeof friend);
            *length = sizeof friend;
            return size;
        }
    }
    return next_recvfrom(s, data, room, flags, from, length);
}

/* Where the executable keeps the address of the Winsock function with this number, or NULL when it asks for none. */
static void **import_slot(WORD number) {
    unsigned char *base = (unsigned char *)image;
    IMAGE_NT_HEADERS32 *headers = (IMAGE_NT_HEADERS32 *)(base + ((IMAGE_DOS_HEADER *)base)->e_lfanew);
    IMAGE_IMPORT_DESCRIPTOR *entry =
        (IMAGE_IMPORT_DESCRIPTOR *)(base + headers->OptionalHeader.DataDirectory[IMAGE_DIRECTORY_ENTRY_IMPORT].VirtualAddress);
    for (; entry->Name; entry++) {
        if (_stricmp((char *)base + entry->Name, "ws2_32.dll")) continue;
        IMAGE_THUNK_DATA32 *asked = (IMAGE_THUNK_DATA32 *)(base + entry->OriginalFirstThunk);
        void **slot = (void **)(base + entry->FirstThunk);
        for (; asked->u1.AddressOfData; asked++, slot++)
            if (asked->u1.Ordinal == (IMAGE_ORDINAL_FLAG32 | number)) return slot;
    }
    return NULL;
}

static void put(void **slot, void *function) {
    DWORD before;
    VirtualProtect(slot, sizeof *slot, PAGE_READWRITE, &before);
    *slot = function;
    VirtualProtect(slot, sizeof *slot, before, &before);
}

/* The minor version of the executable (604 of 2.604), from its version resource; 0 when it has none. */
static uint32_t game_version(void) {
    enum { FIXED_INFO = 40 }; /* after VS_VERSIONINFO's three words and its key, L"VS_VERSION_INFO", padded to four bytes */
    HRSRC found = FindResourceW(NULL, MAKEINTRESOURCEW(VS_VERSION_INFO), MAKEINTRESOURCEW(16) /* RT_VERSION */);
    if (!found || SizeofResource(NULL, found) < FIXED_INFO + sizeof(VS_FIXEDFILEINFO)) return 0;
    const VS_FIXEDFILEINFO *info = (const VS_FIXEDFILEINFO *)((const char *)LockResource(LoadResource(NULL, found)) + FIXED_INFO);
    return info->dwSignature == VS_FFI_SIGNATURE ? LOWORD(info->dwFileVersionMS) : 0;
}

/* Differs from every other start of a game that this one may meet; it need not be secret. */
static uint64_t random_number(void) {
    LARGE_INTEGER count;
    FILETIME time;
    QueryPerformanceCounter(&count);
    GetSystemTimeAsFileTime(&time);
    uint64_t x = (uint64_t)count.QuadPart ^ (uint64_t)time.dwHighDateTime << 32 ^ time.dwLowDateTime ^ (uint64_t)GetCurrentProcessId() << 40;
    x = (x ^ x >> 30) * 0xBF58476D1CE4E5B9ull; /* the mixing steps of splitmix64 */
    x = (x ^ x >> 27) * 0x94D049BB133111EBull;
    return (x ^ x >> 31) | 1;
}

BOOL WINAPI DllMain(HINSTANCE instance, DWORD reason, LPVOID reserved) {
    (void)reserved;
    if (reason != DLL_PROCESS_ATTACH) return TRUE;
    DisableThreadLibraryCalls(instance);
    image = (uintptr_t)GetModuleHandleW(NULL);
    void **sendto_slot = import_slot(SENDTO), **recvfrom_slot = import_slot(RECVFROM);
    if (!sendto_slot || !recvfrom_slot) return FALSE; /* not the executable this was made for */
    HfGreeting own = {HF_PROTOCOL, game_version(), random_number()};
    InitializeCriticalSection(&one_at_a_time);
    hf_links_start(&own);
    next_sendto = (SendTo)*sendto_slot;
    next_recvfrom = (RecvFrom)*recvfrom_slot;
    put(sendto_slot, (void *)link_sendto);
    put(recvfrom_slot, (void *)link_recvfrom);
    return TRUE;
}
