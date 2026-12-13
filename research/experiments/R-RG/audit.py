"""Independent fixed-grid replay. No default activation or remote retrieval."""

import argparse
import hashlib
import itertools
import json
import math
from pathlib import Path
import runpy
import subprocess

ROOT = Path(__file__).resolve().parents[3]
REF = "research/evidence/G10.04/crundec.json"
SEED = "adapters/high_energy/_seed164.py"
PINS = {
    "research/evidence/G10.04/crundec.json": "8bed5a561cde60dd33f3223805de2a88277051a4bc5ddceeb9d867609b248094",
    "adapters/high_energy/_seed164.py": "c70a0bd1af1aa560f6da81743fea4671cd05ccb12c541c78291ca213139be677",
    "research/experiments/R-RG/crundec.py": "2b4b5c3382430e09efa8486fd633769158e7e72379884afed1975fa7216b9fed",
    "registry/models.lock.json": "73b0b92090fbd767d6b7c10e107d228e8038a05dd8725f760b8d93f9dab02374",
    "registry/generator-candidates.json": "f684651cacdced70012632c68daa50fd37d2a2feece381382f9af024cdab7484",
}
POLES = [170.0, 173.34, 173.513, 176.0]
AZ = [0.1171, 0.1181, 0.1185, 0.1191]
GRID = list(itertools.product(POLES, AZ))
ORDER = [
    "three",
    "continuity",
    "matched",
    "updated",
    "old_low",
    "old_high",
    "new_low",
    "new_high",
]


def require(ok, where):
    if not ok:
        raise ValueError(where)


def load(name):
    raw = (ROOT / name).read_bytes().replace(b"\r\n", b"\n")
    require(hashlib.sha256(raw).hexdigest() == PINS[name], name)
    return raw


def reject_duplicate(pairs):
    require(len(pairs) == len(dict(pairs)), "duplicate key")
    return dict(pairs)


def number(x):
    require(type(x) in (float, int) and math.isfinite(x), "non-number")
    return x


def verify(row, m, a, scheme=None):
    if scheme is None:
        require(set(row) == {"m", "a5", "a6", "residual"}, "reference shape")
    else:
        require(
            set(row) == {"pole", "az", "scheme", "m", "a5", "a6", "residual"},
            "Rust shape",
        )
        require(
            number(row["pole"]) == m
            and number(row["az"]) == a
            and row["scheme"] == scheme,
            "case or scheme",
        )
    require(
        150 <= number(row["m"]) <= 180
        and 0.1 < number(row["a6"]) <= number(row["a5"]) < a,
        "domain",
    )
    require(abs(number(row["residual"])) <= 1e-8, "pole closure")
    if scheme:
        mt = row["m"]
        alpha = row["a6"]
        match = scheme not in ["three", "continuity"]
        require((alpha < row["a5"]) == match, "matching flag")
        c4 = [0, 8.49, 8.49, 8.615, 8.24, 8.74, 8.598, 8.632][ORDER.index(scheme)]
        ratio = (
            1 + 0.4244 * alpha + 0.8345 * alpha**2 + 2.375 * alpha**3 + c4 * alpha**4
        )
        require(abs(mt * ratio - m - row["residual"]) < 1e-10, "independent closure")
        x = row["a5"] / math.pi
        d3 = -564731 / 124416 + 2633 * 5 / 31104 + 82043 * 1.2020569031595942 / 27648
        expected = row["a5"] * (1 - 11 * x * x / 72 + d3 * x**3) if match else row["a5"]
        require(abs(expected - alpha) < 1e-14, "matching formula")


def historical():
    # Fixed local dependency, reviewed as code. No executable expressions from data.
    f = runpy.run_path(str(ROOT / SEED))
    result = {}
    for order in [3, 4]:
        import numpy as np

        M, az = np.array(GRID).T
        masses = f["to_msbar"](M, az, order)
        alpha = f["alpha6"](masses, az)
        result[order] = list(zip(masses.tolist(), alpha.tolist(), strict=True))
    ref_mass = float(f["to_msbar"](173.513, 0.1185, 4, a_fixed=0.1088))
    other = float(f["to_msbar"](173.34, 0.1185, 4, a_fixed=0.1088))
    running = float(f["alpha6"](163.643, 0.1185))
    require(
        abs(ref_mass - 163.643) <= 0.003 and abs(running - 0.1088) <= 0.0003,
        "source G1",
    )
    modern = 163.508 * (
        1 + 0.4244 * 0.1085 + 0.8345 * 0.1085**2 + 2.375 * 0.1085**3 + 8.615 * 0.1085**4
    )
    printed = sum([163.508, 7.529, 1.606, 0.496, 0.195])
    require(abs(modern - printed) <= 0.01, "2016 forward check")
    return result, dict(
        g1_mass=ref_mass,
        g1_running=running,
        other_mass=other,
        other_pass=abs(other - 163.643) <= 0.003,
        modern_forward=modern,
        printed_sum=printed,
    )


def validate(rows, refs, seed, flow):
    require(type(rows) is list and len(rows) == 128, "grid")
    require(type(refs) is list and len(refs) == 16, "reference")
    peaks = dict(
        a5=0.0, a6=0.0, m=0.0, seed_m=0.0, seed_a=0.0, residual=0.0, full=0.0, flow=0.0
    )

    def observe(name, err, limit):
        peaks[name] = max(peaks[name], abs(err))
        require(abs(err) <= limit, name)

    results = []
    for i, (M, az) in enumerate(GRID):
        ref = refs[i]
        require(
            set(ref)
            == {"pole", "az", "three", "continuity", "matched", "updated", "full"}
            and number(ref["pole"]) == M
            and number(ref["az"]) == az,
            "reference index",
        )
        for mode in ORDER[:4] + ["full"]:
            verify(ref[mode], M, az)
        block = {}
        for j, key in enumerate(ORDER):
            row = rows[8 * i + j]
            verify(row, M, az, key)
            block[key] = row["m"]
            observe("residual", row["residual"], 1e-8)
            observe("flow", row["a5"] - flow[i * 8 + j], 2e-11)
            if j < 2:
                m, a = seed[j + 3][i]
                observe("seed_m", row["m"] - m, 1e-8)
                observe("seed_a", row["a5"] - a, 2e-11)
            if j < 4:
                for field in ("m", "a5", "a6"):
                    observe(
                        field,
                        row[field] - ref[key][field],
                        1e-5 if field == "m" else 5e-9,
                    )
        full = ref["full"]["m"]
        delta = block["updated"] - full
        peaks["full"] = max(peaks["full"], abs(delta))

        def mev(start, stop):
            return 1000 * (block[stop] - block[start])

        shifts = dict(
            truncation=mev("three", "continuity"),
            matching=mev("continuity", "matched"),
            coefficient=mev("matched", "updated"),
            net=mev("continuity", "updated"),
            old_low=mev("matched", "old_low"),
            old_high=mev("matched", "old_high"),
            new_low=mev("updated", "new_low"),
            new_high=mev("updated", "new_high"),
        )
        results.append(
            dict(
                pole=M,
                az=az,
                mass_gev=block,
                full_gev=full,
                printed_minus_full_mev=1000 * delta,
                full_pass=abs(delta) <= 0.002,
                shifts_mev=shifts,
                above_one_mev=[k for k, v in shifts.items() if abs(v) > 1],
            )
        )
    return dict(
        peaks=peaks,
        results=results,
        full_misses=sum(not x["full_pass"] for x in results),
    )


def controls(rows, refs, seed, flow):
    def reject(data, reference):
        try:
            validate(data, reference, seed, flow)
        except ValueError:
            return 1
        raise ValueError("unexpected pass")

    n = (
        reject(rows[:-1], refs)
        + reject(rows, refs[:-1])
        + reject(rows[::-1], refs)
        + reject(rows, refs[::-1])
    )
    for key, value in dict(
        scheme="unmatched",
        pole=179.0,
        az=float("nan"),
        m=False,
        a5=0.112,
        a6=0.105,
        residual=1,
    ).items():
        for i in range(len(rows)):
            bad = rows.copy()
            bad[i] = {**bad[i], key: value}
            n += reject(bad, refs)
    return n


def main(binary):
    for pin in PINS:
        load(pin)
    refs = json.loads(load(REF), object_pairs_hook=reject_duplicate)

    def run(*args):
        return subprocess.run([str(binary), *args], capture_output=True, timeout=10)

    for args in [[], ["--pole", "175"], ["--grid", "extra"], ["--scheme", "unknown"]]:
        p = run(*args)
        require(p.returncode == 2 and not p.stdout and p.stderr, "invalid selection")
    p = run("--grid")
    q = run("--grid")
    require(
        p.returncode == q.returncode == 0
        and not p.stderr
        and not q.stderr
        and p.stdout == q.stdout,
        "stream",
    )
    rows = json.loads(p.stdout, object_pairs_hook=reject_duplicate)
    seed, fixed = historical()
    require(len(rows) == 128, "length")
    for row, (M, az, mode) in zip(
        rows, itertools.product(POLES, AZ, ORDER), strict=True
    ):
        verify(row, M, az, mode)
    fn = runpy.run_path(str(ROOT / SEED))["alpha6"]
    flow = fn([r["m"] for r in rows], [r["az"] for r in rows]).tolist()
    result = validate(rows, refs, seed, flow)
    return dict(
        stream=hashlib.sha256(p.stdout).hexdigest(),
        fixed=fixed,
        **result,
        rejected=controls(rows, refs, seed, flow),
        cli_refusals=4,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("binary", type=Path)
    args = parser.parse_args()
    print(json.dumps(main(args.binary.resolve(strict=True)), allow_nan=False))
