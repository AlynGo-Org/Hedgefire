"""Run one in-game runtime test of Hedgefire without user input.

Starts Company of Heroes in a window with a scripted front end (WorldBuilder's launcher format,
-init) that opens a skirmish directly. For the run only, the SCAR harness and the test case go
into the mod's profile data folder, and a small localexec.lua bootstrap in the game folder loads
them at mission start. The case sets up the scene, checks the result in the simulation, prints
Hedgefire-TEST lines (SCAR print goes to the session's scarlog) and quits the game. This script
then reads the session logs and reports. A fatal SCAR or AI error, which pauses the game's scripts
without ending the game, closes the game at once and fails the run.

    python scripts/run-runtime-test.py smoke
    python scripts/run-runtime-test.py garrison_repair
    python scripts/run-runtime-test.py --boots 20     start-up check: boot 20 times, count crashes
    python scripts/run-runtime-test.py --play garrison_repair_us   a prepared skirmish for a person to play
    python scripts/run-runtime-test.py --frontend-screens 4,12,30 [--movies]   screenshots of the real front end
    python scripts/run-runtime-test.py --lobby        the skirmish lobby, every dropdown opened by posted clicks
    python scripts/run-runtime-test.py --lan tunnel   a LAN match between two copies on this PC (lan_match.py)
    python scripts/run-runtime-test.py --lan plain --stonewall   the same in Stonewall, with a computer teammate
    python scripts/run-runtime-test.py --lan plain --stonewall leave   and the guest's game is closed in the middle of it
    python scripts/run-runtime-test.py --lan plain --stonewall lobby   only the lobby: the sides changed and changed back, pictures of both machines
    python scripts/run-runtime-test.py smoke --game local/releases/1.1.0/game   any of these in a release's own game folder (release_game.py)
    python scripts/run-runtime-test.py smoke --game DIR --apart 2   and beside other runs, each with a number and a game folder of its own (release_tests.py)

Documentation: docs/runtime-testing.md. Artifacts: local/runs/<run id>/ (not tracked).
"""
from __future__ import annotations

import argparse
import contextlib
import ctypes
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import lan_match
from branding import GAME_EXECUTABLES, ended_games, game_running
from lobby_layout import choose_point, read_layout
from movie_check import movie_matcher
from play_window import PlayWindow, centre, restore_size
import release_game
from window_capture import capture, changed_pixels, main_window
from window_input import post_click, post_key
from places import GAME, KIT, RUNS, SOURCE

RUNTIME = KIT / 'tests' / 'runtime'
CASES = RUNTIME / 'cases'
PROBES = RUNTIME / 'probes'  # one-off questions to the engine, kept for how they were asked
# Prepared scenes for a person to test by hand: same front end and bootstrap, the player's own
# settings but never full screen (play_window.py), and nothing quits on its own. -forceactive: the
# engine draws nothing in a window without the focus, so a scene opened behind another one stays black.
SCENES = RUNTIME / 'play'
PLAY_ARGS = ['-mod', 'Hedgefire', '-dev', '-window', '-nomovies', '-forceactive']
# The player's own window size while a scene runs in its window (play_window.py).
DISPLAY_RECORD = RUNS / 'display-settings.json'
# The signature of the files manage.py check last found right (deployment_ok).
CHECKED = RUNS / 'deployment-checked.json'
BOOTSTRAP = GAME / 'localexec.lua'
BOOTSTRAP_HEADER = '-- Hedgefire runtime test bootstrap.'
# The scripted front end for one run, also in the game folder: the command line stays short.
LAUNCHER = GAME / 'hedgefire_launch.lua'
LAUNCHER_HEADER = '-- Scripted front end for runtime tests'
# The start-up check's front end quits before any game; a clean start then exits with this code.
BOOT_LAUNCHER = RUNTIME / 'boot.lua'
BOOT_EXIT_CODE = 3
GAME_ARGS = ['-mod', 'Hedgefire', '-dev', '-window', '-nomovies', '-forceactive', '-nosound']
# The front-end check runs the game's own front end (no scripted launcher); -nomovies is added
# unless the check is about the intro movies.
FRONTEND_ARGS = ['-mod', 'Hedgefire', '-dev', '-window', '-forceactive', '-nosound']
# With --mod: the original game, which starts from the same executable without -mod.
STOCK_GAME = 'stock'
RACES = ['allies', 'axis', 'allies_commonwealth', 'axis_panzer_elite']
# The executable every run starts: Hedgefire's own copy (docs/game-options.md, "The executable").
# --stock-executable starts the stock one instead, for comparisons.
# The game's own executable with Hedgefire's patch (docs/game-options.md); the untouched original, kept
# beside it, starts under its own name for comparisons.
EXECUTABLE = GAME / 'RelicCOH.exe'
STOCK_EXECUTABLE = GAME / 'RelicCOH.exe.original'
# The lobby check's way into the skirmish lobby, as fractions of the window's client area (captures of
# Hedgefire 2.604, 2560 x 1421): the disc prompt's Continue, shown over the Relic Online login about
# 40 s after the start, then the main menu's Skirmish. The lobby's dropdowns come from the lobby
# screen's build (scripts/build-lobby-screens.js).
FRONTEND_PATH = {'continue': (0.49961, 0.58410), 'skirmish': (0.72656, 0.71288)}
DEFAULT_MAP = '2p_argentan_crossroads'
# A case with an AI teammate (--ally-race) needs a map with four starts: the tester and the teammate
# on one team, two AI opponents on the other.
TEAM_MAP = '4p_bedum'
CSIDL_PERSONAL = 5
# With --apart: the run's own documents folder instead of the user's, and the name of the executable that sees it. The name is none of the game's
# (branding.GAME_EXECUTABLES), so that neither a deployment nor another run waits for these.
DOCUMENTS: Path | None = None
APART_EXECUTABLE = 'HedgefireTest.exe'
APART_PORTS = 22000  # and a hundred for every number, for the game opens its ports at every start
# A crash in the first seconds (exit code 0xFFFFFFFD) is a defect of the deployed data: the one
# seen so far came from can_repair on panel-health houses (docs/runtime-testing.md). The start is
# retried so that the case still reports its checks, the crash reporter it opened is closed, and
# the run fails.
STARTUP_CRASH_CODE = 0xFFFFFFFD
STARTUP_SECONDS = 20
ATTEMPTS = 3
# Game seconds per real second in a case run. The harness sets the console's setsimrate to 8 times
# this (8 is real time); probe_sim_rate measured 2, 4 and 7.8 times real time for 16, 32 and 64
# (docs/runtime-testing.md, "Speed"). Screenshots are taken at real time.
DEFAULT_SPEED = 8
MAX_SPEED = 16
# Lines after which the game's scripts stop while the game goes on running, so that nothing but the
# timeout would end the run (docs/runtime-testing.md, "Fatal errors"), by the log that holds them. A SCAR
# error pauses every rule, the harness's too: "*FATAL SCAR ERROR: ...", then often "FATAL Scar Error while
# running rules - Execution has been paused."; the four runs that met one ended by timeout. An AI error
# stops that AI player, with "Fatal AI Error - Execution Paused" on screen: the AI log's "ERROR - Player
# 1001 AITactic ... failed to call ..."; the case logged nothing after it (blitzkrieg_vehicles, run
# 20261209T224054Z). The AI log's other lines ("Player 1000 is not an AI player") are notes.
# A map the game cannot load leaves it in the front end, where a case would wait for its time to run out: the warnings log says so.
FATAL_ERRORS = {'scarlog': re.compile(r'^\*?FATAL SCAR ERROR', re.IGNORECASE), 'ailog': re.compile(r'^ERROR\b'),
                'warnings': re.compile(r'GAME -- Load failed')}
# Operations maps, by the start of their names: the front end fills their places as their lobby does, and the game waits on their
# description until a key is pressed.
OPERATIONS = ('stonewall_',)
VK_RETURN = 0x0D
DESCRIPTION_AFTER, DESCRIPTION_AGAIN = 8, 12  # seconds after the harness has loaded, and between two presses
# Seconds between a fatal line and closing the game, so that what the game writes with it (a SCAR error's
# stack trace) reaches the log.
FATAL_GRACE = 2

# What the engine draws its default for, as the art log says: a model (a box with "Missing RGM" on it) or a picture of
# the in-game interface ("BAD UI"). The 101st's engineers and the CQB squad's icon showed so on 2026-12-17 with every
# check of their cases green. A picture's _hover variant is optional; the names below are the stock game's own gaps,
# logged in every run of the 400 read that day, and the mark the British overwatch sets on the minimap.
MISSING_ART = re.compile(r'Using default (?:RenderModel \(rgm/rgo\) for (?P<model>.+)|texture for (?P<picture>art\\ui\\.+?(?<!_hover)))$', re.IGNORECASE)
STOCK_MISSING_ART = {
    r'art\models\environment\fx\coho_smokebox', r'art\models\races\axis\soldiers\borman', r'art\models\races\allies\soldiers\craft',
    r'art\models\races\allies\soldiers\dlc2_paratroop', r'art\models\races\allies\soldiers\dlc2_paratroop_02',
    r'art\ui\textures\scroll_up', r'art\ui\textures\scroll_down',
    *(rf'art\ui\ingame\{name}' for name in (
        r'units\icon_unit_allied_infantry_commander', r'units\allied_squad_badge_player', r'taskbar\coh_taskbar_01_com_btn_01',
        r'taskbar\coh_command_icon_overlay_normal', r'taskbar\coh_command_icon_overlay_disabled', r'taskbar\coh_command_icon_overlay_active',
        r'taskbar\coh_command_icon_background_normal', r'taskbar\coh_command_icon_background_active', r'odds\vehicle_hero_lv1',
        r'odds\vehicle_army_item_deco_player', r'odds\unit_hero_lv1', r'odds\unit_army_item_deco_player', r'odds\player_hero_badge_lv5',
        r'odds\player_hero_badge_lv1', r'medals\large_medals_air_medal',
        r'symbols_tacmap\overwatch_artillery_minimap')),
}


def documents() -> Path:
    """The user's Documents folder as Windows resolves it (it may be redirected, e.g. to OneDrive), or the run's own."""
    if DOCUMENTS is not None:
        return DOCUMENTS
    buffer = ctypes.create_unicode_buffer(260)
    if ctypes.windll.shell32.SHGetFolderPathW(None, CSIDL_PERSONAL, None, 0, buffer) != 0:
        raise RuntimeError('Cannot resolve the Documents folder.')
    return Path(buffer.value)


def profile() -> Path:
    return documents() / 'My Games' / 'Company of Heroes'


def configuration() -> Path:
    """The player's graphics and sound settings, which the game writes again on exit."""
    return profile() / 'configuration.lua'


def session_logs(prefix: str, since: datetime) -> list[Path]:
    """The game's logs of that prefix last written since then, the newest last. The folder holds twenty thousand files: their
    times are taken from the listing itself, not asked of each file (which the wait for a game's log did twice a second)."""
    with os.scandir(profile() / 'LogFiles') as entries:
        found = [(entry.stat().st_mtime, entry.path) for entry in entries if entry.name.startswith(prefix) and entry.name.endswith('.txt')]
    return [Path(path) for written, path in sorted(found) if datetime.fromtimestamp(written, timezone.utc) >= since]


def checked_files() -> tuple[list[Path], list[Path]]:
    """The folders and the single files manage.py check reads."""
    baseline = json.loads((KIT / 'reports' / 'original-baseline.json').read_text(encoding='utf-8'))
    return ([SOURCE, GAME / 'Hedgefire'],
            [*sorted(GAME.glob('Hedgefire*.module')), EXECUTABLE, STOCK_EXECUTABLE, KIT / 'reports' / 'executable.json',
             *(GAME / item['path'] for item in baseline)])


def deployment_signature() -> str:
    """The name, size and time of every one of those files. The times of a folder's files come with its listing, so that the
    mod's thousands are not opened."""
    folders, files = checked_files()
    digest = hashlib.sha256()
    while folders:
        with os.scandir(folders.pop()) as entries:
            for entry in sorted(entries, key=lambda one: one.name):
                if entry.is_dir():
                    if entry.path != str(KIT):  # the repository lies in the mod's folder and is no part of it
                        folders.append(Path(entry.path))
                else:
                    digest.update(f'{entry.path}|{entry.stat().st_size}|{entry.stat().st_mtime_ns}\n'.encode())
    for path in files:
        seen = path.stat() if path.is_file() else None
        digest.update(f'{path}|{seen and seen.st_size}|{seen and seen.st_mtime_ns}\n'.encode())
    return digest.hexdigest()


def deployment_ok() -> None:
    """The deployed mod must match the source, or the test would run stale data. The comparison reads every file twice over
    (nine minutes on a busy computer), so it is made once and again only when one of the files changed."""
    signature = deployment_signature()
    if CHECKED.is_file() and json.loads(CHECKED.read_text(encoding='utf-8'))['signature'] == signature:
        return
    result = subprocess.run([sys.executable, str(KIT / 'scripts' / 'manage.py'), 'check'],
                            capture_output=True, text=True, check=False)
    report = json.loads(result.stdout[result.stdout.index('{'):]) if '{' in result.stdout else {}
    if not report.get('ok'):
        raise RuntimeError(f'manage.py check failed; deploy first: {report.get("problems") or result.stderr.strip()}')
    CHECKED.parent.mkdir(parents=True, exist_ok=True)
    CHECKED.write_text(json.dumps({'signature': signature, 'checked': datetime.now(timezone.utc).isoformat(timespec='seconds')}) + '\n',
                       encoding='utf-8')


def game_relative(path: Path) -> str:
    """Path relative to the game folder (the game's working directory), without spaces, because
    the game's command-line parser splits on spaces."""
    relative = str(path.resolve().relative_to(GAME.resolve()))
    if ' ' in relative:
        raise RuntimeError(f'Runtime test paths must not contain spaces: {relative}')
    return relative


def render(template: Path, target: Path, fields: dict[str, str]) -> None:
    text = template.read_text(encoding='utf-8')
    for key, value in fields.items():
        text = text.replace(f'%{key}%', value)
    unfilled = sorted(set(re.findall(r'%([A-Z_]+)%', text)))
    if unfilled:
        raise RuntimeError(f'{template.name}: unfilled fields {unfilled}')
    target.write_text(text, encoding='utf-8')


class TestFiles:
    """The bootstrap in the game folder and the SCAR files in the mod's profile data folder,
    present for one run only. Nothing is overwritten that this tool did not write."""

    def __init__(self, case_file: Path, launcher_fields: dict[str, str]):
        self.case_file = case_file
        self.launcher_fields = launcher_fields
        self.scar = profile() / 'Hedgefire' / 'Data' / 'scar' / 'hedgefire_runtime'
        self.created: list[Path] = []

    def __enter__(self) -> 'TestFiles':
        for path, header in ((BOOTSTRAP, BOOTSTRAP_HEADER), (LAUNCHER, LAUNCHER_HEADER)):
            if path.exists() and not path.read_text(encoding='utf-8', errors='replace').startswith(header):
                raise RuntimeError(f'{path.name} in the game folder belongs to someone else; move it away first.')
        try:
            shutil.rmtree(self.scar, ignore_errors=True)  # a folder of this tool's own, left by a crashed run
            for folder in reversed([self.scar, *self.scar.parents]):
                if not folder.exists():
                    folder.mkdir()
                    self.created.append(folder)
            shutil.copy2(RUNTIME / 'harness.scar', self.scar / 'harness.scar')
            shutil.copy2(self.case_file, self.scar / 'case.scar')
            render(RUNTIME / 'localexec.lua', BOOTSTRAP, {})
            render(RUNTIME / 'launcher.lua', LAUNCHER, self.launcher_fields)
        except BaseException:
            self.__exit__()  # a half-written set must not reach the player's next game
            raise
        return self

    def __exit__(self, *_exc) -> None:
        BOOTSTRAP.unlink(missing_ok=True)
        LAUNCHER.unlink(missing_ok=True)
        shutil.rmtree(self.scar, ignore_errors=True)
        for folder in reversed(self.created):
            if folder.exists() and not any(folder.iterdir()):
                folder.rmdir()


class BootFiles:
    """The start-up check's front end in the game folder, present for one check only."""

    def __enter__(self) -> 'BootFiles':
        if LAUNCHER.exists() and not LAUNCHER.read_text(encoding='utf-8', errors='replace').startswith(LAUNCHER_HEADER):
            raise RuntimeError(f'{LAUNCHER.name} in the game folder belongs to someone else; move it away first.')
        shutil.copy2(BOOT_LAUNCHER, LAUNCHER)
        return self

    def __exit__(self, *_exc) -> None:
        LAUNCHER.unlink(missing_ok=True)


def close_crash_reporters(since: datetime) -> int:
    """Close the BugSplat crash reporters that crashes of this run opened, and no others."""
    stamp = since.astimezone().strftime('%Y-%m-%d %H:%M:%S')
    script = (f"$since = Get-Date '{stamp}'; $p = Get-Process -Name BsSndRpt -ErrorAction SilentlyContinue | "
              "Where-Object { $_.StartTime -ge $since }; $p | Stop-Process -Force; ($p | Measure-Object).Count")
    result = subprocess.run(['powershell.exe', '-NoProfile', '-Command', script], capture_output=True, text=True, check=False)
    return int(result.stdout.strip() or 0)


def free_ended_games() -> int:
    """A game killed from outside, as by `timeout` around this script, ends behind a box of its crash handler, "Unable to create the error report", and stays
    there: it keeps its files and its ports, and the next start says that the game already runs and waits for a click (2026-12-27). The boxes' button is pressed."""
    stuck = [process for process in ended_games((*GAME_EXECUTABLES, APART_EXECUTABLE)) if main_window(process)]
    for process in stuck:
        post_key(process, VK_RETURN)
    if stuck:
        time.sleep(3)
    return len(stuck)


def parse(run_id: str, logs: list[Path]) -> list[tuple[str, str, str]]:
    """(log, kind, text) for every Hedgefire-TEST line of this run in the collected logs."""
    pattern = re.compile(r'Hedgefire-TEST\|' + re.escape(run_id) + r'\|([^|\r\n]+)\|?([^\r\n]*)')
    lines = []
    for log in logs:
        for match in pattern.finditer(log.read_text(encoding='utf-8', errors='replace')):
            lines.append((log.name, match.group(1), match.group(2)))
    return lines


def listed(found: list[str], shown: int = 5) -> str:
    """The detail of a runner's check: the first lines found, how many more, or none."""
    if not found:
        return 'none'
    return '; '.join(found[:shown]) + (f' (+{len(found) - shown} more)' if len(found) > shown else '')


def forbidden(lines: list[tuple[str, str, str]], logs: list[Path]) -> list[tuple[str, str, str]]:
    """A check for every text the case forbade in the game's own logs (kind 'forbid', TZ_ForbidLog):
    it fails, with the lines that hold it, when a collected log other than a scarlog holds the text in
    any case (the art log's "unable to load action [weapons\\hit_mortar_heavy_dirt]" of a copy's
    missing action), and passes otherwise."""
    texts = [text for _, kind, text in lines if kind == 'forbid']
    if not texts:
        return []
    contents = [(log.name, log.read_text(encoding='utf-8', errors='replace').splitlines())
                for log in logs if not log.name.startswith('scarlog.')]
    checks = []
    for text in texts:
        found = [f'{name}: {row.strip()}' for name, rows in contents for row in rows if text.lower() in row.lower()]
        checks.append(('runner', 'fail' if found else 'pass', f'no log holds {text}|{listed(found)}'))
    return checks


def fatal_errors(logs: list[Path]) -> list[tuple[str, str, str]]:
    """The runner's check of every case run: it fails, with the lines, when the collected scarlog or AI log
    holds a fatal error (FATAL_ERRORS), also one that came as the case was ending, and passes otherwise."""
    found = []
    for log in logs:
        pattern = FATAL_ERRORS.get(log.name.split('.', 1)[0])
        if pattern is not None:
            found += [f'{log.name}: {row.strip()}' for row in log.read_text(encoding='utf-8', errors='replace').splitlines()
                      if pattern.search(row)]
    return [('runner', 'fail' if found else 'pass', f'no fatal SCAR or AI error|{listed(found)}')]


def missing_art(logs: list[Path]) -> list[tuple[str, str, str]]:
    """The runner's check of every case run: it fails, with the names, when the art log says the engine drew its
    default for a model or an interface picture that is none of the stock game's own gaps (MISSING_ART)."""
    found = set()
    for log in logs:
        if log.name.startswith('designmessages.'):
            found.update(name.lower() for name in re.findall(r'Creating empty PropertyBagGroup\((ebps\\[^)]+)\)',
                                                             log.read_text(encoding='utf-8', errors='replace'), re.IGNORECASE))
            continue
        if log.name.split('.', 1)[0] != 'artmessages':
            continue
        for row in log.read_text(encoding='utf-8', errors='replace').splitlines():
            if 'Using default terrain texture material for ' in row:
                found.add(row.split('Using default terrain texture material for ', 1)[1].strip().lower())
            match = MISSING_ART.search(row.strip())
            name = match and (match['model'] or match['picture']).lower()
            if name and name not in STOCK_MISSING_ART:
                found.add(name)
    return [('runner', 'fail' if found else 'pass', f'no model or picture missing|{listed(sorted(found))}')]


class LogTail:
    """One log file read as the game writes it: each read returns the complete lines added since the
    last read, none while the file does not exist yet."""

    def __init__(self, path: Path):
        self.path, self.offset = path, 0

    def read(self) -> list[str]:
        try:
            with self.path.open('rb') as stream:
                stream.seek(self.offset)
                data = stream.read()
        except FileNotFoundError:
            return []
        complete = data.rfind(b'\n') + 1  # a line still being written is read next time
        self.offset += complete
        return data[:complete].decode('utf-8', errors='replace').splitlines()


def shop_buttons(line: str) -> list[tuple[int, int]]:
    """Only the fixed panel cells and the second queue slot of the legacy real-time cases."""
    if line == 'info|ACTION|click|1392,1400|the second in the queue, cancelled':
        return [(1392, 1400)]
    buttons = []
    if line.startswith('info|ACTION '):
        for cell, x, y in re.findall(r'\bclick cell (\d{1,2}) \((\d{1,4}),(\d{1,4})\)', line):
            row, column = divmod(int(cell) - 1, 4)
            if not 0 <= row < 3 or (int(x), int(y)) != ((2026, 2128, 2230, 2332)[column], (1197, 1298, 1395)[row]):
                return []
            buttons.append((int(x), int(y)))
    return buttons


class SessionWatcher:
    """Follows the session's logs while the game runs. In the scarlog it captures the game window for
    every Hedgefire-TEST|<token>|capture|<name> line, posts a click into it for every click|<fx>,<fy> line
    (fractions of its client area; never the physical mouse), and notes the wall-clock second (after the game's
    start, at the 0.5 s poll interval) at which each of the run's lines was first seen, which is how
    game time is compared with real time (the scarlog has no clock). A close|<seconds> line asks for the
    game to be closed that much later, after a last picture. In the scarlog and the AI log it
    notes the first fatal error (FATAL_ERRORS), on which launch closes the game."""

    def __init__(self, token: str, run_dir: Path, description: bool = False):
        """`description`: the map waits on its description, and the watcher presses Enter until the case has begun."""
        self.pattern = re.compile(r'Hedgefire-TEST\|' + re.escape(token) + r'\|([^\r\n]+)')
        self.run_dir = run_dir
        self.description = description
        self.tails: dict[str, LogTail] = {}
        self.screens: list[dict] = []
        self.timeline: list[list] = []
        self.fatal: dict | None = None
        self.close_at: float | None = None

    def start(self, started: datetime) -> None:
        """Called at each start of the game; the timeline and the fatal error describe the latest start."""
        self.started, self.tails, self.fatal, self.close_at = started, {}, None, None
        self.clock, self.timeline = time.monotonic(), []
        self.next_press = None

    def pass_description(self, pid: int) -> None:
        """Post Enter to the game's window while an Operations map shows its description: some seconds after the harness has loaded, and
        again until the case's first line."""
        lines = [line for _, line in self.timeline]
        if not any('harness loaded' in line for line in lines) or any(line.startswith(('info|start', 'pass|', 'fail|')) for line in lines):
            return
        now = time.monotonic()
        if self.next_press is None:
            self.next_press = now + DESCRIPTION_AFTER
        elif now >= self.next_press:
            self.next_press = now + DESCRIPTION_AGAIN
            try:
                post_key(pid, VK_RETURN)
            except (OSError, RuntimeError) as error:
                self.timeline.append([round(now - self.clock, 1), f'info|Enter not posted: {error}'])

    def poll(self, pid: int) -> None:
        if not self.tails:
            logs = session_logs('scarlog.', self.started)
            if not logs:
                return
            scarlog = logs[-1]
            # Every log of a session is named after the session's start (scarlog.2026-12-10.00-40-54.txt,
            # ailog.2026-12-10.00-40-54.txt), and the AI log appears with its first line: it is looked for by
            # that name, not searched for.
            stamp = scarlog.name[len('scarlog'):]
            self.tails = {kind: LogTail(scarlog.with_name(kind + stamp)) for kind in FATAL_ERRORS}
        seen = round(time.monotonic() - self.clock, 1)
        for kind, tail in self.tails.items():
            for line in tail.read():
                if self.fatal is None and FATAL_ERRORS[kind].search(line):
                    self.fatal = {'log': tail.path.name, 'second': seen, 'line': line.strip()}
                if kind == 'scarlog':
                    self.case_line(line, seen, pid)
        if self.description:
            self.pass_description(pid)

    def case_line(self, line: str, seen: float, pid: int) -> None:
        match = self.pattern.search(line)
        if not match:
            return
        self.timeline.append([seen, match[1]])
        if match[1].startswith('camera-key|'):
            name = match[1].split('|', 1)[1]
            keys = {'Left': 0x25, 'Up': 0x26, 'Right': 0x27, 'Down': 0x28,
                    'W': 87, 'A': 65, 'S': 83, 'D': 68, 'Chat': VK_RETURN, 'Cancel': 0x1B}
            try:
                if name in ('Alt+D', 'Alt+A', 'Alt+W', 'Alt+S'):
                    post_key(pid, keys[name[-1]], alt=True, hold=0.65)
                else:
                    post_key(pid, keys[name], hold=0 if name in ('Chat', 'Cancel') else 0.65)
            except (KeyError, OSError, RuntimeError) as error:
                self.timeline.append([seen, f'fail|camera key not posted|{error}'])
            return
        if match[1] in ('building-key|F1', 'building-key|F3', 'building-key|F5'):
            try:
                post_key(pid, 0x70 + int(match[1][-1]) - 1)
            except (OSError, RuntimeError) as error:
                self.timeline.append([seen, f'fail|building key not posted|{error}'])
            return
        if match[1].startswith('info|ACTION'):
            spotter = re.match(r'info\|ACTION\|(hover|hover-then-click)\|1929,1279\|the Spotter in the purchase box, ', match[1])
            if spotter:
                # This old case logs window coordinates including its 8 x 31 frame.
                point = (1921 / 2560, 1248 / 1421)
                try:
                    post_click(pid, *point, hover=True)
                    time.sleep(2)
                    self.take_picture('spotter-' + spotter[1], pid)
                    post_click(pid, *point)
                except (OSError, RuntimeError) as error:
                    self.timeline.append([seen, f'info|spotter press failed: {error}'])
                return
            for index, (x, y) in enumerate(shop_buttons(match[1])):
                if index:
                    time.sleep(0.8)  # let the game change pages before pressing a newly visible button
                try:
                    post_click(pid, x / 2560, y / 1421)
                except (OSError, RuntimeError) as error:
                    self.timeline.append([seen, f'info|click not posted: {error}'])
                    break
                self.timeline.append([round(time.monotonic() - self.clock, 1), f'info|posted shop press at {x},{y}'])
            return
        if match[1].startswith('click|'):
            fx, fy = (float(part) for part in match[1].split('|')[1].split(','))
            try:
                post_click(pid, fx, fy)
            except (OSError, RuntimeError) as error:
                self.timeline.append([seen, f'info|click not posted: {error}'])
            return
        if match[1].startswith('close|'):
            self.close_at = time.monotonic() + float(match[1].split('|')[1])
        elif match[1].startswith('capture|'):
            self.take_picture(match[1].split('|')[1], pid)

    def take_picture(self, name: str, pid: int) -> None:
        file = self.run_dir / 'screens' / f'{len(self.screens) + 1:02d}-{re.sub(r"[^A-Za-z0-9_-]+", "-", name)}.png'
        try:
            self.screens.append({'name': name, 'file': file.relative_to(self.run_dir).as_posix(), 'method': capture(pid, file, whole=True)})
        except (OSError, RuntimeError) as error:
            self.screens.append({'name': name, 'error': str(error)})


def stop(process: subprocess.Popen) -> None:
    """Close the game this run started."""
    process.kill()
    process.wait(timeout=60)


def launch(command: list[str], timeout: int, watcher: SessionWatcher | None = None) -> tuple[str, int, list[dict]]:
    """Start the game, retrying starts that crash in the first seconds. Returns the status
    (exited, also when the case asked to be closed; timeout; or fatal_error when the watcher saw one), the exit
    code and the attempts. The watcher takes requested screenshots and finds fatal errors."""
    attempts = []
    for _ in range(ATTEMPTS):
        started = datetime.now(timezone.utc)
        process = subprocess.Popen(command, cwd=GAME)
        closed_by_case = False
        try:
            status = follow(process, started, timeout, watcher)
        finally:
            if process.poll() is None:  # its time is over, it asked for it, or this script fails: no game stays behind
                closed_by_case = bool(watcher and watcher.close_at is not None and not watcher.fatal)
                stop(process)
        seconds = (datetime.now(timezone.utc) - started).total_seconds()
        crashed = status == 'exited' and process.returncode == STARTUP_CRASH_CODE and seconds < STARTUP_SECONDS
        attempts.append({'seconds': round(seconds, 1), 'exit_code': process.returncode,
                         'startup_crash': crashed, 'crash_reporters_closed': close_crash_reporters(started) if crashed else 0})
        if closed_by_case and status == 'exited':
            attempts[-1]['closed_by_case'] = True
        if not crashed:
            return status, process.returncode, attempts
        time.sleep(2)
    return 'startup_crash', STARTUP_CRASH_CODE, attempts


def follow(process: subprocess.Popen, started: datetime, timeout: int, watcher: SessionWatcher | None) -> str:
    """Watch the game until it ends or is to be closed; returns the status."""
    if watcher:
        watcher.start(started)
    deadline = time.monotonic() + timeout
    while process.poll() is None:
        if time.monotonic() > deadline:
            return 'timeout'
        if watcher:
            watcher.poll(process.pid)
            if watcher.fatal:
                time.sleep(FATAL_GRACE)
                return 'fatal_error'
            if watcher.close_at is not None and time.monotonic() >= watcher.close_at:
                watcher.take_picture('at the close', process.pid)
                return 'exited'
        time.sleep(0.5)
    return 'exited'


def case_command(token: str, speed: int, executable: Path = EXECUTABLE, game_options: list[tuple[str, int]] | None = None,
                 sound: bool = False, part: str | None = None) -> list[str]:
    """The command line of a case run: the game, the scripted front end, the run's token and its speed,
    and the run's lobby options as -hedgefire_options ID=VALUE,... for the case (TZ_GameOption), the
    front end setting them being out of the mission's reach; `part` as -hedgefire_part for a case that runs in
    parts (TZ_PART). A run is silent (-nosound) unless `sound`:
    a silent game opens no sound file, so its sound log never names one it could not open."""
    game_args = [arg for arg in GAME_ARGS if not (sound and arg == '-nosound')]
    command = [str(executable), *game_args, '-init', game_relative(LAUNCHER),
               '-hedgefire_test', token, '-hedgefire_speed', str(speed)]
    if game_options:
        command += ['-hedgefire_options', ','.join(f'{key}={value}' for key, value in game_options)]
    if part:
        command += ['-hedgefire_part', part]
    return command


def launcher_fields(map_name: str, race: str, enemy_race: str, token: str, ally_race: str | None = None,
                    game_options: list[tuple[str, int]] | None = None, win_condition: str | None = None,
                    playback: str | None = None, allies: int = 1) -> dict:
    """The %...% fields of the scripted front end; ALLY_RACE is empty without a teammate, OPERATION says whether the
    map is an Operations map, whose lobby takes `allies` teammates of that race,
    GAME_OPTIONS holds one Lua entry {"ID", value} per lobby option (both checked by game_option),
    WIN_CONDITION is empty unless a win condition is loaded (checked by win_condition_name), and
    PLAYBACK is empty unless the run plays a recording back (checked by recording_name)."""
    return {'MAP': map_name.lower(), 'RACE': race, 'ENEMY_RACE': enemy_race, 'ALLY_RACE': ally_race or '',
            'GAME_OPTIONS': ', '.join(f'{{"{key}", {value}}}' for key, value in game_options or []),
            'OPERATION': 'true' if map_name.lower().startswith(OPERATIONS) else 'false', 'ALLIES': str(allies if ally_race else 0),
            'WIN_CONDITION': win_condition or '', 'PLAYBACK': playback or '', 'RUN_ID': token}


def keep_recording(name: str) -> Path:
    """Copy the game's recording of its last game (playback/temp.rec in the profile, which the next game
    overwrites) to playback/NAME.rec, where --playback NAME finds it."""
    folder = profile() / 'playback'
    target = folder / f'{name}.rec'
    shutil.copy2(folder / 'temp.rec', target)
    return target


# What the game writes when a playback starts, and when a simulation falls out of step with the
# recording or the other players (RelicCOH.exe 2.602's own messages).
PLAYBACK_BEGAN = 'GAME -- Beginning playback'
SYNC_ERRORS = re.compile(r'[^\r\n]*(?:SyncCmd Checksum Error|simulation is out of sync|Sync Error Detected|Sync error)[^\r\n]*')


def playback_report(logs: list[Path]) -> tuple[bool, list[str]]:
    """Whether a playback began in these logs, and every sync error line they hold."""
    began, problems = False, []
    for log in logs:
        text = log.read_text(encoding='utf-8', errors='replace')
        began = began or PLAYBACK_BEGAN in text
        problems += [line.strip() for line in SYNC_ERRORS.findall(text)]
    return began, problems


def new_run(case: str) -> tuple[str, str, Path]:
    """The run's id, the short token its log lines carry in the game (the command line stays short), and its folder. Two runs of one case that start in the same second
    (--apart) get different ones."""
    while True:
        now = datetime.now(timezone.utc)
        run_dir = RUNS / f'{now:%Y%m%dT%H%M%SZ}-{case}'
        try:
            (run_dir / 'logs').mkdir(parents=True)
            return run_dir.name, f'T{now:%H%M%S}', run_dir
        except FileExistsError:
            time.sleep(1)


def run(case: str, map_name: str, race: str, enemy_race: str, timeout: int, check_deployment: bool = True,
        speed: int = DEFAULT_SPEED, ally_race: str | None = None, game_options: list[tuple[str, int]] | None = None,
        win_condition: str | None = None, executable: Path = EXECUTABLE, record: str | None = None,
        playback: str | None = None, sound: bool = False, part: str | None = None, allies: int = 1) -> dict:
    case_file = next((file for file in (CASES / f'{case}.scar', PROBES / f'{case}.scar') if file.is_file()), None)
    if case_file is None:
        raise RuntimeError(f'No such case: {case}.scar is neither in tests/runtime/cases nor in tests/runtime/probes')
    if game_running():
        raise RuntimeError('Company of Heroes is running. Runtime tests never start a second copy; close it first.')
    if check_deployment:
        deployment_ok()

    run_id, token, run_dir = new_run(case)
    if playback is not None and not (profile() / 'playback' / f'{playback}.rec').is_file():
        raise RuntimeError(f'No recording playback/{playback}.rec in the profile; record one with --record {playback}')
    fields = launcher_fields(map_name, race, enemy_race, token, ally_race, game_options, win_condition, playback, allies)
    command = case_command(token, speed, executable, game_options, sound, part)

    started = datetime.now(timezone.utc)
    watcher = SessionWatcher(token, run_dir, map_name.lower().startswith(OPERATIONS))
    with TestFiles(case_file, fields):
        shutil.copy2(LAUNCHER, run_dir / 'launcher.lua')  # kept for troubleshooting
        status, exit_code, attempts = launch(command, timeout, watcher)
    seconds = round((datetime.now(timezone.utc) - started).total_seconds(), 1)

    collected = []
    for path in sorted(session_logs('', started)):
        target = run_dir / 'logs' / path.name
        shutil.copy2(path, target)
        collected.append(target)
    lines = parse(token, collected)
    lines += forbidden(lines, collected)
    lines += fatal_errors(collected)
    lines += missing_art(collected)
    kinds = [kind for _, kind, _ in lines]
    failures = [text for _, kind, text in lines if kind == 'fail']
    startup_crashes = sum(1 for attempt in attempts if attempt['startup_crash'])
    passed = status == 'exited' and 'done' in kinds and not failures and not startup_crashes
    recording = None
    if record is not None and passed:
        recording = keep_recording(record).name
    replay = None
    if playback is not None:
        began, problems = playback_report(collected)
        replay = {'name': playback, 'began': began, 'sync_errors': problems[:20], 'sync_error_count': len(problems)}
        passed = passed and began and not problems
    result = {
        'run_id': run_id, 'token': token, 'case': case, 'map': map_name, 'race': race, 'enemy_race': enemy_race,
        'ally_race': ally_race, 'allies': allies if ally_race else 0, 'game_options': dict(game_options or []), 'part': part, 'win_condition': win_condition,
        'recording': recording, 'playback': replay,
        'speed': speed, 'deployment_checked': check_deployment, 'status': status, 'exit_code': exit_code, 'seconds': seconds,
        # The first fatal line seen while the game ran (log, wall second after the start, line), which closed it.
        'fatal_error': watcher.fatal,
        'attempts': attempts, 'startup_crashes': startup_crashes, 'passed': passed, 'screens': watcher.screens,
        'checks': sum(1 for kind in kinds if kind in ('pass', 'fail')), 'failures': failures,
        'command': [executable.name, *command[1:]],
        'logs': [path.name for path in collected],
        'lines': [f'{kind}|{text}' for _, kind, text in lines],
        # [wall seconds after the game's start, line] as the runner first saw each line while the game ran
        'timeline': watcher.timeline,
    }
    (run_dir / 'result.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    return result


def boot_check(count: int, timeout: int, check_deployment: bool = True, executable: Path = EXECUTABLE) -> dict:
    """Start the game `count` times with a front end that quits at once, and count start-up crashes.
    Unlike a case run, a crashed start is not retried: the crash rate is the result."""
    if game_running():
        raise RuntimeError('Company of Heroes is running. Runtime tests never start a second copy; close it first.')
    if check_deployment:
        deployment_ok()
    run_id = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ') + '-boots'
    run_dir = RUNS / run_id
    run_dir.mkdir(parents=True)
    command = [str(executable), *GAME_ARGS, '-init', game_relative(LAUNCHER)]
    starts = []
    with BootFiles():
        for _ in range(count):
            if game_running():
                raise RuntimeError('Company of Heroes was started by someone else; the check stopped.')
            started = datetime.now(timezone.utc)
            process = subprocess.Popen(command, cwd=GAME)
            try:
                exit_code = process.wait(timeout=timeout)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=60)
                exit_code = None
            crashed = exit_code == STARTUP_CRASH_CODE
            starts.append({'seconds': round((datetime.now(timezone.utc) - started).total_seconds(), 1), 'exit_code': exit_code,
                           'startup_crash': crashed, 'crash_reporters_closed': close_crash_reporters(started) if crashed else 0})
            time.sleep(2)
    crashes = sum(1 for start in starts if start['startup_crash'])
    clean = sum(1 for start in starts if start['exit_code'] == BOOT_EXIT_CODE)
    result = {'run_id': run_id, 'boots': count, 'clean': clean, 'startup_crashes': crashes,
              'other': count - clean - crashes, 'deployment_checked': check_deployment,
              'passed': clean == count, 'command': [executable.name, *command[1:]], 'starts': starts}
    (run_dir / 'result.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    return result


def movie_screens(process, started: float, timeout: int, take, match) -> dict:
    """Wait for this game's window, then look for the opening, the title and two seconds beyond it."""
    while not main_window(process.pid):
        if process.poll() is not None:
            return {'error': 'The game exited before its window opened.'}
        if time.monotonic() - started >= timeout:
            return {'error': f'No game window appeared within {timeout} seconds.'}
        time.sleep(0.1)
    window = time.monotonic()
    details = {'window_after': round(window - started, 3)}
    opening = middle = title = False
    outside = None
    while process.poll() is None and time.monotonic() - window < 90:
        before = time.monotonic()
        screen = take(round(before - window, 3))
        if 'file' in screen:
            position = match(screen)
            screen['film_second'] = position
            if position is not None:
                opening |= position < 3.6
                middle |= opening and 3.6 <= position < 12
                title |= position >= 13
                outside = None
            elif title:
                if outside is None:
                    outside = before
                elif before - outside >= 2:
                    if not opening:
                        details['error'] = 'The opening shot was missed.'
                    elif not middle:
                        details['error'] = 'No middle shot was captured after the opening.'
                    return details
        time.sleep(max(0.05, 0.5 - (time.monotonic() - before)))
    details['error'] = ('Game exited during the intro.' if process.poll() is not None else
                        'No title detected within 90 seconds of the window opening.' if not title else
                        'Film did not finish within 90 seconds of the window opening.')
    return details


def frontend(seconds: list[float] | str, movies: bool, check_deployment: bool = True, executable: Path = EXECUTABLE,
             mod: str = 'Hedgefire', sound: bool = False, timeout: int = 300) -> dict:
    """Start the game's real front end, capture its window at the given seconds after the start, then
    close the game this check started. With movies the intro movies play (no -nomovies). `mod` is another
    installed mod, or the original game: everything starts from the executable Hedgefire patches."""
    if game_running():
        raise RuntimeError('Company of Heroes is running. Runtime tests never start a second copy; close it first.')
    if check_deployment:
        deployment_ok()
    run_id = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ') + '-frontend'
    run_dir = RUNS / run_id
    (run_dir / 'screens').mkdir(parents=True)
    arguments = FRONTEND_ARGS[2:] if mod == STOCK_GAME else ['-mod', mod, *FRONTEND_ARGS[2:]]
    if sound:
        arguments = [arg for arg in arguments if arg != '-nosound']
    command = [str(executable), *arguments, *([] if movies else ['-nomovies'])]
    match = movie_matcher(GAME) if seconds == 'auto' else None
    if match and game_running():
        raise RuntimeError('Company of Heroes started while preparing the intro check.')
    since, started = datetime.now(timezone.utc), time.monotonic()
    process = subprocess.Popen(command, cwd=GAME)
    screens, details = [], {}

    def take(second):
        file = run_dir / 'screens' / f'{second:05.1f}s.png'
        before = time.monotonic() - started
        try:
            method = capture(process.pid, file, window_only=movies)
            screen = {'second': second, 'file': file.relative_to(run_dir).as_posix(), 'method': method,
                      'before': round(before, 3), 'after': round(time.monotonic() - started, 3)}
        except (OSError, RuntimeError) as error:
            screen = {'second': second, 'error': str(error)}
        screens.append(screen)
        return screen

    try:
        if match:
            details = movie_screens(process, started, timeout, take, lambda screen: match(run_dir / screen['file']))
        else:
            for second in sorted(seconds):
                while time.monotonic() - started < second and process.poll() is None:
                    time.sleep(0.2)
                if process.poll() is not None:
                    break
                take(second)
    finally:
        exit_code = process.poll()  # None: still running when the check ended, as it should be
        if exit_code is None:
            process.kill()
            process.wait(timeout=60)
    complete = 'error' not in details if match else len(screens) == len(seconds) and all('file' in s for s in screens)
    passed = exit_code is None and complete
    # What the link layer said (docs/rustdesk-play.md): nothing when the executable could not load it.
    links = [line for log in session_logs('warnings.', since) for line in log.read_text(encoding='utf-8', errors='replace').splitlines()
             if 'Hedgefire link - ' in line]
    result = {'run_id': run_id, 'mod': mod, 'movies': movies, 'sound': sound, 'start_utc': since.isoformat(), 'deployment_checked': check_deployment, 'passed': passed,
              'exit_code_before_close': exit_code, 'screens': screens, 'links': links, 'command': [executable.name, *command[1:]], **details}
    (run_dir / 'result.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    return result


# The item the check chooses, never the row's default: the second, but the ticker's third (its second
# is its default, 500 points). The win condition is only opened and closed: another one hides the
# ticker's row and moves every row under it.
CHOOSE_ITEM = {'cboOption2': 3}
NOT_CHOSEN = {'cboWinCondition'}
# A row's value text inside its dropdown, from the arrow's point, as fractions of the client area (the
# text stands up to 0.022 under the layout's point in a 2560 x 1369 window); at least this many pixels
# changed between the lobby's first capture and the capture after the choice is a changed value. Run
# 20261207T162839Z: 137, 376 and 784 for the stock rows that changed ("500" to "750 points" the
# fewest), 0 to 5 for the rows that did not.
VALUE_BOX = (-0.115, -0.004, -0.012, 0.030)
VALUE_CHANGED = 50


def value_box(arrow: tuple[float, float]) -> tuple[float, float, float, float]:
    x, y = arrow
    return (x + VALUE_BOX[0], y + VALUE_BOX[1], x + VALUE_BOX[2], y + VALUE_BOX[3])


def lobby_steps(layout: dict) -> list[tuple[float, str, object]]:
    """The lobby check's steps, each (seconds to wait first, action, argument): the disc prompt's
    Continue, Skirmish, a capture of the lobby, then for every dropdown a click on its arrow and a
    capture of the open list; then a click on one of the list's items, not the default, and a capture
    of the row with its new value (the win condition's list is closed instead); a last capture."""
    # The lobby takes no input for about 20 s after Skirmish (dropdown clicks at 13 to 19 s were lost,
    # from 22 s every one opened: run 20261206T023618Z). The first click comes 12 s after the menu is ready
    # (wait_for_menu): at a fixed 75 s it was too early on a busy PC (20261226T070747Z).
    steps = [(12, 'click', FRONTEND_PATH['continue']), (8, 'click', FRONTEND_PATH['skirmish']), (25, 'capture', 'lobby')]
    for dropdown in layout['dropdowns']:
        arrow, widget = tuple(dropdown['arrow']), dropdown['widget']
        steps += [(1, 'click', arrow), (2, 'capture', f'open-{widget}')]
        if widget in NOT_CHOSEN:
            steps.append((0, 'click', arrow))
        else:
            steps += [(0.5, 'click', choose_point(arrow, CHOOSE_ITEM.get(widget, 2))), (2, 'capture', f'chose-{widget}')]
    steps.append((2, 'capture', 'lobby-after'))
    return steps


def lobby_choices(layout: dict, screens: dict[str, Path]) -> list[dict]:
    """For every chosen dropdown, whether its value changed: its value box in the lobby's first
    capture against the capture after the choice. `screens` maps capture names to files."""
    choices = []
    for dropdown in layout['dropdowns']:
        widget = dropdown['widget']
        if widget in NOT_CHOSEN:
            continue
        before, after = screens.get('lobby'), screens.get(f'chose-{widget}')
        if before is None or after is None:
            choices.append({'widget': widget, 'changed': False, 'error': 'capture missing'})
            continue
        changed = changed_pixels(before, after, value_box(tuple(dropdown['arrow'])))
        choices.append({'widget': widget, 'changed_pixels': changed, 'changed': changed >= VALUE_CHANGED})
    return choices


def recent_logs() -> set[Path]:
    """The warnings logs of today and, around midnight, of yesterday; the folder holds many thousand older ones."""
    folder, now = profile() / 'LogFiles', datetime.now()
    return {path for day in (now, now - timedelta(days=1)) for path in folder.glob(f'warnings.{day:%Y-%m-%d}*.txt')}


def wait_for_menu(process: subprocess.Popen, earlier: set[Path], seconds: float = 300) -> None:
    """Until the front end takes clicks: the game says so in the log it has begun since (`earlier`: the logs there were)."""
    end = time.monotonic() + seconds
    while time.monotonic() < end and process.poll() is None:
        if any(re.search(lan_match.MENU_READY, path.read_text(encoding='latin-1')) for path in recent_logs() - earlier):
            return
        time.sleep(1)


def lobby(check_deployment: bool = True, executable: Path = EXECUTABLE) -> dict:
    """The lobby check: start the real front end, drive it to the skirmish lobby by clicks posted into
    the test game's window, open and close every option row's dropdown with a capture of each, then
    close the game this check started. The captures are looked at by a person or an agent."""
    if game_running():
        raise RuntimeError('Company of Heroes is running. Runtime tests never start a second copy; close it first.')
    if check_deployment:
        deployment_ok()
    layout = read_layout()
    steps = lobby_steps(layout)
    run_id = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ') + '-lobby'
    run_dir = RUNS / run_id
    (run_dir / 'screens').mkdir(parents=True)
    command = [str(executable), *FRONTEND_ARGS, '-nomovies']
    earlier = recent_logs()
    process = subprocess.Popen(command, cwd=GAME)
    done = []
    try:
        wait_for_menu(process, earlier)
        for wait, action, argument in steps:
            deadline = time.monotonic() + wait
            while time.monotonic() < deadline and process.poll() is None:
                time.sleep(0.2)
            if process.poll() is not None:
                break
            try:
                if action == 'click':
                    done.append({'click': list(argument), 'client': list(post_click(process.pid, *argument))})
                else:
                    file = run_dir / 'screens' / f'{len(done):02d}-{argument}.png'
                    done.append({'capture': argument, 'file': file.relative_to(run_dir).as_posix(), 'method': capture(process.pid, file)})
            except (OSError, RuntimeError) as error:
                done.append({action: argument, 'error': str(error)})
    finally:
        exit_code = process.poll()  # None: still running when the check ended, as it should be
        if exit_code is None:
            process.kill()
            process.wait(timeout=60)
    screens = {step['capture']: run_dir / step['file'] for step in done if 'capture' in step and 'file' in step}
    choices = lobby_choices(layout, screens)
    passed = (exit_code is None and len(done) == len(steps) and not any('error' in step for step in done)
              and all(choice['changed'] for choice in choices))
    result = {'run_id': run_id, 'deployment_checked': check_deployment, 'passed': passed, 'exit_code_before_close': exit_code,
              'choices': choices, 'steps': done, 'command': [executable.name, *command[1:]]}
    (run_dir / 'result.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    return result


def play_back(match: dict, run_dir: Path, executable: Path) -> list[dict]:
    """The host's recording of a LAN match played back through the match's own case, which must tell what both copies told. The checks."""
    recording = profile() / 'playback' / 'hedgefire-lan-match.rec'
    shutil.copy2(run_dir / lan_match.RECORDING, recording)
    try:
        replay = run(Path(lan_match.SCENES[match['scene']]).name, DEFAULT_MAP, 'allies', 'axis', lan_match.OPTIONS_SECONDS, speed=1,
                     executable=executable, playback=recording.stem, part='playback')
    finally:
        recording.unlink()
    told = lan_match.told([line for _, line in replay['timeline']])
    return [{'name': 'the playback', 'ok': replay['passed'], 'detail': f"{replay['run_id']}: {replay['failures'] or replay['playback']['sync_errors'] or 'no failure, no sync error'}"},
            {'name': 'the playback tells the same', 'ok': told == match['told'], 'detail': lan_match.difference(match['told'], told)}]


def lan(mode: str, check_deployment: bool = True, executable: Path = EXECUTABLE, scene: str | None = None, sound: bool = False) -> dict:
    """A LAN match between two copies of the game on this PC, through a stand-in tunnel or without one (lan_match.py). That of --options is
    played back afterwards."""
    if game_running():
        raise RuntimeError('Company of Heroes is running. Runtime tests never start beside it; close it first.')
    if check_deployment:
        deployment_ok()
    now = datetime.now(timezone.utc)
    run_id = now.strftime('%Y%m%dT%H%M%SZ') + f'-lan-{mode}' + ('-other-release' if scene == 'other-release' else f'-{Path(lan_match.SCENES[scene]).name.replace("_", "-")}' if scene else '')
    run_dir = RUNS / run_id
    for folder in ('logs', 'screens'):
        (run_dir / folder).mkdir(parents=True)
    with lan_match.MatchFiles(profile(), executable, scene) as files:
        result = lan_match.play(mode, files, run_dir, 'L' + now.strftime('%H%M%S'), SYNC_ERRORS, scene, sound)
    if scene == 'options' and result['passed']:
        result['checks'] += play_back(result, run_dir, executable)
        result['passed'] = all(check['ok'] for check in result['checks'])
    result = {'run_id': run_id, 'deployment_checked': check_deployment, 'executable': executable.name,
              'crash_reporters_closed': close_crash_reporters(now), **result}
    (run_dir / 'result.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    return result


def speed_value(text: str) -> int:
    if not text.isdigit() or not 1 <= int(text) <= MAX_SPEED:
        raise argparse.ArgumentTypeError(f'give a whole number from 1 (real time) to {MAX_SPEED}')
    return int(text)


def seconds_list(text: str) -> list[float]:
    values = [float(part) for part in text.split(',') if part.strip()]
    if not values or any(value <= 0 for value in values):
        raise argparse.ArgumentTypeError('give positive seconds, for example 4,12,30')
    return values


def game_option(text: str) -> tuple[str, int]:
    """ID=VALUE: the engine module's four-letter option id and a whole-number value."""
    match = re.fullmatch(r'([A-Za-z0-9]{4})=(\d+)', text)
    if not match:
        raise argparse.ArgumentTypeError('give ID=VALUE, a four-letter option id and a whole number, for example SLOC=1')
    return match[1], int(match[2])


def installed_mod(text: str) -> str:
    """A mod whose descriptor stands in the game folder, or the original game."""
    if text != STOCK_GAME and not (re.fullmatch(r'\w+', text) and (GAME / f'{text}.module').is_file()):
        raise argparse.ArgumentTypeError(f'no {text}.module in the game folder; "{STOCK_GAME}" is the original game')
    return text


def game_folder(text: str) -> Path:
    folder = Path(text).resolve()
    if not (folder / release_game.MARKER).is_file():
        raise argparse.ArgumentTypeError(f'{text} is no game folder of a release; make one with scripts/release_game.py')
    return folder


def use_game(folder: Path) -> None:
    """Every later start is one in this game folder."""
    global GAME, BOOTSTRAP, LAUNCHER, EXECUTABLE, STOCK_EXECUTABLE
    GAME = lan_match.GAME = folder
    BOOTSTRAP, LAUNCHER = folder / BOOTSTRAP.name, folder / LAUNCHER.name
    EXECUTABLE, STOCK_EXECUTABLE = folder / EXECUTABLE.name, folder / STOCK_EXECUTABLE.name
    # Windows scales the game's window by the screen's setting unless the program's path is marked otherwise, as that of the player's game is; the pictures
    # would then hold the window in a corner (the lobby check of 2026-12-27). This mark goes with every program started from here.
    os.environ['__COMPAT_LAYER'] = 'HIGHDPIAWARE'


def own_documents(number: int) -> Path:
    """The folder for a run apart: the one of its number, or the next free one while a killed game still holds files in that."""
    for tail in ('', *(f'-{again}' for again in range(2, 10))):
        folder = Path(tempfile.gettempdir()) / 'hf-apart' / f'{number}{tail}'
        shutil.rmtree(folder, ignore_errors=True)
        if not folder.exists():
            return folder
    raise RuntimeError(f'{folder.parent} is full of what earlier runs left and cannot be cleaned')


@contextlib.contextmanager
def apart(number: int):
    """This run beside others and beside whatever the player does: documents, ports and an executable of its own, in the game folder of --game. What it writes into those
    documents is copied into the run's folder as ever, and they go with it."""
    global DOCUMENTS, EXECUTABLE, GAME_ARGS, FRONTEND_ARGS
    mine = profile()
    copy = GAME / APART_EXECUTABLE
    # LAN cleanup removes the shared shim but leaves the isolated executable in place.
    if not copy.is_file() or not (GAME / lan_match.SHIM).is_file() or copy.stat().st_mtime < EXECUTABLE.stat().st_mtime:
        lan_match.make_test_copy(EXECUTABLE, copy)
    folder = own_documents(number)
    (lan_match.copy_profile(mine, folder) / 'LogFiles').mkdir()
    first = APART_PORTS + number * 100
    os.environ.update(HF_LAN_DOCS=str(folder), HF_LAN_PC=str(number), HF_LAN_UDP=str(first + 1), HF_LAN_LISTEN=str(first + 2), HF_LAN_DIAL=str(first + 10))
    DOCUMENTS, EXECUTABLE = folder, copy
    GAME_ARGS, FRONTEND_ARGS = [*GAME_ARGS, '-multiple_instances'], [*FRONTEND_ARGS, '-multiple_instances']
    try:
        yield
    finally:
        shutil.rmtree(folder, ignore_errors=True)


def recording_name(text: str) -> str:
    """A recording's name in the profile's playback folder: letters, digits, '_' and '-', no extension."""
    if not re.fullmatch(r'[A-Za-z0-9_-]+', text):
        raise argparse.ArgumentTypeError(f'"{text}" is not a recording name (letters, digits, _ and -; no extension)')
    return text


def win_condition_name(text: str) -> str:
    """A win condition's name as the front end's AddWinCondition takes it: one plain word."""
    if not re.fullmatch(r'[A-Za-z0-9_-]+', text):
        raise argparse.ArgumentTypeError('give a win condition name of letters, digits, - and _, for example zannihilate')
    return text


def play(scene: str, map_name: str, race: str, enemy_race: str, check_deployment: bool = True,
         ally_race: str | None = None, game_options: list[tuple[str, int]] | None = None,
         win_condition: str | None = None, executable: Path = EXECUTABLE) -> dict:
    """Open a prepared skirmish for a person to play, in a window in the middle of the screen, and clean
    up after they close the game."""
    scene_file = SCENES / f'{scene}.scar'
    if not scene_file.is_file():
        raise RuntimeError(f'No such scene: {scene_file.relative_to(KIT)}')
    if game_running():
        raise RuntimeError('Company of Heroes is running; close it first.')
    if check_deployment:
        deployment_ok()
    token = 'P' + datetime.now(timezone.utc).strftime('%H%M%S')
    fields = launcher_fields(map_name, race, enemy_race, token, ally_race, game_options, win_condition)
    command = [str(executable), *PLAY_ARGS, '-init', game_relative(LAUNCHER), '-hedgefire_test', token]
    started = datetime.now(timezone.utc)
    with TestFiles(scene_file, fields), PlayWindow(configuration(), DISPLAY_RECORD) as window:
        process = subprocess.Popen(command, cwd=GAME)
        centre(process.pid, window.size, lambda: process.poll() is None)
        exit_code = process.wait()
    minutes = round((datetime.now(timezone.utc) - started).total_seconds() / 60, 1)
    return {'scene': scene, 'map': map_name, 'race': race, 'exit_code': exit_code, 'minutes': minutes,
            'passed': True, 'note': 'played by hand; the temporary files are removed'}


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('case', nargs='?', help='file name in tests/runtime/cases without .scar')
    parser.add_argument('--boots', type=int, metavar='N', help='start-up check instead of a case: start the game N times and count crashes')
    parser.add_argument('--play', metavar='SCENE', help='instead of a case: open the scene tests/runtime/play/SCENE.scar for a person to play')
    parser.add_argument('--frontend-screens', type=lambda value: value if value == 'auto' else seconds_list(value),
                        metavar='SECONDS|auto', help='front-end screenshots at these seconds, or auto for the Hedgefire intro with --movies')
    parser.add_argument('--movies', action='store_true', help='with --frontend-screens: let the intro movies play')
    parser.add_argument('--mod', type=installed_mod, default=None, metavar='NAME',
                        help=f'with --frontend-screens: start another installed mod, or "{STOCK_GAME}" for the original game (default: Hedgefire)')
    parser.add_argument('--lobby', action='store_true',
                        help='instead of a case: drive the real front end to the skirmish lobby by posted clicks and capture it with every dropdown open')
    parser.add_argument('--lan', choices=['tunnel', 'plain'],
                        help='instead of a case: a LAN match between two copies on this PC, through a stand-in for a RustDesk tunnel, or without one, as on a network')
    parser.add_argument('--stonewall', nargs='?', const='whole', choices=lan_match.STONEWALL,
                        help='with --lan: the two hold the town of Stonewall with a computer teammate: "whole" (default) through every event, boss, reward '
                             'and mission, "leave" until the guest\'s game is closed, and on without him, "lobby" only the change of sides, for pictures')
    parser.add_argument('--options', action='store_true',
                        help='with --lan: the host sets every option of Hedgefire\'s in the ordinary lobby, the two play the case lobby_options_match, and the '
                             'match is played back from the host\'s recording')
    parser.add_argument('--weapon-delivery', action='store_true',
                        help='with --lan: each player buys a rifle in turn, checking delivery and the local effect on both clients')
    parser.add_argument('--other-release', action='store_true',
                        help='with --lan: the guest has one script more than the host, as another release would have, and must be turned away')
    parser.add_argument('--map', default=None,
                        help=f'multiplayer scenario name (default: {DEFAULT_MAP}, or {TEAM_MAP} with --ally-race)')
    parser.add_argument('--race', choices=RACES, default='allies', help='race of the tester (default: %(default)s)')
    parser.add_argument('--enemy-race', choices=RACES, default='axis', help='race of the AI opponents (default: %(default)s)')
    parser.add_argument('--ally-race', choices=RACES, default=None,
                        help='race of an AI teammate on the tester\'s team; the map then needs four starts')
    parser.add_argument('--allies', type=int, choices=(1, 2, 3), default=1,
                        help='AI teammates on an Operations map with --ally-race (default: %(default)s)')
    parser.add_argument('--game-option', type=game_option, action='append', default=[], metavar='ID=VALUE',
                        help='set a lobby option by its four-letter id, repeatable (SLOC=1: fixed starting locations)')
    parser.add_argument('--part', type=recording_name, default=None, metavar='NAME',
                        help='the part of a case that runs in parts (TZ_PART; the case names its parts)')
    parser.add_argument('--win-condition', type=win_condition_name, default=None, metavar='NAME',
                        help='load this win condition as the lobby does (AddWinCondition); default: none, as the scripted front end loads none')
    parser.add_argument('--timeout', type=int, default=300, help='wall-clock seconds before the game is closed (default: %(default)s)')
    parser.add_argument('--speed', type=speed_value, default=DEFAULT_SPEED,
                        help='with a case: game seconds per real second, 1 for real time; screenshots are taken at real time (default: %(default)s)')
    parser.add_argument('--no-deployment-check', action='store_true',
                        help='only for bisection experiments that change the deployed mod on purpose; never for a verdict')
    parser.add_argument('--game', type=game_folder, metavar='DIR',
                        help='run in this game folder, a release\'s own (release_game.py makes local/releases/<version>/game), instead of the one with the deployed mod')
    parser.add_argument('--apart', type=int, choices=range(1, 10), metavar='1-9',
                        help='with --game: beside other runs, each with a number and a game folder of its own: this one gets documents, ports and an executable of its own')
    parser.add_argument('--stock-executable', action='store_true',
                        help=f'start {STOCK_EXECUTABLE.name} instead of {EXECUTABLE.name}, to compare the two')
    parser.add_argument('--record', type=recording_name, metavar='NAME',
                        help='with a case: keep the game\'s recording as playback/NAME.rec in the profile when the run passes')
    parser.add_argument('--playback', type=recording_name, metavar='NAME',
                        help='with a case: play playback/NAME.rec back instead of a new game, running the same case; '
                             'a sync error in the logs fails the run')
    parser.add_argument('--sound', action='store_true',
                        help="with a case or --frontend-screens: the game's sound on (silent by default), for a case that forbids a "
                             "sound the engine could not open (TZ_ForbidLog); with --lan: both games' sound on, and no unit without its voice")
    args = parser.parse_args(argv)
    if args.playback is not None and (args.game_option or args.win_condition or args.record or args.case is None):
        parser.error('--playback goes with a case only: the recording carries its options and win condition')
    if args.record is not None and args.case is None:
        parser.error('--record goes with a case')
    if sum(choice is not None for choice in (args.case, args.boots, args.play, args.frontend_screens, args.lobby or None, args.lan)) != 1:
        parser.error('give exactly one of: a case, --boots N, --play SCENE, --frontend-screens SECONDS, --lobby, --lan MODE')
    matches = [name for name, given in (('--stonewall', args.stonewall), ('--options', args.options),
                                        ('--weapon-delivery', args.weapon_delivery), ('--other-release', args.other_release)) if given]
    if matches and args.lan is None:
        parser.error(f'{matches[0]} goes with --lan')
    if len(matches) > 1:
        parser.error(f"{' and '.join(matches)} are two matches")
    if args.boots is not None and args.boots < 1:
        parser.error('--boots needs at least one start')
    if (args.movies or args.mod) and args.frontend_screens is None:
        parser.error('--movies and --mod only go with --frontend-screens')
    if args.frontend_screens == 'auto' and (not args.movies or args.mod not in (None, 'Hedgefire') or args.timeout <= 0):
        parser.error('auto requires --movies, Hedgefire and a positive window timeout')
    if args.apart and (args.game is None or args.lan or args.play or args.stock_executable):
        parser.error('--apart goes with --game, and not with --lan, whose copies are apart already, --play or --stock-executable')
    if args.game is not None and args.mod:
        parser.error('--game holds Hedgefire and the stock game alone; it does not go with --mod')
    args.mod = args.mod or 'Hedgefire'
    return args


def map_for(args: argparse.Namespace) -> str:
    """The map asked for, else the four-start map when there is a teammate, else the default."""
    if args.map:
        return args.map
    return TEAM_MAP if args.ally_race else DEFAULT_MAP


def start(args: argparse.Namespace) -> dict:
    """What the command line asks for."""
    map_name = map_for(args)
    executable = STOCK_EXECUTABLE if args.stock_executable else EXECUTABLE
    check_deployment = not args.no_deployment_check and args.game is None
    if args.frontend_screens is not None:
        return frontend(args.frontend_screens, args.movies, check_deployment, executable=executable, mod=args.mod,
                        sound=args.sound, timeout=args.timeout)
    if args.lobby:
        return lobby(check_deployment, executable=executable)
    if args.lan is not None:
        scene = 'options' if args.options else 'other-release' if args.other_release else args.stonewall
        if args.weapon_delivery:
            scene = 'weapon-delivery'
        return lan(args.lan, check_deployment, executable=executable, scene=scene, sound=args.sound)
    if args.play is not None:
        return play(args.play, map_name, args.race, args.enemy_race, check_deployment, args.ally_race, args.game_option, args.win_condition, executable=executable)
    if args.boots is not None:
        return boot_check(args.boots, args.timeout, check_deployment, executable=executable)
    return run(args.case, map_name, args.race, args.enemy_race, args.timeout, check_deployment, speed=args.speed, ally_race=args.ally_race,
               game_options=args.game_option, win_condition=args.win_condition, executable=executable, record=args.record, playback=args.playback,
               sound=args.sound, part=args.part, allies=args.allies)


def main() -> int:
    args = parse_args(sys.argv[1:])
    if args.game:
        use_game(args.game)
    try:
        if not game_running() and not args.apart:
            restore_size(configuration(), DISPLAY_RECORD)  # left by a scene whose runner was killed
        free_ended_games()
        with apart(args.apart) if args.apart else contextlib.nullcontext():
            result = start(args)
        if args.game and 'run_id' in result:
            result['game'] = str(args.game)
            (RUNS / result['run_id'] / 'result.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    except (OSError, RuntimeError, ValueError) as error:
        print(f'Runtime test not run: {error}', file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2))
    return 0 if result['passed'] else 1


if __name__ == '__main__':
    sys.exit(main())
