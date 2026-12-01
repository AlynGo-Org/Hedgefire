# Base reinforcement implementation plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use `running-a-plan` to implement this plan. Run every
> task to the end in one go; the Execution protocol below is the complete list of stops. Steps use
> checkbox (`- [ ]`) syntax for tracking. Do NOT use superpowers:executing-plans or
> superpowers:subagent-driven-development — both are banned (global rules §9, §10).

**Goal:** squads inside a structure or vehicle reinforce with the game's own button and are seated
inside, and a Replacement Depot HQ upgrade reinforces short squads near the HQ automatically, for
the US, Wehrmacht, Panzer Elite and British, as approved by the user on 2026-12-01.

**Spec:** [`../base-reinforcement.md`](../base-reinforcement.md) (approved). The spec wins over this
plan. Its "Reference: the experiment that passed" section holds the patch list and the seating
routine that runs 20261130T200121Z to 20261130T214023Z measured.

**Architecture:** three parts. (1) `scripts/build-engine-dll.py` turns the stock `WW2Mod.dll` into
`workspace/Hedgefire/HedgefireMod.dll` (three hold tests skipped, one seating routine added) and
the five `Hedgefire*.module` files load it. (2) `scripts/build-base-reinforcement.js` writes four
player upgrades, the HQ upgrade layer (`scripts/lib/base-reinforcement.js`, which
`build-garrison-repair.js` also applies to the HQs it writes), the English strings and one SCAR rule
from `scripts/templates/base-reinforcement.scar`; `scripts/lib/scarutil.js` becomes the one source of
the mod's `scarutil.scar` imports. (3) Four Codex icons exported to native RGT by
`scripts/export-upgrade-icons.py` with the DXT encoder moved into `scripts/lib/rgt_icons.py`.

**Tech stack:** Python 3.14 (`pefile` 2024.8.26 and `keystone-engine` 0.9.2 in the git-ignored
`tools/engine-venv`; Pillow in `tools/art-venv`), Node.js with the bundled RGD Suite, SCAR (Lua 5.0),
the runtime harness (`docs/runtime-testing.md`), the `codex-imagegen` skill.

## Execution protocol

Run every task and every step to the end without stopping. Do not report between tasks and do not ask
whether to continue. There are no checkpoints: no step needs a person (the posted clicks of Task 7
were allowed by the user on 2026-11-30 for checking the Reinforce button), and no gated action is
planned (no push, no release, no merge; `_Modding` commits go on `main` by the user's decision of
2026-11-07). None. Run the whole plan, then report.

Everything else is a ruling: decide it with the spec as the authority, record it in the spec's
"Calls made here" or in the final report as `Ruling: <what> — <why> — <what it costs if wrong>`, keep
going.

## Global constraints

- Base: stock Tales of Valor 2.602. The stock `WW2Mod.dll` (SHA-256
  `ccd48859a1d8167d6a0e0f7f4d27b3218e36ae7629808f36d04f829651854436`), the stock descriptors and every
  other original file stay untouched (`manage.py check` guards them).
- English in every file; the user is answered in Persian.
- Never touch the concurrent Codex session's `xvidff.*` files; stage files by name, never `git add -A`.
- Before each commit: `python scripts/check-identity.py --tracked --git` exits 0. No personal or
  machine data in tracked files.
- Every gameplay behaviour passes an in-game case before it is reported (`docs/runtime-testing.md`):
  report the case, the army, the number of checks and the run id.
- Building files (HQs) are rebuilt only with the patched RGD writer (`node scripts/verify-toolchain.js`
  rebuilds every stock file byte for byte); after a building change, `--boots 20` with no crash.
- A SCAR rule never raises: its body runs under `pcall`, an error is printed and stops that rule only.
- `docs/changes.md` gets its lines in the commit that builds the change.
- Upgrade numbers (user decision): 150 manpower, 25 fuel, 45 s, the same for all four armies.
  Command-card position 12: a structure's panel shares its grid with the in-hold abilities of the
  squads inside (8, 9, 11; `reports/garrison-repair-verification.json`), positions 2 to 5 are building
  controls and 7 is the garrison repair toggle (`config/garrison-repair.json`), and the main HQs use
  1, 6, 9 (US, Wehrmacht), 1, 2, 6, 9, 10, 11 (Panzer Elite), 1, 2, 3, 6, 9 (British truck). 12 is
  free on all of them and is a stock position (23 stock abilities use it).
- The rule's HQs: every `ebps/races/{allies,axis,axis_panzer_elite}/buildings/hq*.rgd` and the
  British `ebps/races/allies_commonwealth/vehicles/hq.rgd` and `hq_reinforcement.rgd` (33 files, all
  with `spawner_ext.reinforce_radius` 25); not the British glider HQs (spec, "Calls made here").

## File structure

| File | Responsibility |
| --- | --- |
| `config/engine-patch.json` | Stock module hash, the three byte patches, the hook, the section, the import slots |
| `scripts/templates/seat-held-squad.asm` | The seating routine, with placeholders the build fills |
| `scripts/build-engine-dll.py` | `--write` / `--check`: the engine module from the stock one |
| `scripts/test-build-engine-dll.py` | Unit tests of the engine build (needs the stock module and `tools/engine-venv`) |
| `workspace/Hedgefire/HedgefireMod.dll`, `reports/engine-dll.json` | Generated, tracked: the module and its report |
| `workspace/Hedgefire*.module` (5) | `DllName = Hedgefire\HedgefireMod` |
| `config/scarutil.json`, `scripts/lib/scarutil.js` | The mod's `scarutil.scar`: the stock file plus every feature's import, one source |
| `config/base-reinforcement.json` | Upgrade numbers, files, strings offsets, icons, HQ list rule, rule interval |
| `scripts/lib/base-reinforcement.js` | The HQ upgrade layer (`isHq`, `applyHq`, `strip`), applied by every build that writes an HQ |
| `scripts/build-base-reinforcement.js` | `--write` / `--check`: upgrades, the HQs no other build writes, strings, SCAR rule, report |
| `scripts/templates/base-reinforcement.scar` | The Replacement Depot rule |
| `scripts/lib/rgt_icons.py` | DXT5 RGT encoder shared by the icon exports (moved from `export-veterancy-icons.py`) |
| `scripts/export-upgrade-icons.py` | Codex masters to the four 64 x 64 upgrade icons |
| `design/hedgefire/base-reinforcement/` | Codex masters and prompts |
| `tests/runtime/cases/base_reinforcement_hold.scar` | In-hold reinforcement, per army |
| `tests/runtime/cases/base_reinforcement_hq.scar` | The upgrade and its rule, per army |
| `tests/runtime/cases/ui_base_reinforcement.scar` | Captures: each HQ's command card with the new button |

---

### Task 1: Record the research

**Files:**
- Commit: `docs/base-reinforcement.md`, the eight probes `tests/runtime/cases/probe_reinforce*.scar`
  and `tests/runtime/cases/probe_scar_functions.scar`
- Modify: `docs/blitzkrieg-architecture.md` (the "Measured in game" table)

- [x] **Step 1: Add the measured facts to the architecture table**, as rows pointing to the spec:

```markdown
| The engine refuses every reinforcement of a squad that is held, by three tests in `WW2Mod.dll`; no data action or SCAR command adds a member to a held squad, and an order queued outside is cancelled or paused while the squad is held. Without the tests the new soldier stands outside the hold; seating him takes the engine's own exit and instant load | the probes in [`base-reinforcement.md`](base-reinforcement.md#measured-2026-11-30) |
| A hold's panel shows its occupants' badges; a click on a badge opens that squad's own panel, with its Reinforce button (`game/taskbar.lua`, `taskbar_hold_selection_panel`) | `probe_reinforce_held_ui` with posted clicks (run `20261130T211702Z`) |
| `DllName` in a module descriptor may name a DLL inside the mod folder (`Hedgefire\HedgefireSpike`); `ModManager.dll` loads it by name | `probe_reinforce_held_ui` (run `20261130T211120Z`) |
```

- [x] **Step 2: Identity check.** Run: `python scripts/check-identity.py --tracked --git`. Expected: exit 0.
- [x] **Step 3: Commit**

```powershell
git add docs/base-reinforcement.md docs/blitzkrieg-architecture.md tests/runtime/cases/probe_reinforce.scar tests/runtime/cases/probe_reinforce_inside.scar tests/runtime/cases/probe_reinforce_exit.scar tests/runtime/cases/probe_reinforce_held.scar tests/runtime/cases/probe_reinforce_held_edges.scar tests/runtime/cases/probe_reinforce_held_combat.scar tests/runtime/cases/probe_reinforce_held_ui.scar tests/runtime/cases/probe_scar_functions.scar
git commit -m "docs: base reinforcement design and the engine probes behind it"
```

### Task 2: The engine module build

**Files:**
- Create: `config/engine-patch.json`, `scripts/templates/seat-held-squad.asm`,
  `scripts/build-engine-dll.py`, `scripts/test-build-engine-dll.py`
- Generated (tracked): `workspace/Hedgefire/HedgefireMod.dll`, `reports/engine-dll.json`
- Modify: `README.md` (Installed tools)

- [x] **Step 1: Create the tool environment** (git-ignored, as `tools/diag-venv`):

```powershell
python -m venv tools\engine-venv
tools\engine-venv\Scripts\python -m pip install pefile==2024.8.26 keystone-engine==0.9.2
```

- [x] **Step 2: Write `config/engine-patch.json`**

```json
{
  "note": "Hedgefire's engine module: the stock WW2Mod.dll 2.602 without the three hold tests of the reinforcement code, plus a routine that seats a held squad's new soldier inside. Design: docs/base-reinforcement.md. Addresses are virtual addresses at the preferred base 0x10000000.",
  "stock": {"file": "WW2Mod.dll", "sha256": "ccd48859a1d8167d6a0e0f7f4d27b3218e36ae7629808f36d04f829651854436"},
  "output": "Hedgefire/HedgefireMod.dll",
  "patches": [
    {"va": "0x101D06A8", "stock": "0F85D7000000", "patched": "909090909090", "purpose": "SquadReinforceProductionItem check (vtable slot +0x50): do not refuse a held squad"},
    {"va": "0x101D082B", "stock": "0F85FB000000", "patched": "909090909090", "purpose": "SquadReinforceProductionItem can-produce (slot +0x40): let the order for a held squad into the queue"},
    {"va": "0x101D09E9", "stock": "7407", "patched": "EB07", "purpose": "reinforcement spawn (0x101D09A0): let the finished soldier join a held squad"}
  ],
  "hook": {"va": "0x101D0F6D", "stock": "8B474C518D5C2410", "back": "0x101D0F75", "purpose": "after the spawn call at 0x101D0F5E in slot +0x54: run the seating routine; these three instructions carry no relocation (0x101D0F67 does)"},
  "section": {"name": ".hfcave", "characteristics": "0x60000020", "virtual_size": "0x1000"},
  "imports": {"group_begin": "0x1040477C", "group_end": "0x104047AC"},
  "template": "scripts/templates/seat-held-squad.asm"
}
```

- [x] **Step 3: Write `scripts/templates/seat-held-squad.asm`** — the routine of the spec's reference
  section, with three placeholders the build fills (`{group_begin}` and `{group_end}` are
  `ebp`-relative operands such as `ebp - 0x26088b`, `{back}` the return address):

```asm
; Hedgefire: seat a held squad again after a reinforcement soldier joined it (docs/base-reinforcement.md).
; Assembled by scripts/build-engine-dll.py at the start of the .hfcave section. Position independent:
; import slots are read relative to get_pc. Registers and flags are restored before returning.
    pushal
    pushfd
    call get_pc
get_pc:
    pop ebp
    mov eax, edi
    call 0x1037CBD0
    test eax, eax
    je done
    call 0x10014590
    test eax, eax
    je done
    mov esi, eax
    sub esp, 16
    xor eax, eax
    mov dword ptr [esp], eax
    mov dword ptr [esp + 4], eax
    mov dword ptr [esp + 8], eax
    mov dword ptr [esp + 12], eax
    mov eax, esp
    push eax
    push esi
    mov ebx, edi
    call 0x102F9F90
    or ecx, 0xffffffff
    test eax, eax
    je have_exit
    mov ecx, dword ptr [eax + 0x3c]
have_exit:
    mov dword ptr [esp + 12], ecx
    lea ecx, [edi + 0x74]
    mov edx, dword ptr [{group_begin}]
    call edx
    mov dword ptr [esp + 4], eax
    lea ecx, [edi + 0x74]
    mov edx, dword ptr [{group_end}]
    call edx
    mov dword ptr [esp + 8], eax
release_loop:
    mov eax, dword ptr [esp + 4]
    cmp eax, dword ptr [esp + 8]
    je released
    push 1
    push 0
    push dword ptr [esp + 20]
    push dword ptr [eax]
    call 0x102F9EF0
    add dword ptr [esp + 4], 4
    jmp release_loop
released:
    push edi
    mov ecx, esi
    call 0x102FA2B0
    mov dword ptr [esp], 0x3F800000
    xor eax, eax
    mov dword ptr [esp + 4], eax
    mov dword ptr [esp + 8], eax
    mov dword ptr [esp + 12], eax
    mov eax, esp
    push 1
    push 0
    push eax
    mov ecx, edi
    mov edx, esi
    call 0x102FA7D0
    add esp, 16
done:
    popfd
    popal
    mov eax, dword ptr [edi + 0x4c]
    push ecx
    lea ebx, [esp + 0x10]
    jmp {back}
```

(Keystone reads `;` as a statement separator, so the build removes every `;` comment before
assembling; the routine body is exactly the reference's. Ruling made while running the plan.)

- [x] **Step 4: Write the failing tests `scripts/test-build-engine-dll.py`**

```python
"""Tests of scripts/build-engine-dll.py. Run from scripts with the engine environment:
    ..\\tools\\engine-venv\\Scripts\\python -m unittest test-build-engine-dll
They need the installed game's WW2Mod.dll (skipped without it)."""
import importlib.util
import json
import struct
import unittest
from pathlib import Path

import pefile

HERE = Path(__file__).resolve().parent
KIT = HERE.parent
spec = importlib.util.spec_from_file_location('build_engine_dll', HERE / 'build-engine-dll.py')
build_engine_dll = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build_engine_dll)
CONFIG = json.loads((KIT / 'config/engine-patch.json').read_text(encoding='utf-8'))
STOCK = KIT.parent / CONFIG['stock']['file']
BASE = 0x10000000


@unittest.skipUnless(STOCK.exists(), 'the installed WW2Mod.dll is needed')
class EngineBuildTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stock = STOCK.read_bytes()
        cls.output, cls.report = build_engine_dll.build(cls.stock, CONFIG)
        cls.pe = pefile.PE(data=cls.output)
        cls.stock_pe = pefile.PE(data=cls.stock, fast_load=True)

    def offset(self, va):
        return self.pe.get_offset_from_rva(va - BASE)

    def test_refuses_another_module(self):
        changed = bytearray(self.stock)
        changed[-1] ^= 0xFF
        with self.assertRaisesRegex(ValueError, 'SHA-256'):
            build_engine_dll.build(bytes(changed), CONFIG)

    def test_refuses_unexpected_stock_bytes(self):
        config = json.loads(json.dumps(CONFIG))
        config['patches'][0]['stock'] = '0F85D7000001'
        with self.assertRaisesRegex(ValueError, '0x101D06A8'):
            build_engine_dll.build(self.stock, config)

    def test_patches_applied(self):
        for patch in CONFIG['patches']:
            va, new = int(patch['va'], 16), bytes.fromhex(patch['patched'])
            self.assertEqual(self.output[self.offset(va):self.offset(va) + len(new)], new, patch['va'])

    def test_hook_jumps_to_the_section(self):
        hook = int(CONFIG['hook']['va'], 16)
        at = self.offset(hook)
        self.assertEqual(self.output[at], 0xE9)
        target = hook + 5 + struct.unpack('<i', self.output[at + 1:at + 5])[0]
        self.assertEqual(target, BASE + self.stock_pe.OPTIONAL_HEADER.SizeOfImage)
        self.assertEqual(self.output[at + 5:at + 8], b'\x90' * 3)

    def test_new_section(self):
        section = self.pe.sections[-1]
        self.assertEqual(len(self.pe.sections), len(self.stock_pe.sections) + 1)
        self.assertEqual(section.Name.rstrip(b'\0'), b'.hfcave')
        self.assertEqual(section.VirtualAddress, self.stock_pe.OPTIONAL_HEADER.SizeOfImage)
        self.assertEqual(section.Characteristics, 0x60000020)
        self.assertEqual(self.pe.OPTIONAL_HEADER.SizeOfImage, self.stock_pe.OPTIONAL_HEADER.SizeOfImage + 0x1000)

    def test_signature_removed_and_checksum_valid(self):
        security = self.pe.OPTIONAL_HEADER.DATA_DIRECTORY[pefile.DIRECTORY_ENTRY['IMAGE_DIRECTORY_ENTRY_SECURITY']]
        self.assertEqual((security.VirtualAddress, security.Size), (0, 0))
        self.assertTrue(self.pe.verify_checksum())

    def test_no_relocation_in_changed_bytes(self):
        changed = [(int(p['va'], 16), len(bytes.fromhex(p['patched']))) for p in CONFIG['patches']]
        changed.append((int(CONFIG['hook']['va'], 16), 8))
        for block in self.pe.DIRECTORY_ENTRY_BASERELOC:
            for entry in block.entries:
                if not entry.type:
                    continue
                va = BASE + entry.rva
                for start, size in changed:
                    self.assertFalse(start - 3 <= va < start + size, f'relocation at {va:08X} overlaps {start:08X}')

    def test_routine_holds_no_absolute_import_address(self):
        section = self.pe.sections[-1]
        code = self.output[section.PointerToRawData:section.PointerToRawData + self.report['routine_bytes']]
        for slot in CONFIG['imports'].values():
            self.assertNotIn(struct.pack('<I', int(slot, 16)), code)

    def test_routine_ends_with_the_replaced_instructions(self):
        section = self.pe.sections[-1]
        code = self.output[section.PointerToRawData:section.PointerToRawData + self.report['routine_bytes']]
        tail = bytes.fromhex(CONFIG['hook']['stock'])
        self.assertEqual(code[-13:-5], tail)
        back = int(CONFIG['hook']['back'], 16)
        jump_at = BASE + section.VirtualAddress + self.report['routine_bytes'] - 5
        self.assertEqual(code[-5], 0xE9)
        self.assertEqual(jump_at + 5 + struct.unpack('<i', code[-4:])[0], back)

    def test_deterministic(self):
        again, _ = build_engine_dll.build(self.stock, CONFIG)
        self.assertEqual(again, self.output)


if __name__ == '__main__':
    unittest.main()
```

- [x] **Step 5: Run the tests to see them fail.** From `scripts`:
  `..\tools\engine-venv\Scripts\python -m unittest test-build-engine-dll`. Expected: an error that
  `build-engine-dll.py` does not exist.

- [x] **Step 6: Write `scripts/build-engine-dll.py`**

```python
"""Hedgefire's engine module: the stock WW2Mod.dll 2.602 without the three hold tests of the
reinforcement code, plus a routine that seats a held squad's new soldier inside
(docs/base-reinforcement.md; config/engine-patch.json; scripts/templates/seat-held-squad.asm).

    tools\\engine-venv\\Scripts\\python scripts\\build-engine-dll.py --write   build, write the module and its report
    tools\\engine-venv\\Scripts\\python scripts\\build-engine-dll.py --check   rebuild and compare with the mod source
"""
import hashlib
import json
import struct
import sys
from pathlib import Path

import keystone
import pefile

KIT = Path(__file__).resolve().parents[1]
GAME = KIT.parent
CONFIG = KIT / 'config/engine-patch.json'
SOURCE = KIT / 'workspace'
REPORT = KIT / 'reports/engine-dll.json'


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def build(stock: bytes, config: dict) -> tuple[bytes, dict]:
    """The patched module and its report. Raises ValueError on any unexpected input."""
    if sha256(stock) != config['stock']['sha256']:
        raise ValueError(f"{config['stock']['file']}: SHA-256 {sha256(stock)} is not the 2.602 module")
    pe = pefile.PE(data=stock, fast_load=True)
    pe.parse_data_directories(directories=[pefile.DIRECTORY_ENTRY['IMAGE_DIRECTORY_ENTRY_BASERELOC']])
    base = pe.OPTIONAL_HEADER.ImageBase
    data = bytearray(stock)

    def put(va: int, old: bytes, new: bytes) -> None:
        at = pe.get_offset_from_rva(va - base)
        if bytes(data[at:at + len(old)]) != old:
            raise ValueError(f'{va:#010X}: found {bytes(data[at:at + len(old)]).hex()}, expected {old.hex()}')
        data[at:at + len(new)] = new

    for patch in config['patches']:
        put(int(patch['va'], 16), bytes.fromhex(patch['stock']), bytes.fromhex(patch['patched']))

    # The certificate table sits at the end of the file and is invalid after any change.
    security = pe.OPTIONAL_HEADER.DATA_DIRECTORY[pefile.DIRECTORY_ENTRY['IMAGE_DIRECTORY_ENTRY_SECURITY']]
    raw_end = max(s.PointerToRawData + s.SizeOfRawData for s in pe.sections)
    if security.VirtualAddress:
        if (security.VirtualAddress, security.VirtualAddress + security.Size) != (raw_end, len(data)):
            raise ValueError('unexpected certificate table layout')
        struct.pack_into('<II', data, security.get_file_offset(), 0, 0)
        del data[raw_end:]

    # The routine, assembled where the new section starts.
    section = config['section']
    cave_rva = pe.OPTIONAL_HEADER.SizeOfImage
    cave = base + cave_rva
    get_pc = cave + 7  # pushal (1) + pushfd (1) + call (5)

    def relative(slot: str) -> str:
        delta = int(slot, 16) - get_pc
        return f'ebp + {delta:#x}' if delta >= 0 else f'ebp - {-delta:#x}'

    template = (KIT / config['template']).read_text(encoding='ascii')
    source = template.format(group_begin=relative(config['imports']['group_begin']),
                             group_end=relative(config['imports']['group_end']), back=config['hook']['back'])
    code, _ = keystone.Ks(keystone.KS_ARCH_X86, keystone.KS_MODE_32).asm(source, cave)
    code = bytes(code)
    file_align = pe.OPTIONAL_HEADER.FileAlignment
    raw_size = (len(code) + file_align - 1) // file_align * file_align
    table = pe.DOS_HEADER.e_lfanew + 4 + pe.FILE_HEADER.sizeof() + pe.FILE_HEADER.SizeOfOptionalHeader
    header = table + 40 * pe.FILE_HEADER.NumberOfSections
    if header + 40 > pe.OPTIONAL_HEADER.SizeOfHeaders or any(data[header:header + 40]):
        raise ValueError('no room for another section header')
    struct.pack_into('<8sIIIIIIHHI', data, header, section['name'].encode('ascii'), int(section['virtual_size'], 16),
                     cave_rva, raw_size, len(data), 0, 0, 0, 0, int(section['characteristics'], 16))
    struct.pack_into('<H', data, pe.FILE_HEADER.get_file_offset() + 2, pe.FILE_HEADER.NumberOfSections + 1)
    optional = pe.OPTIONAL_HEADER.get_file_offset()
    struct.pack_into('<I', data, optional + 56, cave_rva + int(section['virtual_size'], 16))  # SizeOfImage
    data += code + bytes(raw_size - len(code))

    # The hook: a jump to the routine over three instructions that carry no relocation.
    hook = int(config['hook']['va'], 16)
    jump = b'\xE9' + struct.pack('<i', cave - (hook + 5)) + b'\x90' * 3
    put(hook, bytes.fromhex(config['hook']['stock']), jump)
    for block in pe.DIRECTORY_ENTRY_BASERELOC:
        for entry in block.entries:
            if entry.type and hook - 3 <= base + entry.rva < hook + len(jump):
                raise ValueError(f'a relocation at {base + entry.rva:#010X} overlaps the hook')

    struct.pack_into('<I', data, optional + 64, pefile.PE(data=bytes(data), fast_load=True).generate_checksum())
    output = bytes(data)
    report = {
        'stock_sha256': config['stock']['sha256'], 'output': config['output'], 'output_sha256': sha256(output),
        'output_bytes': len(output), 'section_va': f'{cave:#010X}', 'routine_bytes': len(code),
        'patches': [{'va': p['va'], 'purpose': p['purpose']} for p in config['patches']],
        'hook': {'va': config['hook']['va'], 'purpose': config['hook']['purpose']},
    }
    return output, report


def main(argv: list[str]) -> int:
    if argv not in (['--write'], ['--check']):
        print(__doc__)
        return 2
    config = json.loads(CONFIG.read_text(encoding='utf-8'))
    output, report = build((GAME / config['stock']['file']).read_bytes(), config)
    target = SOURCE / config['output']
    if argv == ['--write']:
        target.write_bytes(output)
        REPORT.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
        print(f"Wrote {target.relative_to(KIT)}: {report['output_sha256']}, routine {report['routine_bytes']} bytes")
        return 0
    if not target.exists() or target.read_bytes() != output:
        print(f'{target.relative_to(KIT)} differs from the build: run --write')
        return 1
    print(f"{target.relative_to(KIT)} matches the build ({report['output_sha256']})")
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
```

- [x] **Step 7: Run the tests.** Same command as Step 5. Expected: `Ran 10 tests ... OK`.
- [x] **Step 8: Build.** `tools\engine-venv\Scripts\python scripts\build-engine-dll.py --write`,
  then `--check`. Expected: `matches the build`. Compare the SHA-256 with the experiment's
  `2c82e866843b61b80f19881387412e4d7ed1509926626ece085ef765ee76fc60`: equal is expected (same
  routine, same layout); if it differs, explain the difference byte for byte before going on.
- [x] **Step 9: README.** Under "Installed tools", add: `tools/engine-venv` (git-ignored) with
  `pefile` 2024.8.26 and `keystone-engine` 0.9.2, created as in Step 1, used by
  `scripts/build-engine-dll.py` (`docs/base-reinforcement.md`).
- [x] **Step 10: Commit**

```powershell
git add config/engine-patch.json scripts/templates/seat-held-squad.asm scripts/build-engine-dll.py scripts/test-build-engine-dll.py workspace/Hedgefire/HedgefireMod.dll reports/engine-dll.json README.md
git commit -m "feat(engine): build Hedgefire's engine module with reinforcement from inside"
```

### Task 3: Load the engine module

**Files:**
- Modify: `workspace/Hedgefire.module`, `workspace/HedgefireDLC1.module`,
  `workspace/HedgefireDLC2.module`, `workspace/HedgefireDLC3.module`, `workspace/HedgefireOps.module`
- Modify: `scripts/manage.py`, `scripts/test-manage.py`, `reports/original-baseline.json`
- Modify (game root, not in the kit's Git): `../AGENTS.md`

- [x] **Step 1: The failing run is on record:** `probe_reinforce_held` with the stock module failed 2
  of 7 checks (run `20261130T185115Z`). No need to repeat it.
- [x] **Step 2: Guard the stock module.** `reports/original-baseline.json` (what `manage.py check`
  compares) lists 21 originals and not `WW2Mod.dll`. Write the failing test first, in
  `scripts/test-manage.py`:

```python
class EngineModuleBaselineTests(unittest.TestCase):
    def test_baseline_guards_the_stock_engine_module(self):
        baseline = json.loads((manage.KIT / 'reports' / 'original-baseline.json').read_text(encoding='utf-8'))
        stock = json.loads((manage.KIT / 'config' / 'engine-patch.json').read_text(encoding='utf-8'))['stock']
        entries = [item for item in baseline if item['path'] == stock['file']]
        self.assertEqual([item['sha256'] for item in entries], [stock['sha256']])
```

  Run `python -m unittest test-manage` from `scripts`: it fails (no entry). Then add `"WW2Mod.dll"`
  to the file list in `manage.initialize()` (after `"WorldBuilder.exe"`) and append
  `{"path": "WW2Mod.dll", "size": <bytes of the installed file>, "sha256": "ccd48859a1d8167d6a0e0f7f4d27b3218e36ae7629808f36d04f829651854436"}`
  to `reports/original-baseline.json` after checking that the installed file has that SHA-256. Run
  the tests again: OK. Add `scripts/test-manage.py`, `scripts/manage.py` and
  `reports/original-baseline.json` to this task's commit.
- [x] **Step 3: Point the five descriptors at the module:** in each, replace the line
  `DllName = WW2Mod` with `DllName = Hedgefire\HedgefireMod`.
- [x] **Step 4: Deploy and check.** `python scripts/manage.py deploy`, then
  `python scripts/manage.py check`. Expected: deployed with `Hedgefire/HedgefireMod.dll` among the
  files; check passes (the stock `WW2Mod.dll` is unchanged).
- [x] **Step 5: Run the probes as verdicts.**
  `python scripts/run-runtime-test.py probe_reinforce_held --timeout 500` (expected
  `done|checks=9|failures=0`, and every held squad logs `can reinforce now true`, which only the
  patched module gives); `probe_reinforce_held_edges` (`failures=0`);
  `probe_reinforce_held_combat` (`failures=0`, both phases hurt the enemy).
- [x] **Step 6: Start-up check.** `python scripts/run-runtime-test.py --boots 20`. Expected: 0
  start-up crashes.
- [x] **Step 7: The game root's `AGENTS.md`.** After the rule on original files, add:
  `- Hedgefire runs on its own engine module, Hedgefire\HedgefireMod.dll: a patched copy of the stock
  WW2Mod.dll built by _Modding/scripts/build-engine-dll.py (_Modding/docs/base-reinforcement.md). The
  five Hedgefire*.module files name it in DllName; the stock WW2Mod.dll stays untouched (user
  decision, 2026-11-30).`
- [x] **Step 8: Commit**

```powershell
git add workspace/Hedgefire.module workspace/HedgefireDLC1.module workspace/HedgefireDLC2.module workspace/HedgefireDLC3.module workspace/HedgefireOps.module scripts/manage.py scripts/test-manage.py reports/original-baseline.json
git commit -m "feat(engine): Hedgefire loads its own engine module"
```

### Task 4: One source for the mod's `scarutil.scar`

**Files:**
- Create: `config/scarutil.json`, `scripts/lib/scarutil.js`
- Modify: `scripts/build-garrison-repair.js` (around lines 608-619), `config/garrison-repair.json`
  (`scar`: drop `stock_archive`, `stock_path`, `import_after`, `import_line`)

- [x] **Step 1: Write `config/scarutil.json`**

```json
{
  "note": "The mod's Data/scar/scarutil.scar is the stock file plus one import per Hedgefire SCAR module, in this order, right after the stock GarrisonBuilding import. Every mission and win condition imports scarutil.scar; Blitzkrieg changes the same file. Built by scripts/lib/scarutil.js for every build that owns a SCAR module.",
  "path": "Data/scar/scarutil.scar",
  "stock_archive": "WW2/Archives/WW2Data.sga",
  "stock_path": "Data\\scar\\scarutil.scar",
  "import_after": "import(\"GarrisonBuilding.scar\")",
  "imports": ["import(\"hedgefire_garrison_repair.scar\")"]
}
```

- [x] **Step 2: Write `scripts/lib/scarutil.js`** (the body moves the existing construction out of
  `build-garrison-repair.js` and loops over `imports`):

```javascript
'use strict';
// The mod's scarutil.scar: the stock file plus one import line per Hedgefire SCAR module, in the
// order of config/scarutil.json, right after the stock GarrisonBuilding import. Every build that
// owns a SCAR module writes this same text, so the file has one source.
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const lib = require('./rgd-edit');

const config = JSON.parse(fs.readFileSync(path.join(lib.kit, 'config/scarutil.json'), 'utf8'));

function build() {
  const {SgaArchive} = require(path.join(lib.kit, 'tools/rgd-suite/bundled/rgd-tools/dist/sga'));
  const stock = new SgaArchive(path.resolve(lib.kit, '..', config.stock_archive)).extractFile(config.stock_path).toString('latin1');
  const at = stock.indexOf(config.import_after);
  assert(at >= 0 && stock.indexOf(config.import_after, at + 1) < 0, `${config.stock_path}: ${config.import_after} exactly once`);
  const lineEnd = stock.slice(at + config.import_after.length).match(/^\r?\n/)?.[0];
  assert(lineEnd, `${config.import_after} ends its line`);
  for (const line of config.imports) assert(!stock.includes(line), `${config.stock_path} already has ${line}`);
  const insertAt = at + config.import_after.length + lineEnd.length;
  return stock.slice(0, insertAt) + config.imports.map(line => line + lineEnd).join('') + stock.slice(insertAt);
}

// True when `importLine` is one of the mod's imports.
const imports = importLine => config.imports.includes(importLine);

module.exports = {path: config.path, build, imports};
```

- [x] **Step 3: Use it in `build-garrison-repair.js`.** Replace the block from
  `// The mod's scarutil.scar: the stock file with one import after the stock garrison helper's.`
  through the line `const scarutil = ...` with:

```javascript
// The mod's scarutil.scar has one source (scripts/lib/scarutil.js, config/scarutil.json).
const scarutilLib = require('./lib/scarutil');
assert(scarutilLib.imports(`import("${path.basename(scarSpec.module)}")`), 'config/scarutil.json imports the garrison repair module');
const scarutil = scarutilLib.build();
```

  and change `{relative: scarSpec.scarutil, text: scarutil}` to `{relative: scarutilLib.path, text: scarutil}`.
  Remove the now unused `import_line`, `import_after`, `stock_archive`, `stock_path` from
  `config/garrison-repair.json` and the assertion on `scarSpec.import_line`.
- [x] **Step 4: Verify nothing changed.** `node scripts/build-garrison-repair.js --check`. Expected:
  passes, `Data/scar/scarutil.scar` unchanged byte for byte.
- [x] **Step 5: Commit**

```powershell
git add config/scarutil.json scripts/lib/scarutil.js scripts/build-garrison-repair.js config/garrison-repair.json
git commit -m "refactor: one source for the mod's scarutil.scar imports"
```

### Task 5: The Replacement Depot

The upgrade, its HQ layer, its rule and its in-game case, built test first: the case is written and
seen to fail before the data and the rule exist.

**Files:**
- Create: `tests/runtime/cases/base_reinforcement_hq.scar`, `config/base-reinforcement.json`,
  `scripts/lib/base-reinforcement.js`, `scripts/templates/base-reinforcement.scar`,
  `scripts/build-base-reinforcement.js`
- Modify: `scripts/lib/localization.js` (range), `scripts/build-garrison-repair.js` (apply the
  layer), `config/scarutil.json` (import)
- Generated: four `workspace/Hedgefire/DataAttrib/attrib/upgrade/{allies,axis,axis_pe,allies_cw}/hedgefire_replacement_depot.rgd`;
  the 33 HQs (30 rewritten by the garrison build, 3 written by this build:
  `axis_panzer_elite/buildings/hq_sp_hells_highway`, `allies_commonwealth/vehicles/hq`,
  `hq_reinforcement`); the strings; `workspace/Hedgefire/Data/scar/hedgefire_base_reinforcement.scar`
  and `scarutil.scar`; `reports/base-reinforcement-verification.json`,
  `reports/garrison-repair-verification.json`

- [x] **Step 1: Write the failing case `tests/runtime/cases/base_reinforcement_hq.scar`**

```lua
-- Base reinforcement: the Replacement Depot, for the army of the run (--race)
-- (docs/base-reinforcement.md, "Verification", HQ upgrade). Checks, in order:
--   the rule is loaded, the upgrade exists and the HQ is found;
--   without the upgrade a short squad by the HQ stays short;
--   the HQ sells the upgrade: 150 manpower and 25 fuel, owned about 45 s later;
--   with it the squad is refilled one soldier per order, each order charged;
--   a squad outside the HQ's radius is not refilled;
--   with no manpower nothing is queued, and the squad is refilled once there is manpower;
--   a squad aboard a transport in the radius is refilled aboard;
--   British only: the HQ truck packed up refills nothing;
--   the rule is still running.
-- Run: python scripts/run-runtime-test.py base_reinforcement_hq --race <race> --timeout 500
if TZ_CASE_LOADED or not TZ_HARNESS_LOADED then return end
TZ_CASE_LOADED = true

local me = Game_GetLocalPlayer()
local race = Player_GetRaceName(me)
local ARMIES = {
	allies = {infantry = "sbps/races/allies/soldiers/rifleman_squad.lua",
		transport = "sbps/races/allies/vehicles/m3_halftrack_squad.lua",
		upgrade = "upgrade/allies/hedgefire_replacement_depot.lua"},
	axis = {infantry = "sbps/races/axis/soldiers/grenadier_squad.lua",
		transport = "sbps/races/axis/vehicles/halftrack_squad.lua",
		upgrade = "upgrade/axis/hedgefire_replacement_depot.lua"},
	axis_panzer_elite = {infantry = "sbps/races/axis_panzer_elite/soldiers/panzer_grenadier_squad.lua",
		transport = "sbps/races/axis_panzer_elite/vehicles/250_light_halftrack_squad.lua",
		upgrade = "upgrade/axis_pe/hedgefire_replacement_depot.lua"},
	allies_commonwealth = {infantry = "sbps/races/allies_commonwealth/soldiers/tommy_squad.lua",
		transport = "sbps/races/allies_commonwealth/vehicles/kangaroo_carrier_squad.lua",
		upgrade = "upgrade/allies_cw/hedgefire_replacement_depot.lua",
		mobile = "upgrade/allies_cw/commonwealth_building_enable_mobile.lua"},
}
local army = ARMIES[race]
local upgrade = nil
local hq = nil
local hqGroup = EGroup_Create("tz_brhq_hq")
local before = {}
local count = 0
local function newGroup(label) count = count + 1 return SGroup_Create("tz_brhq_" .. label .. "_" .. count) end
local function squadOf(sg) return SGroup_GetSpawnedSquadAt(sg, 1) end
local function short(sg) local squad = squadOf(sg) return Squad_GetMax(squad) - Squad_Count(squad) end
local function held(sg) local squad = squadOf(sg) return Squad_IsInHoldEntity(squad) or Squad_IsInHoldSquad(squad) end
local function manpower() return Player_GetResource(me, RT_Manpower) end
local function fromHq(sg) return World_DistancePointToPoint(Squad_GetPosition(squadOf(sg)), hq.position) end
local function describe(sg)
	return Squad_Count(squadOf(sg)) .. "/" .. Squad_GetMax(squadOf(sg)) .. " at " .. string.format("%.1f", fromHq(sg)) .. " m from the HQ"
end
-- A squad of the army's infantry at `position`, with `lose` soldiers killed.
local function shortSquad(sg, position, lose)
	Util_CreateSquads(me, sg, BP_GetSquadBlueprint(army.infantry), position)
	for i = 1, lose do Entity_Kill(Squad_EntityAt(squadOf(sg), 0)) end
end
-- Follows a squad every 0.25 s: soldiers that arrive two at once, manpower drops of 10 or more
-- (an order charged; income only adds), and whether the squad left its hold.
local function watcher(sg)
	local w = {last = nil, jumps = 0, charges = 0, mp = nil, held = true}
	function w.sample()
		local now = Squad_Count(squadOf(sg))
		if w.last ~= nil and now - w.last >= 2 then w.jumps = w.jumps + 1 end
		w.last = now
		local mp = manpower()
		if w.mp ~= nil and w.mp - mp >= 10 then w.charges = w.charges + 1 end
		w.mp = mp
		if not held(sg) then w.held = false end
		return short(sg) == 0
	end
	return w
end

local a, b, c, d, e = newGroup("a"), newGroup("b"), newGroup("c"), newGroup("d"), newGroup("e")
local transport = newGroup("transport")
local wa, wd = watcher(a), watcher(d)
local steps = {
	{name = "setup", run = function()
		for i = 1, World_GetPlayerCount() do
			local player = World_GetPlayerAt(i)
			if player ~= me then AI_Enable(player, false) end
		end
		FOW_RevealAll()
		Player_SetResource(me, RT_Manpower, 3000)
		Player_SetResource(me, RT_Fuel, 500)
		TZ_Log("info", "army " .. tostring(race))
	end},
	{name = "army known", poll = function() return army ~= nil end, timeout = 1, required = true},
	{name = "the Replacement Depot rule is loaded", poll = function()
		return Hedgefire_BaseReinforcement ~= nil and Hedgefire_BaseReinforcement_Hqs ~= nil
	end, timeout = 2, required = true},
	{name = "the upgrade exists", poll = function()
		local ok, found = pcall(BP_GetUpgradeBlueprint, army.upgrade)
		if ok and found ~= nil then upgrade = found end
		return upgrade ~= nil
	end, timeout = 1, required = true},
	{name = "the HQ is found", poll = function()
		local hqs = Hedgefire_BaseReinforcement_Hqs(me)
		if table.getn(hqs) > 0 then hq = hqs[1] end
		return hq ~= nil
	end, timeout = 5, required = true},
	{name = "squad A by the HQ", run = function()
		EGroup_Add(hqGroup, hq.entity)
		TZ_Log("info", "HQ radius " .. hq.radius .. ", " .. string.format("%.1f", World_DistancePointToPoint(hq.position, TZ_NearStart(0, 0))) .. " m from the start")
		shortSquad(a, TZ_NearStart(12, 8), 2)
	end},
	{name = "A placed", wait = 1, run = function()
		TZ_Check("A is inside the HQ's radius", fromHq(a) < hq.radius - 3, describe(a))
	end},
	{name = "no refill without the upgrade", wait = 10, run = function()
		TZ_Check("no refill without the upgrade", short(a) == 2, describe(a))
	end},
	{name = "buy at the HQ", run = function()
		before.manpower, before.fuel, before.ordered = manpower(), Player_GetResource(me, RT_Fuel), World_GetGameTime()
		local ok, problem = pcall(Cmd_Upgrade, hqGroup, upgrade, 1, false)
		TZ_Check("the HQ takes the order", ok, tostring(problem))
	end},
	{name = "charged", wait = 2, run = function()
		local paidManpower, paidFuel = before.manpower - manpower(), before.fuel - Player_GetResource(me, RT_Fuel)
		TZ_Check("the upgrade costs 150 manpower and 25 fuel", paidManpower >= 140 and paidManpower <= 150 and paidFuel >= 20 and paidFuel <= 25,
			string.format("paid %.0f manpower and %.0f fuel, income included", paidManpower, paidFuel))
	end},
	-- Sampling A from here gives the refill's manpower a baseline after the upgrade was paid.
	{name = "owned", poll = function() wa.sample() return Player_HasUpgrade(me, upgrade) end, timeout = 60, required = true},
	{name = "research time", run = function()
		local took = World_GetGameTime() - before.ordered
		TZ_Check("the research takes about 45 s", took >= 43 and took <= 50, string.format("%.1f s", took))
	end},
	{name = "A refills", poll = wa.sample, timeout = 30},
	{name = "A refilled", run = function()
		TZ_Check("A refilled", short(a) == 0, describe(a))
		TZ_Check("one soldier at a time", wa.jumps == 0, wa.jumps .. " jumps")
		TZ_Check("each soldier charged", wa.charges == 2, wa.charges .. " charges")
	end},
	{name = "squad B outside the radius", run = function() shortSquad(b, TZ_NearStart(70, 70), 2) end},
	{name = "B placed", wait = 1, run = function()
		TZ_Check("B is outside the HQ's radius", fromHq(b) > hq.radius + 5, describe(b))
	end},
	{name = "nothing outside the radius", wait = 15, run = function()
		TZ_Check("nothing outside the radius", short(b) == 2 and not Squad_IsReinforcing(squadOf(b)), describe(b))
		SGroup_DestroyAllSquads(b)
	end},
	{name = "no manpower", run = function()
		Player_SetResource(me, RT_Manpower, 0)
		shortSquad(c, TZ_NearStart(12, -8), 2)
	end},
	{name = "nothing queued without manpower", wait = 8, run = function()
		TZ_Check("C is inside the HQ's radius", fromHq(c) < hq.radius - 3, describe(c))
		TZ_Check("nothing queued without manpower", short(c) == 2 and not Squad_IsReinforcing(squadOf(c)) and Squad_GetProductionQueueSize(squadOf(c)) == 0,
			describe(c) .. ", manpower " .. string.format("%.0f", manpower()))
		Player_SetResource(me, RT_Manpower, 3000)
	end},
	{name = "C refills once there is manpower", poll = function() return short(c) == 0 end, timeout = 20},
	{name = "C refilled", run = function() TZ_Check("refilled once there is manpower", short(c) == 0, describe(c)) end},
	{name = "a transport and squad D", run = function()
		Util_CreateSquads(me, transport, BP_GetSquadBlueprint(army.transport), TZ_NearStart(16, 0))
		Util_CreateSquads(me, d, BP_GetSquadBlueprint(army.infantry), TZ_NearStart(10, 2))
	end},
	{name = "D boards", wait = 1, run = function() Cmd_Garrison(d, transport, false, false, true) end},
	{name = "D aboard", poll = function() return held(d) end, timeout = 15, required = true},
	{name = "D loses two", wait = 1, run = function()
		for i = 1, 2 do Entity_Kill(Squad_EntityAt(squadOf(d), 0)) end
		TZ_Log("info", "D " .. describe(d) .. ", the transport " .. string.format("%.1f", World_DistancePointToPoint(Squad_GetPosition(squadOf(transport)), hq.position)) .. " m from the HQ")
	end},
	{name = "D refills aboard", poll = wd.sample, timeout = 25},
	{name = "D refilled", run = function()
		TZ_Check("refilled aboard", short(d) == 0, describe(d))
		TZ_Check("aboard throughout", wd.held and held(d), "held now " .. tostring(held(d)) .. ", throughout " .. tostring(wd.held))
	end},
}
if army ~= nil and army.mobile ~= nil then
	TZ_Append(steps, {
		{name = "pack the truck", run = function()
			local ok, problem = pcall(Cmd_InstantUpgrade, hqGroup, BP_GetUpgradeBlueprint(army.mobile))
			TZ_Log("info", "pack-up upgrade on the HQ truck: " .. (ok and "called" or ("raised " .. tostring(problem))))
		end},
		{name = "E by the packed truck", wait = 3, run = function()
			before.packed = Entity_HasUpgrade(hq.entity, BP_GetUpgradeBlueprint(army.mobile))
			TZ_Log("info", "the truck carries the mobile upgrade: " .. tostring(before.packed))
			shortSquad(e, TZ_NearStart(12, 8), 2)
		end},
		{name = "a packed truck refills nothing", wait = 15, run = function()
			if before.packed then
				TZ_Check("a packed truck refills nothing", short(e) == 2, describe(e))
			else
				TZ_Log("info", "SCAR could not pack the truck: not measured")
			end
		end},
	})
end
TZ_Append(steps, {
	{name = "the rule is still running", run = function()
		TZ_Check("the rule is still running", Rule_Exists(Hedgefire_BaseReinforcement_Tick), "")
	end},
})
TZ_Run(steps)
```

- [x] **Step 2: Run it and see it fail.** The deployed mod is Task 3's. Run:
  `python scripts/run-runtime-test.py base_reinforcement_hq --race allies --timeout 500`.
  Expected: exit 1, `fail` on "the Replacement Depot rule is loaded" (the module does not exist yet).

- [x] **Step 3: Add the string range** in `scripts/lib/localization.js`, after `veterancy`:
  `'base-reinforcement': [19020300, 19020399],`.

- [x] **Step 4: Write `config/base-reinforcement.json`**

```json
{
  "note": "Replacement Depot (docs/base-reinforcement.md): a player upgrade at each army's HQ; while a player owns it, the SCAR rule gives each of their squads that is short of soldiers within an HQ's reinforce radius the game's own reinforcement order, one soldier at a time. Numbers: user decision 2026-11-30.",
  "template": "upgrade/allies/armory_satchel_charge.rgd",
  "template_note": "A stock player upgrade bought at the US HQ with no requirement and no action: owning it is the whole effect, as for this upgrade.",
  "manpower": 150,
  "fuel": 25,
  "seconds": 45,
  "ui_group_position": 12,
  "position_note": "A structure's panel shares its grid with the in-hold abilities of the squads inside (8, 9, 11 in reports/garrison-repair-verification.json); 2 to 5 are building controls and 7 the garrison repair toggle (config/garrison-repair.json); the HQs use 1, 2, 3, 6, 9, 10 and 11 between them. 12 is free on every HQ and is a stock position (23 stock abilities use it).",
  "strings": [
    "Replacement Depot",
    "Squads short of soldiers near your headquarters are reinforced automatically, one soldier at a time, at the normal reinforcement cost and time.",
    "Within the headquarters' reinforcement radius. Each soldier is paid when ordered."
  ],
  "strings_note": "The upgrade's name, help text and extra text, in that order (IDs 19020300 to 19020302).",
  "armies": {
    "allies": {"upgrade": "upgrade/allies/hedgefire_replacement_depot.rgd", "icon": "upgrades\\icon_upgrade_allied_replacement_depot"},
    "axis": {"upgrade": "upgrade/axis/hedgefire_replacement_depot.rgd", "icon": "upgrades\\icon_upgrade_axis_replacement_depot"},
    "axis_panzer_elite": {"upgrade": "upgrade/axis_pe/hedgefire_replacement_depot.rgd", "icon": "upgrades\\icon_upgrade_pnze_replacement_depot"},
    "allies_commonwealth": {"upgrade": "upgrade/allies_cw/hedgefire_replacement_depot.rgd", "icon": "upgrades\\icon_upgrade_cmnw_replacement_depot"}
  },
  "hqs": {
    "rule": "ebps/races/{allies,axis,axis_panzer_elite}/buildings/hq*.rgd except hq_wreck*, and the British HQ trucks below: 33 blueprints, every one with spawner_ext.reinforce_radius > 0. Not the British glider HQs (a doctrine call-in).",
    "count": 33,
    "british": ["ebps/races/allies_commonwealth/vehicles/hq.rgd", "ebps/races/allies_commonwealth/vehicles/hq_reinforcement.rgd"]
  },
  "scar": {
    "template": "scripts/templates/base-reinforcement.scar",
    "module": "Data/scar/hedgefire_base_reinforcement.scar",
    "interval": 1.0
  }
}
```

- [x] **Step 5: Write the layer `scripts/lib/base-reinforcement.js`**

```javascript
'use strict';
// Base reinforcement: the HQ layer. Design: docs/base-reinforcement.md; numbers:
// config/base-reinforcement.json.
//
// `applyHq(relative, data)` offers the army's Replacement Depot at one HQ: it puts the upgrade in the
// first free `upgrade_ext.standard_upgrades` slot. Every build that writes an HQ file applies it
// before encoding, so an HQ that two features change carries both: build-garrison-repair.js applies
// it to the HQs it writes, build-base-reinforcement.js writes the HQs no other feature writes, and
// `build-base-reinforcement.js --check` verifies every HQ file in the mod source (as
// scripts/lib/veterancy.js does for squads).
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const lib = require('./rgd-edit');

const config = JSON.parse(fs.readFileSync(path.join(lib.kit, 'config/base-reinforcement.json'), 'utf8'));
const MAIN_HQ = /^ebps\/races\/(allies|axis|axis_panzer_elite)\/buildings\/hq(?!_wreck)[^/]*\.rgd$/;

const armyOf = relative => /^ebps\/races\/([^/]+)\//.exec(relative)?.[1];
const isHq = relative => MAIN_HQ.test(relative) || config.hqs.british.includes(relative);
const luaRef = relative => relative.replace(/\.rgd$/, '.lua').replaceAll('/', '\\');
const upgradeRef = army => luaRef(config.armies[army].upgrade);
const UPGRADE_REFS = new Set(Object.keys(config.armies).map(upgradeRef));
const optional = (table, name) => table?.entries?.find(entry => entry.name === name)?.value;
const slotNumber = name => Number(/^upgrade_(\d+)$/.exec(name ?? '')?.[1]);

// Adds the army's upgrade to one HQ's attribute data in place; returns the slot used, or null for
// a file that is not an HQ.
function applyHq(relative, data) {
  if (!isHq(relative)) return null;
  const ref = upgradeRef(armyOf(relative));
  const slots = lib.fieldAt(data, ['upgrade_ext', 'standard_upgrades']).value.entries.filter(e => slotNumber(e.name));
  assert(!slots.some(slot => slot.value === ref), `${relative}: already offers ${ref}`);
  const free = slots.filter(slot => slot.value === '').sort((x, y) => slotNumber(x.name) - slotNumber(y.name))[0];
  assert(free, `${relative}: no free upgrade slot`);
  free.value = ref;
  return free.name;
}

// A copy of the data without this layer (for --check).
function strip(data) {
  const copy = structuredClone(data);
  for (const slot of optional(optional(copy, 'upgrade_ext'), 'standard_upgrades')?.entries ?? []) {
    if (UPGRADE_REFS.has(slot.value)) slot.value = '';
  }
  return copy;
}

module.exports = {config, isHq, armyOf, upgradeRef, applyHq, strip};
```

- [x] **Step 6: Apply the layer in `build-garrison-repair.js`.** At the top, after
  `const veterancy = require('./lib/veterancy');`, add
  `const baseReinforcement = require('./lib/base-reinforcement');`. In the `structureFiles` map,
  after the line `const slot = addToFirstFree(lib.fieldAt(data, ['ability_ext', 'abilities']).value, 'ability', toggleRef, relative);`, add:

```javascript
  // The HQs offer the Replacement Depot too (scripts/lib/base-reinforcement.js;
  // build-base-reinforcement.js --check verifies it).
  baseReinforcement.applyHq(relative, data);
```

- [x] **Step 7: Write `scripts/templates/base-reinforcement.scar`**

```lua
----------------------------------------------------------------------------------------------------
-- Base reinforcement: the Replacement Depot rule (docs/base-reinforcement.md).
--
-- Generated by scripts/build-base-reinforcement.js from scripts/templates/base-reinforcement.scar
-- and config/base-reinforcement.json. Edit the template, not the copy in the mod's Data\scar folder.
-- Imported by the mod's copy of the stock scarutil.scar (scripts/lib/scarutil.js), so it runs in
-- every mission, skirmish and multiplayer game, in step on every peer.
--
-- Every interval, for each player who owns their army's Replacement Depot: each of their squads
-- that is short of soldiers, not reinforcing, accepted by the engine's own reinforcement check and
-- within the reinforce radius of one of their HQs gets the game's own order for one soldier. The
-- engine charges and trains it, and refuses what the Reinforce button would refuse (retreating,
-- too little manpower, population). Held squads are seated by Hedgefire's engine module.
-- An error stops this rule only and is reported in the SCAR log (Hedgefire_BaseReinforcement_Tick).
----------------------------------------------------------------------------------------------------

Hedgefire_BaseReinforcement = {
--@DATA@--
}

-- The player's HQs, each as {entity, position, radius}. The British HQ is a truck, an entity of a
-- squad, so squads are searched as well as the player's entities; each entity counts once.
function Hedgefire_BaseReinforcement_Hqs(player)
	local data = Hedgefire_BaseReinforcement
	local found = {}
	local seen = {}
	local function consider(entity)
		local id = Entity_GetGameID(entity)
		if seen[id] then return end
		seen[id] = true
		local blueprint = Entity_GetBlueprint(entity)
		for i = 1, table.getn(data.hqs) do
			if blueprint == data.hqs[i].blueprint then
				table.insert(found, {entity = entity, position = Entity_GetPosition(entity), radius = data.hqs[i].radius})
				return
			end
		end
	end
	EGroup_ForEach(Player_GetEntities(player), function(gid, idx, entity) consider(entity) end)
	SGroup_ForEach(Player_GetSquads(player), function(gid, idx, squad)
		if Squad_Count(squad) > 0 then consider(Squad_EntityAt(squad, 0)) end
	end)
	return found
end

function Hedgefire_BaseReinforcement_NearHq(hqs, position)
	for i = 1, table.getn(hqs) do
		if World_DistancePointToPoint(hqs[i].position, position) <= hqs[i].radius then return true end
	end
	return false
end

function Hedgefire_BaseReinforcement_Step()
	local data = Hedgefire_BaseReinforcement
	local order = SGroup_CreateIfNotFound("hedgefire_base_reinforcement")
	for p = 1, World_GetPlayerCount() do
		local player = World_GetPlayerAt(p)
		local upgrade = data.upgrades[Player_GetRaceName(player)]
		if upgrade ~= nil and Player_HasUpgrade(player, upgrade) then
			local hqs = Hedgefire_BaseReinforcement_Hqs(player)
			if table.getn(hqs) > 0 then
				SGroup_ForEach(Player_GetSquads(player), function(gid, idx, squad)
					local size = Squad_Count(squad)
					if size > 0 and size < Squad_GetMax(squad) and not Squad_IsReinforcing(squad)
						and Squad_CanInstantReinforceNow(squad)
						and Hedgefire_BaseReinforcement_NearHq(hqs, Squad_GetPosition(squad)) then
						SGroup_Clear(order)
						SGroup_Add(order, squad)
						Cmd_ReinforceUnit(order, 1)
					end
				end)
			end
		end
	end
end

-- A SCAR error in a rule pauses every script of the game, so an error here is reported in the
-- SCAR log once and stops this rule only.
function Hedgefire_BaseReinforcement_Tick()
	local ok, problem = pcall(Hedgefire_BaseReinforcement_Step)
	if not ok then
		print("Hedgefire base reinforcement: the SCAR rule stopped after an error: " .. tostring(problem))
		Rule_Remove(Hedgefire_BaseReinforcement_Tick)
	end
end

function Hedgefire_BaseReinforcement_Init()
	if not Rule_Exists(Hedgefire_BaseReinforcement_Tick) then
		Rule_AddInterval(Hedgefire_BaseReinforcement_Tick, Hedgefire_BaseReinforcement.interval)
	end
end

Scar_AddInit(Hedgefire_BaseReinforcement_Init)
```

  The build fills the data block (tab-indented, LF endings, as the garrison repair data), for
  example:

```lua
	interval = 1,
	-- The army's Replacement Depot, by Player_GetRaceName.
	upgrades = {
		allies = BP_GetUpgradeBlueprint("upgrade/allies/hedgefire_replacement_depot.lua"),
		axis = BP_GetUpgradeBlueprint("upgrade/axis/hedgefire_replacement_depot.lua"),
		axis_panzer_elite = BP_GetUpgradeBlueprint("upgrade/axis_pe/hedgefire_replacement_depot.lua"),
		allies_commonwealth = BP_GetUpgradeBlueprint("upgrade/allies_cw/hedgefire_replacement_depot.lua"),
	},
	-- Every HQ blueprint with its reinforce radius (33).
	hqs = {
		{blueprint = BP_GetEntityBlueprint("ebps/races/allies/buildings/hq.lua"), radius = 25},
	},
```

- [x] **Step 8: Add the import.** In `config/scarutil.json`, `imports` becomes
  `["import(\"hedgefire_garrison_repair.scar\")", "import(\"hedgefire_base_reinforcement.scar\")"]`.

- [x] **Step 9: Write `scripts/build-base-reinforcement.js`**

```javascript
'use strict';
// Base reinforcement: the Replacement Depot (docs/base-reinforcement.md). A player upgrade at each
// army's HQ (150 manpower, 25 fuel, 45 s); while a player owns it, a SCAR rule gives each of their
// squads that is short of soldiers within an HQ's reinforce radius the game's own reinforcement
// order, one soldier at a time. Reinforcement from inside a hold is the engine module's part
// (scripts/build-engine-dll.py). Settings: config/base-reinforcement.json. In-game test:
// tests/runtime/cases/base_reinforcement_hq.scar.
//
//   node scripts/build-base-reinforcement.js --write   build upgrades, the HQs no other build writes, strings, SCAR
//   node scripts/build-base-reinforcement.js --check   verify the mod source matches the plan
//
// Writes:
// - upgrade/<army folder>/hedgefire_replacement_depot.rgd for the four armies, from a stock player
//   upgrade with no requirement and no action: owning it is the whole effect;
// - the HQ files no other build writes, each the stock file with the HQ layer
//   (scripts/lib/base-reinforcement.js). build-garrison-repair.js applies the same layer to the HQs
//   it writes; --check verifies that every HQ in the mod source carries it;
// - the `base-reinforcement` strings, Data/scar/hedgefire_base_reinforcement.scar from
//   scripts/templates/base-reinforcement.scar, the mod's scarutil.scar (scripts/lib/scarutil.js);
// - reports/base-reinforcement-verification.json (with --write).
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const lib = require('./lib/rgd-edit');
const localization = require('./lib/localization');
const scarutil = require('./lib/scarutil');
const layer = require('./lib/base-reinforcement');

const args = process.argv.slice(2);
assert(args.length === 1 && ['--write', '--check'].includes(args[0]), 'Use --write or --check');
const write = args[0] === '--write';
const config = layer.config;
const NO_ACTION = 'action\\upgrade_action\\no_action.lua';
const REQUIRED_NONE = 'requirements\\required_none.lua';
const firstId = localization.firstId('base-reinforcement');
const get = (table, name) => table?.entries?.find(entry => entry.name === name)?.value;
const tables = table => (table?.entries ?? []).filter(entry => entry.type === 100 || entry.type === 101);
const refs = table => (table?.entries ?? []).filter(e => e.name !== '$REF' && typeof e.value === 'string' && e.value).map(e => e.value);
const toRelative = ref => ref.replaceAll('\\', '/').replace(/\.lua$/, '.rgd');
const luaPath = relative => relative.replace(/\.rgd$/, '.lua');
const luaNumber = value => String(Number(value.toPrecision(6)));
const sourceOrVanilla = relative => fs.existsSync(path.join(lib.source, relative)) ? lib.readSource(relative) : lib.readVanilla(relative);
const walk = folder => fs.readdirSync(folder, {withFileTypes: true}).flatMap(entry =>
  entry.isDirectory() ? walk(path.join(folder, entry.name)) : entry.name.endsWith('.rgd') ? [path.join(folder, entry.name)] : []);

// --- Upgrades ------------------------------------------------------------------------------
assert.equal(config.strings.length, 3, 'Three strings: name, help text, extra text');
const upgradeFiles = Object.entries(config.armies).map(([army, spec]) => {
  const original = lib.readVanilla(config.template);
  const data = structuredClone(lib.parse(original).gameData);
  const bag = lib.field(data, 'upgrade_bag').value;
  assert(tables(lib.field(bag, 'actions').value).every(a => a.value.reference === NO_ACTION), `${config.template}: has an action`);
  assert(tables(lib.field(bag, 'requirements').value).every(r => r.value.reference === REQUIRED_NONE), `${config.template}: has a requirement`);
  assert.equal(get(bag, 'owner_type'), 'player', `${config.template}: not a player upgrade`);
  const cost = lib.fieldAt(bag, ['time_cost', 'cost']).value;
  for (const resource of cost.entries.filter(e => e.name !== '$REF')) lib.setField(cost, resource.name, 0);
  lib.setField(cost, 'manpower', config.manpower);
  lib.setField(cost, 'fuel', config.fuel);
  lib.setField(lib.field(bag, 'time_cost').value, 'time_seconds', config.seconds);
  lib.setField(bag, 'ui_group_position', config.ui_group_position);
  lib.setField(bag, 'has_speech_code', false);
  const ui = lib.field(bag, 'ui_info').value;
  lib.setField(ui, 'icon_name', spec.icon);
  lib.setField(ui, 'hotkey_name', '');
  lib.setField(ui, 'screen_name', firstId);
  lib.setField(ui, 'help_text', firstId + 1);
  lib.setField(ui, 'extra_text', firstId + 2);
  return {relative: spec.upgrade, army, candidate: lib.rebuild(original, data)};
});

// --- HQs -----------------------------------------------------------------------------------
const hqs = walk(path.join(lib.vanilla, 'ebps', 'races')).map(file => path.relative(lib.vanilla, file).replaceAll('\\', '/')).filter(layer.isHq).sort();
assert.equal(hqs.length, config.hqs.count, `${config.hqs.count} HQ blueprints, found ${hqs.length}`);
const garrison = lib.readConfig('garrison-repair.json');
const garrisonReport = JSON.parse(fs.readFileSync(path.join(lib.kit, 'reports/garrison-repair-verification.json'), 'utf8'));
// The button's position must be free on every HQ's panel, which also shows the building controls,
// the garrison repair toggle and the in-hold abilities of the squads inside.
const position = config.ui_group_position;
assert(!garrison.toggle.reserved_positions.includes(position), `Position ${position} is a building control`);
assert.notEqual(garrison.toggle.ui_group_position, position, `Position ${position} is the garrison repair toggle`);
assert(!Object.keys(garrisonReport.toggle.in_hold_squad_positions).map(Number).includes(position), `Position ${position} is an in-hold squad ability`);
// The command-card position of a squad, ability or upgrade blueprint (null when it has no file).
function positionOf(ref, bagName) {
  const relative = toRelative(ref);
  if (!fs.existsSync(path.join(lib.source, relative)) && !fs.existsSync(path.join(lib.vanilla, relative))) return null;
  return get(get(lib.parse(sourceOrVanilla(relative)).gameData, bagName), 'ui_group_position');
}
const hqChecks = hqs.map(relative => {
  const data = lib.parse(lib.readVanilla(relative)).gameData;
  const radius = get(get(data, 'spawner_ext'), 'reinforce_radius');
  assert(radius > 0, `${relative}: no reinforce radius`);
  const shown = [
    ...refs(get(get(data, 'spawner_ext'), 'squad_table')).map(ref => [ref, 'squad_ui_ext']),
    ...refs(get(get(data, 'ability_ext'), 'abilities')).map(ref => [ref, 'ability_bag']),
    ...['standard_upgrades', 'addon_upgrades'].flatMap(table => refs(get(get(data, 'upgrade_ext'), table)).map(ref => [ref, 'upgrade_bag'])),
  ];
  for (const [ref, bagName] of shown) assert.notEqual(positionOf(ref, bagName), position, `${relative}: ${ref} uses position ${position}`);
  return {relative, radius};
});
// The HQs no other build writes (the British trucks, and hq_sp_hells_highway, which garrison repair
// leaves out): this build writes them, each the stock file with the layer.
const writtenByGarrison = new Set(garrisonReport.files.map(file => file.file));
const hqFiles = hqs.filter(relative => !writtenByGarrison.has(relative)).map(relative => {
  const original = lib.readVanilla(relative);
  const data = structuredClone(lib.parse(original).gameData);
  const slot = layer.applyHq(relative, data);
  return {relative, slot, candidate: lib.rebuild(original, data)};
});

// --- SCAR ----------------------------------------------------------------------------------
const scarData = [
  `\tinterval = ${luaNumber(config.scar.interval)},`,
  '\t-- The army\'s Replacement Depot, by Player_GetRaceName.',
  '\tupgrades = {',
  ...Object.entries(config.armies).map(([army, spec]) => `\t\t${army} = BP_GetUpgradeBlueprint("${luaPath(spec.upgrade)}"),`),
  '\t},',
  `\t-- Every HQ blueprint with its reinforce radius (${hqChecks.length}).`,
  '\thqs = {',
  ...hqChecks.map(hq => `\t\t{blueprint = BP_GetEntityBlueprint("${luaPath(hq.relative)}"), radius = ${luaNumber(hq.radius)}},`),
  '\t},',
].join('\n') + '\n';
const DATA_MARK = '--@DATA@--\n';
const scarTemplate = fs.readFileSync(path.join(lib.kit, config.scar.template), 'latin1');
assert.equal(scarTemplate.split(DATA_MARK).length, 2, `${config.scar.template}: one ${DATA_MARK.trim()} line`);
assert(!scarTemplate.includes('\r'), `${config.scar.template}: LF line endings`);
const importLine = `import("${path.basename(config.scar.module)}")`;
assert(scarutil.imports(importLine), `config/scarutil.json lacks ${importLine}`);
const dataFiles = [{relative: config.scar.module, text: scarTemplate.replace(DATA_MARK, scarData)}, {relative: scarutil.path, text: scarutil.build()}];
const dataPath = relative => path.join(lib.kit, 'workspace/Hedgefire', relative);

// --- Write or verify -----------------------------------------------------------------------
const files = [...upgradeFiles, ...hqFiles];
const reportPath = path.join(lib.kit, 'reports/base-reinforcement-verification.json');
const previousReport = fs.existsSync(reportPath) ? JSON.parse(fs.readFileSync(reportPath, 'utf8')) : null;
const previousFiles = new Map((previousReport?.files ?? []).map(item => [item.file, item.sha256]));
// scarutil.scar is shared with garrison repair: either build's earlier text may be replaced.
const knownData = new Set([...(garrisonReport.data_files ?? []), ...(previousReport?.data_files ?? [])].map(item => `${item.file}|${item.sha256}`));
if (write) {
  for (const file of files) {
    const filename = path.join(lib.source, file.relative);
    const earlier = fs.existsSync(filename) && lib.sha(fs.readFileSync(filename)) === previousFiles.get(file.relative) ? [fs.readFileSync(filename)] : [];
    lib.writeSource(file.relative, file.candidate, earlier);
  }
  localization.writeFeatureStrings('base-reinforcement', config.strings, previousReport?.strings ? [previousReport.strings] : []);
  for (const {relative, text} of dataFiles) {
    const filename = dataPath(relative);
    if (fs.existsSync(filename)) {
      const current = fs.readFileSync(filename);
      assert(current.toString('latin1') === text || knownData.has(`${relative}|${lib.sha(current)}`), `Review independently modified ${relative}`);
    }
    fs.mkdirSync(path.dirname(filename), {recursive: true});
    fs.writeFileSync(filename, text, 'latin1');
  }
}

const failures = [];
const verify = (ok, message) => { if (!ok) failures.push(message); };
for (const file of files) {
  const filename = path.join(lib.source, file.relative);
  verify(fs.existsSync(filename) && fs.readFileSync(filename).equals(file.candidate), `Source differs from the plan: ${file.relative}`);
}
// Every HQ in the mod source carries the current layer, whoever wrote it.
for (const relative of hqs) {
  const filename = path.join(lib.source, relative);
  if (!fs.existsSync(filename)) { failures.push(`${relative}: not in the mod source`); continue; }
  const current = lib.parse(fs.readFileSync(filename)).gameData;
  const again = layer.strip(current);
  layer.applyHq(relative, again);
  verify(JSON.stringify(lib.canonical(again)) === JSON.stringify(lib.canonical(current)), `${relative} lacks the Replacement Depot layer: rebuild the feature that writes it`);
}
try { localization.checkFeatureStrings('base-reinforcement', config.strings); } catch (error) { failures.push(error.message); }
for (const {relative, text} of dataFiles) {
  verify(fs.existsSync(dataPath(relative)) && fs.readFileSync(dataPath(relative), 'latin1') === text, `${relative} differs from the plan`);
}
if (fs.existsSync(dataPath(config.scar.module))) {
  const module = fs.readFileSync(dataPath(config.scar.module), 'latin1');
  const listed = [...module.matchAll(/BP_GetEntityBlueprint\("([^"]+)"\)/g)].map(m => m[1].replace(/\.lua$/, '.rgd'));
  verify(JSON.stringify(listed.sort()) === JSON.stringify(hqs), `${config.scar.module}: lists other HQs than the ${hqs.length} blueprints`);
  for (const needed of ['Scar_AddInit(Hedgefire_BaseReinforcement_Init)', 'pcall(Hedgefire_BaseReinforcement_Step)', 'Squad_CanInstantReinforceNow(squad)', 'Cmd_ReinforceUnit(order, 1)']) {
    verify(module.includes(needed), `${config.scar.module}: missing ${needed}`);
  }
}
if (fs.existsSync(dataPath(scarutil.path))) {
  const lines = fs.readFileSync(dataPath(scarutil.path), 'latin1').split(/\r?\n/);
  verify(lines.filter(line => line === importLine).length === 1, `${scarutil.path}: imports ${importLine} once`);
}

if (write && !failures.length) {
  const report = {
    ok: true, design: 'docs/base-reinforcement.md', base: 'Original Tales of Valor 2.602',
    upgrade: {template: config.template, manpower: config.manpower, fuel: config.fuel, seconds: config.seconds,
      ui_group_position: position, position_note: config.position_note,
      files: upgradeFiles.map(({relative, army}) => ({file: relative, army, icon: config.armies[army].icon}))},
    hqs: hqChecks.map(({relative, radius}) => ({file: relative, radius,
      written_by: writtenByGarrison.has(relative) ? 'build-garrison-repair.js' : 'build-base-reinforcement.js',
      slot: hqFiles.find(file => file.relative === relative)?.slot ?? null})),
    scar: {module: config.scar.module, import: importLine, interval: config.scar.interval},
    files: files.map(({relative, candidate}) => ({file: relative, sha256: lib.sha(candidate)})),
    data_files: dataFiles.map(({relative, text}) => ({file: relative, sha256: lib.sha(Buffer.from(text, 'latin1'))})),
    strings: localization.featureEntries('base-reinforcement'),
    runtime_test: 'python scripts/run-runtime-test.py base_reinforcement_hq --race <race> (tests/runtime/cases/base_reinforcement_hq.scar)',
  };
  fs.writeFileSync(reportPath, JSON.stringify(report, null, 2) + '\n');
}
if (failures.length) {
  console.error(failures.map(failure => `FAIL ${failure}`).join('\n'));
  process.exit(1);
}
console.log(JSON.stringify({ok: true, mode: write ? 'source written' : 'source verified', upgrades: upgradeFiles.length,
  hqs: {total: hqs.length, written_here: hqFiles.map(file => file.relative), by_garrison_repair: hqs.length - hqFiles.length},
  data_files: dataFiles.length}, null, 2));
```

- [x] **Step 10: See the check fail.** `node scripts/build-base-reinforcement.js --check`. Expected:
  exit 1 with `FAIL Source differs from the plan` for the four upgrades and the three HQs, `lacks
  the Replacement Depot layer` for the 30 garrison HQs, the strings and the two data files.

- [x] **Step 11: Build.** `node scripts/build-garrison-repair.js --write` (rewrites its 30 HQs with the
  layer and its scarutil.scar with both imports), `node scripts/build-base-reinforcement.js --write`,
  then `node scripts/build-garrison-repair.js --check`, `node scripts/build-base-reinforcement.js --check`,
  `node scripts/build-veterancy.js --check`, `node scripts/verify-toolchain.js`. Expected: all pass;
  verify-toolchain rebuilds every stock file byte for byte.

- [x] **Step 12: Deploy and run, four armies.** `python scripts/manage.py deploy`,
  `python scripts/manage.py check`, then
  `python scripts/run-runtime-test.py base_reinforcement_hq --race allies --timeout 500` and the
  same with `--race axis`, `--race axis_panzer_elite`, `--race allies_commonwealth`. Expected:
  every check passes in each; the run's scarlog has no "rule stopped". A failing link is debugged
  with `superpowers:systematic-debugging` before anything changes.

- Rulings while running: (1) `build-garrison-repair.js` reads each structure back and asserted that
  only its ability list differs from vanilla; it now compares with the Replacement Depot layer
  stripped (`baseReinforcement.strip`), as the layer's own check verifies it. (2) The case first
  failed "nothing queued without manpower" (run `20261201T063654Z`): income (about 4 manpower a
  second, `probe_reinforce`) bought a soldier within the 8 s wait. The case now holds the manpower
  at 0 at every 0.25 s sample; nothing was ever queued, so the engine refuses an order it cannot
  pay. Results: US 26 of 26 (`20261201T064046Z`), Wehrmacht 26 of 26 (`20261201T064402Z`), Panzer
  Elite 26 of 26 (`20261201T064732Z`), British 27 of 27 with the packed truck (`20261201T065116Z`).
- [x] **Step 13: Start-up check.** HQ files changed: `python scripts/run-runtime-test.py --boots 20`.
  Expected: 0 start-up crashes. A crash loading `hq_sp_hells_highway` (the cause of the revision 8
  crashes, `runtime-testing.md`) is a reason to leave that campaign HQ out of the layer; record it
  as a ruling.

- [x] **Step 14: Commit** (after `python scripts/check-identity.py --tracked --git` exits 0)

```powershell
git add tests/runtime/cases/base_reinforcement_hq.scar scripts/lib/localization.js config/base-reinforcement.json scripts/lib/base-reinforcement.js scripts/build-garrison-repair.js scripts/templates/base-reinforcement.scar config/scarutil.json scripts/build-base-reinforcement.js workspace/Hedgefire/DataAttrib workspace/Hedgefire/Locale workspace/Hedgefire/Data/scar reports/base-reinforcement-verification.json reports/garrison-repair-verification.json
git commit -m "feat: Replacement Depot, an HQ upgrade that reinforces short squads near the HQ"
```

### Task 6: Reinforcement from inside, every army

**Files:**
- Create: `tests/runtime/cases/base_reinforcement_hold.scar`

- [x] **Step 1: Write the case.** Per army (table by `Player_GetRaceName`), every check names the army
  and the hold; members' distances from the hold and `Squad_IsInHoldEntity`/`Squad_IsInHoldSquad` say
  inside:
  1. **US:** converted house (`plaster_2x1_01`, `upgrade/convert_ambient_building.lua`) at
     `TZ_NearStart(70, -30)` with Riflemen three short; M3 halftrack at `TZ_NearStart(40, 75)` with
     Riflemen three short; a converted big house (`alms_brick_2x3_01`) with a full Riflemen squad and
     an HMG team (`allies/soldiers/heavy_machine_gun_section.lua`) one short.
  2. **Wehrmacht:** converted house with Grenadiers; `axis_defense_01` bought
     (`Cmd_InstantUpgrade(me, ...)`), then `ebps/races/axis/buildings/axis_bunker.lua` at
     `TZ_NearStart(25, 100)` with Grenadiers; the 251 (`axis/vehicles/halftrack_squad.lua`) with
     Grenadiers; an HMG team (`axis/soldiers/heavy_machine_gun_section.lua`) in the big house.
  3. **Panzer Elite:** converted house (`convert_ambient_building_panzer_elite.lua`) and the 250
     (`axis_panzer_elite/vehicles/250_light_halftrack_squad.lua`), Panzer Grenadiers.
  4. **British:** a Kangaroo carrier and a Bren carrier (`allies_commonwealth/vehicles/kangaroo_carrier_squad.lua`,
     `bren_carrier_squad.lua`) at `TZ_NearStart(14, -8)` (inside the HQ truck's radius) with a Tommy
     section aboard, and a house near the HQ (`TZ_NearStart(18, 10)`; the British cannot convert it,
     a held neutral house is fine) with a Tommy section.
  For each held squad: `Cmd_ReinforceUnit(sg, n)` for the missing soldiers; checks: queued and charged
  (manpower falls), the squad full within `n * 8` s, still held throughout (sampled every 0.25 s,
  never unheld), every other squad in the same hold still inside at full strength, then
  `Cmd_UngarrisonSquad` and every member out within 5 s. Then the edges, US only: a halftrack with
  12 of 12 refuses the order (queue 0); a reinforced squad whose house is destroyed
  (`EGroup_DestroyAllEntities` on the house) while an order is queued: the squad ends outside, the
  game keeps running, the order completes or is refunded (log which). Then the combat comparison
  (US and Wehrmacht): `probe_reinforce_held_combat`'s two phases, both must hurt the enemy.
- [x] **Step 2: Run per army.** `python scripts/run-runtime-test.py base_reinforcement_hold --race allies --timeout 600`,
  then `axis`, `axis_panzer_elite`, `allies_commonwealth`. Expected: every check passes. A failing
  hold kind is debugged with `superpowers:systematic-debugging` before anything changes.
- Results and rulings while running: the first run (`20261201T070913Z`) found two engine defects,
  fixed in the engine build (spec, "What the patch changes"); a machine gun team seated in a
  house's inside places beside another squad ignores `Cmd_UngarrisonSquad` even unreinforced
  (`probe_reinforce_held_team_weapon`), so the case seats the teams alone. US 35 of 35
  (`20261201T081043Z`), Wehrmacht 39 of 39 (`20261201T081511Z`), Panzer Elite 16 of 16
  (`20261201T081924Z`), British 23 of 23 (`20261201T082114Z`).
- [x] **Step 3: Commit**

```powershell
git add tests/runtime/cases/base_reinforcement_hold.scar
git commit -m "test: reinforcement from inside for all four armies"
```

### Task 7: What the player sees

**Files:**
- Create: `tests/runtime/cases/ui_base_reinforcement.scar`

- [x] **Step 1: The HQ button.** The case selects the tester's HQ (`Misc_SelectEntity` on the HQ
  entity found as in the rule) and captures the command card, for each army
  (`--race`). Look at each capture: the Replacement Depot button at position 4 (12 turned out to be the rally point), its icon (Task 8's;
  before Task 8 the button may show a missing texture, so run this step again after Task 8).
- [x] **Step 2: The Reinforce button of a held squad, by posted clicks** (allowed on 2026-11-30), as
  measured in run `20261130T211702Z`: run `probe_reinforce_held_ui` in the background, wait for
  `PHASE HOUSE` in the newest scarlog, capture the game window (`mcp__windows-ui__capture_window`),
  click the occupant badge (window coordinates about 1422, 1295 on this PC's 2560 x 1421 client),
  capture, click the Reinforce button (about 1840, 1212), and read the log: the house squad grows by
  one, held. Repeat for the halftrack phase. Report the run id and the captures.
- Results: the button shows at position 4 with its army's icon on all four HQs (runs
  `20261201T082749Z`, `20261201T082910Z`, `20261201T083018Z`, `20261201T083129Z`); posted clicks
  (run `20261201T083259Z`): the house squad 3 to 4 with one press, the halftrack's squad 3 to 5
  with two, each charged, held throughout.
- [x] **Step 3: Commit**

```powershell
git add tests/runtime/cases/ui_base_reinforcement.scar
git commit -m "test: captures of the Replacement Depot button"
```

### Task 8: The icons

**Files:**
- Create: `scripts/lib/rgt_icons.py` (moved code), `scripts/export-upgrade-icons.py`,
  `design/hedgefire/base-reinforcement/*.png|*.json`
- Modify: `scripts/export-veterancy-icons.py` (imports the moved encoder)
- Generated: `workspace/Hedgefire/Data/art/ui/ingame/upgrades/icon_upgrade_{allied,axis,pnze,cmnw}_replacement_depot.rgt`,
  `reports/upgrade-icons.json`

- [x] **Step 1: References.** Extract the four families' stock icons:
  `tools\art-venv\Scripts\python.exe scripts\inspect-ui-assets.py --extract --pattern "(?i)art/ui/ingame/upgrades/icon_upgrade_(allied|axis|pnze|cmnw)_"`.
  Pick for each army two to four HQ or research upgrade icons (US: `icon_upgrade_allied_demolitions`
  and other `icon_upgrade_allied_*`; Wehrmacht: `icon_upgrade_axis_*`; Panzer Elite:
  `icon_upgrade_pnze_defensive_operations`, `icon_upgrade_pnze_incendiary_grenades`; British:
  `icon_upgrade_cmnw_hq_speed`, `icon_upgrade_cmnw_secured_resourcing`) and render them enlarged
  (`scripts/preview-rgt.py`) as Codex references.
- [x] **Step 2: Codex masters** (`codex-imagegen` skill; read Codex's prompting guide first). One
  square master per army, `design/hedgefire/base-reinforcement/icon_upgrade_<prefix>_replacement_depot.png`
  with its prompt in `.json`: the army's references as Image 1..n; "a new upgrade icon in exactly
  this family: same frame, palette, lighting, line weight and rendering; subject: replacements
  joining the HQ (soldiers' silhouettes marching in with a plus sign)"; nothing else. Review each at
  64 x 64 beside its references (frame, palette, contrast, readability at icon size); redo until it
  could pass for a stock icon of the army. Record each attempt's verdict in the `.json`.
- [x] **Step 3: Move the encoder.** Move `from_master`, `dxt_pixels`, `dds_image`, `alpha_levels`,
  `colour_levels`, `to565`, `block_error`, `direct_block`, `refine_dxt5` and `encode` from
  `scripts/export-veterancy-icons.py` into `scripts/lib/rgt_icons.py` unchanged; import them back in
  the veterancy export. Run `tools\art-venv\Scripts\python.exe scripts\export-veterancy-icons.py --check`.
  Expected: passes (its textures unchanged).
- [x] **Step 4: Write `scripts/export-upgrade-icons.py`** (`--write` / `--check`): for each master,
  `from_master(master, (64, 64))` then `encode(image, template)` with the family's stock icon as the
  template (format, size and chunk layout stay stock), written to the target above; report the master
  and texture SHA-256 in `reports/upgrade-icons.json`; `--check` re-encodes and compares.
- [x] **Step 5: Export, deploy, look.** `--write`, `--check`, `manage.py deploy`, then Task 7 step 1
  again: each HQ's capture shows the new icon, crisp, in its family.
- Rulings while running: (1) the encoder moved to `scripts/rgt_icons.py`, not `scripts/lib/`:
  the kit's Python modules live beside the scripts (`window_capture.py`, `sgb.py`) and
  `scripts/lib/` holds the Node modules. (2) Codex draws the subject only, leaving the top right
  corner empty; the export fits the subject into the icon and lays the stock upgrade badge over
  it, lifted from the FG42 icon where it stands clear (config `icons.badge`), so the badge is
  pixel for pixel the stock one. (3) The Wehrmacht family's references are its phase research
  icons and the MG42 upgrade. (4) The white plus is a little larger than the stock pictograms;
  kept, as it reads well at 64 x 64. Panzer Elite needed a third Codex run (the first stopped at
  600 s, the second made no image).
- [x] **Step 6: Commit**

```powershell
git add scripts/lib/rgt_icons.py scripts/export-veterancy-icons.py scripts/export-upgrade-icons.py design/hedgefire/base-reinforcement workspace/Hedgefire/Data/art/ui/ingame/upgrades reports/upgrade-icons.json
git commit -m "feat: Replacement Depot icons in each army's family"
```

### Task 9: Documentation

**Files:**
- Modify: `docs/base-reinforcement.md` (status: built; results; rulings), `docs/changes.md`,
  `README.md`, `docs/hedgefire-design.md` (section 9, release content: the engine module),
  `docs/blitzkrieg-architecture.md` (audit table row)

- [x] **Step 1: `docs/changes.md`.** Gameplay:
  `| Squads inside a structure or vehicle can be reinforced wherever they could be outside, with the game's own Reinforce button; the new soldiers take their places inside | 2026-12-01 | next | [base-reinforcement.md](base-reinforcement.md) |`
  and `| Replacement Depot, a new HQ upgrade for all four armies (150 manpower, 25 fuel, 45 s): squads short of soldiers near the HQ are reinforced automatically at the normal cost and time | 2026-12-01 | next | [base-reinforcement.md](base-reinforcement.md) |`.
  Distribution: `| Hedgefire runs on its own copy of the game's engine module, Hedgefire\HedgefireMod.dll, shipped with the mod; the stock WW2Mod.dll stays untouched | 2026-12-01 | next | [base-reinforcement.md](base-reinforcement.md) |`.
- [x] **Step 2: The spec.** Status to "built on <date> by this plan; not released"; a "Verified" section
  with every case, army, check count and run id; rulings made during the run.
- [x] **Step 3: README** (a feature paragraph after the veterancy one, pointing to the spec; the layout
  table row for `workspace/Hedgefire/HedgefireMod.dll`), `hedgefire-design.md` section 9 (one line:
  the payload carries the engine module, link to the spec), `blitzkrieg-architecture.md` audit table
  (a row: in-hold reinforcement, engine patch, no Blitzkrieg pattern applies, measured).
- Ruling while running: the `docs/changes.md` lines went into the commits that built each change
  (Tasks 3 and 5), as the project rule and this plan's global constraints require; this task only
  makes the in-hold line say "while the hold has room".
- [x] **Step 4: Commit**

```powershell
git add docs/base-reinforcement.md docs/changes.md README.md docs/hedgefire-design.md docs/blitzkrieg-architecture.md
git commit -m "docs: base reinforcement built"
```

### Task 10: Final verification

- [x] **Step 1: Builds and tool checks.** `node scripts/build-garrison-repair.js --check`,
  `node scripts/build-veterancy.js --check`, `node scripts/build-base-reinforcement.js --check`,
  `tools\engine-venv\Scripts\python scripts\build-engine-dll.py --check`,
  `tools\art-venv\Scripts\python.exe scripts\export-veterancy-icons.py --check`,
  `tools\art-venv\Scripts\python.exe scripts\export-upgrade-icons.py --check`,
  `node scripts/verify-toolchain.js`. Expected: all pass.
- [x] **Step 2: Unit tests.** From `scripts`: `python -m unittest test-manage`,
  `..\tools\engine-venv\Scripts\python -m unittest test-build-engine-dll`,
  `python -m unittest test-run-runtime-test`. Expected: OK.
- [x] **Step 3: Deploy and check.** `python scripts/manage.py deploy`, `python scripts/manage.py check`.
- [x] **Step 4: Runtime.** `--boots 20` (0 crashes); `base_reinforcement_hold` and
  `base_reinforcement_hq` for the four armies; `garrison_repair`, `garrison_repair_armies` (four
  armies) and `veterancy_five_ranks` (they share the rebuilt HQs and the engine module). Expected:
  every check passes.
- [x] **Step 5: Identity.** `python scripts/check-identity.py --tracked --git`: exit 0.
- [x] **Step 6: Memory.** Update the project memory (`coh-project-state.md`): base reinforcement
  built, the engine module, release still on hold.
- [x] **Step 7: Report** once, in Persian: what was built, every suite and case with numbers, every
  ruling, what is left (LAN by the owner on two PCs; a campaign mission by hand), and the next action.

- Results: every build check and `verify-toolchain.js` (5,268 byte-identical rebuilds) passed; unit
  tests: `test-manage` 14, `test-build-engine-dll` 13, `test-run-runtime-test` 11,
  `test-check-identity` 9, all OK; runtime runs as listed in the spec's "Verified" section.
