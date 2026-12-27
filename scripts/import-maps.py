"""Blitzkrieg's skirmish maps as Hedgefire's own: one archive for each, in mod/Hedgefire/Archives/Maps (docs/map-making.md, "Maps by others").

    python scripts/import-maps.py --inventory   read the maps of the installed Blitzkrieg and write their list into config/maps.json
    python scripts/import-maps.py --write       make the archives from the installed Blitzkrieg, and name them in Hedgefire.module
    python scripts/import-maps.py --check       the archives are there, are those of the list, and the module names them

A map is its scenario file and what lies beside it under its name. The .info gets the mod's name and a title. Selected maps also need existing scenery in
place of dependencies absent from both supplied mods. The archives are not tracked: they come from the release `maps-1`
(scripts/content.py) or from here.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import sys
import tempfile
import zlib

from archives import FILE_TIME, name_in_module
from places import GAME, KIT, LOCAL, SOURCE
import relic_chunky as chunky
import sga

CONFIG = KIT / 'config' / 'maps.json'
ENCODING = 'cp1252'  # of an .info file, as the game reads it
LEFT = ('.bak', '.xml')


def scenarios(archive: sga.Sga) -> list[str]:
    return sorted(entry['path'].rsplit('/', 1)[-1][:-4].lower() for entry in archive.entries if entry['path'].lower().endswith('.sgb'))


def files_of(archive: sga.Sga, scenario: str) -> list[dict]:
    """The files that make this map: those under its own name, and those that belong to none of the archive's maps."""
    names = sorted(scenarios(archive), key=len, reverse=True)

    def owner(path: str) -> str | None:
        """The longest map name the file's name begins with; one that ends there goes before one that is cut out of a longer word."""
        file = path.rsplit('/', 1)[-1].lower()
        begun = [name for name in names if file.startswith(name)]
        return next((name for name in begun if not file[len(name):len(name) + 1].isalnum()), begun[0] if begun else None)
    return [entry for entry in archive.entries if not entry['path'].lower().endswith(LEFT) and owner(entry['path']) in (scenario, None)]


def readable(archive: sga.Sga, entry: dict) -> bool:
    try:
        archive.read(entry)
        return True
    except (zlib.error, AssertionError):
        return False


def title_of(text: str, texts: dict[int, str], prefixes: list[str]) -> str:
    """A map's name for the lobby: a number stands for a text of Blitzkrieg's, and Blitzkrieg's own remarks before a name go."""
    if match := re.fullmatch(r'\$(\d+)', text):
        text = texts.get(int(match[1]), '')
    for prefix in prefixes:
        text = re.sub(prefix, '', text)
    return text.strip()


def field(info: str, name: str) -> str:
    match = re.search(rf'(?m)^\s*{name}\s*=\s*"([^"]*)"', info)
    return match[1] if match else ''


def with_fields(info: str, values: dict[str, str]) -> str:
    for name, value in values.items():
        info, count = re.subn(rf'(?m)^(\s*{name}\s*=\s*")[^"]*(")', lambda match, value=value: match[1] + value + match[2], info, count=1)
        if count != 1:
            raise ValueError(f'an .info file without {name}')
    return info


def ucs(path: Path) -> dict[int, str]:
    rows = (line.split('\t', 1) for line in path.read_text(encoding='utf-16').splitlines())
    return {int(row[0]): row[1] for row in rows if len(row) == 2 and row[0].strip().isdigit()}


def archive_name(scenario: str) -> str:
    return re.sub(r'_+', '_', re.sub(r'[^0-9a-z]', '_', scenario)).strip('_')


def inventory(config: dict, game: Path) -> dict[str, dict]:
    """Every map once: from the archive in which all its files can be read, the one with the most of them, then the first."""
    texts, found = ucs(game / config['texts']), {}
    for folder in config['sources']:
        for path in sorted((game / folder).glob('*.sga')):
            archive = sga.Sga(path)
            for scenario in scenarios(archive):
                files = files_of(archive, scenario)
                damaged = [entry['path'] for entry in files if not readable(archive, entry)]
                ground = next(entry for entry in files if entry['path'].lower().endswith(f'/{scenario}.sgb'))
                if scenario in config['left_out'] or ground['path'] in damaged:
                    continue
                rank = (-len(damaged), len(files))
                if scenario not in found or rank > found[scenario]['rank']:
                    info = archive.read(next(entry for entry in files if entry['path'].lower().endswith(f'/{scenario}.info'))).decode(ENCODING)
                    players = re.search(r'maxplayers\s*=\s*(\d+)', info)[1]
                    title = config['titles'].get(scenario) or title_of(field(info, 'scenarioname'), texts, config['prefixes'])
                    found[scenario] = {'rank': rank, 'from': path.relative_to(game).as_posix(), 'title': title if re.search(r'\(\d', title) else f'{title} ({players})', 'damaged': damaged}
    titles = [entry['title'] for entry in found.values()]
    if len(set(titles)) != len(titles):
        raise ValueError('two maps with one title: ' + ', '.join(sorted({title for title in titles if titles.count(title) > 1})))
    return {scenario: {key: value for key, value in entry.items() if key != 'rank' and value != []} for scenario, entry in sorted(found.items())}


def check_overview(scenario: str, files: list[str]) -> None:
    """Without one of these two images beside the scenario the game exits at gamemap.c/529."""
    paths = {name.lower() for name in files}
    stem = next(name[:-4] for name in paths if name.endswith(f'/{scenario}.sgb'))
    if not any(stem + suffix in paths for suffix in ('_map.tga', '_mm.tga')):
        raise ValueError(f'{scenario} has no in-game overview beside its scenario')


def overview_files(scenario: str, archive: sga.Sga, entry: dict, config: dict, game: Path) -> dict[str, bytes]:
    """The two supplied editions of Gazala share the ground image and starts. The experiment's archive ends halfway through its first overview."""
    other = config.get('overviews', {}).get(scenario)
    if not other or not entry.get('damaged'):
        return {}
    source = sga.Sga(game / config['maps'][other]['from'])
    own, pair = f'scenarios/mp/{scenario}', f'scenarios/mp/{other}'
    if archive.read(archive.index[own + '.tga']) != source.read(source.index[pair + '.tga']):
        raise ValueError(f'{scenario} and {other} no longer have matching ground images')
    return {own + suffix: source.read(source.index[pair + suffix])
            for suffix in ('_mm.tga', '_map.tga', '_map_base.tga', '_map_slots.tga', '_tml.tga')
            if own + suffix in entry['damaged'] and pair + suffix in source.index}


def scenery(data: bytes, paths: dict[str, str]) -> bytes:
    """Redirect exact missing names in the scenario's model, scenery, grass and ground tables."""
    if not paths:
        return data

    def kinds(name: str) -> tuple[bytes, ...]:
        if name.startswith('art/models/'):
            return b'\0VIZ', b'ANIM'
        if name.startswith('ebps/'):
            return (b'EBPT',)
        if name.startswith('snow/'):
            return b'LAYR', b'INFO'
        if name == 'snow':
            return (b'MATS',)
        if name.startswith('winter_'):
            return (b'TYPE',)
        raise ValueError(f'Unexpected scenery name: {name}')

    def encoded(path: str) -> bytes:
        return chunky.pack(path.replace('/', '\\'))

    tables: dict[bytes, dict[bytes, bytes]] = {}
    for before, after in paths.items():
        for cid in kinds(before):
            tables.setdefault(cid, {})[encoded(before)] = encoded(after)
    patterns = {cid: re.compile(b'|'.join(map(re.escape, changes))) for cid, changes in tables.items()}
    active = set()
    scene = chunky.read(data)
    for chunk, _ in chunky.walk(scene.chunks):
        if chunk.kind != b'DATA' or chunk.cid not in tables:
            continue
        def redirect(match: re.Match) -> bytes:
            active.add(match[0])
            return tables[chunk.cid][match[0]]
        chunk.data = patterns[chunk.cid].sub(redirect, chunk.data)
    missing = [key for key in paths if encoded(key) not in active]
    if missing:
        raise ValueError(f'No scenery reference to {missing}')
    return chunky.write(scene)


def make(scenario: str, entry: dict, config: dict, game: Path, target: Path, texts: dict[int, str]) -> None:
    archive = sga.Sga(game / entry['from'])
    recovered = overview_files(scenario, archive, entry, config, game)
    LOCAL.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='map-', dir=LOCAL) as folder:
        root, names = Path(folder), []
        for file in files_of(archive, scenario):
            if file['path'] in recovered:
                data = recovered[file['path']]
            elif file['path'] in entry.get('damaged', []):
                continue
            else:
                data = archive.read(file)
            if file['path'].lower().endswith('.sgb'):
                data = scenery(data, config.get('scenery', {}).get(scenario, {}))
            if file['path'].lower().endswith('.info'):
                info = data.decode(ENCODING)
                description = title_of(field(info, 'scenariodescription'), texts, [])
                data = with_fields(info, {'scenarioname': entry['title'], 'scenariodescription': description, 'modname': config['modname']}).encode(ENCODING)
            (root / file['path']).parent.mkdir(parents=True, exist_ok=True)
            (root / file['path']).write_bytes(data)
            names.append(file['path'])
        check_overview(scenario, names)
        sga.write(target, archive_name(scenario), 'data', root, sorted(names), FILE_TIME)


def module_text(text: str, config: dict) -> str:
    """The module file with these maps as the archives of the mod's own section, which has the first word."""
    names = ['\\'.join([*config['folder'].split('/'), archive_name(scenario)]) for scenario in config['maps']]
    lines = [line for line in text.splitlines(keepends=True) if not re.match(rf"archive\.\d+\s*=\s*{re.escape(config['folder'].replace('/', chr(92)))}\\", line)]
    if len(names) > 90:
        raise ValueError('a section of a module file numbers its archives with two digits, and a release adds eight of ours')
    return name_in_module(''.join(lines), config['section'], names)


def problems(config: dict, source: Path) -> list[str]:
    found = []
    for scenario, entry in config['maps'].items():
        path = source / config['folder'] / f'{archive_name(scenario)}.sga'
        if not path.is_file():
            found.append(f'{path.name} is missing (python scripts/content.py fetch)')
        elif hashlib.sha256(path.read_bytes()).hexdigest() != entry['sha256']:
            found.append(f'{path.name} is not the one of config/maps.json')
        else:
            try:
                check_overview(scenario, list(sga.Sga(path).index))
            except ValueError as error:
                found.append(str(error))
    wanted = {f'{archive_name(scenario)}.sga' for scenario in config['maps']}
    found += [f'{path.name} is in no list' for path in sorted((source / config['folder']).glob('*.sga')) if path.name not in wanted]
    module = source / 'Hedgefire.module'
    text = module.read_bytes().decode('ascii')
    return found + ([] if module_text(text, config) == text else [f'{module.name} does not name the maps of config/maps.json'])


def save(config: dict) -> None:
    CONFIG.write_text(json.dumps(config, indent=2, ensure_ascii=False) + '\n', encoding='utf-8', newline='\n')


def main(argv: list[str]) -> int:
    config = json.loads(CONFIG.read_text(encoding='utf-8'))
    if argv == ['--inventory']:
        config['maps'] = inventory(config, GAME)
        save(config)
        print(f"{len(config['maps'])} maps")
        return 0
    if argv == ['--write']:
        texts, folder = ucs(GAME / config['texts']), SOURCE / config['folder']
        for scenario, entry in config['maps'].items():
            target = folder / f'{archive_name(scenario)}.sga'
            make(scenario, entry, config, GAME, target, texts)
            entry['sha256'] = hashlib.sha256(target.read_bytes()).hexdigest()
        save(config)
        module = SOURCE / 'Hedgefire.module'
        module.write_bytes(module_text(module.read_bytes().decode('ascii'), config).encode('ascii'))
        print(f"{len(config['maps'])} maps, {sum(path.stat().st_size for path in folder.glob('*.sga')) / 1e6:.0f} MB")
        return 0
    if argv == ['--check']:
        wrong = problems(config, SOURCE)
        print('\n'.join(wrong) or f"{len(config['maps'])} maps are in their place")
        return 1 if wrong else 0
    print(__doc__)
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
