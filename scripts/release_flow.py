"""Local release steps. Every test and the final tag refer to the same payload."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import subprocess

import changelog
from places import RELEASES
import release
import release_game
import release_tests as tests


def read(path: Path) -> dict:
    return json.loads(path.read_text(encoding='utf-8-sig'))


def write(path: Path, data: dict) -> None:
    temporary = path.with_suffix('.tmp')
    temporary.write_text(json.dumps(data, indent=2) + '\n', encoding='utf-8', newline='\n')
    temporary.replace(path)


def sha(path: Path) -> str:
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def allowed_branch(branch: str, version: str) -> bool:
    return branch in ('main', 'hotfix/' + version)


def verify_payload(payload: Path, version: str) -> str:
    manifest = payload / release.MANIFEST
    if not manifest.is_file():
        raise ValueError('Run prepare first. No payload manifest.')
    data = read(manifest)
    if data['version'] != version:
        raise ValueError('The prepared version changed.')
    entries = [*data['files'], *data['extras']]
    found = {p.relative_to(payload).as_posix(): p for p in payload.rglob('*') if p.is_file() and p != manifest}
    if set(found) != {entry['path'] for entry in entries} or len(found) != len(entries):
        raise ValueError('The file list changed after preparation.')
    for entry in entries:
        file = found[entry['path']]
        if file.stat().st_size != entry['size'] or sha(file) != entry['sha256']:
            raise ValueError(f"{entry['path']} changed after preparation.")
    return tests.digest(data)


def require_tests(suite: list[tests.Run], results: tests.Results, root: Path) -> None:
    if not suite:
        raise ValueError('The release suite is empty.')
    missing, failed = [], []
    for run in suite:
        evidence = results.of(run)
        if not evidence or not evidence.get('run_id'):
            missing.append(run.line)
        elif evidence.get('passed') is not True or evidence.get('failures'):
            failed.append(run.line)
    if missing or failed:
        raise ValueError(f'{len(missing)} missing, {len(failed)} failed. First cases: ' + ', '.join((failed + missing)[:5]))
    campaign = root / 'campaign.json'
    evidence = read(campaign) if campaign.is_file() else {}
    if evidence.get('passed') is not True or not evidence.get('run_id') or evidence.get('payload_digest') != results.payload:
        raise ValueError('No passing campaign evidence for this payload.')


def status(version: str) -> dict:
    root = RELEASES / version
    manifest = root / 'publish' / 'payload' / release.MANIFEST
    suite = tests.load_set()
    summary = {'version': version, 'runs': len(suite), 'serial_hours': round(sum(run.seconds for run in suite) / 3600, 1)}
    if not manifest.is_file():
        return {**summary, 'next': 'prepare'}
    digest = tests.digest(read(manifest))
    results = tests.Results(root / 'tests.json', digest)
    done = [results.of(run) for run in suite if results.of(run)]
    summary.update(payload_digest=digest, passed=sum(item.get('passed') is True for item in done),
                   failed=sum(item.get('passed') is not True for item in done), missing=len(suite) - len(done))
    try:
        require_tests(suite, results, root)
    except ValueError as error:
        return {**summary, 'next': 'test', 'waiting_for': str(error)}
    return {**summary, 'next': 'publish'}


def prepare(version: str) -> dict:
    root = RELEASES / version
    root.mkdir(exist_ok=True, parents=True)
    notes = root / 'highlights.md'
    notes.write_text(''.join(f'- {line}\n' for line in changelog.highlights('Unreleased')), encoding='utf-8', newline='\n')
    release.check_preconditions(version, notes, release.run)
    config = release.load_config()
    feed = root / 'candidate'
    feed.mkdir(exist_ok=True)
    if any(feed.iterdir()):
        raise ValueError(f'Keep the existing candidate safe. Move {feed} aside before rebuilding.')
    result = release.package(version, notes, feed, config['feed'], config['package_id'], config, release.run, release.WORKSPACE, RELEASES)
    payload = root / 'publish' / 'payload'
    digest = verify_payload(payload, version)
    if digest != result['digest']:
        raise ValueError('Payload changed while packing.')
    release_game.from_launcher(root / 'raw', payload, digest)
    return {**result, 'raw': str(root / 'raw')}


def test(version: str, slots: int, only: list[str], retry_failed: bool) -> dict:
    root = RELEASES / version
    payload = root / 'publish' / 'payload'
    results = tests.Results(root / 'tests.json', verify_payload(payload, version))
    suite = tests.load_set()
    if only:
        unknown = set(only) - {run.line for run in suite}
        if unknown:
            raise ValueError('Unknown test lines: ' + ', '.join(sorted(unknown)))
        suite = [run for run in suite if run.line in only]
    other = tests.folders(root / 'tests', payload)

    def folder(slot: int, community: bool) -> Path:
        raw = root / 'raw'
        if slot == 1 and not community:
            marker = raw / release_game.MARKER
            if (not marker.is_file() or read(marker).get('payload_digest') != results.payload
                    or read(marker).get('community_maps') or not (raw / 'launcher-sync.json').is_file()):
                release_game.from_launcher(raw, payload, results.payload)
            return raw
        return other(slot, community)

    failed = tests.go(suite, results, folder, slots=slots, retry_failed=retry_failed, say=lambda line: print(line, flush=True))
    return {**status(version), 'failed_in_selection': [run.line for run in failed]}


def publish(version: str) -> dict:
    root = RELEASES / version
    fingerprint = verify_payload(root / 'publish' / 'payload', version)
    require_tests(tests.load_set(), tests.Results(root / 'tests.json', fingerprint), root)
    release.check_preconditions(version, root / 'highlights.md', release.run)
    from release_publish import publish_verified
    return publish_verified(version, fingerprint)


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest='command', required=True)
    for action in ('status', 'prepare', 'publish'):
        subs.add_parser(action)
    runner = subs.add_parser('test')
    runner.add_argument('--slots', type=int, choices=range(1, tests.SLOTS + 1), default=1)
    runner.add_argument('--only', action='append', metavar='LINE', help='one exact line of the release set, repeatable')
    runner.add_argument('--retry-failed', action='store_true')
    args = parser.parse_args(argv)
    try:
        version = changelog.next_version()
        if not version:
            if args.command != 'status':
                raise ValueError('No pending changes.')
            result = {'next': None}
        elif args.command == 'test':
            result = test(version, args.slots, args.only, args.retry_failed)
        else:
            result = {'status': status, 'prepare': prepare, 'publish': publish}[args.command](version)
        ok = not result.get('failed_in_selection')
        print(json.dumps({'ok': ok, **result}, indent=2))
        return 0 if ok else 1
    except (OSError, KeyError, ValueError, release.ReleaseError, release_game.GameError, subprocess.SubprocessError) as error:
        print(json.dumps({'ok': False, 'error': str(error)}))
        return 1
