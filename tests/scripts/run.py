"""Every test of scripts/, each file in a process of its own, several at a time.

    python tests/scripts/run.py [NAME ...]     all of them, or those whose file name contains one of the words
"""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import re
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
ENGINE = HERE.parents[1] / 'local' / 'tools' / 'engine-venv' / 'Scripts' / 'python.exe'
NEEDS_ENGINE = '# Runs with the engine tools (pefile, keystone).'


def run(file: Path) -> tuple[Path, int, str, float]:
    start = time.monotonic()
    python = str(ENGINE) if NEEDS_ENGINE in file.read_text(encoding='utf-8') and ENGINE.is_file() else sys.executable
    done = subprocess.run([python, '-m', 'unittest', file.stem], cwd=HERE, capture_output=True, text=True, encoding='utf-8', errors='replace', check=False)
    return file, done.returncode, done.stderr + done.stdout, time.monotonic() - start


def main(words: list[str]) -> int:
    files = [file for file in sorted(HERE.glob('test_*.py')) if not words or any(word in file.stem for word in words)]
    failed = []
    with ThreadPoolExecutor(max(2, (os.cpu_count() or 4) // 2)) as pool:
        for file, code, text, seconds in pool.map(run, files):
            ran = re.search(r'Ran (\d+) tests?', text)
            skipped = re.search(r'skipped=(\d+)', text)
            print(f"{'ok  ' if code == 0 else 'FAIL'} {file.stem:36} {ran[1] if ran else '?':>4} tests {seconds:6.1f} s" + (f', {skipped[1]} skipped' if skipped else ''))
            if code:
                failed.append((file, text))
    for file, text in failed:
        print(f'\n===== {file.name}\n{text}')
    print(f"\n{len(files) - len(failed)} of {len(files)} files passed")
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
