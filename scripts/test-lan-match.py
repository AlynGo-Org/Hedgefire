"""Checks of the harness's LAN match (lan_match.py) that need no game: `python -m unittest test-lan-match` from scripts."""
from pathlib import Path
import re
import tempfile
import unittest
from unittest.mock import Mock, patch

import lan_match

CONFIGURATION = b'{setting = "width", value = 2560}\n{setting = "height", value = 1440}\n'


class MatchFilesTests(unittest.TestCase):
    """What the match needs stands beside the game for the run only, and the player's own files are copied, not used."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        root = Path(folder.name)
        self.game, self.profile = root / 'game', root / 'profile'
        self.game.mkdir()
        (self.game / 'RelicCOH.exe').write_bytes(b'the game')
        for part, content in {'configuration.lua': CONFIGURATION, 'playercfg.lua': b'player', 'Cache/login_cache.bin': b'activation',
                              'LogFiles/warnings.txt': b'log', 'Savegames/one.sav': b'save', 'playback/temp.rec': b'recording'}.items():
            path = self.profile / part
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)
        self.root = root / 'temp' / 'hf-lan'
        for change in (patch.object(lan_match, 'GAME', self.game),
                       patch.object(lan_match, 'compile_c', side_effect=lambda _sources, output: output.write_bytes(b'shim')),
                       patch.object(lan_match.subprocess, 'run', side_effect=self.make_executable),
                       patch.object(lan_match.tempfile, 'gettempdir', return_value=str(self.root.parent))):
            change.start()
            self.addCleanup(change.stop)
        self.temporary = [self.game / name for name in ('localexec.lua', lan_match.LAN_TEST_EXECUTABLE, lan_match.SHIM)]

    @staticmethod
    def make_executable(command, check):
        Path(command[3]).write_bytes(b'copy of ' + Path(command[2]).read_bytes())

    def files(self):
        return lan_match.MatchFiles(self.profile, self.game / 'RelicCOH.exe')

    def test_files_exist_only_during_the_run(self):
        with self.files() as files:
            self.assertTrue(all(path.is_file() for path in self.temporary))
            self.assertEqual(self.temporary[1].read_bytes(), b'copy of the game')
            self.assertTrue(files.documents('host').is_dir() and files.documents('guest').is_dir())
        self.assertEqual([path.name for path in self.game.iterdir()], ['RelicCOH.exe'])
        self.assertFalse(self.root.exists())

    def test_files_are_removed_when_the_run_fails(self):
        with self.assertRaises(ZeroDivisionError), self.files():
            1 / 0
        self.assertEqual([path.name for path in self.game.iterdir()], ['RelicCOH.exe'])
        self.assertFalse(self.root.exists())

    def test_a_half_made_set_is_removed(self):
        with patch.object(lan_match, 'compile_c', side_effect=RuntimeError('did not compile')), self.assertRaises(RuntimeError):
            self.files().__enter__()
        self.assertEqual([path.name for path in self.game.iterdir()], ['RelicCOH.exe'])

    def test_a_foreign_bootstrap_is_refused_and_kept(self):
        self.temporary[0].write_text("-- the player's own", encoding='utf-8')
        with self.assertRaisesRegex(RuntimeError, 'belongs to someone else'):
            self.files().__enter__()
        self.assertEqual(self.temporary[0].read_text(encoding='utf-8'), "-- the player's own")

    def test_each_copy_has_the_settings_and_the_activation_and_nothing_else(self):
        with self.files() as files:
            for name in ('host', 'guest'):
                own = files.documents(name) / 'My Games' / 'Company of Heroes'
                found = {path.relative_to(own).as_posix() for path in own.rglob('*') if path.is_file()}
                self.assertEqual(found, {'configuration.lua', 'playercfg.lua', 'Cache/login_cache.bin',
                                         'Hedgefire/Data/scar/hedgefire_runtime/harness.scar', 'Hedgefire/Data/scar/hedgefire_runtime/case.scar'})
                self.assertIn(b'"width", value = 1280', (own / 'configuration.lua').read_bytes())
        self.assertEqual((self.profile / 'configuration.lua').read_bytes(), CONFIGURATION)

    def test_the_documents_path_leaves_room_for_the_engine(self):
        # A data path longer than 260 characters overflows a buffer of the stock engine; the longest path below the
        # documents folder met so far has about 180.
        with patch.object(lan_match.tempfile, 'gettempdir', return_value=r'C:\Users\AVeryLongUserName\AppData\Local\Temp'):
            self.assertLess(len(str(self.files().documents('guest'))), 70)


class PortTests(unittest.TestCase):
    def test_no_port_a_players_tunnel_may_hold(self):
        used = {int(value) for ports in (lan_match.HOST, lan_match.GUEST) for name, value in ports.items() if name != 'HF_LAN_PC'}
        used |= {int(ports['HF_LAN_DIAL']) + number for ports in (lan_match.HOST, lan_match.GUEST) for number in range(7)}
        self.assertEqual(used & {6112, *range(6121, 6128)}, set())
        self.assertEqual(len(used), 2 * 2 + 2 * 7, 'no port has two uses')

    def test_the_plain_match_has_two_pcs_on_one_network_and_no_tunnel(self):
        copies = [Mock(name='host'), Mock(name='guest')]
        with patch.object(lan_match, 'Copy', side_effect=copies) as started, patch.object(lan_match, 'Tunnel') as tunnel, \
             patch.object(lan_match.time, 'sleep'), patch.object(lan_match.Match, 'meet', side_effect=lan_match.Failed('far enough')):
            for copy in copies:
                copy.log.return_value, copy.logs = '', Path('no logs')
            result = lan_match.play('plain', None, Path('.'), 'L1', re.compile('sync error'))
        settings = [call.args[3] for call in started.call_args_list]
        self.assertEqual([one['HF_LAN_PC'] for one in settings], ['1', '2'])
        self.assertEqual(len({one['HF_LAN_UDP'] for one in settings}), 1, 'both games use one port, as on a real network')
        tunnel.assert_not_called()
        self.assertEqual((result['failure'], result['passed']), ('far enough', False))


class PaceTests(unittest.TestCase):
    def test_frames_a_second_from_the_clock_lines(self):
        clock = [(100 + second, 50 + second * 0.75) for second in range(60)]
        self.assertAlmostEqual(lan_match.pace(clock, 100), 6)
        self.assertAlmostEqual(lan_match.pace(clock, 130), 6)

    def test_a_match_that_stands_still_has_none(self):
        self.assertEqual(lan_match.pace([(100, 50)], 0), 0)
        self.assertEqual(lan_match.pace([], 0), 0)


class FakeCopy:
    name = 'host'

    def __init__(self, logs):
        self.logs = iter(logs)
        self.latest = ''

    def log(self, _kind='warnings'):
        self.latest = next(self.logs, self.latest)
        return self.latest

    def alive(self):
        pass

    def read_clock(self):
        pass


class StepTests(unittest.TestCase):
    def match(self, logs):
        copy = FakeCopy(logs)
        match = lan_match.Match([copy, copy])
        match.pause = lambda _seconds: None
        return match, copy

    def test_a_step_is_repeated_until_the_games_own_line_comes(self):
        match, copy = self.match(['', '', '', '12:00:01 starting LAN hosting'])
        acted = []
        found = match.until(copy, lan_match.HOSTING, 5, lambda: acted.append(1), every=0)
        self.assertEqual(found[0], 'starting LAN hosting')
        self.assertEqual(len(acted), 3)

    def test_a_step_that_never_comes_says_which(self):
        match, copy = self.match([''])
        with self.assertRaisesRegex(lan_match.Failed, "the host's log never said 'starting LAN hosting'"):
            match.until(copy, lan_match.HOSTING, 0.05)

    def test_the_guests_way_is_read_from_the_engines_line(self):
        line = 'Client accepted Peer 1 name=Trader routes = WINaddr:127.77.2.1:6112;'
        self.assertEqual(re.search(lan_match.JOINED, line)[1], '127.77.2.1')



class StonewallTests(unittest.TestCase):
    """The scene two machines play in Stonewall: its clicks go into the window of the copy that asked, and both must tell the same."""

    @staticmethod
    def copy(name, log):
        copy = object.__new__(lan_match.Copy)
        copy.name, copy.clicked, copy.clock = name, 0, []
        copy.scene_line = re.compile(r'Hedgefire-TEST\|L1\|((?:info|pass|fail|done|click)\|[^\r\n]*)')
        copy.clicks, copy.read_clock, copy.alive, copy.picture = [], lambda: None, lambda: None, lambda _tag: None
        copy.click = copy.clicks.append
        copy.log = lambda _kind='warnings': '\n'.join(f'(I) [11:22:33.4] Hedgefire-TEST|L1|{line}' for line in log)
        return copy

    def played(self, host, guest):
        copies = [self.copy('host', host), self.copy('guest', guest)]
        match = lan_match.Match(copies, stonewall=True)
        with patch.object(lan_match.time, 'sleep'), patch.object(lan_match, 'print', create=True):
            match.play_scene()
        return match, copies

    def test_a_click_is_posted_once_into_its_own_window(self):
        match, (host, guest) = self.played(['info|start', 'click|0.5,0.25', 'done|600'], ['info|start', 'done|600'])
        for copy in (host, guest):
            copy.do_clicks()
            copy.do_clicks()
        self.assertEqual((host.clicks, guest.clicks), ([(0.5, 0.25)], []))
        self.assertTrue(all(check['ok'] for check in match.checks), match.checks)

    def test_two_machines_that_tell_different_things_fail(self):
        match, _ = self.played(['info|start', 'info|enemies 5', 'done|600'], ['info|start', 'info|enemies 6', 'done|600'])
        self.assertEqual([check['name'] for check in match.checks if not check['ok']], ['both machines tell the same'])

    def test_a_failed_check_of_the_scene_fails_the_match(self):
        line = 'fail|the town is held|false'
        match, _ = self.played(['info|start', line, 'done|600'], ['info|start', line, 'done|600'])
        self.assertEqual([check['detail'] for check in match.checks if not check['ok']], [line, line])

    def left(self, host):
        copies = [self.copy('host', host), self.copy('guest', ['info|ready'])]
        closed = []
        copies[1].stop = lambda: closed.append('guest')
        def gone():
            if closed:
                raise lan_match.Failed('the closed game was looked at')
        copies[1].alive = gone
        match = lan_match.Match(copies, stonewall=True)
        with patch.object(lan_match.time, 'sleep'), patch.object(lan_match, 'print', create=True):
            match.play_leave()
        return match, closed

    def test_the_guests_game_is_closed_and_the_hosts_judged_alone(self):
        match, closed = self.left(['info|ready', 'pass|the mode buys for him|1', 'done|600'])
        self.assertEqual(closed, ['guest'])
        self.assertEqual([(check['name'], check['ok']) for check in match.checks], [("the scene in the host's game", True)])

    def test_a_teammate_nobody_buys_for_fails_the_match(self):
        match, _ = self.left(['info|ready', 'fail|the mode buys for him|0', 'done|600'])
        self.assertEqual([check['ok'] for check in match.checks], [False])


if __name__ == '__main__':
    unittest.main()
