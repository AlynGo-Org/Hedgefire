"""Local release steps. Every test and the final tag refer to the same payload."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import shlex
import subprocess

import changelog
from places import KIT, RELEASES, RUNS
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


def unsafe(result: dict) -> bool:
    # A LAN match records premature exits in failure and desyncs in the peer checks.
    # Its summary has no exit_code, including when a peer crashed.
    if result.get('mode') in ('plain', 'tunnel'):
        if result.get('failure') or result.get('crash_reporters_closed'):
            return True
        if any(c['name'].startswith('no sync error in ') and not c['ok'] for c in result.get('checks', [])):
            return True
    # Stonewall ends its simulation at the result screen. Only the test runner can close it from there.
    attempts, lines = result.get('attempts', []), result.get('lines', [])
    requested = (result.get('exit_code') == 1 and result.get('case') == 'stonewall_end' and result.get('passed') is True
                 and result.get('status') == 'exited' and len(attempts) == 1 and attempts[0].get('closed_by_case') is True
                 and attempts[0].get('exit_code') == 1 and 'close|8' in lines
                 and any(re.fullmatch(r'done\|checks=3\|failures=0\|time=[\d.]+', line) for line in lines))
    return bool(result.get('startup_crashes') or result.get('fatal_error') or result.get('status') in ('timeout', 'crashed')
                or result.get('exit_code') not in (0, None) and not requested)


def nonfatal_map(run: tests.Run, outcome: dict, detail: dict, issue: dict) -> bool:
    """Only specific warnings after a completed game can be reported with a card and public note."""
    line = shlex.split(run.line)
    if len(line) != 3 or line[:2] != ['map_loads', '--map'] or detail.get('case') != 'map_loads' or detail.get('map') != line[2]:
        return False
    if unsafe(detail) or detail.get('status') != 'exited' or detail.get('exit_code') != 0:
        return False
    if not issue.get('note', '').strip() or issue.get('run_id') != outcome.get('run_id') or detail.get('run_id') != issue['run_id']:
        return False
    required = ('every place has a base and a squad', 'there are points to take', 'no fatal SCAR or AI error')
    passed = {line.split('|')[1] for line in detail.get('lines', []) if line.startswith('pass|')}
    if not set(required).issubset(passed) or not detail.get('failures') or outcome.get('failures') != detail['failures']:
        return False
    for reason in detail['failures']:
        if reason.startswith('no model or picture missing|') and 'TASK-13' in issue.get('card', '').split(','):
            continue
        if (line[2] == '6p_tali_ihantala' and reason == 'every computer sends a squad out|timed out after 60 s'
                and 'TASK-14' in issue.get('card', '').split(',')):
            continue
        return False
    return True


def record_of(result: dict) -> dict:
    name = result.get('run_id') or ''
    if not re.fullmatch(r'\d{8}T\d{6}Z-[a-zA-Z0-9._-]+', name):
        return {}
    path = RUNS / name / 'result.json'
    return read(path) if path.is_file() else {}


def reviewed_assertions(run: tests.Run, issue: dict) -> bool:
    """Keep exceptions for specific gameplay observations separate from test or engine errors."""
    failures = [*issue.get('first_failures', []), *issue.get('failures', [])]
    if run.line == 'company_commanders_ai --enemy-race axis_panzer_elite --part pe_tank_destroyer':
        return issue['card'] == 'TASK-18' and set(failures) == {'the AI calls in what a node opens|0 squads, 0 fires'}
    if run.line == 'defences --race axis --enemy-race allies':
        known = {f'Defensive Doctrine: {gun}_gun_nest by halftrack_squad_pzb41{observation}'
                 for gun in ('pak38', 'pak40')
                 for observation in (', its fire|timed out after 100 s', ": hurts an enemy|the enemy's health 1.00, attacking nil")}
        return issue['card'] == 'TASK-19' and set(failures) <= known
    if run.line == ('game_options --race axis_panzer_elite --enemy-race allies_commonwealth --game-option HFCM=1 '
                    '--game-option HFIN=2 --game-option HFIO=1 --game-option HFPC=5 --game-option HFRS=3 '
                    '--game-option SLOC=1 --win-condition zannihilate'):
        return issue['card'] == 'TASK-20' and set(failures) <= {
            'the AI makes no infantry beyond what it had queued|3 made, 0 queued',
            'the AI makes no infantry beyond what it had queued|1 made, 0 queued',
            r'the AI made no vehicle or towed gun|1 made: sbps\races\allies_commonwealth\vehicles\bofors_aa_gun_squad_single'}
    if run.line == 'sniper_spotter --game-option SLOC=1':
        return issue['card'] == 'TASK-21' and set(failures) <= {
            'F: the sniper sees 110 m with his spotter|127.0 m; the control 127.0 m',
            'H: the bonus gone (sight 70 m)|127.0 m'}
    if run.line == 'stonewall_allies --map stonewall_urban_battle --ally-race allies --speed 4':
        return issue['card'] == 'TASK-22' and set(failures) <= {
            'everyone at his post|timed out after 70 s', 'mended|timed out after 120 s',
            'both return|timed out after 60 s', 'back at the posts|timed out after 100 s'}
    if run.line == 'ai_defences --race axis --enemy-race allies':
        structures = {'allied_infantry': ('machine_gun_nest_50cal', 'allies_slit_trench', 'secure_structure_nest'),
                      'allied_airborne': ('machine_gun_nest_airborne', 'quad_trailer_gun_nest_airborne', 'm55_maxson'),
                      'allied_armor': ('heavy_mine',)}
        return issue['card'] == 'TASK-23' and set(failures) <= {
            f'{phase}: the AI puts up {name}|never' for phase, names in structures.items() for name in names}
    if run.line == 'ai_orders --race axis --enemy-race allies_commonwealth --part officers --win-condition zannihilate':
        return issue['card'] == 'TASK-24' and set(failures) <= {
            'gathering: runs|timed out after 90 s',
            "the AI's hurt squad gathers at the point|tommy_squad; 2 orders; 58 m from it",
            "the AI's hurt squad gathers at the point|tommy_squad; 2 orders; 59 m from it"}
    if run.line == 'garrison_occupants --game-option SLOC=1':
        return issue['card'] == 'TASK-25' and set(failures) <= {
            "A: in a house the sniper's sight is 110 percent of his ground sight|127.0 m inside, 127.0 m on the ground",
            "D: aboard a half-track a rifleman's sight stays his ground sight|35.0 m aboard, 55.0 m on the ground"}
    if run.line == 'veterancy_five_ranks':
        return issue['card'] == 'TASK-26' and set(failures) <= {
            'Sherman rank 5 sight 52.5|82.5', 'Sniper rank 5 (stock 35, x2) sight 70|127',
            'Machine gun rank 5 (stock 35, x1.5) sight 52.5|82.5'}
    if run.line == 'veterancy_five_ranks --race axis':
        return issue['card'] == 'TASK-26' and set(failures) <= {
            'Panzer IV rank 5 sight 52.5|82.5', 'Sniper rank 5 (stock 40, x2) sight 80|127',
            'MG42 rank 5 (stock 35 + 15, to x1.5) sight 52.5|72.5'}
    if run.line in ('ai_orders --enemy-race axis_panzer_elite', 'ai_orders --enemy-race axis_panzer_elite --win-condition zannihilate'):
        tasks = {'a trap: set|timed out after 150 s': 'TASK-16',
                 'hedgefire_bk_flak38_quad20mm_aagun_squad: leaves it and goes when sent|0 m; moving false, attacking true, doing it false, command 0': 'TASK-15'}
        return {tasks.get(failure) for failure in failures} == set(issue['card'].split(','))
    return False


def nonfatal_gameplay(run: tests.Run, outcome: dict, detail: dict, issue: dict) -> bool:
    """A reviewed assertion in a completed case. Both attempts remain failures in the report."""
    case = shlex.split(run.line)[0]
    if run.alone or not issue.get('note', '').strip() or not issue.get('card') or not reviewed_assertions(run, issue):
        return False

    def completed(result: dict, report: dict, identifier: str, failures: list) -> bool:
        if not identifier or not failures or report.get('case') != case or unsafe(report):
            return False
        if report.get('status') != 'exited' or report.get('exit_code') != 0:
            return False
        for item in (result, report):
            if item.get('passed') is not False or item.get('run_id') != identifier or item.get('failures') != failures:
                return False
        lines = report.get('lines', [])
        if not {'pass|no fatal SCAR or AI error|none', 'pass|no model or picture missing|none'} <= set(lines):
            return False
        if [line[5:] for line in lines if line.startswith('fail|')] != failures:
            return False
        done = [line for line in lines if line.startswith('done|')]
        return len(done) == 1 and bool(re.fullmatch(rf'done\|checks=[1-9]\d*\|failures={len(failures)}\|time=[\d.]+', done[0]))

    first = outcome.get('first_try', {})
    return (completed(outcome, detail, issue.get('run_id', ''), issue.get('failures', []))
            and completed(first, record_of(first), issue.get('first_id', ''), issue.get('first_failures', [])))


def require_tests(suite: list[tests.Run], results: tests.Results, root: Path) -> list[str]:
    if not suite:
        raise ValueError('The release suite is empty.')
    missing, failed, notes = [], [], []
    ledger = root / 'reviewed.json'
    review = read(ledger) if ledger.is_file() else {}
    exceptions = review.get('issues', {}) if review.get('payload_digest') == results.payload else {}
    for run in suite:
        evidence = results.of(run)
        if not evidence or not evidence.get('run_id'):
            missing.append(run.line)
        elif any(unsafe(item) or unsafe(record_of(item)) for item in (evidence, evidence.get('first_try', {}))):
            failed.append(run.line)
        elif evidence.get('passed') is not True or evidence.get('failures'):
            issue = exceptions.get(run.line, {})
            detail = record_of(evidence)
            if not nonfatal_map(run, evidence, detail, issue) and not nonfatal_gameplay(run, evidence, detail, issue):
                failed.append(run.line)
                continue
            for number in issue['card'].split(','):
                if not re.fullmatch(r'TASK-\d+', number) or not any((KIT / 'backlog/tasks').glob(number.lower() + ' - *.md')):
                    raise ValueError(f'No card for {run.line}.')
            notes.append(f"{issue['note'].strip()} ({issue['card']})")
    if missing or failed:
        raise ValueError(f'{len(missing)} missing, {len(failed)} failed. First cases: ' + ', '.join((failed + missing)[:5]))
    campaign = root / 'campaign.json'
    evidence = read(campaign) if campaign.is_file() else {}
    if evidence.get('passed') is not True or not evidence.get('run_id') or evidence.get('payload_digest') != results.payload:
        raise ValueError('No passing campaign evidence for this payload.')
    return list(dict.fromkeys(notes))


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


INSTALLER_CHECKS = {'installed 0.0.1 silently', 'game folder matches 0.0.1', 'applied as a delta',
                    'fell back to the full package', 'game folder matches 0.0.3',
                    "uninstalled: the game's own executable is back", 'mod and descriptors removed',
                    'uninstalled: no install folder', 'uninstalled: no new shortcut'}


def require_installer() -> None:
    folders = sorted(path for path in RELEASES.glob('e2e-*') if re.fullmatch(r'e2e-\d{8}T\d{6}Z', path.name))
    path = folders[-1] / 'result.json' if folders else None
    data = read(path) if path and path.is_file() else {}
    checks = data.get('checks', [])
    if (not path or data.get('run') != path.parent.name or data.get('passed') is not True
            or any(check.get('passed') is not True for check in checks)
            or not INSTALLER_CHECKS.issubset({check['check'] for check in checks})):
        raise ValueError('The latest installer, update and removal run needs a complete passing report.')
    source = KIT / 'launcher' / 'src'
    if any(file.stat().st_mtime > path.stat().st_mtime for file in source.rglob('*') if file.is_file()
           and not {'bin', 'obj'}.intersection(file.relative_to(source).parts)):
        raise ValueError('The launcher changed since its installer test. Run tests/scripts/release_e2e.py again.')


def publish(version: str) -> dict:
    root = RELEASES / version
    fingerprint = verify_payload(root / 'publish' / 'payload', version)
    notes = require_tests(tests.load_set(), tests.Results(root / 'tests.json', fingerprint), root)
    require_installer()
    release.check_preconditions(version, root / 'highlights.md', release.run)
    from release_publish import publish_verified
    return publish_verified(version, fingerprint, notes)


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
        if not version and args.command in ('status', 'publish'):
            pending = RELEASES / 'publishing.json'
            if pending.is_file():
                version = read(pending)['version']
                release.version_key(version)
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
