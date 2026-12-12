"""Independent G03.02 review recurrence and regression cases, adapted for local replay."""

import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from decimal import Decimal as D, getcontext

getcontext().prec = 85
if len(sys.argv) != 2 or not __debug__:
    raise SystemExit("use Python without -O and supply harmony-network")
exe = Path(sys.argv[1]).resolve(strict=True)
models = Path(__file__).resolve().parents[2] / "knowledge/models/networks"
res = [1, 2, 4, 8, 16, 32]


def solution(data):
    a, b, c = data["initial"]
    f, g, r, s = [
        data["rates_per_s"][k] for k in ("a_to_b", "b_to_a", "b_to_c", "c_to_b")
    ]
    u, m = [data["inflow_a"][k] for k in ("start_mol_per_s", "slope_mol_per_s2")]
    # Solve directly for cumulative P,Q via coefficient recurrence with analytic forcing.
    # P' = f*(a+U)-g*b-(f+g)*P+g*Q; Q' = r*b-s*c+r*P-(r+s)*Q.
    p = q = D(0)
    coeff = []
    for n in range(180):
        h = [f * a - g * b, f * u, f * m / 2][n] if n < 3 else D(0)
        j = r * b - s * c if n == 0 else D(0)
        p, q = (h - (f + g) * p + g * q) / (n + 1), (j + r * p - (r + s) * q) / (n + 1)
        coeff.append((p, q))
    for t in range(31):
        p = q = D(0)
        for x, y in reversed(coeff):
            p, q = t * (p + x), t * (q + y)
        feed = t * (u + t * m / 2)
        yield (a + feed - p, b + p - q, c + q, p, q, feed)


def check(path, case, resolutions):
    raw = path.read_bytes()
    model = json.loads(raw, parse_int=D, parse_float=D)
    ref = list(solution(model))
    if case == "pair":
        pairerr = max(
            abs(aa - D(".25") - D(".75") * (-D(t) / 5).exp())
            for t, (aa, *_) in enumerate(ref)
        )
        assert pairerr < D("1e-75")
        print("pair analytic vs recurrence", pairerr)
    a0, b0, c0 = model["initial"]
    curve = []
    maxbal = D(0)
    maxfeed = D(0)
    for n in resolutions:
        run = subprocess.run([exe, path, str(n)], capture_output=True, timeout=10)
        assert not run.stderr and run.returncode == 0, (case, n, run.stderr)
        val = json.loads(run.stdout)
        assert val["input_sha256"] == hashlib.sha256(raw).hexdigest() and val[
            "internal_incidence"
        ] == [[-1, 0], [1, -1], [0, 1]]
        obj = val["trajectory"]
        assert (
            obj["steps_per_second"] == n
            and obj["evaluations"] == 120 * n
            and len(obj["samples"]) == 31
        )
        err = [D(0)] * 6
        for t, (expected, row) in enumerate(zip(ref, obj["samples"])):
            assert row["seconds"] == t
            a, b, c, p, q, feed = [
                D(x)
                for x in row["stock_mol"] + row["transfer_mol"] + [row["inflow_mol"]]
            ]
            assert min(a, b, c, feed) >= 0
            err = [
                max(old, abs(ex - obs))
                for old, ex, obs in zip(err, expected, [a, b, c, p, q, feed])
            ]
            residuals = (
                a + b + c - a0 - b0 - c0 - expected[5],
                a + p - a0 - feed,
                b - p + q - b0,
                c - c0 - q,
                D(row["total_mol"]) - a0 - b0 - c0 - expected[5],
                D(row["residual_mol"]),
            )
            maxbal = max(maxbal, *map(abs, residuals))
            maxfeed = max(maxfeed, err[-1])
        curve.append(max(err[:3]))

    def fmt(seq):
        return [float("%.8g" % x) for x in seq]

    print(
        case,
        "stock curve",
        fmt(curve),
        "finest channels",
        fmt(err),
        "worst balances,feed",
        fmt([maxbal, maxfeed]),
        "last flows",
        fmt([p, q]),
    )
    if case in ["pair", "ramp"]:
        assert max(err) < D("5e-10") and all(
            x < D("1e-12") or x > 8 * y for x, y in zip(curve, curve[1:])
        )
    if case == "reversed":
        assert max(p, q) < 0
    if case == "upper":
        assert max(err[:3]) > D("5e-10"), (
            "re-evaluate the known failure if accuracy improves"
        )
    assert max(maxbal, maxfeed) < D("2e-12")


for case in ("pair", "ramp"):
    check(models / (case + ".json"), case, res)
with tempfile.TemporaryDirectory() as work:
    path = Path(work) / "cases.json"

    raw = (models / "ramp.json").read_bytes()
    for case, initial, rates, feed in [
        ("reversed", [0, 0, 2], [0.15, 0.05, 0.12, 0.03], [0, 0]),
        ("down", [0, 0, 0], [0] * 4, [0.05, -0.001]),
        ("dead", [2, 3, 5], [0] * 4, [0, 0]),
        ("repeated-eigenvalue", [1, 0, 0], [0.125, 0, 0.125, 0], [0.025, -0.0005]),
        ("upper", [32, 0, 32], [0.25, 0.25, 0.25, 0.25], [0.1, 0]),
        ("floor", [2**-20, 0, 0], [2**-20] * 4, [0, 2**-20]),
    ]:
        obj = json.loads(raw)
        obj.update(initial=initial, id=case)
        for k, v in zip(obj["rates_per_s"], rates):
            obj["rates_per_s"][k] = v
        for k, v in zip(obj["inflow_a"], feed):
            obj["inflow_a"][k] = v
        path.write_text(json.dumps(obj))
        check(path, case, res)
    invalid = [
        raw.replace(b"0.15", v, 1)
        for v in [
            b"-1e-500",
            b"1e-400",
            b"1e400",
            b"0.25001",
            b"1e-7",
            b"-0.01",
            b"true",
            b"null",
            b'0.1, "a_to_b": 0.1',
        ]
    ]
    invalid.extend(
        [
            raw.replace(b'"mol"', b'"g"'),
            raw.replace(b'"ramp"', b'"2bad"'),
            raw.replace(b"0.001", b"-0.001"),
            raw + b" " * 65536,
            raw.replace(b"0.001", b"0.0011"),
            raw.replace(b"0.01,", b"0.0999,"),
            raw.replace(b"0.01,", b"-0.001,"),
            raw + b"{}",
        ]
    )
    cases = [(bad, "32") for bad in invalid] + [
        (raw, n) for n in ["0", "5", "31", "-2", "64", "1.0", "4294967296"]
    ]
    for bad, n in cases:
        path.write_bytes(bad)
        run = subprocess.run([exe, path, n], capture_output=True, timeout=10)
        assert run.returncode == 2 and run.stderr and not run.stdout
    print("negative CLI", len(cases))

    # A decimal endpoint of zero is slightly negative under binary64 fused evaluation.
    obj = json.loads(raw)
    obj["inflow_a"] = {"start_mol_per_s": 0.03, "slope_mol_per_s2": -0.001}
    path.write_text(json.dumps(obj), encoding="utf-8")
    endpoint = subprocess.run([exe, path, "32"], capture_output=True, timeout=10)
    assert (
        endpoint.returncode == 2
        and b"inflow outside domain" in endpoint.stderr
        and not endpoint.stdout
    )
    print("decimal boundary refused as documented")
