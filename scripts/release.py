"""Pack a Hedgefire release: the launcher with the mod payload inside one Velopack package.

    python scripts/release.py status | prepare | test | publish
    python scripts/release.py VERSION --notes FILE [--feed-dir DIR] [--feed-url URL] [--package-id ID]
    python scripts/release.py VERSION --payload-only     the payload alone, of the source as it stands,
                                                         to run it in the game (release_game.py)

Refused unless: the tree is clean and on main or the matching hotfix, the identity check is clean (tracked files and Git
history), manage.py check is ok, the notes file has content, and VERSION is greater than the
newest release in the feed. Then: the launcher's tests, a self-contained win-x64 publish with the
licences of its packages (licences.py), the payload (exactly what manage.py deploy installs, minus
config/release.json's exclusions, looked through by the identity check and packed into archives by
archives.py) with its manifest, launcher-config.json and the notes, an identity check over the
published folder, and vpk pack into the feed folder. Without --feed-dir the feed folder is local/releases/feed, first filled by
vpk download github (the previous release, from which vpk makes the delta).
Only publish can send a tested release to GitHub. Steps and checks: docs/release.md.
"""
from __future__ import annotations

import argparse
import fnmatch
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from typing import Callable

import archives
import game_patch
import licences
import prerequisites
from places import KIT, RELEASES, SOURCE

CONFIG = KIT / 'config' / 'release.json'
WORKSPACE = SOURCE
LAUNCHER = KIT / 'launcher'
MANIFEST = 'payload-manifest.json'

_SPEC = importlib.util.spec_from_file_location('manage', Path(__file__).with_name('manage.py'))
manage = importlib.util.module_from_spec(_SPEC)
sys.modules.setdefault('manage', manage)
_SPEC.loader.exec_module(manage)
MODULES = list(manage.MODULES)
PATCHES = 'patches'              # in the mod's source and in a payload
EXTRAS = (PATCHES, 'prerequisites')  # a payload's folders that serve the launcher and are not copied into the game
MOD = manage.NAME

Runner = Callable[..., subprocess.CompletedProcess]


class ReleaseError(Exception):
    """A precondition or step failed; the message says which and what to do."""


def run(command: list, cwd: Path | None = None, env: dict | None = None) -> subprocess.CompletedProcess:
    return subprocess.run([str(part) for part in command], cwd=cwd, env=env, capture_output=True, text=True, check=False)


def load_config(path: Path = CONFIG) -> dict:
    return json.loads(path.read_text(encoding='utf-8'))


def build_payload(out: Path, workspace: Path = WORKSPACE, exclude: list[str] | None = None) -> list[Path]:
    """Copy the deploy set into `out` as it lies in the game folder, leaving out excluded paths. The game's two programs are not in it: their patches are, in
    `patches/`, and the launcher makes the programs from the player's own files."""
    if out.exists():
        shutil.rmtree(out)
    copied = []
    patches = sorted((workspace / PATCHES).glob('*.json'))
    programs = {game_patch.read(patch)['target'] for patch in patches}
    for patch in patches:
        (out / PATCHES).mkdir(parents=True, exist_ok=True)
        copied.append(Path(shutil.copy2(patch, out / PATCHES / patch.name)))
    for source, target in manage.deployment_files(workspace, Path('.')):
        relative = target.as_posix()
        if relative in programs or any(fnmatch.fnmatch(relative, pattern) for pattern in exclude or []):
            continue
        destination = out / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, destination)
        copied.append(destination)
    return copied


def generated_paths(payload: Path) -> list[str]:
    """The artwork alias paths the launcher rewrites on every Play, which the package does not hold."""
    catalog_path = payload / MOD / 'Branding' / 'catalog.json'
    if not catalog_path.is_file():
        return []
    catalog = json.loads(catalog_path.read_text(encoding='utf-8'))
    return sorted(f"{MOD}/{target['path']}" for surface in catalog['surfaces'].values() for target in surface['targets'])


def build_manifest(payload: Path, version: str, game_version: str) -> dict:
    """The launcher's payload-manifest.json (Core/Payload/PayloadManifest.cs): every file that goes into the game folder with size and SHA-256; the descriptors; the
    programs that are made there from the game's own files, and with which patch; the files that serve the launcher only; and the artwork alias paths."""
    files, extras = [], []
    for path in sorted(payload.rglob('*')):
        relative = path.relative_to(payload).as_posix()
        if path.is_file() and relative != MANIFEST:
            data = path.read_bytes()
            (extras if relative.split('/')[0] in EXTRAS else files).append({'path': relative, 'size': len(data), 'sha256': hashlib.sha256(data).hexdigest()})
    patches = {f'{PATCHES}/{file.name}': game_patch.read(file) for file in sorted((payload / PATCHES).glob('*.json'))}
    return {
        'version': version,
        'game_version': game_version,
        'mod_folder': MOD,
        'descriptors': sorted(path.name for path in payload.glob('*.module')),
        'patched': [{'path': patch['target'], 'base': patch['base'], 'kept': f"{patch['base']}.original" if patch['target'] == patch['base'] else None, 'patch': name}
                    for name, patch in patches.items()],
        'files': files,
        'extras': extras,
        'generated': generated_paths(payload),
    }


def make_payload(payload: Path, version: str, config: dict, workspace: Path, run: Runner, *, local_identity: bool = True) -> dict:
    """The payload folder of a release: the deploy set, looked through for forbidden terms while it is still text, packed into archives, and its
    manifest. Returns what is in it, for the summary."""
    copied = build_payload(payload, workspace, config['exclude'])
    if config.get('prerequisites'):
        prerequisites.stage(config['prerequisites'], payload)
    if local_identity:
        step(run([sys.executable, KIT / 'scripts' / 'check-identity.py', '--dir', payload], cwd=KIT), 'The identity check over the payload')
    try:
        packed = archives.pack(payload, MOD, config['archives'], generated_paths(payload))
    except archives.ArchiveError as error:
        raise ReleaseError(f'Packing the archives: {error}') from error
    manifest = build_manifest(payload, version, config['game_version'])
    (payload / MANIFEST).write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8')
    return {'source_files': len(copied), 'payload_files': len(manifest['files']), 'archives': len(packed['archives'])}


def version_key(version: str) -> tuple:
    """Semantic-version order: numbers compared as numbers, a pre-release below its release."""
    match = re.fullmatch(r'(\d+)\.(\d+)\.(\d+)(?:-([0-9A-Za-z.-]+))?', version)
    if not match:
        raise ReleaseError(f'"{version}" is not a version like 1.2.3 or 1.2.3-rc1.')
    major, minor, patch, pre = match.groups()
    pre_key = (1,) if pre is None else (0, *((0, int(part)) if part.isdigit() else (1, part) for part in pre.split('.')))
    return int(major), int(minor), int(patch), pre_key


def is_newer(version: str, than: str) -> bool:
    return version_key(version) > version_key(than)


def newest_in_feed(feed_dir: Path, channel: str) -> str | None:
    feed = feed_dir / f'releases.{channel}.json'
    if not feed.is_file():
        return None
    versions = [asset['Version'] for asset in json.loads(feed.read_text(encoding='utf-8')).get('Assets', [])]
    return max(versions, key=version_key) if versions else None


def check_preconditions(version: str, notes: Path, run: Runner) -> None:
    if not notes.is_file() or not notes.read_text(encoding='utf-8').strip():
        raise ReleaseError(f'The release notes {notes} are missing or empty; write them first.')
    version_key(version)
    branch = run(['git', 'rev-parse', '--abbrev-ref', 'HEAD'], cwd=KIT).stdout.strip()
    from release_flow import allowed_branch
    if not allowed_branch(branch, version):
        raise ReleaseError(f'Releases are made from main or hotfix/{version}; this is {branch}.')
    if run(['git', 'status', '--porcelain'], cwd=KIT).stdout.strip():
        raise ReleaseError('The tree has uncommitted changes; commit or stash them first.')
    identity = run([sys.executable, KIT / 'scripts' / 'check-identity.py', '--tracked', '--git'], cwd=KIT)
    if identity.returncode != 0:
        raise ReleaseError('The identity check found forbidden terms in tracked files or history (scripts/check-identity.py).')
    check = run([sys.executable, KIT / 'scripts' / 'manage.py', 'check'], cwd=KIT)
    try:
        ok = json.loads(check.stdout).get('ok') is True
    except json.JSONDecodeError:
        ok = False
    if not ok:
        raise ReleaseError('manage.py check failed; deploy and fix the kit first.')


def step(result: subprocess.CompletedProcess, what: str) -> subprocess.CompletedProcess:
    if result.returncode != 0:
        detail = (result.stderr or result.stdout or '').strip().splitlines()[-5:]
        raise ReleaseError(f'{what} failed (exit {result.returncode}): ' + ' | '.join(detail))
    return result


def release(version: str, notes: Path, *, feed_dir: Path | None = None, feed_url: str | None = None,
            package_id: str | None = None, publish: bool = False, run: Runner = run,
            workspace: Path = WORKSPACE, work_root: Path = RELEASES) -> dict:
    config = load_config()
    channel = config['channel']
    # vpk and dotnet run in launcher/, so every path is made absolute before it reaches them.
    notes, workspace, work_root = notes.resolve(), workspace.resolve(), work_root.resolve()
    feed_dir = feed_dir.resolve() if feed_dir is not None else None
    check_preconditions(version, notes, run)

    feed = feed_dir or work_root / 'feed'
    feed.mkdir(parents=True, exist_ok=True)
    if feed_dir is None:
        step(run(['dotnet', 'vpk', 'download', 'github', '--repoUrl', config['repository'], '--outputDir', feed,
                  '--channel', channel], cwd=LAUNCHER), 'Downloading the previous release')
    newest = newest_in_feed(feed, channel)
    if newest is not None and not is_newer(version, newest):
        raise ReleaseError(f'Version {version} must be greater than the newest release in the feed, {newest}.')

    if publish:
        raise ReleaseError('Direct uploads are disabled. Use release.py publish after the release tests.')
    return package(version, notes, feed, feed_url or config['feed'], package_id or config['package_id'], config, run, workspace, work_root)


def package(version: str, notes: Path, feed: Path, feed_url: str, package_id: str, config: dict, run: Runner,
            workspace: Path, work_root: Path, *, test_launcher: bool = True, expected: str | None = None, ci: bool = False) -> dict:
    """Build local files only. CI also requires the exact digest of the tested payload."""
    channel = config['channel']
    version_key(version)
    work = work_root / version
    publish_dir = work / 'publish'
    if publish_dir.exists():
        shutil.rmtree(publish_dir)
    if test_launcher:
        step(run(['dotnet', 'test', LAUNCHER / 'Hedgefire.Launcher.slnx', '-c', 'Release'], cwd=LAUNCHER), 'The launcher tests')
    step(run(['dotnet', 'publish', LAUNCHER / 'src' / 'Hedgefire.Launcher', '-c', 'Release', '-r', 'win-x64', '--self-contained',
              f'-p:Version={version}', '-o', publish_dir], cwd=LAUNCHER), 'Publishing the launcher')

    try:
        licences.write(publish_dir)
    except licences.LicenceError as error:
        raise ReleaseError(f'The licences: {error}') from error

    if ci and (os.environ.get('GITHUB_ACTIONS') != 'true' or expected is None):
        raise ReleaseError('The hosted build needs a tested digest and a GitHub runner.')
    payload = make_payload(publish_dir / 'payload', version, config, workspace, run, local_identity=not ci)
    import release_tests
    digest = release_tests.digest(json.loads((publish_dir / 'payload' / MANIFEST).read_text(encoding='utf-8')))
    if expected is not None and digest != expected:
        raise ReleaseError('This payload differs from the one that passed the release tests.')
    launcher_config = {'feed': feed_url or config['feed'], 'skip_movies': False}
    (publish_dir / 'launcher-config.json').write_text(json.dumps(launcher_config, indent=2) + '\n', encoding='utf-8')
    shutil.copyfile(notes, publish_dir / 'release-notes.md')
    if not ci:
        step(run([sys.executable, KIT / 'scripts' / 'check-identity.py', '--dir', publish_dir], cwd=KIT),
             'The identity check over the published launcher and payload')

    step(run(['dotnet', 'vpk', 'pack', '--packId', package_id or config['package_id'], '--packVersion', version,
              '--packDir', publish_dir, '--mainExe', config['main_exe'], '--packTitle', config['title'],
              '--packAuthors', config['authors'], '--icon', KIT / config['icon'], '--releaseNotes', notes,
              '--splashImage', LAUNCHER / 'src' / 'Hedgefire.Launcher' / 'Assets' / 'wordmark.png',
              '--splashProgressColor', '#C4581C', '--noPortable', '--channel', channel, '--outputDir', feed,
              *(['--shortcuts', 'None'] if package_id.endswith('.E2E') else [])], cwd=LAUNCHER), 'Packing the release')

    setup = feed / f'{package_id}-{channel}-Setup.exe'
    if setup.is_file() and package_id == config['package_id']:
        setup.replace(feed / 'Hedgefire-Setup.exe')
    check_sizes(feed)
    return {'version': version, 'feed': str(feed), **payload, 'digest': digest, 'published': False}


def check_sizes(feed: Path, limit: int = 2 ** 31) -> None:
    for asset in feed.iterdir():
        if asset.is_file() and asset.stat().st_size >= limit:
            raise ReleaseError(f'{asset.name} reaches the release asset size limit.')


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if argv and argv[0] in ('status', 'prepare', 'test', 'publish'):
        import release_flow
        return release_flow.main(argv)
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('version')
    parser.add_argument('--notes', type=Path)
    parser.add_argument('--payload-only', action='store_true',
                        help='make local/releases/VERSION/publish/payload of the source as it stands and nothing else, to run it in the game (scripts/release_game.py)')
    parser.add_argument('--feed-dir', type=Path, help='a local feed folder instead of local/releases/feed and the download (end-to-end test)')
    parser.add_argument('--feed-url', help="the feed the packed launcher reads instead of config/release.json's feed")
    parser.add_argument('--package-id', help="instead of config/release.json's package id (end-to-end test)")
    parser.add_argument('--publish', action='store_true', help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    if args.notes is None and not args.payload_only:
        parser.error('a release needs --notes')
    try:
        if args.payload_only:
            version_key(args.version)
            payload = RELEASES / args.version / 'publish' / 'payload'
            summary = {'payload': str(payload), **make_payload(payload, args.version, load_config(), WORKSPACE, run)}
        else:
            summary = release(args.version, args.notes, feed_dir=args.feed_dir, feed_url=args.feed_url,
                              package_id=args.package_id, publish=args.publish)
    except ReleaseError as error:
        print(json.dumps({'ok': False, 'error': str(error)}))
        return 1
    print(json.dumps({'ok': True, **summary}))
    return 0


if __name__ == '__main__':
    sys.modules.setdefault('release', sys.modules[__name__])
    sys.exit(main())
