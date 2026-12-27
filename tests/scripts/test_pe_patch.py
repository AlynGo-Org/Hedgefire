# Runs with the engine tools (pefile, keystone).
"""Tests of scripts/pe_patch.py, the helpers shared by the engine module's and the executable's
builds. Run from scripts with the engine environment:
    ..\\tools\\engine-venv\\Scripts\\python -m unittest test-pe-patch
"""
import struct
import unittest

import kit  # noqa: F401  (puts scripts/ on the path)
import pe_patch


class TemplateTests(unittest.TestCase):
    def test_routines_are_read_in_order_with_their_offsets_and_anchors(self):
        template = ('; header\n;@routine a 0x000 anchor=7\n    nop ; one\n;@routine b 0x020\n'
                    '    jmp {a}\n')
        parts = pe_patch.routines(template)
        self.assertEqual([(p['name'], p['offset'], p['anchor']) for p in parts], [('a', 0, 7), ('b', 0x20, None)])
        self.assertEqual(pe_patch.routine_source('\n'.join(parts[1]['lines']), a='0x1000'), 'jmp 0x1000\n')

    def test_comments_are_removed_before_assembling(self):
        self.assertEqual(pe_patch.routine_source('; note\n    nop ; why\n\n    ret\n'), 'nop\nret\n')

    def test_an_anchor_names_its_register_or_the_stack(self):
        parts = pe_patch.routines(';@routine a 0x000 anchor=5:eax\n    nop\n;@routine b 0x020 anchor=5:stack\n'
                                  '    nop\n;@routine c 0x040 anchor=7\n    nop\n;@routine d 0x060\n    nop\n')
        self.assertEqual([p['register'] for p in parts], ['eax', 'stack', 'ebp', None])
        with self.assertRaisesRegex(ValueError, 'unknown anchor register'):
            pe_patch.routines(';@routine a 0x000 anchor=5:xyz\n    nop\n')

    def test_offsets_from_an_anchor_carry_their_sign(self):
        self.assertEqual(pe_patch.offset_text(0x1010, 0x1000), '+ 0x10')
        self.assertEqual(pe_patch.offset_text(0x1000, 0x1010), '- 0x10')
        self.assertEqual(pe_patch.relative(0x1000, 0x1010, 'eax'), 'eax - 0x10')


class AssembleTests(unittest.TestCase):
    def test_constants_reach_every_routine(self):
        parts = pe_patch.routines(';@routine a 0x000\n    push {rows}\n    lea eax, [esi + {labels}]\n')
        code, placed = pe_patch.assemble(parts, 0x400000, 0x100, {}, {'rows': 8, 'labels': 0x4E50})
        self.assertEqual(code, bytes.fromhex('6A08' '8D86504E0000'))
        self.assertEqual(placed[0]['bytes'], 8)

    def test_a_constant_may_not_shadow_a_routine_or_symbol(self):
        parts = pe_patch.routines(';@routine a 0x000\n    nop\n')
        with self.assertRaisesRegex(ValueError, 'constant'):
            pe_patch.assemble(parts, 0x400000, 0x100, {}, {'a': 1})

    def test_anchored_routines_reach_symbols_relative_to_the_anchor(self):
        parts = pe_patch.routines(';@routine a 0x000 anchor=5:eax\n    call a_pc\na_pc:\n    pop eax\n'
                                  '    mov eax, dword ptr [{slot}]\n')
        code, _ = pe_patch.assemble(parts, 0x400000, 0x100, {'slot': 0x400105})
        self.assertEqual(code, bytes.fromhex('E800000000' '58' '8B8000010000'))

    def test_a_routine_may_not_run_past_the_section(self):
        parts = pe_patch.routines(';@routine a 0x000\n    nop\n    nop\n')
        with self.assertRaisesRegex(ValueError, 'overruns'):
            pe_patch.assemble(parts, 0x400000, 1, {})


class BranchTests(unittest.TestCase):
    def test_branches_are_relative_to_their_end(self):
        self.assertEqual(pe_patch.branch('jmp', 0x1000, 0x2000), b'\xE9' + struct.pack('<i', 0x2000 - 0x1005))
        self.assertEqual(pe_patch.branch('jne', 0x1000, 0x0F00), b'\x0F\x85' + struct.pack('<i', 0x0F00 - 0x1006))
        self.assertEqual(pe_patch.branch('ja', 0x1000, 0x1006), b'\x0F\x87' + bytes(4))
        with self.assertRaisesRegex(ValueError, 'unknown branch'):
            pe_patch.branch('jz', 0x1000, 0x2000)


if __name__ == '__main__':
    unittest.main()
