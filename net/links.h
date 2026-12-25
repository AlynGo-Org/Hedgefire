/* Every link of this game: the tunnels it dials while it hosts, the ones that lead to it, the address each friend has in
   the game's eyes, and the datagrams that came in and wait for the game. Not safe for two threads at once. */
#ifndef HF_LINKS_H
#define HF_LINKS_H

#include <stdbool.h>
#include <stdint.h>

#include "wire.h"

enum { HF_GAME_PORT = 6112 }; /* the game's own, UDP; a friend's game waits for a tunnel on the same number, TCP */

void hf_links_start(const HfGreeting *own);

/* Accepts, dials, reads and writes. `now` is in milliseconds. */
void hf_links_poll(uint64_t now);

typedef enum {
    HF_NOT_OURS, /* an address of the network: only Windows can deliver it */
    HF_TAKEN,    /* a friend's link has it, or it is lost with a link that is down */
    HF_ALSO_OURS /* a broadcast: every link has it, and it goes out on the network too */
} HfWay;
HfWay hf_links_send(uint32_t ip, const void *datagram, int length, uint64_t now); /* ip in host byte order */

/* The oldest datagram that came over a link, cut to `room` as Windows cuts one; -1 when none waits. */
int hf_links_take(void *out, int room, uint32_t *ip);

#endif
