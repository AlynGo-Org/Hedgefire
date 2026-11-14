"""River map tooling: layout expansion, symmetry checks and (later) terrain and map checks.

The layout file (design/maps/river-crossing/layout.json) is the single source of truth for every
coordinate. It lists the north half; expand() adds each item's point-symmetric twin at (-x, -z)
with heading + 180 degrees. Coordinates are metres, x east, z north, origin at the map centre.
Design: docs/river-map-design.md. Plan: docs/plans/2026-11-09-river-map-build.md.
"""
from collections import namedtuple
import json
import math
from pathlib import Path

import sgb

Placement = namedtuple('Placement', 'kind blueprint x z heading player')

POINT_KINDS = ('vp', 'fuel', 'mun', 'point')
CROSSING_KINDS = ('bridge', 'island_bridge', 'footbridge', 'ford')


def load_layout(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def river_z(x, layout):
    """Z of the river centre line at x: a point-symmetric S curve."""
    half = layout['size_m'] / 2
    return layout['river']['amplitude_m'] * math.sin(math.pi * x / half)


def river_slope(x, layout):
    half = layout['size_m'] / 2
    return layout['river']['amplitude_m'] * math.pi / half * math.cos(math.pi * x / half)


def crossing_axis(x, layout):
    """Unit vector across the river at x (pointing north), and its heading in degrees."""
    slope = river_slope(x, layout)
    length = math.hypot(slope, 1.0)
    nx, nz = -slope / length, 1.0 / length
    return (nx, nz), math.degrees(math.atan2(nz, nx))


def _twin(p):
    player = None if p.player is None else (p.player + 4) % 8
    return p._replace(x=-p.x, z=-p.z, heading=(p.heading + 180.0) % 360.0, player=player)


def _crossings_north_east(layout):
    """Crossings as listed (east side for river crossings) plus the island's north arm."""
    blueprints = layout['blueprints']
    items = []
    for crossing in layout['crossings']:
        x = crossing['x']
        _, heading = crossing_axis(x, layout)
        items.append(Placement(crossing['kind'], blueprints.get(crossing['kind']), x, river_z(x, layout), heading, None))
    island = layout['island']
    (nx, nz), heading = crossing_axis(0.0, layout)
    offset = island['half_width_m'] + island['arm_width_m'] / 2
    items.append(Placement('island_bridge', blueprints['island_bridge'], nx * offset, nz * offset, heading, None))
    return items


def _chokepoints(crossing, layout):
    """Two AI chokepoint markers on the crossing axis, beyond each bank of the water it spans."""
    if crossing.kind == 'island_bridge':
        span = layout['island']['arm_width_m']
    else:
        span = layout['river']['width_m']
    reach = span / 2 + layout['chokepoint_offset_m']
    radians = math.radians(crossing.heading)
    nx, nz = math.cos(radians), math.sin(radians)
    blueprint = layout['blueprints']['chokepoint']
    return [Placement('chokepoint', blueprint, crossing.x + side * reach * nx, crossing.z + side * reach * nz, crossing.heading, None)
            for side in (1, -1)]


def _base_blueprint(player, blueprints):
    """Stock 8-player maps give even players starting_position and odd players starting_position_2."""
    return blueprints['base_even'] if player % 2 == 0 else blueprints['base_odd']


def expand(layout):
    """Every placement on the map: north half from the layout, twins, centre items and markers."""
    blueprints = layout['blueprints']
    north = [Placement('base', _base_blueprint(b['player'], blueprints), b['x'], b['z'], 0.0, b['player']) for b in layout['bases']]
    # Off-map reinforcements arrive at each player's entry point, on the edge behind the base.
    north += [Placement('entry', blueprints['entry'], b['x'], layout['entry_z_m'], 0.0, b['player']) for b in layout['bases']]
    north += [Placement(p['kind'], blueprints[p['kind']], p['x'], p['z'], p.get('heading', 0.0), None) for p in layout['points']]
    north += [Placement('decor', d['blueprint'], d['x'], d['z'], d.get('heading', 0.0), None) for d in layout['decor']]
    crossings = _crossings_north_east(layout)
    markers = [marker for crossing in crossings for marker in _chokepoints(crossing, layout)]
    half = north + crossings + markers
    south = [_twin(p) for p in half]
    centre = [Placement(c['kind'], blueprints[c['kind']], c['x'], c['z'], c.get('heading', 0.0), None) for c in layout['centre']]
    return half + south + centre


def _smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def _lerp(a, b, t):
    return a + (b - a) * min(1.0, max(0.0, t))


def _base_positions(layout):
    return [(b['x'], b['z']) for b in layout['bases']] + [(-b['x'], -b['z']) for b in layout['bases']]


def _crossing_xs(layout, kind):
    xs = [c['x'] for c in layout['crossings'] if c['kind'] == kind]
    return xs + [-x for x in xs]


def _ford_xs(layout):
    return _crossing_xs(layout, 'ford')


def _undulation(x, z):
    """Gentle relief of at most 1.8 m; even under (x, z) -> (-x, -z)."""
    return (1.0 * math.sin(2 * math.pi * x / 170) * math.sin(2 * math.pi * z / 150)
            + 0.8 * math.cos(2 * math.pi * x / 230) * math.cos(2 * math.pi * z / 190))


def height_at(x, z, layout):
    """Terrain height in metres: banks with relief, river channel, island, fords (plan's levels)."""
    river, island, ford = layout['river'], layout['island'], layout['ford']
    slope = river_slope(x, layout)
    across = abs(z - river_z(x, layout)) / math.hypot(1.0, slope)   # distance from the centre line

    (nx, nz), _ = crossing_axis(0.0, layout)
    along_centre, across_centre = x * nz - z * nx, x * nx + z * nz     # island frame at the map centre
    taper = 30.0
    widen = _smooth((island['half_length_m'] + taper - abs(along_centre)) / taper)
    half = _lerp(river['width_m'] / 2, island['half_width_m'] + island['arm_width_m'], widen)
    for foot_x in _crossing_xs(layout, 'footbridge'):      # pinch the river so a 25 m footbridge spans it
        along = abs(x - foot_x) * math.hypot(1.0, slope)
        half = _lerp(half, river['footbridge_width_m'] / 2, _smooth((40 - along) / 15))

    bed, wall = river['bed_m'], river['wall_m']
    for ford_x in _ford_xs(layout):
        # Inside a ford strip the bed rises to the ford level and the walls become gentle ramps.
        along = abs(x - ford_x) * math.hypot(1.0, slope)
        weight = 1.0 - _smooth((along - ford['width_m'] / 2) / wall)
        bed = max(bed, _lerp(river['bed_m'], ford['bed_m'], weight))
        wall = max(wall, _lerp(river['wall_m'], ford['ramp_m'], weight))

    if across <= half:
        height = bed
    elif across < half + wall:
        height = _lerp(bed, river['bank_m'], (across - half) / wall)
    else:
        nearest_base = min(math.hypot(x - bx, z - bz) for bx, bz in _base_positions(layout))
        fade = _smooth((nearest_base - 40) / 60) * _smooth((across - half - wall - 10) / 50)
        height = river['bank_m'] + _undulation(x, z) * fade

    ellipse = math.hypot(along_centre / island['half_length_m'], across_centre / island['half_width_m'])
    shore = river['wall_m'] / island['half_width_m']      # the shore slopes down inside the island edge
    if ellipse < 1:
        height = max(height, _lerp(island['top_m'], river['bed_m'], (ellipse - (1 - shore)) / shore))
    return height


PROBE_EAST_M, PROBE_NORTH_M = 8.0, 4.0


def probe_height_at(x, z, half=384.0):
    """Orientation probe: a plane rising 8 m toward +x (east) and 4 m toward +z (north) per half
    terrain width. Entity heights read back after import reveal how image axes map to the world."""
    return 12.0 + PROBE_EAST_M * x / half + PROBE_NORTH_M * z / half


def heightmap_pixels(layout, size_px, max_height_m, flip_z=False, height=None):
    """Row-major grey bytes, row 0 = image bottom (TGA origin), x east across a row."""
    height = height or (lambda x, z: height_at(x, z, layout))
    half = layout.get('terrain_m', layout['size_m']) / 2   # the height grid includes the border
    span = size_px - 1
    out = bytearray(size_px * size_px)
    for j in range(size_px):
        z = (2 * j - span) * half / span
        if flip_z:
            z = -z
        for i in range(size_px):
            x = (2 * i - span) * half / span
            out[j * size_px + i] = round(min(1.0, max(0.0, height(x, z) / max_height_m)) * 255)
    return bytes(out)


def write_tga(path, pixels, size_px):
    """32-bit BGRA uncompressed TGA, bottom-left origin: the format WorldBuilder exports."""
    import struct
    header = struct.pack('<BBBHHBHHHHBB', 0, 0, 2, 0, 0, 0, 0, 0, size_px, size_px, 32, 0x08)
    body = bytearray()
    for value in pixels:
        body += bytes((value, value, value, 255))
    Path(path).write_bytes(header + bytes(body))


class SnapError(Exception):
    """A layout target has no placed entity to move, or two targets want the same one."""


def yaw_rotation(heading_deg):
    """Row-major 3x3 rotation about the vertical axis, in the form stock .sgb records use."""
    c, s = math.cos(math.radians(heading_deg)), math.sin(math.radians(heading_deg))
    return (c, 0.0, s, 0.0, 1.0, 0.0, -s, 0.0, c)


def _target_height(target, layout):
    if target.kind in ('bridge', 'island_bridge', 'footbridge'):
        return layout['bridge_height_m']
    return height_at(target.x, target.z, layout)


def _same(a, b):
    return a.lower() == b.lower()


def snap_targets(placed, targets, layout, radius_m=60.0):
    """Exact (position, rotation) for the entity standing in for each target.

    Bases are matched by owner; every other target takes the nearest entity of its blueprint within
    radius_m. Yaw is the target heading plus the layout's per-kind yaw offset (default 0).
    """
    offsets = layout.get('yaw_offset_deg', {})
    chosen = {}
    for target in (t for t in targets if t.blueprint):
        if target.player is not None:      # bases and entry points belong to a player
            candidates = [(0.0, k) for k, e in placed.items() if e.owner == target.player and _same(e.blueprint, target.blueprint)]
        else:
            candidates = sorted((math.hypot(e.position[0] - target.x, e.position[2] - target.z), k)
                                for k, e in placed.items() if _same(e.blueprint, target.blueprint))
            candidates = [c for c in candidates if c[0] <= radius_m]
        if not candidates:
            raise SnapError(f'no {target.kind} entity within {radius_m:.0f} m of ({target.x:.1f}, {target.z:.1f})')
        entity_id = candidates[0][1]
        if entity_id in chosen:
            raise SnapError(f'entity {entity_id} is nearest to two {target.kind} targets; place them further apart')
        position = (target.x, _target_height(target, layout), target.z)
        chosen[entity_id] = (position, yaw_rotation(target.heading + offsets.get(target.kind, 0.0)))
    return chosen


def check_entities(placed, layout, tol_m=0.5):
    """Messages for missing, extra or misplaced gameplay entities, wrong owners and asymmetry."""
    targets = [t for t in expand(layout) if t.blueprint]
    relevant = {t.blueprint.lower() for t in targets}
    messages, matched, found = [], set(), []
    for target in targets:
        hits = [k for k, e in placed.items() if k not in matched and _same(e.blueprint, target.blueprint)
                and math.hypot(e.position[0] - target.x, e.position[2] - target.z) <= tol_m]
        if not hits:
            messages.append(f'missing {target.kind} at ({target.x:.1f}, {target.z:.1f})')
            continue
        matched.add(hits[0])
        entity = placed[hits[0]]
        found.append(target._replace(x=entity.position[0], z=entity.position[2]))
        if target.player is not None and entity.owner != target.player:
            messages.append(f'{target.kind} at ({target.x:.1f}, {target.z:.1f}) has owner {entity.owner}, expected player {target.player}')
    for k, e in placed.items():
        if k not in matched and e.blueprint.lower() in relevant:
            messages.append(f'extra {e.blueprint} at ({e.position[0]:.1f}, {e.position[2]:.1f})')
    return messages + find_asymmetries(found, tol_m=tol_m, tol_deg=360.0)


def check_map(scenario, layout):
    return check_entities(sgb.entities(scenario), layout)


def main(argv=None):
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    heightmap = commands.add_parser('heightmap', help='write the terrain height map as a WorldBuilder TGA')
    probe = commands.add_parser('probe', help='write the orientation probe height map')
    for command in (heightmap, probe):
        command.add_argument('--size', type=int, required=True, help='pixels per side (template grid size)')
        command.add_argument('--max-height', type=float, default=32.0, help='metres mapped to white')
        command.add_argument('--flip-z', action='store_true', help='image rows run north to south')
        command.add_argument('--out', type=Path, required=True)
    heightmap.add_argument('--layout', type=Path, required=True)
    probe.add_argument('--terrain', type=float, required=True, help='metres covered by the height grid')
    check = commands.add_parser('check', help='compare a saved map with the layout')
    snap = commands.add_parser('snap', help='move placed entities to the layout coordinates')
    for command in (check, snap):
        command.add_argument('--layout', type=Path, required=True)
        command.add_argument('--sgb', type=Path, required=True)
    snap.add_argument('--out', type=Path, required=True)
    args = parser.parse_args(argv)
    if args.command == 'check':
        messages = check_map(sgb.load(args.sgb), load_layout(args.layout))
        print('\n'.join(messages) if messages else 'ok: the map matches the layout')
        raise SystemExit(1 if messages else 0)
    if args.command == 'snap':
        scenario = sgb.load(args.sgb)
        moves = snap_targets(sgb.entities(scenario), expand(load_layout(args.layout)), load_layout(args.layout))
        args.out.write_bytes(sgb.patch_transforms(scenario, moves))
        print(f'{args.out}: moved {len(moves)} entities')
        return
    if args.command == 'heightmap':
        layout = load_layout(args.layout)
        pixels = heightmap_pixels(layout, args.size, args.max_height, args.flip_z)
    else:
        layout = {'size_m': 512, 'terrain_m': args.terrain}
        pixels = heightmap_pixels(layout, args.size, args.max_height, args.flip_z,
                                  height=lambda x, z: probe_height_at(x, z, args.terrain / 2))
    write_tga(args.out, pixels, args.size)
    print(f'{args.out}: {args.size} x {args.size}, maximum {max(pixels) / 255 * args.max_height:.2f} m')


def _angle_gap(a, b):
    return abs((a - b + 180.0) % 360.0 - 180.0)


def find_asymmetries(placements, tol_m=0.5, tol_deg=1.0):
    """Messages for placements without a point-symmetric twin (same kind; same blueprint except bases)."""
    messages = []
    for p in placements:
        if math.hypot(p.x, p.z) <= tol_m:
            continue  # a centre item is its own twin
        twins = [q for q in placements if q.kind == p.kind
                 and q.blueprint == p.blueprint
                 and math.hypot(q.x + p.x, q.z + p.z) <= tol_m
                 and (p.kind in ('chokepoint',) or _angle_gap(q.heading, p.heading + 180.0) <= tol_deg
                      or (p.kind in CROSSING_KINDS and _angle_gap(q.heading, p.heading) <= tol_deg))]
        if p.player is not None:
            twins = [q for q in twins if q.player == (p.player + 4) % 8]
        if not twins:
            messages.append(f'{p.kind} at ({p.x:.1f}, {p.z:.1f}) has no twin at ({-p.x:.1f}, {-p.z:.1f})')
    return messages


if __name__ == "__main__":
    main()
