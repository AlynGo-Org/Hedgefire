"""Tests for licences.py: the licence texts that go with the published launcher.

    cd scripts; python -m unittest test-licences
"""
import json
from pathlib import Path
import tempfile
import unittest

import kit  # noqa: F401  (puts scripts/ on the path)
import licences


class LicenceTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix='licences-test-')
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.cache, self.publish = self.root / 'cache', self.root / 'publish'
        self.package('Window', '1.0', licence='MIT', holder='Copyright 2020 © The Window Project')
        self.package('Window.Desktop', '1.0', licence='MIT', holder='Copyright 2020 © The Window Project')
        self.package('Lines', '2.0', licence='BSD-2-Clause', authors='A. Maker')
        self.package('Glass', '3.0', licence='LICENSE', files={'LICENSE': 'The words of the glass itself.', 'THIRD-PARTY-NOTICES.txt': 'Glass holds sand.'})
        self.package('Microsoft.NETCore.App.Runtime.win-x64', '10.0', licence='MIT', files={'LICENSE.TXT': 'The words of the runtime.'})
        self.ship({'Hedgefire/1.1.0': 'project', 'Window/1.0': 'package', 'Window.Desktop/1.0': 'package', 'Lines/2.0': 'package', 'Glass/3.0': 'package',
                   'runtimepack.Microsoft.NETCore.App.Runtime.win-x64/10.0': 'runtimepack'})

    def package(self, name, version, licence, holder=None, authors='Someone', files=None):
        folder = self.cache / name.lower() / version
        folder.mkdir(parents=True)
        line = f'<copyright>{holder}</copyright>' if holder else ''
        (folder / f'{name.lower()}.nuspec').write_text(f'<package><metadata><authors>{authors}</authors><license type="expression">{licence}</license>{line}</metadata></package>', encoding='utf-8')
        for file, words in (files or {}).items():
            (folder / file).write_text(words, encoding='utf-8')

    def ship(self, libraries):
        self.publish.mkdir(exist_ok=True)
        (self.publish / 'Hedgefire.deps.json').write_text(json.dumps({'libraries': {name: {'type': kind} for name, kind in libraries.items()}}), encoding='utf-8')

    def test_every_package_is_named_with_its_words(self):
        self.assertEqual(licences.write(self.publish, self.cache), 5)
        text = (self.publish / licences.TARGET).read_text(encoding='utf-8')
        self.assertIn('Window 1.0, Window.Desktop 1.0\nMIT\n', text)
        self.assertEqual(text.count('Copyright 2020 © The Window Project'), 1)
        self.assertIn('Copyright (c) A. Maker\n\nRedistribution and use', text)
        self.assertIn('Glass 3.0\nits own licence\n', text)
        self.assertIn('The words of the glass itself.', text)
        self.assertIn('Notices that come with Glass 3.0', text)
        self.assertIn('The words of the runtime.', text)
        self.assertNotIn('%COPYRIGHT%', text)

    def test_a_licence_nobody_has_looked_at_stops_the_release(self):
        self.package('Strange', '1.0', licence='Strange-1.0')
        self.ship({'Strange/1.0': 'package'})
        with self.assertRaisesRegex(licences.LicenceError, 'strange 1.0 is under "Strange-1.0"'):
            licences.write(self.publish, self.cache)

    def test_a_package_that_is_not_in_the_cache_stops_the_release(self):
        self.ship({'Gone/1.0': 'package'})
        with self.assertRaisesRegex(licences.LicenceError, 'not in the package cache'):
            licences.write(self.publish, self.cache)

    def test_a_folder_without_a_launcher_is_refused(self):
        with self.assertRaisesRegex(licences.LicenceError, 'published launcher'):
            licences.write(self.root, self.cache)


if __name__ == '__main__':
    unittest.main()
