#include "links.h"

#include <stdio.h>
#include <string.h>
#include <ws2tcpip.h>

#include "link.h"
#include "log.h"

enum {
    TUNNELS = 7,              /* the local ports the launcher gives to friends */
    FIRST_TUNNEL_PORT = 6121,
    DIALLED = TUNNELS + 1,    /* and HF_GAME_PORT, when RustDesk holds it for a tunnel with the same local number */
    ACCEPTED = 8,
    SLOTS = DIALLED + ACCEPTED,
    WAITING = 1024            /* datagrams for the game; more stay in the links until it has read these */
};

/* RustDesk repeats a refusal on screen only after ten quiet seconds, so that a friend whose game is not running yet costs
   one message, not one every time. */
enum { RETRY_MS = 8000, REPORT_MS = 60000, PORT_MS = 5000 };
static const uint64_t AFTER_LOSS_MS[] = {1000, 3000, 5000};
enum {
    GRACE_MS = 180000, /* the engine waits as long for a lost player, at the address it knows */
    MUTE_MS = 3000     /* three signs of life have not come: the tunnel may be dead */
};

/* The addresses the game sees. They belong to nobody else: all of 127.0.0.0/8 is this PC, and Windows never sees them. */
enum { DIALLED_NET = 127 << 24 | 77 << 16 | 1 << 8, ACCEPTED_NET = 127 << 24 | 77 << 16 | 2 << 8, OUR_NET = 127 << 8 | 77 };

typedef struct {
    HfLink link;
    int port;         /* a dialled one's; 0 for an accepted one, and for the game's own port while this game waits there */
    uint32_t ip;      /* 0 while an accepted one is not greeted yet */
    uint64_t dial;    /* not before then */
    bool was_up;      /* since this game began to host: a lost link is wanted back sooner than a new one is awaited */
    unsigned losses;
    uint64_t met, lost; /* the number of the game last linked through this port, and when that link was lost */
    HfEnd told;       /* why the last attempt came to nothing; the same reason is logged once */
    unsigned times_up;
} Slot;

typedef struct { uint32_t ip; int length; uint8_t bytes[HF_DATAGRAM_MAX]; } Datagram;

static HfGreeting self;
static Slot slots[SLOTS];                 /* the dialled ones first */
static SOCKET listeners[2] = {INVALID_SOCKET, INVALID_SOCKET};
static struct { uint64_t number, seen; } callers[ACCEPTED]; /* whose 127.77.2.(index + 1) is, and when it was last in use */
static Datagram waiting[WAITING];
static int first, count;
static bool started, hosting;
static uint64_t reported, port_asked;

static const char *address(uint32_t ip) {
    static char text[16];
    snprintf(text, sizeof text, "%u.%u.%u.%u", ip >> 24, ip >> 16 & 255, ip >> 8 & 255, ip & 255);
    return text;
}

void hf_links_start(const HfGreeting *own) {
    self = *own;
    for (int i = 0; i < TUNNELS; i++) {
        slots[i].port = FIRST_TUNNEL_PORT + i;
        slots[i].ip = DIALLED_NET | (uint32_t)(i + 1);
    }
    slots[TUNNELS].ip = DIALLED_NET | DIALLED;
}

/* Port 6112 of one of this PC's two local addresses. RustDesk opens its own ports so that another program could share
   them; taken for this game alone, the port stays this game's when a tunnel is given the same number later. */
static SOCKET wait_on(int family) {
    struct sockaddr_in four = {0};
    struct sockaddr_in6 six = {0};
    BOOL alone = TRUE;
    SOCKET s = hf_socket(family);
    four.sin_family = AF_INET;
    four.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
    six.sin6_family = AF_INET6;
    six.sin6_addr = in6addr_loopback;
    four.sin_port = six.sin6_port = htons(HF_GAME_PORT);
    setsockopt(s, SOL_SOCKET, SO_EXCLUSIVEADDRUSE, (char *)&alone, sizeof alone);
    bool good = family == AF_INET ? !bind(s, (struct sockaddr *)&four, sizeof four) : !bind(s, (struct sockaddr *)&six, sizeof six);
    if (good && !listen(s, ACCEPTED)) return s;
    closesocket(s);
    return INVALID_SOCKET;
}

/* Asked again while the port is taken: by a tunnel with the same local number, which may close, or by nobody any more. */
static void open_listeners(uint64_t now) {
    bool first_time = !port_asked, waited = listeners[0] != INVALID_SOCKET;
    port_asked = now;
    if (!waited) listeners[0] = wait_on(AF_INET);
    /* RustDesk connects to `localhost`, for which Windows tries this address first and gives up only after two seconds. */
    if (listeners[1] == INVALID_SOCKET) listeners[1] = wait_on(AF_INET6);
    bool waits = listeners[0] != INVALID_SOCKET;
    slots[TUNNELS].port = waits ? 0 : HF_GAME_PORT;
    if (waits && !waited) hf_log("waiting for a tunnel on port %d", HF_GAME_PORT);
    else if (!waits && first_time) hf_log("port %d is taken: tried as a tunnel when this game hosts", HF_GAME_PORT);
}

/* An attempt that came to nothing. The same reason is said once, not every eight seconds, and a port without a tunnel
   never: seven of them are tried. */
static void refused(Slot *slot, HfEnd why) {
    char who[32] = "a caller turned away";
    if (why == HF_NO_TUNNEL || slot->told == why) return;
    if (slot->port) snprintf(who, sizeof who, "port %d", slot->port);
    if (why == HF_OTHER_PROTOCOL)
        hf_log("%s: the other game (2.%u) speaks link version %u, this one (2.%u) version %u; both need the same Hedgefire", who,
               (unsigned)slot->link.peer.game, slot->link.peer.protocol, (unsigned)self.game, self.protocol);
    else if (why == HF_STRANGER) hf_log("%s: no Hedgefire game at the other end", who);
    else if (why == HF_OWN_GAME) hf_log("%s: the tunnel leads back to this game", who);
    else if (slot->port) hf_log("%s: the tunnel is open, but no game answers at its other end yet", who);
}

static void lost(Slot *slot, HfEnd why) {
    const char *reason = why == HF_CLOSED ? "closed by the other side" : why == HF_BAD_FRAME ? "it sent a datagram longer than the game takes"
                       : why == HF_SILENT ? "silent for ten seconds" : "the connection broke";
    hf_log("down: %s, %s; %u sent, %u received, %u dropped", address(slot->ip), reason, (unsigned)slot->link.carried,
           (unsigned)slot->link.received, (unsigned)slot->link.dropped);
}

static void down(Slot *slot, HfState before, HfEnd why, uint64_t now) {
    if (before == HF_UP) lost(slot, why);
    else refused(slot, why);
    slot->told = before == HF_UP ? HF_FINE : why;
    if (before == HF_UP) slot->lost = now;
    if (slot >= slots + DIALLED) {
        if (before == HF_UP) callers[(slot->ip & 255) - 1].seen = now;
        slot->ip = 0;
    } else if (slot->was_up) {
        unsigned last = sizeof AFTER_LOSS_MS / sizeof *AFTER_LOSS_MS - 1;
        slot->dial = now + AFTER_LOSS_MS[slot->losses < last ? slot->losses : last];
        slot->losses++;
    }
}

static uint32_t caller_ip(int index) { return ACCEPTED_NET | (uint32_t)(index + 1); }

/* The other accepted slot that has this address now, or NULL. */
static Slot *holder(uint32_t ip, const Slot *besides) {
    for (Slot *slot = slots + DIALLED; slot < slots + SLOTS; slot++)
        if (slot != besides && slot->ip == ip) return slot;
    return NULL;
}

/* The same game on a new tunnel keeps the address this one knows it by, or gets none (0) while its old tunnel lives: then
   it has opened two, and the second would only take the first one's place. A new game gets the address that is free the
   longest: there are as many as slots, so that one is always free, a link in use never loses its own, and one that was
   lost a moment ago is the last to lose it. */
static uint32_t address_of_caller(Slot *slot, uint64_t now) {
    uint64_t number = slot->link.peer.number;
    int mine = -1;
    for (int i = 0; i < ACCEPTED; i++) {
        if (callers[i].number == number) {
            mine = i;
            break;
        }
        if (!holder(caller_ip(i), slot) && (mine < 0 || callers[i].seen < callers[mine].seen)) mine = i;
    }
    Slot *before = holder(caller_ip(mine), slot);
    if (before) { /* the same game */
        if (now - before->link.heard < MUTE_MS) return 0;
        hf_link_close(&before->link); /* its old tunnel died without a word */
        before->ip = 0;
    }
    callers[mine].number = number;
    callers[mine].seen = now;
    return caller_ip(mine);
}

/* The other port to which the game behind this one belongs, or NULL. Two tunnels may lead to one friend, when a row was typed
   in another friend's window. The game stays with the port that had it first, for the engine knows the player by its
   address; the other gets it when that tunnel was closed, or when the engine has given the player up. */
static const Slot *first_way(const Slot *slot, uint64_t now) {
    for (const Slot *other = slots; other < slots + DIALLED; other++) {
        bool may_return = other->told != HF_NO_TUNNEL && now - other->lost < GRACE_MS;
        if (other != slot && other->met == slot->link.peer.number && (other->link.state == HF_UP || may_return)) return other;
    }
    return NULL;
}

static void up(Slot *slot, uint64_t now) {
    if (slot >= slots + DIALLED) {
        slot->ip = address_of_caller(slot, now);
        if (!slot->ip) {
            hf_link_close(&slot->link);
            return;
        }
    } else {
        const Slot *first = first_way(slot, now);
        if (first) {
            hf_link_close(&slot->link);
            if (slot->told != HF_TWICE) hf_log("port %d leads to the same game as port %d; one tunnel to a friend is enough", slot->port, first->port);
            slot->told = HF_TWICE;
            return;
        }
        slot->met = slot->link.peer.number;
    }
    slot->was_up = true;
    slot->losses = 0;
    slot->told = HF_FINE;
    slot->times_up++;
    slot->link.carried = slot->link.received = slot->link.dropped = 0;
    if (slot->port) hf_log("up: %s, behind the tunnel on port %d, runs 2.%u", address(slot->ip), slot->port, (unsigned)slot->link.peer.game);
    else hf_log("up: %s, who opened the tunnel, runs 2.%u", address(slot->ip), (unsigned)slot->link.peer.game);
}

static void accept_callers(uint64_t now) {
    for (int i = 0; i < 2; i++) {
        SOCKET caller;
        while (listeners[i] != INVALID_SOCKET && (caller = accept(listeners[i], NULL, NULL)) != INVALID_SOCKET) {
            Slot *slot = slots + DIALLED;
            while (slot < slots + SLOTS && slot->link.state != HF_DOWN) slot++;
            if (slot == slots + SLOTS) {
                closesocket(caller); /* seven friends and one to spare are linked already */
                continue;
            }
            slot->ip = 0;
            slot->told = HF_FINE;
            hf_link_adopt(&slot->link, caller, now);
        }
    }
}

static bool deliver(void *context, const uint8_t *datagram, int length) {
    if (count == WAITING) return false;
    Datagram *to = &waiting[(first + count++) % WAITING];
    to->ip = ((Slot *)context)->ip;
    to->length = length;
    memcpy(to->bytes, datagram, length);
    return true;
}

static void report(uint64_t now) {
    if (now - reported < REPORT_MS) return;
    reported = now;
    for (Slot *slot = slots; slot < slots + SLOTS; slot++)
        if (slot->link.state == HF_UP)
            hf_log("%s: %u sent, %u received, %u dropped, %d bytes waiting, up %u times", address(slot->ip), (unsigned)slot->link.carried,
                   (unsigned)slot->link.received, (unsigned)slot->link.dropped, slot->link.out_used, slot->times_up);
}

void hf_links_poll(uint64_t now) {
    if (!started) {
        started = true;
        reported = now;
        WSADATA data;
        WSAStartup(MAKEWORD(2, 2), &data); /* the sockets here outlive the game's own use of Winsock */
        open_listeners(now);
    } else if ((listeners[0] == INVALID_SOCKET || listeners[1] == INVALID_SOCKET) && now - port_asked >= PORT_MS) open_listeners(now);
    accept_callers(now);
    for (Slot *slot = slots; slot < slots + SLOTS; slot++) {
        if (hosting && slot->port && slot->link.state == HF_DOWN && now >= slot->dial) {
            slot->dial = now + RETRY_MS;
            hf_link_connect(&slot->link, slot->port, now);
        }
        HfState before = slot->link.state;
        HfEnd ended = hf_link_poll(&slot->link, &self, now, deliver, slot);
        if (ended != HF_FINE) down(slot, before, ended, now);
        else if (before != HF_UP && slot->link.state == HF_UP) up(slot, now);
    }
    report(now);
}

static void host(bool on, uint64_t now) {
    if (hosting == on) return;
    hosting = on;
    if (!on) return;
    hf_log("this game hosts: trying the tunnels on ports %d to %d", FIRST_TUNNEL_PORT, FIRST_TUNNEL_PORT + TUNNELS - 1);
    for (Slot *slot = slots; slot < slots + DIALLED; slot++) {
        slot->dial = now;
        slot->was_up = slot->link.state == HF_UP;
        slot->losses = 0;
        slot->told = HF_FINE;
    }
}

HfWay hf_links_send(uint32_t ip, const void *datagram, int length, uint64_t now) {
    bool all = ip == INADDR_BROADCAST, taken = false;
    if (!all && ip >> 16 != OUR_NET) return HF_NOT_OURS;
    if (all) {
        HfKind kind = hf_kind(datagram, length);
        if (kind != HF_OTHER) host(kind == HF_SEEK_REPLY, now);
    }
    for (Slot *slot = slots; slot < slots + SLOTS; slot++)
        if (slot->link.state == HF_UP && (all || slot->ip == ip)) taken |= hf_link_send(&slot->link, datagram, length, now);
    return !all ? HF_TAKEN : taken ? HF_ALSO_OURS : HF_NOT_OURS;
}

int hf_links_take(void *out, int room, uint32_t *ip) {
    if (!count) return -1;
    Datagram *oldest = &waiting[first];
    int length = oldest->length < room ? oldest->length : room;
    memcpy(out, oldest->bytes, length);
    *ip = oldest->ip;
    first = (first + 1) % WAITING;
    count--;
    return length;
}
