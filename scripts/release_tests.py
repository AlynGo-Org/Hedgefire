"""The runs in the game that a release passes before it goes out (docs/release.md, "The tests"). `scripts/release.py test` calls it.

tests/runtime/release-set.json lists them, each as a command line of run-runtime-test.py with the seconds it took; to these comes every map of config/maps.json,
loaded once. They run in raw game folders made from the release's payload (release_game.py), several beside each other (--apart). The results lie in
local/releases/<version>/tests.json with the digest of the payload they belong to, so that the work can be interrupted and goes on where it stopped.
"""
from __future__ import annotations

from collections.abc import Callable
import contextlib
import ctypes
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import threading
import time

from places import KIT
import release_game

SET = KIT / 'tests' / 'runtime' / 'release-set.json'
MAPS = KIT / 'config' / 'maps.json'
RUNNER = KIT / 'scripts' / 'run-runtime-test.py'
SLOTS = 3
BUSY = 0.75         # the share of the processor from which on no further game starts beside the first
MAP_SECONDS = 130   # what loading a map takes, for the order and the time limit
PATIENCE, LEAST = 5, 600  # a run may take so many times its usual seconds, and always this long: other work may share the computer
NOT_RUN = 2         # the runner's exit code when it did not start
WAIT = 60           # seconds until it is asked again while the player's own game runs


@dataclass(frozen=True)
class Run:
    line: str                     # the arguments of run-runtime-test.py
    seconds: float
    community_maps: bool = False  # it stands on a map that is not in the release
    alone: bool = False           # nothing else may run meanwhile


def digest(manifest: dict) -> str:
    """One hash for everything a payload puts into the game folder or needs for it, whatever its version is called."""
    files = sorted(f"{file['path'].lower()} {file['sha256']}" for file in [*manifest['files'], *manifest['extras']])
    return hashlib.sha256('\n'.join(files).encode('utf-8')).hexdigest()


def load_set(path: Path = SET, maps: Path = MAPS) -> list[Run]:
    listed = [Run(**entry) for entry in json.loads(path.read_text(encoding='utf-8'))['runs']]
    names = json.loads(maps.read_text(encoding='utf-8'))['maps']
    return [*listed, *(Run(f'map_loads --map "{name}"' if ' ' in name else f'map_loads --map {name}', MAP_SECONDS) for name in names)]


class Results:
    """What has run so far. A result counts for the payload it was made with."""

    def __init__(self, path: Path, payload: str):
        self.path, self.payload, self.lock = path, payload, threading.Lock()
        self.runs = json.loads(path.read_text(encoding='utf-8'))['runs'] if path.is_file() else {}

    def of(self, run: Run) -> dict | None:
        found = self.runs.get(run.line)
        return found if found and self.payload in found['payloads'] else None

    def add(self, run: Run, result: dict) -> None:
        with self.lock:
            self.runs[run.line] = {'payloads': [self.payload], **result}
            self.save()

    def keep(self, lines: Callable[[str], bool], reason: str) -> int:
        """Take what passed with an earlier payload as passed with this one, because what changed since does not touch it. The reason stays with it."""
        kept = 0
        for line, found in self.runs.items():
            if found['passed'] and self.payload not in found['payloads'] and lines(line):
                found['payloads'].append(self.payload)
                found['kept_because'] = reason
                kept += 1
        self.save()
        return kept

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        new = self.path.with_suffix('.new')
        new.write_text(json.dumps({'runs': dict(sorted(self.runs.items()))}, indent=1) + '\n', encoding='utf-8')
        new.replace(self.path)


def processor_share(seconds: float = 3) -> float:
    """How much of the processor was in use for some seconds, from 0 to 1."""
    def times() -> list[int]:
        read = [ctypes.c_ulonglong() for _ in range(3)]  # idle, kernel (which includes idle), user
        ctypes.windll.kernel32.GetSystemTimes(*(ctypes.byref(one) for one in read))
        return [one.value for one in read]
    before = times()
    time.sleep(seconds)
    idle, kernel, user = (after - earlier for after, earlier in zip(times(), before, strict=True))
    return 1 - idle / max(1, kernel + user)


def once(run: Run, folder: Path, slot: int | None) -> dict:
    """One run in the game: whether it passed, and where its artifacts lie. It waits while the player's own game runs."""
    apart = [] if slot is None else ['--apart', str(slot)]
    limit = [] if any(arg in run.line for arg in ('--timeout', '--lan', '--lobby', '--boots')) else ['--timeout', str(round(max(LEAST, run.seconds * PATIENCE)))]
    command = [sys.executable, str(RUNNER), *shlex.split(run.line), '--game', str(folder), *apart, *limit]
    while True:
        done = subprocess.run(command, cwd=KIT, capture_output=True, text=True, encoding='utf-8', errors='replace', check=False)
        if done.returncode != NOT_RUN or 'is running' not in done.stderr:
            break
        time.sleep(WAIT)
    if '{\n' not in done.stdout:
        return {'passed': False, 'run_id': None, 'seconds': 0, 'failures': [(done.stderr.strip().splitlines() or [f'exit code {done.returncode}'])[-1]]}
    result = json.loads(done.stdout[done.stdout.index('{\n'):])
    checks = result.get('checks')  # a case counts them, a LAN match lists them
    failures = result.get('failures') or []
    if not failures and isinstance(checks, list):
        failures = [check['name'] for check in checks if not check['ok']]
    return {'passed': result['passed'], 'run_id': result['run_id'], 'seconds': result.get('seconds') or 0, 'failures': failures or ([] if result['passed'] else [str(result.get('status', 'not passed'))])}


def go(runs: list[Run], results: Results, folder_of: Callable[[int, bool], Path], *, slots: int = SLOTS, play: Callable[[Run, Path, int | None], dict] = once,
       busy: Callable[[], float] = processor_share, say: Callable[[str], None] = print, retry_failed: bool = False) -> list[Run]:
    """Everything of the list that has no result for this payload yet; what fails is tried a second time. Returns what failed."""
    if not 1 <= slots <= SLOTS:
        raise ValueError(f'Use between 1 and {SLOTS} slots.')
    waiting = sorted((run for run in runs if results.of(run) is None or retry_failed and not results.of(run)['passed']), key=lambda run: -run.seconds)
    beside, alone = [run for run in waiting if not run.alone], [run for run in waiting if run.alone]
    done, lock = len(runs) - len(waiting), threading.Lock()
    stopped: list[BaseException] = []

    def test(run: Run, slot: int | None) -> None:
        nonlocal done
        folder = folder_of(slot or 1, run.community_maps)
        first = play(run, folder, slot)
        # A crash during the counted starts cannot be hidden by repeating the batch.
        result = first if first['passed'] or run.line.startswith('--boots ') else {**play(run, folder, slot), 'first_try': first}
        results.add(run, result)
        with lock:
            done += 1
            say(f"[{done}/{len(runs)}] {'ok' if result['passed'] else 'FAILED':6} {result['seconds']:5.0f} s  {run.line}  {result['run_id'] or ''}"
                + (f"  {'; '.join(result['failures'][:2])[:200]}" if not result['passed'] else '  (second try)' if 'first_try' in result else ''))

    def work(slot: int) -> None:
        try:
            while not stopped:
                while slot > 1 and beside and busy() > BUSY:  # the first goes on whatever else this computer does
                    time.sleep(WAIT / 4)
                with lock:
                    run = beside.pop(0) if beside else None
                if run is None:
                    return
                test(run, slot)
        except BaseException as error:  # noqa: BLE001 - handed to the caller, who raises it
            stopped.append(error)

    workers = [threading.Thread(target=work, args=(slot,), daemon=True) for slot in range(1, slots + 1)]
    for worker in workers:
        worker.start()
        time.sleep(0 if play is not once else 2)
    for worker in workers:
        worker.join()
    if stopped:
        raise stopped[0]
    for run in alone:
        test(run, None)
    return [run for run in runs if not (results.of(run) or {}).get('passed')]


def folders(root: Path, payload: Path) -> Callable[[int, bool], Path]:
    """The raw game folder of a slot, made when it is first asked for; one with the community maps of this computer beside it."""
    lock = threading.Lock()
    fingerprint = digest(json.loads((payload / 'payload-manifest.json').read_text(encoding='utf-8')))

    def folder_of(slot: int, community_maps: bool) -> Path:
        folder = root / f"{slot}{'-maps' if community_maps else ''}"
        with lock:
            marker = folder / release_game.MARKER
            if not marker.is_file() or json.loads(marker.read_text(encoding='utf-8')).get('payload_digest') != fingerprint or not (folder / 'launcher-sync.json').is_file():
                release_game.from_launcher(folder, payload, fingerprint, community_maps=community_maps)
        return folder
    return folder_of


def remove_folders(root: Path) -> None:
    """The game folders of the slots, once nothing runs in them; they are hard links and what the runs left."""
    for folder in root.iterdir() if root.is_dir() else ():
        if (folder / release_game.MARKER).is_file():
            shutil.rmtree(folder)
    with contextlib.suppress(OSError):
        root.rmdir()
