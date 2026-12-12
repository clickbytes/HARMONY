"""Portable replay of the reviewer's seed 30131 corpus, using a local release library."""

import hashlib
import subprocess
import tempfile
from pathlib import Path
import sys
import os
import math
import random
import collections
from decimal import Decimal as D, getcontext

if not __debug__:
    raise SystemExit("Assertions required")
getcontext().prec = 170
R = random.Random(30131)
low = 2.0**-20
rows = []


def append(a, b, k, r, p, t, mask):
    rows.append(tuple(map(float, (a, b, k, r, p, t, mask))))


for t in range(31):
    for scale, p, mask in [(1.0, 0.0, 1), (20.0, 0.0, 5), (1.0, 0.01, 3)]:
        append(scale, 0, 0.15, 0.05, p, t, mask)
for x in [
    (0.03, 1, 0, 0, 0.1, 0.3, 2),
    (1.5, 0, 0.1, 0, -0.15000000000000002, 1, 3),
    (1.5, 1, 0.1, 0.15000000000000002, 0, 1, 1),
    (1, 1, 0.1, 0.2, 0.1, 1, 3),
    (1, 0, 0.125, 0, -0.125, 4, 3),
    (0, 1, 0, 0, -1.0, 1, 2),
    (1, 1, 0, 0, 1, 2, 2),
    (low, 32, low, 0, 0, low, 1),
    (1, 0, 0, 0, 0.125, 2, 3),
]:
    append(*x)
for i in range(700):
    a, b, k, r, p, t = [R.uniform(low, m) for m in (32, 32, 1, 1, 1, 30)]
    if i % 2:
        p = -p
    if i % 3 == 0:
        b = 0.0
    if i % 5 == 0:
        r = 0.0
    if i % 7 == 0:
        a = low
    if i % 11 == 0:
        k = low
    if i % 13 == 0:
        t = low
    if i % 17 == 0:
        t = 0
    if i % 19 == 0:
        a = b = 0.0
    if i % 23 == 0:
        k = r = 0.0
    mask = R.choice([1, 2, 3, 5])
    append(
        a, b, k if mask & 1 else 0, r if mask & 1 else 0, p if mask & 2 else 0, t, mask
    )
for i in range(100):
    a, k, t = R.uniform(1, 2), R.uniform(0.01, 0.49), R.uniform(0.01, 29.99)
    append(a, 0, k, 0, -a * k, t, 3)
    append(a, 1, k, a * k, 0, t, 1)
    append(k * t, 1, 0, 0, k, t, 2)
    pp = k * a / (math.expm1(k * t))
    if low <= pp <= 1:
        append(a, 1, k, 0, pp, t, 3)
for j in range(7):
    for mask in [1, 3]:
        q = [1.0, 1.0, 0.15, 0.05, 0.01 if mask == 3 else 0.0, 1.0, mask]
        if j == 4 and mask != 3:
            continue
        for bad in [float("nan"), float("inf"), -float("inf"), -2.0, low / 2]:
            if j == 6:
                continue
            q[j] = bad
            append(*q)
for flag in [0, 4, 6, 7]:
    append(1, 1, 0.25, 0.125, 0.25, 1, flag)
data = "".join(" ".join(map(repr, r)) + "\n" for r in rows).encode()
release = Path(
    sys.argv[1] if len(sys.argv) > 1 else "crates/harmony-composer/target/release"
).resolve()
with tempfile.TemporaryDirectory() as work:
    probe = Path(work) / ("probe.exe" if os.name == "nt" else "probe")
    subprocess.run(
        [
            "rustc",
            "--edition=2024",
            str(Path(__file__).with_name("probe.rs")),
            "--extern",
            "harmony_composer=" + str(release / "libharmony_composer.rlib"),
            "-L",
            "dependency=" + str(release / "deps"),
            "-o",
            str(probe),
        ],
        timeout=90,
        check=True,
    )
    actual = subprocess.run(
        [probe], input=data, stdout=subprocess.PIPE, timeout=10, check=True
    ).stdout
print("probe output", hashlib.sha256(actual).hexdigest())
print("data digest", hashlib.sha256(data).hexdigest(), len(rows))
counts = collections.Counter()
peaks = [D(0)] * 6
for j, (row, out) in enumerate(zip(rows, actual.decode().splitlines(), strict=True)):
    a, b, k, r, p, t, h = map(D.from_float, row)
    kind, *rest = out.split()
    if (
        not all(math.isfinite(x) for x in row)
        or any(x < 0 or (0 < x < low) for x in row[:4] + row[5:6])
        or abs(p) > 1
        or (0 < abs(p) < low)
        or h in (0, 4, 6, 7)
    ):
        assert kind == "compile", (j, row, out)
        counts["invalid compilation refused"] += 1
        continue
    assert kind != "compile", (j, row, out)
    s = k + r
    if s and t:
        # Convolution integral of the forcing in the equation for A.
        u = (-t * s).exp()
        final_a = a * u + (r * (a + b) - p) * (1 - u) / s
        # Exact identity for representable initial rates with zero net.
        if k * a - r * b + p == 0:
            final_a = a
    else:
        final_a = a - p * t
    final_b = a + b - final_a
    integral = a - final_a
    ref = [final_a, final_b, integral - p * t, p * t, D(0), D(0)]
    negative = min(final_a, final_b) < 0
    if kind == "error":
        if j < 93:
            raise AssertionError((j, row, out))
        label = "declined " + rest[0] + (" negative" if negative else " nonnegative")
    else:
        A, B, E, M, res = map(lambda x: D.from_float(float(x)), rest)
        errs = [abs(x - y) for x, y in zip((A, B, E, M, res, A + B - a - b), ref)]
        peaks = [max(x, y) for x, y in zip(peaks, errs)]
        if max(errs) > D("2e-12"):
            label = "tolerance"
        elif negative:
            label = "accepted negative"
        elif integral != 0 and (A == a or B == b):
            label = "lost stock change"
        elif integral * (E + M) < 0:
            label = "wrong sign"
        else:
            label = "pass"
    if (
        label in ("tolerance", "accepted negative", "wrong sign", "lost stock change")
        and counts[label] < 3
    ):
        print(
            "case", j, label, row, out, float(final_a), float(final_b), float(integral)
        )
    counts[label] += 1
print(counts)
print(
    "max accepted errors in A,B,exchange,meter,reported balance,reconstructed balance",
    list(map(float, peaks)),
)

assert not (
    counts.keys()
    - {
        "pass",
        "invalid compilation refused",
        "declined Precision negative",
        "declined Precision nonnegative",
        "declined Exhausted negative",
    }
)
assert counts["invalid compilation refused"] == 59 and len(rows) == 1250
