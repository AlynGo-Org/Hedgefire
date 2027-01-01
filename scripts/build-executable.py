"""Hedgefire's executable, the game's own RelicCOH.exe (the untouched original kept as RelicCOH.exe.original):
the stock RelicCOH.exe 2.602 with a longer
grace for a silent connection, the version 2.604, the lobby's option panel with sixteen rows, eight shown at a time, instead
of three (docs/game-options.md, "The executable"), the lobby's places on a Stonewall map (computers beside people, both
armies of a side; "The lobby's places" there), and the loader of the link layer that carries the
game's datagrams to RustDesk's tunnels (docs/rustdesk-play.md, "Loading it"). The match camera
also accepts WASD (scripts/templates/camera-pan.asm, docs/camera-zoom.md). Sites:
config/executable-patch.json; routines: scripts/templates/lobby-rows.asm, stonewall-rows.asm, lobby-places.asm, net-loader.asm; shared
helpers: scripts/pe_patch.py.

The executable has a dynamic base. The disconnect grace and the version are written in place (relative
jumps and plain numbers). For the lobby the GameSetupForm's allocation grows by eight rows of widget
holders, which live right after the form; every access to the panel's stock rows takes the new
offsets in place (displacements and immediates of the same size), the loops count eight rows, the
id list's references point at an eight-entry list in a new code section (.hfcave, keeping their
relocations), and the routines in that section make and destroy the rows and stand in for two
instructions too short for the new offsets. Where the game's network transport starts, one more
routine calls LoadLibraryA with the path of Hedgefire's link layer, which follows the id list there.

    local\\tools\\engine-venv\\Scripts\\python scripts\\build-executable.py --write   build, write the patch, the program (not tracked) and the report
    local\\tools\\engine-venv\\Scripts\\python scripts\\build-executable.py --check   rebuild and compare with the mod source

What leaves this PC is the patch alone, mod/patches/RelicCOH.json (scripts/game_patch.py).
"""
import json
import struct
import sys
from pathlib import Path

import game_patch
from pe_patch import NOP, Image, assemble, branch, routines, sha256
from places import GAME, KIT, SOURCE

CONFIG = KIT / 'config/executable-patch.json'
REPORT = KIT / 'reports/executable.json'


def fourcc(text: str) -> int:
    """An option id as the game keeps it: the four letters read as a big-endian number."""
    if len(text) != 4 or not text.isascii():
        raise ValueError(f'option id {text!r} is not four letters')
    return int.from_bytes(text.encode('ascii'), 'big')


def stock_file(game: Path, config: dict) -> Path | None:
    """The first of the configured files that is the stock executable."""
    for name in config['stock']['files']:
        path = game / name
        if path.is_file() and sha256(path.read_bytes()) == config['stock']['sha256']:
            return path
    return None


def patch_disconnect(image: Image, spec: dict) -> None:
    """The connection timeout jumps to a compare against the grace in the padding; the lag-grace
    countdown starts at the grace minus what the game adds."""
    seconds = spec['seconds']
    timeout, cave = int(spec['timeout']['va'], 16), int(spec['cave']['va'], 16)
    keep, drop = int(spec['keep'], 16), int(spec['drop'], 16)
    image.put(timeout, bytes.fromhex(spec['timeout']['stock']), branch('jmp', timeout, cave))
    compare = (b'\x3D' + struct.pack('<i', seconds) + b'\x0F\x82' + struct.pack('<i', keep - (cave + 11))
               + b'\xE9' + struct.pack('<i', drop - (cave + 16)))
    image.put(cave, bytes.fromhex(spec['cave']['stock']), compare)
    for site in spec['grace']:
        image.put(int(site['va'], 16), bytes.fromhex(site['stock']), struct.pack('<i', seconds - spec['grace_extra']))


def patch_version(image: Image, spec: dict) -> None:
    """Each byte that carries the 602 of 2.602, as the low byte of the number or the last digit of
    the text, takes the new version's."""
    old, new = spec['stock'], spec['version']
    if old >> 8 != new >> 8 or old // 10 != new // 10:
        raise ValueError(f'{old} and {new} differ in more than the low byte and the last digit')
    values = {'number': (old & 0xFF, new & 0xFF), 'digit': (ord(str(old)[-1]), ord(str(new)[-1]))}
    for site in spec['sites']:
        stock, patched = values[site['kind']]
        va = image.base + image.pe.get_rva_from_offset(int(site['offset'], 16))
        image.put(va, bytes([stock]), bytes([patched]))


def lobby_layout(stock_form: int, spec: dict) -> dict:
    """The panel offsets of the rows after the form (in the stock order) and the form's new size."""
    rows, panel = spec['rows'], int(spec['panel'], 16)
    cursor = stock_form - panel
    layout = {}
    for holder in spec['holders']:
        layout[holder['name']] = cursor
        cursor += rows * int(holder['size'], 16)
    layout['form'] = panel + cursor
    return layout


def lobby_value(kind: str, old: int, spec: dict, layout: dict) -> int:
    """The new value of a lobby site's stock value, checked against what the kind expects."""
    stock_rows, rows = spec['stock_rows'], spec['rows']
    holders = {h['name']: (int(h['stock'], 16), int(h['size'], 16)) for h in spec['holders']}
    if kind == 'holder':
        for name, (start, size) in holders.items():
            if start <= old < start + stock_rows * size:
                return layout[name] + old - start
        raise ValueError(f'{old:#x} is not a row offset')
    if kind == 'texts_to_labels':
        expected = (holders['labels'][0] - holders['texts'][0]) & 0xFFFFFFFF
        if old != expected:
            raise ValueError(f'{old:#x} is not the distance from a text to its label ({expected:#x})')
        return (layout['labels'] - layout['texts']) & 0xFFFFFFFF
    if kind in ('rows', 'shown_rows'):
        if old != stock_rows:
            raise ValueError(f'{old:#x} is not the row count')
        return spec[kind]
    if kind == 'list_bytes':
        if old != 4 * stock_rows:
            raise ValueError(f'{old:#x} is not the id list size')
        return 4 * rows
    raise ValueError(f'unknown lobby value {kind}')


def build(stock: bytes, config: dict) -> tuple[bytes, dict]:
    """The patched executable and its report. Raises ValueError on any unexpected input."""
    if sha256(stock) != config['stock']['sha256']:
        raise ValueError(f"SHA-256 {sha256(stock)} is not the stock RelicCOH.exe {config['stock']['version']}")
    image = Image(stock)
    pe, base = image.pe, image.base
    image.strip_certificate()
    patch_disconnect(image, config['disconnect'])
    patch_version(image, config['game_version'])

    # The lobby: the layout from the form's stock size, the eight-entry id list, the routines.
    lobby = config['lobby']
    form_site = lobby['form_size']
    form_va, form_stock = int(form_site['va'], 16), bytes.fromhex(form_site['stock'])
    stock_form = struct.unpack_from('<I', form_stock, form_site['at'])[0]
    layout = lobby_layout(stock_form, lobby)
    stock_list = int(lobby['list']['stock'], 16)
    found = list(struct.unpack_from(f"<{len(lobby['list']['stock_ids'])}I", pe.get_memory_mapped_image(), stock_list - base))
    if found != [fourcc(text) for text in lobby['list']['stock_ids']]:
        raise ValueError(f"0x{stock_list:08X}: the stock id list is not {lobby['list']['stock_ids']}")
    # The lobby session's own copy of the stock ids (0x883550 reads its first option list from it).
    session_list = int(lobby['session_list']['stock'], 16)
    found = list(struct.unpack_from(f"<{len(lobby['list']['stock_ids'])}I", pe.get_memory_mapped_image(), session_list - base))
    if found != [fourcc(text) for text in lobby['list']['stock_ids']]:
        raise ValueError(f"0x{session_list:08X}: the session's stock id list is not {lobby['list']['stock_ids']}")
    settings = json.loads((KIT / lobby['list']['settings']).read_text(encoding='utf-8'))
    ids = lobby['list']['stock_ids'] + [option['id'] for option in settings['options'] + settings['stonewall']]
    shown = lobby['shown_rows']
    if len(ids) != lobby['rows'] or ids[shown:] != [option['id'] for option in settings['stonewall']]:
        raise ValueError(f"{len(ids)} options for {lobby['rows']} rows, the first {shown} of the ordinary lobby")

    cave_rva = pe.OPTIONAL_HEADER.SizeOfImage
    cave_size, list_offset = int(config['section']['virtual_size'], 16), int(lobby['list']['offset'], 16)
    net, library_offset = config['net'], int(config['net']['offset'], 16)
    cave = base + cave_rva
    # The names the routines pass on, one after the other: their addresses by key and their bytes.
    texts, text_bytes, text_offset = {}, b'', int(config['texts']['offset'], 16)
    for key, name in config['texts']['entries'].items():
        texts[key] = cave + text_offset + len(text_bytes)
        text_bytes += name.encode('ascii') + b'\0'
    # ModManager compares the active module's name as a wide string.
    text_bytes += b'\0' * (len(text_bytes) % 2)
    texts['camera_module'] = cave + text_offset + len(text_bytes)
    text_bytes += config['camera']['module'].encode('utf-16le') + b'\0\0'
    template = '\n'.join((KIT / path).read_text(encoding='ascii') for path in config['templates'])
    imports = {name: int(slot, 16) for name, slot in config['imports'].items()}
    constants = {'rows': lobby['rows'], 'stock_rows': lobby['stock_rows'], 'module_options': lobby['module_options'],
                 **{h['name']: layout[h['name']] for h in lobby['holders']},
                 # The rows past the ordinary lobby's: how many, and where their labels and dropdowns begin.
                 **{f'{side}_name': settings['first_string_id'] + index for side, index in settings['team_names'].items()},
                 'second_rows': lobby['rows'] - shown, 'labels_to_texts': layout['texts'] - layout['labels'],
                 **{f"second_{h['name']}": layout[h['name']] + shown * int(h['size'], 16) for h in lobby['holders']}}
    code, placed = assemble(routines(template), cave, list_offset, {**imports, **texts, 'net_library': cave + library_offset}, constants)
    id_list = struct.pack(f'<{len(ids)}I', *(fourcc(text) for text in ids))
    body = code + b'\xCC' * (list_offset - len(code)) + id_list
    if len(body) > library_offset:
        raise ValueError(f"the id list runs into the library's path at {library_offset:#x}")
    body += b'\xCC' * (library_offset - len(body)) + net['library'].encode('ascii') + b'\0'
    if len(body) > text_offset:
        raise ValueError(f"the library's path runs into the texts at {text_offset:#x}")
    body += b'\xCC' * (text_offset - len(body)) + text_bytes
    if len(body) > cave_size:
        raise ValueError(f'the section ({len(body)} bytes) does not fit {cave_size:#x}')
    image.add_sections([(config['section'], cave_rva, cave_size, body)])
    list_va = cave + list_offset
    addresses = {routine['name']: int(routine['va'], 16) for routine in placed}

    new_form = bytearray(form_stock)
    struct.pack_into('<I', new_form, form_site['at'], layout['form'])
    image.put(form_va, form_stock, bytes(new_form))
    branches = [*lobby['branches'], net['site'], config['camera']]
    for site in branches:
        va, old = int(site['va'], 16), bytes.fromhex(site['stock'])
        jump = branch(site.get('kind', 'jmp'), va, addresses[site['to']])
        if len(jump) > len(old):
            raise ValueError(f'0x{va:08X}: the branch is longer than the replaced bytes')
        image.put(va, old, jump + NOP * (len(old) - len(jump)))
    list_addresses = {'list': (stock_list, list_va), 'session_list': (session_list, list_va),
                      'list_end': (stock_list + 4 * lobby['stock_rows'], list_va + 4 * lobby['rows'])}
    for site in lobby['sites']:
        va, old = int(site['va'], 16), bytes.fromhex(site['stock'])
        width = len(old) - site['at']
        if site['value'] in list_addresses:
            image.put(va, old[:site['at']], old[:site['at']])  # the opcode bytes are the expected ones
            image.put_address(va + site['at'], *list_addresses[site['value']])
            continue
        if width not in (1, 4):
            raise ValueError(f'0x{va:08X}: a value of {width} bytes')
        number = '<I' if width == 4 else '<B'
        value = lobby_value(site['value'], struct.unpack_from(number, old, site['at'])[0], lobby, layout)
        if width == 1 and value > 0x7F:
            raise ValueError(f'0x{va:08X}: {value:#x} does not fit a signed byte')
        new = bytearray(old)
        struct.pack_into(number, new, site['at'], value)
        image.put(va, old, bytes(new))

    output = image.finish()
    report = {
        'stock_sha256': config['stock']['sha256'], 'output': config['output'], 'output_sha256': sha256(output),
        'output_bytes': len(output), 'version': config['version'],
        'game_version': f"2.{config['game_version']['version']}.0.199", 'section_va': f'0x{cave:08X}',
        'disconnect_seconds': config['disconnect']['seconds'],
        'lobby': {'rows': lobby['rows'], 'form_bytes': f"{stock_form:#x} -> {layout['form']:#x}",
                  'panel_offsets': {h['name']: f"{layout[h['name']]:#x}" for h in lobby['holders']},
                  'list': f'0x{list_va:08X}', 'ids': ids, 'sites': len(lobby['sites'])},
        'net': {'library': net['library'], 'library_va': f'0x{cave + library_offset:08X}'},
        'routines': placed,
        'texts': {key: f'0x{va:08X}' for key, va in texts.items()},
        'branches': [{'va': s['va'], 'to': s['to'], 'kind': s.get('kind', 'jmp'), 'purpose': s['purpose']}
                     for s in branches],
    }
    return output, report


def earlier_build(stock: bytes, changes: list[list[str]]) -> bytes:
    """A build that players may have instead of the stock file, from its few changes."""
    data = bytearray(stock)
    for offset, new in changes:
        data[int(offset, 16):int(offset, 16) + len(new) // 2] = bytes.fromhex(new)
    return bytes(data)


def main(argv: list[str]) -> int:
    if argv not in (['--write'], ['--check']):
        print(__doc__)
        return 2
    config = json.loads(CONFIG.read_text(encoding='utf-8'))
    stock = stock_file(GAME, config)
    if stock is None:
        print(f"No stock RelicCOH.exe {config['stock']['version']} among {config['stock']['files']} in {GAME}")
        return 1
    data = stock.read_bytes()
    output, report = build(data, config)
    patch = game_patch.make(config['output'], 'RelicCOH.exe', data, output, [earlier_build(data, build['changes']) for build in config['earlier_builds']])
    target, patch_file = SOURCE / config['output'], SOURCE / config['patch']
    if argv == ['--write']:
        target.write_bytes(output)
        game_patch.write(patch_file, patch)
        REPORT.parent.mkdir(parents=True, exist_ok=True)
        REPORT.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
        sizes = ', '.join(f"{r['name']} {r['bytes']}" for r in report['routines'])
        print(f"Wrote {config['output']} from {stock.name}: {report['output_sha256']}; routines (bytes): {sizes}")
        return 0
    if not patch_file.is_file() or game_patch.read(patch_file) != patch:
        print(f"{config['patch']} is missing or differs from this build: run --write")
        return 1
    if target.exists() and target.read_bytes() != output:
        print(f"{config['output']} in {SOURCE.name} differs from the build: run --write")
        return 1
    print(f"{config['output']} matches the build ({report['output_sha256']})")
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
