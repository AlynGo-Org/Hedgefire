# Runs with the engine tools (pefile, keystone).
"""Tests of Hedgefire's link layer (net/, docs/rustdesk-play.md) without the game. Run from scripts:

    python -m unittest test-net-dll                                             every case, side by side
    python -m unittest test-net-dll.LinkLayerTests.test_only_a_host_dials       one case

Two small programs (tests/net/standin.c) use a socket as the game does and load the library as the game does; a stand-in
tunnel (tunnel_standin.py) joins them. Under test is the file built from net/ now, the same bytes that ship: a test-only
shim below it (tests/net/shim.c) gives each program ports of its own, from 20000, so that nothing meets the player's own
game or RustDesk tunnels. Each case has its own ports and mostly waits, so all of them run at the same time.
"""
from __future__ import annotations

import concurrent.futures
import contextlib
import itertools
import os
import random
import re
import shutil
import socket
import struct
import subprocess
import tempfile
import threading
import time
import unittest
from pathlib import Path

import kit  # noqa: F401  (puts scripts/ on the path)
from tunnel_standin import Tunnel
from places import KIT
from zig_build import compile_c, import_library

LIBRARY_SOURCES = sorted((KIT / 'net').glob('*.c'))
TEST_SOURCES = KIT / 'tests' / 'net'
FIRST_PORT, PORTS_EACH = 20000, 20
GREETING = struct.Struct('<6sHIQ')
PROTOCOL = 1
DATAGRAM_MOST = 1444


class Programs:
    """The compiled programs, once per run, in a temporary folder."""

    lock = threading.Lock()
    folder: Path | None = None

    @classmethod
    def path(cls) -> Path:
        with cls.lock:
            if cls.folder is None:
                folder = Path(tempfile.mkdtemp(prefix='hedgefire-net-'))
                (folder / 'Hedgefire').mkdir()
                compile_c([TEST_SOURCES / 'debug.c'], folder / 'Debug.dll', libraries=())
                compile_c([TEST_SOURCES / 'shim.c'], folder / 'HedgefireLanShim.dll')
                import_library(TEST_SOURCES / 'game-winsock.def', folder / 'game-winsock.a')
                compile_c([TEST_SOURCES / 'standin.c', folder / 'game-winsock.a'], folder / 'standin.exe', shared=False, libraries=('ws2_32', 'winmm'))
                if LIBRARY_SOURCES:
                    compile_c(LIBRARY_SOURCES, folder / 'Hedgefire' / 'HedgefireNet.dll')
                cls.folder = folder
            return cls.folder

    @classmethod
    def remove(cls) -> None:
        if cls.folder is not None:
            shutil.rmtree(cls.folder, ignore_errors=True)


def tearDownModule() -> None:
    Programs.remove()


class Game:
    """One stand-in game: its ports, what it was told and what it printed."""

    def __init__(self, folder: Path, udp: int, listen: int, dial: int, pc: int):
        self.udp, self.listen, self.dial = udp, listen, dial
        settings = {'HF_LAN_UDP': str(udp), 'HF_LAN_LISTEN': str(listen), 'HF_LAN_DIAL': str(dial), 'HF_LAN_PC': str(pc)}
        self.began = time.monotonic()
        self.printed: list[tuple[float, str]] = []
        self.news = threading.Condition()
        self.process = subprocess.Popen([folder / 'standin.exe'], cwd=folder, env=dict(os.environ, **settings), stdin=subprocess.PIPE,
                                        stdout=subprocess.PIPE, text=True, bufsize=1, creationflags=subprocess.CREATE_NO_WINDOW)
        threading.Thread(target=self._read, daemon=True).start()

    def _read(self) -> None:
        for line in self.process.stdout:
            with self.news:
                self.printed.append((time.monotonic(), line.rstrip()))
                self.news.notify_all()

    def say(self, line: str) -> None:
        self.process.stdin.write(line + '\n')
        self.process.stdin.flush()

    def lines(self, pattern: str, since: float = 0) -> list[tuple[float, re.Match]]:
        with self.news:
            return [(at, found) for at, line in self.printed if at >= since and (found := re.search(pattern, line))]

    def expect(self, pattern: str, seconds: float, since: float = 0) -> tuple[float, re.Match]:
        """The first printed line that matches, from `since` on, waited for up to `seconds`."""
        end = time.monotonic() + seconds
        while True:
            found = self.lines(pattern, since)
            if found:
                return found[0]
            left = end - time.monotonic()
            if left <= 0 or self.process.poll() is not None:
                raise AssertionError(f'no {pattern!r} in {seconds} s; exit {self.process.poll()}; it printed:\n{self.text()}')
            with self.news:
                self.news.wait(min(left, 0.2))

    def never(self, pattern: str, seconds: float) -> None:
        time.sleep(seconds)
        found = self.lines(pattern)
        if found:
            raise AssertionError(f'{pattern!r} was not to come; it printed:\n{self.text()}')

    def text(self) -> str:
        with self.news:
            return '\n'.join(f'{at - self.began:7.2f}  {line}' for at, line in self.printed[-60:])

    def stop(self) -> None:
        self.process.kill()
        self.process.wait(10)
        for stream in (self.process.stdin, self.process.stdout):
            with contextlib.suppress(OSError):
                stream.close()


class Caller:
    """Whoever connects to a waiting game: bytes in, bytes out, no manners of its own."""

    def __init__(self, port: int, host: str = '127.0.0.1'):
        self.socket = socket.create_connection((host, port), 5)
        self.socket.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        self.bytes = b''

    def greet(self, number: int, protocol: int = PROTOCOL, game: int = 604) -> 'Caller':
        self.socket.sendall(GREETING.pack(b'HFNET\0', protocol, game, number))
        return self

    def frame(self, datagram: bytes) -> bytes:
        return struct.pack('<H', len(datagram)) + datagram

    def read(self, seconds: float) -> bool:
        """Collect what comes in that time; False when the other side has closed."""
        end = time.monotonic() + seconds
        while (left := end - time.monotonic()) > 0:
            self.socket.settimeout(left)
            try:
                got = self.socket.recv(65536)
            except TimeoutError:
                return True
            except OSError:
                return False
            if not got:
                return False
            self.bytes += got
        return True

    def frames(self) -> list[bytes]:
        """The datagrams read so far, after the greeting; an empty one is a sign of life."""
        at, found = GREETING.size, []
        while len(self.bytes) >= at + 2:
            length = struct.unpack_from('<H', self.bytes, at)[0]
            if len(self.bytes) < at + 2 + length:
                break
            found.append(self.bytes[at + 2:at + 2 + length])
            at += 2 + length
        return found


def question(number: int) -> bytes:
    """A numbered datagram, in the game's form, that a stand-in game answers."""
    body = struct.pack('<c3xII', b'Q', number, 0)
    return b'ThQT\x08\0\0\0' + struct.pack('<HB', 1 + len(body), 9) + body


class SideBySide(unittest.TestSuite):
    """Runs its cases at the same time and reports each as usual."""

    class Kept(unittest.TestResult):
        def __init__(self):
            super().__init__()
            self.outcome = ('addSuccess',)

        def addFailure(self, test, err):
            self.outcome = ('addFailure', err)

        def addError(self, test, err):
            self.outcome = ('addError', err)

    def run(self, result, debug=False):
        def one(case):
            kept = self.Kept()
            case.run(kept)
            return case, kept.outcome

        cases = list(self)
        with concurrent.futures.ThreadPoolExecutor(max(1, len(cases))) as pool:
            for case, (kind, *details) in pool.map(one, cases):
                result.startTest(case)
                getattr(result, kind)(case, *details)
                result.stopTest(case)
        Programs.remove()  # unittest calls tearDownModule only for suites that run one case after another
        return result


def load_tests(loader, _tests, _pattern):
    return SideBySide(loader.loadTestsFromTestCase(LinkLayerTests))


class LinkLayerTests(unittest.TestCase):
    numbers = itertools.count()

    def setUp(self):
        self.first = FIRST_PORT + PORTS_EACH * next(self.numbers)
        self.folder = Programs.path()

    def game(self, index: int, folder: Path | None = None, listen: int | None = None, network: bool = False) -> Game:
        """The case's game number `index`, on a local address of its own: 127.0.0.2 the host's (0), 127.0.0.3 the first
        friend's. Each has TCP ports of its own; the host dials ports 10 to 16 of the case. With one UDP port for both
        (`network`) the two hear each other, as on a real network."""
        game = Game(folder or self.folder, self.first + (0 if network else index), listen or self.first + 5 + index,
                    self.first + 10 if index == 0 else 9, index + 1)
        self.addCleanup(game.stop)
        game.expect('^ready', 30)
        return game

    def tunnel(self, friend: int = 1, port: int | None = None, **line) -> Tunnel:
        """RustDesk's tunnel to friend number 1 to 7, on the local port the owner gave that friend, or on another's."""
        tunnel = Tunnel(self.first + 9 + (port or friend), self.first + 5 + friend, **line)
        tunnel.__enter__()
        self.addCleanup(tunnel.__exit__)
        return tunnel

    def caller(self, port: int, host: str = '127.0.0.1') -> Caller:
        caller = Caller(port, host)
        self.addCleanup(caller.socket.close)
        return caller

    def assertFlow(self, line: re.Match, least: float = 1.0) -> dict[str, int]:
        """The numbers a `flow` printed; at least the share `least` answered, and nothing twice."""
        numbers = {key: int(value) for key, value in re.findall(r'(\w+)=(\d+)', line.string)}
        self.assertGreater(numbers['sent'], 100, line.string)
        self.assertGreaterEqual(numbers['answered'], least * numbers['sent'], line.string)
        self.assertEqual(numbers['twice'], 0, line.string)
        return numbers

    def test_the_compiler_leaves_nothing_beside_what_was_asked_for(self):
        # The harness compiles its shim into the game's own folder.
        with tempfile.TemporaryDirectory(prefix='hedgefire-net-tidy-') as folder:
            compile_c([TEST_SOURCES / 'shim.c'], Path(folder) / 'HedgefireLanShim.dll')
            self.assertEqual([path.name for path in Path(folder).iterdir()], ['HedgefireLanShim.dll'])

    # The first datagram ----------------------------------------------------------------------

    def test_the_two_games_hear_nothing_without_the_library(self):
        # The control of every other case: between the two programs there is no way but the library's.
        bare = Path(tempfile.mkdtemp(prefix='hedgefire-net-bare-'))
        self.addCleanup(shutil.rmtree, bare, True)
        for name in ('standin.exe', 'Debug.dll', 'HedgefireLanShim.dll'):
            shutil.copy2(self.folder / name, bare / name)
        self.tunnel()
        host, friend = self.game(0, bare), self.game(1, bare)
        self.assertEqual(host.expect(r'^library (\d)', 5)[1][1], '0')
        host.say('reply')
        friend.never('^from 127', 3)

    def test_a_datagram_and_its_answer_cross_the_tunnel(self):
        self.tunnel(one_way=0.07)
        host, friend = self.game(0), self.game(1)
        self.assertEqual(host.expect(r'^library (\d)', 5)[1][1], '1')
        host.say('reply')
        friend.expect(r'^log Hedgefire link - up', 10)
        host.expect(r'^log Hedgefire link - up', 10)
        host.say('reply')
        friend.expect(r'^from 127\.77\.2\.1:6112 seek_reply', 5)
        friend.say('flow 127.77.2.1 6')
        numbers = self.assertFlow(friend.expect('^flow', 15)[1])
        self.assertGreaterEqual(numbers['median'], 140)
        host.expect(r'^from 127\.77\.1\.1:6112 data', 1)

    def test_another_caller_keeps_the_plain_functions(self):
        self.tunnel()
        host, friend = self.game(0), self.game(1)
        host.say('reply')
        friend.expect(r'^log Hedgefire link - up', 10)
        friend.say('outside 127.77.2.1')
        friend.expect('^outside', 5)
        host.never(r'^from 127\.77\.1\.1:6112 seek$', 2)

    def test_a_library_cut_short_is_refused_without_a_dialog(self):
        broken = Path(tempfile.mkdtemp(prefix='hedgefire-net-broken-'))
        self.addCleanup(shutil.rmtree, broken, True)
        shutil.copytree(self.folder, broken, dirs_exist_ok=True)
        library = broken / 'Hedgefire' / 'HedgefireNet.dll'
        library.write_bytes(library.read_bytes()[:library.stat().st_size // 2])
        host = self.game(0, broken)
        self.assertEqual(host.expect(r'^library (\d)', 5)[1][1], '0')

    # When it dials ----------------------------------------------------------------------------

    def linked(self, tunnel_line: dict | None = None) -> tuple[Tunnel, Game, Game]:
        """A tunnel, a hosting game and a friend's game, linked."""
        tunnel = self.tunnel(**tunnel_line or {})
        host, friend = self.game(0), self.game(1)
        host.say('reply')
        friend.expect(r'^log Hedgefire link - up: 127\.77\.2\.1', 10)
        host.expect(r'^log Hedgefire link - up: 127\.77\.1\.1', 10)
        return tunnel, host, friend

    def test_only_a_host_dials(self):
        tunnel = self.tunnel()
        host, friend = self.game(0), self.game(1)
        for _ in range(4):
            host.say('seek')
            time.sleep(1)
        self.assertEqual(tunnel.attempts, [], 'a game in the menus dialled')
        began = time.monotonic()
        host.say('reply')
        friend.expect('^log Hedgefire link - up', 10)
        self.assertLess(tunnel.attempts[0] - began, 1)
        host.say('seek')
        time.sleep(0.3)
        tunnel.cut(0.5)
        host.expect('^log Hedgefire link - down', 5)
        time.sleep(8)
        self.assertEqual(len(tunnel.attempts), 1, 'a game back in the menus dialled again')

    def test_a_network_without_a_tunnel_stays_as_it_was(self):
        host, friend = self.game(0, network=True), self.game(1, network=True)
        host.say('reply')
        friend.expect(r'^from 127\.0\.0\.2:6112 seek_reply', 5)
        friend.say('flow 127.0.0.2 4')
        self.assertFlow(friend.expect('^flow ', 12)[1])
        self.assertEqual(host.lines('link - up') + friend.lines('link - up'), [])

    def test_a_tunnel_and_a_network_at_once(self):
        # As when the friend is on the same network, or on Tailscale: the game is heard both ways, and both ways play.
        self.tunnel()
        host, friend = self.game(0, network=True), self.game(1, network=True)
        host.say('reply')
        for game in (host, friend):
            game.expect('^log Hedgefire link - up', 10)
        friend.say('seek')  # as its list of games does every five seconds
        for friends_address in (r'127\.0\.0\.3', r'127\.77\.1\.1'):
            host.expect(rf'^from {friends_address}:6112 seek$', 5)
        for way in ('127.0.0.2', '127.77.2.1'):
            friend.say(f'flow {way} 4')
            self.assertFlow(friend.expect('^flow ', 12, since=time.monotonic())[1])

    def test_a_reply_in_parts_is_hosting_too(self):
        # With many options in the lobby the game's reply is longer than a datagram and goes out in parts.
        self.tunnel()
        host, friend = self.game(0), self.game(1)
        host.say('parts')
        friend.expect('^log Hedgefire link - up', 5)

    def test_a_friend_who_starts_later_appears_within_ten_seconds(self):
        tunnel = self.tunnel()
        host = self.game(0)
        host.say('reply')
        time.sleep(17)
        gaps = [later - earlier for earlier, later in itertools.pairwise(tunnel.attempts)]
        self.assertGreaterEqual(len(gaps), 2)
        self.assertTrue(all(7.5 <= gap <= 9.5 for gap in gaps), gaps)  # RustDesk repeats its message after ten quiet seconds
        self.assertEqual(len(host.lines('no game answers at its other end')), 1, host.text())
        began = time.monotonic()
        friend = self.game(1)
        linked, _ = friend.expect('^log Hedgefire link - up', 12)
        self.assertLess(linked - began, 10)

    def test_hosting_again_links_again(self):
        tunnel, host, friend = self.linked()
        host.say('seek')
        time.sleep(0.3)
        tunnel.cut(1)
        host.expect('^log Hedgefire link - down', 5)
        time.sleep(1.5)
        began = time.monotonic()
        host.say('reply')
        friend.expect(r'^log Hedgefire link - up: 127\.77\.2\.1', 3, began)
        host.expect(r'^log Hedgefire link - up: 127\.77\.1\.1', 3, began)

    def test_a_taken_port_is_dialled_and_asked_for_again(self):
        # The owner gave the tunnel the game's own number, as in the trial: RustDesk holds 6112 on the host's PC.
        tunnel = Tunnel(self.first + 5, self.first + 6)
        tunnel.__enter__()
        host, friend = self.game(0), self.game(1)
        host.expect('^log Hedgefire link - port 6112 is taken', 5)
        host.say('reply')
        host.expect(r'^log Hedgefire link - up: 127\.77\.1\.8', 10)
        friend.say('flow 127.77.2.1 4')
        self.assertFlow(friend.expect('^flow', 12)[1])
        tunnel.__exit__()
        host.expect('^log Hedgefire link - waiting for a tunnel on port 6112', 8)
        self.assertTrue(self.caller(host.listen).greet(5).read(1))

    # A bad line -------------------------------------------------------------------------------

    def test_a_bad_line_plays(self):
        _, _, friend = self.linked({'one_way': 0.14, 'jitter': 0.025, 'stall_every': 8, 'stall': 1.4})
        friend.say('flow 127.77.2.1 15')
        self.assertFlow(friend.expect('^flow', 25)[1], least=0.99)

    def test_a_line_cut_for_twelve_seconds_comes_back(self):
        tunnel, host, friend = self.linked({'one_way': 0.07})
        began = time.monotonic()
        tunnel.cut(12)
        host.expect(r'^log Hedgefire link - down: 127\.77\.1\.1', 3, began)
        again, _ = host.expect(r'^log Hedgefire link - up: 127\.77\.1\.1', 20, began)
        friend.expect(r'^log Hedgefire link - up: 127\.77\.2\.1', 20, began)
        self.assertGreater(again - began, 12)
        self.assertLess(again - began, 18.5)
        tries = [began, *(at for at in tunnel.attempts if at > began)]  # after one second, then three, then every five
        gaps = [later - earlier for earlier, later in itertools.pairwise(tries)]
        self.assertTrue(gaps[0] < 2.5 and gaps[1] < 4.5 and all(gap < 6.5 for gap in gaps), gaps)
        friend.say('flow 127.77.2.1 4')
        self.assertFlow(friend.expect('^flow', 12)[1])

    def test_a_silent_link_is_made_anew(self):
        tunnel, host, friend = self.linked()
        began = time.monotonic()
        tunnel.hold(True)
        for game in (host, friend):
            at, _ = game.expect('^log Hedgefire link - down: .* silent', 15, began)
            self.assertGreater(at - began, 9)
            self.assertLess(at - began, 13)
        tunnel.hold(False)
        host.expect(r'^log Hedgefire link - up: 127\.77\.1\.1', 8, began)

    def test_a_full_queue_drops_and_never_blocks(self):
        tunnel, host, friend = self.linked()
        tunnel.hold(True)
        time.sleep(0.3)
        friend.say('flood 127.77.2.1 4000')
        took = int(friend.expect(r'^flood took=(\d+)', 10)[1][1])
        self.assertLess(took, 2000, 'half a millisecond a datagram on a busy PC')
        told = friend.expect(r'^log Hedgefire link - down: .*?(\d+) sent, \d+ received, (\d+) dropped', 15)[1]
        self.assertGreater(int(told[2]), 0, told.string)
        self.assertEqual(int(told[1]) + int(told[2]), 4000, told.string)

    # Who is who -------------------------------------------------------------------------------

    def test_two_friends_have_their_own_addresses(self):
        self.tunnel(1)
        self.tunnel(2)
        host, one, two = self.game(0), self.game(1), self.game(2)
        host.say('reply')
        for number, friend in ((1, one), (2, two)):
            friend.expect(r'^log Hedgefire link - up: 127\.77\.2\.1', 10)
            host.expect(rf'^log Hedgefire link - up: 127\.77\.1\.{number}', 10)
        for friend in (one, two):
            friend.say('flow 127.77.2.1 5')
        for number, friend in ((1, one), (2, two)):
            self.assertFlow(friend.expect('^flow', 12)[1])
            host.expect(rf'^from 127\.77\.1\.{number}:6112 data', 1)

    def test_two_tunnels_to_one_friend_do_not_fight(self):
        # A row typed in the wrong friend's window, or an old one left there: two ports lead to one game.
        self.tunnel(1)
        self.tunnel(1, port=2)
        host, friend = self.game(0), self.game(1)
        host.say('reply')
        friend.expect('^log Hedgefire link - up', 10)
        time.sleep(3)
        settled = time.monotonic()
        friend.say('flow 127.77.2.1 12')  # long enough for the spare port to be tried again
        flow = friend.expect('^flow', 18)[1]
        self.assertEqual(friend.lines('link - down', settled) + host.lines('link - down', settled), [], f'{host.text()}\n\n{friend.text()}')
        self.assertFlow(flow)
        self.assertEqual(len(host.lines(r'port 612[12] leads to the same game as port 612[12]')), 1, host.text())

    def test_a_second_tunnel_never_takes_a_player_who_is_only_lost(self):
        # The engine waits three minutes for the address it knows; the other port would bring the same player as a stranger.
        tunnels = {'1': self.tunnel(1), '2': self.tunnel(1, port=2)}
        host, friend = self.game(0), self.game(1)
        host.say('reply')
        friend.expect('^log Hedgefire link - up', 10)
        time.sleep(3)
        played = host.lines(r'^log Hedgefire link - up: 127\.77\.1\.(\d)')[-1][1][1]
        began = time.monotonic()
        tunnels[played].cut(13)
        host.expect('^log Hedgefire link - down', 5, began)
        self.assertEqual(host.expect(r'^log Hedgefire link - up: 127\.77\.1\.(\d)', 25, began)[1][1], played, host.text())

    def test_a_tunnel_that_was_closed_gives_its_friend_to_the_other_port(self):
        # The owner deletes the row that was too many, and it was the one in use.
        ports = [self.first + 10, self.first + 11]
        tunnels = [Tunnel(port, self.first + 6) for port in ports]
        for tunnel in tunnels:
            tunnel.__enter__()
        host, friend = self.game(0), self.game(1)
        try:
            host.say('reply')
            friend.expect('^log Hedgefire link - up', 10)
            time.sleep(3)
            used = int(host.lines(r'^log Hedgefire link - up: 127\.77\.1\.(\d)')[-1][1][1])
            began = time.monotonic()
        finally:
            tunnels.pop(used - 1).__exit__()
        self.addCleanup(tunnels[0].__exit__)
        host.expect(rf'^log Hedgefire link - up: 127\.77\.1\.{3 - used},', 15, began)

    def test_a_restarted_friend_keeps_its_address(self):
        _, host, friend = self.linked()
        began = time.monotonic()
        friend.stop()
        host.expect('^log Hedgefire link - down', 5, began)
        again = self.game(1)
        host.expect(r'^log Hedgefire link - up: 127\.77\.1\.1', 12, began)
        again.expect(r'^log Hedgefire link - up: 127\.77\.2\.1', 2)
        again.say('flow 127.77.2.1 4')
        self.assertFlow(again.expect('^flow', 12)[1])

    def test_a_new_tunnel_of_the_same_game_takes_the_old_ones_place(self):
        friend = self.game(1)
        old = self.caller(friend.listen).greet(77)
        friend.expect(r'^log Hedgefire link - up: 127\.77\.2\.1', 5)
        other = self.caller(friend.listen).greet(78)
        friend.expect(r'^log Hedgefire link - up: 127\.77\.2\.2', 5)
        self.assertFalse(self.caller(friend.listen).greet(77).read(1), 'a second tunnel took the place of a live one')
        self.assertTrue(old.read(0.1))
        time.sleep(3)  # and not a word came from the old one: its tunnel is dead
        began = time.monotonic()
        new = self.caller(friend.listen).greet(77)
        friend.expect(r'^log Hedgefire link - up: 127\.77\.2\.1', 5, began)
        self.assertFalse(old.read(3), 'the first tunnel of the same game stayed')
        self.assertTrue(new.read(1.5) and other.read(1.5))

    def test_a_live_link_keeps_its_address_whoever_calls(self):
        friend = self.game(1)
        playing = self.caller(friend.listen).greet(300)
        friend.expect(r'^log Hedgefire link - up: 127\.77\.2\.1', 5)
        for number in range(301, 312):  # another game that is started again and again
            began = time.monotonic()
            passing = self.caller(friend.listen).greet(number)
            friend.expect('^log Hedgefire link - up', 5, began)
            passing.socket.close()
            friend.expect('^log Hedgefire link - down', 5, began)
        self.assertEqual(len(friend.lines(r'^log Hedgefire link - up: 127\.77\.2\.1,')), 1, friend.text())
        self.assertTrue(playing.read(1.5), 'the live link was closed for a new caller')

    def test_a_link_lost_a_moment_ago_keeps_its_address_too(self):
        friend = self.game(1)
        playing = self.caller(friend.listen).greet(400)
        friend.expect(r'^log Hedgefire link - up: 127\.77\.2\.1', 5)
        for number in range(401, 408):  # the other seven addresses have all been used since
            began = time.monotonic()
            passing = self.caller(friend.listen).greet(number)
            friend.expect('^log Hedgefire link - up', 5, began)
            passing.socket.close()
            friend.expect('^log Hedgefire link - down', 5, began)
        began = time.monotonic()
        playing.socket.close()
        friend.expect(r'^log Hedgefire link - down: 127\.77\.2\.1,', 5, began)
        self.caller(friend.listen).greet(500)
        taken = friend.expect(r'^log Hedgefire link - up: ([\d.]+)', 5, began)[1][1]
        self.assertNotEqual(taken, '127.77.2.1', 'a new game took the address of a match that waits for its player')
        began = time.monotonic()
        self.caller(friend.listen).greet(400)
        friend.expect(r'^log Hedgefire link - up: 127\.77\.2\.1,', 5, began)

    def test_the_ninth_caller_is_turned_away(self):
        friend = self.game(1)
        callers = [self.caller(friend.listen).greet(100 + number) for number in range(8)]
        friend.expect(r'^log Hedgefire link - up: 127\.77\.2\.8', 5)
        self.assertFalse(self.caller(friend.listen).greet(200).read(3), 'a ninth caller stayed')
        for caller in callers:
            self.assertTrue(caller.read(0.3))
        time.sleep(1.5)
        for caller in callers:
            self.assertTrue(caller.read(0.2))
            self.assertIn(b'', caller.frames(), 'a sign of life every second')

    # Who may speak ----------------------------------------------------------------------------

    def test_both_local_addresses_wait_and_no_other(self):
        friend = self.game(1)
        for number, host in enumerate(('127.0.0.1', '::1'), 1):
            self.assertTrue(self.caller(friend.listen, host).greet(number).read(0.5), host)
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as probe:
            probe.connect(('192.0.2.1', 9))  # sends nothing; tells which address this PC has on its network
            own = probe.getsockname()[0]
        self.assertFalse(own.startswith('127.'))
        with self.assertRaises(OSError, msg=f'{own} answers'):
            self.caller(friend.listen, own)

    def test_a_stranger_is_turned_away(self):
        friend = self.game(1)
        strangers = {'a browser': lambda c: c.socket.sendall(b'GET / HTTP/1.1\r\nHost: localhost\r\n\r\n'),
                     'random bytes': lambda c: c.socket.sendall(random_bytes(3000)),
                     'another link version': lambda c: c.greet(10, protocol=2, game=605).socket.sendall(c.frame(question(1))),
                     'too long a datagram': lambda c: c.greet(11).socket.sendall(struct.pack('<H', DATAGRAM_MOST + 1) + question(1) * 70)}
        for name, speak in strangers.items():
            with self.subTest(name):
                caller = self.caller(friend.listen)
                with contextlib.suppress(OSError):
                    speak(caller)
                self.assertFalse(caller.read(3), 'it was not turned away')
        self.assertEqual(friend.lines('^from 127'), [], friend.text())
        self.assertRegex(friend.text(), r'the other game \(2\.605\) speaks link version 2, this one \(2\.0\) version 1')

    def test_half_a_frame_waits_for_the_rest(self):
        friend = self.game(1)
        caller = self.caller(friend.listen).greet(12)
        for byte in caller.frame(question(7)):
            caller.socket.sendall(bytes([byte]))
            time.sleep(0.01)
        self.assertTrue(caller.read(1.5))
        answers = [frame for frame in caller.frames() if frame]
        self.assertEqual(len(answers), 1, answers)
        self.assertEqual(answers[0][11:12], b'A')
        self.assertEqual(answers[0][15:19], struct.pack('<I', 7))


def random_bytes(count: int) -> bytes:
    return random.Random(count).randbytes(count)


if __name__ == '__main__':
    unittest.main()
