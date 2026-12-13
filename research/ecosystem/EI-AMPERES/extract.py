"""Reduce three explicitly supplied Chen et al. CSVs to reviewable evidence.
See SOURCES.md for attribution, transformation notes and CC BY 4.0 terms.
"""

import csv
from hashlib import sha256
import io
from itertools import groupby, pairwise
import json
from math import isfinite
import os
from pathlib import Path
import sys

FILES = {
    "LGM50_cell02.csv": "650e7f9ac5217b4db158047e50b6b464100b13f4859002421114edebca629b35",
    "LGM50_cell03.csv": "fcc13423786d6044f3ec41b1b278fb1d42ff55018666be743243f7c34b1b98cb",
    "LGM50_cell04.csv": "e1cbb60e79911824d5559f12db8e8ecdd4781d077a45f5b1ecbcf103aa271d9e"
}
NAMES = ["Step", "Step Time [s]", "Current [A]", "Voltage [V]", "Md",
         "Temperature Cell [degC]", "Temperature Chamber [degC]"]


def group(step, points):
    # Columns in memory: seconds since this step began, V, |A|, surface °C, chamber °C.
    assert len(points) > 1 and all(isfinite(x) for r in points for x in r)
    assert all(x[0] < y[0] for x, y in pairwise(points))
    t, v, a, surface, chamber = zip(*points)
    power = [u*i for u, i in zip(v, a)]
    spans = {key: [min(x), max(x)] for key, x in (
        ("s", t), ("v", v), ("abs_a", a), ("w", power),
        ("surface_c", surface), ("chamber_c", chamber))}
    error = max(abs(p-9) for p in power)
    out = dict(step=step, n=len(points), ranges=spans, maximum_error_w=error,
               power_screen=error <= 1e-5)
    if step not in (7, 17):
        return out
    nominal = 0.5 if step == 7 else 5
    if max(abs(i/nominal-1) for i in a) > 0.02:
        return {**out, "comparison_excluded": "off current"}
    matched = []
    for target in (300, 600, 900, 1200):
        pair = next(((p[:2], q[:2]) for p, q in pairwise(points)
                     if p[0] <= target <= q[0]), None)
        if pair:
            (s0, v0), (s1, v1) = pair
            matched.append(dict(t=target, bracket=pair, interpolated_v=v0+(v1-v0)*(target-s0)/(s1-s0)))
    cross = next(((p[:2], q[:2]) for p, q in pairwise(points) if p[1] > 3 >= q[1]), None)
    if cross:
        (s0, v0), (s1, v1) = cross
        crossing = s0+(s1-s0)*(v0-3)/(v0-v1)
    else:
        crossing = None
    return {**out, "nominal_a": nominal, "matched": matched,
            "cut_bracket": cross, "cut_s": crossing}


def reduce_file(name, content):
    if sha256(content).hexdigest() != FILES[name]:
        raise ValueError(f"raw digest mismatch {name}")
    rows = list(csv.reader(io.StringIO(content.decode("utf-8-sig"), newline="")))
    assert [rows[13][i] for i in (3, 5, 8, 9, 10, 13, 14)] == NAMES
    groups = []
    for (step, mode), records in groupby(rows[14:], lambda row: (int(row[3]), row[10])):
        if mode == "D":
            groups.append(group(step, [(float(r[5]), float(r[9]), abs(float(r[8])),
                                        float(r[13]), float(r[14])) for r in records]))
    assert [r["step"] for r in groups] == [2, 7, 12, 17, 22]
    return dict(name=name, digest=FILES[name], records=len(rows)-14, discharges=groups)


def main():
    root = Path(os.environ["HARMONY_CHEN_ARCHIVE"])
    if not root.is_absolute():
        raise ValueError("specify an absolute directory")
    files = []
    for name in FILES:
        path = root/name
        if not path.is_file() or path.is_symlink() or path.stat().st_size > 800000:
            raise ValueError(f"invalid source {name}")
        raw = path.read_bytes()
        files.append(reduce_file(name, raw))
        try:
            reduce_file(name, raw[:-1])
        except ValueError:
            pass
        else:
            raise AssertionError("altered file passed")
    print(json.dumps(dict(source="Chen et al. (2020), doi:10.5281/zenodo.4032561",
                          license="CC BY 4.0", transformation="EI-AMPERES/extract.py",
                          files=files), allow_nan=False))


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 1:
        raise SystemExit("use extract.py without -O and with HARMONY_CHEN_ARCHIVE set")
    main()
