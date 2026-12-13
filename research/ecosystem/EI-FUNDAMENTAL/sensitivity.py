"""Sensitivity of the three bounded comparisons. The archived gates stay fixed."""

from fractions import Fraction as F
import importlib.util
import json
from math import acos, cos
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
TOL = 2e-12
EPS = (0, 0.0001, 0.001, 0.005, 0.01)


def sibling(stem):
    info = importlib.util.spec_from_file_location(stem, HERE / (stem + ".py"))
    module = importlib.util.module_from_spec(info)
    info.loader.exec_module(module)
    return module


def providers(data):
    out = {}
    for name, row in data["modes"].items():
        cases = row["scores"]
        assert len(cases) == 65
        for s in cases:
            assert s["levels_ok"] == (s["energy"] <= 1e-8)
            assert s["joint_ok"] == (max(s["energy"], s["radius"]) <= 1e-8)
        joint = [
            sum(max(s["energy"], s["radius"]) <= tol for s in cases)
            for tol in (1e-8, 1e-6, 1e-4, 1e-3, 1e-2)
        ]
        energy = sum(s["levels_ok"] for s in cases)
        assert energy == row["energy"] and joint[0] == row["joint"]
        out[name] = dict(energy=energy, joint=joint, peak=row["peak"])
    assert len(out) == 6
    return out


def masses(data):
    rows = data["results"]
    assert len(rows) == 16
    out = {}
    for change, x, y in [
        ("matching", "matched", "continuity"),
        ("coefficient", "updated", "matched"),
        ("net", "updated", "continuity"),
    ]:
        values = []
        for row in rows:
            mass = row["mass_gev"]
            shift = (mass[x] - mass[y]) * 1000
            assert abs(shift - row["shifts_mev"][change]) < 1e-9
            assert (abs(shift) > 1) == (change in row["above_one_mev"])
            values.append(shift)
        out[change] = dict(
            range_mev=[min(values), max(values)],
            resolved=[
                sum(abs(v) > limit for v in values) for limit in (0.1, 0.2, 1, 3)
            ],
        )
    return out


def exact_threshold(lam):
    # With strictly positive time each X probability fixes its rate uniquely
    # in the specified angular range. Two independent calibrations may differ.
    u, v = 1 - F(7, 5) * lam, 1 - F(7, 10) * lam
    threshold = (v - u) / (v + u)

    def fits(d):
        return max(F(9, 10), v / (1 + d)) <= min(F(1), u / (1 - d))

    assert fits(threshold)
    above = int(threshold * 10**6) + 1
    assert fits(F(above, 10**6))
    if threshold:
        assert not fits(F(above - 1, 10**6))
    shared_possible = u == v
    assert shared_possible == (lam == 0)
    return dict(
        boundary=str(threshold),
        first_integer_ppm=above if threshold else 0,
        shared_scale_can_hide=shared_possible,
    )


def fit(a, b, t, d):
    def residuals(r):
        low, high = r * (1 - d), r * (1 + d)
        # Closest feasible rate for each independent calibration at fixed r.
        return tuple(
            0.5 * (cos(t * gap * min(high, max(low, target))) - cos(t * gap * target))
            for gap, target in ((1, a), (1.73, b))
        )

    lo, hi = 0.90, 1.0
    for _ in range(54):
        r = (lo + hi) / 2
        if sum(residuals(r)) > 0:
            lo = r
        else:
            hi = r
    return max(map(abs, residuals((lo + hi) / 2)))


def feasible(a, b, t, d, distance):
    if t == 0:
        return True
    lower, upper = 0.90, 1.0
    for gap, target in [(1, a), (1.73, b)]:
        c = cos(t * gap * target)
        lower = max(lower, acos(min(1, c + 2 * distance)) / (t * gap * (1 + d)))
        upper = min(upper, acos(max(-1, c - 2 * distance)) / (t * gap * (1 - d)))
    return lower <= upper


def clocks(data):
    results = []
    for k, lam in enumerate([F(0), F(1, 64), F(1, 16)]):
        (original,) = [p for p in data["panels"] if p["key"] == [k, 5, 1]]
        a, b = 1 - 1.4 * float(lam), 1 - 0.7 * float(lam)
        rows = []
        previous = [1.0] * 91
        for ppm in (0, 1000, 5000, 10000, 20000, 25000, 30000):
            d = ppm / 1e6
            counts = [0] * 5
            distances = []
            for j in range(91):
                t = j / 100
                distance = fit(a, b, t, d)
                assert 0 <= distance <= previous[j] + TOL
                assert feasible(a, b, t, d, distance + TOL)
                assert distance <= TOL or not feasible(a, b, t, d, distance - TOL)
                if ppm == 0:
                    assert abs(distance - original["distances"][j]) <= TOL
                for index, e in enumerate(EPS):
                    flag = distance > 2 * e + TOL
                    assert flag != feasible(a, b, t, d, 2 * e + TOL)
                    if ppm == 0:
                        assert flag == (original["distances"][j] > 2 * e + TOL)
                    counts[index] += flag
                distances.append(distance)
            assert counts[0] == (
                90 if F(ppm, 10**6) < F(exact_threshold(lam)["boundary"]) else 0
            )
            rows.append(
                dict(
                    ppm=ppm, separated=counts, peak=max(distances), distances=distances
                )
            )
            previous = distances
        results.append(dict(strength=str(lam), exact=exact_threshold(lam), grid=rows))
    return results


def main():
    if not __debug__ or len(sys.argv) != 1:
        raise SystemExit("use Python without -O and no arguments")
    guard = sibling("decision")
    spec = guard.load()
    # Read once for both the digest and the sensitivity calculations.
    local = {p: guard.read(p) for p, v in spec["inputs"].items() if "revision" not in v}
    if guard.inspect(spec, local.__getitem__):
        raise SystemExit("input change, run decision.py first")

    def data(name):
        return json.loads(local["research/evidence/" + name + ".json"])

    out = dict(
        manifest=guard.PIN,
        providers=providers(data("G10.03/evaluation/observations")),
        threshold=masses(data("G10.04/audit")),
        clock=clocks(data("G10.05/audit")),
    )
    print(json.dumps(out, allow_nan=False))


if __name__ == "__main__":
    main()
