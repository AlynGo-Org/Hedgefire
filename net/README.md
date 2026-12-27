# The link layer

`HedgefireNet.dll`: the game's network datagrams over TCP links, so that a RustDesk tunnel is enough to play. What it
does and why: [`docs/rustdesk-play.md`](../docs/rustdesk-play.md).

| File | What it holds |
| --- | --- |
| `wire.c` | The greeting's bytes, the limit of a frame, and how a datagram of the game tells its kind |
| `link.c` | One TCP connection: connect or adopt, greet, queue, read frames, signs of life, silence |
| `links.c` | All of them: who is dialled and when, who may call, the addresses the game sees, what waits for the game |
| `log.c` | A line in the game's own log |
| `library.c` | The way in: the two functions the game calls instead of Winsock's, and the check that this is the game |

Each file knows only the ones above it, but for `log.c`, which knows none.

From `Hedgefire/Source`:

```powershell
python .\scripts\build-net-dll.py --write            # build it into the mod source
cd scripts; python -m unittest test-net-dll          # every rule, through real sockets, without the game (about 25 s)
```

The compiler is Zig 0.17.1 in `local/tools/zig/` ([`scripts/zig_build.py`](../scripts/zig_build.py)); a warning is an error. The library
has no switch for tests: [`tests/net/`](../tests/net/) holds the programs that stand around it instead, and the harness's
`--lan` mode plays a match with it ([`docs/runtime-testing.md`](../docs/runtime-testing.md)).
