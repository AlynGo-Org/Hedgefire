"""Checks of the harness's LAN match (lan_match.py) that need no game: `python -m unittest test-lan-match` from scripts."""
import json
from pathlib import Path
import re
import subprocess
import tempfile
import unittest
from unittest.mock import Mock, patch

import kit  # noqa: F401  (puts scripts/ on the path)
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

    def files(self, scene=None):
        return lan_match.MatchFiles(self.profile, self.game / 'RelicCOH.exe', scene)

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

    def test_a_guest_of_another_release_alone_has_one_script_more(self):
        with self.files('other-release') as files:
            has = [(files.documents(name) / 'My Games/Company of Heroes/Hedgefire/Data/scar' / lan_match.OTHER_SCRIPT).is_file() for name in ('host', 'guest')]
        self.assertEqual(has, [False, True])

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

    def test_held_ports_are_left_for_the_next_hundred(self):
        held = {20901, 20904, 21002}
        with patch.object(lan_match, 'is_free', side_effect=lambda _kind, _address, port: port not in held):
            moved = lan_match.on_free_ports([lan_match.HOST, lan_match.GUEST])
        self.assertEqual([(own['HF_LAN_PC'], own['HF_LAN_UDP'], own['HF_LAN_LISTEN'], own['HF_LAN_DIAL']) for own in moved],
                         [('1', '21101', '21102', '21110'), ('2', '21103', '21104', '21120')])
        with patch.object(lan_match, 'is_free', return_value=False), self.assertRaisesRegex(RuntimeError, 'held by another program'):
            lan_match.on_free_ports([lan_match.HOST])

    def test_no_later_hundred_reaches_a_players_port(self):
        self.assertLess(int(lan_match.GUEST['HF_LAN_DIAL']) + 100 * lan_match.PORT_BLOCKS + 7, 65536)
        self.assertGreater(int(lan_match.HOST['HF_LAN_UDP']), 6127)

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



class SceneTests(unittest.TestCase):
    """A scene two machines play: what it asks for goes into the window of the copy that asked, and both must tell the same."""

    @staticmethod
    def copy(name, log):
        copy = object.__new__(lan_match.Copy)
        copy.name, copy.answered, copy.clock = name, 0, []
        copy.scene_line = lan_match.scene_line('L1')
        copy.clicks, copy.pictures, copy.read_clock, copy.alive = [], [], lambda: None, lambda: None
        copy.click, copy.picture = copy.clicks.append, copy.pictures.append
        copy.log = lambda _kind='warnings': '\n'.join(f'(I) [11:22:33.4] Hedgefire-TEST|L1|{line}' for line in log)
        return copy

    def played(self, host, guest):
        copies = [self.copy('host', host), self.copy('guest', guest)]
        match = lan_match.Match(copies, 'whole')
        with patch.object(lan_match.time, 'sleep'), patch.object(lan_match, 'print', create=True):
            match.play_scene()
        return match, copies

    def test_a_click_is_posted_once_into_its_own_window(self):
        match, (host, guest) = self.played(['info|start', 'click|0.5,0.25', 'done|600'], ['info|start', 'done|600'])
        for copy in (host, guest):
            copy.do_requests()
            copy.do_requests()
        self.assertEqual((host.clicks, guest.clicks), ([(0.5, 0.25)], []))
        self.assertTrue(all(check['ok'] for check in match.checks), match.checks)

    def test_two_machines_that_tell_different_things_fail(self):
        match, _ = self.played(['info|start', 'info|enemies 5', 'done|600'], ['info|start', 'info|enemies 6', 'done|600'])
        self.assertEqual([check['name'] for check in match.checks if not check['ok']], ['both machines tell the same'])

    def test_two_games_that_part_end_the_run_at_once(self):
        copies = [self.copy(name, ['info|start']) for name in ('host', 'guest')]
        whole = copies[0].log
        copies[0].log = lambda kind='warnings': whole(kind) + '\nGAME -- simulation is out of sync, reporting station id = [1]'
        match = lan_match.Match(copies, 'whole')
        with patch.object(lan_match.time, 'sleep'), patch.object(lan_match, 'print', create=True), \
             self.assertRaisesRegex(lan_match.Failed, 'fell out of step'):
            match.play_scene()

    def test_a_failed_check_of_the_scene_fails_the_match(self):
        line = 'fail|the town is held|false'
        match, _ = self.played(['info|start', line, 'done|600'], ['info|start', line, 'done|600'])
        self.assertEqual([check['detail'] for check in match.checks if not check['ok']], [line, line])

    def test_a_picture_is_taken_once_of_its_own_window(self):
        _, (host, guest) = self.played(['info|start', 'capture|a page open', 'done|600'], ['info|start', 'done|600'])
        for copy in (host, guest):
            copy.do_requests()
            copy.do_requests()
        self.assertEqual((host.pictures.count('a-page-open'), guest.pictures.count('a-page-open')), (1, 0))

    def test_a_line_too_many_on_one_machine_fails_too(self):
        match, _ = self.played(['info|start', 'done|600'], ['info|start', 'done|600', 'fail|late|'])
        self.assertIn('nothing / fail|late|', [check['detail'] for check in match.checks if check['name'] == 'both machines tell the same'])

    def left(self, host):
        copies = [self.copy('host', host), self.copy('guest', ['info|ready'])]
        closed = []
        copies[1].stop = lambda: closed.append('guest')
        def gone():
            if closed:
                raise lan_match.Failed('the closed game was looked at')
        copies[1].alive = gone
        match = lan_match.Match(copies, 'leave')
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


class OptionsTests(unittest.TestCase):
    """The match of --options: the host sets the options by clicks, and his recording is kept once his game has closed by itself."""

    def setUp(self):
        self.layout = {row['widget']: tuple(row['arrow']) for row in lan_match.read_layout()['dropdowns']}
        self.options = json.loads((lan_match.KIT / 'config/game-options.json').read_text(encoding='utf-8'))

    def test_every_option_is_set_to_something_else_than_its_default(self):
        ticker, *others = lan_match.CHOICES.items()
        self.assertEqual([widget for widget, _ in others], [f'cboOption{3 + i}' for i in range(len(self.options['options']))])
        for (widget, item), option in zip(others, self.options['options'], strict=True):
            self.assertIn(widget, self.layout)
            self.assertNotEqual(item - 1, option['default'], option['id'])
            self.assertLessEqual(item, len(option['values']), option['id'])
        self.assertEqual(ticker[0], 'cboOption2')
        self.assertNotEqual(ticker[1] - 1, self.options['ticker']['default'])

    def test_the_case_waits_for_what_the_lobby_is_told(self):
        ticker, *others = lan_match.CHOICES.values()
        names = ('popcap', 'income', 'infantry only', 'reserves', 'commanders')
        chosen = ', '.join(f'{name} {item - 1}' for name, item in zip(names, others, strict=True)) + f", ticker {self.options['ticker']['points'][ticker - 1]}"
        case = (lan_match.RUNTIME / f"{lan_match.SCENES['options']}.scar").read_text(encoding='utf-8')
        self.assertIn(f'local CHOSEN = "{chosen}"\n', case)

    def test_the_host_alone_clicks_a_dropdown_and_its_item(self):
        host, guest = SceneTests.copy('host', []), SceneTests.copy('guest', [])
        match = lan_match.Match([host, guest], 'options')
        with patch.object(lan_match.time, 'sleep'), patch.object(lan_match, 'print', create=True), patch.object(match, 'pause'):
            match.choose_options()
        self.assertEqual(guest.clicks, [])
        self.assertEqual(host.clicks[:2], [self.layout['cboOption2'], lan_match.choose_point(self.layout['cboOption2'], 3)])
        self.assertEqual(len(host.clicks), 2 * len(lan_match.CHOICES))
        self.assertEqual((host.pictures, guest.pictures), (['options'], ['options']), 'what each of the two sees of them')

    def played(self, host, guest, ends=True):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            copies = [SceneTests.copy('host', host), SceneTests.copy('guest', guest)]
            for copy in copies:
                copy.logs, copy.run_dir = root / copy.name / 'LogFiles', root
                copy.process = Mock(poll=Mock(return_value=3 if ends else None))
            (root / 'host/playback').mkdir(parents=True)
            (root / 'host/playback/temp.rec').write_bytes(b'the match')
            match = lan_match.Match(copies, 'options')
            with patch.object(lan_match.time, 'sleep'), patch.object(lan_match, 'print', create=True), patch.object(lan_match, 'CLOSE_SECONDS', 0.05):
                match.play_options()
            return match, (root / lan_match.RECORDING).read_bytes()

    def test_the_hosts_recording_is_kept(self):
        lines = ['info|harness loaded', 'pass|a page stays open|', 'done|checks=1']
        match, recording = self.played(lines, lines)
        self.assertEqual(recording, b'the match')
        self.assertTrue(all(check['ok'] for check in match.checks), match.checks)

    def test_a_host_that_does_not_close_has_no_whole_recording(self):
        with self.assertRaisesRegex(lan_match.Failed, 'did not close'):
            self.played(['done|1'], ['done|1'], ends=False)


class StopTests(unittest.TestCase):
    def test_a_game_that_is_slow_to_end_does_not_leave_the_other_open(self):
        copies = []
        for _ in range(2):
            copy = lan_match.Copy.__new__(lan_match.Copy)
            copy.process, copy.picture = Mock(poll=Mock(return_value=None)), Mock()
            copies.append(copy)
        host, guest = copies
        host.process.wait.side_effect = subprocess.TimeoutExpired('host', 1)
        with (patch.object(lan_match, 'Copy', side_effect=copies), patch.object(lan_match, 'on_free_ports', return_value=[{}, {}]),
              patch.object(lan_match, 'Match', side_effect=lan_match.Failed('the match ended')), patch.object(lan_match.time, 'sleep'),
              self.assertRaises(subprocess.TimeoutExpired)):
            lan_match.play('plain', Mock(), Path('run'), 'token', re.compile('x'))
        host.process.kill.assert_called_once_with()
        guest.process.kill.assert_called_once_with()


class OtherReleaseTests(unittest.TestCase):
    """--other-release passes only when the two games have different fingerprints and the guest is not in."""

    @staticmethod
    def line(fingerprint):
        return f'03:06:25.14   CRC & Version Info : 0000025c:{fingerprint}:ec3c9e0d hedgefire:604:hedgefire\\hedgefiremod.dll 1'

    def judged(self, host, guest):
        copies = [SceneTests.copy('host', []), SceneTests.copy('guest', [])]
        for copy, text in zip(copies, (host, guest), strict=True):
            copy.log = lambda _kind='warnings', text=text: text
        match = lan_match.Match(copies, 'other-release')
        with patch.object(lan_match.time, 'sleep'), patch.object(lan_match, 'print', create=True), patch.object(match, 'host_a_game'), \
             patch.object(match, 'pause'), patch.object(lan_match, 'JOIN_SECONDS', 0.05):
            match.turn_away()
        return [check['ok'] for check in match.checks]

    def test_another_fingerprint_and_nobody_in_passes(self):
        self.assertEqual(self.judged(self.line('8c4a5224'), self.line('75a2d121')), [True, True])

    def test_a_guest_who_gets_in_fails(self):
        joined = 'Client accepted Peer 1 name=Trader routes = WINaddr:127.0.0.2:20901;'
        self.assertEqual(self.judged(self.line('b3f49f94'), self.line('b3f49f94') + '\n' + joined), [False, False])

    def test_a_guest_who_is_out_for_another_reason_fails(self):
        self.assertEqual(self.judged(self.line('b3f49f94'), self.line('b3f49f94')), [False, True])
        self.assertEqual(self.judged(self.line('b3f49f94'), 'the game never came so far'), [False, True])


if __name__ == '__main__':
    unittest.main()
