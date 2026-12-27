"""Build the installed game's English title overlay from a small replacement list. A game in another language has no English texts of its own and keeps its titles."""
import json
from pathlib import Path
import re
import tempfile

SPEC = Path("Branding/title-strings.json")
STOCK = Path("CoH/Engine/Locale/English/RelicCoH.English.ucs")
OUTPUT = Path("Locale/EnglishBase/RelicCoH.English.ucs")
BOM = b"\xff\xfe"
UCS_ROW = re.compile(r"^([0-9]+)\t[^\r\n]*", re.MULTILINE)


def prepare(game: Path, source_mod: Path):
    """Return the generated destination and bytes, or None for an older payload or a game in another language."""
    spec = source_mod / SPEC
    if not spec.is_file() or not (game / STOCK).is_file():
        return None
    replacements = json.loads(spec.read_text(encoding="utf-8"))
    if not isinstance(replacements, dict) or not replacements or any(
        not key.isascii() or not key.isdecimal() or not isinstance(value, str) or not value
        or any(char in value for char in "\r\n\t") for key, value in replacements.items()
    ):
        raise ValueError("Invalid English title replacements.")
    original = (game / STOCK).read_bytes()
    if not original.startswith(BOM):
        raise ValueError("The original English UCS file must use UTF-16LE with a BOM.")

    def replace(row):
        key = row[1]
        return f"{key}\t{replacements.pop(key)}" if key in replacements else row[0]

    text = UCS_ROW.sub(replace, original[len(BOM):].decode("utf-16-le"))
    if replacements:
        raise ValueError(f"Original English UCS file lacks title IDs: {', '.join(sorted(replacements))}")
    target = game / "Hedgefire" / OUTPUT
    if target.resolve() != target:
        raise ValueError("The generated English UCS path must not redirect through a link.")
    return target, BOM + text.encode("utf-16-le")


def install(target: Path, data: bytes):
    """Publish a complete UCS file in one replacement."""
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=target.parent, suffix=".tmp", delete=False) as stream:
        temporary = Path(stream.name)
    try:
        temporary.write_bytes(data)
        temporary.replace(target)
    finally:
        temporary.unlink(missing_ok=True)
