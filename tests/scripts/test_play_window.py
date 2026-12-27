"""Headless checks for play_window.py: the player's display settings come back, whatever happens."""
from pathlib import Path
import tempfile
import unittest

import kit  # noqa: F401  (puts scripts/ on the path)
import play_window


def configuration(width: int, height: int, sound: int = 57) -> bytes:
    settings = {'window': 0, 'prevheight': height, 'width': width, 'mastervolume': sound, 'height': height, 'prevwidth': width}
    blocks = ''.join(f'\t{{\r\n\t\tsetting = "{name}",\r\n\t\tvalue = {value},\r\n\t\tvalueType = 2,\r\n\t}},\r\n'
                     for name, value in settings.items())
    return f'configuration =  \r\n{{\r\n{blocks}}}\r\n'.encode()


class PlayWindowTests(unittest.TestCase):

    def setUp(self):
        folder = tempfile.TemporaryDirectory(prefix='play-window-test-')
        self.addCleanup(folder.cleanup)
        self.file = Path(folder.name) / 'configuration.lua'
        self.record = Path(folder.name) / 'runtime' / 'display-settings.json'
        self.file.write_bytes(configuration(2560, 1440))

    def scene(self):
        return play_window.PlayWindow(self.file, self.record, (2176, 1224))

    def test_the_window_is_smaller_than_the_screen(self):
        for screen in ((2560, 1440), (1920, 1080), (1366, 768)):
            width, height = play_window.window_size(*screen)
            self.assertLess(width, screen[0] * 0.9)
            self.assertLess(height, screen[1] * 0.9)
            self.assertGreater(width, screen[0] * 0.8)
            self.assertEqual((width % 8, height % 8), (0, 0))

    def test_a_scene_has_the_windows_size_and_the_player_gets_the_own_one_back(self):
        with self.scene():
            size = play_window.read_size(self.file)
            self.assertEqual((size['width'], size['height']), (2176, 1224))
        self.assertEqual(self.file.read_bytes(), configuration(2560, 1440), 'byte for byte')
        self.assertFalse(self.record.exists())

    def test_what_the_player_changed_in_the_scene_is_kept(self):
        with self.scene():
            self.file.write_bytes(configuration(2176, 1224, sound=12))  # the game writes the file on exit
        self.assertEqual(self.file.read_bytes(), configuration(2560, 1440, sound=12))

    def test_a_killed_scene_is_put_right_by_the_next_run(self):
        self.scene().__enter__()
        self.assertTrue(play_window.restore_size(self.file, self.record))
        self.assertEqual(self.file.read_bytes(), configuration(2560, 1440))
        self.assertFalse(play_window.restore_size(self.file, self.record), 'nothing left to restore')

    def test_a_scene_after_a_killed_one_still_knows_the_players_size(self):
        self.scene().__enter__()
        with self.scene():
            pass
        self.assertEqual(self.file.read_bytes(), configuration(2560, 1440))

    def test_a_file_without_a_size_is_refused_and_left_alone(self):
        self.file.write_bytes(b'configuration = {}\r\n')
        with self.assertRaisesRegex(RuntimeError, 'no window size'):
            self.scene().__enter__()
        self.assertEqual(self.file.read_bytes(), b'configuration = {}\r\n')
        self.assertFalse(self.record.exists())


if __name__ == '__main__':
    unittest.main()
