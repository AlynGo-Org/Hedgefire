"""The mod packed as Blitzkrieg packs its own (docs/release.md, "The archives"): archives by kind and one for each map, instead of thousands of loose files.

release.py packs a release so; the development copy stays loose. pack() works on a payload folder, a copy of the deploy set, and leaves in it what the
launcher rewrites at every start, the texts, the films, the pictures it chooses from and the libraries. The archives are made by the game's own tool, Archive.exe, and
read back by the kit's reader: every file must be in one of them, byte for byte, and nothing else. The module file then names them behind their
loose folder, which goes on having the first word, as in Blitzkrieg.module. What goes where: config/release.json, `archives`.
"""
from __future__ import annotations

import _winapi  # CPython's own way to a junction, which needs no other program and no rights
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
import fnmatch
import os
from pathlib import Path
import re
import subprocess
import tempfile

from branding import GAME
from sga import Sga

PACKER = GAME / 'Archive.exe'
# Every file gets the same time, for an archive holds it: the same files make the same archive, whenever they were checked out.
FILE_TIME = 1767225600  # 2026-01-01 UTC


class ArchiveError(Exception):
    """An archive that could not be made, or does not hold what it should."""


def run_packer(command: list) -> subprocess.CompletedProcess:
    return subprocess.run([str(part) for part in command], capture_output=True, text=True, errors='replace', check=False)


@dataclass
class Archive:
    name: str      # under the archives' folder, without .sga, with '/' between folders
    section: str   # of the module file
    root: str      # the mod's folder whose files it holds
    alias: str     # what the engine calls that root: attrib or data
    files: list[str] = field(default_factory=list)  # relative to the root, with '/'


def plan(mod: Path, settings: dict, loose: set[str]) -> list[Archive]:
    """The archives for the files under `mod`, none empty: a map's files in the map's own, every other in the first kind that takes it. `loose`: files
    relative to the mod folder that stay as they are."""
    kinds = [(Archive(kind['name'], kind['section'], kind['root'], kind['alias']), kind['files']) for kind in settings['kinds']]
    spec, maps = settings['maps'], {}
    folder = mod / spec['root'] / spec['folder']
    for file in sorted(folder.glob('*.sgb')):
        maps[file.stem.lower()] = Archive(f"{spec['archives']}/{file.stem}", spec['section'], spec['root'], spec['alias'])
    for root in sorted({archive.root for archive, _ in kinds}):
        for path in sorted((mod / root).rglob('*')):
            relative = path.relative_to(mod / root).as_posix()
            if not path.is_file() or f'{root}/{relative}' in loose:
                continue
            taken = None
            if root == spec['root'] and path.parent == folder:
                # The longest name first: "town" and "town_night" are two maps.
                taken = next((maps[stem] for stem in sorted(maps, key=len, reverse=True) if re.match(re.escape(stem) + r'[._]', path.name.lower())), None)
            taken = taken or next((archive for archive, patterns in kinds if archive.root == root and any(fnmatch.fnmatch(relative, pattern) for pattern in patterns)), None)
            if taken is None:
                raise ArchiveError(f'{root}/{relative} belongs to no archive (config/release.json, archives)')
            taken.files.append(relative)
    return [archive for archive in [*(archive for archive, _ in kinds), *maps.values()] if archive.files]


def definition(archive: Archive) -> str:
    """What the packer reads: the archive's name, its one root, everything compressed as Blitzkrieg's are, and the files."""
    lines = [f'Archive name="{Path(archive.name).name}"', f'TOCStart name="{archive.alias}" alias="{archive.alias}" path="" relativeroot="{archive.root}"',
             'FileSettingsStart defcompression="1"', 'FileSettingsEnd', *(file.replace('/', '\\') for file in archive.files), 'TOCEnd']
    return '\r\n'.join(lines) + '\r\n'


def make(archive: Archive, mod: Path, target: Path, run: Callable = run_packer) -> None:
    """Pack the archive into `target` with the game's own tool and read it back. The tool ends with -3 and not a word at a path of more than 259 characters, and
    the mod has names of 147 under its folders: it is shown the mod folder, and the one it writes to, through junctions in a short place."""
    target.parent.mkdir(parents=True, exist_ok=True)
    for file in archive.files:
        os.utime(mod / archive.root / file, (FILE_TIME, FILE_TIME))
    with tempfile.TemporaryDirectory(prefix='hf-') as folder:
        listing, short, made = Path(folder) / 'files.txt', Path(folder) / 'mod', Path(folder) / 'made'
        listing.write_text(definition(archive), encoding='ascii', newline='')
        try:
            _winapi.CreateJunction(str(mod.resolve()), str(short))
            _winapi.CreateJunction(str(target.parent.resolve()), str(made))
            done = run([PACKER, '-a', made / target.name, '-c', listing, '-r', short])
        finally:
            for junction in (short, made):  # the junctions alone, before the folder around them is cleared
                if junction.exists():
                    junction.rmdir()
    if done.returncode != 0 or not target.is_file():
        raise ArchiveError(f'{archive.name}: Archive.exe failed ({done.returncode}): ' + ' | '.join((done.stdout or done.stderr or '').strip().splitlines()[-3:]))
    problems = differences(archive, mod, target)
    if problems:
        raise ArchiveError(f'{archive.name} does not hold what it should: ' + '; '.join(problems[:5]))


def differences(archive: Archive, mod: Path, target: Path) -> list[str]:
    """What the archive lacks, has too much or has otherwise than the files it was made of, read by the kit's own reader."""
    packed = Sga(target)
    found = packed.index
    wanted = {file.lower(): file for file in archive.files}
    problems = [f'{wanted[key]} is missing' for key in sorted(wanted.keys() - found.keys())] + [f'{key} is too much' for key in sorted(found.keys() - wanted.keys())]
    problems += [f'{wanted[key]} differs' for key in sorted(wanted.keys() & found.keys()) if packed.read(found[key]) != (mod / archive.root / wanted[key]).read_bytes()]
    return problems


def name_in_module(text: str, section: str, archives: list[str]) -> str:
    """The module file `text` with `archives` first among the archives of [section], numbered as the engine wants them."""
    pattern = re.compile(rf'(?ms)^\[{re.escape(section)}\][^\n]*\n(?P<body>.*?)(?=^\[|\Z)')
    found = pattern.search(text)
    if not found:
        raise ArchiveError(f'the module file has no section [{section}]')
    end = '\r\n' if '\r\n' in text else '\n'
    body = found['body']
    entry = re.compile(r'(?m)^archive\.\d+[ \t]*=[ \t]*(\S.*?)[ \t]*\r?\n')
    names = [*archives, *entry.findall(body)]
    rest = entry.sub('', body).rstrip()
    lines = [f'archive.{number:02d} = {name}' for number, name in enumerate(names, 1)]
    return text[:found.start('body')] + end.join([*([rest] if rest else []), *lines, '', '']) + text[found.end('body'):]


def pack(payload: Path, mod_name: str, settings: dict, generated: list[str], run: Callable = run_packer) -> dict:
    """Pack the mod folder of a payload in place. `generated`: the paths the launcher rewrites at every start (payload-manifest.json), which stay loose. Returns
    what was made, for the summary."""
    mod = payload / mod_name
    loose = {path.removeprefix(f'{mod_name}/') for path in generated}
    archives = plan(mod, settings, loose)
    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(lambda archive: make(archive, mod, mod / settings['folder'] / f'{archive.name}.sga', run), archives))
    module = payload / f'{mod_name}.module'
    text = module.read_bytes().decode('ascii')
    for section in dict.fromkeys(archive.section for archive in archives):
        names = ['\\'.join([mod_name, settings['folder'], *archive.name.split('/')]) for archive in archives if archive.section == section]
        text = name_in_module(text, section, names)
    module.write_bytes(text.encode('ascii'))
    for archive in archives:
        for file in archive.files:
            (mod / archive.root / file).unlink()
    for folder in sorted((path for path in mod.rglob('*') if path.is_dir()), key=lambda path: len(path.parts), reverse=True):
        if not any(folder.iterdir()):
            folder.rmdir()
    return {'archives': [archive.name for archive in archives], 'packed_files': sum(len(archive.files) for archive in archives)}
