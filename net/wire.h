/* What travels on a link: a greeting, then the game's datagrams, each with its length in front. And what a datagram of
   the game is, as far as the link layer has to know. No sockets here. */
#ifndef HF_WIRE_H
#define HF_WIRE_H

#include <stdbool.h>
#include <stdint.h>

enum {
    HF_PROTOCOL = 1,        /* raised when the greeting or the frames change; both ends need the same */
    HF_GREETING_BYTES = 20, /* HFNET and a zero byte, protocol u16, game u32, number u64; little-endian, as all of it */
    HF_LENGTH_BYTES = 2,    /* in front of every datagram; a length of zero only shows that the link is alive */
    HF_DATAGRAM_MAX = 1444  /* the game's own receive buffer */
};

typedef struct {
    uint16_t protocol;
    uint32_t game;   /* the minor version of the executable, 604 of 2.604 */
    uint64_t number; /* random at every start of a game, never 0: tells a friend's new tunnel from another friend */
} HfGreeting;

void hf_greeting_write(uint8_t out[HF_GREETING_BYTES], const HfGreeting *greeting);
bool hf_greeting_read(const uint8_t in[HF_GREETING_BYTES], HfGreeting *greeting); /* false: no Hedgefire game speaks here */

typedef enum { HF_OTHER, HF_SEEK, HF_SEEK_REPLY } HfKind;

/* A game in the menus broadcasts `seek`, one that hosts `seek_reply`. A `ping` is as long as a `seek`, so the type is
   read, never the size. */
HfKind hf_kind(const uint8_t *datagram, int length);

#endif
