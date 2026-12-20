"""Offline tilt analysis of a rectangular Klipper bed_mesh status object."""
import json
import math
import sys


def analyze(mesh):
    rows = mesh["probed_matrix"]
    if not isinstance(rows, list) or len(rows) < 3 or not isinstance(rows[0], list):
        raise ValueError("Expected at least three rows")
    nx, ny = len(rows[0]), len(rows)
    if nx < 3 or any(not isinstance(r, list) or len(r) != nx for r in rows):
        raise ValueError("Expected a rectangular grid at least 3 x 3")
    x0, y0 = mesh["mesh_min"]
    x1, y1 = mesh["mesh_max"]
    values = [z for row in rows for z in row]
    if not all(type(v) in (int, float) and math.isfinite(v)
               for v in [x0, y0, x1, y1, *values]) or x1 <= x0 or y1 <= y0:
        raise ValueError("Invalid coordinates or heights")

    # Centered grid axes are orthogonal, so each slope fits independently.
    points = [(i / (nx - 1) - .5, j / (ny - 1) - .5, z)
              for j, row in enumerate(rows) for i, z in enumerate(row)]
    mean = math.fsum(values) / len(values)

    def rise(axis):
        return (math.fsum(p[axis] * (p[2] - mean) for p in points)
                / math.fsum(p[axis] ** 2 for p in points))

    dx, dy = rise(0), rise(1)
    residuals = [z - mean - dx*x - dy*y for x, y, z in points]
    return dict(x_slope=dx/(x1-x0), y_slope=dy/(y1-y0),
                tilt_span_mm=abs(dx)+abs(dy),
                residual_span_mm=max(residuals)-min(residuals),
                diagonal_twist_mm=(rows[0][0]+rows[-1][-1]
                                   - rows[0][-1]-rows[-1][0])/2)


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8-sig") as source:
        print(json.dumps(analyze(json.load(source)), indent=2, allow_nan=False))
