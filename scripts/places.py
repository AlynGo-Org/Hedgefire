"""Where things lie: the repository, the game it stands in, the mod's source and what belongs to this PC only. Every script takes its places from here.

The repository is the folder `Source` in the game's `Hedgefire` folder. Elsewhere (a clone without the game, as on GitHub) HEDGEFIRE_GAME may name a game folder;
without one GAME names a folder that need not exist, and what needs the game says so.
"""
from __future__ import annotations

import os
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
GAME = Path(os.environ['HEDGEFIRE_GAME']).resolve() if os.environ.get('HEDGEFIRE_GAME') else KIT.parents[1]
NAME = 'Hedgefire'
MOD = GAME / NAME        # the installed mod, the same as on a player's PC (and the repository in it)
SOURCE = KIT / 'mod'     # what manage.py deploy installs, laid out as in the game folder

LOCAL = KIT / 'local'    # this PC only, never tracked
TOOLS = LOCAL / 'tools'
REFERENCE = LOCAL / 'reference'  # files of the game and of Blitzkrieg, extracted for reading
DOWNLOADS = LOCAL / 'downloads'
BACKUPS = LOCAL / 'backups'
RELEASES = LOCAL / 'releases'    # what release.py builds
RUNS = LOCAL / 'runs'            # what every run of the game in a test leaves
PLAY = LOCAL / 'play'            # the game folder that holds the last release, for evenings with friends


def installed_files(mod: Path = MOD) -> list[Path]:
    """Every file of an installed mod folder. The repository that lies in it on the development PC is no part of the mod: it is not entered."""
    found, folders = [], [mod] if mod.is_dir() else []
    while folders:
        with os.scandir(folders.pop()) as entries:
            for entry in entries:
                if entry.is_dir(follow_symlinks=False):
                    if not os.path.lexists(os.path.join(entry.path, '.git')):
                        folders.append(Path(entry.path))
                else:
                    found.append(Path(entry.path))
    return sorted(found)
