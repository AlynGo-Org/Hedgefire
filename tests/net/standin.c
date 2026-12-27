/* Test only: a small program that uses its socket as the game's transport does, to test Hedgefire's link layer without
   the game (tests/scripts/test_net_dll.py). One non-blocking UDP socket on port 6112, broadcasts to find others, answers to
   whatever address a datagram came from, a poll every 10 ms. It loads Hedgefire\HedgefireNet.dll as the game's
   executable does, and makes its calls from the addresses the game's transport makes them from (0xE0000 to 0xE4000 of
   the image), which is how the link layer knows them.

   Lines it reads:                                     Lines it prints:
     seek             broadcast as the menus do          library 0|1       whether the link layer loaded
     reply            broadcast as a hosting game does   from IP:PORT KIND  the first datagram of a kind from an address
     parts            the same, too long for a datagram
     flow IP SECONDS  40 numbered datagrams a second     flow sent= answered= twice= median= worst= loop=
     flood IP COUNT   as many large ones at once         flood took=MS
     outside IP       one datagram from other code       outside RESULT
     quit                                                log TEXT          what the link layer logs (tests/net/debug.c) */
#include <winsock2.h>
#include <windows.h>
#include <mmsystem.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

enum { GAME_PORT = 6112, BUFFER = 1444, HEADER = 11, SEEK = 1, SEEK_REPLY = 4, DATA = 9, FRAG = 16 };
enum { FLOW_GAP_MS = 25, FLOW_SMALL = 60, FLOW_LARGE = 1439, FLOW_LARGE_EVERY = 40, FLOW_WAIT_MS = 4000, FLOW_MOST = 8000 };

typedef int(WSAAPI *SendToFunction)(SOCKET, const char *, int, int, const struct sockaddr *, int);
typedef int(WSAAPI *RecvFromFunction)(SOCKET, char *, int, int, struct sockaddr *, int *);
extern void *sendto_slot __asm__("__imp__sendto@24");
extern void *recvfrom_slot __asm__("__imp__recvfrom@24");

/* Room in the image for two calls whose return addresses lie where the game's transport is. */
static unsigned char image_area[0x100000];
static SendToFunction transport_sendto;
static RecvFromFunction transport_recvfrom;

/* A function at `rva` of the image that passes its six arguments on through an import slot. */
static void *transport_call(uint32_t rva, void **slot) {
    unsigned char *code = (unsigned char *)GetModuleHandleW(NULL) + rva, *at = code;
    DWORD before;
    if (code < image_area || code + 64 > image_area + sizeof image_area || !VirtualProtect(code, 64, PAGE_EXECUTE_READWRITE, &before)) {
        printf("error no room at %#x of the image\n", (unsigned)rva);
        exit(2);
    }
    for (int i = 0; i < 6; i++, at += 4) memcpy(at, "\xFF\x74\x24\x18", 4); /* push dword ptr [esp + 18h] */
    memcpy(at, "\xFF\x15", 2);                                              /* call dword ptr [slot] */
    memcpy(at + 2, &slot, 4);
    memcpy(at + 6, "\xC2\x18\x00", 3);                                      /* ret 18h */
    return code;
}

typedef struct { char mark; uint32_t number, sent; } Numbered; /* after the header: 'Q' a question, 'A' its answer */

static SOCKET game;
static struct { uint32_t ip; uint16_t port; int kind; } seen[256];
static int seen_count;
static struct { int on; struct sockaddr_in to; uint32_t next, end, sent, answered, twice, worst, loop, delay[FLOW_MOST]; unsigned char got[FLOW_MOST]; } flow;

/* A datagram as the game makes them: its mark, a nonce, then one message with its length and its type. */
static int message(char *out, int kind, int size) {
    uint16_t length = (uint16_t)(size - 10);
    memset(out, 0, size);
    memcpy(out, "ThQT\x08", 5);
    memcpy(out + 8, &length, 2);
    out[10] = (char)kind;
    return size;
}

static struct sockaddr_in address(uint32_t ip) {
    struct sockaddr_in a = {0};
    a.sin_family = AF_INET;
    a.sin_port = htons(GAME_PORT);
    a.sin_addr.s_addr = ip;
    return a;
}

static void broadcast(int kind, int size) {
    char out[BUFFER];
    struct sockaddr_in all = address(INADDR_BROADCAST);
    transport_sendto(game, out, message(out, kind, size), 0, (struct sockaddr *)&all, sizeof all);
}

/* A long message goes out in parts: its number (u32), the part's index, their count, the part's length (u16), its bytes.
   These are as long as the game's own (2026-12-25). The second one's first byte would mean `seek` if it were a type. */
static void broadcast_parts(void) {
    enum { PART = 757, BEFORE = 9 };
    const uint16_t length = PART;
    struct sockaddr_in all = address(INADDR_BROADCAST);
    for (char index = 0; index < 2; index++) {
        char out[BUFFER];
        int size = message(out, FRAG, 10 + BEFORE + PART);
        out[11] = 1;
        out[15] = index;
        out[16] = 2;
        memcpy(out + 17, &length, 2);
        out[10 + BEFORE] = index ? SEEK : SEEK_REPLY;
        transport_sendto(game, out, size, 0, (struct sockaddr *)&all, sizeof all);
    }
}

static void note(const struct sockaddr_in *from, int kind) {
    for (int i = 0; i < seen_count; i++)
        if (seen[i].ip == from->sin_addr.s_addr && seen[i].port == from->sin_port && seen[i].kind == kind) return;
    if (seen_count == 256) return;
    seen[seen_count].ip = from->sin_addr.s_addr;
    seen[seen_count].port = from->sin_port;
    seen[seen_count++].kind = kind;
    printf("from %s:%d %s\n", inet_ntoa(from->sin_addr), ntohs(from->sin_port),
           kind == SEEK ? "seek" : kind == SEEK_REPLY ? "seek_reply" : kind == DATA ? "data" : "unknown");
}

static void received(char *data, int size, const struct sockaddr_in *from, uint32_t now) {
    Numbered body;
    int kind = size > 10 ? data[10] : -1;
    if (size < 4 || memcmp(data, "ThQT", 4)) kind = -1;
    note(from, kind);
    if (kind != DATA || size < HEADER + (int)sizeof body) return;
    memcpy(&body, data + HEADER, sizeof body);
    if (body.mark == 'Q') {
        data[HEADER] = 'A';
        transport_sendto(game, data, size, 0, (const struct sockaddr *)from, sizeof *from);
    } else if (body.mark == 'A' && body.number < FLOW_MOST) {
        if (flow.got[body.number]++) { flow.twice++; return; }
        flow.delay[flow.answered++] = now - body.sent;
        if (now - body.sent > flow.worst) flow.worst = now - body.sent;
    }
}

static int by_size(const void *a, const void *b) { return (int)(*(const uint32_t *)a - *(const uint32_t *)b); }

static void flow_step(uint32_t now) {
    if (!flow.on) return;
    for (; flow.next <= now && flow.next < flow.end && flow.sent < FLOW_MOST; flow.next += FLOW_GAP_MS) {
        char out[BUFFER];
        Numbered body = {'Q', flow.sent, now};
        int size = message(out, DATA, flow.sent % FLOW_LARGE_EVERY ? FLOW_SMALL : FLOW_LARGE);
        memcpy(out + HEADER, &body, sizeof body);
        flow.sent++;
        transport_sendto(game, out, size, 0, (struct sockaddr *)&flow.to, sizeof flow.to);
    }
    if (now >= flow.end && (flow.answered == flow.sent || now >= flow.end + FLOW_WAIT_MS)) {
        qsort(flow.delay, flow.answered, sizeof flow.delay[0], by_size);
        printf("flow sent=%u answered=%u twice=%u median=%u worst=%u loop=%u\n", (unsigned)flow.sent, (unsigned)flow.answered,
               (unsigned)flow.twice, flow.answered ? (unsigned)flow.delay[flow.answered / 2] : 0, (unsigned)flow.worst, (unsigned)flow.loop);
        flow.on = 0;
    }
}

static int command(char *line, uint32_t now) {
    char ip[64];
    double seconds = 0;
    if (!strcmp(line, "quit")) return 0;
    if (!strcmp(line, "seek")) broadcast(SEEK, 19);
    else if (!strcmp(line, "reply")) broadcast(SEEK_REPLY, 900);
    else if (!strcmp(line, "parts")) broadcast_parts();
    else if (sscanf(line, "flow %63s %lf", ip, &seconds) == 2) {
        memset(&flow, 0, sizeof flow);
        flow.on = 1;
        flow.to = address(inet_addr(ip));
        flow.next = now;
        flow.end = now + (uint32_t)(seconds * 1000);
    } else if (sscanf(line, "flood %63s %lf", ip, &seconds) == 2) {
        char out[BUFFER];
        struct sockaddr_in to = address(inet_addr(ip));
        uint32_t began = timeGetTime();
        for (int i = 0; i < (int)seconds; i++) transport_sendto(game, out, message(out, DATA, FLOW_LARGE), 0, (struct sockaddr *)&to, sizeof to);
        printf("flood took=%u\n", (unsigned)(timeGetTime() - began));
    } else if (sscanf(line, "outside %63s", ip) == 1) {
        char out[BUFFER];
        struct sockaddr_in to = address(inet_addr(ip));
        int size = message(out, SEEK, 19);
        printf("outside %d\n", sendto(game, out, size, 0, (struct sockaddr *)&to, sizeof to));
    } else printf("error unknown line %s\n", line);
    return 1;
}

/* The lines waiting on the input, one after another; 0 when it was closed or `quit` came. */
static int commands(uint32_t now) {
    static char text[512];
    static int length;
    HANDLE input = GetStdHandle(STD_INPUT_HANDLE);
    DWORD waiting = 0, got = 0;
    if (!PeekNamedPipe(input, NULL, 0, NULL, &waiting, NULL)) return 0;
    if (waiting && ReadFile(input, text + length, sizeof text - 1 - length, &got, NULL)) length += (int)got;
    text[length] = 0;
    for (char *end; (end = strchr(text, '\n'));) {
        *end = 0;
        if (end > text && end[-1] == '\r') end[-1] = 0;
        if (!command(text, now)) return 0;
        length -= (int)(end + 1 - text);
        memmove(text, end + 1, length + 1);
    }
    return 1;
}

int main(void) {
    WSADATA started;
    u_long on = 1;
    int yes = 1;
    setvbuf(stdout, NULL, _IONBF, 0);
    timeBeginPeriod(1);
    if (!LoadLibraryA("HedgefireLanShim.dll") || !LoadLibraryA("Debug.dll")) {
        printf("error no shim or no Debug.dll %lu\n", GetLastError());
        return 2;
    }
    transport_sendto = (SendToFunction)transport_call(0xE1000, &sendto_slot);
    transport_recvfrom = (RecvFromFunction)transport_call(0xE1100, &recvfrom_slot);
    printf("library %d\n", LoadLibraryA("Hedgefire\\HedgefireNet.dll") != NULL);
    WSAStartup(0x202, &started);
    game = socket(AF_INET, SOCK_DGRAM, IPPROTO_UDP);
    struct sockaddr_in here = address(INADDR_ANY);
    if (bind(game, (struct sockaddr *)&here, sizeof here)) {
        printf("error bind %d\n", WSAGetLastError());
        return 2;
    }
    ioctlsocket(game, FIONBIO, &on);
    setsockopt(game, SOL_SOCKET, SO_BROADCAST, (char *)&yes, sizeof yes);
    printf("ready\n");
    for (;;) {
        uint32_t began = timeGetTime();
        if (!commands(began)) return 0;
        for (;;) {
            char data[BUFFER];
            struct sockaddr_in from;
            int length = sizeof from, size = transport_recvfrom(game, data, sizeof data, 0, (struct sockaddr *)&from, &length);
            if (size < 0) break;
            received(data, size, &from, timeGetTime());
        }
        flow_step(timeGetTime());
        uint32_t took = timeGetTime() - began;
        if (flow.on && took > flow.loop) flow.loop = took;
        Sleep(10);
    }
}
