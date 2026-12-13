"""Supplementary step replay on the four-dimensional relative subspace.

For the triangles the unsoftened central configuration remains equilateral
at every exact-arithmetic kick and drift. One complex baseline determines
every vertex by a fixed complex scale and rotation about the barycenter.
"""

from functools import lru_cache
import hashlib
import json
from math import sqrt, tau
from pathlib import Path
import subprocess
import sys


@lru_cache(maxsize=15)
def relative(e, n):
    h = tau / n
    z = complex(1 - e)
    v = 1j * sqrt((1 + e) / (1 - e))
    scale = abs(z)
    a = -z / scale**3
    states = [(z, v)]
    ret = None
    e0 = 0.5 * abs(v) ** 2 - 1 / scale
    peak = 0.0
    for i in range(1, 2 * n + 1):
        old = z
        z += v * h + a * (0.5 * h * h)
        radius = abs(z)
        nxt = -z / radius**3
        v += (a + nxt) * (0.5 * h)
        a = nxt
        peak = max(peak, abs((0.5 * abs(v) ** 2 - 1 / radius) / e0 - 1))
        if ret is None and old.imag < 0 <= z.imag and z.real > 0:
            ret = (i - 1 - old.imag / (z.imag - old.imag)) / n
        if i % (n // 128) == 0:
            states.append((z, v))
    assert ret is not None
    return states, ret, peak


def check(row, case, n):
    integer = type(row["case"]) is type(row["steps"]) is int
    assert integer and row["case"] == case and row["steps"] == n
    if case < 6:
        factors = [-0.5, 0.5] if case < 3 else [-0.125, 0.875]
        e = (0, 0.5, 0.75)[case % 3]
    else:
        z = 0.5 + 1j * sqrt(0.75)
        center = (1 + z) / 3 if case == 6 else 1 / 3 + z / 6
        factors = [-center, 1 - center, z - center]
        e = 0
    states, period, peak = relative(e, n)
    errors = [
        abs(row["period_s"] / (tau * 50000) - period),
        abs(row["peak_energy"] - peak),
        0.0,
        0.0,
    ]
    for f, (r, u) in zip(row["frames"], states, strict=True):
        for i, k in enumerate(factors):
            errors[2] = max(errors[2], abs(complex(*f["x"][i]) - r * k))
            errors[3] = max(errors[3], abs(complex(*f["v"][i]) - u * k))
    assert max(errors) < 2e-8, errors
    return errors


def main():
    if len(sys.argv) != 2 or not __debug__:
        raise SystemExit("use Python without -O and supply trusted executable")
    raw = subprocess.check_output(
        [Path(sys.argv[1]).resolve(strict=True), "--grid"], timeout=30
    )
    runs = json.loads(raw)
    assert len(runs) == 40
    errors = []
    rejected = 0
    for index, row in enumerate(runs):
        case = index // 5
        n = 512 * 4 ** (index % 5)
        errors.append(check(row, case, n))
        # Rotate one frame through pi. Energy, angular momentum, potential,
        # barycentric residual norms and a pointwise force check all survive.
        frame = row["frames"][73]
        for field in ("x", "v", "acceleration"):
            frame[field] = [[-a, -b] for a, b in frame[field]]
        try:
            check(row, case, n)
        except AssertionError:
            rejected += 1
    assert rejected == 40
    print(
        json.dumps(
            dict(
                sha256=hashlib.sha256(raw).hexdigest(),
                peaks=list(map(max, zip(*errors))),
                refused_rotations=rejected,
            )
        )
    )


if __name__ == "__main__":
    main()
