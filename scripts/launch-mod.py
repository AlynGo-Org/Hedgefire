"""Choose random loading/menu artwork, then launch Hedgefire on user request."""
import argparse
import json
import subprocess
import sys
from branding import STATE, digest, apply_selection, choose_variant, game_running, preparation_lock, verify_active
from places import GAME, KIT, MOD, SOURCE


def install_pending_update():
    pending = KIT / 'reports' / 'branding-update-pending.json'
    if pending.exists():
        update = json.loads(pending.read_text(encoding='utf-8'))
        if digest(SOURCE / 'Hedgefire/Branding/catalog.json') != update['source_catalog_sha256']:
            raise ValueError('The staged branding update does not match its source catalog.')
        from manage import deploy
        deploy()
        pending.unlink()
        print('Installed the staged Hedgefire artwork/layout update.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--prepare-only', action='store_true', help='Select and install artwork without starting the game')
    parser.add_argument('--loading', choices=list('abc'), help='Use a specific loading variant for diagnostics')
    parser.add_argument('--menu', choices=list('abc'), help='Use a specific menu variant for diagnostics')
    args = parser.parse_args()
    with preparation_lock():
        if game_running():
            raise RuntimeError('Close Company of Heroes before switching its artwork or starting another copy.')
        install_pending_update()
        previous = json.loads(STATE.read_text(encoding='utf-8'))['selection'] if STATE.exists() else {}
        selection = {'loading': args.loading or choose_variant(previous.get('loading')),
                     'menu': args.menu or choose_variant(previous.get('menu'))}
        apply_selection(MOD, STATE, selection)
        problems = verify_active()
        if problems:
            raise RuntimeError('; '.join(problems))
        print(f'Hedgefire artwork: Loading {selection["loading"].upper()} / Menu {selection["menu"].upper()}')
        if args.prepare_only:
            print('Preparation complete. The game was not started.')
        else:
            # Hedgefire's own executable, which manage.py deploy installs beside the original (docs/game-options.md).
            from manage import EXECUTABLE
            subprocess.Popen([str(GAME / EXECUTABLE), '-mod', 'Hedgefire', '-dev'], cwd=GAME)


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, KeyError, RuntimeError, subprocess.CalledProcessError) as error:
        print(f'Unable to prepare Hedgefire: {error}', file=sys.stderr)
        sys.exit(1)
