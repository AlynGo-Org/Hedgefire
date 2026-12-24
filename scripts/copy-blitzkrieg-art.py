"""Copy the art Blitzkrieg's weapons need into the mod (docs/blitzkrieg-weapons.md, "Copies").

Settings: config/blitzkrieg-copies.json (`art`). From Blitzkrieg's archives, at build time only:
- each model (under art/models): its .rgm, .rgo (a mesh Blitzkrieg ships alone: its .rgm) and, where
  Blitzkrieg has them, .rga, .sua and .muax (the marker file an entity names); or, where the name is an
  animator blueprint (.abp), the blueprint and every
  model or blueprint its `model` list names from its folder, recursively, that no stock archive holds; a
  blueprint of `art.held_blueprints` itself is not copied: scripts/build-held-weapon-models.py writes it,
  with the models of the weapons its soldier may pick up;
- for every model copied: every texture its mesh names (its texture sets, the textures its materials name,
  and any full path under art in it) that no stock archive holds; every effect its actions name that no
  stock archive holds (art/fx/<name>.*); every sound
  its actions name (sound/<name>.bsc) that no stock archive holds, with the samples that sound plays
  (sound/wav/<sample>.smf) that no stock archive holds; a sound, sample or effect that Blitzkrieg lacks
  too (its own misspelt name, absent there as well) gets its stand-in (below) or is listed under `missing`;
- each texture (under art/ui/ingame), as it is; a unit or vehicle icon with the world symbol and the
  portrait the game derives from it (symbols/<name>_symbol, portraits/<name>_portrait), where Blitzkrieg
  has them; a building's icon with its portrait, which must be found;
- for each munition name (a weapon's fx_munition_name, whose hits the game plays from
  art/actions/weapons/<event>_<munition>_<surface>.action) that no stock archive has actions for: every
  such action of Blitzkrieg's, with the effects and sounds it names and the actions it calls that no stock
  archive holds (the US 81 mm mortar's mortar_heavy hit with neither effect nor sound before, the owner's
  scene of 2026-12-07);
- each action the copies name by its path under art/actions (a weapon's on_fire_actions, a projectile's
  on_detonate_actions: the M5's firing shockwave, the 2-inch mortar shell's), the same way;
- for a sound, sample, effect or mesh texture a copy names that Blitzkrieg lacks too (its own misspelt
  names: the M1919A6's m1919_a6_ringout, the 37 mm canister shot's 2w_stuart_shotgun_blast, the M20's
  occlusion map; the M4A3E8's mudguards, named under a folder Blitzkrieg never shipped),
  the file it evidently meant, from a stock archive or Blitzkrieg's, under the name the copy uses (config
  art.stand_ins), with the samples a sound plays; the rest are listed under `missing`, as is a copied DXT
  texture the engine cannot load (a side that is no multiple of four);
- the actions an action calls (action_call ActionName, a path under art/actions with or without its leading
  backslash), the same way;
- in a copied motion tree, the events config art.event_times names, moved to another time (Blitzkrieg's
  gun entity showed its planted gun at 3.86 s of its 3.87 s set-up, which some set-ups did not reach: the
  stock gun's end-of-animation time, 999, instead).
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
import posixpath
import re
import runpy
import struct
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


# A material's variable in a mesh (.rgm: DATA VAR under FOLD MTRL): its name, its type and its value, each
# value with its 32-bit length; type 9 is a texture, by its path without extension ('' for none).
MATERIAL_VARIABLE = b'\x00VAR'
TEXTURE_VARIABLE = 9
# An action_call in an action (an action file, or a model's action): the key ActionName and the action it calls,
# each with its 32-bit length; the value is a path under art/actions, written with or without its leading
# backslash (\Terrain\physics_big_explosion, Weapons\deflect_shell_88mm_metal: the stock 88 mm deflect calls the
# stock art/actions/weapons/deflect_shell_88mm_metal.action).
ACTION_NAME = b'\x0a\x00\x00\x00ActionName'
# A run of printable bytes in a mesh that a chunk header follows directly (a texture set's name stored without its
# terminating NUL, then FOLDTSET: Blitzkrieg's Sd.Kfz. 11): the header is not part of the name.
CHUNK_HEADER_TAIL = re.compile(r'(?:FOLD|DATA)[A-Z ]{0,4}$')
# The DXT forms of a texture's DATATFMT; the engine does not load a DXT texture whose width or height is no
# multiple of four, the block size (Blitzkrieg's 234/3 normal map, 1024 x 533: "Using default texture" in every
# run's art log; its 640 x 640, 436 x 544 and 512 x 320 maps load).
DXT_FORMATS = {13, 14, 15}


def material_texture(body: bytes) -> str:
    """The texture a material variable names, or '' when it names none."""
    (length,) = struct.unpack_from('<I', body, 0)
    kind, size = struct.unpack_from('<II', body, 4 + length)
    if kind != TEXTURE_VARIABLE:
        return ''
    return body[12 + length:12 + length + size].rstrip(b'\x00').decode('latin-1')


def action_calls(data: bytes) -> set[str]:
    """The actions an action's text calls (ActionName), as written: paths under art/actions."""
    calls = set()
    at = data.find(ACTION_NAME)
    while at >= 0:
        start = at + len(ACTION_NAME)
        (length,) = struct.unpack_from('<I', data, start)
        calls.add(data[start + 4:start + 4 + length].rstrip(b'\x00').decode('latin-1'))
        at = data.find(ACTION_NAME, start)
    return calls


def dxt_size(data: bytes) -> tuple[int, int] | None:
    """A DXT texture's width and height (its DATATFMT), or None for another texture."""
    for chunk, _ in relic_chunky.walk(relic_chunky.read(data).chunks):
        if chunk.cid == b'TFMT':
            width, height, _, _, code = struct.unpack_from('<IIIII', chunk.data)
            return (width, height) if code in DXT_FORMATS else None
    return None


class Sources:
    """The stock archives and their paths, and Blitzkrieg's archives to read from."""

    def __init__(self, config: dict):
        self.stock_archives = [Archive(relative) for relative in STOCK if (GAME / relative).is_file()]
        self.stock = set().union(*(set(archive.entries) for archive in self.stock_archives))
        self.bk = [Archive(relative) for relative in config['art']['archives']]

    def read(self, path: str) -> bytes | None:
        """A file of Blitzkrieg's archives, the first that holds it in their mount order."""
        for archive in self.bk:
            data = archive.read(path)
            if data is not None:
                return data
        return None

    def read_stock(self, path: str) -> bytes | None:
        for archive in self.stock_archives:
            data = archive.read(path)
            if data is not None:
                return data
        return None

    def bk_paths(self, prefix: str) -> list[str]:
        return sorted({p for a in self.bk for p in a.entries if p.startswith(prefix)})


def plan(config: dict, sources: Sources) -> tuple[dict[str, bytes], list[dict]]:
    """Every file to copy, by its path under Data (lower case), from Blitzkrieg's archives (a stand-in from
    a stock archive or Blitzkrieg's); and the names a copy holds that Blitzkrieg itself lacks and no stand-in
    supplies (silent in Blitzkrieg too: the deflect sound its mortar actions name, deflect_mortar_wood, as
    the stock grenade actions name a deflect_grenade_wood that the stock game lacks)."""
    out: dict[str, bytes] = {}
    missing: list[dict] = []
    stand_ins = {path.lower(): source.lower() for path, source in config['art'].get('stand_ins', {}).items()}
    for path in stand_ins:
        if path in sources.stock or sources.read(path) is not None:
            raise SystemExit(f'{path}: a stock archive or Blitzkrieg holds it; it needs no stand-in')

    def take(path: str, required: bool = True):
        path = path.lower().replace('\\', '/')
        if path in out or path in sources.stock:
            return
        data = sources.read(path)
        if data is None:
            # A listed file Blitzkrieg lacks too (the M4A3(76)W Beutepanzer call's button) takes its stand-in.
            if stand_in(path):
                return
            if required:
                raise SystemExit(f'{path}: in neither a stock archive nor Blitzkrieg\'s')
            return
        out[path] = data

    def samples(bsc: str):
        """The samples a sound (sound/<name>.bsc) plays, where no stock archive holds them; one Blitzkrieg
        lacks too takes its stand-in or is listed under `missing`."""
        for sample in strings(out[bsc]):
            if re.match(r'(?i)(weapons|vehicles)\\', sample):
                smf = f"sound/wav/{sample}.smf".lower().replace('\\', '/')
                if smf not in sources.stock and sources.read(smf) is None:
                    if not stand_in(smf):
                        missing.append({'sample': smf, 'named_by': bsc})  # Blitzkrieg's own lack: silent there too
                    continue
                take(smf)

    def stand_in(path: str) -> bool:
        """A file a copy names that Blitzkrieg lacks too, supplied from the file it evidently meant (config
        art.stand_ins): False when none is configured."""
        source = stand_ins.get(path)
        if source is None:
            return False
        if path not in out:
            data = sources.read_stock(source) or sources.read(source)
            if data is None:
                raise SystemExit(f'{path}: its stand-in {source} is in neither a stock archive nor Blitzkrieg\'s')
            out[path] = data
            if path.endswith('.bsc'):
                samples(path)
        return True

    def sound(name: str, owner: str):
        bsc = f"sound/{name.lower().replace(chr(92), '/')}.bsc"
        if bsc in sources.stock:
            return
        if sources.read(bsc) is None:
            if not stand_in(bsc):
                missing.append({'sound': bsc, 'named_by': owner})
            return
        take(bsc)
        samples(bsc)

    def stock_model(base: str) -> bool:
        return any(base + suffix in sources.stock for suffix in ('.rgo', '.rgm', '.abp'))

    def any_model(name: str) -> bool:
        """A model's path (no texture of that path anywhere, a model of it in a stock archive or Blitzkrieg's)."""
        base = name.lower().replace('\\', '/')
        if base + '.rgt' in sources.stock or sources.read(base + '.rgt') is not None:
            return False
        return stock_model(base) or any(sources.read(base + suffix) is not None for suffix in ('.rgo', '.rgm'))

    def model_files(base: str):
        # A model Blitzkrieg ships as a mesh alone (the 100 kg bomb its Stuka bomb's projectile names, beside
        # the Ju 87's own model): its .rgm, as Blitzkrieg has it.
        if sources.read(base + '.rgo') is None and sources.read(base + '.rgm') is not None:
            take(base + '.rgm')
            mesh(base)
            return
        take(base + '.rgo')
        # A motion object an animator blueprint lists has no mesh: its .rgo and .rga only (the M21's
        # mortar gunner, the motion its crewman plays in the half-track).
        take(base + '.rgm', required=False)
        take(base + '.rga', required=False)
        take(base + '.sua', required=False)
        take(base + '.muax', required=False)  # the marker file an entity names (marker_ext file_timestamp)
        rgo = relic_chunky.read(out[base + '.rgo'])
        if base + '.rgm' in out:
            mesh(base)
        actc = next((c for c, _ in relic_chunky.walk(rgo.chunks) if c.cid == b'ACTC'), None)
        text = set().union(*(strings(a.data) for a in actc.children)) if actc and actc.children else set()
        calls = set().union(*(action_calls(a.data) for a in actc.children)) if actc and actc.children else set()
        named(text - calls, base)
        called(calls, base)
        # The textures its actions swap in, named under art/models: the C15TA's ambulance variant (its mesh
        # names the truck's own textures only), the Wehrmacht 251/9's shared maps (races\shared_textures) and
        # the Sturmtiger's winter maps (in its model folder). A name is one where Blitzkrieg holds
        # art/models/<name>.rgt (the early Tiger's names hold parentheses: tiger_e_(early)_dif).
        swapped = {s for s in text if re.match(r'^[^\\\s]+(\\[^\\\s]+)+$', s)
                   and sources.read('art/models/' + s.lower().replace('\\', '/') + '.rgt') is not None}
        textures(swapped, base, 'art/models/')

    def mesh(base: str):
        """The textures a model's mesh names that no stock archive holds: its texture sets (TSET), the
        textures its materials name (what the engine loads), and any full path under art in it (the Pak 40's
        name their textures so, the Pak 36's one under another model's folder). One that Blitzkrieg lacks
        too is drawn with the engine's default texture ("Using default texture for ..." in the art log: the
        M4A3E8's mudguards, under a folder Blitzkrieg never shipped; the M8 HMC's mudguards material, Relic's
        own \\ww2\\datasrc\\engine\\texture_white), so it takes its stand-in or is listed under `missing`."""
        rgm = relic_chunky.read(out[base + '.rgm'])
        # A full path in the mesh's raw text is a texture's unless it is a model's (the motion source a
        # crewman's mesh names: Blitzkrieg's vehicle_gunner_rear names the stock gunner_pintle model), with any
        # chunk header that follows the name directly cut off.
        raw = {CHUNK_HEADER_TAIL.sub('', name) for name in strings(out[base + '.rgm'])}
        names = {name for name in raw if name.lower().replace('\\', '/').startswith('art/') and not any_model(name)}
        for c, parent in relic_chunky.walk(rgm.chunks):
            if c.cid == b'TSET':
                names.add(c.label)
            elif c.cid == MATERIAL_VARIABLE and parent is not None and parent.cid == b'MTRL':
                names.add(material_texture(c.data))
        textures(names, base)

    def textures(names: set[str], base: str, folder: str = ''):
        """Each texture of `names` (under `folder`, else full paths under art) that no stock archive holds;
        one Blitzkrieg lacks too takes its stand-in or is listed under `missing`."""
        for name in sorted(names - {''}):
            texture = folder + name.lower().replace('\\', '/').lstrip('/')
            texture = texture if texture.endswith('.rgt') else texture + '.rgt'
            if texture in sources.stock:
                continue
            if sources.read(texture) is not None:
                take(texture)
            elif not stand_in(texture):  # Blitzkrieg's own lack: drawn without it there too
                missing.append({'texture': texture, 'named_by': base})

    def named(text: set[str], owner: str):
        """The effects (art/fx/<name>.*) and sounds an action's text names, where no stock archive holds
        them."""
        for fx in sorted(s for s in text if re.match(r'(?i)fx_\w+\\', s)):
            prefix = f"art/fx/{fx.lower().replace(chr(92), '/')}."
            if not any(p.startswith(prefix) for p in sources.stock):
                found = sources.bk_paths(prefix)
                if not found:  # Blitzkrieg's own lack: none there either, unless a stand-in is configured
                    if not [stand_in(path) for path in stand_ins if path.startswith(prefix)]:
                        missing.append({'effect': fx, 'named_by': owner})
                    continue
                for path in found:
                    take(path)
        for name in sorted(s for s in text if re.match(r'(?i)(weapons|specialfx)\\', s)):
            sound(name, owner)
        # A vehicle's own sound (the Stuka's siren): copied where Blitzkrieg has one of the name, as other names
        # under vehicles are no sounds.
        for name in sorted(s for s in text if re.match(r'(?i)vehicles\\', s)):
            if sources.read(f"sound/{name.lower().replace(chr(92), '/')}.bsc") is not None:
                sound(name, owner)

    def called(calls: set[str], owner: str):
        """The action files an action calls (ActionName with a path: \\Terrain\\physics_big_explosion is
        art/actions/terrain/physics_big_explosion.action, Weapons\\hit_shell_he_75mm_armour
        art/actions/weapons/...) that no stock archive holds, copied with what they name; one in no archive is
        listed under `missing`. A name without a folder is one of the model's own actions (act_sfx_57mm_fire,
        a variable such as %hit_action), no file. Read as sounds before 2026-12-10, the calls without a leading
        backslash were listed as missing sounds: the 75 mm HE and HEAT hits' and the mortar deflect's, which
        play."""
        for call in sorted(call for call in calls if '\\' in call.strip('\\')):
            path = f"art/actions/{call.lower().replace(chr(92), '/').lstrip('/')}.action"
            if path in sources.stock:
                continue
            if sources.read(path) is None:
                missing.append({'action': path, 'named_by': owner})
                continue
            action(path)

    def action(path: str):
        """An action file of Blitzkrieg's (a Relic chunky DATAACTN), with what it names and the actions it
        calls that no stock archive holds."""
        if path in out or path in sources.stock:
            return
        take(path)
        calls = action_calls(out[path])
        named(strings(out[path]) - calls, path)
        called(calls, path)

    held = {f"art/models/{entry.replace(chr(92), '/')}".lower() for entry in config['art'].get('held_blueprints', [])}
    unknown = held - {f'art/models/{model}'.lower() for model in config['art']['models']}
    if unknown:
        raise SystemExit(f'art.held_blueprints: {sorted(unknown)} are not models of art.models')

    def animator(base: str, abp: bytes):
        """An animator blueprint at `base` (no extension): it and the models and blueprints its `model` list
        names, by paths from its own folder, recursively; a listed model or blueprint a stock archive holds
        (the shared crew motion of the anti-tank guns, the soldiers' complete motion tree) is used from there.
        A blueprint of art.held_blueprints is left to scripts/build-held-weapon-models.py, which writes it with
        the models of the weapons its soldier may pick up; what it lists is copied here."""
        if base not in held:
            take(base + '.abp')
        folder = posixpath.dirname(base)
        for listed in abp_models(abp):
            path = posixpath.normpath(posixpath.join(folder, listed.lower().replace('\\', '/')))
            if path.endswith('.abp'):
                path = path[:-len('.abp')]
                if path + '.abp' not in sources.stock and path + '.abp' not in out:
                    nested = sources.read(path + '.abp')
                    if nested is None:
                        raise SystemExit(f'{base}.abp: {listed} is nowhere')
                    animator(path, nested)
            elif not stock_model(path) and path + '.rgm' not in out:
                model_files(path)

    for model in config['art']['models']:
        base = f'art/models/{model}'.lower()
        # A blueprint of art.held_blueprints may stand on a stock one's path: the build that writes it extends
        # stock blueprints in place as well.
        if stock_model(base) and base not in held:
            raise SystemExit(f'{base}: a stock model has this path; copy it elsewhere')
        abp = sources.read(base + '.abp')
        if abp is None:
            model_files(base)
        else:
            animator(base, abp)
    for texture in config['art']['textures']:
        path = f'art/ui/ingame/{texture}.rgt'.lower()
        if path in sources.stock:
            raise SystemExit(f'{path}: a stock texture has this path; the shop can name it as it is')
        take(path)
        # A unit or vehicle icon also brings the world symbol and the portrait the game derives from it.
        family = re.match(r'(units|vehicles)/(?:.*/)?([^/]+)$', texture.lower().replace('\\', '/'))
        if family:
            for derived in (f'art/ui/ingame/symbols/{family.group(2)}_symbol.rgt', f'art/ui/ingame/portraits/{family.group(2)}_portrait.rgt'):
                take(derived, required=False)
        # A building's icon the portrait in the panel ("BAD UI" for every copied structure until 2026-12-24): one Blitzkrieg lacks needs a stand-in.
        building = re.match(r'(.*/)?buildings/([^/]+)$', texture.lower().replace('\\', '/'))
        if building:
            take(f'art/ui/ingame/{building.group(1) or ""}portraits/{building.group(2)}_portrait.rgt')
    # The surfaces a round lands on are the ones the stock rain hits (art/actions/terrain/weather/
    # hit_rain_<surface>.action), so airburst's actions are not airburst_small's.
    surfaces = sorted({m.group(1) for p in sources.stock if (m := re.match(r'^art/actions/terrain/weather/hit_rain_(.+)\.action$', p))})
    if 'dirt' not in surfaces:
        raise SystemExit('the stock rain actions name no surfaces: the stock archives were not read')
    for munition in config['art'].get('munitions', []):
        pattern = re.compile(rf'^art/actions/weapons/(?:hit|deflect)_{re.escape(munition.lower())}_(?:{"|".join(map(re.escape, surfaces))})\.action$')
        if any(pattern.match(p) for p in sources.stock):
            raise SystemExit(f'{munition}: the stock art has its actions; the weapons use those')
        found = [p for p in sources.bk_paths('art/actions/weapons/') if pattern.match(p)]
        if not found:
            raise SystemExit(f'{munition}: Blitzkrieg has no actions for it either')
        for path in found:
            action(path)
    for name in config['art'].get('actions', []):
        path = f"art/actions/{name.lower().replace(chr(92), '/')}.action"
        if path in sources.stock:
            raise SystemExit(f'{name}: the stock art has this action; the copies use it')
        if sources.read(path) is None:
            raise SystemExit(f'{name}: Blitzkrieg has no such action either')
        action(path)
    unused = sorted(set(stand_ins) - set(out))
    if unused:
        raise SystemExit(f'stand-ins no copy names: {", ".join(unused)}')
    for path, repairs in config['art'].get('event_times', {}).items():
        path = path.lower()
        if path not in out:
            raise SystemExit(f'{path}: config art.event_times names a file no copy brings')
        out[path] = retimed(out[path], repairs, path)
    # A picture Blitzkrieg holds blank, or another thing's, comes from another file of its art or the game's (config art.replaced).
    for path, source in config['art'].get('replaced', {}).items():
        if path not in out:
            raise SystemExit(f'{path}: config art.replaced names a file no copy brings')
        data = sources.read(source) or sources.read_stock(source)
        if data is None:
            raise SystemExit(f'{path}: {source} is in neither a stock archive nor Blitzkrieg\'s')
        out[path] = data
    # A copied DXT texture the engine cannot load (a side that is no multiple of four): drawn with the default
    # texture, as in Blitzkrieg, which ships the same bytes.
    for path, data in sorted(out.items()):
        size = dxt_size(data) if path.endswith('.rgt') else None
        if size and (size[0] % 4 or size[1] % 4):
            missing.append({'texture': path, 'unreadable': f'DXT, {size[0]} x {size[1]} pixels: a side that is no multiple of four'})
    return out, missing


def retimed(data: bytes, repairs: list[dict], path: str) -> bytes:
    """An .rgo with the events of `repairs` ({animation, from, to}: the events its FOLDEVCT fires during that
    animation, by its name in the tree, at `from` seconds) moved to `to` (config art.event_times: Blitzkrieg's
    gun entity shows its planted gun at 3.86 s of its 3.87 s set-up, which some set-ups did not reach; the
    stock gun entity does at the end of its set-up, the event time 999). Refused: a repair that moves no
    event."""
    chunky = relic_chunky.read(data)
    modl = next(c for c in chunky.chunks if c.cid == b'MODL')
    found = [c for c in modl.children if c.cid == b'EVCT']
    if len(found) != 1:
        raise SystemExit(f'{path}: {len(found)} event folders')
    events = found[0].children[0::2]
    if any(event.cid != b'EVNT' for event in events):
        raise SystemExit(f'{path}: its event folder does not pair each event with its conditions')
    for repair in repairs:
        moved = 0
        for event in events:
            name, pos = relic_chunky._string(event.data, 0)
            (time,) = struct.unpack_from('<f', event.data, pos)
            if name.lower() == repair['animation'].lower() and abs(time - repair['from']) < 1e-3:
                event.data = event.data[:pos] + struct.pack('<f', repair['to']) + event.data[pos + 4:]
                moved += 1
        if not moved:
            raise SystemExit(f"{path}: no event of {repair['animation']} at {repair['from']} s (config art.event_times)")
    return relic_chunky.write(chunky)


def abp_models(abp: bytes) -> list[str]:
    """The model paths an animator blueprint (.abp, Lua text) lists in its `model = { ... }` table, written as
    [[path]] or "path", comments (--) left out."""
    text = '\n'.join(line.split('--', 1)[0] for line in abp.decode('latin-1').splitlines())
    block = re.search(r'model\s*=\s*\{(.*?)\}', text, re.S)
    if not block:
        raise SystemExit('an animator blueprint without a model list')
    return [a or b for a, b in re.findall(r'\[\[(.*?)\]\]|"([^"]*)"', block.group(1))]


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
