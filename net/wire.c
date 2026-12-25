#include "wire.h"

#include <string.h>

static const uint8_t MARK[6] = {'H', 'F', 'N', 'E', 'T', 0};

/* The game's datagram: this mark, a nonce of four bytes, then messages, each its length (two bytes) and as many bytes,
   the first of them its type (the names' table is at 0x4BB7A0 of RelicCOH.exe). A message too long for one datagram
   goes out in parts, each a `frag`: after the type its number (four bytes), the part's index, their count, the part's
   length (two bytes) and the part. So the first part begins with the type of the whole. */
static const uint8_t GAME_MARK[4] = {'T', 'h', 'Q', 'T'};
enum { GAME_HEADER = 8, GAME_SEEK = 1, GAME_SEEK_REPLY = 4, GAME_FRAG = 16, FRAG_INDEX = 5, FRAG_PART = 9 };

void hf_greeting_write(uint8_t out[HF_GREETING_BYTES], const HfGreeting *greeting) {
    memcpy(out, MARK, 6);
    memcpy(out + 6, &greeting->protocol, 2);
    memcpy(out + 8, &greeting->game, 4);
    memcpy(out + 12, &greeting->number, 8);
}

bool hf_greeting_read(const uint8_t in[HF_GREETING_BYTES], HfGreeting *greeting) {
    if (memcmp(in, MARK, 6)) return false;
    memcpy(&greeting->protocol, in + 6, 2);
    memcpy(&greeting->game, in + 8, 4);
    memcpy(&greeting->number, in + 12, 8);
    return true;
}

HfKind hf_kind(const uint8_t *datagram, int length) {
    if (length < GAME_HEADER || memcmp(datagram, GAME_MARK, 4)) return HF_OTHER;
    for (int at = GAME_HEADER; at + 2 < length;) {
        int size = datagram[at] | datagram[at + 1] << 8;
        if (size == 0 || at + 2 + size > length) return HF_OTHER;
        const uint8_t *message = datagram + at + 2;
        uint8_t type = message[0];
        if (type == GAME_FRAG && size > FRAG_PART && message[FRAG_INDEX] == 0) type = message[FRAG_PART];
        if (type == GAME_SEEK) return HF_SEEK;
        if (type == GAME_SEEK_REPLY) return HF_SEEK_REPLY;
        at += 2 + size;
    }
    return HF_OTHER;
}
