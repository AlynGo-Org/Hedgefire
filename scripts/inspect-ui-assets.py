"""Read SGA v4 UI assets without loading full game archives into memory."""
import argparse
import json
from pathlib import Path, PurePosixPath
import re

from sga import Sga

KIT = Path(__file__).resolve().parents[1]
GAME = KIT.parent
OUT = KIT / 'reference' / 'ui-originals'


def extract(archive: Sga, entry: dict) -> Path:
    """One file of an archive, written under reference/ui-originals."""
    relative = PurePosixPath(entry['path'])
    assert not relative.is_absolute() and '..' not in relative.parts
    target = OUT / archive.path.stem / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(archive.read(entry))
    return target


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--extract', action='store_true')
    parser.add_argument('--pattern', default=r'(?i)(loading|loadscreen|splash|mainmenu|main_menu|frontend|background|title|shell)')
    args = parser.parse_args()
    results = []
    archives = ['WW2/Archives/WW2Data.sga', 'WW2/Archives/WW2Art.sga',
                'WW2/Archives/WW2ArtHigh.sga', 'Engine/Archives/Engine.sga']
    for archive in archives:
        source = Sga(GAME / archive)
        for entry in source.entries:
            if re.search(args.pattern, entry['path']):
                item = {'archive': archive, **entry}
                if args.extract:
                    item['extracted'] = str(extract(source, entry))
                results.append(item)
    (KIT / 'reports' / 'ui-asset-index.json').write_text(json.dumps(results, indent=2))
    print(json.dumps({'matched': len(results), 'paths': [item['path'] for item in results[:50]]}, indent=2))
