"""List expendable test and deploy files. Only --apply removes them. No profile is searched by default."""
import argparse
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import filecmp
from pathlib import Path
import re
import shutil

from places import KIT


@dataclass(frozen=True)
class Item:
    path: Path
    size: int
    rule: str


def plain(path: Path, parent: Path) -> bool:
    return path.resolve() == path.absolute() and path.resolve().is_relative_to(parent.resolve()) and path != parent


def plan(kit: Path, now: datetime, logs: Path | None = None) -> list[Item]:
    found = []
    open_cards = []
    for path in (kit / 'backlog/tasks').glob('*.md'):
        text = path.read_text(encoding='utf-8')
        if not re.search(r'(?m)^status: Done\s*$', text):
            open_cards.append(text)
    cutoff = (now - timedelta(days=7)).timestamp()
    for run in (kit / 'local/runs').glob('*'):
        if not re.fullmatch(r'\d{8}T\d{6}Z-[\w-]+', run.name) or not plain(run, kit):
            continue
        if not any(run.name in card for card in open_cards):
            for path in (run / 'screens').glob('*'):
                if path.suffix.lower() in {'.png', '.jpg', '.mp4', '.avi'} and plain(path, kit) and path.is_file() and path.stat().st_mtime < cutoff:
                    found.append(Item(path, path.stat().st_size, 'old test picture'))
        if logs and logs.is_dir():
            for record in (run / 'logs').glob('scarlog.*.txt'):
                if 'Hedgefire-TEST|' not in record.read_text(encoding='utf-8', errors='replace'):
                    continue
                stamp = record.name.split('.', 1)[1]
                for copy in record.parent.glob('*.' + stamp):
                    path = logs / copy.name
                    if plain(path, logs) and path.is_file() and filecmp.cmp(copy, path, shallow=False):
                        found.append(Item(path, path.stat().st_size, 'identical test log already saved'))
    copies = sorted(path for path in (kit / 'local/backups').glob('before-deploy-*')
                    if re.fullmatch(r'before-deploy-\d{8}T\d{6,12}Z', path.name) and path.is_dir() and plain(path, kit))
    for folder in copies[:-5]:
        children = list(folder.rglob('*'))
        if all(plain(path, folder) and path.name != '.git' for path in children):
            found.append(Item(folder, sum(path.stat().st_size for path in children if path.is_file()), 'older than five deploys'))
    return found


def apply(kit: Path, items: list[Item], logs: Path | None = None) -> None:
    for item in items:
        path = item.path
        if path.is_dir() and path.parent == kit / 'local/backups' and plain(path, kit) and re.fullmatch(r'before-deploy-\d{8}T\d{6,12}Z', path.name):
            shutil.rmtree(path)
        elif plain(path, kit / 'local/runs') or (logs and path.parent == logs and plain(path, logs)):
            path.unlink(missing_ok=True)
        else:
            raise ValueError(f'Outside cleanup roots: {path}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--apply', action='store_true')
    parser.add_argument('--log-folder', type=Path, help='optional game LogFiles folder, only byte-identical copies of test logs')
    args = parser.parse_args()
    items = plan(KIT, datetime.now(timezone.utc), args.log_folder)
    for item in items:
        print(f'{item.size:>12} {item.rule}  {item.path}')
    print(f'{len(items)} items, {sum(item.size for item in items):,} bytes')
    if args.apply:
        apply(KIT, items, args.log_folder)
