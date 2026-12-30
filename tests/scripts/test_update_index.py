"""Verify that the current release can reuse files from any earlier cached package."""
import base64
import hashlib
import io
from pathlib import Path
import tempfile
import unittest
import zipfile

import kit
import release_ci
from release_flow import read, write


class IndexTests(unittest.TestCase):
    def test_only_the_latest_package_is_needed(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            full = root / 'Hedgefire-1.3.0-full.nupkg'
            with zipfile.ZipFile(full, 'w', compression=zipfile.ZIP_DEFLATED) as z:
                z.writestr('lib/app/moved-art.sga', bytes(range(256)) * 100)
                z.writestr('lib/app/empty', b'')
                z.writestr('lib/app/current.scar', b'this release')
            (root / release_ci.SETUP).write_bytes(b'placeholder')
            asset = {'Version': '1.3.0', 'Type': 'Full', 'FileName': full.name, 'Size': full.stat().st_size,
                     'SHA256': hashlib.sha256(full.read_bytes()).hexdigest().upper()}
            write(root / 'releases.win.json', {'Assets': [asset]})
            release_ci.select_assets(root, '1.3.0', root / 'out')
            index = read(root / 'out' / (full.name + '.parts.json'))
            self.assertEqual(index['Sha256'].upper(), asset['SHA256'])
            self.assertEqual(len(index['Entries']), 3)
            source, rebuilt = full.read_bytes(), io.BytesIO()
            for entry in index['Entries']:
                rebuilt.write(base64.b64decode(entry['Header']))
                body = source[rebuilt.tell():rebuilt.tell() + entry['Size']]
                self.assertEqual(hashlib.sha256(body).hexdigest(), entry['Sha256'])
                rebuilt.write(body)
            rebuilt.write(base64.b64decode(index['Tail']))
            self.assertEqual(source, rebuilt.getvalue())


if __name__ == '__main__':
    unittest.main()
