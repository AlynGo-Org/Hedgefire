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
# The art scripts/copy-blitzkrieg-art.py copies into the same tree: its files, not strays of this build.
BLITZKRIEG_ART = KIT / 'reports/blitzkrieg-art.json'
GROUND_MODELS = KIT / 'config/ground-weapon-models.json'
BLITZKRIEG_COPIES = KIT / 'config/blitzkrieg-copies.json'
RACES = 'art/models/races'
OWN = 'Hedgefire: weapons the shops sell that this soldier could not show (docs/held-weapon-models.md)'
OWN_WEAPON = 'Hedgefire: the weapon of his own that this soldier could not show (docs/held-weapon-models.md)'
OWN_PROP = 'Hedgefire: the prop of his own that this soldier could not show (docs/held-weapon-models.md)'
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


def with_models(text: str, models: list[str], blueprint: str, comment: str = OWN) -> str:
    """`text` with `comment` and an entry per model before the model table's closing brace."""
    start, close = model_table(text)
    _, last = scan(text, start)
    newline = '\r\n' if '\r\n' in text else '\n'
    if last is not None and not text[last:close].lstrip().startswith(','):
        text = text[:last] + ',' + text[last:]
        close += 1
    line = text.rfind('\n', 0, close) + 1
    if text[line:close].strip():  # the brace shares its line with an entry
        line = close
    block = f'\t-- {comment}{newline}' + ''.join(f'\t"{reference(blueprint, model)}",{newline}' for model in models)
    return text[:line] + block + text[line:]


def with_models_after(text: str, models: list[str], blueprint: str, after: str, comment: str = OWN) -> str:
    """`text` with `comment` and an entry per model on the lines after the one live entry naming `after` (a
    config model path), as the stock blueprints list a soldier's weapons before his mesh."""
    start, close = model_table(text)
    body = re.sub(r'--[^\n]*', lambda m: ' ' * len(m.group(0)), text[start:close])  # comments blanked
    target = model_path(after)
    hits = [m for m in re.finditer(r'"((?:[^"\\]|\\.)*)"', body)
            if resolve(blueprint, re.sub(r'\\(.)', r'\1', m.group(1))) == target]
    if len(hits) != 1:
        raise ValueError(f'{blueprint}: {len(hits)} entries name {after}')
    first = start + hits[0].start()
    end = text.find('\n', first) + 1 or len(text)
    if not text[start + hits[0].end():end].lstrip().startswith(','):
        raise ValueError(f'{blueprint}: the entry naming {after} is not followed by a comma on its line')
    indent = re.match(r'[ \t]*', text[text.rfind('\n', 0, first) + 1:]).group(0)
    newline = '\r\n' if '\r\n' in text else '\n'
    block = f'{indent}-- {comment}{newline}' + ''.join(f'{indent}"{reference(blueprint, model)}",{newline}' for model in models)
    return text[:end] + block + text[end:]


class Models:
    """Stock blueprints and objects, read once, and the objects this build makes (`generated`: model
    path without extension, lower case, to its .rgo bytes)."""

    def __init__(self, config: dict, bases: dict[str, str] | None = None):
        self.blueprints = Archive(config['archives']['blueprints'])
        self.objects = Archive(config['archives']['models'])
        self.generated: dict[str, bytes] = {}
        self.bases, self.data = bases or {}, DATA

    @lru_cache(maxsize=None)
    def text(self, blueprint: str) -> str | None:
        """A blueprint's text: for a Blitzkrieg blueprint this build extends itself
        (config/blitzkrieg-copies.json art.held_blueprints), Blitzkrieg's own (`bases`), also where a stock
        one has its path (the paratrooper engineer, whose stock blueprint shows no model in skirmish), never the
        mod's file, which is this build's output; else the stock archive's; else the mod's copy of a blueprint
        such a one includes (copied by scripts/copy-blitzkrieg-art.py)."""
        if blueprint in self.bases:
            return self.bases[blueprint]
        data = self.blueprints.read(blueprint)
        if data is not None:
            return data.decode('latin-1')
        copied = self.data / blueprint
        return copied.read_bytes().decode('latin-1') if copied.is_file() else None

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

    def exists(self, model: str) -> bool:
        """Whether the stock archive holds the model (a path without extension): its object or its mesh."""
        return any(self.objects.read(model + extension) is not None for extension in ('.rgo', '.rgm'))

    def shows(self, model: str) -> frozenset[str]:
        """The variables that show some of the model's meshes (none when it has no .rgo, a mesh only)."""
        if model in self.generated:
            return frozenset(relic_chunky.shown_by(relic_chunky.read(self.generated[model])))
        return self._stock_shows(model)

    @lru_cache(maxsize=None)
    def _stock_shows(self, model: str) -> frozenset[str]:
        data = self.objects.read(model + '.rgo')
        if data is None and (DATA / (model + '.rgo')).is_file():
            # A model the mod carries itself: Blitzkrieg's, copied by scripts/copy-blitzkrieg-art.py.
            data = (DATA / (model + '.rgo')).read_bytes()
        return frozenset() if data is None else frozenset(relic_chunky.shown_by(relic_chunky.read(data)))


# --- Held heavy machine guns ---------------------------------------------------------------------------

GUN_BONE, HELD_GUN_BONE = 'hmg_gun_bone', 'carried_hmg_gun_bone'


def model_path(model: str) -> str:
    """A config model (a path under art/models/races, \\-separated; ..\\ for one outside it, as Blitzkrieg's
    under art/models/weapons) as a lower-case path."""
    return posixpath.normpath(f"{RACES}/{model.replace(chr(92), '/')}").lower()


def mesh_tag(gun: dict, start: str = 'hf') -> str:
    """Eight characters that replace the start of each mesh and selector name of a gun's held model,
    keeping every name's length (the .rgm keeps its mesh names inside the merged mesh data); the set-up
    copy of the gun takes another start (config set_up.tag)."""
    return (start + re.sub('[^a-z0-9]', '', gun['id']))[:7].ljust(7, 'x') + '_'


def tagger(tag: str):
    """A name with its start replaced by `tag`, as much of it as the name is long: the length stays."""
    return lambda name: tag[:len(name)] + name[len(tag):]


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


# --- The gun set up in front of a held gunner -----------------------------------------------------------
#
# A team weapon's gunner kneels at a gun of its own entity: from 2.95 s of his set-up he is attached to the
# gun entity's gunner bones, and the gun entity's tree animates him and the gun together (gunner_metarig_*
# and the gun's own bones, in heavy_machine_guns.rga). A held gun has no entity. So its held model carries
# the team weapon's own gun as a second copy on the gun's own bones, shown once set up, and the gunners'
# tree plays the gun entity's gunner animations on the soldier's own bones (gunner_animation).

def set_up_bones(source: relic_chunky.Chunky, set_up: dict) -> list[relic_chunky.Bone]:
    """The bones of a model's gun, in its order, hierarchy and bind: every bone but its gunner's and those
    set_up.skip_bones names, set_up.rename_bones renamed (the soldier's carried tripod has bones of those
    names). From a team weapon for its held model, as the stock gun entity skins its team weapon's meshes on
    the team weapon's own bind; from the gun entity's model for the gunners' tree, whose skeleton the
    animations move (a bone a held model has and that tree lacks, Blitzkrieg's m1919_hinge_pivot01, follows
    its parent by the held model's own hierarchy, as on Blitzkrieg's gun entities)."""
    rename = {k.lower(): v for k, v in set_up['rename_bones'].items()}
    skip = {b.lower() for b in set_up['skip_bones']}
    out = []
    for bone in relic_chunky.read_bones(source):
        name = bone.name.lower()
        if name.startswith('gunner_') or name in skip:
            continue
        parent = bone.parent.lower() if bone.parent is not None else None
        if parent is not None and (parent.startswith('gunner_') or parent in skip):
            raise ValueError(f'{bone.name}: its parent {bone.parent} is left out')
        out.append(relic_chunky.Bone(rename.get(name, bone.name), None if parent is None else rename.get(parent, bone.parent), bone.frame))
    return out


def model_info(rgm: relic_chunky.Chunky) -> relic_chunky.Chunk:
    """An .rgm's FOLDMODL DATAINFO: 16-bit counts of its textures (at byte 2) and materials (byte 6)."""
    modl = next(c for c in rgm.chunks if c.cid == b'MODL')
    info = next(c for c in modl.children if c.cid == b'INFO')
    textures, materials = struct.unpack_from('<H', info.data, 2)[0], struct.unpack_from('<H', info.data, 6)[0]
    if (textures, materials) != tuple(sum(1 for c in modl.children if c.cid == cid) for cid in (b'TSET', b'MTRL')):
        raise ValueError(f'the model counts {textures} textures and {materials} materials, not what it holds')
    return info


def add_material(rgm: relic_chunky.Chunky, source: relic_chunky.Chunky, name: str) -> list[str]:
    """Copy a material, and the textures it names that `rgm` lacks, from `source`; returns the textures."""
    info = model_info(rgm)
    modl, theirs = next(c for c in rgm.chunks if c.cid == b'MODL'), next(c for c in source.chunks if c.cid == b'MODL')
    material = next(c for c in theirs.children if c.cid == b'MTRL' and c.label == name)
    text = b''.join(c.data for c, _ in relic_chunky.walk(material.children) if c.kind == b'DATA').lower()
    have = {c.label.lower() for c in modl.children if c.cid == b'TSET'}
    textures = [c for c in theirs.children if c.cid == b'TSET' and c.label.lower().encode('latin-1') in text and c.label.lower() not in have]
    if not any(c.label.lower().encode('latin-1') in text for c in theirs.children if c.cid == b'TSET'):
        raise ValueError(f'{name}: names none of its model\'s textures')
    last = lambda cid: max(i for i, c in enumerate(modl.children) if c.cid in cid)
    at = last((b'TSET', b'INFO')) + 1
    modl.children[at:at] = [copy.deepcopy(c) for c in textures]
    at = last((b'MTRL', b'TSET', b'INFO')) + 1
    modl.children.insert(at, copy.deepcopy(material))
    data = bytearray(info.data)
    struct.pack_into('<H', data, 2, struct.unpack_from('<H', data, 2)[0] + len(textures))
    struct.pack_into('<H', data, 6, struct.unpack_from('<H', data, 6)[0] + 1)
    info.data = bytes(data)
    model_info(rgm)
    return [c.label for c in textures]


def holds_name(chunk: relic_chunky.Chunk, names: set[str]) -> set[str]:
    """The `names` (lower case) a mesh chunk bears or holds as length-prefixed strings in its data, without
    regard to case: a merged mesh holds several meshes."""
    found = {chunk.label.lower()} & names
    for c, _ in relic_chunky.walk(chunk.children):
        if c.kind == b'DATA':
            for name in names - found:
                if re.search(re.escape(struct.pack('<I', len(name))) + re.escape(name.encode('latin-1')), c.data, re.IGNORECASE):
                    found.add(name)
    return found


def set_up_copy(gun: dict, rgm: relic_chunky.Chunky, rgo: relic_chunky.Chunky, team_rgm: relic_chunky.Chunky,
                team_rgo: relic_chunky.Chunky, set_up: dict) -> dict:
    """The team weapon's set-up gun in a held model (config set_up_selectors: the team weapon's selectors
    that show its gun planted): its gun bones (set_up_bones), the meshes those selectors show, tagged with
    the set-up tag (a merged mesh with all it holds), their materials and textures if the held model lacks
    them, and those selectors, shown while the gunner holds the gun set up and the carried copy is hidden
    (_carried_hmg_show_mesh off, at 2.95 s of his set-up), on their own state conditions (the reloading
    belt), without the team weapon's (its crew, garrison and Blitzkrieg's own set-up flag; set_up
    drop_conditions). Returns what was added, for the report."""
    tagged = tagger(mesh_tag(gun, set_up['tag']))
    rename = {k.lower(): v for k, v in set_up['rename_bones'].items()}
    if any(len(k) != len(v) for k, v in rename.items()):
        raise ValueError('set_up.rename_bones must keep each name\'s length (merged meshes hold them)')
    team_bones = frozenset(b.name for b in relic_chunky.read_bones(team_rgm))
    team_selectors = {s.name.lower(): s for s in relic_chunky.selectors(team_rgo)}
    missing = [n for n in gun['set_up_selectors'] if n.lower() not in team_selectors]
    if missing:
        raise ValueError(f"{gun['id']}: the team weapon has no selectors {missing}")
    every = {m.lower() for s in team_selectors.values() for m in s.meshes}
    shown = {m.lower() for n in gun['set_up_selectors'] for m in team_selectors[n.lower()].meshes}
    relic_chunky.append_bones(rgm, set_up_bones(team_rgm, set_up))

    group, source = chunk(rgm.chunks, b'MGRP'), chunk(team_rgm.chunks, b'MGRP')
    nodes = {relic_chunky.read_node(c.data).mesh.lower(): relic_chunky.read_node(c.data) for c in source.children if c.cid == b'NODE'}
    have = {c.label.lower() for c in group.children if c.cid == b'MESH'}
    materials = {c.label for c in next(c for c in team_rgm.chunks if c.cid == b'MODL').children if c.cid == b'MTRL'}
    added, held_materials, textures = [], {c.label for c, _ in relic_chunky.walk(rgm.chunks) if c.cid == b'MTRL'}, []
    held_inside = set()  # the meshes the copied meshes hold, merged ones included
    for mesh in (c for c in source.children if c.cid == b'MESH'):
        if not holds_name(mesh, shown):
            continue
        held_inside |= holds_name(mesh, every)
        copied = copy.deepcopy(mesh)
        merged = mesh.label.lower() not in every
        new = re.sub(r'\[[^,\]]*,', f"[{gun['id']}_setup,", mesh.label) if merged else tagged(mesh.label)
        for c, _ in relic_chunky.walk([copied]):
            if c.kind == b'DATA':
                c.data = rename_ci(c.data, every, tagged, team_bones)
                c.data = rename_ci(c.data, set(rename), lambda s: rename[s.lower()])
            if c.kind == b'FOLD' and c.label.lower() == mesh.label.lower():
                c.name = new.encode('latin-1') + b'\x00'
        if new.lower() in have:
            raise ValueError(f"{gun['id']}: the held model has a mesh {new} already")
        node = nodes[mesh.label.lower()]
        group.children.insert(sum(1 for c in group.children if c.cid == b'MESH'), copied)
        group.children.append(next(copy.deepcopy(c) for c in group.children if c.cid == b'NODE'))
        group.children[-1].data = relic_chunky.write_node(relic_chunky.MeshNode(new, rename.get(node.bone.lower(), node.bone), node.frame))
        have.add(new.lower())
        added.append(new)
        for material in sorted(materials - held_materials):
            if holds_name(mesh, {material.lower()}):
                textures += add_material(rgm, team_rgm, material)
                held_materials.add(material)
    msbp, team_msbp = chunk(rgo.chunks, b'MSBP'), chunk(team_rgo.chunks, b'MSBP')
    variable, team_variable = gun['variable'], gun['firing']['visibility'].lower()
    drop = {v.lower() for v in set_up['drop_conditions']}
    names, pairs = [], []
    for index, c in enumerate(team_msbp.children):
        if c.cid != b'MSD ' or c.version != 2:
            continue
        name, meshes, rest = relic_chunky.read_selector(c.data)
        if name.lower() not in {n.lower() for n in gun['set_up_selectors']}:
            continue
        conditions = [relic_chunky.Condition(2, False, variable, 'on'),
                      relic_chunky.Condition(2, True, 'heavymachinegun_state', 'invisible'),
                      relic_chunky.Condition(2, True, 'heavymachinegun_state', 'unarmed'),
                      relic_chunky.Condition(2, False, '_carried_hmg_show_mesh', 'off')]
        for condition in relic_chunky.read_conditions(team_msbp.children[index + 1].data):
            if condition.variable.lower() in drop or condition.variable.lower() == team_variable:
                continue
            if condition.any_of or condition.kind != 2:
                raise ValueError(f"{gun['id']}: {name} keeps {condition}, which this copy cannot say")
            if all(str(condition) != str(k) for k in conditions):
                conditions.append(condition)
        selector, follows = copy.deepcopy(c), copy.deepcopy(team_msbp.children[index + 1])
        selector.data = relic_chunky.write_selector(tagged(name), [tagged(m) for m in meshes], rest)
        follows.data = relic_chunky.write_conditions(conditions)
        pairs.append((selector, follows))
        names.append(tagged(name))
    relic_chunky.add_selectors(msbp, pairs)
    # A merged mesh holds several meshes, and a mesh no selector names is drawn whatever the gunner does
    # (run 20261203T092448Z: the MG42's sandbags under the carried gun's set-up): every one must be named
    # by a copied selector.
    unnamed = sorted(held_inside - shown)
    if unnamed:
        raise ValueError(f"{gun['id']}: the copied meshes hold {unnamed}, which no set_up_selectors show")
    return {'bones': [b.name for b in set_up_bones(team_rgm, set_up)], 'meshes': added, 'selectors': names, 'textures': textures}


def held_model(gun: dict, archives: dict, declarations: relic_chunky.Chunky, set_up: dict) -> dict:
    """The held model of a heavy machine gun (config heavy_machine_guns): its .rgm and .rgo, and what
    they depend on. From the sync model: its meshes (on the soldier's carried_hmg bones), the carried copy,
    shown on the gun's own variable while the gunner carries the gun and until 2.95 s of his set-up; from
    the team-weapon model: its gun set up (set_up_copy), shown from then on, and its firing behaviours,
    actions and the markers they name, on the set-up gun's bones as on the team weapon. Every name the held
    model adds or keeps for its meshes starts with hf_<id>_ or one of the gun's mesh tags."""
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
    # The carried copy shows while the gunner holds the gun and carries it (unarmed), and while he sets
    # it up or tears it down until the stock events hide it (_carried_hmg_show_mesh off at 2.95 s of the
    # set-up, on at the tear-down's start): from then the set-up copy shows. Blitzkrieg's tripods, which
    # their own motion tree shows once set up (tripod_hmg_setup), show while the gun is being set up.
    msbp = chunk(rgo.chunks, b'MSBP')
    for index, c in enumerate(msbp.children):
        if c.cid == b'CNBP' and index and msbp.children[index - 1].cid == b'MSD ':
            stock = relic_chunky.read_conditions(c.data)
            conditions = [relic_chunky.Condition(2, False, variable, 'on'),
                          relic_chunky.Condition(2, True, 'heavymachinegun_state', 'invisible')]
            if any(s.variable == 'tripod_hmg_setup' and s.kind == 2 and not s.negate and s.value == 'true' for s in stock):
                conditions += [relic_chunky.Condition(2, True, 'heavymachinegun_state', 'unarmed'),
                               relic_chunky.Condition(2, False, '_carried_hmg_show_mesh', 'on')]
            else:
                conditions += [relic_chunky.Condition(2, False, 'heavymachinegun_state', 'unarmed', any_of=True),
                               relic_chunky.Condition(2, False, '_carried_hmg_show_mesh', 'on', any_of=True)]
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

    # The mesh: the sync model's meshes renamed, the team weapon's set-up gun, the firing markers on it.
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
    planted = set_up_copy(gun, rgm, rgo, firing_rgm, firing_rgo, set_up)
    # The firing markers on the set-up gun's bones, as on the team weapon: the gun fires only set up, and
    # the engine turns the gunner until his weapon's muzzle faces the target (run 20261203T090222Z: with
    # the markers on the carried gun, which lay across him, he knelt at a right angle to it).
    rename = {k.lower(): v for k, v in set_up['rename_bones'].items()}
    held_bones = {b.name.lower() for b in relic_chunky.read_bones(rgm)}
    mrks = chunk(rgm.chunks, b'MRKS')
    held_markers = relic_chunky.read_markers(mrks.data)
    for name in used_markers:
        marker = markers[name]
        parent = rename.get(marker.parent.lower(), marker.parent)
        if parent.lower() not in held_bones:
            raise ValueError(f"{gun['id']}: marker {name} hangs on {parent}, which the held model lacks")
        held_markers.append(relic_chunky.Marker(prefix + name, parent, marker.transform, marker.tail))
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
        'set_up': planted,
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
CARRIED = "Hedgefire: Blitzkrieg's team guns carried, for their gunners (docs/held-weapon-models.md)"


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
    """The held guns' own layer of the gunners' motion tree (config motion_tree), after the team weapons'
    layers (the stock one and Blitzkrieg's weapon_m1919), as Blitzkrieg adds its own: a copy of the stock layer
    whose conditions name the held guns' variables instead of the team weapons' (held_conditions), without
    the nodes only a team weapon uses (drop); and a copy of each of the stock layer's transitions between the
    nodes it keeps, the team weapon's instant set-up and attach (replace_motions) playing the gunner's set-up
    instead (set_up_motion), plus that set-up from no held gun to set up (entry). A held gun has no entity to
    attach the gunner to, so the set-up node plays the gun entity's gunner animations on him (gunner_node).
    Returns what was added, for the report."""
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
    last = max(i for i, c in enumerate(parent.children) if c.cid == b'NODE')
    parent.children.insert(last + 1, layer)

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
    # The set-up node plays the gun entity's gunner (gunner_node): a branch per weapon state.
    node = node_paths(layer, held_path + '|')[target]
    template = copy.deepcopy(node)
    chunk(node.children, b'MOTN').data = bytes(4)
    for spec in tree['gunner']['set_up_node']:
        node.children.append(gunner_node(template, spec, tree['gunner']['prefix']))
    added += [f'{target}|{p}: {m}' for p, m in node_motions(node)]
    return added


# --- Blitzkrieg's layer for its own team guns (config motion_tree.blitzkrieg_layer) ------------------------

def same_animation(ours: relic_chunky.Chunk, theirs: relic_chunky.Chunk, animation) -> bool:
    """Whether two trees' animations (FOLDANIM) of one name are the same: the same chunk, or references
    (DATAXREF) whose animations have the same bytes (`animation(model, name)`, None where it is not found)."""
    if relic_chunky._write(ours) == relic_chunky._write(theirs):
        return True
    refs = [next((c for c in anim.children if c.cid == b'XREF'), None) for anim in (ours, theirs)]
    if None in refs:
        return False
    first, second = (animation(*relic_chunky.read_xref(ref.data)) for ref in refs)
    return first is not None and first == second


def animation_reader(high: Archive):
    """`animation(model, name)`: the bytes of the animation a reference names (the FOLDANIM of the model's
    .rga), found where the game finds it, the mod's Data before the stock high detail archive; None where
    neither holds it."""
    @lru_cache(maxsize=None)
    def animations(path: str) -> dict[str, bytes]:
        data = (DATA / path).read_bytes() if (DATA / path).is_file() else high.read(path)
        if data is None:
            return {}
        return {c.label.lower(): relic_chunky._write(c) for c, _ in relic_chunky.walk(relic_chunky.read(data).chunks)
                if c.kind == b'FOLD' and c.cid == b'ANIM'}
    return lambda model, name: animations(model.replace('\\', '/').lower() + '.rga').get(name.lower())


def event_parts(event: relic_chunky.Chunk) -> tuple[str, str]:
    """A DATAEVNT's animation (the tree's name for it, lower case) and the action it triggers; a time lies
    between them."""
    name, pos = relic_chunky._string(event.data, 0)
    return name, relic_chunky._string(event.data, pos + 4)[0]


def blitzkrieg_layer(rgo: relic_chunky.Chunky, theirs: relic_chunky.Chunky, spec: dict, stock_layer: str,
                     carried: list[relic_chunky.Chunky], animation) -> dict:
    """Blitzkrieg's layer for its own team guns (spec['layer'], weapon_m1919: the M1919A4's and the M2HB's
    gunners) from its copy of the gunners' tree (`theirs`) into the stock tree `rgo`, as Blitzkrieg has it:
    the layer right after the stock layer; the transitions between its nodes after the stock transitions; the
    animations they play that the stock tree lacks (Blitzkrieg's references to its M1919A4's carried model,
    which the mod carries); the events of those animations and the actions the events name that the stock
    tree lacks; and the declarations of the variables the layer, its transitions, events and actions and the
    selectors of the carried guns' models (`carried`) name that the stock tree lacks. Blitzkrieg's other
    changes to its copy stay out: its stock layer answers its own MG42's variable (mg_42_hmg_visible) instead
    of the stock team's, which would leave the stock MG42 team's gunner without his layer, and gains its
    other guns and guards for the two (a gunner of the layer rests in the stock layer's noweaspon node,
    which plays nothing, as a held gunner does); its editor's preview action (_currentview) and string table.
    Refused: an animation the layer plays under a name the stock tree has that is not the same animation
    (same_animation; Blitzkrieg's instant set-up names its own copy of the stock one), an action an event
    names that the trees define differently, an event Blitzkrieg adds that the port leaves out, a variable
    named that neither tree declares. Returns what was ported, for the report."""
    path = spec['layer']
    mtre, their_mtre = chunk(rgo.chunks, b'MTRE'), chunk(theirs.chunks, b'MTRE')
    ours = node_paths(next(c for c in mtre.children if c.cid == b'NODE'))
    bk = node_paths(next(c for c in their_mtre.children if c.cid == b'NODE'))
    if path in ours or path not in bk or path.rsplit('|', 1)[0] != stock_layer.rsplit('|', 1)[0]:
        raise ValueError(f"{path}: not a layer of Blitzkrieg's tree alone beside {stock_layer}")
    layer = copy.deepcopy(bk[path])
    parent = ours[stock_layer.rsplit('|', 1)[0]]
    parent.children.insert(parent.children.index(ours[stock_layer]) + 1, layer)

    inside = lambda p: p == path or p.startswith(path + '|')
    step = lambda t: relic_chunky.read_transition(chunk(t.children, b'DATA').data)
    playing = lambda c: relic_chunky._string(c.data, 0)[0] if len(c.data) > 4 else ''
    theirs_steps = [t for t in their_mtre.children if t.cid == b'TRNS']
    if any(inside(step(t).source) != inside(step(t).target) for t in theirs_steps):
        raise ValueError(f'{path}: a transition of Blitzkrieg\'s joins the layer to the rest of the tree')
    transitions = [copy.deepcopy(t) for t in theirs_steps if inside(step(t).source)]
    last = max(i for i, c in enumerate(mtre.children) if c.cid == b'TRNS')
    mtre.children[last + 1:last + 1] = transitions

    modl, their_modl = chunk(rgo.chunks, b'MODL'), chunk(theirs.chunks, b'MODL')
    mine = {c.label.lower(): c for c in modl.children if c.cid == b'ANIM'}
    order = [c.label.lower() for c in their_modl.children if c.cid == b'ANIM']
    their_anims = {c.label.lower(): c for c in their_modl.children if c.cid == b'ANIM'}
    played = {playing(c).lower() for c, _ in relic_chunky.walk([layer] + transitions) if c.cid == b'MOTN'} - {''}
    for name in sorted(played & set(mine)):
        if not same_animation(mine[name], their_anims[name], animation):
            raise ValueError(f'{path}: plays {name}, which Blitzkrieg\'s tree names another animation than the stock one '
                             '(or one the mod lacks: run scripts/copy-blitzkrieg-art.py)')
    unnamed = sorted(played - set(mine) - set(their_anims))
    if unnamed:
        raise ValueError(f'{path}: plays {unnamed}, which neither tree names')
    new = [copy.deepcopy(their_anims[name]) for name in order if name in played - set(mine)]
    relic_chunky.add_animations(modl, new)

    evct, their_evct = chunk(rgo.chunks, b'EVCT'), chunk(theirs.chunks, b'EVCT')
    pairs = lambda folder: [(folder.children[i], folder.children[i + 1]) for i in range(0, len(folder.children), 2)]
    have = {(e.data, c.data) for e, c in pairs(evct)}
    ported = {a.label.lower() for a in new}
    events = [(e, c) for e, c in pairs(their_evct) if event_parts(e)[0].lower() in ported]
    left = [event_parts(e) for e, c in pairs(their_evct) if (e.data, c.data) not in have and event_parts(e)[0].lower() not in ported]
    if left:
        raise ValueError(f'{path}: Blitzkrieg\'s tree adds events the port leaves out: {left}')
    evct.children += [copy.deepcopy(x) for pair in events for x in pair]

    actc, their_actc = chunk(rgo.chunks, b'ACTC'), chunk(theirs.chunks, b'ACTC')
    defined = {c.label.lower(): c for c in actc.children}
    their_actions = {c.label.lower(): c for c in their_actc.children}
    named = {event_parts(e)[1].lower() for e, _ in events}
    differ = sorted(n for n in named & set(defined) if defined[n].data != their_actions.get(n, defined[n]).data)
    undefined = sorted(named - set(defined) - set(their_actions))
    if differ or undefined:
        raise ValueError(f'{path}: its events name actions the trees define differently ({differ}) or neither defines ({undefined})')
    actions = [copy.deepcopy(c) for c in their_actc.children if c.label.lower() in named - set(defined)]
    actc.children += actions

    dtbp = chunk(rgo.chunks, b'DTBP')
    names, variables, rest = relic_chunky.read_variables(dtbp.data)
    _, their_variables, _ = relic_chunky.read_variables(chunk(theirs.chunks, b'DTBP').data)
    lists = [c.data for c, _ in relic_chunky.walk([layer] + transitions) if c.cid == b'CNBP'] + [c.data for _, c in events]
    wanted = {x.variable.lower() for data in lists for x in relic_chunky.read_conditions(data)}
    wanted |= {x.variable.lower() for model in carried for s in relic_chunky.selectors(model) for x in s.conditions}
    set_by = b''.join(c.data for c in actc.children if c.label.lower() in named)
    declared = {v.name.lower() for v in variables}
    added = [v for v in their_variables if v.name.lower() not in declared
             and (v.name.lower() in wanted or relic_chunky.pack(v.name) in set_by)]
    undeclared = sorted(wanted - declared - {v.name.lower() for v in added})
    if undeclared:
        raise ValueError(f'{path}: names {undeclared}, which neither tree declares')
    dtbp.data = relic_chunky.write_variables(names, variables + added, rest)
    return {'layer': path, 'nodes': 1 + len(node_paths(layer)),
            'transitions': [f'{step(t).source} -> {step(t).target}: {playing(chunk(t.children, b"MOTN")) or "-"}' for t in transitions],
            'animations': [a.label for a in new], 'events': [' '.join(event_parts(e)) for e, _ in events],
            'actions': [c.label for c in actions], 'variables': [v.name for v in added]}


# --- The gunner's own animations (a gun entity's gunner, on the soldier) -------------------------------

MOTION_PARAMETERS = (0.0, 1.0, 1.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0)  # every stock gunner node's, after the mode


def parse_conditions(lines: list[str]) -> list[relic_chunky.Condition]:
    """A condition list written as config text: each line "variable == value" or "variable != value" must
    hold; a line of several joined by "|" lists the any-of conditions (one such line per list, as one
    condition list holds one any-of group)."""
    out = []
    if sum('|' in line for line in lines) > 1:
        raise ValueError(f'{lines}: one any-of line per list')
    for line in lines:
        parts = [p.strip() for p in line.split('|')]
        for part in parts:
            match = re.fullmatch(r'(\S+)\s*(==|!=)\s*(\S+)', part)
            if match is None:
                raise ValueError(f'{part}: not "variable == value" or "variable != value"')
            out.append(relic_chunky.Condition(2, match.group(2) == '!=', match.group(1), match.group(3), any_of=len(parts) > 1))
    return out


def tree_node(template: relic_chunky.Chunk, name: str, kind: int, conditions: list, motion: str | None = None,
              mode: int = 0, children: list | None = None) -> relic_chunky.Chunk:
    """A motion tree node built on `template`'s chunks: DATAINFO (its kind, as the stock gunner nodes use
    them: 0 plays its motion, 1 takes the child whose conditions hold (the branches built here exclude one
    another), 2 picks among its children, as the stock idle hubs; then 0 and the weight 1.0), DATACNBP,
    DATAMOTN (the animation, the mode as the stock gunner nodes have it: 0 for the idles, 1 for the
    reloads, 2 for the aim and fire poses, which plays once and holds the last frame; then the stock
    parameters) and its child nodes."""
    node = copy.copy(template)
    node.name = name.encode('latin-1') + b'\x00'
    info, cnbp, motn = (copy.deepcopy(chunk(template.children, cid)) for cid in (b'INFO', b'CNBP', b'MOTN'))
    info.data = struct.pack('<IBf', kind, 0, 1.0)
    cnbp.data = relic_chunky.write_conditions(conditions)
    motn.data = relic_chunky.pack(motion) + struct.pack('<I9f', mode, *MOTION_PARAMETERS) if motion else bytes(4)
    node.children = [info, cnbp, motn] + list(children or [])
    return node


def gunner_node(template: relic_chunky.Chunk, spec: dict, prefix: str) -> relic_chunky.Chunk:
    """A node of the held set-up node (config gunner.set_up_node): "play" an animation, "random" one of
    several (child nodes 01, 02, ...), or the first of "children" whose conditions ("when") hold. Each
    animation is a gun entity's gunner animation, by its stock name, played from the gunners' tree's own
    animation file (prefix)."""
    conditions = parse_conditions(spec.get('when', []))
    if 'play' in spec:
        return tree_node(template, spec['node'], 0, conditions, prefix + spec['play'], spec['mode'])
    if 'random' in spec:
        children = [tree_node(template, f'{i:02d}', 0, [], prefix + name, spec['mode']) for i, name in enumerate(spec['random'], 1)]
        return tree_node(template, spec['node'], 2, conditions, children=children)
    return tree_node(template, spec['node'], 1, conditions, children=[gunner_node(template, s, prefix) for s in spec['children']])


def node_motions(node: relic_chunky.Chunk) -> list[tuple[str, str]]:
    """Every node path under `node` with the animation it plays."""
    out = []
    for path, child in node_paths(node).items():
        motn = chunk(child.children, b'MOTN').data
        if len(motn) > 4:
            out.append((path, relic_chunky._string(motn, 0)[0]))
    return out


def gunner_names(tree: dict) -> list[str]:
    """The stock names of the gunner animations the held set-up node plays, in its order."""
    names = []
    def collect(spec):
        for name in [spec['play']] if 'play' in spec else spec.get('random', []):
            if name not in names:
                names.append(name)
        for child in spec.get('children', []):
            collect(child)
    for spec in tree['gunner']['set_up_node']:
        collect(spec)
    return names


def gunner_animation(anim: relic_chunky.Chunk, root: relic_chunky.Bone, set_up: dict) -> relic_chunky.Chunk:
    """A gun entity's gunner animation (a FOLDANIM of the stock heavy_machine_guns.rga) for the soldier's
    own skeleton: each gunner_metarig_ channel names the soldier's bone; the pelvis's keys move from the
    gun entity's root bone's frame into model space (the gunner's pelvis hangs on hmg_root_bone, which turns
    the modeller's z-up into y-up; the soldier's pelvis is a root bone); the gun's own channels keep moving
    the set-up gun's bones (set_up.rename_bones renamed, set_up.skip_bones dropped). Refuses an animation
    that moves the root bone, whose frame the pelvis takes as fixed, or packs the pelvis's keys."""
    out = copy.deepcopy(anim)
    chrc = next(c for c, _ in relic_chunky.walk(out.children) if c.cid == b'CHRC')
    channels, data = relic_chunky.read_channels(chrc.data)
    rename = {k.lower(): v for k, v in set_up['rename_bones'].items()}
    skip = {b.lower() for b in set_up['skip_bones']}
    kept = []
    for channel in channels:
        name = channel.bone.lower()
        if name == root.name.lower():
            raise ValueError(f'{anim.label}: it moves {root.name}')
        if name.startswith('gunner_metarig_'):
            channel.bone = channel.bone[len('gunner_'):]
            if name == 'gunner_metarig_pelvis':
                data = relic_chunky.rebased_keys(data, channel, root.frame)
        elif name.startswith('gunner_'):
            raise ValueError(f'{anim.label}: {channel.bone} is not a bone of the soldier')
        elif name in skip:
            continue
        else:
            channel.bone = rename.get(name, channel.bone)
        kept.append(channel)
    if not any(c.bone.lower() == 'metarig_pelvis' for c in kept):
        raise ValueError(f'{anim.label}: no pelvis channel')
    chrc.data = relic_chunky.write_channels(kept, data)
    return out


def gunner_animations(tree: dict, high: 'Archive', set_up: dict, root: relic_chunky.Bone) -> bytes:
    """The gunners' tree's own animation file (<model>.rga, beside its .rgm and .rgo): the gun entity's
    gunner animations its held set-up node plays (gunner_names), converted (gunner_animation) and named
    with the gunner prefix, in a FOLDMODL that counts them in its DATAINFO as the stock file counts its
    own. A model's nodes play the animations of its own file by name, as the stock gun entity's tree plays
    heavy_machine_guns.rga's (it names no other); a reference (DATAXREF) to the model's own file is not
    loaded ("Unable to load XRef's anim", run 20261203T093353Z)."""
    stock = relic_chunky.read(high.read(tree['animations']))
    model = next(c for c in stock.chunks if c.cid == b'MODL')
    relic_chunky.animation_count(model)
    anims = {c.label.lower(): c for c in model.children if c.cid == b'ANIM'}
    names = gunner_names(tree)
    missing = [n for n in names if n.lower() not in anims]
    if missing:
        raise ValueError(f"{tree['animations']}: no animations {missing}")
    converted = []
    for name in names:
        anim = gunner_animation(anims[name.lower()], root, set_up)
        own = (tree['gunner']['prefix'] + name).encode('latin-1') + b'\x00'
        for c, _ in relic_chunky.walk([anim]):
            if c.kind == b'FOLD' and c.label.lower() == name.lower():
                c.name = own
        converted.append(anim)
    out = copy.copy(model)
    info = copy.deepcopy(next(c for c in model.children if c.cid == b'INFO'))
    info.data = info.data[:20] + struct.pack('<I', 0) + info.data[24:]
    out.name = re.sub(r'[^\\]*$', posixpath.basename(model_path(tree['model'])), model.label).encode('latin-1') + b'\x00'
    out.children = [info]
    relic_chunky.add_animations(out, converted)
    return relic_chunky.write(relic_chunky.Chunky(stock.header, [c for c in stock.chunks if c.cid == b'FBIF'] + [out]))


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


def motion_tree(config: dict, earlier: dict) -> dict:
    """The gunners' motion tree (config heavy_machine_guns.motion_tree): the stock high detail tree with
    Blitzkrieg's layer for its own team guns (blitzkrieg_layer(), config blitzkrieg_layer: without it the
    gunners of the copied M1919A4 and M2HB teams neither carried nor manned their guns, the owner's scene of
    2026-12-07, run 20261208T064858Z) and the held guns' layer (held_layer()), the held guns' variables
    declared as the team weapons' are; its animation file (gunner_animations), each named in the tree; its
    mesh file, the gun entity's gun bones added to its skeleton (set_up_bones: the gunner animations move
    them), and its simbox file; the motion blueprint naming it instead of the stock tree; and the blueprints
    that name the carried models of Blitzkrieg's team guns for their gunners (`carried`: the slot weapon list,
    as Blitzkrieg's commonmeshes.abp lists them, and the M2HB crew's own animator). Without Blitzkrieg's
    archives, the tree's .rgo built before (`earlier`: path to sha256) is kept while it matches. Returns the
    files by path under Data, what was added, and failures: an animation the tree names that the high or the
    low stock animation file, or the mod's copy of the Blitzkrieg model it names, lacks; a transition between
    nodes the tree lacks; a mesh file that differs between the detail levels, since one copy serves both; a
    carried model the mod lacks."""
    tree, set_up = config['motion_tree'], config['set_up']
    high, low = Archive(tree['archive']), Archive(tree['low_archive'])
    stock, base = tree['stock'], model_path(tree['model'])
    port = tree['blitzkrieg_layer']
    held = [gun['variable'] for gun in config['guns']]
    gun_model = relic_chunky.read(Archive(set_up['gun_model']['archive']).read(set_up['gun_model']['model'] + '.rgm'))
    gun_bones = set_up_bones(gun_model, set_up)
    root_bone = next(b for b in gun_bones if b.parent is None and b.name.lower() == set_up['root'].lower())
    failures, carried = [], []
    # The carried models, copied by scripts/copy-blitzkrieg-art.py (config/blitzkrieg-copies.json art.models).
    for path in dict.fromkeys(model_path(m) for c in tree['carried'] for m in c['models']):
        if (DATA / (path + '.rgo')).is_file() and (DATA / (path + '.rgm')).is_file():
            carried.append(relic_chunky.read((DATA / (path + '.rgo')).read_bytes()))
        else:
            failures.append(f'{path}: a blueprint of motion_tree.carried names it and the mod lacks it (run scripts/copy-blitzkrieg-art.py)')
    if all((GAME / path).is_file() for path in port['archives']):
        archives = [Archive(path) for path in port['archives']]
        theirs = next((d for d in (a.read(port['model'] + '.rgo') for a in archives) if d is not None), None)
        if theirs is None:
            raise SystemExit(f"{port['model']}.rgo: in none of {port['archives']}")
        rgo = relic_chunky.read(high.read(stock + '.rgo'))
        ported = blitzkrieg_layer(rgo, relic_chunky.read(theirs), port, tree['layer'], carried, animation_reader(high))
        added = held_layer(rgo, tree, held)
        dtbp = chunk(rgo.chunks, b'DTBP')
        events, variables, rest = relic_chunky.read_variables(dtbp.data)
        declared = {v.name.lower(): v for v in variables}
        model = declared[tree['team_variables'][0].lower()]
        variables += [relic_chunky.Variable(v, list(model.values), model.default) for v in held if v.lower() not in declared]
        dtbp.data = relic_chunky.write_variables(events, variables, rest)
        rgo_data = relic_chunky.write(rgo)
        source_label = f"{tree['archive']}, {port['layer']} from {', '.join(port['archives'])}"
    else:
        target = DATA / (base + '.rgo')
        if not target.is_file() or sha(target.read_bytes()) != earlier.get(base + '.rgo'):
            raise SystemExit(f"{base}.rgo: Blitzkrieg's archives are not installed and no file built before matches the report")
        rgo_data = target.read_bytes()
        rgo = relic_chunky.read(rgo_data)
        ported, added = None, []
        source_label = 'the file built before (Blitzkrieg not installed)'

    root = next(c for c in chunk(rgo.chunks, b'MTRE').children if c.cid == b'NODE')
    nodes = node_paths(root)
    for c, parent in relic_chunky.walk(rgo.chunks):
        if c.cid == b'DATA' and parent is not None and parent.cid == b'TRNS':
            step = relic_chunky.read_transition(c.data)
            failures += [f'{base}: a transition names no node {p}' for p in (step.source, step.target) if p not in nodes]
    source = posixpath.splitext(tree['animations'])[0]
    animations = {level: {c.label.lower() for c, _ in relic_chunky.walk(relic_chunky.read(archive.read(tree['animations'])).chunks)
                          if c.kind == b'FOLD' and c.cid == b'ANIM'} for level, archive in (('high', high), ('low', low))}
    xrefs = [relic_chunky.read_xref(c.data) for c, _ in relic_chunky.walk(rgo.chunks) if c.cid == b'XREF']
    for model, name in xrefs:
        key = model.replace('\\', '/').lower()
        if key == source:
            failures += [f'{base}: animation {name} is not in the {level} detail {tree["animations"]}'
                         for level, names in animations.items() if name.lower() not in names]
            continue
        # A Blitzkrieg model the ported layer plays, which the game finds in the mod's copy alone.
        rga = DATA / (key + '.rga')
        names = {c.label.lower() for c, _ in relic_chunky.walk(relic_chunky.read(rga.read_bytes()).chunks)
                 if c.kind == b'FOLD' and c.cid == b'ANIM'} if rga.is_file() else set()
        if name.lower() not in names:
            failures.append(f'{base}: animation {name} is not in the mod\'s {key}.rga (run scripts/copy-blitzkrieg-art.py)')
    # Every motion a node or transition plays is one the tree names (a reference or a matrix) or one of
    # its own animation file.
    rga = gunner_animations(tree, high, set_up, root_bone)
    own = {c.label.lower() for c, _ in relic_chunky.walk(relic_chunky.read(rga).chunks) if c.kind == b'FOLD' and c.cid == b'ANIM'}
    played = {m.lower() for c, _ in relic_chunky.walk(rgo.chunks) if c.cid == b'MOTN' and len(c.data) > 4
              for m in [relic_chunky._string(c.data, 0)[0]]}
    named = {c.label.lower() for c, _ in relic_chunky.walk(rgo.chunks) if c.kind == b'FOLD' and c.cid == b'ANIM'}
    failures += [f'{base}: a node plays {m}, which neither the tree nor {base}.rga holds' for m in sorted(played - named - own)]
    failures += [f'{base}.rga: {m} is named by the tree too' for m in sorted(own & named)]
    stock_rgm = high.read(stock + '.rgm')
    if burnt(stock_rgm) != burnt(low.read(stock + '.rgm')):
        failures.append(f'{stock}.rgm: differs between the detail levels, so one copy cannot serve both')
    rgm = relic_chunky.read(stock_rgm)
    relic_chunky.append_bones(rgm, gun_bones)
    blueprint = tree['blueprint']
    text = Archive(tree['blueprint_archive']).read(blueprint).decode('latin-1')
    files = {base + '.rgo': rgo_data, base + '.rgm': relic_chunky.write(rgm), base + '.rga': rga,
             base + '.sua': Archive(tree['simbox_archive']).read(stock + '.sua'),
             blueprint: motion_blueprint(text, blueprint, stock, tree['model']).encode('latin-1')}
    for listed in tree['carried']:
        if listed['blueprint'] in files:
            raise ValueError(f"{listed['blueprint']}: listed twice in motion_tree")
        listed_text = Archive(listed['archive']).read(listed['blueprint']).decode('latin-1')
        if listed.get('after'):
            listed_text = with_models_after(listed_text, listed['models'], listed['blueprint'], listed['after'], CARRIED)
        else:
            listed_text = with_models(listed_text, listed['models'], listed['blueprint'], CARRIED)
        files[listed['blueprint']] = listed_text.encode('latin-1')
    return {'model': tree['model'], 'blueprint': blueprint, 'source': source_label, 'blitzkrieg_layer': ported,
            'layer': tree['held_layer'], 'transitions': added, 'variables': held, 'animations': len(xrefs),
            'gunner_animations': gunner_names(tree), 'bones': [b.name for b in gun_bones],
            'carried': {c['blueprint']: c['models'] for c in tree['carried']}, 'files': files, 'failures': failures}


# --- Blitzkrieg's light machine guns' motion (config light_machine_guns) ----------------------------------

LIGHT_MOTION = "Hedgefire: Blitzkrieg's light machine guns' motion, for its guns only (docs/held-weapon-models.md)"
MOTION_EXTENSIONS = ('.rgo', '.rgm', '.rga', '.sua')


def taken_off(conditions: list, off: set[str], owner: str) -> list | None:
    """`conditions` with every variable of `off` (lower case, on/off variables) taken as never on: a condition
    that holds while one is off goes; an any-of condition that needs one on leaves its group. None when the
    list cannot hold then: a condition that must hold needs one on, or every any-of condition went."""
    kept, had_group, group_left = [], False, False
    for condition in conditions:
        had_group = had_group or condition.any_of
        if condition.variable.lower() not in off:
            kept.append(condition)
            group_left = group_left or condition.any_of
            continue
        if condition.kind != 2 or condition.value.lower() not in ('on', 'off'):
            raise ValueError(f'{owner}: {condition} is not an on/off condition')
        if (condition.value.lower() == 'off') != condition.negate:  # holds while it is off
            if condition.any_of:
                raise ValueError(f'{owner}: {condition} is an alternative that always holds')
            continue
        if not condition.any_of:
            return None
    return None if had_group and not group_left else kept


def with_motion(text: str, blueprint: str, model: str) -> str:
    """The motion blueprint `text` with an entry for `model` (a config path under art/models/races) under a
    comment, unless an entry names it already."""
    if model_path(model) in {resolve(blueprint, e) for e in entries(text)}:
        return text
    return with_models(text, [model], blueprint, LIGHT_MOTION)


def light_machine_gun_motion(config: dict, earlier: dict) -> dict:
    """Blitzkrieg's light machine guns' motion object (config light_machine_guns): its .rgm, .rga and .sua as
    Blitzkrieg has them, and its .rgo with every gun of taken_off taken as never on (taken_off): the
    transitions and behaviours that cannot hold then go; a node that cannot hold is refused. Its tree's layer
    (layer.from) gets a name of its own (layer.to, as long), or it would stand in the stock object's. Without
    Blitzkrieg's archives, the files built before (`earlier`: path to sha256) are kept while they match.
    Returns the files by path under Data, the base path, what was removed and where they came from."""
    spec = config['light_machine_guns']
    base = model_path(spec['model'])
    if not all((GAME / path).is_file() for path in spec['archives']):
        files = {}
        for ext in MOTION_EXTENSIONS:
            target = DATA / (base + ext)
            if not target.is_file() or sha(target.read_bytes()) != earlier.get(base + ext):
                raise SystemExit(f"{base + ext}: Blitzkrieg's archives are not installed and no file built before matches the report")
            files[base + ext] = target.read_bytes()
        return {'base': base, 'files': files, 'removed': [], 'source': 'the files built before (Blitzkrieg not installed)'}
    archives = [Archive(path) for path in spec['archives']]

    def read(path: str) -> bytes:
        data = next((d for d in (a.read(path) for a in archives) if d is not None), None)
        if data is None:
            raise SystemExit(f"{path}: in none of {spec['archives']}")
        return data

    rgo = relic_chunky.read(read(base + '.rgo'))
    off, kept = {v.lower() for v in spec['taken_off']}, {v.lower() for v in spec['variables']}
    _, variables, _ = relic_chunky.read_variables(chunk(rgo.chunks, b'DTBP').data)
    guns = {v.name.lower() for v in variables if v.name.lower().endswith('_visible')}
    if guns != off | kept:
        raise ValueError(f'{base}: declares the guns {sorted(guns)}, not the config lists {sorted(off | kept)}')
    parents = {id(c): p for c, p in relic_chunky.walk(rgo.chunks)}
    dead, removed = [], []
    for c, parent in list(relic_chunky.walk(rgo.chunks)):
        if c.cid != b'CNBP':
            continue
        owner = f'{base}: {parent.cid.decode()} {parent.label}'
        conditions = taken_off(relic_chunky.read_conditions(c.data), off, owner)
        if conditions is not None:
            c.data = relic_chunky.write_conditions(conditions)
        elif parent.cid in (b'TRNS', b'BVBP'):
            dead.append(parent)
        else:
            raise ValueError(f'{owner}: can no longer hold')
    for gone in dead:
        container = parents[id(gone)]
        if gone in container.children:
            container.children.remove(gone)
            if gone.cid == b'TRNS':
                step = relic_chunky.read_transition(chunk(gone.children, b'DATA').data)
                removed.append(f'transition {step.source} -> {step.target}')
            else:
                removed.append(f'behaviour {gone.label}')
    layer, own = (spec['layer'][key].encode('ascii') for key in ('from', 'to'))
    written = relic_chunky.write(rgo)
    if len(layer) != len(own) or layer not in written or own in written:
        raise ValueError(f'{base}: the layer {layer!r} cannot become {own!r}')
    files = {base + '.rgo': written.replace(layer, own), **{base + ext: read(base + ext) for ext in MOTION_EXTENSIONS[1:]}}
    return {'base': base, 'files': files, 'removed': removed, 'source': ', '.join(spec['archives'])}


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


def plan(config: dict, facts: dict, models: Models, bases: dict[str, str] | None = None,
         kept: dict[str, bytes] | None = None) -> dict:
    """The models each soldier animator lacks. `bases`: a blueprint's text another part of this build writes
    (the motion tree's carried guns in the machine gunners' blueprints), extended in place of the stock
    text; `kept`: blueprints kept as an earlier run wrote them (Blitzkrieg's crews while Blitzkrieg is not
    installed), not planned again."""
    bases, kept = bases or {}, kept or {}
    pending = set(config.get('pending', {}).get('items', []))
    variables: dict[str, list[str]] = {}
    for item in facts['items']:
        if item['item'] in pending:
            continue
        if not item['visibility']:
            raise ValueError(f"{item['item']}: its weapon names no visibility variable; list it under pending")
        variables.setdefault(item['visibility'].lower(), []).append(item['item'])
    own_weapons = config.get('own_weapons', {}).get('animators', {})
    soldiers, outside, failures = [], [], []
    for animator in facts['animators']:
        key = animator['animator']
        reason = config['not_soldiers'].get(key) or config['not_mounted'].get(key)
        blueprint = f"art/models/{key.replace(chr(92), '/')}.abp"
        if reason:
            outside.append({'animator': key, 'why': reason, 'squads': animator['squads']})
            continue
        if blueprint in kept:
            soldiers.append({'animator': key, 'blueprint': blueprint, 'squads': animator['squads'], 'added': [],
                             'kept': 'as built before (Blitzkrieg not installed)', 'text': None})
            continue
        text = bases.get(blueprint) or models.text(blueprint)
        if text is None:
            failures.append(f'{key}: no {blueprint} in {config["archives"]["blueprints"]}; list it in not_soldiers or not_mounted')
            continue
        # A soldier who also holds a weapon of his own (config own_weapons) gets it in the same override.
        own = own_weapons.get(key)
        wanted = set(variables) | ({v.lower() for v in own['variables']} if own else set())
        added, result, problems = extend(config, models, blueprint, text, wanted)
        failures += problems
        if own:
            added, result = own_props(models, blueprint, text, own, added, result, failures)
        entry = {'animator': key, 'blueprint': blueprint, 'squads': animator['squads'], 'added': added, 'text': result}
        if own:
            entry['for'] = own['for']
        if blueprint in bases:
            entry['base'] = 'given'
            if result is None:  # nothing to add: the given text is the soldier's as it is
                entry['text'] = text
        soldiers.append(entry)
    # Soldiers who hold a weapon of their own that their animator lacks (config own_weapons), and pick
    # nothing up.
    for key, spec in own_weapons.items():
        blueprint = f"art/models/{key.replace(chr(92), '/')}.abp"
        if any(s['blueprint'] == blueprint for s in soldiers):
            continue
        text = models.text(blueprint)
        if text is None:
            failures.append(f'{key}: no {blueprint} in {config["archives"]["blueprints"]} (own_weapons)')
            continue
        added, result, problems = extend(config, models, blueprint, text, {v.lower() for v in spec['variables']},
                                         OWN_WEAPON)
        failures += problems
        added, result = own_props(models, blueprint, text, spec, added, result, failures)
        soldiers.append({'animator': key, 'blueprint': blueprint, 'squads': [], 'for': spec['for'],
                         'added': added, 'text': result})
    return {'variables': variables, 'soldiers': soldiers, 'outside': outside, 'failures': failures,
            'pending': sorted(pending)}


def own_props(models: Models, blueprint: str, text: str, spec: dict, added: list[dict], result: str | None,
              failures: list[str]) -> tuple[list[dict], str | None]:
    """Props of a soldier's own (config own_weapons props), listed after his weapons as Blitzkrieg lists
    them in its soldiers' animators: the sniper's spotter's binoculars, whose state machine the spotter
    rule sets (docs/sniper-spotter.md)."""
    listed = set(models.models(blueprint, result))
    props = [prop for prop in spec.get('props', []) if resolve(f'{RACES}/x', prop.replace('\\', '/')) not in listed]
    for prop in props:
        if not models.exists(resolve(f'{RACES}/x', prop.replace('\\', '/'))):
            failures.append(f'{prop}: no such model in the stock archive (own_weapons props)')
    if props:
        result = with_models(text if result is None else result, props, blueprint, OWN_PROP)
        added = added + [{'model': prop, 'variables': []} for prop in props]
    return added, result


def extend(config: dict, models: Models, blueprint: str, text: str, wanted: set[str],
           comment: str = OWN) -> tuple[list[dict], str | None, list[str]]:
    """The models the animator `blueprint` (its stock `text`) lacks for the variables `wanted`, its
    text with them added (None when it lacks none), and what failed."""
    side = blueprint.split('/')[3]
    added, failures = [], []
    for variable in sorted(wanted - models.covered(blueprint)):
        model = model_for(config, variable, side)
        path = resolve(f'{RACES}/x', model.replace('\\', '/'))
        if variable not in models.shows(path):
            failures.append(f'{model}: shows no meshes on {variable} (config models)')
        if model not in [a['model'] for a in added]:
            added.append({'model': model, 'variables': [variable]})
        else:
            next(a for a in added if a['model'] == model)['variables'].append(variable)
    result = with_models(text, [a['model'] for a in added], blueprint, comment) if added else None
    missing = wanted - models.covered(blueprint, result)
    if missing:
        failures.append(f'{blueprint}: still shows no {sorted(missing)}')
    return added, result, failures


def blitzkrieg_bases(earlier: dict[str, str]) -> tuple[dict[str, str], dict[str, bytes], list[str]]:
    """Blitzkrieg's crew blueprints this build extends in place of scripts/copy-blitzkrieg-art.py, which
    copies what they list but not them (config/blitzkrieg-copies.json art.held_blueprints: the crews of
    Blitzkrieg's teams, who pick weapons up since 2026-12-09): their text read from Blitzkrieg's archives
    (`bases`); without Blitzkrieg installed, each kept as an earlier run wrote it while it matches the
    report (`kept`), else a failure."""
    art = json.loads(BLITZKRIEG_COPIES.read_text(encoding='utf-8'))['art'] if BLITZKRIEG_COPIES.is_file() else {}
    paths = [f"art/models/{entry.replace(chr(92), '/')}.abp".lower() for entry in art.get('held_blueprints', [])]
    bases, kept, failures = {}, {}, []
    if not paths:
        return bases, kept, failures
    if all((GAME / archive).is_file() for archive in art['archives']):
        archives = [Archive(archive) for archive in art['archives']]
        for path in paths:
            data = next((d for d in (a.read(path) for a in archives) if d is not None), None)
            if data is None:
                failures.append(f"{path}: in none of {art['archives']} (art.held_blueprints)")
            else:
                bases[path] = data.decode('latin-1')
    else:
        for path in paths:
            target = DATA / path
            if target.is_file() and sha(target.read_bytes()) == earlier.get(path):
                kept[path] = target.read_bytes()
            else:
                failures.append(f'{path}: Blitzkrieg is not installed and no file built before matches the report')
    return bases, kept, failures


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--write', action='store_true')
    mode.add_argument('--check', action='store_true')
    args = parser.parse_args(argv)
    config = json.loads(CONFIG.read_text(encoding='utf-8'))
    previous = json.loads(REPORT.read_text(encoding='utf-8')) if REPORT.is_file() else {}
    earlier = {item['file']: item['sha256'] for item in previous.get('files', [])}
    bases, kept, base_failures = blitzkrieg_bases(earlier)
    models = Models(config, bases)
    guns = config.get('heavy_machine_guns', {})
    installed = lambda gun: all((GAME / gun[k]['archive']).is_file() for k in ('carried', 'firing'))
    archives = {path: Archive(path) for path in {g[k]['archive'] for g in guns.get('guns', []) if installed(g) for k in ('carried', 'firing')}}
    held = []
    if guns:
        source = guns['declarations']
        declarations = relic_chunky.read(Archive(source['archive']).read(source['model'] + '.rgo'))
        held = [held_model(gun, archives, declarations, guns['set_up']) if installed(gun) else kept_model(gun, previous, earlier) for gun in guns['guns']]
    for model in held:
        models.generated[model_path(model['model'])] = model['rgo']
    motion = motion_tree(guns, earlier) if guns.get('motion_tree') else None
    # A soldier blueprint the motion tree writes too (the carried guns in the US machine gunners'): the
    # soldier's models go into the motion tree's text, and that one file is written.
    motion_bases = {path: data.decode('latin-1') for path, data in motion['files'].items() if path.endswith('.abp')} if motion else {}
    result = plan(config, facts(), models, motion_bases, kept)
    failures = base_failures + list(result['failures']) + dependencies(config, held) + (motion['failures'] if motion else [])
    files = {s['blueprint']: s['text'].encode('latin-1') for s in result['soldiers'] if s['text'] is not None}
    files.update(kept)
    for model in held:
        files[model_path(model['model']) + '.rgm'] = model['rgm']
        files[model_path(model['model']) + '.rgo'] = model['rgo']
    if motion:
        merged = {s['blueprint'] for s in result['soldiers'] if s.get('base') and s['text'] is not None}
        clash = (set(files) & set(motion['files'])) - merged
        if clash:
            failures.append(f'the motion tree and the soldier blueprints both write {sorted(clash)}')
        files.update({path: data for path, data in motion['files'].items() if path not in merged})
    light = light_machine_gun_motion(config, earlier) if config.get('light_machine_guns') else None
    if light:
        if not motion:
            raise SystemExit('light_machine_guns: its entry goes into the gunners\' motion blueprint (heavy_machine_guns.motion_tree)')
        blueprint = guns['motion_tree']['blueprint']
        files[blueprint] = with_motion(files[blueprint].decode('latin-1'), blueprint, config['light_machine_guns']['model']).encode('latin-1')
        clash = set(files) & set(light['files'])
        if clash:
            failures.append(f'the light machine guns\' motion and the other files both write {sorted(clash)}')
        files.update(light['files'])
    copied ={item['file'] for item in json.loads(BLITZKRIEG_ART.read_text(encoding='utf-8'))['files']} if BLITZKRIEG_ART.is_file() else set()
    clash = sorted(set(files) & copied)
    if clash:
        failures.append(f'this build and scripts/copy-blitzkrieg-art.py both write {clash}')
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
    # The models weapons lie on the ground with are scripts/build-ground-weapon-models.py's.
    lying = {f'art/models/gameplay/props/hedgefire_{weapon}{ext}' for weapon in json.loads(GROUND_MODELS.read_text(encoding='utf-8'))['models'] for ext in ('.rgm', '.sua')}
    for stray in sorted((DATA / 'art/models').rglob('*.*')) if (DATA / 'art/models').is_dir() else []:
        relative = stray.relative_to(DATA).as_posix()
        if relative not in files and relative not in copied and relative not in lying:
            failures.append(f'{relative}: not in the plan')
    # What this build owns: a planned file as it is on disk when it matches the plan; else the record of the
    # last run that wrote it, so that a run that failed before writing does not take over files it never
    # wrote (the next run would call them changed outside the build); and an earlier file this plan drops
    # that is still on disk unchanged, so that a later write can remove it.
    owned = {}
    for relative, data in files.items():
        if (DATA / relative).is_file() and (DATA / relative).read_bytes() == data:
            owned[relative] = sha(data)
        elif relative in earlier:
            owned[relative] = earlier[relative]
    for relative, digest in earlier.items():
        if relative not in files and (DATA / relative).is_file() and sha((DATA / relative).read_bytes()) == digest:
            owned[relative] = digest
    report = {
        'ok': not failures, 'design': 'docs/held-weapon-models.md', 'settings': 'config/held-weapon-models.json',
        'variables': {variable: items for variable, items in sorted(result['variables'].items())},
        'pending': result['pending'],
        'held_models': [{key: value for key, value in m.items() if key not in ('rgm', 'rgo')} for m in held],
        'motion_tree': {key: value for key, value in motion.items() if key not in ('files', 'failures')} if motion else None,
        'light_machine_guns': {key: value for key, value in light.items() if key != 'files'} if light else None,
        'soldiers': [{key: value for key, value in s.items() if key != 'text'} for s in result['soldiers']],
        'outside': result['outside'],
        'files': [{'file': relative, 'sha256': digest} for relative, digest in sorted(owned.items())],
        'failures': failures,
    }
    if args.write:
        REPORT.write_text(json.dumps(report, indent=1) + '\n', encoding='utf-8')
    print(json.dumps({'ok': report['ok'], 'soldiers': len(result['soldiers']), 'overrides': len(files),
                      'added': sum(len(s['added']) for s in result['soldiers']), 'failures': failures}, indent=1))
    return 0 if not failures else 1


if __name__ == '__main__':
    sys.exit(main())
