"""Play the Stonewall mode without the game (docs/stonewall.md): the scripts of mod/Hedgefire/Data/scar run in a Lua 5.0 interpreter,
the game's version, against a stand-in for its engine (tests/headless/stonewall/engine.lua) that ends a match at every call the engine
would refuse. Whole matches, both sides, one to four players, every setting, forty waves: seconds each.

  python tests/scripts/stonewall_headless.py                 the matrix; fails on any error of the scripts
  python tests/scripts/stonewall_headless.py --long          the same with the waves, incomes and orders of each match
  python tests/scripts/stonewall_headless.py --one RACE PLAYERS PEOPLE WAVES ENDING STYLE ENEMIES EVENTS SEED SKILL [long|log]
  python tests/scripts/stonewall_headless.py --lua           fetch the interpreter's source and build it with the kit's Zig (local/tools/lua50, not tracked)

The settings are places in the lobby's lists: WAVES 1-4 (16, 24, 30, 40), ENDING 1 victory 2 endless, STYLE 1-4 (mixed, infantry, armor,
airborne), ENEMIES 1-3 (few, normal, many), EVENTS 1 on 2 off. SKILL is how well the players' squads fight; it stands for nothing in
the game, so that a match held or lost here says nothing about the balance, only that it ran to its end.
"""
from __future__ import annotations

import hashlib
import io
import os
import subprocess
import sys
import tarfile
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from kit import SCRIPTS
from places import KIT, SOURCE as MOD_SOURCE, TOOLS

LUA = TOOLS / 'lua50/lua50.exe'
SOURCE = 'https://www.lua.org/ftp/lua-5.0.3.tar.gz'
SHA256 = '1193a61b0e08acaa6eee0eecf29709179ee49c71baebc59b682a25c3b5a45671'
RUN = KIT / 'tests/headless/stonewall/run.lua'
SCRIPTS = MOD_SOURCE / 'Hedgefire/Data/scar'
#        race    players people waves ending style enemies events seed skill
MATRIX = (('allies', 1, 1, 1, 1, 1, 2, 1, 7, 4), ('axis', 1, 1, 2, 1, 1, 2, 1, 8, 5), ('allies', 2, 1, 1, 1, 2, 2, 1, 9, 5),
          ('axis', 3, 3, 2, 1, 3, 3, 1, 10, 7), ('allies', 4, 3, 4, 1, 1, 2, 1, 11, 9), ('axis', 4, 4, 3, 2, 4, 2, 1, 12, 9),
          ('allies', 1, 1, 1, 1, 4, 1, 2, 13, 5), ('axis', 2, 1, 4, 1, 1, 3, 1, 14, 9), ('allies', 3, 1, 4, 2, 3, 2, 1, 15, 9),
          ('axis', 4, 1, 1, 1, 2, 3, 1, 16, 8), ('allies', 1, 1, 4, 1, 1, 2, 1, 17, 12), ('axis', 1, 1, 1, 1, 1, 3, 1, 18, 0.6))


def build_lua() -> None:
    archive = urllib.request.urlopen(SOURCE, timeout=60).read()
    if hashlib.sha256(archive).hexdigest() != SHA256:
        raise SystemExit('the Lua source is not the one expected')
    folder = LUA.parent / 'src'
    with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
        for member in tar.getmembers():
            parts = Path(member.name).parts[1:]
            if member.isfile() and parts and '..' not in parts:
                target = folder.joinpath(*parts)
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(tar.extractfile(member).read())
    files = [str(path) for part in ('src', 'src/lib') for path in sorted((folder / part).glob('*.c'))] + [str(folder / 'src/lua/lua.c')]
    environment = dict(os.environ, ZIG_LOCAL_CACHE_DIR=str(LUA.parent / 'cache'))
    subprocess.run([str(TOOLS / 'zig/zig.exe'), 'cc', '-O2', f'-I{folder / "include"}', f'-I{folder / "src"}', f'-I{folder / "src/lib"}', '-o', str(LUA), *files], check=True, env=environment)


def play(match: tuple, form: str) -> tuple[bool, str]:
    begun = time.time()
    try:
        done = subprocess.run([str(LUA), str(RUN), str(SCRIPTS).replace('\\', '/'), *map(str, match), '16000', form], capture_output=True, text=True, timeout=240)
    except subprocess.TimeoutExpired:
        return False, f'{match}: not at its end after 240 s'
    text = (done.stdout + done.stderr).rstrip()
    return done.returncode == 0, f'{text or match}{"" if done.returncode in (0, 1) else f" ENDED WITH {done.returncode & 0xffffffff:#x}"}  [{time.time() - begun:.0f} s]'


def main() -> int:
    arguments = sys.argv[1:]
    if arguments == ['--lua']:
        build_lua()
        return 0
    if not LUA.is_file():
        raise SystemExit('no interpreter: run python tests/scripts/stonewall_headless.py --lua')
    if arguments[:1] == ['--one']:
        form = arguments[-1] if arguments[-1] in ('long', 'log') else 'short'
        good, text = play(tuple(arguments[1:11]), form)
        print(text)
        return 0 if good else 1
    if arguments not in ([], ['--long']):
        raise SystemExit(__doc__)
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(lambda match: play(match, 'long' if arguments else 'short'), MATRIX))
    for _, text in results:
        print(text)
    failed = sum(not good for good, _ in results)
    print(f'{len(results)} matches, {failed} failed')
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
