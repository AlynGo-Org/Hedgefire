"""Tests for release_game.py: a game folder of its own for a release, made from a small stand-in for the game.

    python tests/scripts/run.py release_game
"""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import kit  # noqa: F401  (puts scripts/ on the path)
import release_game


class ReleaseGameTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix='release-game-test-')
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.game, self.payload, self.folder = self.root / 'game', self.root / 'payload', self.root / 'made'
        for path, text in {
            self.game / 'RelicCOH.exe': "Hedgefire's", self.game / 'RelicCOH.exe.original': "the player's own", self.game / 'WW2Mod.dll': 'dll',
            self.game / 'RelicCoH.module': 'stock', self.game / 'Hedgefire.module': 'deployed', self.game / 'Blitzkrieg.module': 'another mod',
            self.game / 'AGENTS.md': 'ours', self.game / 'WW2/Archives/WW2Data.sga': 'stock archive', self.game / 'CoH/Engine/Locale/English/a.ucs': 'texts',
            self.game / 'CoH/DataPreview/Attrib/a.rgd': "this PC's own", self.game / 'Blitzkrieg/Archives/BKArt.sga': 'another mod', self.game / 'Hedgefire/Data/a.scar': 'deployed',
            self.game / 'WW2/Maps/6p_town.sga': 'a community map', self.game / 'WW2/Data/scenarios/mp/6p_town.sga': 'and once more',
            self.payload / 'Hedgefire.module': 'packed', self.payload / 'payload-manifest.json': '{}', self.payload / 'prerequisites/tool.exe': "the launcher's",
            self.payload / 'patches/Game.json': json.dumps({'target': 'RelicCOH.exe', 'base': 'RelicCOH.exe'}), self.payload / 'patches/Module.json': json.dumps({'target': 'Hedgefire/HedgefireMod.dll', 'base': 'WW2Mod.dll'}),
            self.payload / 'Hedgefire/Archives/HFData.sga': 'archive',
        }.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding='utf-8')
        for target, value in ((release_game, {'GAME': self.game, 'MOD': self.game / 'Hedgefire'}),):
            patcher = patch.multiple(target, **value)
            patcher.start()
            self.addCleanup(patcher.stop)
        self.start(patch.object(release_game.game_patch, 'apply', lambda one, data: data + b' with our changes'))
        self.pictures = self.start(patch.object(release_game.branding, 'apply_selection'))
        self.texts = self.start(patch.object(release_game.title_localization, 'prepare', return_value=None))

    def start(self, patcher):
        self.addCleanup(patcher.stop)
        return patcher.start()

    def test_release_evidence_comes_from_the_launchers_own_sync(self):
        executable = self.payload.parent / 'Hedgefire.exe'
        executable.touch()
        def sync(command, **_):
            self.assertEqual(command[:3], [str(executable), '--headless', 'sync'])
            self.assertEqual(command[4], str(self.folder))
            self.assertFalse((self.folder / 'Hedgefire').exists())
            self.assertFalse((self.folder / 'WW2/Maps').exists())
            self.assertFalse((self.folder / 'WW2/Data').exists())
            Path(command[-1]).write_text('{"status":"ok","version":"1.1.0","made":2}', encoding='utf-8')
            return type('Completed', (), {'returncode': 0})()
        with patch.object(release_game.subprocess, 'run', side_effect=sync):
            release_game.from_launcher(self.folder, self.payload, 'the-hash')
        marker = json.loads((self.folder / release_game.MARKER).read_text(encoding='utf-8'))
        self.assertEqual((marker['version'], marker['payload_digest']), ('1.1.0', 'the-hash'))
        self.pictures.assert_called_once()

    def test_failed_install_keeps_no_digest(self):
        with self.assertRaises(release_game.GameError):
            release_game.from_launcher(self.folder, self.payload, 'the-hash')
        self.assertNotIn('payload_digest', json.loads((self.folder / release_game.MARKER).read_text(encoding='utf-8')))

    def files(self):
        return {path.relative_to(self.folder).as_posix(): path.read_text(encoding='utf-8') for path in self.folder.rglob('*') if path.is_file()}

    def test_it_holds_the_stock_game_and_the_release_alone(self):
        release_game.make(self.folder, self.payload)
        files = self.files()
        self.assertIn(str(self.payload).replace('\\', '\\\\'), files.pop(release_game.MARKER))
        self.assertEqual(files, {
            'RelicCOH.exe': "the player's own with our changes", 'RelicCOH.exe.original': "the player's own", 'WW2Mod.dll': 'dll', 'RelicCoH.module': 'stock',
            'Hedgefire/HedgefireMod.dll': 'dll with our changes',
            'WW2/Archives/WW2Data.sga': 'stock archive', 'CoH/Engine/Locale/English/a.ucs': 'texts',
            'Hedgefire.module': 'packed', 'Hedgefire/Archives/HFData.sga': 'archive'})
        self.assertEqual(self.pictures.call_args.args[0], self.folder / 'Hedgefire')
        self.assertEqual(self.texts.call_args.args, (self.folder, self.folder / 'Hedgefire'))

    def test_community_maps_come_along_only_when_asked_for(self):
        release_game.make(self.folder, self.payload, community_maps=True)
        self.assertIn('WW2/Maps/6p_town.sga', self.files())

    def test_a_game_in_another_language_has_no_english_file(self):
        (self.game / 'WW2/Archives/WW2Locale-English.sga').write_text('names', encoding='utf-8')
        (self.game / 'CoH/Engine/Locale/English/a.ucs').rename(self.game / 'CoH/Engine/Locale/English/RelicCoH.English.ucs')
        (self.payload / 'Hedgefire/Locale/English').mkdir(parents=True)
        (self.payload / 'Hedgefire/Locale/English/Hedgefire.ucs').write_text("the mod's", encoding='utf-8')
        release_game.make(self.folder, self.payload, 'German')
        files = self.files()
        self.assertEqual([name for name in files if 'English' in name], ['Hedgefire/Locale/English/Hedgefire.ucs'])
        self.assertEqual((files['WW2/Archives/WW2Locale-German.sga'], files['CoH/Engine/Locale/German/RelicCoH.German.ucs']), ('names', 'texts'))
        self.assertEqual(files['Locale.ini'], '[locale]\nlang=German\n')
        self.assertTrue((self.game / 'WW2/Archives/WW2Locale-English.sga').is_file())  # the game's own keeps its name

    def test_without_a_payload_it_is_a_players_folder_before_the_first_sync(self):
        release_game.make(self.folder)
        files = self.files()
        self.assertEqual(files['RelicCOH.exe'], "the player's own")
        self.assertFalse([name for name in files if 'Hedgefire' in name or name.endswith('.original')])
        self.pictures.assert_not_called()

    def test_removing_it_harms_nothing_of_the_games(self):
        release_game.make(self.folder, self.payload)
        release_game.make(self.folder, self.payload)  # made anew, over the first
        self.assertEqual((self.game / 'WW2/Archives/WW2Data.sga').read_text(encoding='utf-8'), 'stock archive')
        self.assertEqual((self.payload / 'Hedgefire/Archives/HFData.sga').read_text(encoding='utf-8'), 'archive')

    def test_a_folder_of_someone_elses_is_never_replaced(self):
        with self.assertRaisesRegex(release_game.GameError, 'nothing in it was touched'):
            release_game.make(self.game, self.payload)
        self.assertTrue((self.game / 'AGENTS.md').is_file())

    def test_a_folder_without_a_module_file_is_no_payload(self):
        (self.payload / 'Hedgefire.module').unlink()
        with self.assertRaisesRegex(release_game.GameError, 'no payload'):
            release_game.make(self.folder, self.payload)


if __name__ == '__main__':
    unittest.main()
