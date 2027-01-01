"""Tag a verified release, wait for the hosted draft, then prove it on a raw game before publication."""
from __future__ import annotations

from datetime import date
import json
from pathlib import Path
import re
import subprocess
import sys
import time

import changelog
import draft_registration
import draft_shortcuts
from places import KIT, PLAY, RELEASES
import release
from release_flow import read, record_of, sha, unsafe, verify_payload, write
import release_game
import release_tests

REPO = 'AlynGo-Org/Hedgefire'
URL = f'https://github.com/{REPO}'
SETUP = 'Hedgefire-Setup.exe'


def command(*args: str) -> str:
    return subprocess.run(list(args), cwd=KIT, check=True, stdout=subprocess.PIPE, text=True, encoding='utf-8').stdout.strip()


def gh_json(*args: str):
    return json.loads(command('gh', *args))


def repository(info: dict) -> None:
    if info.get('nameWithOwner') != REPO or info.get('visibility') != 'PUBLIC':
        raise ValueError(f'The public repository must be {REPO}. Complete and verify the migration first.')


def tested(config: dict, tag: str) -> tuple[str, str]:
    evidence = config.get('tested', {})
    version, fingerprint = evidence.get('version', ''), evidence.get('payload_digest', '')
    if not re.fullmatch(r'\d+\.\d+\.\d+', version) or tag != 'v' + version or not re.fullmatch(r'[0-9a-f]{64}', fingerprint):
        raise ValueError('The tag and tested digest must refer to the same release.')
    return version, fingerprint


def compare(folder: Path, expected: dict[str, str]) -> None:
    for name, digest in expected.items():
        path = folder / name
        if Path(name).name != name or not path.is_file() or sha(path) != digest:
            raise ValueError(f'{name} is missing or changed.')


def wait_for_workflow(commit: str, tag: str) -> None:
    for _ in range(60):
        runs = gh_json('run', 'list', '-R', REPO, '--workflow', 'release.yml', '--commit', commit, '--event', 'push',
                       '--json', 'databaseId,headBranch,headSha')
        matching = [run for run in runs if run['headBranch'] == tag and run['headSha'] == commit]
        if matching:
            command('gh', 'run', 'watch', str(matching[0]['databaseId']), '-R', REPO, '--exit-status')
            return
        time.sleep(10)
    raise ValueError('No release workflow was found for this tag.')


def draft_hashes(tag: str) -> dict[str, str]:
    info = gh_json('release', 'view', tag, '-R', REPO, '--json', 'tagName,isDraft,assets')
    if not info['isDraft'] or info['tagName'] != tag:
        raise ValueError('Expected a draft of this tag.')
    names = {asset['name'] for asset in info['assets']}
    if not {SETUP, 'releases.win.json'} <= names or not any(name.endswith('-full.nupkg') for name in names):
        raise ValueError('Missing draft files.')
    expected = {}
    for entry in info['assets']:
        name = entry['name']
        if (not re.fullmatch(r'[a-zA-Z0-9._-]+', name) or name in ('.', '..') or name in expected
                or not re.fullmatch(r'sha256:[a-f0-9]{64}', entry.get('digest') or '')):
            raise ValueError('Unexpected asset name or missing SHA-256.')
        expected[name] = entry['digest'][7:]
    return expected


def draft_files(tag: str, folder: Path) -> dict[str, str]:
    expected = draft_hashes(tag)
    folder.mkdir(exist_ok=True, parents=True)
    command('gh', 'release', 'download', tag, '-R', REPO, '--dir', str(folder), '--clobber')
    compare(folder, expected)
    feed = read(folder / 'releases.win.json')['Assets']
    current = [asset for asset in feed if asset['Version'] == tag[1:]]
    if not any(asset['Type'] == 'Full' for asset in current) or not all(
            asset['FileName'] in expected and (asset.get('SHA256') or '').lower() == expected[asset['FileName']]
            for asset in current):
        raise ValueError('Draft feed and assets do not match.')
    return expected


def require_draft_smoke(smoke: dict) -> None:
    """A completed skirmish can still have a fatal graphics error on the way out."""
    detail = record_of(smoke)
    if (not smoke.get('run_id') or detail.get('run_id') != smoke['run_id']
            or detail.get('case') != 'smoke' or detail.get('map') != '2p_angoville farms'
            or detail.get('status') != 'exited' or detail.get('exit_code') != 0
            or any(item.get('passed') is not True or item.get('failures') or unsafe(item) for item in (smoke, detail))):
        raise ValueError('Draft game did not complete its skirmish with a clean exit.')


def verify_support_resource(current: Path, source: Path) -> None:
    """Check that the launcher contains the approved address without logging it."""
    if source.is_file():
        address = source.read_bytes().strip()
        if (not re.fullmatch(rb'0x[0-9a-fA-F]{40}', address) or address == b'0x' + b'0' * 40
                or address not in (current / 'Hedgefire.dll').read_bytes()):
            raise ValueError('The launcher support resource does not match the approved input.')


def prove_setup(root: Path, version: str, fingerprint: str) -> Path:
    install = root / 'draft-install'
    if install.exists():
        raise ValueError('A previous draft installation exists. Inspect it before another install.')
    setup = root / 'draft' / SETUP
    config = release.load_config()
    with draft_registration.preserve(install), draft_shortcuts.preserve(install, config['title'], config['main_exe']):
        subprocess.run([str(setup), '--silent', '--installto', str(install)], check=True, timeout=600)
    current = install / 'current'
    verify_support_resource(current, KIT / 'local/support/address.txt')
    payload = current / 'payload'
    if verify_payload(payload, version) != fingerprint:
        raise ValueError('Draft payload differs from the tested payload.')
    command(sys.executable, 'scripts/check-identity.py', '--dir', str(current))
    raw = root / 'draft-game'
    release_game.from_launcher(raw, payload, fingerprint)
    smoke = release_tests.once(release_tests.Run('smoke --map "2p_angoville farms"', 100), raw, 1)
    write(root / 'draft-smoke.json', smoke)
    require_draft_smoke(smoke)
    return payload


def publish_verified(version: str, fingerprint: str, notes: list[str] | None = None) -> dict:
    repository(gh_json('repo', 'view', REPO, '--json', 'nameWithOwner,visibility'))
    origin = command('git', 'remote', 'get-url', '--push', 'origin').removesuffix('.git')
    if origin not in (URL, 'git@github.com:' + REPO):
        raise ValueError('The push destination differs from the release repository.')
    tag, root = 'v' + version, RELEASES / version
    config = release.load_config()
    branch = command('git', 'branch', '--show-current')
    if config['repository'] != URL or branch not in ('main', 'hotfix/' + version):
        raise ValueError('Wrong repository or branch.')
    if command('git', 'status', '--porcelain'):
        raise ValueError('The release needs a clean working tree.')
    command(sys.executable, 'scripts/check-identity.py', '--push')
    pending = RELEASES / 'publishing.json'
    record = {'version': version, 'payload_digest': fingerprint}
    if pending.exists() and read(pending) != record:
        raise ValueError('A different publication is pending.')
    if changelog.next_version() == version:
        if command('git', 'tag', '--list', tag):
            raise ValueError('This tag already exists.')
        config['tested'] = {'version': version, 'payload_digest': fingerprint, 'known_issues': notes or []}
        tested(config, tag)
        write(pending, record)
        changelog.close(version, date.today())
        write(release.CONFIG, config)
        command('git', 'commit', '-m', 'Release ' + version, '--', 'CHANGELOG.md', 'config/release.json')
        command('git', 'tag', tag)
    if tested(release.load_config(), tag) != (version, fingerprint):
        raise ValueError('Release evidence changed.')
    commit = command('git', 'rev-parse', 'HEAD')
    if commit != command('git', 'rev-parse', tag + '^{commit}'):
        raise ValueError('The tag no longer points at this commit.')
    command('git', 'push', '--atomic', 'origin', 'HEAD:refs/heads/' + branch, 'refs/tags/' + tag)
    wait_for_workflow(commit, tag)
    expected = draft_files(tag, root / 'draft')
    payload = prove_setup(root, version, fingerprint)
    compare(root / 'draft', expected)
    if expected != draft_hashes(tag):
        raise ValueError('Draft files changed during the game test.')
    command('gh', 'release', 'edit', tag, '-R', REPO, '--draft=false', '--latest')
    public = root / 'public'
    command('gh', 'release', 'download', tag, '-R', REPO, '--dir', str(public), '--clobber')
    compare(public, expected)
    release_game.from_launcher(PLAY, payload, fingerprint)
    pending.unlink(missing_ok=True)
    return {'version': version, 'published': True, 'url': URL + '/releases/tag/' + tag, 'digest': fingerprint}
