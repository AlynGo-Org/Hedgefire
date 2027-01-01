"""The LAN match of run-runtime-test.py --lan: two copies of the game on this PC meet in the LAN lobby and play.

    tunnel   the copies cannot hear each other but through Hedgefire's link layer and a stand-in for RustDesk's tunnel
             (tunnel_standin.py); after a minute the line is cut for a while (docs/rustdesk-play.md, "Verification")
    plain    no tunnel: they hear each other as two PCs on one network do, and the link layer only stands by

With --stonewall the two hold the town of Hedgefire's Stonewall with a computer teammate, through the scene tests/runtime/lan/stonewall.scar;
with --stonewall leave the guest's game is closed in the middle of the match, and the host's goes on without him (stonewall_leave.scar);
with --stonewall lobby they only change sides in the lobby, for pictures of both machines.

With --options the host sets every option of Hedgefire's in the ordinary lobby, and the two play the case lobby_options_match; the host's recording of it is
kept, and run-runtime-test.py plays it back.

With --other-release the guest has one script more than the host, as a release of another day would, and must be turned away.

Each copy has ports and a documents folder of its own from a test-only library (tests/net/shim.c), which stands first in
the imports of a copy of the deployed executable; Hedgefire's own files are the deployed ones. The lobby is driven by
clicks and characters posted into the two windows, never by the mouse or the keyboard, and each step waits for the game's
own log line. Documentation: docs/runtime-testing.md.
"""
from __future__ import annotations

import contextlib
import os
import re
import shutil
import socket
import subprocess
import tempfile
import time
from collections.abc import Callable
from itertools import zip_longest
from pathlib import Path

from branding import LAN_TEST_EXECUTABLE
from lobby_layout import choose_point, read_layout
from play_window import write_size
from tunnel_standin import Tunnel
from window_input import post_click, post_key, post_text
from zig_build import compile_c
from places import GAME, KIT, TOOLS

SHIM_SOURCE = KIT / 'tests' / 'net' / 'shim.c'
SHIM, SHIM_SYMBOL = 'HedgefireLanShim.dll', 'HedgefireLanShim'
ENGINE_PYTHON = TOOLS / 'engine-venv' / 'Scripts' / 'python.exe'
# A notebook gives the game its NVIDIA card by the executable's name and a renamed copy the processor's graphics, whose window stayed black on
# 2026-12-26; a copy that imports NVIDIA's own library gets the card too.
NVIDIA = Path(os.environ.get('SystemRoot', r'C:\Windows')) / 'SysWOW64' / 'nvapi.dll'
RUNTIME = KIT / 'tests' / 'runtime'

# Ports of the tests alone: the player's own RustDesk may hold 6112 and 6121 to 6127 with a real tunnel to a friend.
# Each copy has a local address of its own (HF_LAN_PC): Windows' firewall never asks about the test's executable, and no
# broadcast leaves this PC. With one UDP port for both they are two PCs on one network, which the plain match needs. By itself
# the game does not let two copies on one address meet: the second cannot open the port for broadcasts and then sends none.
HOST = {'HF_LAN_PC': '1', 'HF_LAN_UDP': '20901', 'HF_LAN_LISTEN': '20902', 'HF_LAN_DIAL': '20910'}
GUEST = {'HF_LAN_PC': '2', 'HF_LAN_UDP': '20903', 'HF_LAN_LISTEN': '20904', 'HF_LAN_DIAL': '20920'}
ON_A_NETWORK = [HOST, GUEST | {'HF_LAN_UDP': HOST['HF_LAN_UDP']}]
PORT_BLOCKS = 6  # how many hundreds of ports are tried, from these on
ONE_WAY, JITTER = 0.071, 0.01  # RustDesk's tunnel through the owner's server, measured on 2026-12-25: 142 ms there and back

ARGUMENTS = ['-mod', 'Hedgefire', '-dev', '-window', '-nomovies', '-forceactive', '-nosound', '-multiple_instances', '-hedgefire_speed', '1']
WINDOW = {'width': 1280, 'height': 712}
# What a copy needs of the player's profile: the settings, the name, and the activation, without which the game locks
# Multiplayer. Copied inside this PC for the run and removed with it.
PROFILE_PARTS = ('Cache', 'configuration.lua', 'Local.ini', 'playercfg.lua', 'playername-UTF16.txt')

# Where the lobby has its buttons, as fractions of the client area (captures of the trial of 2026-12-25, 1600 x 890 pixels).
CONTINUE = (0.49961, 0.58410)       # the disc prompt's, over the main menu
LAN = (0.746, 0.6517)               # the main menu's way to the LAN games
CREATE = (0.406, 0.952)
CREATE_NAMED = (0.502, 0.7416)      # Create in the dialog that asks for the game's name
FIRST_GAME = (0.3586, 0.240)        # the first row of the list
FORWARD = (0.746, 0.952)            # Join in the list, Ready and Start in the lobby
GAME_NAME = 'LANTEST'
# Stonewall: the main menu's way to the Operations' list, the type of game in that dialog, its name field, a free place of the lobby and the
# computer for it.
OPERATIONS = (0.748, 0.586)
GAME_TYPES, STONEWALL_GAME, NAME_FIELD = (0.615, 0.4749), (0.4417, 0.545), (0.503, 0.5535)
FREE_PLACE, ADD_COMPUTER = (0.35, 0.3754), (0.396, 0.435)
# The change of sides and back (--stonewall lobby): the third place with an Expert, the button, and the fourth place of the lower side with its menu's Hard.
THIRD_PLACE, ADD_EXPERT, SIDES = (0.35, 0.3354), (0.396, 0.4352), (0.5283, 0.1654)
ADD_NORMAL = (0.396, 0.395)         # the same menu's Normal: the computer of --weapon-delivery, in an ordinary lobby
LOWER_FOURTH, MAKE_HARD = (0.35, 0.597), (0.396, 0.700)
# --options: the item the host chooses in each dropdown, none the default: 750 points, 150 men, double income, infantry only, 100 soldiers in reserve, no Company
# Commanders. The case lobby_options_match knows them (CHOSEN).
CHOICES = {'cboOption2': 3, 'cboOption3': 2, 'cboOption4': 3, 'cboOption5': 2, 'cboOption6': 2, 'cboOption7': 2}

MENU_READY = r'OnConnect: connect failure'  # the old online service has given up, and the menu takes clicks
CLOSING_SECONDS = 180
AT_THE_MENU, AT_THE_LIST = r'Activating screen: FE_mm_01', r'Activating screen: OnlineSelectGame'
HOSTING = r'starting LAN hosting'
JOINED = r'Client accepted Peer 1 .*routes = WINaddr:([\d.]+)'
STARTING = r'OnMatchEvent: event type 6'
LOADED = r'GAME -- Loading completed'
APART = r'simulation is out of sync'  # the engine ends the match, and its scene never comes to an end

FULL_PACE, LEAST_PACE = 8, 7.5      # simulation frames a second
PLAY_SECONDS, CUT_SECONDS, AFTER_SECONDS = 60, 20, 30
PLAIN_SECONDS = 30
STONEWALL = ('whole', 'leave', 'lobby')  # the runner's --stonewall
# The scene both clients play, relative to tests/runtime.
SCENES = {None: 'lan/pace', 'whole': 'lan/stonewall', 'leave': 'lan/stonewall_leave', 'lobby': 'lan/stonewall',
          'options': 'cases/lobby_options_match', 'other-release': 'lan/pace', 'weapon-delivery': 'lan/weapon_delivery'}
OTHER_SCRIPT = 'hedgefire_of_another_release.scar'  # --other-release: what the guest alone has in his own Data\scar, which the game reads with the mod's
JOIN_SECONDS = 45  # how long that guest keeps trying
# What a game tells the others of its release (docs/release.md, "Who may join whom"), as it writes it at its start.
FINGERPRINT = r'CRC & Version Info : \w+:(\w+):'
SCENE_SECONDS = 1500                # the longest the Stonewall scene may take
LEAVE_SECONDS = 420                 # and what follows the end of the guest's game: the engine waits 180 s for him (game-options.md)
OPTIONS_SECONDS, CLOSE_SECONDS = 600, 60  # the longest the case of --options may take, and its host's game to close by itself after it
TOLD, NOT_TOLD = ('info|', 'pass|', 'fail|', 'done|'), ('info|harness', 'info|speed')  # the lines of a scene that every copy must tell alike
RECORDING = 'host.rec'
VK_RETURN, VK_SNAPSHOT = 0x0D, 0x2C


class Failed(RuntimeError):
    """A step of the match that did not come about."""


def is_free(kind: socket.SocketKind, address: str, port: int) -> bool:
    with socket.socket(socket.AF_INET, kind) as trial, contextlib.suppress(OSError):
        trial.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        trial.bind((address, port))
        return True
    return False


def on_free_ports(settings: list[dict[str, str]]) -> list[dict[str, str]]:
    """The copies' settings on ports that nobody holds. A game that was closed can keep its own for a while, and the next guest then hears nothing
    (2026-12-26); once Windows never let go of a dead one (2026-12-27). So the next hundred is taken when one of these is held."""
    for step in range(0, 100 * PORT_BLOCKS, 100):
        moved = [own | {name: str(int(own[name]) + step) for name in ('HF_LAN_UDP', 'HF_LAN_LISTEN', 'HF_LAN_DIAL')} for own in settings]
        if all(is_free(socket.SOCK_DGRAM, f'127.0.0.{1 + int(own["HF_LAN_PC"])}', int(own['HF_LAN_UDP'])) and is_free(socket.SOCK_STREAM, '', int(own['HF_LAN_LISTEN']))
               for own in moved):
            return moved
    raise RuntimeError(f'every port of the LAN test from {settings[0]["HF_LAN_UDP"]} on is held by another program')


def refuse_foreign(path: Path, first_line: str | None = None) -> None:
    """A file of that name that this tool did not write stays where it is, and the run does not start."""
    if path.exists() and not (first_line and path.read_text(encoding='utf-8', errors='replace').startswith(first_line)):
        raise RuntimeError(f'{path.name} in the game folder belongs to someone else; move it away first.')


def make_test_copy(executable: Path, target: Path) -> None:
    """A copy of the game's executable that keeps apart from the player's game: the shim beside it stands first in its imports, and NVIDIA's own library after it."""
    compile_c([SHIM_SOURCE], target.with_name(SHIM))
    card = [NVIDIA.name, 'nvapi_QueryInterface'] if NVIDIA.is_file() else []
    subprocess.run([ENGINE_PYTHON, KIT / 'scripts' / 'lan_test_executable.py', executable, target, SHIM, SHIM_SYMBOL, *card], check=True)


def copy_profile(profile: Path, documents: Path) -> Path:
    """The parts of the player's profile a copy needs, in a documents folder of its own. Returns the profile there."""
    target = documents / 'My Games' / 'Company of Heroes'
    target.mkdir(parents=True)
    for part in PROFILE_PARTS:
        source = profile / part
        if source.is_dir():
            shutil.copytree(source, target / part)
        elif source.is_file():
            shutil.copy2(source, target / part)
    return target


class MatchFiles:
    """What the match needs beside the deployed game, present for one run only: in the game folder the test copy of the
    executable, the shim and the harness's bootstrap; in the user's temporary folder a documents folder per copy. The paths
    there are short: a data path longer than 260 characters overflows a buffer of the stock engine."""

    def __init__(self, profile: Path, executable: Path, scene: str | None = None):
        self.profile, self.executable, self.scene = profile, executable, scene
        self.bootstrap = GAME / 'localexec.lua'
        self.own = [GAME / LAN_TEST_EXECUTABLE, GAME / SHIM]
        self.root = Path(tempfile.gettempdir()) / 'hf-lan'

    def documents(self, name: str) -> Path:
        return self.root / name

    def __enter__(self) -> 'MatchFiles':
        source = RUNTIME / 'localexec.lua'
        refuse_foreign(self.bootstrap, source.read_text(encoding='utf-8').splitlines()[0])
        try:
            self.remove()  # what a killed run left
            shutil.copy2(source, self.bootstrap)
            make_test_copy(self.executable, self.own[0])
            for name in ('host', 'guest'):
                self.prepare_documents(self.documents(name))
            if self.scene == 'other-release':
                other = self.documents('guest') / 'My Games' / 'Company of Heroes' / 'Hedgefire' / 'Data' / 'scar' / OTHER_SCRIPT
                other.write_text('-- A script that the host does not have (scripts/lan_match.py, --other-release).\n', encoding='utf-8')
        except BaseException:
            self.remove()
            raise
        return self

    def __exit__(self, *_exc) -> None:
        self.remove()

    def remove(self) -> None:
        for path in (self.bootstrap, *self.own):
            path.unlink(missing_ok=True)
        shutil.rmtree(self.root, ignore_errors=True)

    def prepare_documents(self, documents: Path) -> None:
        target = copy_profile(self.profile, documents)
        write_size(target / 'configuration.lua', WINDOW)
        scar = target / 'Hedgefire' / 'Data' / 'scar' / 'hedgefire_runtime'
        scar.mkdir(parents=True)
        shutil.copy2(RUNTIME / 'harness.scar', scar / 'harness.scar')
        shutil.copy2(RUNTIME / f'{SCENES[self.scene]}.scar', scar / 'case.scar')


def scene_line(token: str) -> re.Pattern[str]:
    """A line of a scene in a copy's log: what it tells, or what it asks this test to do in the copy's window."""
    return re.compile(rf'Hedgefire-TEST\|{token}\|((?:info|pass|fail|done|click|capture)\|[^\r\n]*)')


class Copy:
    """One of the two games: its process, its own logs, its window."""

    def __init__(self, name: str, files: MatchFiles, run_dir: Path, settings: dict[str, str], token: str, sound: bool = False):
        self.name, self.run_dir = name, run_dir
        documents = files.documents(name)
        arguments = [argument for argument in ARGUMENTS if not (sound and argument == '-nosound')]
        self.logs = documents / 'My Games' / 'Company of Heroes' / 'LogFiles'
        environment = dict(os.environ, **settings, HF_LAN_DOCS=str(documents), HF_LAN_DATAGRAMS=str(run_dir / f'{name}-broadcasts.txt'))
        self.clock: list[tuple[float, float]] = []  # (wall second, game second), as the lines appeared
        self.clock_line = re.compile(rf'Hedgefire-TEST\|{token}\|clock\|([\d.]+)')
        self.scene_line = scene_line(token)
        self.answered = 0  # how many of the scene's clicks and pictures this window has had
        self.process = subprocess.Popen([GAME / LAN_TEST_EXECUTABLE, *arguments, '-hedgefire_test', token], cwd=GAME, env=environment)

    def log(self, kind: str = 'warnings') -> str:
        found = sorted(self.logs.glob(f'{kind}.*.txt'))
        return found[-1].read_text(encoding='latin-1') if found else ''

    def read_clock(self) -> None:
        times = [float(text) for text in self.clock_line.findall(self.log('scarlog'))]
        now = time.monotonic()
        self.clock += [(now, second) for second in times[len(self.clock):]]

    def scene_lines(self) -> list[str]:
        return self.scene_line.findall(self.log('scarlog'))

    def told(self) -> list[str]:
        return told(self.scene_lines())

    def do_requests(self) -> None:
        """Post the clicks and take the pictures that the scene asked for in this copy's log."""
        asked = [line.split('|') for line in self.scene_lines() if line.startswith(('click|', 'capture|'))]
        for kind, what in asked[self.answered:]:
            if kind == 'click':
                fx, fy = what.split(',')
                self.click((float(fx), float(fy)))
            else:
                self.picture(what.replace(' ', '-'))
        self.answered = len(asked)

    def alive(self) -> None:
        if self.process.poll() is not None:
            raise Failed(f"the {self.name}'s game ended by itself (exit code {self.process.returncode & 0xFFFFFFFF:#x})")

    def click(self, place: tuple[float, float]) -> None:
        post_click(self.process.pid, *place)

    def picture(self, tag: str) -> None:
        """The game's own picture of itself, by its Print Screen key: on 2026-12-26 the windows of these copies stayed black on the
        screen while the games drew and played."""
        folder = self.logs.parent / 'screenshots'
        found = lambda: set(folder.glob('*')) if folder.is_dir() else set()
        before = found()
        with contextlib.suppress(OSError, RuntimeError):  # a picture is for the eye; a missing one fails nothing
            post_key(self.process.pid, VK_SNAPSHOT)
            for _ in range(12):
                time.sleep(0.25)
                for new in found() - before:
                    time.sleep(0.5)  # until it is written whole
                    shutil.copy2(new, self.run_dir / 'screens' / f'{tag}-{self.name}{new.suffix}')
                    return

    def stop(self) -> None:
        stop_all([self])


def stop_all(copies: list[Copy]) -> None:
    """Every copy is told to end before one is waited for: on a busy PC the first took more than a minute, and the other stayed open."""
    for copy in copies:
        if copy.process.poll() is None:
            copy.process.kill()
    for copy in copies:
        copy.process.wait(CLOSING_SECONDS)


def pace(clock: list[tuple[float, float]], since: float) -> float:
    """Simulation frames a second from the clock lines seen after `since`; 0 when fewer than two came."""
    seen = [entry for entry in clock if entry[0] >= since]
    if len(seen) < 2 or seen[-1][0] == seen[0][0]:
        return 0.0
    return FULL_PACE * (seen[-1][1] - seen[0][1]) / (seen[-1][0] - seen[0][0])


def told(lines: list[str]) -> list[str]:
    """What a scene says of the match itself, which every copy and a playback must say alike."""
    return [line for line in lines if line.startswith(TOLD) and not line.startswith(NOT_TOLD)]


def difference(one: list[str], other: list[str]) -> str:
    """Where two such lists part, or how many lines they share."""
    return next((f'{first} / {second}' for first, second in zip_longest(one, other, fillvalue='nothing') if first != second), f'{len(one)} lines')


class Match:
    """The steps of one match, their seconds and what was checked."""

    def __init__(self, copies: list[Copy], scene: str | None = None):
        self.copies, self.scene, self.stonewall = copies, scene, scene in STONEWALL
        self.host, self.guest = copies
        self.began = time.monotonic()
        self.steps: list[list] = []
        self.checks: list[dict] = []

    def step(self, text: str) -> None:
        self.steps.append([round(time.monotonic() - self.began, 1), text])
        print(f'{self.steps[-1][0]:7.1f} s  {text}', flush=True)

    def check(self, name: str, ok: bool, detail: str) -> None:
        self.checks.append({'name': name, 'ok': ok, 'detail': detail})
        print(f"{'pass' if ok else 'FAIL'}: {name} ({detail})", flush=True)

    def pause(self, seconds: float) -> None:
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            for copy in self.copies:
                copy.alive()
                copy.read_clock()
                if self.scene:
                    copy.do_requests()
            time.sleep(0.25)

    def until(self, copy: Copy, pattern: str, seconds: float, act: Callable[[], None] | None = None, every: float = 10) -> re.Match:
        """Wait for a line in the copy's log; `act` is done at once and again every `every` seconds until it comes, for a
        click that arrives while the menu is still busy is lost."""
        end, again = time.monotonic() + seconds, 0.0
        while time.monotonic() < end:
            found = re.search(pattern, copy.log())
            if found:
                return found
            if act and time.monotonic() >= again:
                act()
                again = time.monotonic() + every
            self.pause(0.5)
        raise Failed(f"the {copy.name}'s log never said {pattern!r} ({seconds:.0f} s)")

    def pictures(self, tag: str) -> None:
        for copy in self.copies:
            copy.picture(tag)

    # The way into the match ------------------------------------------------------------------

    def host_a_game(self) -> None:
        """Both to the LAN list, and the host makes a game."""
        for copy in self.copies:
            self.until(copy, MENU_READY, 300)
        self.pause(10)
        # Each until the game says that it is there: on a busy PC one of the two lost its click (2026-12-31).
        for place, there, wait in ((CONTINUE, AT_THE_MENU, 6), (OPERATIONS if self.stonewall else LAN, AT_THE_LIST, 8)):
            for copy in self.copies:
                self.until(copy, there, 90, lambda copy=copy, place=place: copy.click(place), every=10)
            self.pause(wait)
        self.pictures('list')
        self.step('both are in the list of games')

        def create() -> None:
            self.host.click(CREATE)
            self.pause(4)
            if self.stonewall:
                for place, wait in ((GAME_TYPES, 2), (STONEWALL_GAME, 1.5), (NAME_FIELD, 0.5)):
                    self.host.click(place)
                    self.pause(wait)
            post_text(self.host.process.pid, GAME_NAME)
            self.pause(1.5)
            self.host.click(CREATE_NAMED)
        self.until(self.host, HOSTING, 90, create, every=15)
        self.step('the host made a game')
        self.pause(6)

    def ask_to_join(self) -> None:
        self.guest.click(FIRST_GAME)
        self.pause(1.5)
        self.guest.click(FORWARD)

    def meet(self) -> str:
        """The host makes a game and the guest joins it. Returns the address the guest joined at."""
        self.host_a_game()
        address = self.until(self.guest, JOINED, 60, self.ask_to_join)[1]
        self.step(f'the guest joined at {address}')
        self.pause(6)
        computer = (FREE_PLACE, ADD_COMPUTER) if self.stonewall else (THIRD_PLACE, ADD_NORMAL) if self.scene == 'weapon-delivery' else ()
        for place in computer:
            self.host.click(place)
            self.pause(3)
        if computer:
            self.step('a computer has the free place')
        self.pictures('lobby')
        if self.scene == 'options':
            self.choose_options()
        return address

    def turn_away(self) -> None:
        """The guest tries to join, and must not get in: his list leaves out a game of another release ("0 games listed, 1 filtered", as the picture shows)."""
        self.host_a_game()
        try:
            self.until(self.guest, JOINED, JOIN_SECONDS, self.ask_to_join)
            joined = True
        except Failed:
            joined = False
        self.pictures('join')
        prints = [found[1] if (found := re.search(FINGERPRINT, copy.log())) else 'none' for copy in self.copies]
        self.check('the two releases have different fingerprints', len(set(prints)) == 2 and 'none' not in prints, ' and '.join(prints))
        self.check('a guest of another release does not get in', not joined, 'he joined' if joined else f'he tried for {JOIN_SECONDS} s')

    def choose_options(self) -> None:
        """The host sets every option of Hedgefire's; the pictures show what each of the two sees of them."""
        arrows = {row['widget']: tuple(row['arrow']) for row in read_layout()['dropdowns']}
        for widget, item in CHOICES.items():
            for place in (arrows[widget], choose_point(arrows[widget], item)):
                self.host.click(place)
                self.pause(1.5)
        self.step('the host has set the options')
        self.pictures('options')

    def begin(self) -> None:
        self.guest.click(FORWARD)
        self.pause(2)
        self.until(self.host, STARTING, 60, lambda: self.host.click(FORWARD))
        self.step('the match starts')
        for copy in self.copies:
            self.until(copy, LOADED, 300)
        self.step('both have loaded')
        self.pause(5)

    def play(self, seconds: float, what: str) -> None:
        """Play on, and check the pace of both copies."""
        since = time.monotonic()
        self.pause(seconds)
        for copy in self.copies:
            frames = pace(copy.clock, since)
            self.check(f"the {copy.name}'s pace {what}", frames >= LEAST_PACE, f'{frames:.1f} of {FULL_PACE} frames a second')
        self.pictures(what.replace(' ', '-'))

    def start_scene(self) -> None:
        """The map's description is passed by a key, then the scene speaks in both logs."""
        since = time.monotonic()
        for copy in self.copies:
            while not copy.scene_lines():
                if time.monotonic() - since > 120:
                    raise Failed(f"the scene never began in the {copy.name}'s game")
                for one in self.copies:
                    post_key(one.process.pid, VK_RETURN)
                self.pause(8)
        self.step('the scene begins')

    def check_scene(self, copy: Copy) -> None:
        lines = copy.scene_lines()
        failed = [line for line in lines if line.startswith('fail|')]
        self.check(f"the scene in the {copy.name}'s game", not failed, failed[0] if failed else f"{sum(line.startswith('pass|') for line in lines)} checks passed")

    def play_scene(self) -> None:
        """Run the scene to its end in both copies and compare their match reports."""
        self.start_scene()
        began, told = time.monotonic(), 0
        while not all(any(line.startswith('done|') for line in copy.scene_lines()) for copy in self.copies):
            if time.monotonic() - began > SCENE_SECONDS:
                raise Failed(f'the scene did not end within {SCENE_SECONDS} s')
            if any(re.search(APART, copy.log()) for copy in self.copies):
                raise Failed('the two games fell out of step')
            self.pause(2)
            if time.monotonic() - began > 60 * (told + 1):
                told += 1
                self.pictures(f'minute-{told}')
        self.pictures('end')
        for copy in self.copies:
            self.check_scene(copy)
            self.step(f"the {copy.name}'s pace: {pace(copy.clock, began):.1f} of {FULL_PACE} frames a second")
        self.compare()

    def compare(self) -> None:
        one, other = (copy.told() for copy in self.copies)
        self.check('both machines tell the same', one == other, difference(one, other))

    def play_options(self) -> None:
        """The case of --options to its end in both copies. The host's game then closes by itself, which writes its recording."""
        began = time.monotonic()
        while not all(any(line.startswith('done|') for line in copy.scene_lines()) for copy in self.copies):
            if time.monotonic() - began > OPTIONS_SECONDS:
                raise Failed(f'the case did not end within {OPTIONS_SECONDS} s')
            self.pause(0.5)
        for copy in self.copies:
            self.check_scene(copy)
            self.step(f"the {copy.name}'s pace: {pace(copy.clock, began):.1f} of {FULL_PACE} frames a second")
        self.compare()
        ended = time.monotonic()
        while self.host.process.poll() is None:
            if time.monotonic() - ended > CLOSE_SECONDS:
                raise Failed("the host's game did not close by itself")
            time.sleep(0.5)
        shutil.copy2(self.host.logs.parent / 'playback' / 'temp.rec', self.host.run_dir / RECORDING)
        self.step("the host's recording is kept")

    def play_leave(self) -> None:
        """The guest's game ends in the middle of the match; the host's goes on with the computer in his place."""
        self.start_scene()
        since = time.monotonic()
        while not all(any(line.startswith('info|ready') for line in copy.scene_lines()) for copy in self.copies):
            if time.monotonic() - since > 120:
                raise Failed('the scene never said that it is ready')
            self.pause(0.5)
        self.guest.stop()
        self.copies = [self.host]  # nobody looks at the closed one any more
        self.step("the guest's game is closed")
        closed = time.monotonic()
        while not any(line.startswith('done|') for line in self.host.scene_lines()):
            if time.monotonic() - closed > LEAVE_SECONDS:
                raise Failed(f"the host's scene did not end within {LEAVE_SECONDS} s of the guest's going")
            self.pause(1)
        self.pictures('end')
        self.step("the host's scene ends")
        self.check_scene(self.host)

    def play_lobby(self) -> None:
        """Two people and two computers change sides, one computer gets another level there, and all change back: pictures of both machines at each state,
        for the eye (the owner found the computers' menus mixed up after a change, 2026-12-26)."""
        for name, places in (('two computers', (THIRD_PLACE, ADD_EXPERT)), ('sides changed', (SIDES,)), ('another level', (LOWER_FOURTH, MAKE_HARD)), ('changed back', (SIDES,))):
            for place in places:
                self.host.click(place)
                self.pause(3)
            self.step(name)
            self.pictures(name.replace(' ', '-'))

    def cut(self, tunnel: Tunnel) -> None:
        """The internet goes for CUT_SECONDS; the match waits and goes on."""
        tunnel.cut(CUT_SECONDS)
        self.step(f'the line is cut for {CUT_SECONDS} s')
        self.pause(CUT_SECONDS / 2)
        self.pictures('cut')
        self.pause(CUT_SECONDS / 2)
        back = time.monotonic()
        while pace(self.host.clock, back) == 0:
            if time.monotonic() - back > 30:
                raise Failed('the match did not go on after the cut')
            self.pause(0.5)
        self.step('the match goes on')
        self.pause(3)


def play(mode: str, files: MatchFiles, run_dir: Path, token: str, sync_errors: re.Pattern[str], scene: str | None = None, sound: bool = False) -> dict:
    """One match in the given mode; what happened, and whether it passed. With `sound` both games play theirs, and no unit that speaks may lack its voice."""
    if mode == 'plain':
        settings, line = on_free_ports(ON_A_NETWORK), contextlib.nullcontext()
    else:
        settings = on_free_ports([HOST, GUEST])
        line = Tunnel(int(settings[0]['HF_LAN_DIAL']), int(settings[1]['HF_LAN_LISTEN']), ONE_WAY, JITTER)
    failure = None
    copies: list[Copy] = []
    with line as tunnel:
        try:
            for name, own in zip(('host', 'guest'), settings, strict=True):
                copies.append(Copy(name, files, run_dir, own, token, sound))
                time.sleep(4)
            match = Match(copies, scene)
            if scene == 'other-release':
                match.turn_away()
            else:
                address = match.meet()
                match.check('the way the guest came', address.startswith('127.77.') == (mode == 'tunnel'), address)
                if scene != 'lobby':
                    match.begin()
            if scene == 'lobby':
                match.play_lobby()
            elif scene == 'leave':
                match.play_leave()
            elif scene == 'options':
                match.play_options()
            elif scene in ('whole', 'weapon-delivery'):
                match.play_scene()
            elif scene is None and mode == 'tunnel':
                match.play(PLAY_SECONDS, 'before the cut')
                match.cut(tunnel)
                match.play(AFTER_SECONDS, 'after the cut')
            elif scene is None:
                match.play(PLAIN_SECONDS, 'on the network')
        except (Failed, OSError) as error:
            failure = str(error)
            for copy in copies:
                copy.picture('failed')
        finally:
            stop_all(copies)
    if len(copies) < 2:
        raise RuntimeError(failure or 'the copies did not start')
    for copy in copies:
        wrong = [text.strip() for text in sync_errors.findall(copy.log())]
        match.check(f"no sync error in the {copy.name}'s log", not wrong, wrong[0] if wrong else 'none')
        if sound:
            mute = sorted(set(re.findall(r'Missing character code[^\r\n]*', copy.log())))
            match.check(f'every unit that spoke in the {copy.name}\'s game has its voice', not mute, mute[0] if mute else 'none lacks one')
        for path in copy.logs.glob('*.txt'):
            shutil.copy2(path, run_dir / 'logs' / f'{copy.name}-{path.name}')
    return {'mode': mode, 'scene': scene, 'failure': failure, 'passed': failure is None and all(check['ok'] for check in match.checks),
            'steps': match.steps, 'checks': match.checks, 'told': match.host.told() if scene == 'options' else [],
            'links': {copy.name: re.findall(r'.*Hedgefire link - .*', copy.log()) for copy in copies},
            'pings': {copy.name: re.findall(r'127\.77\.[\d.]+:6112; \(ping=(\d+)ms\)', copy.log()) for copy in copies}}
