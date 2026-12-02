"""Held weapon models (docs/held-weapon-models.md): a soldier who can pick a weapon up can show every
weapon the shops sell in his hands.

A soldier is drawn from the models his animator blueprint lists (art/models/races/<race>/soldiers/
<name>.abp in WW2Art.sga, a Lua table): the shared motion tree and slot-weapon list
(Common/CompleteMotionTree.abp, Common/CommonMeshes.abp), his own weapons and his mesh. A held weapon
shows only when one of those models shows meshes on the animator variable its anim_table names
(visibility_name). For every soldier animator of an infantry squad that can pick items up
(scripts/list-held-weapon-facts.js), this build adds the models it lacks for the variables of the
weapons the shops sell, as the Blitzkrieg team extended theirs (their commonmeshes.abp and soldier
.abp files). Each override is the stock file with the added models before the table's closing brace.
It also builds the held heavy machine guns' models, and a copy of the gunners' motion tree with a layer
of its own for them, which the motion blueprint (Common/CompleteMotionTree.abp) names instead of the
stock tree, as Blitzkrieg's does. Settings: config/held-weapon-models.json.

    python scripts/build-held-weapon-models.py --write     write the overrides and reports/held-weapon-models.json
    python scripts/build-held-weapon-models.py --check     verify the mod source matches the plan
"""
from __future__ import annotations

import argparse
import copy
from functools import lru_cache
import hashlib
import json
import posixpath
from pathlib import Path
import re
import runpy
import struct
import subprocess
import sys
import zlib

import relic_chunky

KIT = Path(__file__).resolve().parents[1]
GAME = KIT.parent
CONFIG = KIT / 'config/held-weapon-models.json'
DATA = KIT / 'workspace/Hedgefire/Data'
REPORT = KIT / 'reports/held-weapon-models.json'
RACES = 'art/models/races'
OWN = 'Hedgefire: weapons the shops sell that this soldier could not show (docs/held-weapon-models.md)'
Sga = runpy.run_path(str(KIT / 'scripts/inspect-ui-assets.py'))['Sga']


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


class Archive:
    """The files of one SGA archive, by lower-case path with forward slashes."""

    def __init__(self, relative: str):
        self.sga = Sga(GAME / relative)
        self.entries = {entry['path'].replace('\\', '/').lower(): entry for entry in self.sga.entries}

    def read(self, path: str) -> bytes | None:
        entry = self.entries.get(path.lower())
        if entry is None:
            return None
        with self.sga.path.open('rb') as stream:
            stream.seek(self.sga.offset + entry['offset'])
            data = stream.read(entry['compressed'])
        return zlib.decompress(data) if entry['compressed'] != entry['size'] else data


# --- Animator blueprints (.abp) --------------------------------------------------------------------------

def scan(text: str, start: int) -> tuple[int, int | None]:
    """From `start` (just after a table's "{"), the index of its closing "}" and the end of its last
    string, skipping strings ("..." with escapes) and comments (-- to the line's end)."""
    pos, last = start, None
    while pos < len(text):
        char = text[pos]
        if text.startswith('--', pos):
            end = text.find('\n', pos)
            pos = len(text) if end < 0 else end
            continue
        if char == '"':
            pos += 1
            while text[pos] != '"':
                pos += 2 if text[pos] == '\\' else 1
            last = pos + 1
        elif char == '}':
            return pos, last
        pos += 1
    raise ValueError('a table without its closing brace')


def model_table(text: str) -> tuple[int, int]:
    match = re.search(r'\bmodel\s*=\s*\{', text)
    if match is None:
        raise ValueError('no model table')
    close, _ = scan(text, match.end())
    return match.end(), close


def entries(text: str) -> list[str]:
    """The model table's strings, unescaped, comments skipped."""
    start, close = model_table(text)
    body = re.sub(r'--[^\n]*', '', text[start:close])
    return [re.sub(r'\\(.)', r'\1', value) for value in re.findall(r'"((?:[^"\\]|\\.)*)"', body)]


def resolve(blueprint: str, entry: str) -> str:
    """An entry of `blueprint` (a lower-case path) as a lower-case path: an .abp or a model without
    extension. Entries are relative to the blueprint's folder; the stock files use \\ and sometimes //."""
    relative = re.sub(r'[\\/]+', '/', entry)
    return posixpath.normpath(posixpath.join(posixpath.dirname(blueprint), relative)).lower()


def reference(blueprint: str, model: str) -> str:
    """The entry that names `model` (a path under art/models/races as the config spells it) from
    `blueprint`, as written in the file: \\ doubled inside the Lua string."""
    depth = len(posixpath.dirname(blueprint).split('/')) - len(RACES.split('/'))
    return '\\\\'.join(['..'] * depth + model.split('\\'))


def with_models(text: str, models: list[str], blueprint: str) -> str:
    """`text` with an entry per model before the model table's closing brace."""
    start, close = model_table(text)
    _, last = scan(text, start)
    newline = '\r\n' if '\r\n' in text else '\n'
    if last is not None and not text[last:close].lstrip().startswith(','):
        text = text[:last] + ',' + text[last:]
        close += 1
    line = text.rfind('\n', 0, close) + 1
    if text[line:close].strip():  # the brace shares its line with an entry
        line = close
    block = f'\t-- {OWN}{newline}' + ''.join(f'\t"{reference(blueprint, model)}",{newline}' for model in models)
    return text[:line] + block + text[line:]


class Models:
    """Stock blueprints and objects, read once, and the objects this build makes (`generated`: model
    path without extension, lower case, to its .rgo bytes)."""

    def __init__(self, config: dict):
        self.blueprints = Archive(config['archives']['blueprints'])
        self.objects = Archive(config['archives']['models'])
        self.generated: dict[str, bytes] = {}

    @lru_cache(maxsize=None)
    def text(self, blueprint: str) -> str | None:
        data = self.blueprints.read(blueprint)
        return None if data is None else data.decode('latin-1')

    def models(self, blueprint: str, text: str | None = None, seen: frozenset = frozenset()) -> list[str]:
        """Every model `blueprint` lists (its stock text, or `text`), through the blueprints it
        includes."""
        out = []
        for entry in entries(self.text(blueprint) if text is None else text):
            path = resolve(blueprint, entry)
            if path.endswith('.abp'):
                if path in seen or self.text(path) is None:
                    raise ValueError(f'{blueprint}: {entry} is a loop or not in the archive')
                out += self.models(path, None, seen | {blueprint})
            else:
                out.append(path)
        return out

    def covered(self, blueprint: str, text: str | None = None) -> set[str]:
        return set().union(*(self.shows(model) for model in self.models(blueprint, text)))

    def shows(self, model: str) -> frozenset[str]:
        """The variables that show some of the model's meshes (none when it has no .rgo, a mesh only)."""
        if model in self.generated:
            return frozenset(relic_chunky.shown_by(relic_chunky.read(self.generated[model])))
        return self._stock_shows(model)

    @lru_cache(maxsize=None)
    def _stock_shows(self, model: str) -> frozenset[str]:
        data = self.objects.read(model + '.rgo')
        return frozenset() if data is None else frozenset(relic_chunky.shown_by(relic_chunky.read(data)))


# --- Held heavy machine guns ---------------------------------------------------------------------------

GUN_BONE, HELD_GUN_BONE = 'hmg_gun_bone', 'carried_hmg_gun_bone'
IDENTITY = (1.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 1.0)


def model_path(model: str) -> str:
    """A config model (a path under art/models/races, \\-separated) as a lower-case path."""
    return f"{RACES}/{model.replace(chr(92), '/')}".lower()


def mesh_tag(gun: dict) -> str:
    """Eight characters that replace the start of each mesh and selector name of a gun's held model,
    keeping every name's length (the .rgm keeps its mesh names inside the merged mesh data)."""
    return ('hf' + re.sub('[^a-z0-9]', '', gun['id']))[:7].ljust(7, 'x') + '_'


def chunk(chunks: list, cid: bytes):
    return next(c for c, _ in relic_chunky.walk(chunks) if c.cid == cid)


def rename_ci(body: bytes, names: set[str], rename, keep: frozenset = frozenset()) -> bytes:
    """`body` with each length-prefixed string that equals one of `names` without regard to case
    replaced by rename(string), which keeps the length; strings spelled exactly as one in `keep` stay
    (a bone may share a mesh's name in another case: the MG42 sync's mesh Carried_AX_MG42 hangs on
    the bone carried_ax_mg42, which the skin data names too)."""
    def swap(match):
        text = match.group(0)[4:].decode('latin-1')
        return match.group(0) if text in keep else match.group(0)[:4] + rename(text).encode('latin-1')
    for name in names:
        if len(name) >= 65:  # a length byte in A-Z or a-z would match another length
            raise ValueError(f'{name}: too long to rename here')
        pattern = re.compile(re.escape(struct.pack('<I', len(name))) + re.escape(name.encode('latin-1')), re.IGNORECASE)
        body = pattern.sub(swap, body)
    return body


def to_gun_bone(markers: dict, name: str) -> tuple:
    """A firing model's marker as a transform relative to its gun bone: the marker's rotation, and its
    position plus that of each node between it and the gun bone, which must not rotate."""
    marker = markers[name]
    position = list(marker.transform[9:])
    parent = marker.parent
    while parent != GUN_BONE:
        node = markers.get(parent)
        if node is None or any(abs(a - b) > 1e-4 for a, b in zip(node.transform[:9], IDENTITY)):
            raise ValueError(f'{name}: its parent {parent} is not the gun bone and not an unrotated node under it')
        position = [p + q for p, q in zip(position, node.transform[9:])]
        parent = node.parent
    return tuple(marker.transform[:9]) + tuple(position)


def mount_tripod(gun: dict, rgm: relic_chunky.Chunky, firing_rgm: relic_chunky.Chunky, tagged) -> list[str]:
    """The team weapon's tripod under a held gun (config tripod): Blitzkrieg's carried M1919A4 and M2HB
    carry no tripod, and their set-up tripod lies at the model's origin, where their own set-up animation
    puts it down, not under the gun where the gunners' stock set-up leaves it. Instead the team weapon's
    tripod meshes are moved from its gun bone (hmg_gun_bone) onto the held gun's (carried_hmg_gun_bone), so
    they stand under the gun as on the team weapon, and the set-up tripod goes. Returns the new meshes'
    names, which the tripod's selector shows."""
    tripod = gun.get('tripod')
    if not tripod:
        return []
    held_frame = relic_chunky.bone_frames(rgm)[HELD_GUN_BONE]
    move = relic_chunky.bone_frames(firing_rgm)[GUN_BONE].inverse().then(held_frame)
    group, source = chunk(rgm.chunks, b'MGRP'), chunk(firing_rgm.chunks, b'MGRP')
    old = tagged(tripod['replaces']).lower()
    meshes = [c for c in group.children if c.cid == b'MESH' and c.label.lower() != old]
    nodes = [c for c in group.children if c.cid == b'NODE' and relic_chunky.read_node(c.data).mesh.lower() != old]
    if len(meshes) + len(nodes) != len(group.children) - 2:
        raise ValueError(f"{gun['id']}: {tripod['replaces']} is not one mesh and its node beside the other meshes and nodes")
    materials = {c.label for c, _ in relic_chunky.walk(rgm.chunks) if c.cid == b'MTRL'}
    names = []
    for name in tripod['meshes']:
        mesh = next((c for c in source.children if c.cid == b'MESH' and c.label.lower() == name.lower()), None)
        if mesh is None:
            raise ValueError(f"{gun['id']}: the team weapon has no mesh {name}")
        mesh = copy.deepcopy(mesh)
        new = tagged(name)
        trim = chunk(mesh.children, b'TRIM')
        mesh.name = trim.name = new.encode('latin-1') + b'\x00'
        data, bvol = chunk(trim.children, b'DATA'), chunk(trim.children, b'BVOL')
        data.data, points = relic_chunky.moved_trim(data.data, move)
        bvol.data = relic_chunky.bounding_volume(points, bvol.data[:1])
        if relic_chunky.trim_material(data.data) not in materials:
            raise ValueError(f"{gun['id']}: {name} draws with {relic_chunky.trim_material(data.data)}, which the held model lacks")
        node = copy.deepcopy(nodes[0])
        node.data = relic_chunky.write_node(relic_chunky.MeshNode(new, HELD_GUN_BONE, held_frame))
        meshes.append(mesh)
        nodes.append(node)
        names.append(new)
    group.children = meshes + nodes
    return names


def held_model(gun: dict, archives: dict, declarations: relic_chunky.Chunky) -> dict:
    """The held model of a heavy machine gun (config heavy_machine_guns): its .rgm and .rgo, and what
    they depend on. From the sync model: its meshes (on the soldier's carried_hmg bones) shown on the
    gun's own variable whenever the gunner holds it; from the team-weapon model: its firing behaviours,
    actions and the markers they name, the markers moved onto carried_hmg_gun_bone. Every name the held
    model adds or keeps for its meshes starts with hf_<id>_ or the gun's mesh tag."""
    read = lambda source, ext: archives[source['archive']].read(source['model'] + ext)
    rgm, rgo = relic_chunky.read(read(gun['carried'], '.rgm')), relic_chunky.read(read(gun['carried'], '.rgo'))
    firing_rgm, firing_rgo = relic_chunky.read(read(gun['firing'], '.rgm')), relic_chunky.read(read(gun['firing'], '.rgo'))
    prefix, tag, variable = f"hf_{gun['id']}_", mesh_tag(gun), gun['variable']
    tagged = lambda name: tag + name[len(tag):]
    base = posixpath.basename(gun['carried']['model'])
    if not base.endswith('_sync'):
        raise ValueError(f'{base}: a carried (sync) model is expected')
    held_base = base[:-len('sync')] + 'held'

    # The object: selectors on the gun's variable, the firing behaviours and actions added.
    selectors = [s for s in relic_chunky.selectors(rgo)]
    meshes = {m.lower() for s in selectors for m in s.meshes}
    rename_variables = {gun['carried']['visibility']: variable, gun['firing']['visibility']: variable}
    for c, _ in relic_chunky.walk(rgo.chunks):
        if c.cid == b'MSD ' and c.version == 2:
            name, mesh_list, rest = relic_chunky.read_selector(c.data)
            c.data = relic_chunky.write_selector(tagged(name), [tagged(m) for m in mesh_list], rest)
    # Every selector shows while the gunner holds the gun; Blitzkrieg's tripods, which their own motion
    # tree shows once set up (tripod_hmg_setup), show while the gun is set up (its state anything but
    # unarmed, as the gunners' set-up node asks), whichever animation led there.
    msbp = chunk(rgo.chunks, b'MSBP')
    for index, c in enumerate(msbp.children):
        if c.cid == b'CNBP' and index and msbp.children[index - 1].cid == b'MSD ':
            stock = relic_chunky.read_conditions(c.data)
            conditions = [relic_chunky.Condition(2, False, variable, 'on'),
                          relic_chunky.Condition(2, True, 'heavymachinegun_state', 'invisible')]
            if any(s.variable == 'tripod_hmg_setup' and s.kind == 2 and not s.negate and s.value == 'true' for s in stock):
                conditions.append(relic_chunky.Condition(2, True, 'heavymachinegun_state', 'unarmed'))
            c.data = relic_chunky.write_conditions(conditions)
    for c, _ in relic_chunky.walk(rgo.chunks):  # mesh names in the level-of-detail lists too
        if c.kind == b'DATA' and c.cid in (b'LSD ',):
            c.data = rename_ci(c.data, meshes, tagged)
    # Firing actions: every one but the physics orphans (a dead gunner's dropped gun needs the team
    # weapon's physics rig); behaviours whose actions are all kept.
    actions = [a for a in chunk(firing_rgo.chunks, b'ACTC').children if b'physics_orphan' not in a.data]
    action_names = {a.label for a in actions}
    marker_list = relic_chunky.read_markers(chunk(firing_rgm.chunks, b'MRKS').data)
    markers = {m.name: m for m in marker_list}
    used_markers = sorted({m for a in actions for m in markers if relic_chunky.pack(m) in a.data and m.lower().find('marker') >= 0})
    behaviours = []
    for b in chunk(firing_rgo.chunks, b'BBPC').children:
        bbpd = next(c for c in b.children if c.cid == b'BBPD')
        called = {a.label for a in chunk(firing_rgo.chunks, b'ACTC').children if relic_chunky.pack(a.label) in bbpd.data}
        if called and called <= action_names:
            behaviours.append(b)
    renames = {name: prefix + name for name in action_names | set(used_markers)}
    renames.update(gun['sounds'])
    for a in actions:
        a.name = (prefix + a.label).encode('latin-1') + b'\x00'
        a.data, _ = relic_chunky.rename_strings(a.data, renames)
    for b in behaviours:
        b.name = (prefix + b.label).encode('latin-1') + b'\x00'
        for c in b.children:
            if c.cid == b'CNBP':
                conditions = relic_chunky.read_conditions(c.data)
                for condition in conditions:
                    condition.variable = rename_variables.get(condition.variable, condition.variable)
                c.data = relic_chunky.write_conditions(conditions)
            elif c.cid == b'BBPD':
                c.data, _ = relic_chunky.rename_strings(c.data, renames)
    chunk(rgo.chunks, b'ACTC').children += actions
    chunk(rgo.chunks, b'BBPC').children += behaviours
    # Variables and events: the sync model's, renamed, and those of the firing model it lacks.
    dtbp = chunk(rgo.chunks, b'DTBP')
    events, variables, rest = relic_chunky.read_variables(dtbp.data)
    firing_events, firing_variables, _ = relic_chunky.read_variables(chunk(firing_rgo.chunks, b'DTBP').data)
    for v in variables + firing_variables:
        v.name = rename_variables.get(v.name, v.name)
        if v.name == '_carried_hmg_show_mesh':  # as the stock sync models declare it (Blitzkrieg's: off)
            v.default = 'on'
    known = {v.name for v in variables}
    variables += [v for v in firing_variables if v.name not in known and not known.add(v.name)]
    events += [e for e in firing_events if e not in events]
    # A variable a condition names that neither model declares is the team weapon's own motion tree's
    # (piercing_state: the .50 cal's muzzle flash waits for it to be off); declared as there, it holds.
    named = {cn.variable for c, _ in relic_chunky.walk(rgo.chunks) if c.cid == b'CNBP'
             for cn in relic_chunky.read_conditions(c.data) if cn.kind == 2}
    _, declared, _ = relic_chunky.read_variables(chunk(declarations.chunks, b'DTBP').data)
    for v in declared:
        if v.name in named - known:
            variables.append(v)
            known.add(v.name)
    if named - known:
        raise ValueError(f"{gun['id']}: conditions name undeclared variables {sorted(named - known)}")
    dtbp.data = relic_chunky.write_variables(events, variables, rest)

    # The mesh: the sync model's meshes renamed, the firing markers on the carried gun bone.
    bones = {c.label for c, _ in relic_chunky.walk(rgm.chunks) if c.cid == b'BONE'}
    if HELD_GUN_BONE not in bones:
        raise ValueError(f"{gun['carried']['model']}: no {HELD_GUN_BONE}")
    for c, _ in relic_chunky.walk(rgm.chunks):
        if c.kind == b'DATA' and c.cid not in (b'BONE', b'MRKS'):
            c.data = rename_ci(c.data, meshes, tagged, frozenset(bones))
        # A mesh kept as its own FOLDMESH and FOLDTRIM (Blitzkrieg's) carries its name as the chunk name;
        # a merged one (the stock MG42's) inside its data.
        if c.cid in (b'MESH', b'TRIM') and c.label.lower() in meshes and c.label not in bones:
            c.name = tagged(c.label).encode('latin-1') + b'\x00'
    tripod = mount_tripod(gun, rgm, firing_rgm, tagged)
    if tripod:  # the set-up tripod's selector shows the team weapon's tripod instead
        old = tagged(gun['tripod']['replaces']).lower()
        changed = 0
        for c, _ in relic_chunky.walk(rgo.chunks):
            if c.cid == b'MSD ' and c.version == 2:
                name, mesh_list, rest = relic_chunky.read_selector(c.data)
                if any(m.lower() == old for m in mesh_list):
                    kept = [m for m in mesh_list if m.lower() != old]
                    c.data = relic_chunky.write_selector(name, kept + tripod, rest)
                    changed += 1
        if changed != 1:
            raise ValueError(f"{gun['id']}: {changed} selectors show {gun['tripod']['replaces']}")
    mrks = chunk(rgm.chunks, b'MRKS')
    held_markers = relic_chunky.read_markers(mrks.data)
    for name in used_markers:
        held_markers.append(relic_chunky.Marker(prefix + name, HELD_GUN_BONE, to_gun_bone(markers, name), markers[name].tail))
    mrks.data = relic_chunky.write_markers(held_markers)
    rgm_bytes = relic_chunky.write(rgm).replace(base.encode('latin-1'), held_base.encode('latin-1'))
    rgo_bytes = relic_chunky.write(rgo).replace(base.encode('latin-1'), held_base.encode('latin-1'))

    strings = lambda data: {s.decode('latin-1') for s in re.findall(rb'[\x20-\x7e]{4,}', data)}
    action_text = set().union(*(strings(a.data) for a in actions)) if actions else set()
    return {
        'id': gun['id'], 'model': gun['model'], 'rgm': rgm_bytes, 'rgo': rgo_bytes,
        'actions': sorted(prefix + a for a in action_names), 'behaviours': sorted(b.label for b in behaviours),
        'markers': [prefix + m for m in used_markers], 'tracer': prefix + gun['tracer'],
        'fx': sorted(s for s in action_text if re.match(r'(?i)fx_\w+\\', s)),
        'sounds': sorted(s for s in action_text if re.match(r'(?i)weapons\\', s)),
        'textures': sorted(c.label for c, _ in relic_chunky.walk(rgm.chunks) if c.cid == b'TSET'),
    }


def kept_model(gun: dict, previous: dict, earlier: dict) -> dict:
    """A held model whose source archive is not installed (Blitzkrieg's, on a machine without it): the
    files an earlier build made, which the mod source carries, as long as they still match the hashes
    that build recorded. The mod never needs Blitzkrieg to run; only rebuilding these models does."""
    base = model_path(gun['model'])
    record = next((m for m in previous.get('held_models', []) if m['id'] == gun['id']), None)
    if record is None:
        raise ValueError(f"{gun['id']}: its source archive is not installed and no earlier build is recorded")
    data = {}
    for ext in ('.rgm', '.rgo'):
        path = DATA / (base + ext)
        if not path.is_file() or sha(path.read_bytes()) != earlier.get(base + ext):
            raise ValueError(f"{gun['id']}: {base + ext} differs from the recorded build and its source archive is not installed")
        data[ext] = path.read_bytes()
    return {**record, 'rgm': data['.rgm'], 'rgo': data['.rgo']}


def dependencies(config: dict, held: list[dict]) -> list[str]:
    """Failures for every texture, effect and sound a held model names that neither the archives
    Hedgefire mounts (config mounted) nor the mod holds: the models must not need Blitzkrieg."""
    if not held:
        return []
    paths = set()
    for relative in config['mounted']:
        paths |= set(Archive(relative).entries)
    if DATA.is_dir():
        paths |= {f.relative_to(DATA).as_posix().lower() for f in DATA.rglob('*') if f.is_file()}
    def found(prefix: str) -> bool:
        prefix = prefix.lower().replace('\\', '/')
        return any(p.startswith(prefix) for p in paths)
    failures = []
    for model in held:
        for texture in model['textures']:
            if f"{texture.lower().replace(chr(92), '/')}.rgt" not in paths:
                failures.append(f"{model['id']}: texture {texture} is in no mounted archive")
        for fx in model['fx']:
            if not found(f'art/fx/{fx}.'):
                failures.append(f"{model['id']}: effect {fx} is in no mounted archive")
        for sound in model['sounds']:
            if f"sound/{sound.lower().replace(chr(92), '/')}.bsc" not in paths:
                failures.append(f"{model['id']}: sound {sound} is in no mounted archive")
    return failures


# --- The gunners' motion tree ------------------------------------------------------------------------------

MOTION = 'Hedgefire: the gunners\' motion tree with the held heavy machine guns (docs/held-weapon-models.md)'


def held_conditions(conditions: list, team: set[str], held: list[str], owner: str) -> list:
    """A stock gun layer node's `conditions` for the held layer: the conditions on the team weapons'
    variables (`team`, lower case) go; if one held while no team weapon is shown, each held gun's variable
    must be off; if one held while a team weapon is shown, one of them must be on (any-of conditions)."""
    kept, off, on = [], False, False
    for condition in conditions:
        if condition.variable.lower() not in team:
            kept.append(condition)
            continue
        if condition.kind != 2 or condition.value.lower() not in ('on', 'off'):
            raise ValueError(f'{owner}: {condition} is not an on/off condition')
        if (condition.value.lower() == 'on') == condition.negate:  # holds while the team weapon is off
            if condition.any_of:
                raise ValueError(f'{owner}: {condition} is an any-of condition')
            off = True
        else:
            on = True
    if on and (off or any(c.any_of for c in kept)):
        raise ValueError(f'{owner}: the held guns cannot be the any-of conditions of this list')
    return (kept + [relic_chunky.Condition(2, False, v, 'off') for v in held if off]
            + [relic_chunky.Condition(2, False, v, 'on', any_of=True) for v in held if on])


def node_paths(node, prefix: str = '') -> dict[str, relic_chunky.Chunk]:
    """Every node under `node` by its path as transitions spell it ("weapon|heavymachinegun|...")."""
    out = {}
    for child in (c for c in node.children if c.cid == b'NODE'):
        path = f'{prefix}{child.label}'
        out[path] = child
        out.update(node_paths(child, path + '|'))
    return out


def held_layer(rgo: relic_chunky.Chunky, tree: dict, held: list[str]) -> list[str]:
    """The held guns' own layer of the gunners' motion tree (config motion_tree), beside the stock team
    weapons' layer as Blitzkrieg's weapon_m1919 is: a copy of the stock layer whose conditions name the
    held guns' variables instead of the team weapons' (held_conditions), without the nodes only a team
    weapon uses (drop); and a copy of each of the stock layer's transitions between the nodes it keeps, the
    team weapon's instant set-up and attach (replace_motions) playing the gunner's set-up instead
    (set_up_motion), plus that set-up from no held gun to set up (entry). A held gun has no entity to
    attach the gunner to, so he keeps the last frame of whatever led into the set-up node: the set-up's,
    kneeling at the gun on its tripod, or, if he took the gun up already set up, any other. Returns what
    was added, for the report."""
    root = next(c for c in chunk(rgo.chunks, b'MTRE').children if c.cid == b'NODE')
    paths = node_paths(root)
    stock_path = tree['layer']
    parent = paths[stock_path.rsplit('|', 1)[0]]
    stock = paths[stock_path]
    layer = copy.deepcopy(stock)
    held_path = stock_path.rsplit('|', 1)[0] + '|' + tree['held_layer']
    layer.name = tree['held_layer'].encode('latin-1') + b'\x00'
    for node in node_paths(layer).values():
        node.children = [c for c in node.children if c.cid != b'NODE' or c.label not in tree['drop']]
    team = {v.lower() for v in tree['team_variables']}
    for path, node in {held_path: layer, **node_paths(layer, held_path + '|')}.items():
        cnbp = chunk(node.children, b'CNBP')
        cnbp.data = relic_chunky.write_conditions(held_conditions(relic_chunky.read_conditions(cnbp.data), team, held, path))
    parent.children.insert(parent.children.index(stock) + 1, layer)

    mtre = chunk(rgo.chunks, b'MTRE')
    transitions = [c for c in mtre.children if c.cid == b'TRNS']
    motion = lambda t: chunk(t.children, b'MOTN')
    playing = lambda t: relic_chunky._string(motion(t).data, 0)[0] if len(motion(t).data) > 4 else ''
    set_up = next(motion(t).data for t in transitions if playing(t) == tree['set_up_motion'])
    added, copies = [], []
    for t in transitions:
        step = relic_chunky.read_transition(chunk(t.children, b'DATA').data)
        inside = [p for p in (step.source, step.target) if p.startswith(stock_path + '|')]
        if len(inside) != 2 or set('|'.join(inside).split('|')) & set(tree['drop']):
            continue
        twin = copy.deepcopy(t)
        step.source, step.target = (held_path + p[len(stock_path):] for p in (step.source, step.target))
        chunk(twin.children, b'DATA').data = relic_chunky.write_transition(step)
        if playing(t) in tree['replace_motions']:
            motion(twin).data = set_up
        copies.append(twin)
        added.append(f'{step.source} -> {step.target}: {playing(twin) or "-"}')
    source, target, like = (held_path + '|' + tree['entry'][k] for k in ('from', 'to', 'like'))
    template = next(t for t in copies if (lambda s: (s.source, s.target))(relic_chunky.read_transition(chunk(t.children, b'DATA').data)) == (like, target))
    if playing(template) != tree['set_up_motion']:
        raise ValueError(f'{like} -> {target} plays {playing(template)}, not the set-up')
    entry = copy.deepcopy(template)
    step = relic_chunky.read_transition(chunk(entry.children, b'DATA').data)
    step.source = source
    chunk(entry.children, b'DATA').data = relic_chunky.write_transition(step)
    copies.append(entry)
    added.append(f'{source} -> {target}: {tree["set_up_motion"]}')
    at = mtre.children.index(transitions[-1]) + 1
    mtre.children[at:at] = copies
    # The set-up node holds the set-up's last frame: the set-up's animation played as the instant set-up
    # plays its own (hold_like: once, from 0.999 of the animation), so the gunner kneels at the gun however
    # he came into the node.
    instant = next(motion(t).data for t in transitions if playing(t) == tree['hold_like'])
    hold = relic_chunky.pack(tree['set_up_motion']) + instant[len(relic_chunky._string(instant, 0)[0]) + 4:]
    chunk(node_paths(layer, held_path + '|')[target].children, b'MOTN').data = hold
    added.append(f'{target}: holds the last frame of {tree["set_up_motion"]}')
    return added


def relative_entry(blueprint: str, model: str) -> str:
    """The entry naming `model` (a config path under art/models/races) in `blueprint`, as written in the
    file: relative to the blueprint's folder when the model is under it (the stock motion blueprint's
    "Weapons\\\\RIFLE"), else as reference() gives it."""
    folder = posixpath.dirname(blueprint).split('/')[len(RACES.split('/')):]
    parts = model.split('\\')
    if [p.lower() for p in parts[:len(folder)]] == folder:
        return '\\\\'.join(parts[len(folder):])
    return reference(blueprint, model)


def motion_blueprint(text: str, blueprint: str, stock: str, model: str) -> str:
    """`text` (the stock motion blueprint) with its one entry for `stock` (a lower-case model path)
    naming `model` (a config path) instead, under a comment line."""
    start, close = model_table(text)
    body = re.sub(r'--[^\n]*', lambda m: ' ' * len(m.group(0)), text[start:close])  # comments blanked
    hits = [m for m in re.finditer(r'"((?:[^"\\]|\\.)*)"', body)
            if resolve(blueprint, re.sub(r'\\(.)', r'\1', m.group(1))) == stock]
    if len(hits) != 1:
        raise ValueError(f'{blueprint}: {len(hits)} entries name {stock}')
    first, last = start + hits[0].start(), start + hits[0].end()
    line = text.rfind('\n', 0, first) + 1
    indent = re.match(r'[ \t]*', text[line:]).group(0)
    newline = '\r\n' if '\r\n' in text else '\n'
    return f'{text[:line]}{indent}-- {MOTION}{newline}{text[line:first]}"{relative_entry(blueprint, model)}"{text[last:]}'


def burnt(data: bytes) -> bytes:
    """A Relic Chunky file without its DATAFBIF (who built it and when; the stock high and low detail
    copies of one file may differ only there, by seconds)."""
    chunky = relic_chunky.read(data)
    chunky.chunks = [c for c in chunky.chunks if c.cid != b'FBIF']
    return relic_chunky.write(chunky)


def motion_tree(config: dict) -> dict:
    """The gunners' motion tree with the held guns' layer (config heavy_machine_guns.motion_tree,
    held_layer()): the stock high detail tree, its stock layer unchanged, the held guns' variables declared
    as the team weapons' are; its mesh and simbox files; and the motion blueprint naming it instead of the
    stock tree. Returns the files by path under Data, what was added, and failures: an animation the tree
    names that the high or the low animation file lacks, a transition between nodes the tree lacks, or a
    mesh file that differs between the detail levels, since one copy serves both."""
    tree = config['motion_tree']
    high, low = Archive(tree['archive']), Archive(tree['low_archive'])
    stock, base = tree['stock'], model_path(tree['model'])
    rgo = relic_chunky.read(high.read(stock + '.rgo'))
    held = [gun['variable'] for gun in config['guns']]
    added = held_layer(rgo, tree, held)
    dtbp = chunk(rgo.chunks, b'DTBP')
    events, variables, rest = relic_chunky.read_variables(dtbp.data)
    declared = {v.name.lower(): v for v in variables}
    model = declared[tree['team_variables'][0].lower()]
    variables += [relic_chunky.Variable(v, list(model.values), model.default) for v in held if v.lower() not in declared]
    dtbp.data = relic_chunky.write_variables(events, variables, rest)

    failures = []
    root = next(c for c in chunk(rgo.chunks, b'MTRE').children if c.cid == b'NODE')
    nodes = node_paths(root)
    for c, parent in relic_chunky.walk(rgo.chunks):
        if c.cid == b'DATA' and parent is not None and parent.cid == b'TRNS':
            step = relic_chunky.read_transition(c.data)
            failures += [f'{stock}: a transition names no node {p}' for p in (step.source, step.target) if p not in nodes]
    source = posixpath.splitext(tree['animations'])[0]
    animations = {level: {c.label.lower() for c, _ in relic_chunky.walk(relic_chunky.read(archive.read(tree['animations'])).chunks)
                          if c.kind == b'FOLD' and c.cid == b'ANIM'} for level, archive in (('high', high), ('low', low))}
    xrefs = [relic_chunky.read_xref(c.data) for c, _ in relic_chunky.walk(rgo.chunks) if c.cid == b'XREF']
    for model, name in xrefs:
        if model.replace('\\', '/').lower() != source:
            failures.append(f'{stock}: animation {name} comes from {model}, not {source}')
        failures += [f'{stock}: animation {name} is not in the {level} detail {tree["animations"]}'
                     for level, names in animations.items() if name.lower() not in names]
    rgm = high.read(stock + '.rgm')
    if burnt(rgm) != burnt(low.read(stock + '.rgm')):
        failures.append(f'{stock}.rgm: differs between the detail levels, so one copy cannot serve both')
    blueprint = tree['blueprint']
    text = Archive(tree['blueprint_archive']).read(blueprint).decode('latin-1')
    files = {base + '.rgo': relic_chunky.write(rgo), base + '.rgm': rgm,
             base + '.sua': Archive(tree['simbox_archive']).read(stock + '.sua'),
             blueprint: motion_blueprint(text, blueprint, stock, tree['model']).encode('latin-1')}
    return {'model': tree['model'], 'blueprint': blueprint, 'layer': tree['held_layer'], 'transitions': added,
            'variables': held, 'animations': len(xrefs), 'files': files, 'failures': failures}


# --- The plan --------------------------------------------------------------------------------------------

def facts() -> dict:
    out = subprocess.run(['node', str(KIT / 'scripts/list-held-weapon-facts.js')], capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


def model_for(config: dict, variable: str, side: str) -> str:
    held = {gun['variable']: gun['model'] for gun in config.get('heavy_machine_guns', {}).get('guns', [])}
    choice = config['models'].get(variable) or held.get(variable)
    if isinstance(choice, dict):
        choice = choice.get(side)
    if not choice:
        raise ValueError(f'config models: no model for {variable} on the {side} side')
    return choice


def plan(config: dict, facts: dict, models: Models) -> dict:
    pending = set(config.get('pending', {}).get('items', []))
    variables: dict[str, list[str]] = {}
    for item in facts['items']:
        if item['item'] in pending:
            continue
        if not item['visibility']:
            raise ValueError(f"{item['item']}: its weapon names no visibility variable; list it under pending")
        variables.setdefault(item['visibility'].lower(), []).append(item['item'])
    soldiers, outside, failures = [], [], []
    for animator in facts['animators']:
        key = animator['animator']
        reason = config['not_soldiers'].get(key) or config['not_mounted'].get(key)
        blueprint = f"art/models/{key.replace(chr(92), '/')}.abp"
        if reason:
            outside.append({'animator': key, 'why': reason, 'squads': animator['squads']})
            continue
        text = models.text(blueprint)
        if text is None:
            failures.append(f'{key}: no {blueprint} in {config["archives"]["blueprints"]}; list it in not_soldiers or not_mounted')
            continue
        side = blueprint.split('/')[3]
        covered = models.covered(blueprint)
        added = []
        for variable in sorted(set(variables) - covered):
            model = model_for(config, variable, side)
            path = resolve(f'{RACES}/x', model.replace('\\', '/'))
            if variable not in models.shows(path):
                failures.append(f'{model}: shows no meshes on {variable} (config models)')
            if model not in [a['model'] for a in added]:
                added.append({'model': model, 'variables': [variable]})
            else:
                next(a for a in added if a['model'] == model)['variables'].append(variable)
        result = with_models(text, [a['model'] for a in added], blueprint) if added else None
        missing = set(variables) - models.covered(blueprint, result)
        if missing:
            failures.append(f'{blueprint}: still shows no {sorted(missing)}')
        soldiers.append({'animator': key, 'blueprint': blueprint, 'squads': animator['squads'], 'added': added,
                         'text': result})
    return {'variables': variables, 'soldiers': soldiers, 'outside': outside, 'failures': failures,
            'pending': sorted(pending)}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--write', action='store_true')
    mode.add_argument('--check', action='store_true')
    args = parser.parse_args(argv)
    config = json.loads(CONFIG.read_text(encoding='utf-8'))
    previous = json.loads(REPORT.read_text(encoding='utf-8')) if REPORT.is_file() else {}
    earlier = {item['file']: item['sha256'] for item in previous.get('files', [])}
    models = Models(config)
    guns = config.get('heavy_machine_guns', {})
    installed = lambda gun: all((GAME / gun[k]['archive']).is_file() for k in ('carried', 'firing'))
    archives = {path: Archive(path) for path in {g[k]['archive'] for g in guns.get('guns', []) if installed(g) for k in ('carried', 'firing')}}
    held = []
    if guns:
        source = guns['declarations']
        declarations = relic_chunky.read(Archive(source['archive']).read(source['model'] + '.rgo'))
        held = [held_model(gun, archives, declarations) if installed(gun) else kept_model(gun, previous, earlier) for gun in guns['guns']]
    for model in held:
        models.generated[model_path(model['model'])] = model['rgo']
    motion = motion_tree(guns) if guns.get('motion_tree') else None
    result = plan(config, facts(), models)
    failures = list(result['failures']) + dependencies(config, held) + (motion['failures'] if motion else [])
    files = {s['blueprint']: s['text'].encode('latin-1') for s in result['soldiers'] if s['text'] is not None}
    for model in held:
        files[model_path(model['model']) + '.rgm'] = model['rgm']
        files[model_path(model['model']) + '.rgo'] = model['rgo']
    if motion:
        clash = set(files) & set(motion['files'])
        if clash:
            failures.append(f'the motion tree and the soldier blueprints both write {sorted(clash)}')
        files.update(motion['files'])
    if args.write and not failures:
        for relative, data in files.items():
            target = DATA / relative
            if target.is_file() and target.read_bytes() != data and sha(target.read_bytes()) != earlier.get(relative):
                failures.append(f'{relative}: changed outside this build; review it before writing')
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
        for relative, digest in earlier.items():  # files of an earlier plan that this one drops
            target = DATA / relative
            if relative not in files and target.is_file() and sha(target.read_bytes()) == digest:
                target.unlink()
    for relative, data in files.items():
        target = DATA / relative
        if not target.is_file() or target.read_bytes() != data:
            failures.append(f'{relative}: differs from the plan; run --write')
    for stray in sorted((DATA / 'art/models').rglob('*.*')) if (DATA / 'art/models').is_dir() else []:
        relative = stray.relative_to(DATA).as_posix()
        if relative not in files:
            failures.append(f'{relative}: not in the plan')
    report = {
        'ok': not failures, 'design': 'docs/held-weapon-models.md', 'settings': 'config/held-weapon-models.json',
        'variables': {variable: items for variable, items in sorted(result['variables'].items())},
        'pending': result['pending'],
        'held_models': [{key: value for key, value in m.items() if key not in ('rgm', 'rgo')} for m in held],
        'motion_tree': {key: value for key, value in motion.items() if key not in ('files', 'failures')} if motion else None,
        'soldiers': [{key: value for key, value in s.items() if key != 'text'} for s in result['soldiers']],
        'outside': result['outside'],
        'files': [{'file': relative, 'sha256': sha(data)} for relative, data in sorted(files.items())],
        'failures': failures,
    }
    if args.write:
        REPORT.write_text(json.dumps(report, indent=1) + '\n', encoding='utf-8')
    print(json.dumps({'ok': report['ok'], 'soldiers': len(result['soldiers']), 'overrides': len(files),
                      'added': sum(len(s['added']) for s in result['soldiers']), 'failures': failures}, indent=1))
    return 0 if not failures else 1


if __name__ == '__main__':
    sys.exit(main())
