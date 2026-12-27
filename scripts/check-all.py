"""Every check that needs no game window: each build compared with what it wrote, and the checks over the whole mod; several at a time.

    python scripts/check-all.py [WORD ...]     all of them, or those whose name contains one of the words

A build with --check makes its files anew in memory and compares them with the mod's source. The Python scripts run with the tools they need (the art environment
for Pillow, the engine one for pefile and keystone). Before a release release.py runs this whole.
"""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time

from places import KIT, TOOLS

SCRIPTS = KIT / 'scripts'
# Those without a --check of their own: they read and complain, and write nothing.
READERS = ('check-blitzkrieg-references.js', 'check-building-panels.js', 'check-card-cells.js', 'check-unit-icons.js')
# Their --check is about a list they keep for reading, not about the mod.
LISTS = ('list-ai-content.js',)


def interpreter(file: Path, text: str) -> str:
    if file.suffix == '.js':
        return 'node'
    needs = 'engine-venv' if re.search(r'(?m)^\s*(from|import) (pefile|keystone|pe_patch)\b', text) else 'art-venv' if re.search(r'(?m)^\s*(from|import) (PIL|numpy|rgt_icons)\b', text) else None
    return str(TOOLS / needs / 'Scripts' / 'python.exe') if needs else sys.executable


def checks(words: list[str]) -> list[list[str]]:
    found = []
    for file in sorted([*SCRIPTS.glob('*.py'), *SCRIPTS.glob('*.js')]):
        text = file.read_text(encoding='utf-8')
        own = '--check' in text and file.name not in LISTS and file != Path(__file__).resolve() and file.name not in ('manage.py', 'release.py', 'check-identity.py')
        if (own or file.name in READERS) and (not words or any(word in file.name for word in words)):
            found.append([interpreter(file, text), str(file.relative_to(KIT)), *(['--check'] if own else [])])
    return found


def run(command: list[str]) -> tuple[list[str], int, str, float]:
    start = time.monotonic()
    done = subprocess.run(command, cwd=KIT, capture_output=True, text=True, encoding='utf-8', errors='replace', check=False)
    return command, done.returncode, (done.stdout + done.stderr).strip(), time.monotonic() - start


def failed(code: int, text: str) -> bool:
    """A script says it with its exit code, or in a report with "ok": false."""
    try:
        return code != 0 or json.loads(text).get('ok') is False
    except (json.JSONDecodeError, AttributeError):
        return code != 0


def main(words: list[str]) -> int:
    bad = []
    with ThreadPoolExecutor(max(2, (os.cpu_count() or 4) // 2)) as pool:
        for command, code, text, seconds in pool.map(run, checks(words)):
            wrong = failed(code, text)
            print(f"{'FAIL' if wrong else 'ok  '} {Path(command[1]).name:36} {seconds:6.1f} s", flush=True)
            if wrong:
                bad.append((command, text))
    for command, text in bad:
        print(f'\n===== {Path(command[1]).name}\n' + '\n'.join(text.splitlines()[-25:]))
    print(f'\n{len(bad)} failed' if bad else '\nall passed')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
