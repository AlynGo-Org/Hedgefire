"""Resolve human animator ABP dependencies and matching artillery impact assets."""
from pathlib import Path
import json
import posixpath
import re
import runpy
import zlib

KIT = Path(__file__).resolve().parents[1]
GAME = KIT.parent
Sga = runpy.run_path(str(KIT / 'scripts/inspect-ui-assets.py'))['Sga']
archives = ['WW2/Archives/WW2Art.sga', 'WW2/Archives/WW2ArtHigh.sga']
index = {}
for relative in archives:
    source = Sga(GAME / relative)
    for entry in source.entries:
        index.setdefault(entry['path'].lower(), (source, entry))


def read_archive(name):
    source, entry = index[name]
    with source.path.open('rb') as stream:
        stream.seek(source.offset + entry['offset'])
        data = stream.read(entry['compressed'])
    if entry['compressed'] != entry['size']:
        data = zlib.decompress(data)
    assert len(data) == entry['size']
    return data


visited = set()
dependencies = []
missing = []


def resolve_abp(name):
    name = name.lower()
    if name in visited:
        return
    visited.add(name)
    if name not in index:
        missing.append(name)
        return
    text = re.sub(r'--[^\r\n]*', '', read_archive(name).decode('utf-8-sig'))
    body = re.search(r'\bmodel\s*=\s*\{([^}]*)\}', text, re.S)
    assert body, f'No static model list in {name}'
    for literal in re.findall(r'"([^"]*)"', body[1]):
        relative = literal.replace('\\\\', '\\').replace('\\', '/')
        target = posixpath.normpath(posixpath.join(posixpath.dirname(name), relative)).lower()
        candidates = [target] if target.endswith('.abp') else [target + ext for ext in ['.abp', '.rgm', '.rgo', '.rga']]
        resolved = [candidate for candidate in candidates if candidate in index]
        dependencies.append({'abp': name, 'reference': literal, 'resolved': resolved})
        if not resolved:
            missing.append(target)
        for candidate in resolved:
            if candidate.endswith('.abp'):
                resolve_abp(candidate)


animators = ['Races/Allies/Soldiers/Ranger', 'Races/Allies/Soldiers/Officer_Lieutenant']
for animator in animators:
    resolve_abp('art/models/' + animator + '.abp')

required = [
    'art/models/races/allies/soldiers/ranger/ranger.rgo',
    'art/models/races/allies/soldiers/ranger/ranger.rgm',
    'art/models/races/allies/soldiers/officer/officer.rgo',
    'art/models/races/allies/soldiers/officer/officer.rgm',
    'art/actions/weapons/hit_shell_artillery_dirt.action',
    'art/actions/weapons/hit_shell_artillery_flesh.action',
    'art/actions/weapons/hit_shell_artillery_armour.action',
]
missing += [asset for asset in required if asset not in index]
old_animator = 'art/models/races/allies/soldiers/officer.abp'
assert old_animator not in index, 'Review the original missing-model diagnosis'
report = {
    'ok': not missing,
    'archive_header_checksums_verified': archives,
    'animators': animators,
    'resolved_abp_count': len(visited),
    'dependencies': dependencies,
    'required_meshes_and_impacts': required,
    'missing': missing,
    'prior_failure': 'V1 used the Officer mesh folder as an animator. Officer_Lieutenant.abp is the native animation/mesh bundle and does exist.',
    'rejected_v1_animator': old_animator,
    'game_started': False,
    'runtime_validation': 'Pending fresh-game check; dependency resolution does not prove engine rendering.',
}
(KIT / 'reports/elite-mortar-art-verification.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
print(json.dumps({'ok': report['ok'], 'abp_files': len(visited), 'dependency_links': len(dependencies), 'missing': missing, 'game_started': False}, indent=2))
if missing:
    raise SystemExit(1)
