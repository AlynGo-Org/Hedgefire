"""Tests of scripts/build-engine-dll.py. Run from scripts with the engine environment:
    ..\\tools\\engine-venv\\Scripts\\python -m unittest test-build-engine-dll
They need the installed game's WW2Mod.dll (skipped without it)."""
import importlib.util
import json
import struct
import unittest
from pathlib import Path

import pefile

HERE = Path(__file__).resolve().parent
KIT = HERE.parent
spec = importlib.util.spec_from_file_location('build_engine_dll', HERE / 'build-engine-dll.py')
build_engine_dll = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build_engine_dll)
CONFIG = json.loads((KIT / 'config/engine-patch.json').read_text(encoding='utf-8'))
STOCK = KIT.parent / CONFIG['stock']['file']
BASE = 0x10000000


class TemplateTests(unittest.TestCase):
    def test_routines_are_read_in_order_with_their_offsets_and_anchors(self):
        template = ('; header\n;@routine a 0x000 anchor=7\n    nop ; one\n;@routine b 0x020\n'
                    '    jmp {a}\n')
        parts = build_engine_dll.routines(template)
        self.assertEqual([(p['name'], p['offset'], p['anchor']) for p in parts], [('a', 0, 7), ('b', 0x20, None)])
        self.assertEqual(build_engine_dll.routine_source('\n'.join(parts[1]['lines']), a='0x1000'), 'jmp 0x1000\n')

    def test_comments_are_removed_before_assembling(self):
        self.assertEqual(build_engine_dll.routine_source('; note\n    nop ; why\n\n    ret\n'), 'nop\nret\n')


@unittest.skipUnless(STOCK.exists(), 'the installed WW2Mod.dll is needed')
class EngineBuildTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stock = STOCK.read_bytes()
        cls.output, cls.report = build_engine_dll.build(cls.stock, CONFIG)
        cls.pe = pefile.PE(data=cls.output)
        cls.stock_pe = pefile.PE(data=cls.stock, fast_load=True)
        cls.cave = BASE + cls.stock_pe.OPTIONAL_HEADER.SizeOfImage
        cls.routines = {r['name']: r for r in cls.report['routines']}

    def offset(self, va):
        return self.pe.get_offset_from_rva(va - BASE)

    def routine_bytes(self, name):
        routine = self.routines[name]
        at = self.offset(int(routine['va'], 16))
        return self.output[at:at + routine['bytes']]

    def test_refuses_another_module(self):
        changed = bytearray(self.stock)
        changed[-1] ^= 0xFF
        with self.assertRaisesRegex(ValueError, 'SHA-256'):
            build_engine_dll.build(bytes(changed), CONFIG)

    def test_refuses_unexpected_stock_bytes(self):
        config = json.loads(json.dumps(CONFIG))
        config['sites'][0]['stock'] = '0F85D7000001'
        with self.assertRaisesRegex(ValueError, '0x101D06A8'):
            build_engine_dll.build(self.stock, config)

    def test_every_site_branches_to_its_routine(self):
        for site in CONFIG['sites']:
            va, size = int(site['va'], 16), len(bytes.fromhex(site['stock']))
            at = self.offset(va)
            target = int(self.routines[site['to']]['va'], 16)
            if site['branch'] == 'jne':
                self.assertEqual(self.output[at:at + 2], b'\x0F\x85', site['va'])
                self.assertEqual(va + 6 + struct.unpack('<i', self.output[at + 2:at + 6])[0], target, site['va'])
                length = 6
            else:
                self.assertEqual(self.output[at], 0xE9, site['va'])
                self.assertEqual(va + 5 + struct.unpack('<i', self.output[at + 1:at + 5])[0], target, site['va'])
                length = 5
            self.assertEqual(self.output[at + length:at + size], b'\x90' * (size - length), site['va'])

    def test_routines_stand_at_their_offsets_in_the_new_section(self):
        self.assertEqual(int(self.routines['seat']['va'], 16), self.cave)
        for name, routine in self.routines.items():
            self.assertGreaterEqual(int(routine['va'], 16), self.cave, name)
            self.assertLess(int(routine['va'], 16) + routine['bytes'], self.cave + 0x1000, name)

    def test_anchors_point_after_a_call_to_the_next_instruction(self):
        for name, routine in self.routines.items():
            if routine['anchor'] is None:
                continue
            code = self.routine_bytes(name)
            anchor = routine['anchor']
            self.assertEqual(code[anchor - 5:anchor], b'\xE8\x00\x00\x00\x00', name)
            self.assertEqual(code[anchor], 0x5D, f'{name}: pop ebp at the anchor')

    def test_new_section(self):
        section = self.pe.sections[-1]
        self.assertEqual(len(self.pe.sections), len(self.stock_pe.sections) + 1)
        self.assertEqual(section.Name.rstrip(b'\0'), b'.hfcave')
        self.assertEqual(section.VirtualAddress, self.stock_pe.OPTIONAL_HEADER.SizeOfImage)
        self.assertEqual(section.Characteristics, 0x60000020)
        self.assertEqual(self.pe.OPTIONAL_HEADER.SizeOfImage, self.stock_pe.OPTIONAL_HEADER.SizeOfImage + 0x1000)

    def test_signature_removed_and_checksum_valid(self):
        security = self.pe.OPTIONAL_HEADER.DATA_DIRECTORY[pefile.DIRECTORY_ENTRY['IMAGE_DIRECTORY_ENTRY_SECURITY']]
        self.assertEqual((security.VirtualAddress, security.Size), (0, 0))
        self.assertTrue(self.pe.verify_checksum())

    def test_no_relocation_in_changed_bytes(self):
        changed = [(int(s['va'], 16), len(bytes.fromhex(s['stock']))) for s in CONFIG['sites']]
        for block in self.pe.DIRECTORY_ENTRY_BASERELOC:
            for entry in block.entries:
                if not entry.type:
                    continue
                va = BASE + entry.rva
                for start, size in changed:
                    self.assertFalse(start - 3 <= va < start + size, f'relocation at {va:08X} overlaps {start:08X}')

    def test_routines_hold_no_absolute_import_address(self):
        section = self.pe.sections[-1]
        code = self.output[section.PointerToRawData:section.PointerToRawData + section.SizeOfRawData]
        for slot in CONFIG['imports'].values():
            self.assertNotIn(struct.pack('<I', int(slot, 16)), code)

    def test_seat_routine_ends_with_the_replaced_instructions(self):
        hook = next(site for site in CONFIG['sites'] if site['to'] == 'seat')
        code = self.routine_bytes('seat')
        self.assertEqual(code[-13:-5], bytes.fromhex(hook['stock']))
        back = int(hook['va'], 16) + len(bytes.fromhex(hook['stock']))
        jump_at = int(self.routines['seat']['va'], 16) + self.routines['seat']['bytes'] - 5
        self.assertEqual(code[-5], 0xE9)
        self.assertEqual(jump_at + 5 + struct.unpack('<i', code[-4:])[0], back)

    def test_pointer_sites_point_at_their_routine_and_keep_their_relocation(self):
        relocated = {BASE + entry.rva for block in self.pe.DIRECTORY_ENTRY_BASERELOC for entry in block.entries if entry.type}
        for site in CONFIG['pointer_sites']:
            va = int(site['va'], 16)
            self.assertIn(va, relocated, f"{site['va']}: the loader must rebase the pointer with the image")
            at = self.offset(va)
            self.assertEqual(struct.unpack('<I', self.output[at:at + 4])[0], int(self.routines[site['to']]['va'], 16), site['va'])

    def test_refuses_an_unexpected_pointer(self):
        config = json.loads(json.dumps(CONFIG))
        config['pointer_sites'][0]['stock'] = '0x102B19D1'
        with self.assertRaisesRegex(ValueError, '0x104ADD84'):
            build_engine_dll.build(self.stock, config)

    def test_retreat_state_lets_only_a_retreat_through(self):
        # mov eax, [esp + 4]; cmp dword ptr [eax], 63 (SCMD_Retreat): the command id is the first
        # field, as the move state's own filter reads it (0x102B9018).
        code = self.routine_bytes('retreat_command')
        self.assertEqual(code[:7], bytes.fromhex('8B442404' '83383F'))
        self.assertEqual(code.count(bytes.fromhex('C20800')), 2, 'both ways return as the stock filter does (ret 8)')

    def test_deterministic(self):
        again, _ = build_engine_dll.build(self.stock, CONFIG)
        self.assertEqual(again, self.output)


if __name__ == '__main__':
    unittest.main()
