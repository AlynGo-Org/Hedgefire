"""A game folder of its own for a release: the stock game and the release's payload, nothing else (docs/runtime-testing.md, "The packed form").

    python scripts/release.py 1.1.0 --payload-only                        the payload of the source as it stands, or that of a release made before
    python scripts/release_game.py local/releases/1.1.0/publish/payload         makes local/releases/1.1.0/game
    python scripts/run-runtime-test.py --boots 20 --game local/releases/1.1.0/game
    python scripts/release_game.py local/releases/1.1.0/publish/payload --language German    the same as a game installed in German (local/releases/1.1.0/game-german)

The player's game folder and the mod deployed in it are not touched. The large files are hard links, which cost no room and whose removal harms nothing. No other mod is in
there, so what runs is what a player gets who has the game alone. The payload's files come in as the launcher's sync leaves them, and with them what the launcher
puts in before every start: the loading and menu pictures, and the game's own English texts with the mod's title.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import shutil
import sys

import branding
from places import GAME, MOD
import title_localization

EXECUTABLE, ORIGINAL = 'RelicCOH.exe', 'RelicCOH.exe.original'
# The stock game in the game folder: whole folders, and in the root what the game reads. CoH/DataPreview is this PC's own, made for WorldBuilder (docs/map-making.md).
FOLDERS = ('CoH/Engine', 'CoH/OPS', 'DLC1', 'DLC2', 'DLC3', 'Engine', 'MilesRedist', 'RelicOnline', 'validators', 'WW2')
ROOT_FILES = ('*.dll', 'Locale.ini', 'RelicCOH.ini', 'RelicCOH.mcl', 'sysconfig.lua', 'spDevices.lua', 'Relic*.module')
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


def make(folder: Path, payload: Path | None = None, language: str = 'English') -> None:
    """The stock game in `folder`, and the payload over it unless there is none: then it is a player's folder before the launcher's first sync."""
    if folder.exists():
        if not (folder / MARKER).is_file():
            raise GameError(f'{folder} is there and no game folder of a release; nothing in it was touched')
        shutil.rmtree(folder)
    folder.mkdir(parents=True)
    (folder / MARKER).write_text(json.dumps({'payload': str(payload) if payload else None}) + '\n', encoding='utf-8')
    for name in FOLDERS:
        for source in (GAME / name).rglob('*'):
            if source.is_file():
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
    (folder / EXECUTABLE).rename(folder / ORIGINAL)
    for source in payload.rglob('*'):
        if source.is_file() and source.parent != payload:
            link(source, folder / source.relative_to(payload))
    for source in [*payload.glob('*.module'), payload / EXECUTABLE]:
        shutil.copy2(source, folder / source.name)
    branding.apply_selection(mod, folder / 'branding-state.json', PICTURES)
    texts = title_localization.prepare(folder, mod)
    if texts:
        title_localization.install(*texts)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('payload', type=Path, help='local/releases/<version>/publish/payload')
    parser.add_argument('folder', type=Path, nargs='?', help='default: local/releases/<version>/game, with another language game-<language>')
    parser.add_argument('--language', default='English', help="the installed game's language, as the module file writes it (default: %(default)s)")
    args = parser.parse_args(argv)
    payload = args.payload.resolve()
    folder = args.folder.resolve() if args.folder else payload.parents[1] / ('game' if args.language == 'English' else f'game-{args.language.lower()}')
    try:
        make(folder, payload, args.language)
    except (GameError, OSError, ValueError) as error:
        print(json.dumps({'ok': False, 'error': str(error)}))
        return 1
    print(json.dumps({'ok': True, 'game': str(folder), 'files': sum(1 for path in folder.rglob('*') if path.is_file())}))
    return 0


if __name__ == '__main__':
    sys.exit(main())
