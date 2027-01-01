# Runs with the engine tools (pefile, keystone).
"""Tests of scripts/build-executable.py. Run from scripts with the engine environment:
    ..\\tools\\engine-venv\\Scripts\\python -m unittest test-build-executable
They need the stock RelicCOH.exe 2.602 (RelicCOH.exe.original, or an unpatched RelicCOH.exe; skipped
without it). The expected numbers come from the disassembly (docs/game-options.md) and from
_DisconnectTimeout, not from the build."""
import importlib.util
import json
import re
import struct
import tempfile
import unittest
from pathlib import Path

import pefile

from kit import SCRIPTS
from places import GAME, KIT

HERE = SCRIPTS
spec = importlib.util.spec_from_file_location('build_executable', HERE / 'build-executable.py')
build_executable = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build_executable)
CONFIG = json.loads((KIT / 'config/executable-patch.json').read_text(encoding='utf-8'))
OPTIONS = json.loads((KIT / 'config/game-options.json').read_text(encoding='utf-8'))
BASE = 0x400000
TOOL = GAME / '_DisconnectTimeout/Set-DisconnectTimeout.ps1'
STOCK_SHA256 = '3eaa2d28b4566de167d4141f38221af0699139bd19706121d0b92967902332b3'

# The layout the lobby needs (docs/game-options.md, "The executable"): the form, 0x6140 bytes with
# its panel at +0x12F0, grows by sixteen rows of labels (0xD0), dropdowns (0x270) and texts (0xD0): the ordinary
# lobby's eight and a Stonewall map's eight.
FORM, PANEL = 0x6140, 0x12F0
ROWS, SHOWN = 16, 8
NEW = {'labels': 0x4E50, 'combos': 0x5B50, 'texts': 0x8250}
STOCK_ARRAYS = {'labels': (0x18, 0xD0), 'combos': (0x288, 0x270), 'texts': (0x9D8, 0xD0)}
LIST, LIST_END = 0x9DA9E0, 0x9DA9EC


def stock_path():
    for name in ('RelicCOH.exe.original', 'RelicCOH.exe'):
        path = GAME / name
        if path.is_file() and build_executable.sha256(path.read_bytes()) == STOCK_SHA256:
            return path
    return None


def fourcc(text):
    return int.from_bytes(text.encode('ascii'), 'big')


def holder(value):
    """The new panel offset of a stock row offset."""
    for name, (start, size) in STOCK_ARRAYS.items():
        if start <= value < start + 3 * size:
            return NEW[name] + value - start
    raise AssertionError(f'{value:#x} is no row offset')


@unittest.skipUnless(stock_path(), 'the stock RelicCOH.exe 2.602 is needed')
class ExecutableBuildTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stock = stock_path().read_bytes()
        cls.output, cls.report = build_executable.build(cls.stock, CONFIG)
        cls.pe = pefile.PE(data=cls.output, fast_load=True)
        cls.pe.parse_data_directories(directories=[pefile.DIRECTORY_ENTRY['IMAGE_DIRECTORY_ENTRY_BASERELOC']])
        cls.stock_pe = pefile.PE(data=cls.stock, fast_load=True)
        cls.sections = {s.Name.rstrip(b'\0').decode(): s for s in cls.pe.sections}
        cls.routines = {r['name']: r for r in cls.report['routines']}
        cls.relocated = {BASE + e.rva for b in cls.pe.DIRECTORY_ENTRY_BASERELOC for e in b.entries if e.type}
        cls.image = cls.pe.get_memory_mapped_image()

    def offset(self, va):
        return self.pe.get_offset_from_rva(va - BASE)

    def dword(self, va):
        return struct.unpack_from('<I', self.image, va - BASE)[0]

    def routine_bytes(self, name):
        routine = self.routines[name]
        at = self.offset(int(routine['va'], 16))
        return self.output[at:at + routine['bytes']]

    def lobby_sites(self, kind):
        return [s for s in CONFIG['lobby']['sites'] if s['value'] == kind]

    def site_value(self, site):
        stock = bytes.fromhex(site['stock'])
        width = len(stock) - site['at']
        at = self.offset(int(site['va'], 16)) + site['at']
        return struct.unpack_from('<I' if width == 4 else '<B', self.output, at)[0]

    # The input -------------------------------------------------------------------------------

    def test_refuses_another_executable(self):
        changed = bytearray(self.stock)
        changed[-1] ^= 0xFF
        with self.assertRaisesRegex(ValueError, 'SHA-256'):
            build_executable.build(bytes(changed), CONFIG)

    def test_refuses_unexpected_stock_bytes(self):
        config = json.loads(json.dumps(CONFIG))
        config['lobby']['sites'][0]['stock'] = '00' + config['lobby']['sites'][0]['stock'][2:]
        with self.assertRaisesRegex(ValueError, config['lobby']['sites'][0]['va'][2:].lstrip('0')):
            build_executable.build(self.stock, config)

    def test_every_site_holds_its_stock_bytes_in_the_stock_file(self):
        lobby, disconnect = CONFIG['lobby'], CONFIG['disconnect']
        sites = (lobby['sites'] + lobby['branches'] + [lobby['form_size'], disconnect['timeout'], disconnect['cave'], CONFIG['net']['site'], CONFIG['camera']]
                 + disconnect['grace'])
        for site in sites:
            at = self.stock_pe.get_offset_from_rva(int(site['va'], 16) - BASE)
            stock = bytes.fromhex(site['stock'])
            self.assertEqual(self.stock[at:at + len(stock)], stock, site['va'])

    def test_takes_the_kept_original_or_an_unpatched_executable(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / 'RelicCOH.exe').write_bytes(b'patched by another tool')
            self.assertIsNone(build_executable.stock_file(root, CONFIG))
            (root / 'RelicCOH.exe.original').write_bytes(self.stock)
            self.assertEqual(build_executable.stock_file(root, CONFIG), root / 'RelicCOH.exe.original')
            (root / 'RelicCOH.exe.original').unlink()
            (root / 'RelicCOH.exe').write_bytes(self.stock)
            self.assertEqual(build_executable.stock_file(root, CONFIG), root / 'RelicCOH.exe')

    # Only the listed sites change ------------------------------------------------------------

    def test_differs_from_the_stock_only_at_listed_sites(self):
        allowed = set()

        def allow(va, size):
            at = self.stock_pe.get_offset_from_rva(va - BASE)
            allowed.update(range(at, at + size))

        lobby, disconnect = CONFIG['lobby'], CONFIG['disconnect']
        for site in lobby['sites'] + [lobby['form_size']]:
            allow(int(site['va'], 16) + site['at'], len(bytes.fromhex(site['stock'])) - site['at'])
        for site in lobby['branches'] + [disconnect['timeout'], disconnect['cave'], CONFIG['net']['site'], CONFIG['camera']] + disconnect['grace']:
            allow(int(site['va'], 16), len(bytes.fromhex(site['stock'])))
        for site in CONFIG['game_version']['sites']:
            allowed.add(int(site['offset'], 16))
        headers = self.stock_pe.FILE_HEADER.get_file_offset()
        optional = self.stock_pe.OPTIONAL_HEADER.get_file_offset()
        allowed.update(range(headers + 2, headers + 4))        # NumberOfSections
        allowed.update(range(optional + 56, optional + 60))    # SizeOfImage
        allowed.update(range(optional + 64, optional + 68))    # CheckSum
        security = self.stock_pe.OPTIONAL_HEADER.DATA_DIRECTORY[pefile.DIRECTORY_ENTRY['IMAGE_DIRECTORY_ENTRY_SECURITY']]
        allowed.update(range(security.get_file_offset(), security.get_file_offset() + 8))
        table = self.stock_pe.DOS_HEADER.e_lfanew + 4 + self.stock_pe.FILE_HEADER.sizeof() + self.stock_pe.FILE_HEADER.SizeOfOptionalHeader
        new_header = table + 40 * self.stock_pe.FILE_HEADER.NumberOfSections
        allowed.update(range(new_header, new_header + 40))
        raw_end = max(s.PointerToRawData + s.SizeOfRawData for s in self.stock_pe.sections)
        changed = [at for at in range(raw_end) if self.stock[at] != self.output[at] and at not in allowed]
        self.assertEqual([f'{at:#x}' for at in changed[:10]], [])

    def test_no_relocation_in_changed_code(self):
        lobby, disconnect = CONFIG['lobby'], CONFIG['disconnect']
        changed = [(int(s['va'], 16), len(bytes.fromhex(s['stock'])))
                   for s in [s for s in lobby['sites'] if s['value'] not in ('list', 'session_list', 'list_end')]
                   + lobby['branches'] + [lobby['form_size'], disconnect['timeout'], disconnect['cave'], CONFIG['net']['site'], CONFIG['camera']]
                   + disconnect['grace']]
        for va in self.relocated:
            for start, size in changed:
                self.assertFalse(start - 3 <= va < start + size, f'relocation at {va:08X} overlaps {start:08X}')

    def test_new_code_section(self):
        names = [s.Name.rstrip(b'\0') for s in self.pe.sections]
        self.assertEqual(names[len(self.stock_pe.sections):], [b'.hfcave'])
        cave = self.sections['.hfcave']
        self.assertEqual(cave.VirtualAddress, self.stock_pe.OPTIONAL_HEADER.SizeOfImage)
        self.assertEqual(cave.Characteristics, 0x60000020)
        self.assertEqual(self.pe.OPTIONAL_HEADER.SizeOfImage, cave.VirtualAddress + 0x1000)

    def test_signature_removed_and_checksum_valid(self):
        security = self.pe.OPTIONAL_HEADER.DATA_DIRECTORY[pefile.DIRECTORY_ENTRY['IMAGE_DIRECTORY_ENTRY_SECURITY']]
        self.assertEqual((security.VirtualAddress, security.Size), (0, 0))
        self.assertTrue(self.pe.verify_checksum())

    def test_deterministic(self):
        again, _ = build_executable.build(self.stock, CONFIG)
        self.assertEqual(again, self.output)

    def test_check_compares_the_written_copy_byte_for_byte(self):
        with tempfile.TemporaryDirectory() as folder:
            source, report = Path(folder) / 'workspace', Path(folder) / 'executable.json'
            source.mkdir()
            saved = build_executable.SOURCE, build_executable.REPORT
            build_executable.SOURCE, build_executable.REPORT = source, report
            try:
                self.assertEqual(build_executable.main(['--check']), 1, 'no copy written yet')
                self.assertEqual(build_executable.main(['--write']), 0)
                self.assertEqual((source / CONFIG['output']).read_bytes(), self.output)
                self.assertEqual(build_executable.main(['--check']), 0)
                (source / CONFIG['output']).write_bytes(self.output[:-1] + bytes([self.output[-1] ^ 0xFF]))
                self.assertEqual(build_executable.main(['--check']), 1)
            finally:
                build_executable.SOURCE, build_executable.REPORT = saved

    # The disconnect grace and the version ----------------------------------------------------

    def test_disconnect_grace_of_three_minutes(self):
        disconnect = CONFIG['disconnect']
        timeout, cave = int(disconnect['timeout']['va'], 16), int(disconnect['cave']['va'], 16)
        self.assertEqual(disconnect['seconds'], 180)
        at = self.offset(timeout)
        self.assertEqual(self.output[at:at + 5], b'\xE9' + struct.pack('<i', cave - (timeout + 5)))
        at = self.offset(cave)
        expected = (b'\x3D' + struct.pack('<i', 180) + b'\x0F\x82' + struct.pack('<i', 0x4BE656 - (cave + 11))
                    + b'\xE9' + struct.pack('<i', 0x4BE626 - (cave + 16)))
        self.assertEqual(self.output[at:at + 16], expected)
        for site in disconnect['grace']:
            self.assertEqual(self.dword(int(site['va'], 16)), 168, site['va'])

    @unittest.skipUnless(TOOL.is_file(), 'the _DisconnectTimeout tool is needed')
    def test_sites_are_the_disconnect_tools(self):
        text = TOOL.read_text(encoding='utf-8')
        version = {int(m[1], 16) for m in re.finditer(r'@\{ Offset = (0x[0-9A-F]+); Stock = 0x[0-9A-F]+; Patched', text)}
        self.assertEqual({int(s['offset'], 16) for s in CONFIG['game_version']['sites']}, version)
        timeout = {m[1]: int(m[2], 16) for m in re.finditer(r'(\w+)\s+= @\{ Offset = (0x[0-9A-F]+); Stock', text)}
        disconnect = CONFIG['disconnect']
        to_offset = lambda va: self.stock_pe.get_offset_from_rva(int(va, 16) - BASE)
        self.assertEqual(to_offset(disconnect['timeout']['va']), timeout['Timeout'])
        self.assertEqual(to_offset(disconnect['cave']['va']), timeout['Cave'])
        self.assertEqual([to_offset(s['va']) for s in disconnect['grace']], [timeout['GraceHigh'], timeout['GraceLow']])

    def test_version_resource_reads_2_604(self):
        pe = pefile.PE(data=self.output)
        fixed = pe.VS_FIXEDFILEINFO[0]
        self.assertEqual((fixed.FileVersionMS >> 16, fixed.FileVersionMS & 0xFFFF, fixed.FileVersionLS >> 16,
                          fixed.FileVersionLS & 0xFFFF), (2, 604, 0, 199))
        self.assertEqual((fixed.ProductVersionMS >> 16, fixed.ProductVersionMS & 0xFFFF), (2, 604))
        strings = {}
        for info in pe.FileInfo[0]:
            for table in getattr(info, 'StringTable', []):
                strings.update(table.entries)
        self.assertEqual(strings[b'FileVersion'], b'2, 604, 0, 199')
        self.assertEqual(strings[b'ProductVersion'], b'2, 604, 0, 0')

    def test_every_version_site_says_604(self):
        for site in CONFIG['game_version']['sites']:
            at = int(site['offset'], 16)
            expected = 0x5C if site['kind'] == 'number' else ord('4')
            self.assertEqual(self.output[at], expected, site['offset'])
        # The main menu's label: push 0x25C, then "%d.%d.%d".
        self.assertIn(b'\x68\x5C\x02\x00\x00', self.output[0x463F1F:0x463F24])

    # The lobby's sixteen rows, eight shown at a time -----------------------------------------

    def test_the_form_grows_by_sixteen_rows(self):
        self.assertEqual(self.site_value(CONFIG['lobby']['form_size']), FORM + ROWS * (0xD0 + 0x270 + 0xD0))
        self.assertEqual(FORM + ROWS * (0xD0 + 0x270 + 0xD0), PANEL + NEW['texts'] + ROWS * 0xD0)

    def test_row_accesses_reach_the_new_rows(self):
        sites = self.lobby_sites('holder')
        self.assertEqual(len(sites), 20)
        for site in sites:
            stock = bytes.fromhex(site['stock'])
            old = struct.unpack_from('<I', stock, site['at'])[0]
            self.assertEqual(self.site_value(site), holder(old), site['va'])

    def test_labels_reached_from_texts_follow(self):
        sites = self.lobby_sites('texts_to_labels')
        self.assertEqual(len(sites), 7)
        for site in sites:
            self.assertEqual(self.site_value(site), (NEW['labels'] - NEW['texts']) & 0xFFFFFFFF, site['va'])

    def test_loops_count_all_rows_and_the_ordinary_lobby_shows_eight(self):
        for site in self.lobby_sites('rows'):
            self.assertEqual(self.site_value(site), ROWS, site['va'])
        for site in self.lobby_sites('list_bytes'):
            self.assertEqual(self.site_value(site), 4 * ROWS, site['va'])
        # Four loops of the panel over every row, one that shows the ordinary lobby's (match categories 0 and 1);
        # the lobby session's list (0x883550) takes its size from the module.
        self.assertEqual(len(self.lobby_sites('rows')), 4)
        self.assertEqual(len(self.lobby_sites('list_bytes')), 2)
        shown = self.lobby_sites('shown_rows')
        self.assertEqual([(site['va'], self.site_value(site)) for site in shown], [('0x00836CD4', SHOWN)])

    def test_a_stonewall_map_shows_the_second_eight_rows(self):
        # stonewall_rows (match category 2) shows rows 8 to 15 and hide_second_rows (categories 0 and 1) hides them: both
        # begin at the ninth label and dropdown, reach a text from its label, and count eight.
        labels, combos = NEW['labels'] + SHOWN * 0xD0, NEW['combos'] + SHOWN * 0x270
        for name in ('stonewall_rows', 'hide_second_rows'):
            code = self.routine_bytes(name)
            self.assertIn(b'\x8D\xBE' + struct.pack('<I', labels), code, f'{name}: lea edi, [esi + the ninth label]')
            self.assertIn(b'\x8D\xAE' + struct.pack('<I', combos), code, f'{name}: lea ebp, [esi + the ninth dropdown]')
            self.assertIn(b'\x8D\x8F' + struct.pack('<I', NEW['texts'] - NEW['labels']), code, f'{name}: lea ecx, [edi + the distance to its text]')
        self.assertIn(bytes.fromhex('83F802'), self.routine_bytes('stonewall_rows'), 'cmp eax, 2: the Stonewall category')
        self.assertIn(b'\x6A\x08', self.routine_bytes('stonewall_rows'), 'push 8, the count')
        self.assertIn(b'\xBB\x08\x00\x00\x00', self.routine_bytes('hide_second_rows'), 'mov ebx, 8, the count')
        # The host's and the others' values, and the hiding of every row first.
        for target in (0x834FA0, 0x836770, 0x8368C0):
            self.assertEqual(len(self.calls('stonewall_rows', target)), 1, hex(target))
        # The ticker shows itself with the first victory condition; on a Stonewall map (the category at +0x4E40) never.
        for name in ('ticker_choice', 'ticker_text'):
            self.assertIn(bytes.fromhex('83BA404E000002'), self.routine_bytes(name), f'{name}: cmp dword ptr [edx + 0x4E40], 2')

    def test_the_session_lists_hedgefires_options_only_with_hedgefires_module(self):
        # session_rows asks the engine module for its option count (slot +0xC0) and gives the list
        # sixteen pairs from twenty options on, three below; session_loop_end runs for the list's size.
        rows = self.routine_bytes('session_rows')
        self.assertIn(bytes.fromhex('FF90C0000000'), rows)  # call dword ptr [eax+0C0h]
        self.assertIn(bytes.fromhex('83F814'), rows)        # cmp eax, 20
        self.assertEqual(20, 7 + len(OPTIONS['options']) + len(OPTIONS['stonewall']))
        self.assertIn(bytes.fromhex('BA10000000'), rows)    # mov edx, 16
        self.assertIn(bytes.fromhex('BA03000000'), rows)    # mov edx, 3
        end = self.routine_bytes('session_loop_end')
        self.assertIn(bytes.fromhex('8B54244C'), end)       # mov edx, [esp+4Ch]
        self.assertIn(bytes.fromhex('2B542448'), end)       # sub edx, [esp+48h]
        for va, name in ((0x8835CF, 'session_rows'), (0x88361E, 'session_loop_end')):
            self.assertEqual(self.image[va - BASE], 0xE9, hex(va))
            target = va + 5 + struct.unpack_from('<i', self.image, va - BASE + 1)[0]
            self.assertEqual(target, int(self.routines[name]['va'], 16), name)

    def test_the_lobby_session_lists_all_options(self):
        # 0x883550 makes the session's option list from the id list; a dropdown's choice is kept only
        # for an option in that list (0x882CD0), so both reads must point at the panel's list.
        list_va = int(self.report['lobby']['list'], 16)
        sites = self.lobby_sites('session_list')
        self.assertEqual(sorted(site['va'] for site in sites), ['0x008835F0', '0x0088360D'])
        for site in sites:
            self.assertEqual(self.dword(int(site['va'], 16) + site['at']), list_va, site['va'])

    def test_the_id_list_holds_every_option_with_the_ticker_third(self):
        list_va = int(self.report['lobby']['list'], 16)
        cave = self.sections['.hfcave']
        self.assertTrue(BASE + cave.VirtualAddress <= list_va < BASE + cave.VirtualAddress + 0x1000)
        ids = [self.dword(list_va + 4 * i).to_bytes(4, 'big').decode('ascii') for i in range(ROWS)]
        self.assertEqual(ids, ['SLOC', 'RSST', 'VPTK'] + [o['id'] for o in OPTIONS['options'] + OPTIONS['stonewall']])
        self.assertEqual(ids[SHOWN:], [o['id'] for o in OPTIONS['stonewall']], 'the second eight are the Stonewall maps\'')
        self.assertEqual(ids[2], 'VPTK', 'match category 3 shows row 2 by fixed offsets')

    def test_list_references_point_at_the_new_list_and_keep_their_relocation(self):
        list_va = int(self.report['lobby']['list'], 16)
        expected = {'list': list_va, 'list_end': list_va + 4 * ROWS}
        sites = self.lobby_sites('list') + self.lobby_sites('list_end')
        self.assertEqual(len(sites), 5)
        for site in sites:
            field = int(site['va'], 16) + site['at']
            self.assertIn(field, self.relocated, site['va'])
            self.assertEqual(self.dword(field), expected[site['value']], site['va'])

    def test_no_code_reads_the_stock_list_and_the_next_table_stays(self):
        text = self.sections['.text']
        inside = lambda va: text.VirtualAddress <= va - BASE < text.VirtualAddress + text.Misc_VirtualSize
        targets = {va: self.dword(va) for va in self.relocated if inside(va)}
        self.assertEqual([f'{va:08X}' for va, value in targets.items() if LIST <= value < LIST_END], [])
        self.assertEqual(sorted(f'{va:08X}' for va, value in targets.items() if value == LIST_END), ['00837183'],
                         'only [eax*8+0x9DA9EC], the table after the list, reads that address')

    def test_camera_is_limited_to_the_active_mod_in_a_match(self):
        start = self.offset(int(self.report['texts']['camera_module'], 16))
        self.assertEqual(self.output[start:start + 20], 'Hedgefire\0'.encode('utf-16le'))
        self.assertTrue(self.calls('camera_pan', int(self.routines['pan_active']['va'], 16)))

    def test_branches_go_to_their_routines(self):
        for site in [*CONFIG['lobby']['branches'], CONFIG['camera']]:
            va, size = int(site['va'], 16), len(bytes.fromhex(site['stock']))
            at = self.offset(va)
            self.assertEqual(self.output[at], {'jmp': 0xE9, 'call': 0xE8}[site.get('kind', 'jmp')], site['va'])
            self.assertEqual(va + 5 + struct.unpack_from('<i', self.output, at + 1)[0], int(self.routines[site['to']]['va'], 16))
            self.assertEqual(self.output[at + 5:at + size], b'\x90' * (size - 5), site['va'])

    def test_routines_return_after_their_site_with_the_replaced_work(self):
        for site in [*CONFIG['lobby']['branches'], CONFIG['camera']]:
            if site.get('kind') == 'call':
                continue  # comes back by its ret
            code = self.routine_bytes(site['to'])
            start = int(self.routines[site['to']]['va'], 16)
            back = int(site['va'], 16) + len(bytes.fromhex(site['stock']))
            self.assertEqual(code[-5], 0xE9, site['to'])
            self.assertEqual(start + len(code) + struct.unpack('<i', code[-4:])[0], back, site['to'])
        construct, destroy = self.routine_bytes('construct_rows'), self.routine_bytes('destroy_rows')
        self.assertEqual(construct[-11:-5], bytes.fromhex('8D8E480C0000'), 'lea ecx, [esi + 0xC48]')
        self.assertEqual(destroy[-13:-5], bytes.fromhex('576A0368D0000000'), 'push edi; push 3; push 0xD0')

    def calls(self, name, target):
        code, start = self.routine_bytes(name), int(self.routines[name]['va'], 16)
        return [i for i in range(len(code) - 4)
                if code[i] == 0xE8 and start + i + 5 + struct.unpack_from('<i', code, i + 1)[0] == target]

    def test_rows_are_made_and_destroyed_together(self):
        self.assertEqual(len(self.calls('construct_rows', 0x5F7D5C)), 3, 'the vector constructor, once per array')
        self.assertEqual(len(self.calls('destroy_rows', 0x5F7CF2)), 3, 'the vector destructor, once per array')
        for name in ('construct_rows', 'destroy_rows'):
            self.assertEqual(self.routine_bytes(name).count(b'\x6A\x10'), 3, f'{name}: push 16 for each array')
        for name, value in NEW.items():
            displacement = b'\x8D\x86' + struct.pack('<I', value)  # lea eax, [esi + new]
            self.assertIn(displacement, self.routine_bytes('construct_rows'), name)
            self.assertIn(displacement, self.routine_bytes('destroy_rows'), name)

    # The lobby's places ----------------------------------------------------------------------

    # What each function keeps of a place's record and of the map's settings, from the disassembly: where its copy of the settings
    # lies on the stack; humans_locked_to_same_team is at +0xC51 of it, disallow_ai_changes at +0xC5B.
    PLACES = {'player_row': (0x47C, 'mov eax, ebx', b'\x89\xD8'), 'details_row': (0x23C, 'mov eax, ebp', b'\x89\xE8'),
              'row_menu': (0x350, 'mov eax, esi', b'\x89\xF0')}

    def test_a_computer_beside_a_person_is_not_the_locked_enemy(self):
        for name, (settings, place, opcode) in self.PLACES.items():
            code = self.routine_bytes(name)
            self.assertTrue(code.startswith(opcode), f'{name}: {place}')
            self.assertEqual(len(self.calls(name, int(self.routines['person_beside']['va'], 16))), 1, name)
            forgets = b'\xC6\x84\x24' + struct.pack('<I', settings + 0xC51) + b'\x00'
            self.assertEqual(code.count(forgets), 1, f"{name}: only the function's own copy of the settings changes")
            at = code.index(forgets)
            self.assertEqual(code[at - 2], 0x74, f'{name}: je, past it, where no person sits on that side')
            self.assertEqual(code[at - 1], len(forgets))
        for name in ('player_row', 'details_row'):
            compare = b'\x80\xBC\x24' + struct.pack('<I', self.PLACES[name][0] + 0xC5B) + b'\x00'
            self.assertEqual(self.routine_bytes(name)[-13:-5], compare, f'{name}: a map that forbids changes keeps its computers locked')

    def test_a_person_beside_is_looked_for_in_the_four_places_of_the_side(self):
        code = self.routine_bytes('person_beside')
        self.assertIn(bytes.fromhex('83E004'), code, 'and eax, 4: the first place of the side')
        self.assertEqual(code.count(b'\x58'), 2, 'the size of a place, to its side and from place to place')
        self.assertIn(b'\xBE\x04\x00\x00\x00', code, 'mov esi, 4')
        self.assertIn(bytes.fromhex('83790400'), code, 'cmp dword ptr [ecx + 4], 0: open, or a person\'s')
        self.assertIn(bytes.fromhex('8B41080B410C'), code, 'the person\'s id, 64 bits')

    def test_levels_change_sides_with_their_computers(self):
        code = self.routine_bytes('swap_levels')
        self.assertTrue(code.startswith(bytes.fromhex('8B3F')) and code[:-5].endswith(bytes.fromhex('8B442410')), 'the replaced work')
        self.assertEqual(code[2:-9], bytes.fromhex('8A443B3B 8A54393B 88543B3B 8844393B'.replace(' ', '')), 'the two bytes at +3Bh, crossed')

    def test_a_side_of_both_armies_only_where_it_is_one(self):
        code = self.routine_bytes('merged_side')
        self.assertTrue(code.startswith(bytes.fromhex('83F803')), "the stock game's Panzerkrieg, whatever module is loaded")
        self.assertIn(bytes.fromhex('83F802'), code)
        module = int(self.routines['hedgefire_module']['va'], 16)
        self.assertEqual(len(self.calls('merged_side', module)), 1, "a Stonewall map only with Hedgefire's module")
        self.assertEqual(len(self.calls('merged_names', module)), 1)
        self.assertIn(bytes([0x83, 0xF8, CONFIG['lobby']['module_options']]), self.routine_bytes('hedgefire_module'))
        names = [OPTIONS['first_string_id'] + OPTIONS['team_names'][side] for side in ('allies', 'axis')]
        pushed = [self.routine_bytes('merged_names').index(b'\x68' + struct.pack('<I', name)) for name in names]
        self.assertLess(*pushed)
        self.assertEqual([OPTIONS['strings'][OPTIONS['team_names'][side]] for side in ('allies', 'axis')],
                         ['Americans + British', 'Wehrmacht + Panzer Elite'])

    def test_the_names_passed_on_stand_in_the_section(self):
        for key, name in CONFIG['texts']['entries'].items():
            at = int(self.report['texts'][key], 16) - BASE
            self.assertEqual(self.image[at:at + len(name) + 1], name.encode('ascii') + b'\0')

    def test_the_imports_are_what_the_routines_call(self):
        self.stock_pe.parse_data_directories(directories=[pefile.DIRECTORY_ENTRY['IMAGE_DIRECTORY_ENTRY_IMPORT']])
        names = {one.address: one.name for entry in self.stock_pe.DIRECTORY_ENTRY_IMPORT for one in entry.imports}
        expected = {'mod_interface': b'?i@ModInterface@@SGPAV1@XZ', 'setup_interface': b'?SetupGet@ModInterface@@QAEPAVDLLSetupInterface@@XZ',
                    'get_string': b'?GetString@Localizer@@SG_NHAAVLocString@@@Z', 'set_text': b'?SetText@TextLabel@UI@@QAEXABVLocString@@@Z',
                    'label_ctor': b'??0TextLabel@UI@@QAE@XZ', 'label_dtor': b'??1TextLabel@UI@@UAE@XZ',
                    'bind_widget': b'?Bind@WidgetProxy@UI@@QAEXPBD0@Z', 'load_library': b'LoadLibraryA'}
        self.assertEqual({key: names[int(CONFIG['imports'][key], 16)] for key in expected}, expected)

    # The link layer's loader -----------------------------------------------------------------

    def test_the_transports_start_loads_the_link_layer(self):
        # WinTransport's start pushes 202h for WSAStartup at 0x4E1538. There the routine calls LoadLibraryA with the
        # library's path, pushes the value itself and goes back to the call at 0x4E153D.
        site, start = 0x4E1538, int(self.routines['load_net']['va'], 16)
        self.assertEqual(self.image[site - BASE], 0xE9)
        self.assertEqual(site + 5 + struct.unpack_from('<i', self.image, site - BASE + 1)[0], start)
        code = self.routine_bytes('load_net')
        self.assertEqual(code[:6], bytes.fromhex('E80000000058'), 'call the next instruction; pop eax: its own address')
        self.assertEqual(code[-10:-5], bytes.fromhex('6802020000'), 'push 202h')
        self.assertEqual(start + len(code) + struct.unpack('<i', code[-4:])[0], 0x4E153D)
        loading = re.fullmatch(rb'\x8D(?:\x48(.)|\x88(.{4}))\x51\xFF\x90(.{4})', code[6:-10], re.DOTALL)
        self.assertIsNotNone(loading, 'lea ecx, [eax + path]; push ecx; call dword ptr [eax + slot]')
        path = start + 5 + int.from_bytes(loading[1] or loading[2], 'little', signed=True)
        slot = start + 5 + int.from_bytes(loading[3], 'little', signed=True)
        self.assertEqual(self.image[path - BASE:].split(b'\0', 1)[0], b'Hedgefire\\HedgefireNet.dll')
        self.stock_pe.parse_data_directories(directories=[pefile.DIRECTORY_ENTRY['IMAGE_DIRECTORY_ENTRY_IMPORT']])
        names = {one.address: (entry.dll, one.name) for entry in self.stock_pe.DIRECTORY_ENTRY_IMPORT for one in entry.imports}
        self.assertEqual(names[slot], (b'KERNEL32.dll', b'LoadLibraryA'))

    def test_the_executable_asks_winsock_by_number(self):
        # The link layer finds the transport's two calls by their numbers (net/library.c). Its tests run without the game,
        # so their stand-in must ask as the game does: tests/net/game-winsock.def lists what it asks for.
        definition = (KIT / 'tests/net/game-winsock.def').read_text(encoding='ascii')
        asked = {(name, int(number)) for name, number in re.findall(r'^ +(\w+)@\d+ @(\d+) NONAME$', definition, re.MULTILINE)}
        self.assertEqual({name for name, _ in asked}, {'bind', 'recvfrom', 'sendto'})
        self.stock_pe.parse_data_directories(directories=[pefile.DIRECTORY_ENTRY['IMAGE_DIRECTORY_ENTRY_IMPORT']])
        winsock = next(entry for entry in self.stock_pe.DIRECTORY_ENTRY_IMPORT if entry.dll.lower() == b'ws2_32.dll')
        self.assertLessEqual(asked, {(one.name.decode(), one.ordinal) for one in winsock.imports if one.import_by_ordinal})

    def test_the_sections_parts_do_not_meet(self):
        ends = [int(r['va'], 16) + r['bytes'] for r in self.report['routines']]
        starts = [int(r['va'], 16) for r in self.report['routines']][1:] + [int(self.report['lobby']['list'], 16)]
        self.assertTrue(all(end <= start for end, start in zip(ends, starts)))
        self.assertGreaterEqual(int(self.report['net']['library_va'], 16), int(self.report['lobby']['list'], 16) + 4 * ROWS)
        self.assertGreater(min(int(va, 16) for va in self.report['texts'].values()),
                           int(self.report['net']['library_va'], 16) + len(self.report['net']['library']))

    def test_routines_hold_no_absolute_import_address(self):
        cave = self.sections['.hfcave']
        code = self.output[cave.PointerToRawData:cave.PointerToRawData + cave.SizeOfRawData]
        for slot in CONFIG['imports'].values():
            self.assertNotIn(struct.pack('<I', int(slot, 16)), code)


if __name__ == '__main__':
    unittest.main()
