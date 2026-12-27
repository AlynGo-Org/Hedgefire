"""Stage the pinned, optional RustDesk setup and its licence. Never launch it on the build machine."""
from pathlib import Path
import shutil
import tempfile
import urllib.request

from content import sha256
from places import DOWNLOADS


def download(url: str, target: Path) -> None:
    with urllib.request.urlopen(url, timeout=90) as response, target.open('wb') as stream:
        shutil.copyfileobj(response, stream)


def stage(entries: list[dict], payload: Path, cache: Path = DOWNLOADS / 'prerequisites') -> None:
    cache.mkdir(parents=True, exist_ok=True)
    for entry in entries:
        name, url, expected = entry['name'], entry['url'], entry['sha256']
        if not name or Path(name).name != name or not url.startswith('https://'):
            raise ValueError(f'Bad prerequisite name or URL for {name}')
        source = cache / name
        if not source.is_file() or sha256(source) != expected:
            with tempfile.TemporaryDirectory(dir=cache) as folder:
                part = Path(folder) / name
                download(url, part)
                if sha256(part) != expected:
                    raise ValueError(f'{name} does not match the SHA-256 in config/release.json')
                part.replace(source)
        if name == 'RustDesk-LICENCE':
            target = payload.parent / 'licenses' / 'RustDesk.txt'
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(b'RustDesk 1.5.5 for Windows\nSource: https://github.com/rustdesk/rustdesk/tree/1.5.5\n'
                               b'Installer: https://github.com/rustdesk/rustdesk/releases/tag/1.5.5\n\n' + source.read_bytes())
        else:
            folder = payload / 'prerequisites'
            folder.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, folder / name)
