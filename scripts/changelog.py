"""Read the one release history and close its pending section."""
from __future__ import annotations

from datetime import date
from pathlib import Path
import re

from places import KIT

LOG = KIT / 'CHANGELOG.md'
RELEASE = re.compile(r'^## (\d+)\.(\d+)\.(\d+) - \d{4}-\d{2}-\d{2}$', re.M)


def section(version: str, path: Path = LOG) -> str:
    entries = re.split(r'^## ', path.read_text(encoding='utf-8'), flags=re.M)[1:]
    found = [entry.partition('\n')[2].strip() for entry in entries if entry.splitlines()[0].split(' - ')[0] == version]
    if len(found) != 1:
        raise ValueError(f'Expected one section for {version} in {path.name}.')
    return found[0]


def bullets(entry: str, heading: str) -> list[str]:
    parts = re.split(r'^### ', entry, flags=re.M)
    return [line[2:].strip() for part in parts if part.startswith(heading + '\n')
            for line in part.splitlines() if line.startswith('- ') and line[2:].strip()]


def highlights(version: str, path: Path = LOG) -> list[str]:
    lines = bullets(section(version, path), 'Highlights')
    if not 1 <= len(lines) <= 8:
        raise ValueError(f'{version} needs one to eight highlights.')
    return lines


def next_version(path: Path = LOG) -> str | None:
    last = RELEASE.search(path.read_text(encoding='utf-8'))
    if last is None:
        raise ValueError('No previous release.')
    major, minor, patch = map(int, last.groups())
    pending = section('Unreleased', path)
    if any(bullets(pending, title) for title in ('Added', 'Changed', 'Removed')):
        return f'{major}.{minor + 1}.0'
    if bullets(pending, 'Fixed'):
        return f'{major}.{minor}.{patch + 1}'
    return None


def close(version: str, when: date, path: Path = LOG) -> None:
    if version != next_version(path):
        raise ValueError('The version differs from the changes.')
    highlights('Unreleased', path)
    text = path.read_text(encoding='utf-8')
    empty = '\n\n'.join(f'### {title}' for title in ('Highlights', 'Added', 'Changed', 'Fixed', 'Removed'))
    header = f'## Unreleased\n\n{empty}\n\n## {version} - {when.isoformat()}'
    path.write_text(re.sub(r'^## Unreleased$', header, text, count=1, flags=re.M), encoding='utf-8', newline='\n')
