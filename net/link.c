#include "link.h"

#include <mstcpip.h>
#include <string.h>
#include <ws2tcpip.h>

enum { CONNECT_MS = 5000, GREETING_MS = 30000, ALIVE_MS = 1000, SILENT_MS = 10000 };
/* GREETING_MS: RustDesk accepts at once and signs in to the friend's PC only then. */

static void prepare(SOCKET s) {
    u_long on = 1;
    int yes = 1, every = 1;
    DWORD got;
    ioctlsocket(s, FIONBIO, &on);
    setsockopt(s, IPPROTO_TCP, TCP_NODELAY, (char *)&yes, sizeof yes);
    /* RustDesk leaves the delay for small packets on: it holds its next small write until this end acknowledges the last.
       Acknowledging each segment at once keeps the game's datagrams from waiting for a delayed acknowledgement. */
    WSAIoctl(s, SIO_TCP_SET_ACK_FREQUENCY, &every, sizeof every, NULL, 0, &got, NULL, NULL);
}

SOCKET hf_socket(int family) {
    SOCKET s = socket(family, SOCK_STREAM, IPPROTO_TCP);
    if (s != INVALID_SOCKET) prepare(s);
    return s;
}

static void enter(HfLink *link, HfState state, uint64_t now) {
    link->state = state;
    link->since = link->heard = link->sent = now;
}

static HfEnd end(HfLink *link, HfEnd why) {
    hf_link_close(link);
    return why;
}

void hf_link_close(HfLink *link) {
    if (link->state != HF_DOWN) closesocket(link->socket);
    link->state = HF_DOWN;
    link->failed = HF_FINE;
    link->in_used = link->out_used = 0;
}

void hf_link_connect(HfLink *link, int port, uint64_t now) {
    struct sockaddr_in to = {0};
    to.sin_family = AF_INET;
    to.sin_port = htons((u_short)port);
    to.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
    link->socket = hf_socket(AF_INET);
    enter(link, HF_CONNECTING, now);
    if (connect(link->socket, (struct sockaddr *)&to, sizeof to) && WSAGetLastError() != WSAEWOULDBLOCK) link->failed = HF_NO_TUNNEL;
}

void hf_link_adopt(HfLink *link, SOCKET accepted, uint64_t now) {
    prepare(accepted);
    link->socket = accepted;
    enter(link, HF_CONNECTING, now); /* connected already: the next poll greets */
}

/* 1 when connected, -1 when refused, 0 when neither is known yet. */
static int connected(SOCKET s) {
    fd_set good, bad;
    struct timeval at_once = {0, 0};
    FD_ZERO(&good);
    FD_ZERO(&bad);
    FD_SET(s, &good);
    FD_SET(s, &bad);
    if (select(0, NULL, &good, &bad, &at_once) <= 0) return 0;
    return FD_ISSET(s, &bad) ? -1 : 1;
}

static void flush(HfLink *link, uint64_t now) {
    int done = 0;
    while (done < link->out_used) {
        int sent = send(link->socket, (char *)link->out + done, link->out_used - done, 0);
        if (sent <= 0) {
            if (sent == 0 || WSAGetLastError() != WSAEWOULDBLOCK) link->failed = HF_LOST;
            break;
        }
        done += sent;
        link->sent = now;
    }
    link->out_used -= done;
    memmove(link->out, link->out + done, link->out_used);
}

static bool queue(HfLink *link, const void *datagram, int length) {
    uint8_t *to = link->out + link->out_used;
    if (link->out_used + HF_LENGTH_BYTES + length > HF_OUT_BYTES) return false;
    to[0] = (uint8_t)length;
    to[1] = (uint8_t)(length >> 8);
    memcpy(to + HF_LENGTH_BYTES, datagram, length);
    link->out_used += HF_LENGTH_BYTES + length;
    return true;
}

bool hf_link_send(HfLink *link, const void *datagram, int length, uint64_t now) {
    if (link->state != HF_UP) return false;
    bool taken = queue(link, datagram, length);
    if (taken) link->carried++;
    else link->dropped++;
    flush(link, now);
    return taken;
}

static void consume(HfLink *link, int bytes) {
    link->in_used -= bytes;
    memmove(link->in, link->in + bytes, link->in_used);
}

/* The other side's greeting; HF_FINE also while it is not all there. */
static HfEnd greeting(HfLink *link, const HfGreeting *own, uint64_t now) {
    if (link->in_used < HF_GREETING_BYTES) return HF_FINE;
    if (!hf_greeting_read(link->in, &link->peer)) return HF_STRANGER;
    if (link->peer.protocol != own->protocol) return HF_OTHER_PROTOCOL;
    if (link->peer.number == own->number) return HF_OWN_GAME;
    consume(link, HF_GREETING_BYTES);
    enter(link, HF_UP, now);
    return HF_FINE;
}

static HfEnd frames(HfLink *link, HfDeliver deliver, void *context) {
    int at = 0;
    HfEnd result = HF_FINE;
    while (link->in_used - at >= HF_LENGTH_BYTES) {
        int length = link->in[at] | link->in[at + 1] << 8;
        if (length > HF_DATAGRAM_MAX) {
            result = HF_BAD_FRAME;
            break;
        }
        if (link->in_used - at < HF_LENGTH_BYTES + length) break;
        if (length) {
            if (!deliver(context, link->in + at + HF_LENGTH_BYTES, length)) break;
            link->received++;
        }
        at += HF_LENGTH_BYTES + length;
    }
    consume(link, at);
    return result;
}

/* What has come in, as far as there is room for it. */
static HfEnd receive(HfLink *link, uint64_t now) {
    while (link->in_used < HF_IN_BYTES) {
        int got = recv(link->socket, (char *)link->in + link->in_used, HF_IN_BYTES - link->in_used, 0);
        if (got == 0) return HF_CLOSED;
        if (got < 0) return WSAGetLastError() == WSAEWOULDBLOCK ? HF_FINE : HF_LOST;
        link->in_used += got;
        link->heard = now;
    }
    return HF_FINE;
}

HfEnd hf_link_poll(HfLink *link, const HfGreeting *own, uint64_t now, HfDeliver deliver, void *context) {
    if (link->state == HF_DOWN) return HF_FINE;
    if (link->failed != HF_FINE) return end(link, link->failed);
    if (link->state == HF_CONNECTING) {
        int is = connected(link->socket);
        if (is < 0 || (is == 0 && now - link->since > CONNECT_MS)) return end(link, HF_NO_TUNNEL);
        if (is == 0) return HF_FINE;
        hf_greeting_write(link->out, own);
        link->out_used = HF_GREETING_BYTES;
        enter(link, HF_GREETED, now);
    }
    HfEnd ended = receive(link, now);
    if (link->state == HF_GREETED) {
        HfEnd refused = greeting(link, own, now);
        if (refused != HF_FINE) return end(link, refused);
        if (link->state == HF_UP) {
            flush(link, now); /* our greeting, also when the owner of this link closes it now: it tells the other end who we are */
            return HF_FINE;
        }
        if (ended == HF_FINE && now - link->since > GREETING_MS) ended = HF_NO_ANSWER;
    } else {
        HfEnd wrong = frames(link, deliver, context); /* also what came just before the end */
        if (wrong != HF_FINE) return end(link, wrong);
        if (ended == HF_FINE && now - link->heard > SILENT_MS) ended = HF_SILENT;
        if (link->out_used == 0 && now - link->sent >= ALIVE_MS) queue(link, "", 0);
    }
    if (ended != HF_FINE) return end(link, ended);
    flush(link, now);
    return HF_FINE;
}
