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


@unittest.skipUnless(STOCK.exists(), 'the installed WW2Mod.dll is needed')
class EngineBuildTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stock = STOCK.read_bytes()
        cls.output, cls.report = build_engine_dll.build(cls.stock, CONFIG)
        cls.pe = pefile.PE(data=cls.output)
        cls.stock_pe = pefile.PE(data=cls.stock, fast_load=True)

    def offset(self, va):
        return self.pe.get_offset_from_rva(va - BASE)

    def test_refuses_another_module(self):
        changed = bytearray(self.stock)
        changed[-1] ^= 0xFF
        with self.assertRaisesRegex(ValueError, 'SHA-256'):
            build_engine_dll.build(bytes(changed), CONFIG)

    def test_refuses_unexpected_stock_bytes(self):
        config = json.loads(json.dumps(CONFIG))
        config['patches'][0]['stock'] = '0F85D7000001'
        with self.assertRaisesRegex(ValueError, '0x101D06A8'):
            build_engine_dll.build(self.stock, config)

    def test_patches_applied(self):
        for patch in CONFIG['patches']:
            va, new = int(patch['va'], 16), bytes.fromhex(patch['patched'])
            self.assertEqual(self.output[self.offset(va):self.offset(va) + len(new)], new, patch['va'])

    def test_hook_jumps_to_the_section(self):
        hook = int(CONFIG['hook']['va'], 16)
        at = self.offset(hook)
        self.assertEqual(self.output[at], 0xE9)
        target = hook + 5 + struct.unpack('<i', self.output[at + 1:at + 5])[0]
        self.assertEqual(target, BASE + self.stock_pe.OPTIONAL_HEADER.SizeOfImage)
        self.assertEqual(self.output[at + 5:at + 8], b'\x90' * 3)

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
        changed = [(int(p['va'], 16), len(bytes.fromhex(p['patched']))) for p in CONFIG['patches']]
        changed.append((int(CONFIG['hook']['va'], 16), 8))
        for block in self.pe.DIRECTORY_ENTRY_BASERELOC:
            for entry in block.entries:
                if not entry.type:
                    continue
                va = BASE + entry.rva
                for start, size in changed:
                    self.assertFalse(start - 3 <= va < start + size, f'relocation at {va:08X} overlaps {start:08X}')

    def test_routine_holds_no_absolute_import_address(self):
        section = self.pe.sections[-1]
        code = self.output[section.PointerToRawData:section.PointerToRawData + self.report['routine_bytes']]
        for slot in CONFIG['imports'].values():
            self.assertNotIn(struct.pack('<I', int(slot, 16)), code)

    def test_routine_ends_with_the_replaced_instructions(self):
        section = self.pe.sections[-1]
        code = self.output[section.PointerToRawData:section.PointerToRawData + self.report['routine_bytes']]
        tail = bytes.fromhex(CONFIG['hook']['stock'])
        self.assertEqual(code[-13:-5], tail)
        back = int(CONFIG['hook']['back'], 16)
        jump_at = BASE + section.VirtualAddress + self.report['routine_bytes'] - 5
        self.assertEqual(code[-5], 0xE9)
        self.assertEqual(jump_at + 5 + struct.unpack('<i', code[-4:])[0], back)

    def test_deterministic(self):
        again, _ = build_engine_dll.build(self.stock, CONFIG)
        self.assertEqual(again, self.output)


if __name__ == '__main__':
    unittest.main()
