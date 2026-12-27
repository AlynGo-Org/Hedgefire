"""The Stonewall maps (docs/stonewall.md; settings: config/stonewall-maps.json): ordinary maps turned into towns to hold.

  python scripts/build-stonewall-maps.py --write [MAP...]   write the maps into workspace/Hedgefire/Data/scenarios/mp/ops/stonewall/
  python scripts/build-stonewall-maps.py --check            verify them against the report and the settings

A map keeps its ground, roads and houses. Changed: its strategic points become invisible control structures, which the players hold from the
start: nothing to capture, and their whole land supplied, as on the stock Stonewall map; its start places become the kind that gives no
headquarters, all in the town. Groups for the script: what stands in the way of the headquarters and the special buildings, which it takes
away as the game begins, and the bridges, which it makes safe. Whether a tank can then drive every road to its end, leave every headquarters and
reach every special building is computed from the map's own path record (reach), before the game ever starts. The special buildings (scripts/build-stonewall.js) the script puts down
itself, and the enemy's roads are places in the map's script, not in the map.

Each map gets its .info, .options (the lobby's Stonewall list, computers beside people), its script with HedgefireSW_MapData(), the script of its
groups, its pictures (with the lobby's: the town's special buildings framed, the headquarters' places, the enemy's roads), and its own weather as a
preset, so that a night attack can end.

The stock Boucamps map itself leaves the lobby's list: the engine mounts the Operations module, with its older balance, for every map whose name that
module's archive holds (run 20261226T030202Z), and the lobby's settings do not reach the stock mode. Its .info is laid over with the kind of a campaign map
and its .options without the kind of operation, by which the lobby picks the first map of a new game.

The maps and pictures are large and other people's work: not tracked by Git. Their sources: downloads/stonewall-maps/source/<id>/ (not tracked,
hashes in the report), Boucamps from the game's own archive.
"""
from __future__ import annotations

import copy
import hashlib
import io
import json
import math
import re
import struct
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

import relic_chunky as rc
from rgt_icons import archive_file as stored
from sga import Sga

KIT = Path(__file__).resolve().parents[1]
CONFIG = json.loads((KIT / 'config/stonewall-maps.json').read_text(encoding='utf-8'))
OUT = KIT / 'workspace/Hedgefire/Data/scenarios/mp/ops/stonewall'
WEATHER = KIT / 'workspace/Hedgefire/Data/art/scenarios/presets/atmosphere'
SOURCES = KIT / 'downloads/stonewall-maps/source'
REPORT = KIT / 'reports/stonewall-maps-verification.json'
STRINGS = KIT / 'workspace/Hedgefire/Locale/English/Hedgefire.ucs'
ART = KIT.parent / 'WW2/Archives/WW2Art.sga'
HOUSES = 'ebps\\environment\\art_ambient\\buildings\\normandy_urban\\buildings\\'
BUILDINGS = {name: f'{HOUSES}{spec["house"]}\\hedgefire_sw_{name}' for name, spec in
             json.loads((KIT / 'config/stonewall-texts.json').read_text(encoding='utf-8'))['buildings'].items()}
ART_FILES: set[str] = set()
START, ENTRY = 'ebps\\gameplay\\starting_position_sp', 'ebps\\gameplay\\map_entry_point'
CONTROL = 'ebps\\gameplay\\sp_invisible_control_structure'
POINTS = re.compile(r'\\gameplay\\(strategic_point|fuel|munition|victory|vp_|starting_position|map_entry_point|sp_invisible_control|(?:high|medium|low)?_?(?:fuel|munition)s?_point|[a-z_]*point)', re.I)
KEEP = re.compile(r'bridge|\\gameplay\\|splat', re.I)  # a sign or a water tower in the way goes too: a sign held a headquarters' door shut (run 20261226T034101Z)


def archive_file(archive: Path, path: str) -> bytes:
    """A file of a game archive; some archives keep the folder data/ in their paths, some do not."""
    found = stored(archive, path) or stored(archive, 'data/' + path)
    if found is None:
        raise SystemExit(f'{archive.name}: no {path}')
    return found


def unfinished(town: 'Map', entities) -> list[str]:
    """The houses among them that the game never finished: a model without its .rgo and .rpb. The engine gives such a one a box of 200 metres in which
    nobody can stand, and the map's own path record knows nothing of it (Urban Battle, run 20261226T042926Z)."""
    global ART_FILES
    if not ART_FILES:
        for archive in ('WW2ArtAmbient', 'WW2ArtHigh'):
            ART_FILES |= {entry['path'].lower().replace('\\', '/') for entry in Sga(ART.with_name(archive + '.sga')).entries}
    out = set()
    for one in entities:
        name = town.name(one).lower().replace('\\', '/')
        model = 'art/models/' + name.removeprefix('ebps/')
        if '/buildings/' in name and model + '.rgm' in ART_FILES and model + '.rgo' not in ART_FILES and model + '.rpb' not in ART_FILES:
            out.add(name.rsplit('/', 1)[-1])
    return sorted(out)


def path_record(file) -> bytes:
    """The map's room for movement, SMEG/WRLD/WLDI/PFDR/PRMP."""
    front = list(file.chunks)
    while front:
        chunk = front.pop()
        if chunk.cid.strip() == b'PRMP':
            return chunk.data
        front += getattr(chunk, 'children', None) or []
    raise SystemExit('no path record in the map')


def child(chunk, cid: bytes):
    return next(one for one in chunk.children if one.cid.strip() == cid.strip())


def text(value: str) -> bytes:
    return struct.pack('<I', len(value)) + value.encode('latin-1')


def data_chunk(cid: bytes, version: int, data: bytes):
    return rc.Chunk(b'DATA', cid, version, b'\xff\xff\xff\xff\0\0\0\0', b'', data)


def fold(cid: bytes, version: int, children: list):
    return rc.Chunk(b'FOLD', cid, version, b'\0' * 8, b'', b'', children)


class Map:
    def __init__(self, data: bytes):
        self.file = rc.read(data)
        self.world = child(next(chunk for chunk in self.file.chunks if chunk.cid == b'SCEN'), b'GEWD')
        self.places = child(self.world, b'SMEG')
        table = child(self.places, b'EBPT').data
        count, offset, self.names = struct.unpack_from('<I', table)[0], 4, []
        for _ in range(count):
            size, = struct.unpack_from('<I', table, offset)
            self.names.append(table[offset + 4:offset + 4 + size].decode('latin-1'))
            offset += 4 + size
        self.list, self.second = child(self.places, b'ENTL'), child(self.places, b'EALS')
        self.entities = {struct.unpack_from('<I', child(one, b'ENTI').data)[0]: one for one in self.list.children if one.cid == b'ENTY'}
        self.art = {struct.unpack_from('<I', child(one, b'EIDI').data)[0]: one for one in self.second.children if one.cid == b'EART'}
        self.players = [one for one in child(self.places, b'PLLS').children if one.cid == b'PLYR']
        self.next = max(self.entities) + 1

    def record(self, entity: int) -> list:
        return list(struct.unpack('<II9f3f', child(self.entities[entity], b'ENTI').data))

    def name(self, entity: int) -> str:
        return self.names[self.record(entity)[1]]

    def at(self, entity: int) -> tuple[float, float]:
        record = self.record(entity)
        return record[11], record[13]

    def blueprint(self, name: str) -> int:
        if name not in self.names:
            self.names.append(name)
        return self.names.index(name)

    def ground(self, x: float, z: float) -> float:
        near = sorted((math.dist((x, z), self.at(one)), self.record(one)[12]) for one in self.entities if not POINTS.search(self.name(one)))[:9]
        heights = sorted(height for _, height in near)
        return heights[len(heights) // 2]

    def add(self, name: str, x: float, z: float, model: tuple, yaw: float = 0.0) -> int:
        entity, art = copy.deepcopy(model[0]), copy.deepcopy(model[1])
        number, self.next = self.next, self.next + 1
        cos, sin = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        child(entity, b'ENTI').data = struct.pack('<II9f3f', number, self.blueprint(name), cos, 0, sin, 0, 1, 0, -sin, 0, cos, x, self.ground(x, z), z)
        child(art, b'EIDI').data = struct.pack('<I', number)
        self.list.children.append(entity)
        self.second.children.append(art)
        self.entities[number], self.art[number] = entity, art
        return number

    def change(self, entity: int, blueprint: str, place: tuple[float, float] | None = None) -> None:
        record = self.record(entity)
        record[1] = self.blueprint(blueprint)
        if place is not None:
            record[11:14] = [place[0], self.ground(*place), place[1]]
        child(self.entities[entity], b'ENTI').data = struct.pack('<II9f3f', *record)

    def give(self, owner, ids: list[int], less: list[int] = ()) -> None:
        owned = child(owner, b'EGRP')
        count, = struct.unpack_from('<I', owned.data)
        held = [one for one in struct.unpack_from(f'<{count}I', owned.data, 4) if one not in less]
        held += [one for one in ids if one not in held]
        owned.data = struct.pack(f'<I{len(held)}I', len(held), *held)

    def write(self, groups: dict[str, list[int]]) -> bytes:
        child(self.places, b'EBPT').data = struct.pack('<I', len(self.names)) + b''.join(text(name) for name in self.names)
        child(self.world, b'SMKR').children = [data_chunk(b'SMKI', 1, struct.pack('<I', 0))]
        child(self.world, b'WAYS').children = [data_chunk(b'DATA', 0, struct.pack('<I', 0))]
        folder = child(child(self.world, b'GMGR'), b'EGMP')
        folder.children = [data_chunk(b'EMSZ', 1, struct.pack('<I', len(groups)))] + [
            fold(b'ESGP', 1, [data_chunk(b'EGPI', 1, struct.pack('<I', number + 1) + text(name)), data_chunk(b'EGRP', 2000, struct.pack(f'<I{len(ids)}I', len(ids), *ids))])
            for number, (name, ids) in enumerate(groups.items())]
        return rc.write(self.file)


def source(name: str, spec: dict) -> tuple[bytes, dict[str, bytes]]:
    place = spec['source']
    if 'archive' in place:
        archive = KIT.parent / place['archive']
        read = lambda ending: archive_file(archive, place['path'] + ending)
        return read('.sgb'), {ending: read(ending) for ending in ('_mm.tga', '_tml.tga', '_map_base.tga', '_map_slots.tga')}
    folder = SOURCES / place['folder']
    base = folder / place['name']
    if not base.with_name(base.name + '.sgb').is_file():
        raise SystemExit(f'{name}: no source map in {folder.relative_to(KIT)}')
    return base.with_name(base.name + '.sgb').read_bytes(), {ending: base.with_name(base.name + ending).read_bytes() for ending in ('_mm.tga', '_tml.tga')}


def convert(name: str, spec: dict, data: bytes) -> tuple[bytes, dict, bytes]:
    town = Map(data)
    counts, groups = {}, {}
    # The stock map's special buildings give their places to the mod's.
    for old, new in spec.get('replace', {}).items():
        for index, blueprint in enumerate(town.names):
            if blueprint.lower().endswith('\\' + old):
                town.names[index] = BUILDINGS[new]
        groups[f'eg_sw_{new}'] = [one for one in town.entities if town.name(one) == BUILDINGS[new]]
        if len(groups[f'eg_sw_{new}']) != 1:
            raise SystemExit(f'{name}: {len(groups[f"eg_sw_{new}"])} buildings for {new}')
    # Nothing is taken out of the file: its territory, its pathfinding and its walls name entities by number, and a number nobody has
    # ends the loading ("Invalid entity ID in LoadEntity", 2026-12-26). The script clears what is in the way once the game runs.
    starts = sorted(one for one in town.entities if '\\starting_position' in town.name(one).lower())
    entries = sorted(one for one in town.entities if town.name(one).lower().endswith('map_entry_point'))
    points = [one for one in town.entities if POINTS.search(town.name(one)) and one not in starts and one not in entries]
    model = (copy.deepcopy(town.entities[starts[0]]), copy.deepcopy(town.art[starts[0]]))
    for one in points:
        town.change(one, CONTROL)
    groups['eg_sw_control'] = points or [town.add(CONTROL, *spec['centre'], model)]
    circles = [(*seat['at'], CONFIG['clear'] if 'buildings' in spec else 0) for seat in spec['headquarters']] + [(*one['at'], one['clear']) for one in spec.get('buildings', {}).values()] + [tuple(one) for one in spec.get('clear_more', [])]
    cleared = {one for one in town.entities if spec.get('remove') and re.search(spec['remove'], town.name(one), re.I)}
    for x, z, radius in circles:
        for one in town.entities:
            label = town.name(one).lower()
            reach = radius + (5 if '\\buildings\\' in label else 0)
            if radius and math.dist((x, z), town.at(one)) < reach and not KEEP.search(label):
                cleared.add(one)
    groups['eg_sw_clear'] = sorted(cleared)
    left = unfinished(town, [one for one in town.entities if one not in cleared])
    if left:
        raise SystemExit(f'{name}: houses the game never finished close the ground around them; take them out with "remove": {left}')
    groups['eg_sw_bridges'] = [one for one in town.entities if 'bridge' in town.name(one).lower()]
    # Eight starts of the kind that gives no headquarters, in the town, and eight ways in: the map's own, moved, and new ones.
    for number, player in enumerate(town.players):
        x, z = spec['headquarters'][number % 4]['toward']
        place, way = (x + number // 4, z), spec['ways'][number % len(spec['ways'])][0]
        ids = []
        for own, blueprint, where in ((starts, START, place), (entries, ENTRY, way)):
            if number < len(own):
                town.change(own[number], blueprint, where)
                ids.append(own[number])
            else:
                ids.append(town.add(blueprint, *where, model))
        for other in town.players:
            town.give(other, ids if other is player else [], [] if other is player else ids)
    # The map's own weather as a preset file, whose only chunk holds the same record.
    preset = rc.read(archive_file(ART, 'art/scenarios/presets/atmosphere/sample_sunny.aps'))
    preset.chunks[-1].children = [copy.deepcopy(child(town.world, b'ATMO'))]
    counts['entities'] = len(town.entities)
    return town.write(groups), {'groups': {key: len(value) for key, value in groups.items()}, **counts}, rc.write(preset)


HEADQUARTERS = 13  # metres, each way
HOUSE_SIZES = {'bank': (17, 9), 'manor': (24, 13), 'church': (13, 13), 'garage': (9, 13)}  # metres
# Who drives and walks: the layer of the path record and the metres each way that his middle needs free.
MOVERS = {'a car or a squad': (1, 1), 'a tank': (3, 2)}


def reach(name: str, spec: dict, data: bytes) -> list[str]:
    """What the players or the enemy cannot reach, [] when nothing. The map keeps, for each of four kinds of movement, how much room every square
    metre has (PFDR/PRMP: 0 where nothing passes); the second layer is the strictest, for all who cannot crush anything, the fourth is the heavy
    tanks', who drive over fences and walls. What the script clears is opened, what it builds is closed, and the rest must hang together."""
    town = Map(data)
    paths = path_record(town.file)
    width, height = struct.unpack('<2I', paths[:8])
    seats = spec['headquarters']
    circles = [(*seat['at'], CONFIG['clear'] if 'buildings' in spec else 0) for seat in seats] + [(*one['at'], one['clear']) for one in spec.get('buildings', {}).values()] + [tuple(one) for one in spec.get('clear_more', [])]

    def cells(x: float, z: float, radius: float):
        for row in range(max(0, int(z + height / 2 - radius)), min(height, int(z + height / 2 + radius) + 1)):
            for column in range(max(0, int(x + width / 2 - radius)), min(width, int(x + width / 2 + radius) + 1)):
                if math.dist((column - width / 2 + 0.5, row - height / 2 + 0.5), (x, z)) <= radius:
                    yield row * width + column

    lost = []
    for mover, (layer, need) in MOVERS.items():
        start = 28 + 8 * layer + layer * width * height
        free = bytearray(1 if value else 0 for value in paths[start:start + width * height])
        for x, z, radius in circles:
            if radius:
                for cell in cells(x, z, radius):
                    free[cell] = 1

        def block(x: float, z: float, long: float, deep: float, turn: float):
            for cell in cells(x, z, math.hypot(long, deep) / 2):
                dx, dz = cell % width - width / 2 + 0.5 - x, cell // width - height / 2 + 0.5 - z
                if abs(dx * math.cos(turn) + dz * math.sin(turn)) <= long / 2 and abs(dz * math.cos(turn) - dx * math.sin(turn)) <= deep / 2:
                    free[cell] = 0
        for seat in seats:
            block(*seat['at'], HEADQUARTERS, HEADQUARTERS, math.atan2(seat['toward'][1] - seat['at'][1], seat['toward'][0] - seat['at'][0]))
        for one, place in spec.get('buildings', {}).items():
            block(*place['at'], *HOUSE_SIZES[one], math.radians(place['yaw'] - 90))

        def room(cell: int) -> bool:
            row, column = divmod(cell, width)
            return need <= row < height - need and need <= column < width - need and all(
                all(free[(row + down) * width + column - need:(row + down) * width + column + need + 1]) for down in range(-need, need + 1))
        seen, tried = bytearray(width * height), bytearray(width * height)
        front = [cell for cell in cells(*spec['centre'], 14) if room(cell)][:1]
        if not front:
            lost.append(f'{name}: no room for {mover} in the middle')
            continue
        seen[front[0]] = 1
        while front:
            cell = front.pop()
            for other in (cell - 1, cell + 1, cell - width, cell + width):
                if 0 <= other < width * height and not tried[other]:
                    tried[other] = 1
                    if room(other):
                        seen[other] = 1
                        front.append(other)

        def met(x: float, z: float, radius: float) -> bool:
            return any(seen[cell] for cell in cells(x, z, radius))
        lost += [f'{name}: road {number} cannot be driven by {mover} at {point}' for number, way in enumerate(spec['ways'], 1) for point in way if not met(*point, 6)]
        for number, seat in enumerate(seats, 1):
            far = math.dist(seat['at'], seat['toward'])
            door = [seat['at'][axis] + (seat['toward'][axis] - seat['at'][axis]) * 12 / far for axis in (0, 1)]
            if not met(*door, 4):
                lost.append(f'{name}: no way out for {mover} of headquarters {number} at {[round(value) for value in door]}')
        lost += [f'{name}: {mover} cannot reach the {one}' for one, place in spec.get('buildings', {}).items() if not met(*place['at'], max(HOUSE_SIZES[one]) / 2 + 6)]
    return lost


def lua(value) -> str:
    if isinstance(value, str):
        return f'"{value}"'
    if isinstance(value, (list, tuple)):
        return '{' + ', '.join(lua(one) for one in value) + '}'
    return str(value)


def scripts(name: str, spec: dict) -> dict[str, str]:
    weather = 'data:art/scenarios/presets/atmosphere/'
    seats = ', '.join('{%s, %s, toward = {%s, %s}}' % (*seat['at'], *seat['toward']) for seat in spec['headquarters'])
    ways = ',\n'.join('\t\t\t{points = {%s}}' % ', '.join('{%s, %s}' % tuple(point) for point in way) for way in spec['ways'])
    # A special building the map has is a group; one that is not there yet a place, with the way it looks.
    look = lambda yaw: (round(math.cos(math.radians(yaw)), 3), round(math.sin(math.radians(yaw)), 3))
    buildings = ', '.join(f'{one} = eg_sw_{one}' for one in spec['replace'].values()) if 'replace' in spec else ', '.join(
        '%s = {%s, %s, look = {%s, %s}}' % (one, *place['at'], *look(place['yaw'])) for one, place in spec['buildings'].items())
    main = f'''-- Generated by scripts/build-stonewall-maps.py from config/stonewall-maps.json. Do not edit.
-- Stonewall on {name}: the mode is Data/scar/hedgefire_stonewall.scar (docs/stonewall.md); this gives it the map's places.

import("ScarUtil.scar")
import("hedgefire_stonewall.scar")

function OnGameSetup()
	World_EnableReplacementObjectForEmptyPlayers(false)
end

function OnGameRestore()
	Game_DefaultGameRestore()
end

function HedgefireSW_MapData()
	return {{
		name = "{name}", centre = {{{spec['centre'][0]}, {spec['centre'][1]}}}, radius = {spec['radius']},
		control = eg_sw_control, bridges = eg_sw_bridges,
		clear = eg_sw_clear,
		buildings = {{{buildings}}},
		headquarters = {{{seats}}},
		ways = {{
{ways},
		}},
		day = "{weather}{spec.get('day', f'hedgefire_sw_{name}')}.aps", night = "{weather}{spec['night']}.aps",{' light = true, -- the day is loaded at the start' if 'day' in spec else ''}
	}}
end

function OnInit()
	HedgefireSW_Init()
end

Scar_AddInit(OnInit)
'''
    names = (*(f'eg_sw_{one}' for one in spec.get('replace', {}).values()), 'eg_sw_control', 'eg_sw_clear', 'eg_sw_bridges')
    ids = 'function OnInitID()\n\n' + ''.join(f'\t{one} = EGroup_CreateIfNotFound("{one}")\n' for one in names) + '\nend\n'
    return {'.scar': main, '_id.scar': ids}


def string_id(wanted: str) -> int:
    for line in STRINGS.read_bytes()[2:].decode('utf-16le').splitlines():
        number, _, value = line.partition('\t')
        if value == wanted and 19024200 <= int(number) <= 19024999:
            return int(number)
    raise SystemExit(f'no string "{wanted}": run node scripts/build-stonewall.js --write')


def settings(name: str, spec: dict) -> dict[str, str]:
    texts = json.loads((KIT / 'config/stonewall-texts.json').read_text(encoding='utf-8'))['texts']
    info = f'''HeaderInfo =  
{{
	scenarioname = "${string_id(texts['map_' + name])}",
	scenariodescription = "${string_id(texts['map_' + name + '_text'])}",
	maxplayers = 8,
	date = "12/26/2026 12:00 PM",
	scenarioabbrname = "",
	savedname = "",
	version = 2004,
	mapsize =  
	{{
		{spec['size'][0]},
		{spec['size'][1]},
	}},
	music = "",
	scenariotype = 2,
	modname = "RelicCoHO",
}}

'''
    stock = archive_file(KIT.parent / 'CoH/OPS/Archives/OPSData.sga', 'scenarios/mp/ops/stonewall/stonewall_boucamps.options').decode('latin-1')
    options = re.sub(r'disallow_ai_partners\s*=\s*true', 'disallow_ai_partners = false', stock)
    if options == stock:
        raise SystemExit('the stock .options no longer forbid computer partners')
    return {'.info': info.replace('\n', '\r\n'), '.options': options}


PICTURE = 512


def lobby_pictures(spec: dict, overview: bytes) -> dict[str, bytes]:
    """The lobby's picture of the map, which an Operations map has beside its overview: _map_base with a white dot on every headquarters' place
    and _map_slots with the players' numbers too. Without them the lobby shows a photograph of its own (seen with Central Island, 2026-12-26)."""
    width, height = spec['size']
    scale = PICTURE / max(width, height)
    ground = Image.open(io.BytesIO(overview)).convert('RGB').resize((round(width * scale), round(height * scale)), Image.LANCZOS)
    left, top = (PICTURE - ground.width) // 2, (PICTURE - ground.height) // 2
    base = Image.new('RGB', (PICTURE, PICTURE), (38, 34, 28))
    base.paste(ground, (left, top))
    at = lambda x, z: (left + (x + width / 2) * scale, top + (height / 2 - z) * scale)
    draw = ImageDraw.Draw(base, 'RGBA')
    for name, place in spec['buildings'].items():
        long, deep = (value * scale / 2 for value in HOUSE_SIZES[name])
        x, y = at(*place['at'])
        # A house looks along its yaw; its front is the long side.
        turn = math.radians(place['yaw'] - 90)
        corners = [(x + a * long * math.cos(turn) - b * deep * math.sin(turn), y - a * long * math.sin(turn) - b * deep * math.cos(turn)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for size, colour in ((6, (255, 255, 255, 70)), (2, (255, 255, 255, 255))):
            draw.line([*corners, corners[0], corners[1]], fill=colour, width=size, joint='curve')
    for way in spec['ways']:
        (x, y), (tx, ty) = at(*way[0]), at(*way[1])
        far = math.hypot(tx - x, ty - y) or 1
        dx, dy = (tx - x) / far, (ty - y) / far
        x, y = min(max(x, 10), PICTURE - 10), min(max(y, 10), PICTURE - 10)
        draw.polygon([(x + dx * 14, y + dy * 14), (x - dy * 8, y + dx * 8), (x + dy * 8, y - dx * 8)], fill=(178, 34, 24, 255), outline=(20, 16, 12, 255))
    seats = [at(*seat['at']) for seat in spec['headquarters']]
    for x, y in seats:
        draw.ellipse([x - 6, y - 6, x + 6, y + 6], fill=(255, 255, 255, 255), outline=(20, 16, 12, 255))
    slots = base.copy()
    draw, font = ImageDraw.Draw(slots), ImageFont.load_default(26)
    for number, (x, y) in enumerate(seats, 1):
        draw.text((x + 16, y - 12), str(number), font=font, fill=(255, 255, 255), stroke_width=2, stroke_fill=(20, 16, 12), anchor='mm')

    def tga(picture: Image.Image) -> bytes:
        out = io.BytesIO()
        picture.convert('RGBA').save(out, 'TGA')
        return out.getvalue()
    return {'_map_base.tga': tga(base), '_map_slots.tga': tga(slots)}


def build(name: str) -> tuple[dict[Path, bytes], dict]:
    spec = CONFIG['maps'][name]
    data, pictures = source(name, spec)
    if 'buildings' in spec:  # Boucamps has the stock map's own
        pictures = {**pictures, **lobby_pictures(spec, pictures['_mm.tga'])}
    scenario, facts, weather = convert(name, spec, data)
    base = OUT / f'stonewall_{name}'
    out = {base.with_name(base.name + '.sgb'): scenario}
    if 'day' not in spec:
        out[WEATHER / f'hedgefire_sw_{name}.aps'] = weather
    out.update({base.with_name(base.name + ending): picture for ending, picture in pictures.items()})
    out.update({base.with_name(base.name + ending): value.replace('\r\n', '\n').replace('\n', '\r\n').encode('latin-1') for ending, value in {**scripts(name, spec), **settings(name, spec)}.items()})
    facts['source'] = hashlib.sha256(data).hexdigest()
    return out, facts


def hidden_stock_map() -> dict[Path, bytes]:
    stock = archive_file(KIT.parent / 'CoH/OPS/Archives/OPSData.sga', 'scenarios/mp/ops/stonewall/stonewall_boucamps.info').decode('latin-1')
    hidden, count = re.subn(r'scenariotype(\s*)=(\s*)2', r'scenariotype\1=\g<2>1', stock)
    if count != 1:
        raise SystemExit('the stock Boucamps .info has no scenario type to change')
    # Without its kind of operation it is no Stonewall map at all. As long as it was one, a new game of the lobby began with it, although the list showed
    # Hedgefire's: whoever started without touching the list got the stock mode, and nobody else could join ("Incompatible map", LAN match
    # 20261226T052914Z).
    stock = archive_file(KIT.parent / 'CoH/OPS/Archives/OPSData.sga', 'scenarios/mp/ops/stonewall/stonewall_boucamps.options').decode('latin-1')
    options, count = re.subn(r'operation_map_type\s*=\s*stonewall\s*', '', stock)
    if count != 1:
        raise SystemExit('the stock Boucamps .options names no kind of operation')
    return {OUT / 'stonewall_boucamps.info': hidden.encode('latin-1'), OUT / 'stonewall_boucamps.options': options.encode('latin-1')}


def main() -> int:
    arguments = sys.argv[1:]
    names = {f'stonewall_{name}.sgb' for name in CONFIG['maps']}
    if 'stonewall_boucamps.sgb' in names:
        raise SystemExit("a map named as the stock one runs in the Operations module, not in Hedgefire")
    report = json.loads(REPORT.read_text(encoding='utf-8')) if REPORT.is_file() else {'maps': {}}
    failures = []
    if arguments[:1] == ['--write']:
        wanted = arguments[1:] or list(CONFIG['maps'])
        for name in wanted:
            out, facts = build(name)
            for path, data in out.items():
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(data)
            report['maps'][name] = {**facts, 'files': {str(path.relative_to(KIT)).replace('\\', '/'): hashlib.sha256(data).hexdigest() for path, data in out.items()}}
            print(name, json.dumps({key: value for key, value in facts.items() if key != 'source'}), f'{sum(map(len, out.values())) / 1e6:.0f} MB')
        for path, data in hidden_stock_map().items():
            path.write_bytes(data)
        report['maps'] = {name: report['maps'][name] for name in CONFIG['maps'] if name in report['maps']}
        report['ok'] = True
        REPORT.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    elif arguments != ['--check']:
        raise SystemExit(__doc__)
    for path, data in hidden_stock_map().items():
        if not path.is_file() or path.read_bytes() != data:
            failures.append(f'{path.name}: does not hide the stock map')
    for path in OUT.glob('*.sgb'):
        if path.name not in names:
            failures.append(f'{path.name}: no map of the settings')
    for name, spec in CONFIG['maps'].items():
        held = report['maps'].get(name)
        if held is None:
            failures.append(f'{name}: not built')
            continue
        for path, digest in held['files'].items():
            file = KIT / path
            if not file.is_file():
                failures.append(f'{path}: missing')
            elif hashlib.sha256(file.read_bytes()).hexdigest() != digest:
                failures.append(f'{path}: changed since it was built')
        base = OUT / f'stonewall_{name}'
        if base.with_name(base.name + '.sgb').is_file():
            failures += reach(name, spec, base.with_name(base.name + '.sgb').read_bytes())
        for ending, value in {**scripts(name, spec), **settings(name, spec)}.items():
            file = base.with_name(base.name + ending)
            if file.is_file() and file.read_bytes() != value.replace('\r\n', '\n').replace('\n', '\r\n').encode('latin-1'):
                failures.append(f'{file.name}: not what the settings give now')
    for failure in failures:
        print('FAIL', failure)
    if not failures:
        print(json.dumps({'ok': True, 'maps': len(CONFIG['maps'])}))
    return 1 if failures else 0


if __name__ == '__main__':
    sys.exit(main())
