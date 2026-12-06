"""Copy the art Blitzkrieg's weapons need into the mod (docs/blitzkrieg-weapons.md, "Copies").

Settings: config/blitzkrieg-copies.json (`art`). From Blitzkrieg's archives, at build time only:
- each model (under art/models): its .rgm, .rgo and, where Blitzkrieg has them, .rga and .sua; every
  texture its mesh names (TSET) that no stock archive holds; every effect its actions name that no stock
  archive holds (art/fx/<name>.*); every sound its actions name (sound/<name>.bsc) that no stock archive
  holds, with the samples that sound plays (sound/wav/<sample>.smf) that no stock archive holds; a sound
  that Blitzkrieg lacks too (its own misspelt name, silent there as well) is listed under `missing`;
- each texture (under art/ui/ingame), as it is.
A dependency a stock archive holds is used from there and not copied. The files land under the mod's
Data folder at their own paths; none of them has a stock file's path (refused). Without Blitzkrieg
installed, the files an earlier run copied are kept while they match the hashes it recorded.

    tools\\art-venv\\Scripts\\python.exe scripts\\copy-blitzkrieg-art.py            copy and verify
    tools\\art-venv\\Scripts\\python.exe scripts\\copy-blitzkrieg-art.py --check    verify only
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import runpy
import sys

import relic_chunky

KIT = Path(__file__).resolve().parents[1]
GAME = KIT.parent
CONFIG = KIT / 'config/blitzkrieg-copies.json'
DATA = KIT / 'workspace/Hedgefire/Data'
REPORT = KIT / 'reports/blitzkrieg-art.json'
Archive = runpy.run_path(str(KIT / 'scripts/build-held-weapon-models.py'))['Archive']
# Every stock archive a dependency may come from: the ones the module mounts, and the sound archives the
# game mounts by its sound quality setting (stock samples live in the High and Low ones).
STOCK = ['WW2/Archives/WW2Data.sga', 'WW2/Archives/WW2Art.sga', 'WW2/Archives/WW2ArtHigh.sga', 'WW2/Archives/WW2ArtLow.sga',
         'WW2/Archives/WW2Sound.sga', 'WW2/Archives/WW2SoundHigh.sga', 'WW2/Archives/WW2SoundLow.sga', 'WW2/Archives/OFSPData.sga',
         'Engine/Archives/Engine.sga']


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def strings(data: bytes) -> set[str]:
    return {s.decode('latin-1') for s in re.findall(rb'[\x20-\x7e]{4,}', data)}


class Sources:
    """The stock paths, and Blitzkrieg's archives to read from."""

    def __init__(self, config: dict):
        self.stock = set()
        for relative in STOCK:
            if (GAME / relative).is_file():
                self.stock |= set(Archive(relative).entries)
        self.bk = [Archive(relative) for relative in config['art']['archives']]

    def read(self, path: str) -> bytes | None:
        for archive in self.bk:
            data = archive.read(path)
            if data is not None:
                return data
        return None

    def bk_paths(self, prefix: str) -> list[str]:
        return sorted({p for a in self.bk for p in a.entries if p.startswith(prefix)})


def plan(config: dict, sources: Sources) -> tuple[dict[str, bytes], list[dict]]:
    """Every file to copy, by its path under Data (lower case), from Blitzkrieg's archives; and the sounds a
    copied model names that Blitzkrieg itself lacks (its own misspelt names, which play nothing in
    Blitzkrieg either: the M1919A6's m1919_a6_ringout)."""
    out: dict[str, bytes] = {}
    missing: list[dict] = []

    def take(path: str, required: bool = True):
        path = path.lower().replace('\\', '/')
        if path in out or path in sources.stock:
            return
        data = sources.read(path)
        if data is None:
            if required:
                raise SystemExit(f'{path}: in neither a stock archive nor Blitzkrieg\'s')
            return
        out[path] = data

    def sound(name: str, owner: str):
        bsc = f"sound/{name.lower().replace(chr(92), '/')}.bsc"
        if bsc in sources.stock:
            return
        if sources.read(bsc) is None:
            missing.append({'sound': bsc, 'named_by': owner})
            return
        take(bsc)
        for sample in strings(out[bsc]):
            if re.match(r'(?i)weapons\\', sample):
                take(f"sound/wav/{sample}.smf")

    for model in config['art']['models']:
        base = f'art/models/{model}'.lower()
        if base + '.rgo' in sources.stock or base + '.rgm' in sources.stock:
            raise SystemExit(f'{base}: a stock model has this path; copy it elsewhere')
        take(base + '.rgm')
        take(base + '.rgo')
        take(base + '.rga', required=False)
        take(base + '.sua', required=False)
        rgm, rgo = relic_chunky.read(out[base + '.rgm']), relic_chunky.read(out[base + '.rgo'])
        for c, _ in relic_chunky.walk(rgm.chunks):
            if c.cid == b'TSET':
                take(f'{c.label}.rgt')
        actc = next((c for c, _ in relic_chunky.walk(rgo.chunks) if c.cid == b'ACTC'), None)
        text = set().union(*(strings(a.data) for a in actc.children)) if actc and actc.children else set()
        for fx in sorted(s for s in text if re.match(r'(?i)fx_\w+\\', s)):
            prefix = f"art/fx/{fx.lower().replace(chr(92), '/')}."
            if not any(p.startswith(prefix) for p in sources.stock):
                found = sources.bk_paths(prefix)
                if not found:
                    raise SystemExit(f'{base}: effect {fx} is nowhere')
                for path in found:
                    take(path)
        for name in sorted(s for s in text if re.match(r'(?i)weapons\\', s)):
            sound(name, base)
    for texture in config['art']['textures']:
        path = f'art/ui/ingame/{texture}.rgt'.lower()
        if path in sources.stock:
            raise SystemExit(f'{path}: a stock texture has this path; the shop can name it as it is')
        take(path)
    return out, missing


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--check', action='store_true', help='verify only')
    args = parser.parse_args(argv)
    config = json.loads(CONFIG.read_text(encoding='utf-8'))
    previous = json.loads(REPORT.read_text(encoding='utf-8')) if REPORT.is_file() else {}
    installed = all((GAME / relative).is_file() for relative in config['art']['archives'])
    if installed:
        files, missing = plan(config, Sources(config))
    else:  # Blitzkrieg not installed: the copies an earlier run made, while they match its record
        files, missing = {}, previous.get('missing', [])
        for item in previous.get('files', []):
            path = DATA / item['file']
            if not path.is_file() or sha(path.read_bytes()) != item['sha256']:
                raise SystemExit(f"{item['file']}: Blitzkrieg is not installed and the copy differs from the recorded one")
            files[item['file']] = path.read_bytes()
    failures = []
    for relative, data in sorted(files.items()):
        target = DATA / relative
        if not args.check:
            target.parent.mkdir(parents=True, exist_ok=True)
            if not target.is_file() or target.read_bytes() != data:
                target.write_bytes(data)
        if not target.is_file() or target.read_bytes() != data:
            failures.append(f'{relative}: differs from Blitzkrieg\'s; run scripts/copy-blitzkrieg-art.py')
    # Files an earlier run copied that this one no longer plans.
    for item in previous.get('files', []):
        if item['file'] in files:
            continue
        path = DATA / item['file']
        if path.is_file() and sha(path.read_bytes()) == item['sha256']:
            if args.check:
                failures.append(f"{item['file']}: no longer copied; run scripts/copy-blitzkrieg-art.py to remove it")
            else:
                path.unlink()
    report = {'ok': not failures, 'design': 'docs/blitzkrieg-weapons.md', 'settings': 'config/blitzkrieg-copies.json (art)',
              'source': 'Blitzkrieg archives' if installed else 'the earlier copies (Blitzkrieg not installed)',
              'files': [{'file': relative, 'sha256': sha(data), 'bytes': len(data)} for relative, data in sorted(files.items())],
              'bytes': sum(len(data) for data in files.values()), 'missing': missing, 'failures': failures}
    if not args.check and installed:
        REPORT.write_text(json.dumps(report, indent=1) + '\n', encoding='utf-8')
    print(json.dumps({'ok': report['ok'], 'files': len(files), 'bytes': report['bytes'], 'failures': failures}, indent=1))
    return 0 if not failures else 1


if __name__ == '__main__':
    sys.exit(main())
