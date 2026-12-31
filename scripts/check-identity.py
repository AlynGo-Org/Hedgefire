"""Fail when a forbidden personal or machine identifier appears where the project could publish it.

The terms live only in .secrets/identity-terms.txt (git-ignored; see .secrets/README.md). Matching
ignores case and covers UTF-8 and UTF-16LE text, so a name inside a UCS file or inside PNG or AVI
metadata counts. A finding names its term by index only, so the output never repeats a term.

    python scripts/check-identity.py --tracked --git --deployed [--dir PATH ...]
"""
from __future__ import annotations

import argparse
from collections.abc import Iterable
from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from places import KIT, installed_files

TERMS = KIT / '.secrets' / 'identity-terms.txt'
CLEARED = KIT / '.secrets' / 'identity-cleared.json'  # beside the terms, whose hash it holds: never tracked


@dataclass(frozen=True)
class Finding:
    where: str  # content, path or git
    path: str
    term: int


def load_terms(path: Path = TERMS) -> list[str]:
    if not path.is_file():
        raise FileNotFoundError(f'Missing identity terms file {path}; see .secrets/README.md.')
    terms = [line.strip() for line in path.read_text(encoding='utf-8').splitlines()]
    terms = [term for term in terms if term and not term.startswith('#')]
    if not terms:
        raise ValueError(f'The identity terms file {path} lists no terms.')
    return terms


def patterns(terms: list[str]) -> list[tuple[int, bytes]]:
    """Each term lower-cased as UTF-8 and as UTF-16LE, tagged with its 1-based index."""
    result = []
    for index, term in enumerate(terms, start=1):
        lowered = term.lower()
        result.append((index, lowered.encode('utf-8')))
        result.append((index, lowered.encode('utf-16-le')))
    return result


def scan_bytes(data: bytes, pats: list[tuple[int, bytes]]) -> set[int]:
    lowered = data.lower()
    return {index for index, pattern in pats if pattern in lowered}


def name_patterns(names: list[str], start: int) -> list[tuple[int, bytes, re.Pattern[bytes]]]:
    """A friend's name counts where no other letter goes on with it, or a capital begins the next word: a short name lies
    inside plain words ("Stan" in "constant"). A name in another script counts anywhere."""
    result = []
    for index, name in enumerate(names, start):
        for encoding, wide in (('utf-8', b''), ('utf-16-le', b'\0')):
            pattern = b'(?i:' + re.escape(name.encode(encoding)) + b')'
            if name.isascii():
                capital = b'(?<=[a-z]' + wide + b')(?=[A-Z])'
                pattern = b'(?:(?<![A-Za-z]' + wide + b')|' + capital + b')' + pattern + b'(?:(?![A-Za-z]' + wide + b')|' + capital + b')'
            result.append((index, name.lower().encode(encoding), re.compile(pattern)))
    return result


def scan_names(data: bytes, names: Iterable[tuple[int, bytes, re.Pattern[bytes]]]) -> set[int]:
    lowered = data.lower()
    return {index for index, name, alone in names if name in lowered and alone.search(data)}


class Cleared:
    """The contents (by SHA-256) an earlier check found clean with these very terms, so that a file is searched again
    only when it or a term changed: the search of the mod's sixteen thousand files took most of manage.py check."""

    def __init__(self, path: Path, pats: list[tuple[int, bytes]]):
        self.path = path
        self.terms = hashlib.sha256(repr(pats).encode('utf-8')).hexdigest()
        stored = json.loads(path.read_text(encoding='utf-8')) if path.is_file() else {}
        self.known = set(stored['clean']) if stored.get('terms') == self.terms else set()
        self.met = set()

    def save(self) -> None:
        """What this check met; contents no file has any more are dropped."""
        self.path.write_text(json.dumps({'terms': self.terms, 'clean': sorted(self.met)}), encoding='utf-8')


def scan_files(root: Path, files: Iterable[Path], pats: list[tuple[int, bytes]], cleared: Cleared | None = None,
               digests: dict[Path, str] | None = None) -> list[Finding]:
    """The terms in each file's path and content. With `cleared` a content found clean before is not searched again;
    `digests` holds the hashes the caller already has."""
    findings = []
    for file in files:
        relative = file.relative_to(root).as_posix()
        findings += [Finding('path', relative, term) for term in sorted(scan_bytes(relative.encode('utf-8'), pats))]
        digest = (digests or {}).get(file)
        if cleared and digest in cleared.known:
            cleared.met.add(digest)
            continue
        data = file.read_bytes()
        found = sorted(scan_bytes(data, pats))
        findings += [Finding('content', relative, term) for term in found]
        if cleared and not found:
            digest = hashlib.sha256(data).hexdigest()
            cleared.met.add(digest)
            cleared.known.add(digest)
    return findings


def git(repo: Path, *args: str) -> bytes:
    return subprocess.run(['git', '-C', str(repo), *args], capture_output=True, check=True).stdout


def scan_git(repo: Path, pats: list[tuple[int, bytes]], ref: str = 'main') -> list[Finding]:
    """Author, committer and message of every commit reachable from ref, and every tag."""
    findings = []
    log = git(repo, 'log', ref, '--format=%H%x00%an%x00%ae%x00%cn%x00%ce%x00%B%x1e')
    tags = git(repo, 'for-each-ref', 'refs/tags',
               '--format=%(refname:short)%00%(taggername)%00%(taggeremail)%00%(contents)%1e')
    for record in (log + tags).split(b'\x1e'):
        name, _, rest = record.strip().partition(b'\x00')
        if name:
            label = name.decode('utf-8', 'replace')[:40]
            findings += [Finding('git', label, term) for term in sorted(scan_bytes(rest, pats))]
    return findings


def tracked_files(repo: Path) -> list[Path]:
    names = git(repo, 'ls-files', '-z').decode('utf-8').split('\x00')
    return [repo / name for name in names if name and (repo / name).is_file()]


def friend_terms(path: Path) -> list[str]:
    if not path.is_file():
        return []
    data = json.loads(path.read_text(encoding='utf-8-sig'))
    terms = set()
    for entry in data.get('friends', data.get('Friends', [])):
        friend = {key.lower(): str(value or '').strip() for key, value in entry.items()}
        identifier = friend.get('rustdeskid', '')
        terms.update((friend.get('name', ''), identifier, ''.join(identifier.split())))
    return sorted(terms - {''})


OCTET = rb'(?:25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)'
PRIVATE = re.compile(rb'(?<![\d.])(?:10\.' + OCTET + rb'|172\.(?:1[6-9]|2\d|3[01])|192\.168)\.' + OCTET + rb'\.' + OCTET + rb'(?![\d.])')


def private_address(data: bytes) -> bool:
    # Raw true-colour TGA pixels include long sequences of printable bytes. Keep the image ID and all metadata.
    if len(data) >= 44 and data[1:3] == b'\0\x02' and data[16] in (24, 32) and data.endswith(b'TRUEVISION-XFILE.\0'):
        start = 18 + data[0]
        end = start + int.from_bytes(data[12:14], 'little') * int.from_bytes(data[14:16], 'little') * (data[16] // 8)
        if end <= len(data) - 26:
            data = data[:start] + b'\n' + data[end:]
    if any(prefix in data for prefix in (b'10.', b'172.', b'192.168.')) and PRIVATE.search(data):
        return True
    if any(prefix in data for prefix in (b'1\x000\0.\0', b'1\x007\x002\0.\0', b'1\x009\x002\0.\0')):
        return any(PRIVATE.search(data[offset:].decode('utf-16-le', 'replace').encode()) for offset in (0, 1))
    return False


def scan_push(repo: Path, pats: list[tuple[int, bytes]], refs: list[str],
              names: Iterable[tuple[int, bytes, re.Pattern[bytes]]] = ()) -> list[Finding]:
    """Scan all reachable file versions, paths, commits and annotated tags, including deleted material.
    Report only object IDs. Term zero means a private IPv4 address.
    """
    if not refs:
        return []
    objects = git(repo, 'rev-list', '--objects', '--no-object-names', *refs, '--')
    findings = []
    with tempfile.TemporaryFile() as queue:
        queue.write(objects)
        queue.seek(0)
        with subprocess.Popen(['git', '-C', str(repo), 'cat-file', '--batch'], stdin=queue, stdout=subprocess.PIPE) as batch:
            for oid in objects.splitlines():
                name, kind, size = batch.stdout.readline().split()
                if name != oid or size == b'missing':
                    raise ValueError('Could not read all objects for the push.')
                data = batch.stdout.read(int(size))
                if len(data) != int(size) or batch.stdout.read(1) != b'\n':
                    raise ValueError('Incomplete object in the push.')
                found = scan_bytes(data, pats) | scan_names(data, names)
                if private_address(data):
                    found.add(0)
                findings += [Finding(kind.decode('ascii'), name.decode('ascii'), term) for term in sorted(found)]
            if batch.wait() != 0:
                raise ValueError('Reading the repository failed.')
    return findings


def deployed_files() -> tuple[Path, list[Path]]:
    from manage import GAME, MODULES, NAME
    files = [GAME / name for name in MODULES if (GAME / name).is_file()]
    files += installed_files(GAME / NAME)
    return GAME, files


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--terms', type=Path, default=TERMS, help='terms file (default: .secrets/identity-terms.txt)')
    parser.add_argument('--tracked', action='store_true', help='files tracked by this kit\'s Git repository')
    parser.add_argument('--git', action='store_true', help='commit and tag metadata on main')
    parser.add_argument('--push', action='store_true', help='every object reachable from HEAD and the tags, including earlier files')
    parser.add_argument('--stdin-refs', action='store_true', help='read local object IDs from the pre-push hook')
    parser.add_argument('--deployed', action='store_true', help='the deployed mod folder and descriptors')
    parser.add_argument('--dir', type=Path, action='append', default=[], help='every file under this folder')
    args = parser.parse_args(argv)
    if not (args.tracked or args.git or args.deployed or args.dir or args.push):
        parser.error('choose at least one of --tracked, --git, --deployed, --dir, --push')
    pats = patterns(load_terms(args.terms))
    findings = []
    if args.push:
        terms, names = load_terms(args.terms), []
        if os.environ.get('APPDATA'):
            friends = friend_terms(Path(os.environ['APPDATA']) / 'AlynGame/Hedgefire/settings.json')
            names = [term for term in friends if any(map(str.isalpha, term))]
            terms.extend(term for term in friends if term not in names)
        names = name_patterns(names, len(terms) + 1)
        if args.stdin_refs:
            refs = []
            for line in sys.stdin:
                local, oid, remote, _ = line.split()
                if not re.fullmatch(r'[0-9a-f]{40,64}', oid):
                    raise ValueError('Invalid pre-push object ID.')
                if oid.strip('0'):
                    refs.append(oid)
                named = (local + ' ' + remote).encode()
                if scan_bytes(named, patterns(terms)) or scan_names(named, names) or PRIVATE.search(named):
                    raise ValueError('A ref contains a personal identifier.')
        else:
            refs = ['HEAD', '--tags']
        findings += scan_push(KIT, patterns(terms), refs, names)
    if args.tracked:
        findings += scan_files(KIT, tracked_files(KIT), pats)
    if args.git:
        findings += scan_git(KIT, pats)
    if args.deployed:
        root, files = deployed_files()
        findings += scan_files(root, files, pats)
    for folder in args.dir:
        findings += scan_files(folder, [path for path in folder.rglob('*') if path.is_file()], pats)
    for finding in findings:
        print(f'{finding.where} {finding.path} term#{finding.term}')
    print(f'{len(findings)} finding(s)' if findings else 'clean')
    return 1 if findings else 0


if __name__ == '__main__':
    sys.exit(main())
