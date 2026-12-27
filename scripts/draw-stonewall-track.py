"""Draw the track of a Stonewall match as seen from above: where every squad stood, wave by wave.

The match case writes the track when it is asked for (tests/runtime/cases/stonewall_match.scar, --part 13t):

  local/tools/art-venv/Scripts/python.exe scripts/draw-stonewall-track.py RUN OUT.png [--from S] [--to S] [--every S] [--columns N]

RUN is a folder of local/runs or a SCAR log. Defenders are drawn in their seat's colour with a letter for their job (green ring: at the post, white: in a house,
yellow: called to an alarm, orange: out on a strike, grey: gone back to be mended, none: on the way); the enemy's squads are red, dark red the vehicles.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

SEATS = {"1": (90, 170, 255), "2": (80, 220, 200), "3": (190, 130, 255), "4": (150, 230, 90)}
RINGS = {"post": (60, 220, 60), "inside": (255, 255, 255), "called": (255, 220, 0), "strike": (255, 110, 0), "back": (130, 130, 130)}
LETTERS = {
    "line": "L", "mg": "M", "sniper": "S", "officer": "O", "engineer": "E", "gun": "G", "hunter": "H", "tank": "T", "light": "V",
    "mortar": "m", "howitzer": "h", "artillery": "a",
}
SIZE = 460


def read(path: Path) -> tuple[dict[int, dict], list[list[tuple[float, float]]], list[tuple[float, float]]]:
    if path.is_dir():
        logs = sorted(path.glob("logs/*scarlog*")) + sorted(path.glob("logs/scarlog*"))
        path = logs[-1]
    frames: dict[int, dict] = {}
    roads: list[list[tuple[float, float]]] = []
    homes: list[tuple[float, float]] = []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        found = re.search(r"\|info\|(track|road|home)\|(.*)$", line)
        if not found:
            continue
        kind, rest = found.groups()
        parts = rest.split("|")
        if kind == "track":
            frame = frames.setdefault(int(parts[0]), {"wave": parts[1], "items": []})
            frame["items"] += [item.split(",") for item in parts[2].split(";") if item]
        else:
            points = [tuple(float(value) for value in point.split(",")) for point in parts[1:]]
            (roads if kind == "road" else homes).append(points if kind == "road" else points[0])
    return frames, roads, homes


def draw(time: int, frame: dict, roads: list, homes: list, reach: float, centre: tuple[float, float]) -> Image.Image:
    picture = Image.new("RGB", (SIZE, SIZE), (38, 40, 36))
    pen = ImageDraw.Draw(picture)
    font = ImageFont.load_default()

    def at(x: float, z: float) -> tuple[float, float]:
        return (SIZE / 2 + (x - centre[0]) / reach * SIZE / 2, SIZE / 2 - (z - centre[1]) / reach * SIZE / 2)

    for road in roads:
        pen.line([at(*point) for point in road], fill=(80, 78, 66), width=5)
    for x, z in homes:
        px, pz = at(x, z)
        pen.rectangle([px - 8, pz - 8, px + 8, pz + 8], outline=(230, 230, 120))
    ours = enemies = 0
    for item in frame["items"]:
        if item[0] == "b":
            px, pz = at(float(item[2]), float(item[3]))
            health = float(item[4])
            pen.rectangle([px - 11, pz - 11, px + 11, pz + 11], outline=(255, 160, 0) if health > 0 else (90, 60, 40), width=2)
            pen.rectangle([px - 11, pz + 13, px - 11 + 22 * health, pz + 16], fill=(255, 160, 0))
            pen.text((px - 10, pz - 24), item[1], fill=(255, 190, 90), font=font)
    for item in frame["items"]:
        if item[0] == "o":
            ours += 1
            px, pz = at(float(item[4]), float(item[5]))
            pen.ellipse([px - 6, pz - 6, px + 6, pz + 6], fill=SEATS.get(item[1], (200, 200, 200)), outline=RINGS.get(item[3]), width=2)
            pen.text((px - 3, pz - 6), LETTERS.get(item[2], "?"), fill=(0, 0, 0), font=font)
        elif item[0] == "e":
            enemies += 1
            px, pz = at(float(item[3]), float(item[4]))
            heavy = item[1] in ("light", "medium", "heavy")
            pen.polygon([(px, pz - 6), (px + 6, pz + 5), (px - 6, pz + 5)], fill=(150, 0, 0) if heavy else (240, 40, 40), outline=(255, 200, 200) if heavy else None)
    pen.text((6, 4), f"{time} s  wave {frame['wave']}  ours {ours}  enemies {enemies}", fill=(255, 255, 255), font=font)
    return picture


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("run", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--from", dest="first", type=int, default=0)
    parser.add_argument("--to", dest="last", type=int, default=10**6)
    parser.add_argument("--every", type=int, default=20)
    parser.add_argument("--columns", type=int, default=4)
    parser.add_argument("--reach", type=float, default=0, help="metres from the middle to the edge of the picture; 0: as far as the roads go")
    arguments = parser.parse_args()
    frames, roads, homes = read(arguments.run)
    times, due = [], arguments.first
    for time in sorted(frames):
        if arguments.first <= time <= arguments.last and time >= due:
            times.append(time)
            due = time + arguments.every
    if not times:
        raise SystemExit("no track in this run between these times")
    gates = [road[-1] for road in roads]
    centre = (sum(x for x, _ in gates) / len(gates), sum(z for _, z in gates) / len(gates))
    reach = arguments.reach or max(max(abs(x - centre[0]), abs(z - centre[1])) for road in roads for x, z in road) + 10
    rows = (len(times) + arguments.columns - 1) // arguments.columns
    sheet = Image.new("RGB", (SIZE * arguments.columns, SIZE * rows))
    for index, time in enumerate(times):
        sheet.paste(draw(time, frames[time], roads, homes, reach, centre), (SIZE * (index % arguments.columns), SIZE * (index // arguments.columns)))
    sheet.save(arguments.out)
    print(f"{len(times)} moments, {arguments.out}")


if __name__ == "__main__":
    main()
