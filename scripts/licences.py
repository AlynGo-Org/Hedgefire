"""The licences of everything the published launcher is built with, in one file of its package: licenses/third-party.txt (docs/release.md).

What the launcher ships is read from the publish folder's Hedgefire.deps.json, and each licence from what the package itself brings: the text and the notices it holds,
or else the standard text of the licence its nuspec names, with its own line of copyright. So the file is right for the very versions a release is built with. A
package whose licence nobody has looked at, or that is not in the package cache, stops the release.
"""
from __future__ import annotations

from collections import defaultdict
import json
import os
from pathlib import Path
import re

TEXTS = Path(__file__).with_name('templates') / 'licences'  # by the name the licence has in a nuspec (SPDX)
TARGET = Path('licenses') / 'third-party.txt'
LICENCE_FILE = re.compile(r'^licen[cs]e(\.(txt|md))?$', re.IGNORECASE)
NOTICE_FILE = re.compile(r'^third-?party-?notices\.txt$', re.IGNORECASE)


class LicenceError(Exception):
    """A package the launcher ships has no licence this script can give; the message names it."""


def package_cache() -> Path:
    return Path(os.environ.get('NUGET_PACKAGES') or Path.home() / '.nuget' / 'packages')


def shipped(deps: dict) -> list[tuple[str, str]]:
    """Name and version of every package in the launcher, the .NET runtime itself (a self-contained publish holds it) among them."""
    names = (name.removeprefix('runtimepack.') for name, library in deps['libraries'].items() if library['type'] in ('package', 'runtimepack'))
    return sorted(tuple(name.split('/', 1)) for name in names)


def element(nuspec: str, name: str) -> str | None:
    found = re.search(rf'<{name}(?:\s[^>]*)?>([^<]+)</{name}>', nuspec)
    return found[1].strip() if found else None


def read(folder: Path) -> tuple[str, str, list[str]]:
    """The licence's name, its text and the notices of the package in `folder`."""
    nuspec = next(folder.glob('*.nuspec'), None)
    if nuspec is None:
        raise LicenceError(f'{folder} is not in the package cache; build the launcher first')
    described = nuspec.read_text(encoding='utf-8-sig')
    files = sorted(path for path in folder.iterdir() if path.is_file())
    notices = [text(path) for path in files if NOTICE_FILE.match(path.name)]
    name = element(described, 'license') or 'its own licence'
    own = next((path for path in files if LICENCE_FILE.match(path.name)), None)
    if own is not None:
        return name if (TEXTS / f'{name}.txt').is_file() else 'its own licence', text(own), notices
    standard = TEXTS / f'{name}.txt'
    if not standard.is_file():
        raise LicenceError(f'{folder.parent.name} {folder.name} is under "{name}", which has no text in {TEXTS}: look at the licence, then add it')
    holder = element(described, 'copyright')
    return name, text(standard).replace('%COPYRIGHT%', holder if holder and '(c)' in holder.lower().replace('©', '(c)') else f"Copyright (c) {holder or element(described, 'authors')}"), notices


def text(path: Path) -> str:
    return '\n'.join(line.rstrip() for line in path.read_text(encoding='utf-8-sig').strip().splitlines())


def compose(packages: list[tuple[str, str]], cache: Path) -> str:
    """The file: each text once, under the names of the packages it is for; then the notices of what is inside them."""
    licences, notices = defaultdict(list), defaultdict(list)
    for name, version in packages:
        kind, words, theirs = read(cache / name.lower() / version.lower())
        licences[(kind, words)].append(f'{name} {version}')
        for notice in theirs:
            notices[notice].append(f'{name} {version}')
    rule = '=' * 80
    parts = ['The Hedgefire launcher is built with the packages below. These are their licences.\nThe fonts have files of their own beside this one.']
    parts += [f"{rule}\n{', '.join(names)}\n{kind}\n{rule}\n\n{words}" for (kind, words), names in licences.items()]
    parts += [f"{rule}\nNotices that come with {', '.join(names)}\n{rule}\n\n{words}" for words, names in notices.items()]
    return '\n\n'.join(parts) + '\n'


def write(publish: Path, cache: Path | None = None) -> int:
    """Write the file into the published launcher. How many packages it covers."""
    deps = publish / 'Hedgefire.deps.json'
    if not deps.is_file():
        raise LicenceError(f'{deps} is missing: is this a published launcher?')
    packages = shipped(json.loads(deps.read_text(encoding='utf-8')))
    target = publish / TARGET
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(compose(packages, cache or package_cache()), encoding='utf-8')
    return len(packages)
