# Playing over RustDesk

Status: **built on 2026-12-25** ([plan](plans/2026-12-25-rustdesk-play.md)), on the design the owner approved that day
after a throwaway trial ([what the trial showed](#what-the-trial-showed)). Two PCs played 20 minutes over real RustDesk with it on
2026-12-26 ([verification](#verification)). The friends' evening is still to come, and no release carries it yet.

## Intent

The owner plays Hedgefire with friends over the internet. Today that takes Tailscale and a relay script on
every PC: an account, an administrator install and firewall rules for each friend, and a sign-in that runs
out after 180 days. The owner finds that a burden and asked on 2026-12-25 whether the game itself can be
changed so that **RustDesk is the only tool needed**. Everyone in the group already has RustDesk, and the
owner's runs over the owner's own server.

RustDesk's tunnel carries TCP only, at both ends. The game speaks UDP. So the game learns to speak TCP to
such a tunnel.

## Decisions

| Date | Decision (owner) |
| --- | --- |
| 2026-12-25 | Change the game's own network layer. No relay service, no VPN and no companion program beside RustDesk |
| 2026-12-25 | No work on the owner's server for now |
| 2026-12-25 | Try it first with throwaway code; after the trial, write this design for approval |
| 2026-12-25 | This design approved, to be planned and built in one run |
| 2026-12-25 | Everyone who downloads Hedgefire gets it, not the friends only |
| 2026-12-25 | The check with real RustDesk uses the second PC of the trial |
| 2026-12-25 | The network test may always click and type in the windows of its own two games, by posted messages |
| 2026-12-26 | **Open tunnels** does all of it, after the first real use: nobody types a port in RustDesk's window. So the launcher enters the game's tunnel in RustDesk's own list for the friend, which was a non-goal until then |

LAN tunnelling was a non-goal of [hedgefire-design.md](hedgefire-design.md#3-goals-non-goals-anti-goals) until then.

## Goals

- **A friend needs Hedgefire and a running RustDesk, nothing else:** no account, administrator rights,
  firewall rule or typed address.
- **The owner opens the tunnels with one button** in the launcher. Friends then see the owner's game in the
  usual LAN list and join it there.
- Play on a real LAN, and today's way over Tailscale with its relay script, keep working, also at the same
  time as a tunnel.
- A connection lost for less than the three-minute grace ([game-options.md](game-options.md#the-executable))
  does not end the match.
- When something is missing, the launcher or the game's log says what, in one plain line.

Not goals:

- A friend as host, or a match without the owner. The tunnels start at the owner's PC, and the game passes
  messages between friends through the host. In all 23 matches read (2026-10-16 to 2026-12-24) the owner
  was the host.
- Direct paths between friends, matchmaking, accounts, voice.
- Asking for a RustDesk password, or changing anything of RustDesk's but that one row for each friend.

What must not happen, even if everything else works:

- The game, Hedgefire or another mod, fails to start because the new file is missing or blocked.
- A port on anyone's PC opens to the network.
- The game's network thread waits for a tunnel.
- RustDesk shows one message after another while a friend's game is not running yet.
- A test switch ships to players.

## How it works for the players

Once per friend:

1. Both PCs run RustDesk 1.5.5 or newer. The friend's RustDesk has a permanent password, and the owner's
   remembers it (the *Remember password* tick at the first sign-in). Without that somebody at the friend's PC
   has to accept every new tunnel, and one lost during a match does not come back by itself.
2. In the launcher the owner opens **Friends** (the button beside the gear), adds the friend's name and RustDesk ID,
   and presses **Open tunnels**. The launcher enters the tunnel in RustDesk's list for that friend (local port `6121`,
   remote port `6112`; the second friend gets `6122`, and so on up to `6127`), and RustDesk opens it with its
   *TCP tunneling* window.

Every evening after that: the owner ticks who plays, presses **Open tunnels**, everybody starts Hedgefire,
the owner hosts a LAN game and the friends join it from the list. The order does not matter.

## Architecture

```text
 owner's game                                            friend's game
 RelicCOH.exe                                            RelicCOH.exe
   sendto / recvfrom                                       sendto / recvfrom
   HedgefireNet.dll                                        HedgefireNet.dll
     dials 127.0.0.1:6121 ... 6127                           waits on localhost:6112
            |                                                       |
         RustDesk  ================ tunnel (TCP) ================  RustDesk
```

### The link layer: `Hedgefire\HedgefireNet.dll`

A 32-bit library in C, about 90 KB. It stands behind the two Winsock calls the game's transport makes and
changes nothing above them:

- **Sending.** A broadcast goes out on the LAN as before and also down every link. A datagram to a friend's
  link address goes down that link, or is dropped while the link is down; it never reaches Winsock, which
  would hand it back to the game's own socket. Everything else goes to Winsock.
- **Receiving.** Datagrams that came over a link are handed over first, then Winsock's.
- Only calls from the game's own transport are served (`WinTransport`, `0x4E0000` to `0x4E4000`). Relic
  Online's sockets keep the plain functions. The game asks Winsock for the two calls by number (20 and 17), not by
  name, and that is how the library finds them in the executable's import table.
- All work runs on the game's network thread, which polls every 10 ms. Every socket is non-blocking, and
  there is no thread of its own.

**Addresses.** The game knows a player by the address the packets come from. A friend on a tunnel the owner
opened appears as `127.77.1.n:6112`, n being the local port minus 6120. The owner appears to a friend as
`127.77.2.1:6112`. The address belongs to the port, or to the other game's random number, so it is the same
again after the link was lost and made anew. The match then goes on without a new join. When the owner starts the
game again while the friend's keeps running, that is a new game with a new number: the friend sees it at
`127.77.2.2`, and so on to `127.77.2.8`, always the address out of use the longest.

**On the wire.** A greeting (the letters `HFNET`, a protocol number, the game version, a random number per
start), then each datagram with its length in two bytes in front. A length of zero every second shows that
the link is alive. Anything else closes the link: another greeting, another protocol number, or a length
over 1444 bytes, which is the game's own receive buffer.

**When a tunnel is slow or dead.**

- At most 48 KB wait per link. Further datagrams are dropped, as a network does; the game sends again
  whatever was not confirmed.
- After ten seconds without a byte the link is closed and made anew. A greeting may take 30 seconds, because
  RustDesk accepts at once and signs in to the friend's PC only then.

**When it dials.** Only while this PC hosts, and only a port where a tunnel is open.

- *Hosting* is read from the game's own broadcasts. It begins with a `seek_reply`, which the game sends as soon as
  its lobby opens, asked or not, and ends when the game sends a `seek` again, which it does every five seconds in
  the menus and never while it hosts or plays.
- *A skirmish started from the menu is a hosted game too:* the engine opens the same lobby and announces it the same way,
  with a match type (14) that a LAN game against computers has as well. So a solo game dials whatever tunnels were left
  open, and a friend whose PC is on sees RustDesk's connection window. Closing the tunnels after the evening avoids it.
- *The kind is read from the message itself*, never from its size, for a `ping` is as long as a `seek` (19 bytes). A
  datagram is the letters `ThQT`, a four-byte nonce, then messages, each with its length in two bytes and its type in
  the next one: 1 `seek`, 4 `seek_reply`, 15 `ping`, 16 `frag` (the names' table is at `0x4BB7A0`). A message too long
  for one datagram goes out in parts, each a `frag` with its number, index, count and length in front of it. The
  host's reply has 435 bytes at first and up to 2,500 once the lobby holds its options and players, so the type at the head
  of a first part counts too (all of it read in the game's own broadcasts, 2026-12-25).
- An open tunnel whose friend does not answer is tried every eight seconds. RustDesk repeats a message only
  after ten quiet seconds, so the owner sees it once. (Between two RustDesks of 1.5.5 or newer the attempts
  share one sign-in. An older one at the friend's end signs in each time and shows a message each time.)
- A link that was up is dialled again after one second, then three, then every five seconds.
- Two tunnels may lead to one friend, when a row was typed in another friend's window or an old one was left there. The
  friend's game stays with the port that had it first, also while that link is lost, for as long as the engine waits for
  the player; the other port's calls are turned away. When the first tunnel is closed, the other one takes over.
- A port without a tunnel is refused by Windows itself and never reaches RustDesk.

**When it waits.** Every copy tries to listen on port 6112 (TCP) of both local addresses, `127.0.0.1` and
`::1`. RustDesk connects to `localhost`, for which Windows tries `::1` first: with only `127.0.0.1` waiting,
each connection took 2.05 s, near RustDesk's limit of three; with both, 2.5 ms (measured 2026-12-25). The port is taken
for this game alone, so that RustDesk cannot open the same one beside it. If it is taken on `127.0.0.1`, RustDesk holds
it because someone gave a tunnel the same local number: the layer then dials it like the others and asks for it again
every five seconds. The owner did exactly that in the trial.

**Log.** Its lines go into the game's own log through the engine's `dbTimeStampedTracefAux`, starting with
`Hedgefire link -`: waiting, link up with the friend's address, link lost, why and what it had carried, another
version at the other end, and counts once a minute.

### Loading it

`RelicCOH.exe` gets one more routine in its patch section, at the transport's start-up. The site is the
five-byte `push 0x202` at `0x4E1538`, just before the call to `WSAStartup`; the call itself carries a
relocated address, which the kit does not patch over. The routine calls
`LoadLibraryA("Hedgefire\HedgefireNet.dll")`, a function the executable already imports, pushes the value and
goes back. If the file is missing or blocked the call fails and the game plays as it does today. On loading,
the library puts its two functions into the executable's import table.

- The stock game and other mods start from the same executable, so they can play over a tunnel too. With no
  tunnel nothing changes for them.
- The version line both games compare (`CRC & Version Info`) was the same with and without the trial's file.
  A copy of the 2.604 executable without the library still plays with one that has it, over LAN or Tailscale.
- The executable stays version 2.604; `config/executable-patch.json` goes to version 4.

### The launcher's Friends panel

- A button beside the settings gear opens it. It is for the PC that opens the tunnels; a friend never needs it.
- One row per friend: a tick for who plays, name, RustDesk ID, the local port the launcher assigned, and
  *Tunnel open*, *Opening* or *Closed*. The state is read from Windows' list of listening ports, so looking never
  touches a tunnel. When every ticked friend's tunnel is open, a line says what comes next.
- A nine-digit ID is taken however it was pasted, with spaces or in Persian digits. Seven friends fit, one per port.
- **Open tunnels** does two things for every ticked friend whose port is not listening, one friend after another:
  1. It puts the row `[6121, 'localhost', 6112]`, with the friend's own local port, into `port_forwards` of RustDesk's
     file for that friend (`%AppData%\RustDesk\config\peers\<ID>.toml`), if it is not there. The rest of the file, the
     player's other tunnels included, stays as it is. RustDesk reads the file when a window for the friend opens and
     before each change of its own; a friend it never met has no file yet and gets one with this row alone (RustDesk's
     source, 1.5.5: `PeerConfig`, `add_port_forward`).
  2. It opens `rustdesk://port-forward/<ID>`. The address itself can carry no port. RustDesk is started in Windows' own folder: it stays open long after
     the launcher, and started in the launcher's folder it kept Windows from replacing that folder with a new version (2026-12-26).
- A tunnel that is still closed after 12 seconds was asked for while RustDesk's tunnel window for that friend was open:
  then RustDesk only brings the window to the front. The row says to close it and to press the button again. If the
  file does not take the row (no such folder, or not what RustDesk writes), the row shows the two numbers to type.
- A friend taken off the list takes the row along. A new friend gets the first free port on which nothing listens, because
  RustDesk may go on listening for somebody whose row is gone: when it loses a friend's PC and connects again, it
  opens each tunnel a second time, and deleting the row closes only one of the two (its log, 1.5.5, 2026-12-26). Such a
  tunnel still works and *Tunnel open* is true for it; only leaving RustDesk from its tray icon closes it.
- Friends are kept in the launcher's settings file (`%AppData%\AlynGame\Hedgefire\settings.json`), never in
  a log and never in the repository. No password is asked for: RustDesk uses its own saved one.
- It works in the developer install too, which is what the owner's PC runs.
- All text goes through the launcher's string resources, in English.

## When something is wrong

| Case | What the player sees |
| --- | --- |
| RustDesk is not installed (nothing answers `rustdesk://`) | The panel says so |
| RustDesk's tunnel window for the friend was open already, without the game's row | The row in the panel says to close that window and press **Open tunnels** again |
| The friend's PC or RustDesk is off | RustDesk's own message; the game keeps trying while it hosts |
| The friend's game is not running yet | One message from RustDesk; the friend appears within ten seconds of starting the game |
| No saved password for the friend | RustDesk asks for it, in a window behind the game: while a tunnel is still closed, the panel says to connect once and let RustDesk remember it |
| Tunnels are switched off in the friend's RustDesk (its security settings) | RustDesk's own message, "No permission of IP tunneling" |
| The friend closes RustDesk's connection window | The game asks for a new tunnel and goes on |
| The internet is lost during a match | The game waits and counts down from three minutes, as it does now |
| Two versions of the link layer | The log names both versions; the link stays down |
| Two tunnels lead to the same friend | The match goes through the first one; the log names both ports |
| `HedgefireNet.dll` is missing or blocked | The game plays over LAN and Tailscale as today; the log has no `Hedgefire link` line |

## Safety

- The waiting sockets are bound to the PC's local addresses only. From outside, RustDesk's tunnel is the one
  way to them, and the friend's RustDesk decides about that.
- Whatever arrives before a right greeting is thrown away, and nothing longer than the game's own buffer is
  passed on.
- The tunnel is encrypted by RustDesk between the two PCs. The game's traffic itself is not, as today.
- The library is not signed. An antivirus may question it, as it may question the patched executable.
- The game's licence (section 4, iv) forbids redirecting its network protocol, tunnelling included. That is
  already so for Tailscale; the owner was told on 2026-12-25.

## Building it

- The compiler is Zig 0.17.1 (portable, one ZIP, MIT licence), pinned by checksum in `tools/zig/`, which Git
  ignores, with a provenance report like the other tools.
- `scripts/build-net-dll.py --write` builds `workspace/Hedgefire/HedgefireNet.dll` from `net/`, and `--check`
  builds it again and compares. Two builds from separate folders were identical byte for byte.
- It ships inside `Hedgefire\`, so `manage.py deploy`, the release payload and the launcher's sync carry it
  without a new rule for the game's root folder. `manage.py check` compares it, and the sources it came from,
  with the build's report, as it does for the executable, so that it needs no compiler.
- The library has no test switch at all. Two games on one PC need other ports and their own documents folders;
  a second, test-only library (`tests/net/shim.c`) gives them those from below, between the game and Windows,
  and the file under test is the one that ships. The shim must act before the game opens its log, so the
  harness starts its own copy of the executable with the shim first in the import list; both files stand in
  the game's folder for the run only, and deploy and release never see them. The second copy on one PC uses
  the game's own `-multiple_instances` (`0x8CF93A`: with it the check for another copy is skipped).
- The programs that stand in for the game in the quick tests ask Winsock by number as the game does
  (`tests/net/game-winsock.def`, which `scripts/test-build-executable.py` compares with the executable). The first ones asked
  by name, and so did the library: every case passed, and the library refused to load in the real game.

## Verification

| | What | Result |
| --- | --- | --- |
| 1 | **Without the game, half a minute** (`scripts/test-net-dll.py`): two small stand-ins that use a socket as the game does, joined by a stand-in tunnel. Calm line; 280 ms with jitter and stalls; a line cut for 12 s; two friends at once; a friend starting later; hosting begins and ends; port 6112 taken; a wrong greeting, a wrong length, half a frame, random bytes; a ninth caller; two tunnels to one friend; a network without a tunnel and beside one | 28 cases pass; 31 rules broken once each in a copy, each caught by its case |
| 2 | **Two copies on this PC** ([`--lan`](runtime-testing.md#the-lan-match)): the guest joins over the link, 60 seconds of play, a 20 second cut, 30 more | Without the library the guest never sees the game. With it, in four runs on 2026-12-25, the guest joined `127.77.2.1` 8 to 9 s after the host made the game, both ran 7.9 to 8.0 of 8 frames a second, the match went on 7 to 8 s after the line was back at 8.0 to 8.1, and there was no sync error |
| 3 | **Two PCs over real RustDesk, before any friend is asked:** a 20 minute match; the second PC's internet switched off for 45 seconds, so that RustDesk's own connection breaks; the friend's game started late, counting RustDesk's messages; the relay script of today running at the same time. The owner opens the tunnels; nothing drives RustDesk's windows | [Passed on 2026-12-26](#the-check-with-real-rustdesk) |
| 4 | **What must stay the same:** a match without a tunnel (`--lan plain`); starts of Hedgefire, the stock game and Blitzkrieg with and without the file; the start-up check (`--boots 20`) before the release | The guest joined `127.0.0.2`, no link came up, 8.0 of 8 frames a second on both, no sync error. All three games reach their menus with the library and without it, Hedgefire also with half of it (2026-12-25). `--boots 20` waits for the release |
| 5 | **With the friends, before Tailscale goes:** RustDesk's delay to each regular friend measured, then one match of three or more players over RustDesk played to its end | Open |

### The check with real RustDesk

2026-12-26, the files as they ship, the owner's PC as host and the second PC (RustDesk 1.4.9 there, 1.5.5 here), joined by the
tunnel on port 6121 alone.

| What | Result |
| --- | --- |
| The friend's game starts a minute after the owner hosts | Linked 20 s after its start, joined from the LAN list; RustDesk showed at most one message until then |
| 20 minutes of play | To the end; 8.0 frames a second before the first outage, 7.9 after it, with all that follows in it; ping 70 ms, 764 at worst; no sync error in either log; 0 datagrams dropped |
| The second PC's Wi-Fi switched off for 55 s | Its RustDesk closed the link at once, the owner's game after ten silent seconds; linked again 5 s after the Wi-Fi was switched on, at the same addresses; the match went on by itself |
| The friend's PC signed out of Windows in the middle of a match, by mistake | The match waited the three minutes, then went on without the friend |
| RustDesk's server, then everything outside that PC, unreachable for 45 s without a word (three times) | The link held; the match stood still for 3 to 5 s at a time, as RustDesk found its way |
| **Open tunnels**, pressed by the owner after RustDesk was started anew, with no tunnel in its list | The row was there a second later, and the tunnel stood open after three |
| The relay script of today | Ran beside it on the owner's PC, with no other device on Tailscale to relay to |

What is not shown: friends at a distance (both PCs were on one home network, where RustDesk may take the direct way), and more
than two PCs.

## What the trial showed

2026-12-25, between the owner's PC and a second PC, over real RustDesk tunnels relayed by the owner's server.
Full speed is 8 simulation frames a second.

| Match | Ping | Frames a second | Result |
| --- | --- | --- | --- |
| As it is | 143 to 154 ms | 8.0 | 3 minutes, no sync error |
| 130 ms and stalls of up to a second added | 294 to 322 ms | 8.0 | no sync error |
| The same, the game's connection to RustDesk cut for 45 s | | 7.8 afterwards | the game dialled again, RustDesk opened a new tunnel without help, the match went on |
| 410 ms added | 577 to 649 ms | not measured: the host waited for only 2 frames | orders come later, the game does not stop |
| LAN and tunnel open at once | 148 to 155 ms | 8.0 | joined over the tunnel, no conflict |

The delay was added, and the cut made, by a stand-in between the owner's game and RustDesk. RustDesk's own
connection was never cut, so its recovery from a real loss of the internet is not shown.

Three copies on one PC over two stand-in tunnels also played through a 45 second cut of one friend, with the
host passing 4,800 messages between the friends. They ran at only 3 frames a second. That PC was busy with
other work at the time, and the later matches at the same ping ran at full speed, so the load is the likely
cause; it was not separated.

The real matches over Tailscale, for comparison: 7.3 to 7.9 frames a second, median pings of 136 to 421 ms.

Not shown yet: distant friends, more than two PCs, matches longer than about four minutes.

The trial's code is kept outside Git in `backups/2026-12-25-rustdesk-transport-spike/`. It is not a starting
point to be polished: it reads its settings from the environment and carries its test switches inside.

## Other ways considered

| Way | For | Against |
| --- | --- | --- |
| **The game speaks TCP to RustDesk's tunnel** (chosen by the owner) | Nothing new to install, run or pay for; friends do nothing | The owner opens the tunnels and must be in the match; a new part inside the game |
| A small relay on the owner's server, the same layer dialling it | No tunnel windows; anyone can host | A service to run on the server, which the owner does not want now. The layer would only need another address to dial, so this stays open |
| A virtual network of the owner's own (Headscale, EasyTier) | The game does not change | Friends still install a network program and set firewall rules |
| A companion program beside the game | The game hardly changes | One more thing to start, and it needs administrator rights to see the game's broadcasts |

## Risks

- **RustDesk changes its tunnel.** Read in its source at 1.5.5. If an update breaks it, Tailscale and the LAN
  still work, and the layer can dial another address.
- **The delay to the regular friends is unknown.** The trial says up to about 320 ms plays at full speed;
  one friend's PC measured about 280 ms earlier the same day.
- **Another session's changes to `RelicCOH.exe`.** The patch adds one site and one routine through the same
  build script, so a clash shows in `build-executable.py --check`.

## Rollout

1. Build, and verify steps 1 to 4 (done, 2026-12-26).
2. The friends get it with the next release, which the release hold of 2026-11-22 still stops. Files handed
   over by hand do not last where the launcher is installed: at Play it removes files it does not know from
   `Hedgefire\`. An evening before the release therefore means starting the game without the launcher.
3. The releases are public and carry it for everyone (owner, 2026-12-25). Nothing changes for a player who
   has no tunnel.
4. Verification step 5. Until it has passed, nothing of the Tailscale setup is removed.
