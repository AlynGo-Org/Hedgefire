# Runs with the engine tools (pefile, keystone).
"""Tests of scripts/lan_test_executable.py. Run from scripts with the engine environment:
    ..\\tools\\engine-venv\\Scripts\\python -m unittest test-lan-test-executable
They need the kit's build of the executable (mod/RelicCOH.exe)."""
import unittest
from pathlib import Path

import pefile

import kit  # noqa: F401  (puts scripts/ on the path)
from places import SOURCE
from lan_test_executable import with_first_import

EXECUTABLE = SOURCE / 'RelicCOH.exe'


class FirstImportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = EXECUTABLE.read_bytes()
        cls.output = with_first_import(cls.source, 'HedgefireLanShim.dll', 'HedgefireLanShim')
        cls.before, cls.after = pefile.PE(data=cls.source), pefile.PE(data=cls.output)

    def test_windows_loads_the_shim_first_and_everything_else_as_before(self):
        first, *others = self.after.DIRECTORY_ENTRY_IMPORT
        self.assertEqual((first.dll, [entry.name for entry in first.imports]), (b'HedgefireLanShim.dll', [b'HedgefireLanShim']))
        listed = lambda entries: [(entry.dll, [(one.name, one.ordinal, one.address) for one in entry.imports]) for entry in entries]
        self.assertEqual(listed(others), listed(self.before.DIRECTORY_ENTRY_IMPORT))

    def test_no_byte_of_the_games_own_sections_changes(self):
        self.assertEqual(len(self.after.sections), len(self.before.sections) + 1)
        for before, after in zip(self.before.sections, self.after.sections):
            self.assertEqual((before.Name, before.VirtualAddress, before.get_data()), (after.Name, after.VirtualAddress, after.get_data()))

    def test_the_file_is_whole(self):
        last = self.after.sections[-1]
        self.assertEqual(last.PointerToRawData + last.SizeOfRawData, len(self.output))
        self.assertGreaterEqual(self.after.OPTIONAL_HEADER.SizeOfImage, last.VirtualAddress + last.Misc_VirtualSize)
        self.assertTrue(self.after.verify_checksum())


if __name__ == '__main__':
    unittest.main()
