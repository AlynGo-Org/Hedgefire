"""End-to-end update test of the release pipeline on this PC, without a window (docs/release.md).

Packs three test releases, 0.0.1-e2e to 0.0.3-e2e under the package id AlynGame.Hedgefire.E2E,
with scripts/release.py into a local feed. A local HTTP server serves only the newest release's
files, as GitHub's releases/latest/download/ does, and the packed launchers read it. The test
installs 0.0.1 silently and drives the installed launcher headless:

1. sync into a fake game folder that holds the published 1.0.1, a release of loose files, as its
   launcher left it: the folder matches 0.0.1's manifest, and nothing of the old one is left;
2. with 0.0.2 served, update applies the delta; sync then matches 0.0.2;
3. after uninstalling and reinstalling 0.0.1, with 0.0.3 served (two versions ahead), update
   falls back to the full package; sync then matches 0.0.3;
4. uninstall puts the game's own executable back and leaves no install folder and no new shortcut.

The test's package has data folders of its own (Hedgefire.E2E, Core/LauncherPaths.cs); the player's launcher and its settings are
never touched.

Uses a small workspace with the real patches, five module files and a test marker. Needs the package of 1.0.1 in local/releases/feed, and
a few minutes. Not part of the fast suite. The result goes to local/releases/e2e-<stamp>/result.json,
in a folder of test data that is best deleted afterwards.

    python tests/scripts/release_e2e.py
"""
from __future__ import annotations

import ctypes
from datetime import datetime, timezone
import functools
import hashlib
import http.server
import importlib.util
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import threading
import time
from urllib.parse import unquote
import zipfile

from kit import SCRIPTS
from places import GAME, RELEASES

PACKAGE = 'AlynGame.Hedgefire.E2E'
VERSIONS = ('0.0.1-e2e', '0.0.2-e2e', '0.0.3-e2e')
INSTALL = RELEASES / PACKAGE
MARKER = Path('Hedgefire') / 'Data' / 'e2e-release.txt'
OWNED = Path('Hedgefire') / 'launcher-owned.json'
DATA = [Path(os.environ[folder]) / 'AlynGame' / 'Hedgefire.E2E' for folder in ('APPDATA', 'LOCALAPPDATA')]  # the test launcher's settings; its logs and hashes

_SPEC = importlib.util.spec_from_file_location('release', SCRIPTS.joinpath('release.py'))
release = importlib.util.module_from_spec(_SPEC)
sys.modules.setdefault('release', release)
_SPEC.loader.exec_module(release)


LOOSE = release.RELEASES / 'feed' / 'AlynGame.Hedgefire-1.0.1-full.nupkg'  # the last release of loose files, as it was published


class Feed:
    """A local HTTP server for one folder of release files, remembering every request."""

    def __init__(self, folder: Path):
        self.folder = folder
        self.requests: list[tuple[str, int]] = []
        with socket.socket() as probe:
            probe.bind(('127.0.0.1', 0))
            self.port = probe.getsockname()[1]
        requests = self.requests

        class Handler(http.server.SimpleHTTPRequestHandler):
            def log_request(self, code='-', size='-'):
                requests.append((self.path.split('?')[0], int(code) if str(code).isdigit() else 0))

            def log_message(self, *args):
                pass

        self.server = http.server.ThreadingHTTPServer(('127.0.0.1', self.port), functools.partial(Handler, directory=str(folder)))
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    @property
    def url(self) -> str:
        return f'http://127.0.0.1:{self.port}/'

    def serve(self, feed: Path, version: str) -> list[str]:
        """Only what the newest GitHub release holds: the feed file and this version's packages."""
        for old in self.folder.iterdir():
            old.unlink()
        names = ['releases.win.json', *(path.name for path in feed.glob(f'*-{version}-*.nupkg'))]
        for name in names:
            shutil.copyfile(feed / name, self.folder / name)
        return names


def shortcuts() -> set[str]:
    buffer = ctypes.create_unicode_buffer(260)
    ctypes.windll.shell32.SHGetFolderPathW(None, 0x10, None, 0, buffer)  # CSIDL_DESKTOPDIRECTORY
    start = Path(os.environ['APPDATA']) / 'Microsoft' / 'Windows' / 'Start Menu' / 'Programs'
    return {str(path) for folder in (Path(buffer.value), start) for path in folder.glob('Hedgefire*.lnk')}


def stock_executable() -> Path:
    """The game's own file: on the development PC Hedgefire's build stands in its place, and it is kept beside it."""
    kept = GAME / 'RelicCOH.exe.original'
    return kept if kept.is_file() else GAME / 'RelicCOH.exe'


def fake_game(root: Path) -> Path:
    """A game folder as the launcher needs it, which the test launcher's settings name."""
    root.mkdir(parents=True)
    shutil.copyfile(stock_executable(), root / 'RelicCOH.exe')
    shutil.copyfile(GAME / 'WW2Mod.dll', root / 'WW2Mod.dll')
    DATA[0].mkdir(parents=True, exist_ok=True)
    (DATA[0] / 'settings.json').write_text(json.dumps({'game_root': str(root)}), encoding='utf-8')
    (root / 'RelicCoH.module').write_text('[global]\n', encoding='ascii')
    (root / 'WW2' / 'Archives').mkdir(parents=True)
    (root / 'WW2' / 'Archives' / 'WW2Data.sga').write_bytes(b'')
    return root


def loose_release(game: Path) -> int:
    """The mod in the game folder as the launcher of 1.0.1 left it. How many files that are."""
    prefix = 'lib/app/payload/'
    with zipfile.ZipFile(LOOSE) as package:
        names = [name for name in package.namelist() if name.startswith(prefix) and not name.endswith(('/', release.MANIFEST))]
        for name in names:
            target = game / unquote(name.removeprefix(prefix))
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(package.read(name))
    (game / OWNED).write_text(json.dumps({'owner': 'Hedgefire launcher', 'version': '1.0.1', 'claimed_utc': '2026-11-21T22:00:00.0000000Z'}), encoding='utf-8')
    return len(names)


def headless(command: str, game: Path, result: Path) -> tuple[int, dict]:
    exe = INSTALL / 'current' / 'Hedgefire.exe'
    process = subprocess.run([str(exe), '--headless', command, '--game-root', str(game), '--result', str(result)],
                             capture_output=True, timeout=900, check=False)
    report = json.loads(result.read_text(encoding='utf-8')) if result.is_file() else {}
    return process.returncode, report


def installed_version() -> str | None:
    manifest = INSTALL / 'current' / 'payload' / release.MANIFEST
    return json.loads(manifest.read_text(encoding='utf-8'))['version'] if manifest.is_file() else None


def wait_for(condition, seconds: float) -> bool:
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        if condition():
            return True
        time.sleep(1)
    return condition()


def matches_manifest(game: Path) -> list[str]:
    """Problems between the fake game folder and the installed release's manifest (empty = match)."""
    manifest = json.loads((INSTALL / 'current' / 'payload' / release.MANIFEST).read_text(encoding='utf-8'))
    problems = []
    for entry in manifest['files']:
        target = game / entry['path']
        if not target.is_file():
            problems.append(f"missing {entry['path']}")
        elif target.stat().st_size != entry['size'] or hashlib.sha256(target.read_bytes()).hexdigest() != entry['sha256']:
            problems.append(f"different {entry['path']}")
    for patch in manifest['patched']:
        expected = json.loads((INSTALL / 'current' / 'payload' / patch['patch']).read_text(encoding='utf-8'))['result_sha256']
        if hashlib.sha256((game / patch['path']).read_bytes()).hexdigest() != expected:
            problems.append(f"different {patch['path']}")
    owned = game / OWNED
    if not owned.is_file() or json.loads(owned.read_text(encoding='utf-8'))['version'] != manifest['version']:
        problems.append('ownership marker missing or stale')
    known = {entry['path'].lower() for entry in manifest['files'] + manifest['patched']} | {path.lower() for path in manifest['generated']} | {OWNED.as_posix().lower()}
    for path in sorted((game / 'Hedgefire').rglob('*')):
        relative = path.relative_to(game).as_posix()
        if path.is_file() and relative.lower() not in known:
            problems.append(f'left over {relative}')
        elif path.is_dir() and not any(path.iterdir()):
            problems.append(f'empty folder {relative}')
    return problems


def install(setup: Path) -> None:
    subprocess.run([str(setup), '--silent', '--installto', str(INSTALL)], capture_output=True, timeout=600, check=True)
    if not wait_for(lambda: (INSTALL / 'current' / 'Hedgefire.exe').is_file(), 60):
        raise RuntimeError('The silent install left no launcher.')


def own_executable(game: Path) -> bool:
    """Whether the folder has the game's own executable again and no copy of it."""
    return (game / 'RelicCOH.exe').read_bytes() == stock_executable().read_bytes() and not (game / 'RelicCOH.exe.original').exists()


def uninstall() -> None:
    if (INSTALL / 'Update.exe').is_file():
        subprocess.run([str(INSTALL / 'Update.exe'), '--silent', 'uninstall'], capture_output=True, timeout=300, check=False)
    wait_for(lambda: not INSTALL.exists(), 120)


class Checks:
    def __init__(self):
        self.lines: list[dict] = []

    def __call__(self, name: str, passed: bool, detail: object = None) -> bool:
        self.lines.append({'check': name, 'passed': bool(passed), 'detail': detail})
        print(('PASS ' if passed else 'FAIL ') + name + ('' if detail in (None, '', []) else f': {detail}'), flush=True)
        return passed

    @property
    def passed(self) -> bool:
        return all(line['passed'] for line in self.lines)


def main() -> int:
    stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    work = release.RELEASES / f'e2e-{stamp}'
    feed_dir, served, workspace = work / 'feed', work / 'served', work / 'workspace'
    for folder in (feed_dir, served):
        folder.mkdir(parents=True)
    check = Checks()
    shortcuts_before = shortcuts()
    if any(path.exists() for path in [*DATA, INSTALL, Path(os.environ['LOCALAPPDATA']) / PACKAGE]):
        raise RuntimeError('A prior E2E install or settings folder exists. Inspect it before another test.')
    os.environ['TEMP'] = os.environ['TMP'] = str(work)
    config = {**release.load_config(), 'prerequisites': [], 'title': 'Hedgefire E2E'}
    notes = work / 'notes.md'
    notes.write_text('- End-to-end test release\n', encoding='utf-8')
    (workspace / MARKER.parent).mkdir(parents=True)
    for name in release.MODULES:
        shutil.copyfile(release.WORKSPACE / name, workspace / name)
    shutil.copytree(release.WORKSPACE / 'patches', workspace / 'patches')
    feed = Feed(served)
    setups = {}
    try:
        for version in VERSIONS:
            (workspace / MARKER).write_text(version + '\n', encoding='utf-8')
            print(f'Building {version}', flush=True)
            summary = release.package(version, notes, feed_dir, feed.url, PACKAGE, config, release.run, workspace, work, test_launcher=False)
            setup = feed_dir / f'{PACKAGE}-win-Setup.exe'
            setups[version] = work / f'setup-{version}.exe'
            shutil.copyfile(setup, setups[version])
            check(f'packed {version}', True, summary['payload_files'])
            if version == VERSIONS[0]:
                feed.serve(feed_dir, version)
                install(setups[version])
                check('installed 0.0.1 silently', installed_version() == version, installed_version())
                game = fake_game(work / 'game-1')
                check('the game folder holds the loose 1.0.1', loose_release(game) == 463)
                code, report = headless('sync', game, work / 'sync-1.json')
                check('sync 0.0.1', code == 0 and report.get('status') == 'ok', report)
                check('game folder matches 0.0.1', not matches_manifest(game), matches_manifest(game))
            elif version == VERSIONS[1]:
                feed.requests.clear()
                check('served only the newest release', True, feed.serve(feed_dir, version))
                code, report = headless('update', game, work / 'update-2.json')
                check('update to 0.0.2 started', code == 0 and report.get('applied_version') == version, report)
                check('0.0.2 applied', wait_for(lambda: installed_version() == version, 180), installed_version())
                deltas = [path for path, status in feed.requests if path.endswith('-delta.nupkg') and status == 200]
                fulls = [path for path, status in feed.requests if path.endswith('-full.nupkg') and status == 200]
                check('applied as a delta', bool(deltas) and not fulls, feed.requests)
                code, report = headless('sync', game, work / 'sync-2.json')
                check('sync 0.0.2', code == 0 and report.get('status') == 'ok', report)
                check('game folder matches 0.0.2', not matches_manifest(game), matches_manifest(game))
            else:
                check("Hedgefire's executable is in place, the game's own kept", not own_executable(game) and (game / 'RelicCOH.exe.original').is_file())
                uninstall()
                check("uninstalled: the game's own executable is back", own_executable(game))
                check('mod and descriptors removed', not (game / 'Hedgefire').exists() and not list(game.glob('Hedgefire*.module')))
                install(setups[VERSIONS[0]])
                check('reinstalled 0.0.1', installed_version() == VERSIONS[0], installed_version())
                feed.requests.clear()
                check('served only the newest release', True, feed.serve(feed_dir, version))
                game = fake_game(work / 'game-3')
                code, report = headless('update', game, work / 'update-3.json')
                check('update from two versions behind started', code == 0 and report.get('applied_version') == version, report)
                check('0.0.3 applied', wait_for(lambda: installed_version() == version, 180), installed_version())
                fulls = [path for path, status in feed.requests if path.endswith(f'-{version}-full.nupkg') and status == 200]
                check('fell back to the full package', bool(fulls), feed.requests)
                code, report = headless('sync', game, work / 'sync-3.json')
                check('sync 0.0.3', code == 0 and report.get('status') == 'ok', report)
                check('game folder matches 0.0.3', not matches_manifest(game), matches_manifest(game))
    except (release.ReleaseError, RuntimeError, subprocess.SubprocessError, OSError) as error:
        check('ran to the end', False, f'{type(error).__name__}: {error}')
    finally:
        uninstall()
        feed.server.shutdown()
        check('uninstalled: no install folder', not INSTALL.exists())
        for folder in DATA:
            if folder.exists() and folder.resolve() == folder.absolute() and folder.name == 'Hedgefire.E2E':
                shutil.rmtree(folder)
        check('uninstalled: no new shortcut', shortcuts() == shortcuts_before, sorted(shortcuts() - shortcuts_before))
    result = {'run': f'e2e-{stamp}', 'passed': check.passed, 'checks': check.lines}
    (work / 'result.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'run': result['run'], 'passed': result['passed']}))
    return 0 if check.passed else 1


if __name__ == '__main__':
    sys.exit(main())
