"""A game folder of its own for a release: the stock game and the release's payload, nothing else (docs/runtime-testing.md, "The packed form").

    python scripts/release.py 1.1.0 --payload-only                        the payload of the source as it stands, or that of a release made before
    python scripts/release_game.py local/releases/1.1.0/publish/payload         makes local/releases/1.1.0/game
    python scripts/run-runtime-test.py --boots 20 --game local/releases/1.1.0/game
    python scripts/release_game.py local/releases/1.1.0/publish/payload --language German    the same as a game installed in German (local/releases/1.1.0/game-german)

The player's game folder and the mod deployed in it are not touched. The large files are hard links, which cost no room and whose removal harms nothing. No other mod is in
there, so what runs is what a player gets who has the game alone. It holds a raw game: the community maps this PC has in WW2\\Maps and
WW2\\Data are left out, unless --community-maps asks for them (the runtime cases stand on one of them). The payload's files come in as the launcher's sync leaves them, and with them what the launcher
puts in before every start: the loading and menu pictures, and the game's own English texts with the mod's title.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

import branding
import game_patch
from places import GAME, MOD
import title_localization

EXECUTABLE, ORIGINAL = 'RelicCOH.exe', 'RelicCOH.exe.original'
# The stock game in the game folder: whole folders, and in the root what the game reads. CoH/DataPreview is this PC's own, made for WorldBuilder (docs/map-making.md).
FOLDERS = ('CoH/Engine', 'CoH/OPS', 'DLC1', 'DLC2', 'DLC3', 'Engine', 'MilesRedist', 'RelicOnline', 'validators', 'WW2')
ROOT_FILES = ('*.dll', 'Locale.ini', 'RelicCOH.ini', 'RelicCOH.mcl', 'sysconfig.lua', 'spDevices.lua', 'Relic*.module')
COMMUNITY = ('WW2/Maps', 'WW2/Data')  # maps players have installed since; a raw game has neither folder
MARKER = 'release-game.json'  # only a folder with it is ever replaced
PICTURES = {'loading': 'a', 'menu': 'a'}


class GameError(Exception):
    """The folder cannot be made; the message says why."""


def link(source: Path, target: Path) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    try:
        os.link(source, target)
    except OSError as error:
        raise GameError(f'{source} cannot be linked to {target}: the folder must lie on the drive of the game ({error})') from error


def own_executable() -> Path:
    """The game's own file: on the development PC Hedgefire's build stands in its place, and it is kept beside it."""
    kept = GAME / ORIGINAL
    return kept if kept.is_file() else GAME / EXECUTABLE


def speak(folder: Path, language: str) -> None:
    """The stock game as an installation in another language has it: its English files under that language's name, and none in English. The words in them stay
    English, for this PC has no others; what such a game is for is to see whether the mod's own are found."""
    for path in sorted(folder.rglob('*English*'), key=lambda one: len(one.parts), reverse=True):  # what is in a folder before the folder
        path.rename(path.with_name(path.name.replace('English', language)))
    (folder / 'Locale.ini').write_text(f'[locale]\nlang={language}\n', encoding='ascii')


def make(folder: Path, payload: Path | None = None, language: str = 'English', community_maps: bool = False) -> None:
    """The stock game in `folder`, and the payload over it unless there is none: then it is a player's folder before the launcher's first sync."""
    if folder.exists():
        if not (folder / MARKER).is_file():
            raise GameError(f'{folder} is there and no game folder of a release; nothing in it was touched')
        shutil.rmtree(folder)
    folder.mkdir(parents=True)
    (folder / MARKER).write_text(json.dumps({'payload': str(payload) if payload else None}) + '\n', encoding='utf-8')
    for name in FOLDERS:
        for source in (GAME / name).rglob('*'):
            if source.is_file() and (community_maps or not source.relative_to(GAME).as_posix().startswith(tuple(f'{one}/' for one in COMMUNITY))):
                link(source, folder / source.relative_to(GAME))
    # Copies, for the game may write its settings into some of them.
    for pattern in ROOT_FILES:
        for source in GAME.glob(pattern):
            shutil.copy2(source, folder / source.name)
    shutil.copy2(own_executable(), folder / EXECUTABLE)
    if language != 'English':
        speak(folder, language)
    if payload is not None:
        install(folder, payload)


def install(folder: Path, payload: Path) -> None:
    """What the launcher does with a payload: the player's executable kept, every file in its place, and what it puts in before a start."""
    mod = folder / MOD.name
    if not (payload / f'{MOD.name}.module').is_file():
        raise GameError(f'{payload} is no payload of a release: it has no {MOD.name}.module')
    for file in sorted((payload / 'patches').glob('*.json')):
        patch = game_patch.read(file)
        base, target = folder / patch['base'], folder / patch['target']
        made = game_patch.apply(patch, base.read_bytes())
        if target == base:
            base.rename(folder / f"{patch['base']}.original")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(made)
    for source in payload.rglob('*'):
        if source.is_file() and source.relative_to(payload).parts[0] == MOD.name:
            link(source, folder / source.relative_to(payload))
    for source in payload.glob('*.module'):
        shutil.copy2(source, folder / source.name)
    before_play(folder)


def before_play(folder: Path) -> None:
    mod = folder / MOD.name
    branding.apply_selection(mod, folder / 'branding-state.json', PICTURES)
    texts = title_localization.prepare(folder, mod)
    if texts:
        title_localization.install(*texts)


def from_launcher(folder: Path, payload: Path, digest: str, *, community_maps: bool = False) -> dict:
    """Make a raw copy, let the actual launcher install, and mark it reusable only after a successful sync."""
    make(folder, community_maps=community_maps)
    executable = payload.parent / 'Hedgefire.exe'
    if not executable.is_file():
        raise GameError('No published launcher beside the payload. Run release.py prepare.')
    report = folder / 'launcher-sync.json'
    command = [str(executable), '--headless', 'sync', '--game-root', str(folder), '--result', str(report)]
    done = subprocess.run(command, cwd=payload.parent, capture_output=True, timeout=600, check=False)
    outcome = json.loads(report.read_text(encoding='utf-8-sig')) if report.is_file() else {}
    if done.returncode or outcome.get('status') != 'ok' or outcome.get('made') != 2:
        raise GameError(f"Launcher sync failed in {folder}: {outcome.get('message', outcome)}")
    before_play(folder)
    marker = {'payload': str(payload), 'payload_digest': digest, 'version': outcome['version'], 'community_maps': community_maps}
    (folder / MARKER).write_text(json.dumps(marker, indent=2) + '\n', encoding='utf-8')
    return outcome


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('payload', type=Path, help='local/releases/<version>/publish/payload')
    parser.add_argument('folder', type=Path, nargs='?', help='default: local/releases/<version>/game, with another language game-<language>')
    parser.add_argument('--language', default='English', help="the installed game's language, as the module file writes it (default: %(default)s)")
    parser.add_argument('--community-maps', action='store_true', help='take the maps of WW2\\Maps and WW2\\Data along, which a raw game does not have')
    args = parser.parse_args(argv)
    payload = args.payload.resolve()
    default = 'game' if args.language == 'English' else f'game-{args.language.lower()}'
    folder = args.folder.resolve() if args.folder else payload.parents[1] / (f'{default}-maps' if args.community_maps else default)
    try:
        make(folder, payload, args.language, args.community_maps)
    except (GameError, OSError, ValueError) as error:
        print(json.dumps({'ok': False, 'error': str(error)}))
        return 1
    print(json.dumps({'ok': True, 'game': str(folder), 'files': sum(1 for path in folder.rglob('*') if path.is_file())}))
    return 0


if __name__ == '__main__':
    sys.exit(main())
