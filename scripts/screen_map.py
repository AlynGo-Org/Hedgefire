"""Map world ground coordinates to WorldBuilder viewport pixels with a fitted homography.

Calibration (docs/map-making.md): place entities at known viewport pixels with posted right
clicks, save, read their world (x, z) with scripts/sgb.py, and fit. The fit holds only while the
camera does not move. Terrain relief adds a small error; `river_map.py snap` removes it.

Usage:
    python scripts/screen_map.py fit '[[[u, v], [x, z]], ...]'      # prints residuals and H as JSON
"""
import json
import sys


def _solve(matrix, vector):
    """Gauss-Jordan elimination with partial pivoting."""
    n = len(vector)
    rows = [row[:] + [vector[i]] for i, row in enumerate(matrix)]
    for col in range(n):
        pivot = max(range(col, n), key=lambda r: abs(rows[r][col]))
        rows[col], rows[pivot] = rows[pivot], rows[col]
        for r in range(n):
            if r != col:
                factor = rows[r][col] / rows[col][col]
                rows[r] = [rows[r][k] - factor * rows[col][k] for k in range(n + 1)]
    return [rows[i][n] / rows[i][i] for i in range(n)]


def fit(pairs):
    """Least-squares homography from at least four ((u, v), (x, z)) pairs; returns a 3x3 list."""
    if len(pairs) < 4:
        raise ValueError('a homography needs at least four point pairs')
    rows, rhs = [], []
    for (u, v), (x, z) in pairs:
        rows.append([x, z, 1, 0, 0, 0, -u * x, -u * z]); rhs.append(u)
        rows.append([0, 0, 0, x, z, 1, -v * x, -v * z]); rhs.append(v)
    normal = [[sum(r[i] * r[j] for r in rows) for j in range(8)] for i in range(8)]
    target = [sum(r[i] * y for r, y in zip(rows, rhs)) for i in range(8)]
    h = _solve(normal, target)
    return [h[0:3], h[3:6], h[6:8] + [1.0]]


def to_screen(h, x, z):
    u = h[0][0] * x + h[0][1] * z + h[0][2]
    v = h[1][0] * x + h[1][1] * z + h[1][2]
    w = h[2][0] * x + h[2][1] * z + h[2][2]
    return u / w, v / w


def main(argv):
    if len(argv) != 2 or argv[0] != 'fit':
        raise SystemExit(__doc__)
    pairs = json.loads(argv[1])
    h = fit(pairs)
    for (u, v), (x, z) in pairs:
        pu, pv = to_screen(h, x, z)
        print(f'({u},{v}) <- ({x},{z}) predicted ({pu:.1f},{pv:.1f}), error {((pu - u) ** 2 + (pv - v) ** 2) ** 0.5:.1f} px')
    print(json.dumps(h))


if __name__ == '__main__':
    main(sys.argv[1:])
