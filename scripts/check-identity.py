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
from pathlib import Path
import subprocess
import sys

KIT = Path(__file__).resolve().parents[1]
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


def deployed_files() -> tuple[Path, list[Path]]:
    from manage import GAME, MODULES, NAME
    files = [GAME / name for name in MODULES if (GAME / name).is_file()]
    if (GAME / NAME).is_dir():
        files += [path for path in (GAME / NAME).rglob('*') if path.is_file()]
    return GAME, files


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--terms', type=Path, default=TERMS, help='terms file (default: .secrets/identity-terms.txt)')
    parser.add_argument('--tracked', action='store_true', help='files tracked by this kit\'s Git repository')
    parser.add_argument('--git', action='store_true', help='commit and tag metadata on main')
    parser.add_argument('--deployed', action='store_true', help='the deployed mod folder and descriptors')
    parser.add_argument('--dir', type=Path, action='append', default=[], help='every file under this folder')
    args = parser.parse_args(argv)
    if not (args.tracked or args.git or args.deployed or args.dir):
        parser.error('choose at least one of --tracked, --git, --deployed, --dir')
    pats = patterns(load_terms(args.terms))
    findings = []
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
