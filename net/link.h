/* One TCP connection to a tunnel's end on this PC, and the game's datagrams on their way through it. Every call returns
   at once; what a slow tunnel does not take waits here up to a limit, then is dropped, as a network drops it. */
#ifndef HF_LINK_H
#define HF_LINK_H

#include <winsock2.h>

#include "wire.h"

enum { HF_IN_BYTES = 32 * 1024, HF_OUT_BYTES = 48 * 1024 }; /* 48 KB: about five seconds of the game's traffic */

typedef enum { HF_DOWN, HF_CONNECTING, HF_GREETED, HF_UP } HfState; /* HF_GREETED: ours is sent, the other's awaited */

typedef enum {
    HF_FINE,
    HF_NO_TUNNEL,      /* nothing listens on that port */
    HF_CLOSED,         /* the other side, or RustDesk between, closed it */
    HF_LOST,           /* the connection broke */
    HF_STRANGER,       /* what came first was no greeting */
    HF_OTHER_PROTOCOL, /* another version of this layer; `peer` says which */
    HF_OWN_GAME,       /* the tunnel leads back to this very game */
    HF_BAD_FRAME,      /* a datagram longer than the game's own buffer */
    HF_NO_ANSWER,      /* no greeting in time */
    HF_SILENT,         /* nothing, not even a sign of life, for too long */
    HF_TWICE           /* links.c's own: a second tunnel to a game that is linked already */
} HfEnd;

typedef struct {
    SOCKET socket;
    HfState state;
    HfEnd failed;                /* a send found the connection broken; told at the next poll */
    HfGreeting peer;             /* known once greeted by the other side */
    uint64_t since, heard, sent; /* the state began; last bytes in; last bytes out */
    uint32_t received, carried, dropped;
    int in_used, out_used;
    uint8_t in[HF_IN_BYTES], out[HF_OUT_BYTES];
} HfLink;

/* Takes a datagram that came over a link; false when there is no room, and it is offered again at the next poll. */
typedef bool (*HfDeliver)(void *context, const uint8_t *datagram, int length);

void hf_link_connect(HfLink *link, int port, uint64_t now);
void hf_link_adopt(HfLink *link, SOCKET accepted, uint64_t now);
void hf_link_close(HfLink *link);

/* Reads, writes and watches the clock. HF_FINE while all is well; any other end means the link is down now. A link that
   comes up returns at once, so that its owner can give it an address before its first datagram is delivered. */
HfEnd hf_link_poll(HfLink *link, const HfGreeting *own, uint64_t now, HfDeliver deliver, void *context);

bool hf_link_send(HfLink *link, const void *datagram, int length, uint64_t now); /* false: down, or dropped */

/* A non-blocking socket as every link and listener here uses them. */
SOCKET hf_socket(int family);

#endif
