"""Independent formulas and interval checks for the fixed four-bit experiment."""

from cmath import exp
import copy
import csv
import hashlib
from itertools import product
import json
from math import acos, asin, cos, isfinite, sin
import os
from pathlib import Path
import subprocess
import sys

GAPS = (1, 1.31, 1.73)
KINDS = ("standard", "source_ground", "defect", "uniform_scale")
LEVELS = (0, 1 / 64, 1 / 16)
EPS = (0, 0.0001, 0.001, 0.005, 0.01)
TOL = 2e-12
CSV_SHA = "df831ee9079c5645dfe4dce7f75434bccbf7a89a24cdd276c3adc0504c8a9b79"
BLOB = "d5a13735bbb0a6959e480645c4eba931214e0908:directions/d5-subsystems/clock-agreement/quantum.csv"


# Validate the versioned inputs independently of the records under review.
# The historical scope map evolves with subsequent tasks.
PINS = {
    "research/graph-plan.json": "49dc714059788bcb3139b3f3f573d26987545405199c6e96dd54ff4efb08f5b8",
    "research/reviews/G10.01.md": "1e169814af1ffd62ed6c1d5cc067bac9871cfb08ac491feeed9caac5588cd311",
    "research/reviews/G10.03.md": "a104080cf4d5db2f5c48abb8119e4e075f27fe03d5b7d35705a1d91bf7aacb72",
    "knowledge/models/quantum/Cargo.toml": "0b9ad9b59cca47d9f3fb170f9bb746bd5a1805911e85e8dd59de201e8cea8b1e",
    "knowledge/models/quantum/src/lib.rs": "8ad8a134f64a5f34c9f12460a59347813b4db156bd35b9a42214b1e33b7f0367",
    "knowledge/constants/si.json": "86b45aa14f0362d6dc1b872d59fc8b2dd212b3526b816de5a57c34aab068da19",
    "research/protocols/quantum.md": "0785c0ff4ba8cadabd01362e236f7de366bfa5dbff3300f32b5f9fc5fcd8d706",
    "registry/experimental-models.json": "b9f239a96b7602f491334a3e5ebd56259645acfaf877ec97947d5847e2db2842",
    "research/experiments/R-TIME/protocol.md": "8dce8912c1b3b671c8d0040ed16bcabb5a6cc31856f72329edad07e971bdb909",
    "research/experiments/R-TIME/Cargo.toml": "08fd6fda9b71151fc03bef5679bc6a859eecce265db7f704e9340de39ad60390",
    "research/experiments/R-TIME/Cargo.lock": "4072d598db4fd45b5e6d15cecbcf948ef32aebca72569a05a7e36f7b3b91db52",
    "research/experiments/R-TIME/src/lib.rs": "85c422bf87399dcb4d9b69b028ef903fe6b563fa36d6eca64ef289bcb73585dd",
    "research/experiments/R-TIME/src/main.rs": "cfe3605db08f65050695fcdb5b166af86f4d179b266badaccb764128ba69a6f8",
}


def check_pins(read):
    for name, expected in PINS.items():
        data = read(name).replace(b"\r\n", b"\n")
        if hashlib.sha256(data).hexdigest() != expected:
            raise ValueError(f"pin mismatch for {name}")


def pin_controls():
    root = Path(__file__).resolve().parents[3]
    inputs = {name: (root / name).read_bytes() for name in PINS}
    check_pins(inputs.__getitem__)
    for name, content in inputs.items():
        altered = {**inputs, name: content + b"\n"}
        try:
            check_pins(altered.__getitem__)
        except ValueError as exc:
            assert name in str(exc)
        else:
            raise ValueError(f"accepted altered source {name}")


def unique(pairs):
    assert len(dict(pairs)) == len(pairs)
    return dict(pairs)


def scalar(n):
    assert type(n) is float and isfinite(n)
    return n


def integer(n, expected):
    assert type(n) is int and n == expected


def vector(v, length):
    assert type(v) is list and len(v) == length
    return v


def source_csv(path):
    if not (path / ".git").exists():
        raise SystemExit("use a local time-matters checkout")
    raw = subprocess.check_output(
        [
            "git",
            "--no-replace-objects",
            "-C",
            str(path.resolve()),
            "cat-file",
            "blob",
            BLOB,
        ],
        timeout=10,
        env={
            **os.environ,
            "GIT_NO_LAZY_FETCH": "1",
            "GIT_OPTIONAL_LOCKS": "0",
            "GIT_TERMINAL_PROMPT": "0",
        },
    ).replace(b"\r\n", b"\n")
    assert hashlib.sha256(raw).hexdigest() == CSV_SHA
    rows = list(csv.DictReader(raw.decode("utf8").splitlines()))
    result = {
        (
            row["variant"],
            LEVELS.index(float(row["lambda"])),
            ("identity", "ref0", "ref1", "ref2", "ref3").index(row["reading"]),
            int(row["probe"]),
        ): row
        for row in rows
    }
    assert len(result) == len(rows) == 180
    return result


def phi(i, strength, kind):
    shift = 0.7 * LEVELS[strength] * (kind != "source_ground")
    if kind == "defect" and i == 0:
        shift *= 2
    return GAPS[i] * (1 - shift) * (2 if kind == "uniform_scale" else 1)


def prob(theta):
    return ((1 + cos(theta)) / 2, (1 - sin(theta)) / 2, 0.5)


def verify_case(row, key, peaks, archive):
    kind, k, ref, i = key
    assert type(row) is dict and set(row) == set(
        "kind strength reference probe endpoints omega coordinate samples paired_error".split()
    )
    assert row["kind"] == kind
    for name, value in zip(
        ("strength", "reference", "probe"), (k, ref, i), strict=True
    ):
        integer(row[name], value)
    s = int(kind != "source_ground")
    start = 15 if ref == 4 and s else s
    mask = 8 >> i
    end = start ^ (15 if ref == i + 1 else mask)
    for index, value in zip(
        vector(row["endpoints"], 3), (start, end, start ^ mask), strict=True
    ):
        integer(index, value)
    w = phi(i, k, kind)
    if ref == i + 1:
        coordinate = (2 if kind == "uniform_scale" else 1) * (
            sum(GAPS) - 0.26 + (1 - 2 * s) * 0.7 - (1 - s) * 0.7 * LEVELS[k] * sum(GAPS)
        )
    else:
        coordinate = w
    assert (abs(scalar(row["coordinate"]) - scalar(row["omega"])) > 1e-8) == (
        ref == i + 1
    )
    assert scalar(row["paired_error"]) >= 0
    peaks["paired"] = max(peaks["paired"], row["paired_error"])
    peaks["frequency"] = max(
        peaks["frequency"], abs(row["omega"] - w), abs(row["coordinate"] - coordinate)
    )
    if archive is not None:
        record = archive[key]
        for name, value in zip(
            ("u", "physical_v", "coordinate_v"), row["endpoints"], strict=True
        ):
            assert int(record[name]) == value
        for label, field in (("physical", "omega"), ("coordinate", "coordinate")):
            for flavor in ["energy", "phase"]:
                err = abs(float(record[f"{label}_w_{flavor}"]) - row[field])
                assert err <= 1e-10
                peaks["source"] = max(peaks["source"], err)
    for tick, sample in enumerate(vector(row["samples"], 101)):
        assert type(sample) is dict and set(sample) == {"norm", "coherence", "plus"}
        phase = w * tick / 100
        expected = 0.5 * exp(-1j * phase)
        c = complex(*map(scalar, vector(sample["coherence"], 2)))
        peaks["coherence"] = max(peaks["coherence"], abs(c - expected))
        peaks["norm"] = max(peaks["norm"], abs(scalar(sample["norm"]) - 1))
        for p, q in zip(vector(sample["plus"], 3), prob(phase), strict=True):
            peaks["projection"] = max(peaks["projection"], abs(scalar(p) - q))
    assert all(v <= TOL for name, v in peaks.items() if name != "source")


def compatible(inputs, bound):
    """Invert monotone projections. A feasible common rate must lie in every interval."""
    lo, hi = 0.90, 1.0
    for scale, j, p in inputs:
        if j == 2 or scale == 0:
            if abs(prob(0)[j] - p) > bound:
                return False
            continue

        def angle(q):
            q = min(1.0, max(0.0, q))
            return acos(2 * q - 1) if j == 0 else asin(1 - 2 * q)

        lo = max(lo, angle(p + bound) / scale)
        hi = min(hi, angle(p - bound) / scale)
    return lo <= hi


def verify_fit(fit, key, tick):
    k, mask, axes = key
    assert type(fit) is dict and set(fit) == {"rate", "distance", "separated"}
    rate = scalar(fit["rate"])
    d = scalar(fit["distance"])
    assert 0.9 <= rate <= 1 and 0 <= d <= 1
    inputs = [
        (GAPS[i] * tick / 100, j, prob(phi(i, k, "defect") * tick / 100)[j])
        for i, j in product(range(3), range(3))
        if mask & (1 << i) and axes & (1 << j)
    ]
    achieved = max(abs(prob(scale * rate)[j] - p) for scale, j, p in inputs)
    assert abs(d - achieved) <= TOL
    assert compatible(inputs, d + TOL) and (d <= TOL or not compatible(inputs, d - TOL))
    for flag, e in zip(vector(fit["separated"], len(EPS)), EPS, strict=True):
        assert type(flag) is bool and flag == (d > 2 * e + TOL)
        assert flag != compatible(inputs, 2 * e + TOL)
    assert fit["separated"][0] == bool(
        k and tick and mask & 1 and mask > 1 and axes != 4
    )
    return abs(d - achieved)


def verify(data, archive):
    assert type(data) is dict and set(data) == {"cases", "panels"}
    peaks = dict.fromkeys(
        ["paired", "frequency", "coherence", "norm", "projection", "fit"], 0.0
    )
    if archive is not None:
        peaks["source"] = 0.0
    keys = (
        (kind, k, ref, i)
        for k, kind, ref, i in product(range(3), KINDS, range(5), range(3))
    )
    for row, key in zip(vector(data["cases"], 180), keys, strict=True):
        verify_case(row, key, peaks, archive)
    results = []
    totals = [0] * len(EPS)
    for row, key in zip(
        vector(data["panels"], 84),
        product(range(3), range(1, 8), (1, 2, 4, 3)),
        strict=True,
    ):
        assert type(row) is dict and set(row) == {"strength", "probes", "axes", "fits"}
        for name, n in zip(("strength", "probes", "axes"), key, strict=True):
            integer(row[name], n)
        fits = vector(row["fits"], 91)
        for t, fit in enumerate(fits):
            peaks["fit"] = max(peaks["fit"], verify_fit(fit, key, t))
        groups = [
            [i for i, f in enumerate(fits) if f["separated"][j]]
            for j in range(len(EPS))
        ]
        totals = [n + len(g) for n, g in zip(totals, groups, strict=True)]
        results.append(
            dict(
                key=key,
                first=[g[0] if g else None for g in groups],
                counts=list(map(len, groups)),
                distances=[f["distance"] for f in fits],
                rates=[f["rate"] for f in fits],
            )
        )
    return dict(max_errors=peaks, separated=totals, panels=results)


def controls(data):
    count = 0

    def reject(function, *args):
        nonlocal count
        try:
            function(*args)
        except AssertionError:
            count += 1
        else:
            raise ValueError("altered grid accepted")

    first = data["cases"][0]
    for name, v in (
        ("omega", float("nan")),
        ("coordinate", True),
        ("reference", False),
        ("samples", []),
        ("paired_error", -0.1),
        ("junk", 1),
    ):
        reject(
            verify_case,
            dict(first, **{name: v}),
            ("standard", 0, 0, 0),
            dict.fromkeys(
                ["paired", "frequency", "coherence", "norm", "projection"], 0.0
            ),
            None,
        )
    for ch in range(3):
        part = copy.deepcopy(first)
        part["samples"][90]["plus"][ch] += 0.001
        reject(
            verify_case,
            part,
            ("standard", 0, 0, 0),
            dict.fromkeys(
                ["paired", "frequency", "coherence", "norm", "projection"], 0.0
            ),
            None,
        )
    for row in data["panels"]:
        key = (row["strength"], row["probes"], row["axes"])
        for t in (0, 36, 90):
            f = row["fits"][t]
            for field, value in (
                ("rate", 1.01),
                ("distance", 0.2),
                ("rate", float("inf")),
                ("distance", False),
                ("separated", []),
                ("separated", [0] * 5),
            ):
                reject(verify_fit, dict(f, **{field: value}), key, t)
            for i in range(5):
                flags = list(f["separated"])
                flags[i] = not flags[i]
                reject(verify_fit, dict(f, separated=flags), key, t)
    return count


def main():
    if not __debug__ or len(sys.argv) not in [2, 3]:
        raise SystemExit(
            "supply executable and optional time-matters checkout, without -O"
        )
    pin_controls()
    exe = Path(sys.argv[1]).resolve(strict=True)
    for args in [[], ["--extra"], ["--grid", "--grid"], ["--grid", "0.1"]]:
        bad = subprocess.run([exe, *args], capture_output=True, timeout=10)
        assert bad.returncode == 2 and not bad.stdout
    raw = subprocess.check_output([exe, "--grid"], timeout=30)
    data = json.loads(raw, object_pairs_hook=unique)
    archive = source_csv(Path(sys.argv[2])) if len(sys.argv) == 3 else None
    result = verify(data, archive)
    result.update(
        rejected=controls(data),
        cli_refusals=4,
        grid_sha256=hashlib.sha256(raw).hexdigest(),
    )
    if archive is not None:
        del result["panels"]
        result.update(csv_sha256=CSV_SHA, archived_rows=len(archive))
    print(json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    main()
