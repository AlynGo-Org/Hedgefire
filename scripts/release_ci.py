"""Build the tested release on GitHub and prove the installer on a separate hosted Windows runner."""
from __future__ import annotations

import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

import changelog
from places import KIT, RELEASES
import release
from release_flow import read, verify_payload, write
from release_publish import SETUP, tested


def inputs(tag: str, manual: str, config: dict) -> tuple[str, str, str]:
    if manual:
        version = changelog.next_version()
        if not version:
            raise ValueError('No changes to rehearse.')
        checked = {'tested': {'version': version, 'payload_digest': manual}}
        return (*tested(checked, 'v' + version), 'Unreleased')
    version, fingerprint = tested(config, tag)
    return version, fingerprint, version


def select_assets(feed: Path, version: str, target: Path) -> None:
    """The downloaded previous package never becomes an asset of the next release."""
    feed_file = feed / 'releases.win.json'
    assets = [entry for entry in read(feed_file)['Assets'] if entry['Version'] == version]
    if not any(item['Type'] == 'Full' for item in assets):
        raise ValueError('Full release package missing.')
    target.mkdir(parents=True, exist_ok=False)
    for name in [SETUP, *(item['FileName'] for item in assets)]:
        if not name or Path(name).name != name or name in ('.', '..'):
            raise ValueError('Invalid release asset name.')
        shutil.copyfile(feed / name, target / name)
    write(target / feed_file.name, {'Assets': assets})
    release.check_sizes(target)


def build() -> None:
    config = release.load_config()
    version, expected, heading = inputs(os.environ['GITHUB_REF_NAME'], os.environ.get('REHEARSE_DIGEST', ''), config)
    feed = RELEASES / 'feed'
    feed.mkdir(parents=True, exist_ok=False)
    notes = RELEASES / 'notes.md'
    highlights = ''.join(f'- {line}\n' for line in changelog.highlights(heading))
    notes.write_text(highlights, encoding='utf-8')
    subprocess.run([sys.executable, 'scripts/content.py', 'fetch'], cwd=KIT, check=True)
    subprocess.run(['dotnet', 'vpk', 'download', 'github', '--repoUrl', config['repository'], '--outputDir', str(feed),
                    '--channel', config['channel']], cwd=release.LAUNCHER, check=True)
    previous = release.newest_in_feed(feed, config['channel'])
    if previous and not release.is_newer(version, previous):
        raise ValueError('The version must be newer than the live release.')
    release.package(version, notes, feed, config['feed'], config['package_id'], config, release.run, release.WORKSPACE, RELEASES,
                    expected=expected, ci=True)
    select_assets(feed, version, RELEASES / 'artifacts')
    issues = config.get('tested', {}).get('known_issues', []) if heading == version else []
    if issues:
        notes.write_text(highlights + '\n## Known issues\n\n' + ''.join(f'- {line}\n' for line in issues), encoding='utf-8')
    with Path(os.environ['GITHUB_OUTPUT']).open('a', encoding='utf-8') as output:
        print(f'version={version}\ndigest={expected}', file=output)


def verify_removal(client: Path, code: int) -> None:
    """RustDesk 1.5.5 starts a cleanup script which also terminates the uninstalling client."""
    if code not in (0, 1):
        raise ValueError(f'Unexpected RustDesk uninstaller exit code {code}.')
    for attempt in range(30):
        service = subprocess.run(['sc.exe', 'query', 'RustDesk'], capture_output=True, timeout=15, check=False)
        if not client.exists() and service.returncode == 1060:  # ERROR_SERVICE_DOES_NOT_EXIST
            return
        if attempt in (0, 5, 15, 29):
            print(f'Removal after {attempt * 3}s: file present={client.exists()}, service query={service.returncode}, exit={code}', flush=True)
        time.sleep(3)
    raise ValueError('RustDesk executable or Windows service remained after uninstall.')


def check_prerequisite(payload: Path) -> None:
    if os.environ.get('GITHUB_ACTIONS') != 'true' or os.environ.get('RUNNER_ENVIRONMENT') != 'github-hosted':
        raise ValueError('This test requires a hosted Windows runner.')
    installers = list((payload / 'prerequisites').glob('rustdesk-*.exe'))
    if len(installers) != 1:
        raise ValueError('Expected one RustDesk installer.')
    client = Path(os.environ['ProgramFiles']) / 'RustDesk/RustDesk.exe'
    if client.exists() or subprocess.run(['sc.exe', 'query', 'RustDesk'], capture_output=True, timeout=15).returncode != 1060:
        raise ValueError('Need a clean runner with no RustDesk installation.')
    subprocess.run([str(installers[0]), '--silent-install'], timeout=300, check=True)
    for _ in range(60):
        if client.is_file() and subprocess.run(['sc.exe', 'query', 'RustDesk'], capture_output=True, timeout=15).returncode == 0:
            break
        time.sleep(1)
    else:
        raise ValueError('RustDesk did not finish installing its program and service.')
    print('RustDesk executable and service installed.', flush=True)
    removed = subprocess.run([str(client), '--uninstall'], timeout=180, check=False)
    verify_removal(client, removed.returncode)
    print('RustDesk executable and service were both removed.')


def exercise(version: str, expected: str) -> None:
    """This step is restricted to the disposable runner, never a developer's Windows account."""
    from window_capture import capture, main_window
    base = Path(os.environ['RUNNER_TEMP']) / 'HedgefireInstallerTest'
    if base.exists():
        raise ValueError('The runner already has a test installation.')
    setup = RELEASES / 'artifacts' / SETUP
    subprocess.run([str(setup), '--silent', '--installto', str(base)], timeout=600, check=True)
    try:
        current = base / 'current'
        payload = current / 'payload'
        if verify_payload(payload, version) != expected:
            raise ValueError('Installed payload differs from the tested payload.')
        with subprocess.Popen([str(current / 'Hedgefire.exe')], cwd=current) as launcher:
            try:
                for _ in range(60):
                    if launcher.poll() is not None:
                        raise ValueError('The launcher exited before painting its window.')
                    if main_window(launcher.pid):
                        break
                    time.sleep(1)
                time.sleep(5)
                capture(launcher.pid, RELEASES / 'launcher.png')
            finally:
                if launcher.poll() is None:
                    launcher.terminate()
                    launcher.wait(timeout=30)
        check_prerequisite(payload)
    finally:
        subprocess.run([str(base / 'Update.exe'), '--silent', 'uninstall'], timeout=300, check=True)
    for _ in range(60):
        if not (base / 'current').exists():
            return
        time.sleep(1)
    raise ValueError('The launcher left its installation behind.')


def main() -> None:
    if os.environ.get('GITHUB_ACTIONS') != 'true' or os.environ.get('RUNNER_ENVIRONMENT') != 'github-hosted':
        raise ValueError('This test requires a hosted Windows runner.')
    if sys.argv[1:] == ['build']:
        build()
    elif sys.argv[1:] == ['exercise']:
        exercise(os.environ['RELEASE_VERSION'], os.environ['TESTED_DIGEST'])
    elif sys.argv[1:] == ['prerequisite']:
        import prerequisites
        payload = RELEASES / 'prerequisite-check' / 'payload'
        prerequisites.stage(release.load_config()['prerequisites'], payload)
        check_prerequisite(payload)
    else:
        raise ValueError('Use build, exercise or prerequisite.')


if __name__ == '__main__':
    main()
