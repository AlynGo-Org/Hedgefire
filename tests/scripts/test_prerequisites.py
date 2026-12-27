"""Offline checks for what ships with the launcher for network play."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import kit
import prerequisites
from content import sha256


class PrerequisiteTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.cache = self.root / 'downloads'
        self.cache.mkdir()
        self.payload = self.root / 'payload'
        self.entries = []
        for name in ['rustdesk-example.exe', 'RustDesk-LICENCE']:
            path = self.cache / name
            path.write_bytes(b'checked contents')
            self.entries.append(dict(name=name, url='https://example.invalid/' + name, sha256=sha256(path)))

    def test_only_the_installer_is_in_the_manifest_and_the_licence_names_the_source(self):
        prerequisites.stage(self.entries, self.payload, self.cache)
        self.assertEqual(list(self.payload.rglob('*.*')), [self.payload/'prerequisites'/'rustdesk-example.exe'])
        text = (self.root/'licenses'/'RustDesk.txt').read_text(encoding='utf-8')
        self.assertIn('checked contents', text)
        self.assertIn('https://github.com/rustdesk/rustdesk', text)

    def test_untrusted_downloads_are_never_staged(self):
        (self.cache / self.entries[0]['name']).write_bytes(b'damaged')
        with patch.object(prerequisites, 'download', side_effect=lambda url, path: path.write_bytes(b'not the installer')):
            with self.assertRaisesRegex(ValueError, 'SHA-256'):
                prerequisites.stage(self.entries, self.payload, self.cache)
        self.assertFalse(any(self.payload.rglob('*.exe')))

    def test_names_must_not_leave_the_cache(self):
        self.entries[0]['name'] = '../other.exe'
        with self.assertRaises(ValueError):
            prerequisites.stage(self.entries, self.payload, self.cache)
