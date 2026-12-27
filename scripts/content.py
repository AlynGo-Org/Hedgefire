"""The large files a release needs and Git does not hold: the maps (docs/release.md, "The maps' own release").

    python scripts/content.py check    every file of config/content.json is in its place and the right one
    python scripts/content.py fetch    load the ones that are missing or wrong from their release on GitHub
    python scripts/content.py pack     make the asset of a new content release from what lies here, and write config/content.json anew

They change seldom and are other people's work: in a release of their own a map can be taken out again, which Git's history would not allow. That release is marked
as a pre-release, so it is never the latest one the launcher asks for. Its name grows with every change: maps-1, maps-2.
"""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import urllib.request
import zipfile

from places import DOWNLOADS, KIT, LOCAL

CONFIG = KIT / 'config' / 'content.json'
FOLDER = 'mod/Hedgefire'
STORED = {'.sga'}        # compressed inside already
STAMP = (2026, 1, 1, 0, 0, 0)  # the same files make the same asset


class ContentError(Exception):
    """A file that cannot be had, or is not the one it should be."""


def sha256(path: Path) -> str:
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def load(path: Path = CONFIG) -> dict:
    return json.loads(path.read_text(encoding='utf-8'))


def wrong(config: dict, kit: Path = KIT) -> list[str]:
    """The files that are missing here or are not those of the list."""
    def right(item: tuple[str, str]) -> bool:
        path = kit / item[0]
        return path.is_file() and sha256(path) == item[1]
    with ThreadPoolExecutor(8) as pool:
        return [name for (name, _), fine in zip(config['files'].items(), pool.map(right, config['files'].items()), strict=True) if not fine]


def untracked(kit: Path = KIT) -> list[str]:
    """What lies in the mod's folder and is not tracked, the game's patched module aside, which is made from the game."""
    listed = subprocess.run(['git', 'ls-files', '-z', '--others', '--ignored', '--exclude-standard', FOLDER], cwd=kit, capture_output=True, check=True)
    return sorted(name for name in listed.stdout.decode('utf-8').split('\0') if name and not name.endswith('.dll'))


def pack(release: str, target: Path, files: list[str], kit: Path = KIT) -> dict:
    target.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(target, 'w') as archive:
        for name in files:
            entry = zipfile.ZipInfo(name, STAMP)
            entry.compress_type = zipfile.ZIP_STORED if Path(name).suffix in STORED else zipfile.ZIP_DEFLATED
            entry.file_size = (kit / name).stat().st_size
            with (kit / name).open('rb') as source, archive.open(entry, 'w') as sink:
                shutil.copyfileobj(source, sink, 4 << 20)
    return {'release': release, 'asset': target.name, 'size': target.stat().st_size, 'sha256': sha256(target), 'files': {name: sha256(kit / name) for name in files}}


def fetch(config: dict, names: list[str], url: str, kit: Path = KIT, downloads: Path = DOWNLOADS, opener=urllib.request.urlopen) -> None:
    """Load the asset unless it lies here already, and take the files out of it. A file is written under its name only when it is whole and right."""
    asset = downloads / config['asset']
    if not asset.is_file() or sha256(asset) != config['sha256']:
        downloads.mkdir(parents=True, exist_ok=True)
        part = asset.with_suffix('.part')
        with opener(url) as answer, part.open('wb') as sink:
            shutil.copyfileobj(answer, sink, 4 << 20)
        if sha256(part) != config['sha256']:
            raise ContentError(f"{config['asset']} from {url} is not the one of config/content.json")
        part.replace(asset)
    with zipfile.ZipFile(asset) as archive:
        for name in names:
            path = kit / name
            path.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(dir=path.parent, prefix='.content-', delete=False) as sink, archive.open(name) as source:
                shutil.copyfileobj(source, sink, 4 << 20)
            made = Path(sink.name)
            if sha256(made) != config['files'][name]:
                made.unlink()
                raise ContentError(f"{name} in {config['asset']} is not the one of config/content.json")
            made.replace(path)


def main(argv: list[str]) -> int:
    if argv == ['pack']:
        old = load() if CONFIG.is_file() else {'release': 'maps-0', 'files': {}}
        files = untracked()
        if old['files'] == {name: sha256(KIT / name) for name in files}:
            print(f"nothing has changed since {old['release']}")
            return 0
        release = f"maps-{int(old['release'].rsplit('-', 1)[1]) + 1}"
        config = pack(release, LOCAL / 'releases' / release / f'hedgefire-{release}.zip', files)
        CONFIG.write_text(json.dumps(config, indent=2, ensure_ascii=False) + '\n', encoding='utf-8', newline='\n')
        print(f"{release}: {len(files)} files, {config['size'] / 1e6:.0f} MB, in {LOCAL.name}/releases/{release}")
        return 0
    if argv in (['check'], ['fetch']):
        config = load()
        missing = wrong(config)
        if argv == ['fetch'] and missing:
            repository = json.loads((KIT / 'config' / 'release.json').read_text(encoding='utf-8'))['repository']
            try:
                fetch(config, missing, f"{repository}/releases/download/{config['release']}/{config['asset']}")
            except (ContentError, OSError, KeyError) as error:
                print(f'The maps could not be fetched: {error}')
                return 1
            missing = wrong(config)
        print('\n'.join(f'{name} is missing or not right (python scripts/content.py fetch)' for name in missing) or f"{len(config['files'])} files of {config['release']} are in their place")
        return 1 if missing else 0
    print(__doc__)
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
