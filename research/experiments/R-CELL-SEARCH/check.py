"""Independent enumeration using exact rational rounding of binary64 inputs."""

from fractions import Fraction
from hashlib import sha256
from itertools import product
import json
from math import ceil, floor, isfinite, pi
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
EVIDENCE = ROOT / "research/evidence/G07.02"
DEV = (2160, 4000, 6000, 8000, 10000)
TEST = (3000, 5000, 7000, 9000)
CUTS = (3000, 3200, 3400)
MODELS = ("SPM", "SPMe")
VOLUME = pi*(21.1/2)**2*70.15/1e6
MISSING = ["matched_measurements", "cycle_life", "material_cost", "availability",
           "independent_safety", "manufacturability"]
LABELS = ("low_uwh", "high_uwh", "hot_mk", "used_uah")
STUDY = "study:HARMONY/cell-policy/0.1.0"


def read(path, pin):
    raw = path.read_bytes().replace(b"\r\n", b"\n")
    assert sha256(raw).hexdigest() == pin, path
    return raw


def inputs():
    source = read(HERE/"protocol.md", "cde17af73a054efef9e0f6846149156139042bb7a01442cea20ce71cc5d124b4")
    paths = {}
    for line in source.decode().splitlines():
        if len(line) > 66 and line[64:66] == "  " and not line[66:].startswith(("PRISM/", "AMPERES/")):
            paths[line[66:]] = line[:64]
    assert len(paths) == 34
    for name, pin in paths.items():
        read(ROOT/name, pin)


def run(binary):
    buf = subprocess.check_output([binary], timeout=15)
    assert buf == subprocess.check_output([binary], timeout=15)
    bad = subprocess.run([binary, "extra"], capture_output=True, timeout=15)
    assert bad.returncode != 0 and not bad.stdout
    return json.loads(buf)


def identity(batch, held):
    assert set(batch) == {"study", "runs", "partition"} and batch["study"] == STUDY
    assert batch["partition"] == ("holdout" if held else "development")
    expected = set(product(TEST if held else DEV, CUTS, MODELS, (40, 80)))
    rows = {}
    stats = dict(samples=0, power_w=0., integral_wh=0., mesh_fraction=0., mesh_k=0.,
                 previous_s=0., previous_wh=0.)
    baseline = json.loads((ROOT/"research/evidence/G07.01/pybamm.json").read_bytes())["runs"]
    for row in batch["runs"]:
        mw, mv, name, n = key = tuple(row[k] for k in ("mw", "mv", "family", "cells"))
        assert key in expected and all(type(x) is int for x in (mw, mv, n))
        expected.remove(key)
        series = row["samples"]
        assert 2 <= len(series) <= 135
        stats["samples"] += len(series)
        for i, sample in enumerate(series):
            assert all(type(x) in (float, int) and isfinite(x) for x in sample)
            t, v, a, temp, ah, wh = sample
            assert 0 < temp < 1000 and a > 0 and wh >= 0
            assert mv/1000-1e-6 <= v <= 4.200001 and 0 <= ah <= 5.000001
            if i:
                old_t, _, _, _, old_ah, old_wh = series[i-1]
                assert old_t < t <= min(old_t+300, 40000)
                assert ah >= old_ah-1e-8 and wh >= old_wh-1e-8
            else:
                assert abs(temp-298.15) <= 1e-6 and abs(ah) < 1e-8
            if i < len(series)-1:
                assert t == i*300 and v > mv/1000 and ah < 5
            stats["power_w"] = max(stats["power_w"], abs(v*a-mw/1000))
            stats["integral_wh"] = max(stats["integral_wh"], abs(wh-mw*t/3600000))
        if row["event"] == "event: Minimum voltage [V]":
            assert abs(v-mv/1000) <= 1e-6
        else:
            assert row["event"] == "event: service capacity" and abs(ah-5) <= 1e-6 and v >= mv/1000
        if key in [(2160, 3000, "SPM", 80), (10000, 3000, "SPM", 80)]:
            control = "service" if mw == 2160 else "power"
            old = next(r for r in baseline if r["case"] == control and r["radial_cells"] == 80)
            stats["previous_s"] = max(stats["previous_s"], abs(t-old["samples"][-1][0]))
            stats["previous_wh"] = max(stats["previous_wh"], abs(wh-old["samples"][-1][5]))
        rows[key] = (wh, max(x[3] for x in series), ah, row["event"])
    assert not expected
    for (w, v, family, n), (wh, k, _, stop) in rows.items():
        if n == 80:
            coarse = rows[w, v, family, 40]
            assert coarse[-1] == stop
            stats["mesh_fraction"] = max(stats["mesh_fraction"], abs(coarse[0]-wh)/wh)
            stats["mesh_k"] = max(stats["mesh_k"], abs(coarse[1]-k))
    assert stats["mesh_fraction"] <= 0.001 and stats["mesh_k"] <= 0.02
    assert stats["power_w"] <= 1e-5 and stats["integral_wh"] <= 1e-5
    assert stats["previous_s"] <= 0.1 and stats["previous_wh"] <= 1e-4
    return rows, stats


def envelope(points):
    energy, hot, used, _ = zip(*points)
    return (floor(Fraction(min(energy))*10**6), ceil(Fraction(max(energy))*10**6),
            ceil(Fraction(max(hot))*1000), ceil(Fraction(max(used))*10**6))


def table(rows, families, powers):
    return {(w, v): envelope([rows[w, v, f, n] for f, n in product(families, (40, 80))])
            for w, v in product(powers, CUTS)}


def estimate(dev, linear):
    result = {}
    for w, v in product(TEST, CUTS):
        a = max(x for x in DEV if x < w)
        b = min(x for x in DEV if x > w)
        if linear:
            ratio = Fraction(w-a, b-a)
            result[w, v] = tuple((ceil if i else floor)(x + ratio*(y-x))
                                 for i, (x, y) in enumerate(zip(dev[a, v], dev[b, v])))
        else:
            result[w, v] = dev[min(DEV, key=lambda x: (abs(w-x), x)), v]
    return result


def ranking(report, data):
    assert set(report) == {"choice", "rows"} and len(report["rows"]) == len(data)
    scores = {key: (key[0], e, -q) for key, (e, _, k, q) in data.items()
              if e >= 700*VOLUME*10**6 and e >= 245*69500 and k <= 303150}
    best = min(scores, key=lambda x: (-x[0], -scores[x][1], -scores[x][2], x[1]), default=None)
    assert report["choice"] == (list(best) if best else None)

    def verify(actual, value):
        assert type(actual) is float and abs(actual-value) <= 1e-8

    for key, row in zip(sorted(data), report["rows"], strict=True):
        assert set(row) == {"mw", "mv", "bounds", "lower_wh_l", "per_range_wh_kg", "wh_kg",
                            "computational_pass", "pareto"}
        assert all(type(row[x]) is int for x in ("mw", "mv"))
        assert (row["mw"], row["mv"]) == key
        assert row["bounds"] == dict(zip(LABELS, data[key]))
        assert all(type(x) is int for x in row["bounds"].values())
        lo, hi, _, _ = data[key]
        verify(row["lower_wh_l"], lo/1e6/VOLUME)
        for actual, (light, heavy) in zip(row["per_range_wh_kg"]+[row["wh_kg"]],
                                          [(67000, 69000), (67500, 69500), (67000, 69500)], strict=True):
            assert len(actual) == 2
            verify(actual[0], lo/heavy)
            verify(actual[1], hi/light)
        assert row["computational_pass"] is (key in scores)
        keep = key in scores and all(any(a > b for a, b in zip(scores[key], other))
                                     for other in scores.values() if other != scores[key])
        assert row["pareto"] is keep


def study(report, batch, held):
    assert set(report) == {"id", "partition", "volume_l", "baseline", "spm", "spme", "combined",
                           "device_qualified", "missing"}
    assert report["id"] == STUDY and report["baseline"] == [2160, 3000]
    assert report["device_qualified"] is False and report["missing"] == MISSING
    assert report["partition"] == batch["partition"] and abs(report["volume_l"]-VOLUME) < 1e-15
    rows, stats = identity(batch, held)
    for label, families in (("spm", ["SPM"]), ("spme", ["SPMe"]), ("combined", MODELS)):
        matrix = table(rows, families, TEST if held else DEV)
        ranking(report[label], matrix)
    return matrix, stats


def development(report):
    inputs()
    assert set(report) == {"development", "linear", "nearest"}
    batch = json.loads(read(EVIDENCE/"development.json",
                            "6b7e5a03499c8958da2592e1f9e30ae9605011d6a9810b6a90c40724fe2fc7eb"))
    dev, stats = study(report["development"], batch, False)
    for method in ("linear", "nearest"):
        ranking(report[method], estimate(dev, method == "linear"))
    return stats


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 2:
        raise SystemExit("use check.py FORECAST_EXE without -O")
    forecast = run(Path(sys.argv[1]).resolve(strict=True))
    development(forecast)
    print(json.dumps(forecast, allow_nan=False))
