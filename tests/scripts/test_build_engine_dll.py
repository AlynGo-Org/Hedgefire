# Runs with the engine tools (pefile, keystone).
"""Tests of scripts/build-engine-dll.py. Run from scripts with the engine environment:
    ..\\tools\\engine-venv\\Scripts\\python -m unittest test-build-engine-dll
They need the installed game's WW2Mod.dll (skipped without it)."""
import importlib.util
import json
import re
import struct
import unittest
from pathlib import Path

import pefile

from kit import SCRIPTS
from places import GAME, KIT, SOURCE
import pe_patch
from sga import Sga

HERE = SCRIPTS
spec = importlib.util.spec_from_file_location('build_engine_dll', HERE / 'build-engine-dll.py')
build_engine_dll = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build_engine_dll)
CONFIG = json.loads((KIT / 'config/engine-patch.json').read_text(encoding='utf-8'))
STOCK = GAME / CONFIG['stock']['file']
BASE = 0x10000000


@unittest.skipUnless(STOCK.exists(), 'the installed WW2Mod.dll is needed')
class EngineBuildTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stock = STOCK.read_bytes()
        cls.output, cls.report = build_engine_dll.build(cls.stock, CONFIG)
        cls.pe = pefile.PE(data=cls.output)
        cls.stock_pe = pefile.PE(data=cls.stock, fast_load=True)
        cls.cave = BASE + cls.stock_pe.OPTIONAL_HEADER.SizeOfImage
        cls.routines = {r['name']: r for r in cls.report['routines']}
        cls.sections = {s.Name.rstrip(b'\0').decode(): s for s in cls.pe.sections}
        cls.symbols = {name: int(va, 16) for name, va in cls.report['symbols'].items()}
        cls.relocated = {BASE + e.rva for b in cls.pe.DIRECTORY_ENTRY_BASERELOC for e in b.entries if e.type}
        cls.stock_pe.parse_data_directories(directories=[pefile.DIRECTORY_ENTRY[f'IMAGE_DIRECTORY_ENTRY_{name}'] for name in ('BASERELOC', 'IMPORT')])
        cls.imported = {one.address: one.name for entry in cls.stock_pe.DIRECTORY_ENTRY_IMPORT for one in entry.imports}
        cls.options = json.loads((KIT / CONFIG['options']['settings']).read_text(encoding='utf-8'))

    def offset(self, va):
        return self.pe.get_offset_from_rva(va - BASE)

    def routine_bytes(self, name):
        routine = self.routines[name]
        at = self.offset(int(routine['va'], 16))
        return self.output[at:at + routine['bytes']]

    def test_refuses_another_module(self):
        changed = bytearray(self.stock)
        changed[-1] ^= 0xFF
        with self.assertRaisesRegex(ValueError, 'SHA-256'):
            build_engine_dll.build(bytes(changed), CONFIG)

    def test_refuses_unexpected_stock_bytes(self):
        config = json.loads(json.dumps(CONFIG))
        config['sites'][0]['stock'] = '0F85D7000001'
        with self.assertRaisesRegex(ValueError, '0x101D06A8'):
            build_engine_dll.build(self.stock, config)

    def test_camera_letters_have_free_alt_combinations_and_leave_pings_alone(self):
        source = GAME / 'WW2/Archives/WW2Data.sga'
        if not source.is_file():
            self.skipTest('the installed key defaults are needed')
        archive = Sga(source)
        defaults = archive.read(archive.index['game/keydefaults.lua']).decode('latin-1')
        assignments = re.findall(r'(?m)^\s*(\w+)\s*=\s*"([^"]+)"', defaults)
        keys = [key for _, key in assignments]
        self.assertEqual({key: keys.count(key) for key in 'WASD'}, {'W': 16, 'A': 16, 'S': 41, 'D': 21})
        self.assertFalse({'alt+' + key for key in 'wasd'}.intersection(key.lower() for key in keys))
        self.assertIn(('ping_attack', 'Control+A'), assignments)
        self.assertIn(('ping_defend', 'Control+D'), assignments)
        code = self.routine_bytes('camera_orders')
        self.assertTrue(code.startswith(bytes.fromhex('83380175')), 'only a one-key binding')
        self.assertCountEqual(re.findall(rb'\x83\xF9(.)', code), [bytes([ord(key)]) for key in 'WASD'])
        self.assertIn(bytes.fromhex('894808C7400486000000C70002000000'), code,
                      'the original letter follows Alt in a two-key combination')

    def test_every_site_branches_to_its_routine(self):
        for site in CONFIG['sites']:
            va, size = int(site['va'], 16), len(bytes.fromhex(site['stock']))
            at = self.offset(va)
            target = int(self.routines[site['to']]['va'], 16)
            if site['branch'] in ('jne', 'ja'):
                opcode = b'\x0F\x85' if site['branch'] == 'jne' else b'\x0F\x87'
                self.assertEqual(self.output[at:at + 2], opcode, site['va'])
                self.assertEqual(va + 6 + struct.unpack('<i', self.output[at + 2:at + 6])[0], target, site['va'])
                length = 6
            else:
                self.assertEqual(self.output[at], {'jmp': 0xE9, 'call': 0xE8}[site['branch']], site['va'])
                self.assertEqual(va + 5 + struct.unpack('<i', self.output[at + 1:at + 5])[0], target, site['va'])
                length = 5
            self.assertEqual(self.output[at + length:at + size], b'\x90' * (size - length), site['va'])

    def test_byte_sites_replace_their_instruction(self):
        for site in CONFIG['byte_sites']:
            at, new = self.offset(int(site['va'], 16)), bytes.fromhex(site['bytes'])
            self.assertEqual(self.output[at:at + len(new)], new, site['va'])

    def test_refuses_a_byte_site_of_another_length(self):
        config = json.loads(json.dumps(CONFIG))
        config['byte_sites'][0]['bytes'] = '90'
        with self.assertRaisesRegex(ValueError, '0x10187FD3'):
            build_engine_dll.build(self.stock, config)

    def test_routines_stand_at_their_offsets_in_the_new_section(self):
        self.assertEqual(int(self.routines['seat']['va'], 16), self.cave)
        for name, routine in self.routines.items():
            self.assertGreaterEqual(int(routine['va'], 16), self.cave, name)
            self.assertLessEqual(int(routine['va'], 16) + routine['bytes'], self.cave + int(CONFIG['section']['virtual_size'], 16), name)

    def test_anchors_point_after_a_call_to_the_next_instruction(self):
        for name, routine in self.routines.items():
            if routine['anchor'] is None:
                continue
            code = self.routine_bytes(name)
            anchor = routine['anchor']
            self.assertEqual(code[anchor - 5:anchor], b'\xE8\x00\x00\x00\x00', name)
            if routine['register'] != 'stack':
                pop = 0x58 + pe_patch.REGISTERS[routine['register']]
                self.assertEqual(code[anchor], pop, f"{name}: pop {routine['register']} at the anchor")

    def test_new_sections(self):
        names = [s.Name.rstrip(b'\0') for s in self.pe.sections]
        self.assertEqual(names[len(self.stock_pe.sections):], [b'.hfcave', b'.hfdata', b'.hfreloc'])
        cave, data, reloc = (self.sections[n] for n in ('.hfcave', '.hfdata', '.hfreloc'))
        self.assertEqual(cave.VirtualAddress, self.stock_pe.OPTIONAL_HEADER.SizeOfImage)
        self.assertEqual(cave.Characteristics, 0x60000020)
        self.assertEqual(data.VirtualAddress, cave.VirtualAddress + int(CONFIG['section']['virtual_size'], 16))
        self.assertEqual(data.Characteristics, 0xC0000040, 'read/write initialized data')
        self.assertEqual(reloc.VirtualAddress, data.VirtualAddress + 0x1000)
        self.assertEqual(reloc.Characteristics, 0x42000040)
        self.assertEqual(self.pe.OPTIONAL_HEADER.SizeOfImage, reloc.VirtualAddress + (reloc.Misc_VirtualSize + 0xFFF) // 0x1000 * 0x1000)

    def test_signature_removed_and_checksum_valid(self):
        security = self.pe.OPTIONAL_HEADER.DATA_DIRECTORY[pefile.DIRECTORY_ENTRY['IMAGE_DIRECTORY_ENTRY_SECURITY']]
        self.assertEqual((security.VirtualAddress, security.Size), (0, 0))
        self.assertTrue(self.pe.verify_checksum())

    def test_no_relocation_in_changed_bytes(self):
        changed = [(int(s['va'], 16), len(bytes.fromhex(s['stock']))) for s in CONFIG['sites'] + CONFIG['imm_sites'] + CONFIG['byte_sites']]
        for block in self.pe.DIRECTORY_ENTRY_BASERELOC:
            for entry in block.entries:
                if not entry.type:
                    continue
                va = BASE + entry.rva
                for start, size in changed:
                    self.assertFalse(start - 3 <= va < start + size, f'relocation at {va:08X} overlaps {start:08X}')

    def test_routines_hold_no_absolute_import_or_data_address(self):
        section = self.sections['.hfcave']
        code = self.output[section.PointerToRawData:section.PointerToRawData + section.SizeOfRawData]
        for slot in CONFIG['imports'].values():
            self.assertNotIn(struct.pack('<I', int(slot, 16)), code)
        for name, va in self.symbols.items():
            self.assertNotIn(struct.pack('<I', va), code, name)

    def test_seat_routine_ends_with_the_replaced_instructions(self):
        hook = next(site for site in CONFIG['sites'] if site['to'] == 'seat')
        code = self.routine_bytes('seat')
        self.assertEqual(code[-13:-5], bytes.fromhex(hook['stock']))
        back = int(hook['va'], 16) + len(bytes.fromhex(hook['stock']))
        jump_at = int(self.routines['seat']['va'], 16) + self.routines['seat']['bytes'] - 5
        self.assertEqual(code[-5], 0xE9)
        self.assertEqual(jump_at + 5 + struct.unpack('<i', code[-4:])[0], back)

    def test_pointer_sites_point_at_their_routine_and_keep_their_relocation(self):
        relocated = {BASE + entry.rva for block in self.pe.DIRECTORY_ENTRY_BASERELOC for entry in block.entries if entry.type}
        for site in CONFIG['pointer_sites']:
            va = int(site['va'], 16)
            self.assertIn(va, relocated, f"{site['va']}: the loader must rebase the pointer with the image")
            at = self.offset(va)
            target = int(self.routines[site['to']]['va'], 16) if site['to'] in self.routines else self.symbols[site['to']]
            self.assertEqual(struct.unpack('<I', self.output[at:at + 4])[0], target, site['va'])

    def test_refuses_an_unexpected_pointer(self):
        config = json.loads(json.dumps(CONFIG))
        config['pointer_sites'][0]['stock'] = '0x102B19D1'
        with self.assertRaisesRegex(ValueError, '0x104ADD84'):
            build_engine_dll.build(self.stock, config)

    def test_retreat_state_lets_only_a_retreat_through(self):
        # mov eax, [esp + 4]; cmp dword ptr [eax], 63 (SCMD_Retreat): the command id is the first
        # field, as the move state's own filter reads it (0x102B9018).
        code = self.routine_bytes('retreat_command')
        self.assertEqual(code[:7], bytes.fromhex('8B442404' '83383F'))
        self.assertEqual(code.count(bytes.fromhex('C20800')), 2, 'both ways return as the stock filter does (ret 8)')

    def test_option_table_in_the_data_section(self):
        size, count = CONFIG['options']['entry_size'], CONFIG['options']['stock_count']
        stock_table = int(CONFIG['options']['stock_table'], 16)
        table = self.symbols['options']
        self.assertEqual(table, BASE + self.sections['.hfdata'].VirtualAddress)
        image, stock_image = self.pe.get_memory_mapped_image(), self.stock_pe.get_memory_mapped_image()
        ids, added = [], self.options['options'] + self.options['stonewall']
        for index in range(count + len(added)):
            fields = struct.unpack_from('<7I', image, table - BASE + index * size)
            ids.append(fields[0].to_bytes(4, 'big').decode('ascii'))
            values = list(struct.unpack_from(f'<{fields[4]}I', image, fields[6] - BASE))
            self.assertIn(table + index * size + 24, self.relocated, f'{ids[-1]}: its value list is rebased')
            if index < count:
                stock = struct.unpack_from('<7I', stock_image, stock_table - BASE + index * size)
                self.assertEqual(fields[:4], stock[:4], ids[-1])
                if ids[-1] != CONFIG['options']['ticker']:
                    self.assertEqual(values, list(struct.unpack_from(f'<{stock[4]}I', stock_image, stock[6] - BASE)), ids[-1])
            else:
                option = added[index - count]
                first = self.options['first_string_id']
                self.assertEqual(fields[1:6], (first + option['label'], first + option['help'], option['default'], len(option['values']), 0))
                self.assertEqual(values, [first + v for v in option['values']], ids[-1])
        self.assertEqual(ids, ['AIDF', 'RSST', 'LKTM', 'CHEA', 'SLOC', 'GSPD', 'VPTK', 'HFPC', 'HFIN', 'HFIO', 'HFRS', 'HFCM',
                               'SWWV', 'SWEN', 'SWST', 'SWNE', 'SWPR', 'SWIN', 'SWXI', 'SWEV'])

    def test_the_ticker_has_six_points_with_its_stock_default(self):
        ticker = next(o for o in self.report['options'] if o['id'] == 'VPTK')
        self.assertEqual((ticker['values'], ticker['default']), (6, 1))
        image = self.pe.get_memory_mapped_image()
        self.assertEqual(list(struct.unpack_from('<6f', image, self.symbols['tickers'] - BASE)), [250, 500, 750, 1000, 1250, 2500])

    def test_relocation_table_keeps_every_stock_entry_and_adds_the_lists(self):
        directory = self.pe.OPTIONAL_HEADER.DATA_DIRECTORY[pefile.DIRECTORY_ENTRY['IMAGE_DIRECTORY_ENTRY_BASERELOC']]
        self.assertEqual(directory.VirtualAddress, self.sections['.hfreloc'].VirtualAddress)
        stock = {BASE + e.rva for b in self.stock_pe.DIRECTORY_ENTRY_BASERELOC for e in b.entries if e.type}
        self.assertTrue(stock <= self.relocated)
        lists = {self.symbols['options'] + i * CONFIG['options']['entry_size'] + 24 for i in range(len(self.report['options']))}
        self.assertEqual(self.relocated - stock, lists)

    def test_displacement_sites_read_the_moved_table(self):
        for site in CONFIG['disp_sites']:
            va = int(site['va'], 16)
            at = self.offset(va)
            stock = bytes.fromhex(site['stock'])
            self.assertEqual(self.output[at:at + site['at']], stock[:site['at']], site['va'])
            self.assertEqual(struct.unpack_from('<I', self.output, at + site['at'])[0], self.symbols['options'] + site['field'], site['va'])
            self.assertIn(va + site['at'], self.relocated, f"{site['va']}: the address is rebased")

    def test_no_code_reads_the_stock_table(self):
        # Every relocated address in the code that pointed into the stock table now points into the
        # moved one; a reference left behind would read seven options.
        stock_table = int(CONFIG['options']['stock_table'], 16)
        end = stock_table + CONFIG['options']['stock_count'] * CONFIG['options']['entry_size']
        text = self.sections['.text']
        image = self.pe.get_memory_mapped_image()
        left = [f'{va:08X}' for va in sorted(self.relocated)
                if text.VirtualAddress <= va - BASE < text.VirtualAddress + text.Misc_VirtualSize
                and stock_table <= struct.unpack_from('<I', image, va - BASE)[0] < end]
        self.assertEqual(left, [])

    def test_immediate_sites_count_twenty_options(self):
        # The stock seven, Hedgefire's five and the Stonewall lobby's eight.
        self.assertEqual((len(self.options['options']), len(self.options['stonewall'])), (5, 8))
        numbers = {'option_count': 20, 'table_bytes': 20 * CONFIG['options']['entry_size']}
        for site in CONFIG['imm_sites']:
            at = self.offset(int(site['va'], 16))
            self.assertEqual(struct.unpack_from('<I', self.output, at + site['at'])[0], numbers[site['value']], site['va'])

    def test_getters_are_registered_with_their_names(self):
        image = self.pe.get_memory_mapped_image()
        for option in self.options['options'] + self.options['stonewall']:
            va = self.symbols[f"name_{option['id'].lower()}"]
            self.assertEqual(image[va - BASE:va - BASE + len(option['getter']) + 1], option['getter'].encode('ascii') + b'\0')
        self.assertEqual(len(self.calls_to('register_getters', 0x100203A0)), 5, 'one binding per getter')
        self.assertEqual(len(self.calls_to('register_stonewall', 0x100203A0)), 8, 'one binding per getter of the Stonewall lobby')

    def test_a_new_setup_holds_the_stonewall_defaults(self):
        # reset_stonewall writes each option's default into its value, which its getter reads.
        routine = self.routines['reset_stonewall']
        code, anchor = self.routine_bytes('reset_stonewall'), int(routine['va'], 16) + routine['anchor']
        written = {}
        for i in range(len(code) - 9):
            if code[i:i + 2] == b'\xC7\x80':  # mov dword ptr [eax + disp32], imm32
                written[anchor + struct.unpack_from('<i', code, i + 2)[0]] = struct.unpack_from('<I', code, i + 6)[0]
        self.assertEqual(written, {self.symbols[f"value_{option['id'].lower()}"]: option['default'] for option in self.options['stonewall']})
        for option in self.options['stonewall']:
            name = f"get_{option['id'].lower()}"
            getter, start = self.routine_bytes(name), int(self.routines[name]['va'], 16) + self.routines[name]['anchor']
            self.assertEqual(start + struct.unpack_from('<i', getter, getter.index(b'\xDB\x80') + 2)[0], self.symbols[f"value_{option['id'].lower()}"], name)

    def calls_to(self, name, target):
        """The offsets in routine `name` of a call rel32 to `target`."""
        code = self.routine_bytes(name)
        start = int(self.routines[name]['va'], 16)
        return [i for i in range(len(code) - 4) if code[i] == 0xE8 and start + i + 5 + struct.unpack_from('<i', code, i + 1)[0] == target]

    def test_retreat_target_hooks_the_engine_choice(self):
        # 0x10377E90 chooses a retreat's target (docs/smart-retreat.md, "Revision 2"); its first six
        # bytes (push ebp; mov ebp, esp; and esp, -8) branch to retreat_target, which runs them on the
        # stock path before going on at 0x10377E96.
        site = next(site for site in CONFIG['sites'] if site['to'] == 'retreat_target')
        self.assertEqual((site['va'], site['stock'], site['branch']), ('0x10377E90', '558BEC83E4F8', 'jmp'))
        code = self.routine_bytes('retreat_target')
        start = int(self.routines['retreat_target']['va'], 16)
        replaced = code.find(bytes.fromhex('558BEC83E4F8'))
        self.assertGreater(replaced, 0, 'the replaced instructions run on the stock path')
        self.assertEqual(code[replaced + 6], 0xE9)
        self.assertEqual(start + replaced + 11 + struct.unpack_from('<i', code, replaced + 7)[0], 0x10377E96)
        self.assertEqual(code.count(bytes.fromhex('C20800')), 1, 'the chosen point returns as the stock choice does (ret 8)')
        self.assertEqual(len(self.calls_to('retreat_target', 0x10379700)), 1, "the stock ally test decides a teammate's points")
        self.assertEqual(len(self.calls_to('retreat_target', 0x10012910)), 1, "the squad's retreat data, for the engineers")

    def import_calls(self, name, slot):
        """The offsets in routine `name` of a call through the import `slot`, reached relative to the
        routine's anchor register (call dword ptr [reg + disp32])."""
        routine = self.routines[name]
        code = self.routine_bytes(name)
        anchor = int(routine['va'], 16) + routine['anchor']
        return [i for i in range(len(code) - 5)
                if code[i] == 0xFF and code[i + 1] & 0xF8 == 0x90 and anchor + struct.unpack_from('<i', code, i + 2)[0] == slot]

    def test_retreat_target_is_the_point_itself(self):
        # The chosen point becomes the target as the stock choice sets its own (ConstTarget::Reset(const Entity *,
        # unsigned)): with its position, inside the building, squads of one or two men stopped half way at a gap in
        # a fence (probe_retreat_size, 2026-12-24; docs/smart-retreat.md, "Where a retreat ends").
        imports = CONFIG['imports']
        self.assertEqual(len(self.import_calls('retreat_target', int(imports['target_reset_entity'], 16))), 1)
        self.assertEqual(len(self.import_calls('retreat_target', int(imports['entity_position'], 16))), 1,
                         "the entity's position, for the distance alone")

    def test_retreat_to_a_point_ends_near_it(self):
        # The retreat state's entry calls the choice at 0x102B23E2; its move then ends 13 to 18 m short of the target,
        # or 3 to 8 m with the state's flag at +0xAC, which the stock sets for a position an order names (0x102B26EA).
        # The routine in the call's place sets that flag for a target the smart retreat's table gave.
        site = next(site for site in CONFIG['sites'] if site['to'] == 'retreat_enter')
        self.assertEqual((site['va'], site['stock'], site['branch']), ('0x102B23E2', 'E8A95A0C00', 'jmp'))
        code = self.routine_bytes('retreat_enter')
        start = int(self.routines['retreat_enter']['va'], 16)
        self.assertEqual(self.calls_to('retreat_enter', 0x10377E90), [0], 'the choice first, on the arguments the state pushed')
        self.assertEqual(code[-5], 0xE9)
        self.assertEqual(start + len(code) + struct.unpack_from('<i', code, len(code) - 4)[0], 0x102B23E7, 'then on with the state')
        self.assertEqual(code.count(bytes.fromhex('C687AC00000001')), 1, 'mov byte ptr [edi + 0xAC], 1')
        chosen = self.symbols['retreat_chosen']
        routine = self.routines['retreat_target']
        anchor = int(routine['va'], 16) + routine['anchor']
        target = self.routine_bytes('retreat_target')
        writes = [struct.unpack_from('<I', target, i + 6)[0] for i in range(len(target) - 9)
                  if target[i:i + 2] == bytes.fromhex('C785') and anchor + struct.unpack_from('<i', target, i + 2)[0] == chosen]
        self.assertEqual(writes, [0, 1], 'no point chosen at the start, one at the end')

    def test_retreat_point_functions_are_registered_with_their_names(self):
        image = self.pe.get_memory_mapped_image()
        for symbol, name in (('name_clear_retreat_points', 'Hedgefire_ClearRetreatPoints'), ('name_add_retreat_point', 'Hedgefire_AddRetreatPoint')):
            va = self.symbols[symbol]
            self.assertEqual(image[va - BASE:va - BASE + len(name) + 1], name.encode('ascii') + b'\0', symbol)
        # As the stock registers Player_ClearPopCapOverride (void f(Player *), binder 0x10028AA0) and
        # Entity_Kill (void f(Entity *), binder 0x1005EE40).
        self.assertEqual(len(self.calls_to('register_getters', 0x10028AA0)), 1)
        self.assertEqual(len(self.calls_to('register_getters', 0x1005EE40)), 1)
        for name in ('clear_retreat_points', 'add_retreat_point'):
            self.assertEqual(self.routine_bytes(name)[-3:], bytes.fromhex('C20400'), f'{name}: stdcall with one argument, as the stock functions')

    def test_retreat_table_in_the_data_section(self):
        capacity = CONFIG['retreat']['capacity']
        image = self.pe.get_memory_mapped_image()
        count, owner, points = (self.symbols[name] for name in ('retreat_count', 'retreat_owner', 'retreat_points'))
        self.assertEqual(image[count - BASE:count - BASE + 8], bytes(8), 'empty, no owner at the start')
        self.assertEqual(image[points - BASE:points - BASE + capacity * 8], bytes(capacity * 8))
        data = self.sections['.hfdata']
        self.assertLessEqual(points + capacity * 8, BASE + data.VirtualAddress + data.Misc_VirtualSize)

    def test_ability_press_is_registered_and_sends_as_a_click_does(self):
        # docs/menu-reset.md: Hedgefire_PressAbility(entity, ability, flag) builds the command the panel's
        # click builds and hands it to the interface's sender, which keep_sender notes when it is made.
        image = self.pe.get_memory_mapped_image()
        name, sender = self.symbols['name_press_ability'], self.symbols['sender']
        self.assertEqual(image[name - BASE:name - BASE + 23], b'Hedgefire_PressAbility\0')
        self.assertEqual(image[sender - BASE:sender - BASE + 4], bytes(4), 'no sender before a game')
        self.assertEqual(len(self.calls_to('register_getters', int(self.routines['bind_press_ability']['va'], 16))), 1)
        self.assertEqual(len(self.import_calls('press_ability', int(CONFIG['imports']['command_entity'], 16))), 1)
        self.assertEqual(len(self.calls_to('press_ability', 0x10048090)), 1, "the command's custom data, as the click's")
        code = self.routine_bytes('press_ability')
        self.assertEqual(code[-3:], bytes.fromhex('C21000'), 'stdcall: the entity, the ability by value (8 bytes), the flag')
        self.assertEqual(code.count(bytes.fromhex('FF92D0000000')), 1, "the sender's send, slot +0xD0")
        kept = self.routine_bytes('keep_sender')
        site = next(site for site in CONFIG['sites'] if site['to'] == 'keep_sender')
        self.assertIn(bytes.fromhex(site['stock']), kept, 'the replaced instructions run')

    def test_crews_weapons_go_to_free_men(self):
        # docs/squad-weapons.md, "Crews at their gun": the search for a weapon's holder passes over a gun
        # (TeamWeaponExt, 0x30) and a man serving one (TeamWeaponUserExt, 0x2F, its state at +0x14); a gun
        # that joins its crew's squad takes none; a serving man hands his back; a man who leaves takes one.
        entity_qi = int(CONFIG['imports']['entity_qi'], 16)
        search, joins = self.routine_bytes('free_man'), self.routine_bytes('member_joins')
        self.assertEqual(len(self.import_calls('free_man', entity_qi)), 2)
        self.assertIn(bytes.fromhex('6A30'), search, 'the gun')
        self.assertIn(bytes.fromhex('6A2F'), search, 'a man serving it')
        self.assertEqual(len(self.calls_to('free_man', 0x1030FE60)), 1, 'the replaced call runs for a free man')
        self.assertEqual(len(self.import_calls('member_joins', entity_qi)), 1)
        self.assertIn(bytes.fromhex('6A30'), joins)
        self.assertIn(bytes.fromhex('C20400'), joins, 'a gun: the stock return, nothing given')
        stock = {site['to']: bytes.fromhex(site['stock']) for site in CONFIG['sites']}
        self.assertIn(stock['member_joins'], joins, 'the replaced instructions run')
        self.assertIn(stock['crew_leaves'][4:], self.routine_bytes('crew_leaves'), "the state's clearing runs")
        self.assertEqual(len(self.calls_to('crew_tick', 0x10260030)), 1, 'a held weapon goes back to the squad')
        self.assertEqual(len(self.calls_to('crew_leaves', 0x1025F4C0)), 1, 'a waiting weapon is taken')

    # The units' voices (docs/unit-voices.md) --------------------------------------------------------

    def test_an_army_is_found_by_the_letter_of_its_voices(self):
        find = self.routine_bytes('army_of_letter')
        self.assertIn(bytes.fromhex('39B8FC060000'), find, 'cmp [eax + 6FCh], edi: race_path.speech_code of an army')
        self.assertEqual(find.count(b'\x6A\x06'), 2, 'the blueprints of kind 6, the armies: their number, and one of them')
        self.assertEqual({key: self.imported[int(CONFIG['imports'][key], 16)] for key in ('group_manager', 'group_count', 'group_at', 'squad_pbg')},
                         {'group_manager': b'?Instance@PropertyBagGroupManager@@SGAAV1@XZ',
                          'group_count': b'?GetGroupCount@PropertyBagGroupManager@@QBEII@Z',
                          'group_at': b'?GetGroup@PropertyBagGroupManager@@QBEPBVPropertyBagGroup@@II@Z',
                          'squad_pbg': b'?GetPropertyBagGroup@@YGPBVPropertyBagGroup@@PBVSquad@@@Z'})
        table = self.routine_bytes('voice_table')
        for letter, other in ('lc', 'cl', 'xp', 'px'):
            self.assertIn(b'\xB0' + other.encode() + b'\x80\xF9' + letter.encode(), table, f"{letter}: the side's other army is {other}")

    def test_a_code_loses_only_an_armys_letter(self):
        # The routine's own compares, played: which third letters it takes off (0x1014B290 knows codes of two letters).
        self.assertTrue(self.routine_bytes('voice_number').startswith(bytes.fromhex('81C140C30500')), 'the replaced add ecx, 5C340h')
        self.assertTrue(self.routine_bytes('squad_number').startswith(bytes.fromhex('8B96880A0000')), 'the replaced mov edx, [esi + A88h]')
        code, taken = self.routine_bytes('plain_code'), set()
        for third in range(256):
            edx, at, below = 0x6261 | third << 16, 0, False
            while code[at] != 0xC3:
                if code[at:at + 2] == b'\x81\xFA':  # cmp edx, n
                    below, at = edx < struct.unpack_from('<I', code, at + 2)[0], at + 6
                elif code[at] in (0x72, 0x73):  # jb, jae
                    jump = below == (code[at] == 0x72)
                    at += 2 + (struct.unpack_from('<b', code, at + 1)[0] if jump else 0)
                elif code[at:at + 6] == bytes.fromhex('81E2FFFF0000'):  # and edx, FFFFh
                    taken.add(chr(third)); edx, at = edx & 0xFFFF, at + 6
                else:
                    self.fail(f'an instruction the test does not know at +{at:#x}')
        self.assertEqual(taken, set('lcxp'))

    def test_the_voice_sites_keep_the_stock_way_for_a_unit_of_its_player(self):
        table, letter, folder = (self.routine_bytes(name) for name in ('voice_table', 'voice_letter', 'voice_folder'))
        self.assertTrue(table.endswith(bytes.fromhex('8B85F4010000C3')), "mov eax, [ebp + 1F4h]: the player's army")
        self.assertTrue(letter.endswith(bytes.fromhex('05FC060000C3')), 'add eax, 6FCh, on whichever army')
        self.assertTrue(folder.endswith(bytes.fromhex('05E1050000C3')))
        self.assertEqual(self.stock[self.offset(0x10147AFF)], 0xE8)
        for site in (0x10147AFF, 0x10147B50):
            target = site + 5 + struct.unpack('<i', self.stock[self.offset(site) + 1:self.offset(site) + 5])[0]
            self.assertEqual(target, 0x10147820, 'both calls ask the lookup in the stock module')
        soldier = self.routine_bytes('soldier_voice')
        start = int(self.routines['soldier_voice']['va'], 16)
        self.assertEqual(start + len(soldier) + struct.unpack('<i', soldier[-4:])[0], 0x10147820, 'and still do, by way of the routine')

    def test_an_upgrade_can_stand_in_the_heroes_panel(self):
        # The routine's compares, played with the names a file can hold.
        code = self.routine_bytes('upgrade_panel')
        words = [struct.unpack_from('<I', code, at)[0] for at in (2, 2 + 6 + 3, 2 + 6 + 3 + 6 + 3)]
        self.assertEqual(struct.pack('<II', *words[:2]) + struct.pack('<I', words[2])[1:], b'hero_panel\0')
        self.assertIn(bytes.fromhex('B804000000C3'), code, 'mov eax, 4; ret')
        start = int(self.routines['upgrade_panel']['va'], 16)
        self.assertEqual(start + len(code) + struct.unpack('<i', code[-4:])[0], 0x101C63F0, 'every other name goes to the stock function')
        for va in (0x101CF39E, 0x101CF94E, 0x101D5DDE):
            told = self.output[self.offset(va):self.offset(va) + 10]
            for stored, wanted in ((0, 1), (1, 2), (2, 3), (3, 0), (4, 5)):
                # cmp eax, 3 | je +2 | inc eax | ret | xor eax, eax | ret
                self.assertEqual(told, bytes.fromhex('83F803740240C333C0C3'))
                self.assertEqual(0 if stored == 3 else stored + 1, wanted)

    def test_nothing_is_put_into_a_world_that_makes_nothing(self):
        # A soldier's dropped weapon while the match is taken down: the action ends where no entity was made, and goes on as before where one was.
        code = self.routine_bytes('made_entity')
        start = int(self.routines['made_entity']['va'], 16)
        self.assertEqual(code[:6], bytes.fromhex('89C785FF0F84'), 'mov edi, eax | test edi, edi | je')
        self.assertEqual(start + 10 + struct.unpack_from('<i', code, 6)[0], 0x101E3564, 'the end the action takes where its file names nothing')
        self.assertEqual(code[10:15], bytes.fromhex('5783C104E9'), 'push edi | add ecx, 4 | jmp: the stock instructions')
        self.assertEqual(start + 19 + struct.unpack_from('<i', code, 15)[0], 0x101E35EC)
        # That end is the stock one: xor eax, eax, then the frame taken down, ret 8.
        self.assertEqual(self.stock[self.offset(0x101E3564):self.offset(0x101E3564) + 2], bytes.fromhex('33C0'))
        self.assertEqual(self.stock[self.offset(0x101E3574):self.offset(0x101E3574) + 9], bytes.fromhex('5F5E5B8BE55DC20800'))

    def test_every_machine_hears_a_computers_level(self):
        code = self.routine_bytes('computer_level')
        start = int(self.routines['computer_level']['va'], 16)
        self.assertEqual(code[:8], bytes.fromhex('8B86E001000085C0'), "mov eax, the player's level | test eax, eax")
        self.assertIn(bytes.fromhex('83BE5808000000'), code, 'cmp the AI type, 0')
        self.assertIn(bytes.fromhex('B8020000005EC20400'), code, 'mov eax, 2 | pop esi | ret 4')
        self.assertEqual(start + len(code) + struct.unpack('<i', code[-4:])[0], 0x10329E54, 'a person goes on into the stock error')
        # The two places the routine relies on: the setup's own writing of the level, and the computer's reading of it, 2 where there is none.
        self.assertEqual(self.stock[self.offset(0x10242376):self.offset(0x10242376) + 6], bytes.fromhex('8986E0010000'))
        self.assertEqual(self.stock[self.offset(0x1034C90C):self.offset(0x1034C90C) + 6], bytes.fromhex('8B80E0010000'))
        self.assertEqual(self.stock[self.offset(0x1034C916):self.offset(0x1034C916) + 5], bytes.fromhex('B802000000'))

    def test_a_level_has_a_picture_of_its_own(self):
        sign, code = CONFIG['level_sign'], self.routine_bytes('level_sign')
        # The names the engine is handed: the picture's, with room for the two digits, the art object's and the two widgets'.
        at = {name: self.offset(self.symbols[name]) for name in ('level_picture', 'level_tens', 'level_units', 'level_art', 'level_squad', 'level_vehicle')}
        self.assertEqual(self.output[at['level_picture']:at['level_art']], sign['picture'].encode() + b'\0')
        self.assertEqual(self.output[at['level_tens']:at['level_tens'] + 3], b'00\0')
        self.assertEqual(at['level_units'], at['level_tens'] + 1)
        for name in ('art', 'squad', 'vehicle'):
            self.assertEqual(self.output[at[f'level_{name}']:at[f'level_{name}'] + len(sign[name]) + 1], sign[name].encode() + b'\0')
        # The level is read first, by the replaced instruction with esi for eax, and its number or -1 is in eax at the end.
        self.assertEqual(code[:8], bytes.fromhex('53E8000000005B56'), 'push ebx | call | pop ebx | push esi')
        self.assertEqual(self.stock[self.offset(0x1015704B):self.offset(0x1015704B) + 6], bytes.fromhex('8B82D4030000'), 'mov eax, [edx + 0x3D4]')
        self.assertEqual(code[8:14], bytes.fromhex('8BB2D4030000'), 'mov esi, [edx + 0x3D4]')
        self.assertEqual(code[-11:], bytes.fromhex('81C4D400000089F05E5BC3'), 'add esp, 0xD4 | mov eax, esi | pop esi | pop ebx | ret')
        self.assertEqual(self.stock[self.offset(0x10157051):self.offset(0x10157051) + 4], bytes.fromhex('85C00F8C'), 'below 0 the function hides its own number')

    def test_only_a_level_of_stonewall_is_a_picture(self):
        sign, code = CONFIG['level_sign'], self.routine_bytes('level_sign')
        # What the script adds is taken off; nothing left: another mode's number or none, and the widget is hidden.
        self.assertIn(bytes.fromhex('89F083E8') + bytes([sign['added']]), code, 'mov eax, esi | sub eax, added')
        self.assertIn(bytes.fromhex('83CEFF'), code, 'or esi, -1: the stock number stays away beside the picture')
        self.assertIn(bytes.fromhex('83F8637605B863000000'), code, 'no level above 99 asks for a picture there is none of')
        self.assertGreater(sign['added'], 20, "above every level of Assault's heroes and Panzerkrieg's tanks")
        # The two names of the stock number's group, by whose first letter the routine tells a squad from a vehicle.
        for va, name in ((0x104F0FA8, b'squad_decorator_operations_level'), (0x104F10EC, b'vehicle_decorator_operations_level')):
            self.assertEqual(self.stock[self.offset(va):self.offset(va) + len(name) + 1], name + b'\0')
        self.assertIn(bytes.fromhex('8B4D18803973'), code, "mov ecx, [ebp + 0x18] | cmp byte [ecx], 's'")

    def test_the_picture_is_asked_for_as_the_function_asks(self):
        # A widget is 0xD0 bytes: the function's own four stand that far apart. Bound under edi, a name and 0; a texture's name, an art object's name or none, 1.
        self.assertEqual(self.stock[self.offset(0x10156FF2):self.offset(0x10156FF2) + 7], bytes.fromhex('8D8C24D8010000'), 'lea ecx, [esp + 0x1D8]')
        self.assertEqual(self.stock[self.offset(0x10156F83):self.offset(0x10156F83) + 7], bytes.fromhex('8D8C2408010000'), 'lea ecx, [esp + 0x108]')
        self.assertEqual(self.stock[self.offset(0x1015702D):self.offset(0x1015702D) + 4], bytes.fromhex('6A005057'), 'push 0 | push eax | push edi')
        self.assertEqual(self.stock[self.offset(0x10156FD3):self.offset(0x10156FD3) + 5], bytes.fromhex('6A016A0050'), 'push 1 | push 0 | push eax')
        for name, symbol in (('widget', b'??0WidgetProxy@UI@@QAE@XZ'), ('widget_bind', b'?Bind@WidgetProxy@UI@@QAEXABV12@PBD_N@Z'), ('widget_texture', b'?SetTexture@WidgetProxy@UI@@QAE_NPBD0_N@Z'),
                             ('widget_show', b'?SetVisible@WidgetProxy@UI@@UAEX_N@Z'), ('widget_end', b'??1WidgetProxy@UI@@UAE@XZ')):
            self.assertEqual(self.imported[int(CONFIG['imports'][name], 16)], symbol)

    def test_a_picture_without_room_for_the_level_is_refused(self):
        with self.assertRaises(ValueError):
            build_engine_dll.sign_data(0x10700000, {'picture': 'ingame\\stonewall\\level', 'art': 'stonewall_level', 'squad': 's', 'vehicle': 'v'})

    # Who may join whom (docs/release.md) -------------------------------------------------------------

    def text(self, data, va):
        """The wide string at a virtual address."""
        at = self.offset(va)
        end = at + next(i for i in range(0, 400, 2) if data[at + i:at + i + 2] == b'\0\0')
        return data[at:end].decode('utf-16-le')

    def test_the_fingerprint_holds_the_scripts_always(self):
        # The stock module asks for -archiveOnly before it adds the scripts to the checksum; the jump over them is gone.
        self.assertEqual(self.stock[self.offset(0x1049ADFC):self.offset(0x1049ADFC) + 12], b'archiveOnly\0')
        self.assertEqual(self.output[self.offset(0x10353DA6):self.offset(0x10353DA6) + 8], b'\x84\xC0' + b'\x90' * 6, 'test al, al, and on into the scripts')
        # What it then searches for, folders below included (push 1): every script of data:Scar, and of the scenarios the mod's own.
        self.assertEqual(self.output[self.offset(0x103539C3):self.offset(0x103539C3) + 2], b'\x6A\x01')
        self.assertEqual([self.output[self.offset(va)] for va in (0x10353E1C, 0x10353EBF)], [0x68, 0x68], 'push a string')
        searches = [struct.unpack_from('<I', self.output, self.offset(va + 1))[0] for va in (0x10353E1C, 0x10353EBF)]
        self.assertEqual([self.text(self.output, va) for va in searches], ['data:Scar\\*.scar', CONFIG['own_scripts']])
        self.assertEqual(self.text(self.stock, 0x1049AE58), 'data:Scenarios\\*.scar')
        self.assertIn(0x10353EC0, self.relocated)
        maps = sorted(path.relative_to(SOURCE / 'Hedgefire/Data').parent.as_posix() for path in (SOURCE / 'Hedgefire/Data/scenarios').rglob('*.scar'))
        folder = CONFIG['own_scripts'].removeprefix('data:').rpartition('\\')[0].replace('\\', '/').lower()
        self.assertTrue(maps and all(one.lower().startswith(folder) for one in maps), maps)

    def test_the_fingerprint_holds_the_module_itself(self):
        code = self.routine_bytes('module_fingerprint')
        self.assertEqual(code, b'\x89\xC6\x81\xF6' + bytes.fromhex(self.report['stamp']) + bytes.fromhex('8D4C2408C3'), 'mov esi, eax | xor esi, the stamp | lea ecx, [esp + 8] | ret')
        self.assertEqual(self.output.count(build_engine_dll.STAMP), 0)
        self.assertEqual(self.stock[self.offset(0x10357486):self.offset(0x10357486) + 2], bytes.fromhex('8BC6'), 'the function gives back esi')

    def test_another_build_has_another_stamp(self):
        config = json.loads(json.dumps(CONFIG))
        config['retreat']['capacity'] += 1
        _, other = build_engine_dll.build(self.stock, config)
        self.assertNotEqual(other['stamp'], self.report['stamp'])

    def test_a_file_without_a_place_for_the_stamp_is_refused(self):
        with self.assertRaisesRegex(ValueError, '0 times'):
            build_engine_dll.stamp(bytearray(b'no place'))

    def test_deterministic(self):
        again, _ = build_engine_dll.build(self.stock, CONFIG)
        self.assertEqual(again, self.output)


if __name__ == '__main__':
    unittest.main()
