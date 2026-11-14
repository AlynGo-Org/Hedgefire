"""Inspect a Company of Heroes scenario (.sgb) without WorldBuilder.

Prints the chunk tree, the gameplay entities a map places, and which player owns
each starting position. Parsing lives in scripts/sgb.py; see docs/map-making.md.

Usage:
    python scripts/inspect-sgb.py <map.sgb>            # gameplay summary
    python scripts/inspect-sgb.py <map.sgb> --tree 4   # chunk tree to depth 4
"""
import argparse
from collections import Counter
from pathlib import Path

import sgb

SEPARATOR = chr(92)     # blueprint paths use backslashes


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('sgb', type=Path)
    parser.add_argument('--tree', type=int, metavar='DEPTH', help='print the chunk tree to this depth instead')
    args = parser.parse_args()
    scenario = sgb.load(args.sgb)
    if args.tree:
        for path, items in scenario.chunks.items():
            depth = path.count('/')
            if depth <= args.tree:
                size = sum(end - start for _, _, start, end in items)
                print(f"{'  ' * (depth - 1)}{path.rsplit('/', 1)[1]} x{len(items)} {size:,} bytes")
        return
    placed = sgb.entities(scenario)
    gameplay = SEPARATOR + 'gameplay' + SEPARATOR
    print(f'{args.sgb.name}: {len(placed)} entities')
    for blueprint, count in sorted(Counter(e.blueprint for e in placed.values() if gameplay in e.blueprint).items()):
        print(f'  {count:4}  {blueprint}')
    for entity_id, entity in sorted(placed.items()):
        if 'starting_position' in entity.blueprint:
            x, y, z = (round(value, 1) for value in entity.position)
            print(f'  start {entity_id}: {entity.blueprint} owner=player {entity.owner} at x={x} y={y} z={z}')


if __name__ == '__main__':
    main()
