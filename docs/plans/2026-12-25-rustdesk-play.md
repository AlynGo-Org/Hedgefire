# Playing over RustDesk: implementation plan

**Goal:** two or more Hedgefire games on different PCs play a LAN match with RustDesk's TCP tunnel as the only thing between them.

**Architecture:** a small 32-bit library, `Hedgefire\HedgefireNet.dll`, stands behind the two Winsock calls of the game's transport and carries its
datagrams over TCP links on the PC's own local addresses; one new routine in `RelicCOH.exe` loads it. The launcher gets a Friends panel that opens
RustDesk's tunnels.

**Tech stack:** C with Zig 0.17.1 (x86-windows-gnu), Python 3.14 (build, tests, harness), Keystone and pefile (executable), C# on .NET 10 with Avalonia
(launcher).

**Spec:** [rustdesk-play.md](../rustdesk-play.md), approved by the owner on 2026-12-25.
**Skill:** `running-a-plan`; one session, no sub-agents that write.

## Execution protocol

Run every task to the end without stopping; do not report between tasks. The only checkpoint:

1. **After task 7, before task 8** — the check with real RustDesk needs the owner: only the owner opens RustDesk's windows, gives access to the second PC
   and switches its internet off for 45 seconds.

A push and a release stay gated, as always. Everything else is a ruling, recorded below.

## Global constraints

- A friend's game waits on TCP 6112 of `127.0.0.1` and `::1`; the host dials `127.0.0.1:6121` to `6127`, and 6112 when it cannot wait there itself.
- Addresses the game sees: `127.77.1.n:6112`, n the local port less 6120 (8 for port 6112); the host appears to a friend as `127.77.2.1:6112`.
- Greeting: `HFNET`, a zero byte, protocol 1 (u16), game version (u32), a random number per start (u64), little-endian, 20 bytes. Then datagrams,
  each with its length (u16) in front; at most 1444 bytes; length 0 every second. Silence for 10 s, or no greeting for 30 s, closes the link.
- At most 48 KB wait per link; what does not fit is dropped. No thread of its own, no blocking call.
- It dials only while this PC hosts (`seek_reply` begins it, `seek` ends it): every 8 s; a link that was up after 1, 3, then every 5 s.
- Only calls from `0x4E0000` to `0x4E4000` of the executable are served. A missing or blocked library never stops the game.
- Log lines begin with `Hedgefire link -`, through `dbTimeStampedTracefAux` of `Debug.dll`.
- The executable stays 2.604; `config/executable-patch.json` goes to version 4.
- Friends' names and RustDesk IDs live in the launcher's settings only: not in a log, a report or the repository. No password is asked for.
- **Tests never touch TCP 6112 or 6121 to 6127, nor UDP 6112 except in `--lan plain`:** the owner's own RustDesk may hold those ports with a real tunnel to a
  friend. Test ports start at 20000.
- The Tailscale setup, `RelicCOH.exe.original`, `WW2Mod.dll` and the other mods stay as they are.

## Measured before (2026-12-25)

- **A datagram's kind is its eleventh byte** (listener beside `smoke`, run `20261225T163944Z`): `ThQT`, a four-byte nonce, then messages, each u16 length and
  type byte: `seek` 1, `ping` 15, both 19 bytes in all; `seek_reply` is 4 by the names' table (`0x4BB7A0`), seen in task 3.
- **`localhost` on Windows tries `::1` first:** 2,050 ms a connection when only `127.0.0.1` listens, 2.5 ms with both; RustDesk's far end gives up after 3,000 ms.
- **RustDesk repeats a refusal only after ten quiet seconds** (`REPORT_AGAIN_AFTER`, its source at 1.5.5), and an empty remote host means `localhost`.
- **The load site** `0x4E1538` (`push 0x202`, five bytes): `eax`, `ecx`, `edx` are free there, `LoadLibraryA` is at slot `0x98D458`.
- **`tasklist.exe` hung for eight minutes** on the busy computer and with it every harness run and the launcher's Play: fixed first, commit `6c6dc728`.

## Files

| File | Responsibility |
| --- | --- |
| `net/wire.c`, `.h` | The greeting's bytes, the frame limit, the kind of a game datagram. No sockets |
| `net/link.c`, `.h` | One TCP connection: connect or adopt, greet, queue, read frames, keepalive, silence |
| `net/links.c`, `.h` | All links: the two listeners, the dial rhythm, hosting, addresses, the inbox |
| `net/log.c`, `.h` | A line into the game's log |
| `net/library.c` | `DllMain`, the import table, the two functions the game calls instead of Winsock's |
| `tests/net/shim.c` | Test only, `HedgefireLanShim.dll`: other ports and another documents folder, between the game and Windows |
| `tests/net/standin.c`, `debug.c` | Test only: a program that uses a socket as the game does, and the engine's log function |
| `scripts/zig_build.py` | Finds the pinned compiler and compiles C for the kit |
| `scripts/tunnel_standin.py` | `Tunnel`: a stand-in for RustDesk's tunnel, with delay, jitter, stalls and cuts |
| `scripts/build-net-dll.py` | `--write`, `--check`, the report `reports/net-dll.json` |
| `scripts/test-net-dll.py` | The library through real sockets, without the game, in under a minute |
| `scripts/lan_match.py`, `lan_test_executable.py` | The harness's `--lan` mode; the test copy of the executable |
| `scripts/templates/net-loader.asm` | The routine that loads the library |
| `launcher/src/Hedgefire.Launcher.Core/Friends/` | Friends, their ports, RustDesk's address, listening ports |
| `launcher/src/Hedgefire.Launcher/Views/FriendsView.axaml`, `ViewModels/FriendsViewModel.cs` | The panel |

## Review focus

What the spec implies and no obvious test covers, most likely first; each has its test in the task named.

1. The owner hosts a second game the same evening, after leaving the first: the friends see it again (task 2).
2. A friend closes the game and starts it again: both sides link again under the same addresses (task 2).
3. A RustDesk ID pasted with spaces, or typed with Persian digits, is the same ID (task 5).
4. A settings file from before this feature, or edited by hand (a port outside the range, two friends on one port): the launcher keeps working and keeps
   the rest (task 5).
5. `HedgefireNet.dll` cut short by a failed copy: the game starts, and no Windows dialog waits behind it (task 1).

---

### Task 1: The first datagram across a tunnel

**Files:** create `net/*`, `tests/net/*`, `scripts/zig_build.py`, `scripts/tunnel_standin.py`, `scripts/build-net-dll.py`, `scripts/test-net-dll.py`, `net/README.md`,
`reports/zig-provenance.json`; modify `README.md` (installed tools, layout).

**Interfaces, produced:**
- `zig_build.compile_c(sources: list[Path], output: Path, shared: bool = True, libraries: tuple[str, ...] = ('ws2_32',)) -> None`; `zig_build.zig() -> Path`
  (`tools/zig/zig.exe`, refuses another version than 0.17.1). Warnings are errors.
- `Tunnel(listen: int, target: int, one_way: float = 0, jitter: float = 0, stall_every: float = 0, stall: float = 0)`, a context manager, seconds throughout:
  `cut(seconds: float | None = None)`, `restore()`, `hold(on: bool)` (stops reading), `attempts: list[float]`.
- The stand-in, driven by lines on its input: `seek`, `reply` (broadcast the game's own bytes of those kinds), `flow IP SECONDS` (40 numbered datagrams a second, every
  fortieth 1439 bytes), `outside IP` (one datagram sent from outside the transport's code), `quit`. It answers each numbered datagram, and prints `library 0|1`,
  `from IP:PORT KIND`, `flow sent= answered= median= worst= loop=` and `log TEXT`.
- The shim's settings, from the environment: `HF_LAN_UDP`, `HF_LAN_LISTEN`, `HF_LAN_DIAL` (first of seven), `HF_LAN_DOCS`, `HF_LAN_DATAGRAMS` (a file for the first
  bytes of each broadcast).
- `links.h`: `void hf_links_poll(uint64_t now)`, `bool hf_links_send(uint32_t ip, const void *data, int length)`, `int hf_links_take(void *out, int size, uint32_t *ip)`.

- [ ] Pin the compiler: the ZIP of the trial, checked against ziglang.org's index (`b03f477a…562e`), unpacked to `tools/zig/`; provenance report as the other tools have.
- [ ] Write the rig (shim, stand-in, log function, tunnel) and these cases in `test-net-dll.py`; every case has its own ports from 20000 and all run side by side:
  - `test_the_two_games_hear_nothing_without_the_library` — the control: with no library, `reply` on one side brings no `from` line on the other in 3 s.
  - `test_a_datagram_and_its_answer_cross_the_tunnel` — 70 ms each way: the guest prints `from 127.77.2.1:6112 seek_reply`; `flow 127.77.2.1 6` answers every datagram, none twice.
  - `test_another_caller_keeps_the_plain_functions` — `outside 127.77.2.1` never reaches the other side.
  - `test_a_library_cut_short_is_refused_without_a_dialog` — half the file: the stand-in prints `library 0` within 5 s and goes on.
- [ ] Run `python -m unittest test-net-dll` from `scripts`: the first passes, the others fail (no library yet).
- [ ] Write the library so far as these need it: one dialled and one accepted link, greeting, frames, the import table by name or ordinal, chaining to what
  the slot held (so a function of the shim or of another program below stays in place).
- [ ] All four pass. `build-net-dll.py --write`, then `--check` from a second folder gives the same bytes.
- [ ] Commit: "Carry the game's datagrams over TCP to a local tunnel".

### Task 2: The rules of a link

**Files:** modify `net/wire.c`, `net/link.c`, `net/links.c`, `scripts/test-net-dll.py`.

- [ ] Write the cases, each seen to fail:
  - `test_only_a_host_dials` — no attempt at the tunnel in 4 s of `seek`; the first within 1 s of `reply`; after `seek` a lost link is not dialled in 8 s.
  - `test_a_friend_who_starts_later_appears_within_ten_seconds` — refused attempts begin 7.5 to 9 s apart; the friend's game is linked within 10 s of its start.
  - `test_a_bad_line_plays` — 140 ms each way, 25 ms jitter, a stall every 8 s: 99 % and more answered, none twice.
  - `test_a_line_cut_for_twelve_seconds_comes_back` — same address on both sides, linked within 6 s of the line's return.
  - `test_a_silent_link_is_made_anew` — `hold(True)`: closed after 10 to 13 s and dialled again.
  - `test_a_full_queue_drops_and_never_blocks` — `hold(True)` while `flow` runs: the stand-in's longest loop stays under 100 ms, the log counts drops, at most 48 KB wait.
  - `test_two_friends_have_their_own_addresses` — `127.77.1.1` and `127.77.1.2`, both flows answered at once.
  - `test_a_taken_6112_is_dialled` — the tunnel stands on the port the host would wait on: the friend appears as `127.77.1.8`.
  - `test_hosting_again_links_again`, `test_a_restarted_friend_keeps_its_address` (review focus 1 and 2).
  - `test_both_local_addresses_wait_and_no_other` — `127.0.0.1` and `::1` accept, the PC's LAN address refuses.
  - `test_a_stranger_is_turned_away` — an HTTP request, random bytes, another protocol number (named in the log with both numbers), a length of 1445: each closes the
    connection, and the game receives nothing.
  - `test_half_a_frame_waits_for_the_rest` — a frame sent byte by byte arrives whole and once.
  - `test_the_ninth_caller_is_turned_away` — eight links stay up.
- [ ] Implement `HfKind hf_kind(const uint8_t *datagram, int length)` (walks the messages; `HF_SEEK`, `HF_SEEK_REPLY`, `HF_OTHER`), the listeners, the rhythm, the
  addresses by port and by the other game's number, the limits, the log lines of the spec, counts once a minute.
- [ ] All cases pass three times in a row, the whole file in under a minute on an idle PC.
- [ ] Put each of these back once and see its case fail: dialling without hosting, the 8 s, the frame limit, the address kept per number.
- [ ] Commit: "Give the links their rhythm, their addresses and their limits".

### Task 3: A LAN match in the harness, red

**Files:** create `scripts/lan_match.py`, `scripts/lan_test_executable.py`, `tests/runtime/lan/pace.scar`; modify `scripts/run-runtime-test.py` (`--lan tunnel|plain`),
`scripts/window_input.py` (`post_text(pid: int, text: str) -> None`), `scripts/branding.py` (`HedgefireLanTest.exe` counts as the game),
`scripts/test-run-runtime-test.py`, `docs/runtime-testing.md`.

**Interfaces:**
- Consumes: `Tunnel`, `zig_build.compile_c`, the shim's settings.
- Produces: `lan_match.match(mode: str, run_dir: Path) -> dict`, the run's `result.json`: steps with their second, pace, pings, link lines, sync errors, `passed`.
- `tools\engine-venv\Scripts\python scripts\lan_test_executable.py SOURCE TARGET DLL SYMBOL`: a copy of the executable whose first import is `DLL`, code untouched.

- [ ] Unit tests: the test executable, the shim and `localexec.lua` stand in the game folder during a run only, also when it fails; a foreign file of those names is refused;
  the documents copies hold the owner's settings and activation but no saves, logs or recordings, and are gone afterwards; `--lan` is a mode of its own.
- [ ] Write the match: two copies in windows of 1280 x 712, each with its own documents folder under the user's temporary folder (a longer path overflows a buffer of the
  engine), driven through the lobby by posted clicks and characters at the places the trial found, each step waiting for the game's own log line and repeated when
  the click came too early.
- [ ] `tunnel`: 71 ms each way; join over the link; 60 s of play; a 20 s cut; 30 s more. Pace from `pace.scar`, which prints the game's time every second.
- [ ] Passes when: the guest joined `127.77.2.1`, both loaded, 7.5 frames a second or more before and after the cut, no sync error in either log, both games still up.
- [ ] Run it on the deployment as it is. Expected: fails at "the guest sees the game", because nothing carries the match yet. Read in the shim's file that a hosting
  game broadcasts kind 4 with nobody asking, and that the menus broadcast kind 1; correct `hf_kind` and its cases if not.
- [ ] Commit: "Test a LAN match between two copies on one PC".

### Task 4: The executable loads the library

**Files:** create `scripts/templates/net-loader.asm`; modify `config/executable-patch.json`, `scripts/build-executable.py`, `scripts/test-build-executable.py`,
`scripts/manage.py`, `scripts/test-manage.py`, `workspace/RelicCOH.exe`, `workspace/Hedgefire/HedgefireNet.dll`, `reports/executable.json`, `reports/net-dll.json`.

- [ ] Config version 4, a `net` block: site `0x004E1538`, stock `6802020000`, to `load_net`; `library` `Hedgefire\HedgefireNet.dll` at section offset `0x220`;
  import `load_library` `0x0098D458`.
- [ ] Tests, red first: `test_the_transports_start_loads_the_library` (the site jumps to `load_net`, which pushes the string's address, calls through the slot, pushes `0x202` and
  returns to `0x4E153D`); the lists of allowed changes and of relocation-free sites take the new one; `net_library_problems` names a missing library, one that is
  not the build, and sources changed since the build.
- [ ] The routine at `0x1A0`, anchored as `construct_rows`; `manage.net_library_problems(library: Path, report: Path, sources: Path) -> list[str]`, used by `check`.
- [ ] `build-executable.py --write`, `--check`; `build-net-dll.py --check`; `manage.py deploy`, `manage.py check`.
- [ ] `run-runtime-test.py --lan tunnel` passes. Look at the lobby's and the match's captures.
- [ ] Commit: "Let RelicCOH.exe load Hedgefire's link layer".

### Task 5: Friends in the launcher's core

**Files:** create `launcher/src/Hedgefire.Launcher.Core/Friends/{Friend,FriendBook,RustDesk,TunnelPorts}.cs` and their tests; modify `Settings/SettingsStore.cs`,
`Flow/LauncherFlow.cs`, `SettingsStoreTests.cs`.

**Interfaces, produced:**
- `record Friend(string Name, string RustDeskId, int Port, bool Plays)`; `LauncherSettings.Friends` (`IReadOnlyList<Friend>`, empty by default).
- `FriendBook`: `FirstPort = 6121`, `MostFriends = 7`, `GamePort = 6112`; `bool TryReadId(string text, out string id)`;
  `FriendProblem? Problem(IReadOnlyList<Friend> friends, string name, string id)` (`NameMissing`, `IdInvalid`, `IdTaken`, `Full`); `Add`, `Remove`, `SetPlays`, `Repair`.
- `IRustDesk { bool IsInstalled(); void OpenTunnels(string rustDeskId); }`, `ITunnelPorts { IReadOnlySet<int> Listening(); }`, each with the system's own.
- `SettingsStore.Update(Func<LauncherSettings, LauncherSettings> change) -> LauncherSettings`: reads, changes and writes under one lock.

- [ ] Tests, red first: an ID with spaces or Persian digits is read as its nine digits, a custom ID (`[A-Za-z][\w-]{5,15}`) is kept, anything else refused, so that nothing
  else can reach the address; the first free port is given and a removed friend's port is given again; a settings file without friends loads; `Repair` gives a friend with a
  port outside the range or already taken a free one; Play's save after a change of friends keeps them, and the other way round; the address is
  `rustdesk://port-forward/123456789`; no friend's name or ID in the log.
- [ ] Implement; the flow saves through `Update`.
- [ ] `dotnet test launcher\Hedgefire.Launcher.slnx`. Commit: "Keep friends and their tunnel ports in the launcher's settings".

### Task 6: The Friends panel

**Files:** create `ViewModels/FriendsViewModel.cs`, `Views/FriendsView.axaml(.cs)`; modify `MainWindow.axaml`, `MainViewModel.cs`, `App.axaml`, `App.axaml.cs`, `Strings.resx`,
`Screen.cs`; create `FriendsRenderTests.cs`.

- [ ] Tests, red first, each state also rendered to `launcher/artifacts/ui`: no friends yet; two friends, one tunnel open, the other closed with its two numbers to type;
  seven friends, *Add friend* off; RustDesk missing, *Open tunnels* off with the reason; a wrong ID with its message; **Open tunnels** opens each ticked and closed
  friend once, also when pressed twice; an unticked friend is left alone; the state follows the listening ports while the panel is open; Escape closes the panel.
- [ ] Build it in the style of the settings panel, opened by a button beside the gear.
- [ ] Look at every picture: spacing, wording, the empty state, the longest name and ID, keyboard focus. Fix what a first-time reader would stumble over.
- [ ] `dotnet test`, then `scripts/create-desktop-shortcut.ps1` publishes the development launcher. Commit: "Add the Friends panel that opens RustDesk's tunnels".

### Task 7: What must stay the same, and the documents

**Files:** modify `scripts/run-runtime-test.py` (`--mod NAME` with `--frontend-screens`), `docs/` (`rustdesk-play.md` as built, `runtime-testing.md`, `game-options.md`,
`hedgefire-design.md`, `release.md`, `changes.md`, `roadmap.md`), `README.md`.

- [ ] `--lan plain`: two copies without a tunnel meet over the PC's own network, as before, with the library loaded.
- [ ] Hedgefire, the stock game and Blitzkrieg each reach their menu with the library and without it, and Hedgefire with half of it; the log says `waiting` or nothing.
- [ ] Every suite and `--check` of what was touched; `check-identity.py --tracked`; the diff read once as its reviewer.
- [ ] Documents; `changes.md` moves the line to the built ones. Commit: "Describe playing over RustDesk".

### Task 8: With the owner, over real RustDesk (the checkpoint)

- [ ] The Friends panel opens RustDesk's tunnel window by its address; the row is typed once; opened again, RustDesk restores it, and the panel shows *Tunnel open*.
- [ ] A 20 minute match with the second PC; its internet off for 45 s in the middle; its game started late, RustDesk's messages counted; the relay script of
  today running beside it.
- [ ] Record what came back in the spec's Verification, repair what failed, commit. The friends' delays and the three-player match (verification step 5) wait for the
  owner's evening; nothing of the Tailscale setup goes before that.

## Rulings

1. **Tests run the file that ships.** The spec's test build became a shim below the library: no test switch exists in the library's source, so none can ship.
2. **Both local addresses wait** (measured, above); the spec said `127.0.0.1`.
3. **`manage.py check` compares hashes with the build's report**, the sources' too, as for the executable; compiling again is `build-net-dll.py --check`.
4. **RustDesk's address is tried in task 8**, not first in the launcher work: it takes the owner's screen. One class holds it, so a surprise costs little.
5. **The test copy of the executable stands in the game folder** for a run, as the harness's other files do; the trial's linked folders and its drive letter are gone.
6. **The start-up check (`--boots 20`) and the regression cases wait for the release**, as AGENTS.md says; this run makes its own cases only.

## Run record
