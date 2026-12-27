"""The installed mod and the repository in its folder are told apart."""
from pathlib import Path
import tempfile
import unittest

from kit import SCRIPTS
import places


class PlacesTests(unittest.TestCase):
    def test_the_repository_stands_two_folders_under_the_game(self):
        self.assertEqual(places.KIT, SCRIPTS.parent)
        self.assertEqual(places.MOD.name, 'Hedgefire')

    def test_the_repository_in_the_mod_folder_is_not_part_of_the_mod(self):
        with tempfile.TemporaryDirectory() as folder:
            mod = Path(folder) / 'Hedgefire'
            for name in ('Data/a.txt', 'Credits.txt', 'Source/.git/HEAD', 'Source/mod/Hedgefire/Data/a.txt', 'Ops/Data/b.txt'):
                (mod / name).parent.mkdir(parents=True, exist_ok=True)
                (mod / name).write_text('x', encoding='utf-8')
            self.assertEqual([path.relative_to(mod).as_posix() for path in places.installed_files(mod)], ['Credits.txt', 'Data/a.txt', 'Ops/Data/b.txt'])
            self.assertEqual(places.installed_files(mod / 'nothing'), [])


if __name__ == '__main__':
    unittest.main()
