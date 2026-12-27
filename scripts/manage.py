"""Manage the isolated Hedgefire mod. All paths are relative to this kit."""
from __future__ import annotations

import argparse
from collections.abc import Iterable
from concurrent.futures import ThreadPoolExecutor
import configparser
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess

import game_patch
from zig_build import source_hashes
from places import BACKUPS, GAME, KIT, SOURCE
import title_localization

NAME = "Hedgefire"
MODULES = [f"{NAME}{suffix}.module" for suffix in ("", "DLC1", "DLC2", "DLC3", "Ops")]
# The game's own executable carries Hedgefire's patch (owner, 2026-12-07; docs/game-options.md, "The executable");
# deploy replaces it only while the untouched original is kept beside it as RelicCOH.exe.original.
EXECUTABLE = "RelicCOH.exe"
ROOT_FILES = [*MODULES, EXECUTABLE]
# The game's two programs with Hedgefire's changes, RelicCOH.exe and Hedgefire/HedgefireMod.dll. Git and a release hold the patches alone (owner,
# 2026-12-27); here the programs are made from the game's own files (scripts/game_patch.py), beside the mod's source and never tracked.
PATCHES = ("patches/RelicCOH.json", "patches/HedgefireMod.json")
# Files of the game root that an earlier deployment installed and the source no longer has; only these,
# besides the mod folder, may be retired: Hedgefire's separate executable, whose patch moved into
# RelicCOH.exe (2026-12-07).
FORMER_ROOT_FILES = {"HedgefireCOH.exe"}
FOLDERS = ["Data", "DataAttrib/attrib", "Locale/English", "Archives"]


def sha256(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def hashes(paths: Iterable[Path]) -> dict[Path, str]:
    """The SHA-256 of each file that exists, four at a time: most of the time goes to opening the mod's
    thousands of small files, so each is read once."""
    present = [path for path in paths if path.is_file()]
    with ThreadPoolExecutor(max_workers=4) as pool:
        return dict(zip(present, pool.map(sha256, present)))


def save_json(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


def parse_module(path: Path) -> configparser.ConfigParser:
    result = configparser.ConfigParser(interpolation=None, strict=True)
    result.read_string(path.read_text(encoding="utf-8-sig"))
    return result


def initialize() -> None:
    if any((SOURCE / name).exists() for name in MODULES):
        raise RuntimeError("Workspace already exists; initialization would overwrite source files.")
    baseline_paths = list(GAME.glob("*.module")) + [GAME / name for name in (
        "Locale.ini", "RelicCOH.ini", "RelicCOH.exe", "Archive.exe", "WorldBuilder.exe", "WW2Mod.dll",
        "WW2/Archives/AttribArchive.sga",
    )]
    baseline = []
    for path in baseline_paths:
        baseline.append({"path": path.relative_to(GAME).as_posix(),
                         "size": path.stat().st_size, "sha256": sha256(path)})
        if path.suffix.lower() in {".module", ".ini"}:
            target = BACKUPS / "original-descriptors" / path.name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, target)
    save_json(KIT / "reports" / "original-baseline.json", baseline)

    text = (GAME / "RelicCoH.module").read_text(encoding="utf-8-sig")
    text = text.replace("[global]", "[global]\nName = Hedgefire\nModFolder = Hedgefire\\Data\nLocFolder = Hedgefire\\Locale", 1)
    text = re.sub(r"(?m)^UIName\s*=.*$", "UIName = Hedgefire", text, count=1)
    text = re.sub(r"(?m)^Description\s*=.*$", "Description = Hedgefire by AlynGame. (c) 2026 AlynGo Ltd. - alyngo.com", text, count=1)
    text = re.sub(r"(?m)^ModVersion\s*=.*$", "ModVersion = 0.1", text, count=1)
    text = re.sub(r"(\[attrib:common\]\s*\n)folder\s*=\s*\n", lambda m: m[1] + "folder = Hedgefire\\DataAttrib\n", text, count=1)
    text = re.sub(r"\[data:common:(\d+)\]", lambda m: f"[data:common:{int(m[1]) + 1:02d}]", text)
    text = text.replace("[data:common:02]", "[data:common:01]\nfolder = Hedgefire\\Data\n\n[data:common:02]", 1)
    start = text.index("[locale:english]")
    end = text.index("\n[", start + 1)
    locale = re.sub(r"folder\.(\d+)", lambda m: f"folder.{int(m[1]) + 1:02d}", text[start:end])
    locale = locale.replace("[locale:english]", "[locale:english]\nfolder.01 = Hedgefire\\Locale\\English", 1)
    text = text[:start] + locale + text[end:]
    SOURCE.mkdir(exist_ok=True)
    (SOURCE / MODULES[0]).write_text(text, encoding="ascii")
    for suffix in ("DLC1", "DLC2", "DLC3", "Ops"):
        original = (GAME / f"Relic{suffix}.module").read_text(encoding="utf-8-sig")
        original = re.sub(r"(?m)^Parent\s*=.*$", f"Parent = {NAME}", original, count=1)
        (SOURCE / f"{NAME}{suffix}.module").write_text(original, encoding="ascii")
    for folder in FOLDERS:
        (SOURCE / NAME / folder).mkdir(parents=True, exist_ok=True)
    print("Created vanilla-based source workspace and original-file baseline.")


def deployment_files(source_root: Path | None = None, game_root: Path | None = None):
    """Every file deploy installs, as (source, target) pairs; the release payload is this set too.
    The defaults are read at call time, so tests that point SOURCE and GAME elsewhere are honoured."""
    source_root = SOURCE if source_root is None else source_root
    game_root = GAME if game_root is None else game_root
    for name in ROOT_FILES:
        yield source_root / name, game_root / name
    mod_source = source_root / NAME
    for source in mod_source.rglob("*"):
        if source.is_file():
            yield source, game_root / NAME / source.relative_to(mod_source)


def deploy() -> None:
    from branding import game_running
    if game_running():
        raise RuntimeError('Close Company of Heroes before deploying mod files.')
    make_programs()
    pairs = list(deployment_files())
    allowed = (GAME / NAME).resolve()
    if allowed != GAME / NAME:
        raise RuntimeError("The deployed mod folder must not redirect outside its expected path.")
    for source, target in pairs:
        if source.is_symlink() or target.is_symlink():
            raise RuntimeError(f"Symbolic links are not supported: {source}")
        if not target.resolve().is_relative_to(GAME):
            raise RuntimeError(f"Destination outside game folder: {target}")
        if target.name not in ROOT_FILES and not target.resolve().is_relative_to(allowed):
            raise RuntimeError(f"Destination outside mod folder: {target}")
        if not source.is_file():
            raise FileNotFoundError(source)
    keep_original_executable(GAME, json.loads((KIT / "reports" / "original-baseline.json").read_text(encoding="utf-8")))
    english_title = title_localization.prepare(GAME, SOURCE / NAME)
    previous_manifest = KIT / "reports" / "deployment.json"
    if not previous_manifest.exists() and (any(target.exists() for _, target in pairs)
                                          or (GAME / NAME).exists()):
        raise RuntimeError("Existing mod has no deployment manifest; refusing to overwrite it.")
    retired = retired_files(previous_manifest, {target for _, target in pairs}, allowed)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    backup = BACKUPS / f"before-deploy-{stamp}"
    for target in retired:
        # Deployed earlier, gone from source: move it out of the game into the backup.
        copy = backup / target.relative_to(GAME)
        copy.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(target, copy)
        remove_emptied_folders(target.parent, allowed)
    found = hashes(path for pair in pairs for path in pair)
    changed = [(source, target) for source, target in pairs if found.get(target) != found[source]]
    for _, target in changed:
        if target.exists():
            copy = backup / target.relative_to(GAME)
            copy.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(target, copy)
    if english_title:
        target, data = english_title
        if not target.is_file() or target.read_bytes() != data:
            if target.is_file():
                copy = backup / target.relative_to(GAME)
                copy.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(target, copy)
            title_localization.install(target, data)
    for folder in FOLDERS:
        (GAME / NAME / folder).mkdir(parents=True, exist_ok=True)
    for source, target in changed:
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
    # What was copied is read back; the rest was just read.
    found |= hashes(target for _, target in changed)
    manifest = [{"path": target.relative_to(GAME).as_posix(), "sha256": found[target]} for _, target in pairs]
    save_json(previous_manifest, {"deployed_at_utc": stamp, "files": manifest,
                                  "retired": [target.relative_to(GAME).as_posix() for target in retired],
                                  "note": "A file deployed earlier and removed from source is moved to the backup on the next deployment."})
    print(f"Deployed {len(manifest)} files and retired {len(retired)}; {EXECUTABLE} carries Hedgefire's patch, its original kept as "
          f"{EXECUTABLE}.original; no other original game file was replaced.")


def remove_emptied_folders(folder: Path, mod: Path) -> None:
    """Remove the folders that retiring a file left empty, up to but not including the mod folder."""
    while folder != mod and folder.is_relative_to(mod) and folder.is_dir() and not any(folder.iterdir()):
        folder.rmdir()
        folder = folder.parent


def retired_files(manifest_path: Path, current: set[Path], allowed: Path) -> list[Path]:
    """Deployed files from the previous manifest that the source no longer has.

    Only files this kit deployed are candidates, and only while they still match the
    recorded hash; a file changed in the game folder needs review before it is removed.
    """
    if not manifest_path.exists():
        return []
    retired = []
    for item in json.loads(manifest_path.read_text(encoding="utf-8"))["files"]:
        target = GAME / item["path"]
        if target in current or not target.exists():
            continue
        if not target.resolve().is_relative_to(allowed) and item["path"] not in FORMER_ROOT_FILES:
            raise RuntimeError(f"Refusing to retire a file outside the mod folder: {item['path']}")
        if sha256(target) != item["sha256"]:
            raise RuntimeError(f"Deployed file changed since it was deployed; review it before retiring: {item['path']}")
        retired.append(target)
    return retired


def identity_problems(terms: Path | None = None, digests: dict[Path, str] | None = None, files: tuple | None = None) -> list[str]:
    """Forbidden personal or machine identifiers in tracked files or the deployed mod
    (scripts/check-identity.py; the terms live in the git-ignored .secrets/identity-terms.txt).
    `digests`: the hashes the caller already has, by path; `files`: a test's own, tracked and deployed, each with their folder."""
    import importlib.util
    import sys
    spec = importlib.util.spec_from_file_location('check_identity', Path(__file__).with_name('check-identity.py'))
    identity = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = identity
    spec.loader.exec_module(identity)
    try:
        patterns = identity.patterns(identity.load_terms(terms or identity.TERMS))
    except (OSError, ValueError) as error:
        return [f"Identity check not possible: {error}"]
    (kit, tracked), (root, deployed) = files or ((KIT, identity.tracked_files(KIT)), identity.deployed_files())
    known = digests or {}
    known = known | hashes(path for path in [*tracked, *deployed] if path not in known)
    # The project's own terms only: a test's terms say nothing about what is clean.
    cleared = identity.Cleared(identity.CLEARED, patterns) if terms is None else None
    findings = identity.scan_files(kit, tracked, patterns, cleared, known)
    findings += identity.scan_files(root, deployed, patterns, cleared, known)
    if cleared:
        cleared.save()
    return [f"Forbidden identifier ({finding.where}) in {finding.path}: term#{finding.term}" for finding in findings]


# Our build stands in this file's place, and the untouched one beside it as RelicCOH.exe.original: that copy is then what the baseline guards.
PATCHABLE_ORIGINALS = {"RelicCOH.exe"}


def keep_original_executable(game: Path, baseline: list[dict]) -> None:
    """Before deploy replaces the game's RelicCOH.exe with Hedgefire's build: RelicCOH.exe.original must be
    the stock file the baseline records. Where it is missing and RelicCOH.exe is still that stock file,
    it is copied there first; anything else is refused, so the original is never lost."""
    stock = next(item["sha256"] for item in baseline if item["path"] == EXECUTABLE)
    target, kept = game / EXECUTABLE, game / (EXECUTABLE + ".original")
    if kept.is_file():
        if sha256(kept) != stock:
            raise RuntimeError(f"{kept.name} is not the stock {EXECUTABLE}; refusing to replace {EXECUTABLE}.")
        return
    if target.is_file() and sha256(target) == stock:
        shutil.copy2(target, kept)
        return
    raise RuntimeError(f"No untouched {EXECUTABLE} to keep as {kept.name}; refusing to replace {EXECUTABLE}.")


def original_file_problems(game: Path, baseline: list[dict]) -> list[str]:
    """The original game files the baseline records that are missing or changed."""
    problems = []
    for item in baseline:
        path = game / item["path"]
        if path.is_file() and sha256(path) == item["sha256"]:
            continue
        kept = path.with_name(path.name + ".original")
        if (item["path"] in PATCHABLE_ORIGINALS and path.is_file() and kept.is_file()
                and sha256(kept) == item["sha256"]):
            continue
        problems.append(f"Original file changed: {item['path']}")
    return problems


def base_file(game: Path, name: str) -> Path:
    """The game's own file a patch is for: the one kept beside it where ours stands in its place."""
    kept = game / f"{name}.original"
    return kept if kept.is_file() else game / name


def make_programs() -> list[str]:
    """The two patched programs in the source, made from the game's own files where they are missing or not what their patch gives. Returns those it made."""
    made = []
    for name in PATCHES:
        patch = game_patch.read(SOURCE / name)
        target = SOURCE / patch["target"]
        if not target.is_file() or sha256(target) != patch["result_sha256"]:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(game_patch.apply(patch, base_file(GAME, patch["base"]).read_bytes()))
            made.append(patch["target"])
    return made


def program_problems() -> list[str]:
    """The programs in the source must be what the patches give; whether these are today's builds, the builds' own --check says."""
    problems = []
    for name in PATCHES:
        patch = game_patch.read(SOURCE / name)
        target = SOURCE / patch["target"]
        if not target.is_file() or sha256(target) != patch["result_sha256"]:
            problems.append(f"mod/{patch['target']} is not what mod/{name} gives (scripts/manage.py deploy makes it)")
    return problems


def net_library_problems(library: Path, report: Path, sources: Path) -> list[str]:
    """The mod's link layer must be the one scripts/build-net-dll.py last wrote, from the sources as they are now (its
    report holds both); building it again needs the compiler, which this check does not."""
    if not library.is_file():
        return [f"Missing {library.name} in the workspace"]
    if not report.is_file():
        return [f"No build report for {library.name}"]
    built, now = json.loads(report.read_text(encoding="utf-8")), source_hashes(sources)
    if sha256(library) != built["sha256"]:
        return [f"{library.name} is not the build of scripts/build-net-dll.py (run --write)"]
    changed = sorted(name for name in {*now, *built["sources"]} if now.get(name) != built["sources"].get(name))
    if changed:
        return [f"net/ changed since {library.name} was built: {', '.join(changed)} (run scripts/build-net-dll.py --write)"]
    return []


def speech_problems(module: configparser.ConfigParser, stock: configparser.ConfigParser) -> list[str]:
    """The list of the game's voices the module names has to be the stock game's: it lies in the game's archives, and with a name that
    is nowhere no soldier speaks and no warning sounds. Hedgefire adds no voices, so that it needs no list of its own. (It named
    SpeechManagerHedgefire.cache until 2026-12-26, and every match was mute.)"""
    own, right = (each["global"].get("SpeechManagerCache") for each in (module, stock))
    return [] if own == right else [f"The module names {own} as the list of voices; the game's is {right}: no soldier would speak."]


def language_problems(module: configparser.ConfigParser) -> list[str]:
    """The mod's texts are English; a game in another language shows them rather than "No Range", as Blitzkrieg does for the languages it lacks."""
    return [f"The mod's texts are not the first of [{section}]." for section in module.sections()
            if section.startswith("locale:") and module[section].get("folder.01") != f"{NAME}\\Locale\\English"]


def line_end_problems(name: str, data: bytes) -> list[str]:
    """The engine reads a module file with Windows line ends only: with others it ends at once with exit code 2 (2026-12-26)."""
    return [f"{name} has lines without CRLF; the game would not start."] if data.count(b"\n") != data.count(b"\r\n") else []


def check() -> None:
    pairs = list(deployment_files())
    found = hashes(path for pair in pairs for path in pair)
    problems = identity_problems(digests=found)
    problems += program_problems()
    problems += net_library_problems(SOURCE / NAME / "HedgefireNet.dll", KIT / "reports" / "net-dll.json", KIT / "net")
    pending_update = (KIT / 'reports' / 'branding-update-pending.json').exists()
    baseline = json.loads((KIT / "reports" / "original-baseline.json").read_text(encoding="utf-8"))
    problems += original_file_problems(GAME, baseline)
    for name in MODULES:
        source = SOURCE / name
        target = GAME / name
        module = parse_module(source)
        problems += line_end_problems(name, source.read_bytes())
        if name != MODULES[0] and module["global"].get("Parent") != NAME:
            problems.append(f"Incorrect parent: {name}")
        if not target.is_file() or sha256(source) != sha256(target):
            problems.append(f"Source/deployment mismatch: {name}")
    main = parse_module(SOURCE / MODULES[0])
    problems += speech_problems(main, parse_module(GAME / "RelicCoH.module"))
    if main["attrib:common"].get("folder") != f"{NAME}\\DataAttrib":
        problems.append("Attribute override folder is missing.")
    if main["data:common:01"].get("folder") != f"{NAME}\\Data":
        problems.append("Data override folder is missing.")
    problems += language_problems(main)
    if (SOURCE / NAME / "Movies").is_dir() and main["movies:common"].get("folder") != f"{NAME}\\Movies":
        problems.append("The intro movie folder must be the first movie folder.")
    for folder in FOLDERS:
        if not (GAME / NAME / folder).is_dir():
            problems.append(f"Missing deployed folder: {folder}")
    if pending_update:
        # The editable source may intentionally be newer while a game is running.
        manifest = json.loads((KIT / 'reports' / 'deployment.json').read_text(encoding='utf-8'))
        for item in manifest['files']:
            target = GAME / item['path']
            if not target.is_file() or sha256(target) != item['sha256']:
                problems.append(f"Current deployed file changed: {item['path']}")
    else:
        for source, target in pairs:
            if target not in found or found.get(source) != found[target]:
                problems.append(f"Deployment mismatch: {target.relative_to(GAME)}")
    if (GAME / NAME / 'Branding' / 'catalog.json').exists():
        from branding import verify_active
        problems.extend(verify_active())
    try:
        english_title = title_localization.prepare(GAME, GAME / NAME)
        if english_title:
            target, data = english_title
            if not target.is_file() or target.read_bytes() != data:
                problems.append(f"Generated English title strings are out of date: {target.relative_to(GAME)}")
    except (OSError, ValueError) as error:
        problems.append(str(error))
    result = {"ok": not problems, "problems": problems, "base": "Tales of Valor 2.602",
              "project_language": "English", "game_started": False, "staged_update_pending": pending_update,
              "runtime_validation": "Pending manual launch and separate Campaign/Skirmish/LAN tests."}
    save_json(KIT / "reports" / "environment-check.json", result)
    print(json.dumps(result, indent=2))
    if problems:
        raise SystemExit(1)


def snapshot() -> None:
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    target = BACKUPS / f"workspace-{stamp}"
    shutil.copytree(SOURCE, target)
    print(f"Source snapshot created: {target}")


def hooks() -> None:
    """Install the local privacy check, preserving any hook installed by someone else."""
    relative = subprocess.check_output(['git', 'rev-parse', '--git-path', 'hooks/pre-push'], cwd=KIT, text=True).strip()
    path = (KIT / relative).resolve()
    if not path.is_relative_to((KIT / '.git').resolve()):
        raise ValueError('The repository has a separate hooks path. Keep its existing hooks.')
    body = '#!/bin/sh\nexec python scripts/check-identity.py --push --stdin-refs\n'
    if path.exists() and path.read_text(encoding='utf-8') != body:
        raise ValueError('There is already a different pre-push hook.')
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body, encoding='utf-8', newline='\n')
    path.chmod(0o755)
    print('Installed the pre-push identity check.')


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["init", "deploy", "check", "snapshot", "hooks"])
    args = parser.parse_args()
    {"init": initialize, "deploy": deploy, "check": check, "snapshot": snapshot, "hooks": hooks}[args.command]()
