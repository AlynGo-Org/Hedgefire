"""Tests for archives.py: where a file goes, what the module file says, and small archives made by the game's own packer.

    cd scripts; python -m unittest test-archives
"""
from pathlib import Path
import subprocess
import tempfile
import unittest

import kit  # noqa: F401  (puts scripts/ on the path)
import archives
from sga import Sga

SETTINGS = {
    'folder': 'Archives',
    'kinds': [{'name': 'HFAttrib', 'section': 'attrib:common', 'root': 'DataAttrib', 'alias': 'attrib', 'files': ['*']},
              {'name': 'HFArt', 'section': 'data:common:01', 'root': 'Data', 'alias': 'data', 'files': ['art/*']},
              {'name': 'HFData', 'section': 'data:common:01', 'root': 'Data', 'alias': 'data', 'files': ['*']}],
    'maps': {'section': 'data:common:01', 'root': 'Data', 'alias': 'data', 'folder': 'scenarios/mp/ops', 'archives': 'Maps'},
}
FILES = {
    'DataAttrib/attrib/abilities/one.rgd': b'an ability' * 40,
    'Data/art/ui/icon.rgt': bytes(range(256)) * 4,
    'Data/art/ui/loading.rgt': b'the launcher writes this one',
    'Data/scar/one.scar': b'function One() end\r\n',
    'Data/scenarios/mp/ops/town.sgb': b'a town',
    'Data/scenarios/mp/ops/town_mm.tga': b'its picture',
    'Data/scenarios/mp/ops/town_night.sgb': b'the town at night',
    'Data/scenarios/mp/ops/town_night.scar': b'-- night',
    'Data/scenarios/mp/ops/stock.options': b"the options of a map of the game's own",
    'Locale/English/Mod.ucs': b'texts',
}
MODULE = ('[global]\r\nName = Mod\r\n\r\n[attrib:common]\r\nfolder = Mod\\DataAttrib\r\narchive.01 = WW2\\Archives\\AttribArchive\r\n\r\n'
          '[data:common:01]\r\nfolder = Mod\\Data\r\n\r\n[data:common:02]\r\nfolder = CoH\\Data\r\narchive.01 = WW2\\Archives\\WW2Data\r\n')


class Tree(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix='archives-test-')
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.payload = self.make_payload('payload')

    def make_payload(self, name):
        payload = self.root / name
        for relative, data in FILES.items():
            path = payload / 'Mod' / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        (payload / 'Mod.module').write_bytes(MODULE.encode('ascii'))
        return payload

    def loose(self, payload):
        return sorted(path.relative_to(payload / 'Mod').as_posix() for path in (payload / 'Mod').rglob('*') if path.is_file() and path.suffix != '.sga')


class PlanTests(Tree):
    def plan(self, loose=()):
        return {archive.name: archive.files for archive in archives.plan(self.payload / 'Mod', SETTINGS, set(loose))}

    def test_every_file_goes_into_the_first_kind_that_takes_it_and_a_maps_files_into_its_own(self):
        self.assertEqual(self.plan({'Data/art/ui/loading.rgt'}), {
            'HFAttrib': ['attrib/abilities/one.rgd'],
            'HFArt': ['art/ui/icon.rgt'],
            'HFData': ['scar/one.scar', 'scenarios/mp/ops/stock.options'],
            'Maps/town': ['scenarios/mp/ops/town.sgb', 'scenarios/mp/ops/town_mm.tga'],
            'Maps/town_night': ['scenarios/mp/ops/town_night.scar', 'scenarios/mp/ops/town_night.sgb'],
        })

    def test_a_file_no_kind_takes_is_an_error(self):
        settings = {**SETTINGS, 'kinds': SETTINGS['kinds'][:2]}
        with self.assertRaisesRegex(archives.ArchiveError, 'Data/scar/one.scar belongs to no archive'):
            archives.plan(self.payload / 'Mod', settings, set())

    def test_a_kind_without_files_makes_no_archive(self):
        self.assertNotIn('HFArt', self.plan({'Data/art/ui/loading.rgt', 'Data/art/ui/icon.rgt'}))


class ModuleTests(unittest.TestCase):
    def test_ours_come_first_and_all_are_numbered_anew(self):
        text = archives.name_in_module(MODULE, 'attrib:common', ['Mod\\Archives\\A', 'Mod\\Archives\\B'])
        self.assertIn('[attrib:common]\r\nfolder = Mod\\DataAttrib\r\narchive.01 = Mod\\Archives\\A\r\narchive.02 = Mod\\Archives\\B\r\narchive.03 = WW2\\Archives\\AttribArchive\r\n\r\n[data:common:01]', text)

    def test_a_section_without_archives_gets_them_and_the_others_stay(self):
        text = archives.name_in_module(MODULE, 'data:common:01', ['Mod\\Archives\\D'])
        self.assertEqual(text, MODULE.replace('folder = Mod\\Data\r\n\r\n', 'folder = Mod\\Data\r\narchive.01 = Mod\\Archives\\D\r\n\r\n'))

    def test_a_section_that_is_not_there_is_an_error(self):
        with self.assertRaisesRegex(archives.ArchiveError, 'data:common:09'):
            archives.name_in_module(MODULE, 'data:common:09', ['x'])


@unittest.skipUnless(archives.PACKER.is_file(), "the game's Archive.exe is not installed")
class PackTests(Tree):
    GENERATED = ['Mod/Data/art/ui/loading.rgt']

    def test_the_payload_holds_archives_and_what_stays_loose(self):
        summary = archives.pack(self.payload, 'Mod', SETTINGS, self.GENERATED)

        self.assertEqual(summary, {'archives': ['HFAttrib', 'HFArt', 'HFData', 'Maps/town', 'Maps/town_night'], 'packed_files': 8})
        self.assertEqual(self.loose(self.payload), ['Data/art/ui/loading.rgt', 'Locale/English/Mod.ucs'])
        self.assertFalse((self.payload / 'Mod/DataAttrib').exists())  # no empty folder is left
        made = Sga(self.payload / 'Mod/Archives/Maps/town_night.sga')
        self.assertEqual({path: made.read(entry) for path, entry in made.index.items()},
                         {name.removeprefix('Data/'): FILES[name] for name in FILES if 'town_night' in name})
        self.assertEqual(Sga(self.payload / 'Mod/Archives/HFAttrib.sga').entries[0]['path'], 'attrib/abilities/one.rgd')
        module = (self.payload / 'Mod.module').read_bytes().decode('ascii')
        self.assertIn('archive.01 = Mod\\Archives\\HFArt\r\narchive.02 = Mod\\Archives\\HFData\r\narchive.03 = Mod\\Archives\\Maps\\town\r\narchive.04 = Mod\\Archives\\Maps\\town_night\r\n', module)

    def test_the_same_files_make_the_same_archives(self):
        # Otherwise an update would load every archive anew, 450 MB of unchanged art among them.
        second = self.make_payload('second')
        for payload in (self.payload, second):
            archives.pack(payload, 'Mod', SETTINGS, self.GENERATED)
        for path in (self.payload / 'Mod/Archives').rglob('*.sga'):
            self.assertEqual(path.read_bytes(), (second / path.relative_to(self.payload)).read_bytes(), path.name)

    def test_a_payload_deep_in_the_folders_is_packed_too(self):
        # Archive.exe ends with -3 at a path of more than 259 characters; the mod's own names have up to 147.
        deep = self.root / ('d' * 60) / ('e' * 60) / ('f' * 60)
        deep.mkdir(parents=True)
        payload = self.make_payload(deep.relative_to(self.root) / 'payload')
        self.assertGreater(len(str(payload / 'Mod/DataAttrib/attrib/abilities/one.rgd')), 259)
        self.assertEqual(archives.pack(payload, 'Mod', SETTINGS, self.GENERATED)['packed_files'], 8)

    def test_an_archive_that_holds_something_else_stops_the_release(self):
        def tampering(command):
            (self.payload / 'Mod/Data/scar/one.scar').write_bytes(b'before')
            done = archives.run_packer(command)
            (self.payload / 'Mod/Data/scar/one.scar').write_bytes(b'after')
            return done
        archive = archives.Archive('HFData', 'data:common:01', 'Data', 'data', ['scar/one.scar'])
        with self.assertRaisesRegex(archives.ArchiveError, 'HFData does not hold what it should: scar/one.scar differs'):
            archives.make(archive, self.payload / 'Mod', self.root / 'x.sga', tampering)

    def test_a_packer_that_fails_stops_the_release_and_leaves_no_way_into_the_payload(self):
        shown = []

        def failing(command):
            shown.append(Path(command[-1]))
            return subprocess.CompletedProcess(command, 0xFFFFFFFD, '', '')
        with self.assertRaisesRegex(archives.ArchiveError, 'Archive.exe failed'):
            archives.pack(self.payload, 'Mod', SETTINGS, self.GENERATED, failing)
        self.assertFalse(any(path.exists() for path in shown))
        self.assertEqual(self.loose(self.payload), sorted(FILES))  # the files are still there


if __name__ == '__main__':
    unittest.main()
