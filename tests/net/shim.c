/* Test only, never deployed: HedgefireLanShim.dll stands between a program and Windows, so that two games run on one PC
   without meeting each other or the player's own RustDesk tunnels. The program is the game's test copy
   (scripts/lan_match.py) or tests/net/standin.c. Hedgefire's link layer above it is the very file that ships; it has
   no switch for tests of its own.

   Settings, from the environment; without one the call goes to Windows as it is:
     HF_LAN_UDP=20001        the UDP port used wherever the program says 6112
     HF_LAN_PC=1             with it: the PC this program seems to run on, of two (or more) on one network. The first is
                             127.0.0.2, the second 127.0.0.3, and a broadcast reaches these two, if they use the same
                             UDP port. So nothing leaves this PC, and Windows' firewall has nothing to ask about. The
                             game itself has no way for two of its copies to meet on one address: the second one
                             cannot open the port for broadcasts and then sends none
     HF_LAN_LISTEN=20002     the TCP port used wherever the link layer says 6112
     HF_LAN_DIAL=20010       the first of the seven TCP ports used for 6121 to 6127
     HF_LAN_DOCS=C:\...      the documents folder the game sees (Platform.dll asks for it before anything is logged)
     HF_LAN_DATAGRAMS=path   a line for every broadcast: its length and its first bytes                              */
#include <winsock2.h>
#include <ws2tcpip.h>
#include <windows.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

enum { GAME_PORT = 6112, DIAL_FIRST = 6121, DIAL_LAST = 6127, HEAD_BYTES = 24 };
enum { PCS = 2, BEFORE_FIRST_PC = 127 << 24 | 1 };
enum { BY_NAME = 0, BIND = 2, RECVFROM = 17, SENDTO = 20 }; /* Winsock's numbers, by which the program asks for these */

typedef int(WSAAPI *BindFunction)(SOCKET, const struct sockaddr *, int);
typedef int(WSAAPI *SendToFunction)(SOCKET, const char *, int, int, const struct sockaddr *, int);
typedef int(WSAAPI *RecvFromFunction)(SOCKET, char *, int, int, struct sockaddr *, int *);
typedef HMODULE(WINAPI *LoadLibraryFunction)(LPCSTR);
typedef HRESULT(WINAPI *FolderFunction)(HWND, int, HANDLE, DWORD, LPWSTR);

static BindFunction real_bind;
static SendToFunction real_sendto;
static RecvFromFunction real_recvfrom;
static BindFunction real_connect;  /* connect takes what bind takes */
static LoadLibraryFunction real_load;
static FolderFunction real_folder;
static int udp_port, listen_port, dial_port, pc;
static WCHAR documents[MAX_PATH];
static FILE *datagrams;

/* The slot of an import from `dll` in a loaded module, which asks for it by number (`ordinal`) or by name; or NULL. */
static void **import_slot(HMODULE module, const char *dll, const char *name, WORD ordinal) {
    unsigned char *base = (unsigned char *)module;
    IMAGE_NT_HEADERS32 *headers = (IMAGE_NT_HEADERS32 *)(base + ((IMAGE_DOS_HEADER *)base)->e_lfanew);
    IMAGE_IMPORT_DESCRIPTOR *entry =
        (IMAGE_IMPORT_DESCRIPTOR *)(base + headers->OptionalHeader.DataDirectory[IMAGE_DIRECTORY_ENTRY_IMPORT].VirtualAddress);
    for (; entry->Name; entry++) {
        if (_stricmp((char *)base + entry->Name, dll)) continue;
        IMAGE_THUNK_DATA32 *asked = (IMAGE_THUNK_DATA32 *)(base + entry->OriginalFirstThunk);
        void **slot = (void **)(base + entry->FirstThunk);
        for (; asked->u1.AddressOfData; asked++, slot++)
            if (IMAGE_SNAP_BY_ORDINAL32(asked->u1.Ordinal) ? IMAGE_ORDINAL32(asked->u1.Ordinal) == ordinal
                                                           : !strcmp((char *)((IMAGE_IMPORT_BY_NAME *)(base + asked->u1.AddressOfData))->Name, name))
                return slot;
    }
    return NULL;
}

/* Point the slot at `with`; returns what it held, or NULL when the module does not import the name. */
static void *redirect(HMODULE module, const char *dll, const char *name, WORD ordinal, void *with) {
    void **slot = module ? import_slot(module, dll, name, ordinal) : NULL;
    DWORD before;
    if (!slot || !VirtualProtect(slot, sizeof *slot, PAGE_READWRITE, &before)) return NULL;
    void *held = *slot;
    *slot = with;
    VirtualProtect(slot, sizeof *slot, before, &before);
    return held;
}

/* The address with its port changed; the port stands at the same place in an IPv4 and an IPv6 address. */
static const struct sockaddr *moved(const struct sockaddr *name, int length, struct sockaddr_storage *copy, int port) {
    if (!port || length > (int)sizeof *copy) return name;
    memcpy(copy, name, length);
    ((struct sockaddr_in *)copy)->sin_port = htons((u_short)port);
    return (struct sockaddr *)copy;
}

static int port_of(const struct sockaddr *name) { return ntohs(((const struct sockaddr_in *)name)->sin_port); }
static void place_on(struct sockaddr_storage *name, int number) { ((struct sockaddr_in *)name)->sin_addr.s_addr = htonl(BEFORE_FIRST_PC + number); }

static int WSAAPI program_bind(SOCKET s, const struct sockaddr *name, int length) {
    struct sockaddr_storage copy;
    if (port_of(name) == GAME_PORT) name = moved(name, length, &copy, udp_port);
    if (pc && name == (struct sockaddr *)&copy) place_on(&copy, pc);
    return real_bind(s, name, length);
}

static int WSAAPI program_sendto(SOCKET s, const char *data, int size, int flags, const struct sockaddr *to, int length) {
    struct sockaddr_storage copy;
    BOOL broadcast = ((const struct sockaddr_in *)to)->sin_addr.s_addr == INADDR_BROADCAST;
    if (datagrams && broadcast) {
        fprintf(datagrams, "%d:", size);
        for (int i = 0; i < size && i < HEAD_BYTES; i++) fprintf(datagrams, " %02x", (unsigned char)data[i]);
        fputc('\n', datagrams);
        fflush(datagrams);
    }
    if (port_of(to) == GAME_PORT) to = moved(to, length, &copy, udp_port);
    if (!broadcast || !pc) return real_sendto(s, data, size, flags, to, length);
    for (int each = 1; each <= PCS; each++) {
        place_on(&copy, each);
        real_sendto(s, data, size, flags, to, length);
    }
    return size;
}

static int WSAAPI program_recvfrom(SOCKET s, char *data, int size, int flags, struct sockaddr *from, int *length) {
    int got = real_recvfrom(s, data, size, flags, from, length);
    if (got >= 0 && from && udp_port && port_of(from) == udp_port) ((struct sockaddr_in *)from)->sin_port = htons(GAME_PORT);
    return got;
}

static int layer_port(const struct sockaddr *name) {
    int port = port_of(name);
    if (port == GAME_PORT) return listen_port;
    return port >= DIAL_FIRST && port <= DIAL_LAST && dial_port ? dial_port + port - DIAL_FIRST : 0;
}

static int WSAAPI layer_bind(SOCKET s, const struct sockaddr *name, int length) {
    struct sockaddr_storage copy;
    return real_bind(s, moved(name, length, &copy, layer_port(name)), length);
}

static int WSAAPI layer_connect(SOCKET s, const struct sockaddr *name, int length) {
    struct sockaddr_storage copy;
    return real_connect(s, moved(name, length, &copy, layer_port(name)), length);
}

/* The program loads the link layer while it runs; its own calls to Windows go through here from then on. */
static HMODULE WINAPI program_load(LPCSTR name) {
    HMODULE module = real_load(name);
    if (module && name && strstr(name, "HedgefireNet.dll")) {
        void *held = redirect(module, "ws2_32.dll", "connect", BY_NAME, (void *)layer_connect);
        if (held && held != (void *)layer_connect) real_connect = (BindFunction)held;
        redirect(module, "ws2_32.dll", "bind", BY_NAME, (void *)layer_bind);
    }
    return module;
}

static HRESULT WINAPI program_folder(HWND window, int folder, HANDLE token, DWORD flags, LPWSTR path) {
    if ((folder & 0xFF) != 5 /* CSIDL_PERSONAL */) return real_folder(window, folder, token, flags, path);
    wcscpy(path, documents);
    return S_OK;
}

static int number(const char *name) {
    char text[16];
    return GetEnvironmentVariableA(name, text, sizeof text) ? atoi(text) : 0;
}

__declspec(dllexport) int HedgefireLanShim(void) { return 1; }

BOOL WINAPI DllMain(HINSTANCE instance, DWORD reason, LPVOID reserved) {
    char path[MAX_PATH];
    (void)reserved;
    if (reason != DLL_PROCESS_ATTACH) return TRUE;
    DisableThreadLibraryCalls(instance);
    HMODULE program = GetModuleHandleW(NULL);
    udp_port = number("HF_LAN_UDP");
    pc = udp_port ? number("HF_LAN_PC") : 0;
    listen_port = number("HF_LAN_LISTEN");
    dial_port = number("HF_LAN_DIAL");
    if (GetEnvironmentVariableA("HF_LAN_DATAGRAMS", path, sizeof path)) datagrams = fopen(path, "w");
    real_bind = (BindFunction)redirect(program, "ws2_32.dll", "bind", BIND, (void *)program_bind);
    real_sendto = (SendToFunction)redirect(program, "ws2_32.dll", "sendto", SENDTO, (void *)program_sendto);
    real_recvfrom = (RecvFromFunction)redirect(program, "ws2_32.dll", "recvfrom", RECVFROM, (void *)program_recvfrom);
    real_load = (LoadLibraryFunction)redirect(program, "kernel32.dll", "LoadLibraryA", BY_NAME, (void *)program_load);
    if (GetEnvironmentVariableW(L"HF_LAN_DOCS", documents, MAX_PATH))
        real_folder = (FolderFunction)redirect(GetModuleHandleA("Platform.dll"), "shell32.dll", "SHGetFolderPathW", BY_NAME, (void *)program_folder);
    return real_bind && real_sendto && real_recvfrom && real_load;
}
