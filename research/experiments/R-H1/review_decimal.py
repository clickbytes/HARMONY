"""Additional replay of the independent /root/review_numeric 90-digit review probe.
Run at repository root with the release executable as the only argument.
This supplemental check requires byte identity with the archived Windows traces.
"""

from pathlib import Path
import math
import json
import hashlib
import subprocess
import sys
from decimal import Decimal as D, getcontext
from collections import defaultdict

getcontext().prec = 90
if len(sys.argv) != 2 or not __debug__:
    raise SystemExit("use Python without -O and supply the release executable")
tmp = Path(__file__).parent
exe = Path(sys.argv[1]).resolve(strict=True)
corpus = json.loads(Path("research/experiments/R-H1/corpus.json").read_bytes())
original = json.loads(Path("research/evidence/G03.06/comparison.json").read_bytes())
assert len(corpus) == 11 and all(
    c["status"] == "passed" for c in original["cases"].values()
)


def modal(c, t):
    init = [D(x) / 1000 for x in c["initial_mmol"]]
    rates = [D(x) / 1000 for x in c["rates_milli_per_s"]]
    a, b = init[:2]
    f, r = rates[:2]
    p = f * a - r * b
    t = D(t)
    if len(init) == 2:
        j = p * (1 - (-(f + r) * t).exp()) / (f + r)
        return [a - j, b + j, j, a + b]
    z = init[2]
    g, s = rates[2:]
    q = g * b - s * z
    u, v = D(c["feed_umol_per_s"]) / 10**6, D(c["slope_umol_per_s2"]) / 10**6
    # Flux integrals satisfy J' = [[-F,r],[g,-G]] J + [p+f*(u t+v t^2/2),q]
    F, G = f + r, g + s
    disc = ((F - G) ** 2 + 4 * r * g).sqrt()
    lo, hi = (-(F + G) - disc) / 2, (-(F + G) + disc) / 2
    j = k = D(0)
    for lam, other in [(lo, hi), (hi, lo)]:
        i0 = ((lam * t).exp() - 1) / lam
        i1 = (i0 - t) / lam
        i2 = (i1 - t * t / 2) / lam
        a1 = p * i0 + f * (u * i1 + v * i2)
        a2 = q * i0
        j += ((-F - other) * a1 + r * a2) / (lam - other)
        k += (g * a1 + (-G - other) * a2) / (lam - other)
    v_in = u * t + v * t * t / 2
    return [a + v_in - j, b + j - k, z + k, j, k, v_in, sum(init) + v_in]


def spring(c):
    x, v, m = [D(c[k]) / 1000 for k in ["position_mm", "speed_mm_per_s", "mass_g"]]
    k = D(c["stiffness_n_per_m"])
    w = (k / m).sqrt()
    dt = w / 8
    E = (m * v * v + k * x * x) / 2
    co, si = D(1), dt
    for i in range(1, 40):
        co += (-1) ** i * dt ** (2 * i) / math.factorial(2 * i)
        si += (-1) ** i * dt ** (2 * i + 1) / math.factorial(2 * i + 1)
    result = []
    for _ in range(257):
        result.append([x, v, E])
        x, v = co * x + si * v / w, co * v - si * w * x
    return result


def electrical(c):
    V = D(c["source_mv"]) / 1000
    a, b = c["resistance_ohm"]
    current = V / (a + b)
    p, q = a * current, b * current
    return [[current, p, q, p * current, q * current, -V * current]]


def calendar(c):
    buckets = defaultdict(dict)
    for t, p, z in c["actions"]:
        assert p not in buckets[t] and 0 <= t <= c["end_ms"]
        buckets[t][p] = z
    n = a = r = d = 0
    history = []
    samples = []
    for t in range(c["end_ms"] + 1):
        for p in sorted(buckets[t]):
            z = buckets[t][p]
            before = [n, a, r, d]
            assert z in (-1, 1) and n + z >= 0
            prev = n
            n = min(1, n + z)
            r += prev + z - n
            d += int(z < 0)
            a += int(z > 0)
            assert n == a - r - d
            history.append(
                dict(
                    event=dict(tick=t, priority=p, code=z),
                    before=before,
                    after=[n, a, r, d],
                )
            )
        if not t % 500:
            samples.append([n, a, r, d])
    return samples, history


def ref(c):
    kind = c["family"]
    if kind == "queue":
        return calendar(c)
    if kind == "circuit":
        return electrical(c), []
    if kind == "oscillator":
        return spring(c), []
    return [modal(c, t) for t in range(31)], []


def balance(c, row, t):
    family = c["family"]
    if family == "queue":
        n, a, r, d = row
        return [a - n - r - d]
    if family == "circuit":
        i, a, b, p, q, w = row
        return [a + b - D(c["source_mv"]) / 1000, p + q + w]
    if family == "oscillator":
        m = D(c["mass_g"]) / 1000
        k = D(c["stiffness_n_per_m"])
        x, v, e = row
        e0 = (k * c["position_mm"] ** 2 + m * c["speed_mm_per_s"] ** 2) / 2000000
        et = (k * x * x + m * v * v) / 2
        assert abs(et - e) < D("2e-12")
        return [et / e0 - 1]
    init = [D(x) / 1000 for x in c["initial_mmol"]]
    assert min(row[: len(init)]) >= 0
    assert abs(sum(row[: len(init)]) - row[-1]) < D("2e-12")
    if family == "exchange":
        a, b, j, total = row
        return [a + j - init[0], b - j - init[1], total - sum(init)]
    a, b, z, j, k, v_in, total = row
    required = (
        D(c["feed_umol_per_s"]) * t + D(c["slope_umol_per_s2"]) * t * t / 2
    ) / 10**6
    return [
        a + j - v_in - init[0],
        b + k - j - init[1],
        z - k - init[2],
        v_in - required,
        total - sum(init) - required,
    ]


allbal = defaultdict(float)
ratios = []
totalframes = 0
for name, c in corpus.items():
    kind = c["family"]
    expected, events = ref(c)
    order = [2] if kind in ("queue", "circuit") else range(3)
    raw = original["cases"][name]
    high = []
    for level, record in zip(order, raw["levels"], strict=True):
        cmd = [name, str(level)]
        calls = [v for v in original["calls"] if v["args"] == cmd]
        out = subprocess.check_output([exe, *cmd], cwd=tmp, timeout=10)
        assert len(calls) == 2 and all(
            v["sha256"] == hashlib.sha256(out).hexdigest()
            and v["bytes"] == len(out)
            and v["exit"] == 0
            for v in calls
        )
        trace = json.loads(out)["trace"]
        hz = {
            "exchange": 8 << level,
            "transport": 8 << level,
            "oscillator": 32 << level,
            "circuit": 1,
            "queue": 1000,
        }[kind]
        stride = 500 if kind == "queue" else hz // 8 if kind == "oscillator" else hz
        end = stride * (len(expected) - 1)
        assert trace["clock"] == dict(hz=hz, end=end, stride=stride)
        assert trace["work"] == dict(
            projections=len(expected),
            derivative_calls=0 if events else end * 4,
            scalar_solves=int(kind == "circuit"),
            transitions=len(events),
        )
        assert events == trace["changes"] == record["changes"]
        fields = [
            x[0] for x in trace["layout"]["state"] + trace["layout"]["observations"]
        ]
        if kind == "oscillator":
            fields.append("phase")
            w = math.sqrt(c["stiffness_n_per_m"] * 1000 / c["mass_g"])
            previous = None
            deltas = []
        peaks = {key: 0.0 for key in fields}
        rows = trace["samples"]
        biggest = 0.0
        for k, (frame, E) in enumerate(zip(rows, expected, strict=True)):
            totalframes += 1
            assert frame["tick"] == k * stride
            t = D(frame["tick"]) / hz
            state = frame["state"]["count" if kind == "queue" else "real"]
            if kind == "queue":
                assert state == E and all(type(x) is int for x in state)
            row = list(map(D, state + frame["readings"]["values"]))
            diffs = [float(abs(x - y)) for x, y in zip(row, E, strict=True)]
            checks = balance(c, row, t)
            for res, a in zip(checks, frame["readings"]["residuals"], strict=True):
                assert abs(res - D(a)) <= D("2e-12")
                biggest = max(biggest, float(abs(res)))
            if kind == "oscillator":
                x, v = state
                current = complex(x, -v / w)
                if previous is not None:
                    z = current * previous.conjugate()
                    deltas.append(math.atan2(z.imag, z.real))
                previous = current
                diffs.append(abs(math.fsum(deltas) - w * float(t)))
            for key, d in zip(fields, diffs, strict=True):
                peaks[key] = max(d, peaks[key])
        if kind == "oscillator":
            assert biggest <= (4e-9 if level == 2 else 5e-6)
        elif kind == "queue":
            assert biggest == 0
        else:
            assert biggest <= 2e-12
        for key, d in peaks.items():
            diff = abs(d - record["peak_errors"]["oracle"][key]["error"])
            assert diff <= (1e-12 if key == "phase" else 1e-60), (
                name,
                level,
                key,
                d,
                record["peak_errors"]["oracle"][key]["error"],
                diff,
            )
            if level == 2:
                limit = {
                    "exchange": 5e-10,
                    "transport": 5e-10,
                    "oscillator": {
                        "x": 2e-8,
                        "v": 3e-8,
                        "energy": 1e-9,
                        "phase": 1e-7,
                    }.get(key),
                    "circuit": 2e-12,
                    "queue": 0,
                }[kind]
                assert (
                    d <= limit
                    and record["peak_errors"]["direct"][key]["error"] <= limit
                )
        if len(order) == 3:
            columns = (
                ["x"]
                if kind == "oscillator"
                else (["A", "B"] if kind == "exchange" else ["A", "B", "C"])
            )
            high.append(max(peaks[key] for key in columns))
            if len(high) > 1:
                assert high[-2] > 1e-12 and high[-2] >= 8 * high[-1]
                ratios.append(high[-2] / high[-1])
        allbal[kind] = max(biggest, allbal[kind])
        if level == 2:
            print(
                name,
                "peak",
                max(peaks.values()),
                "balance",
                biggest,
                "values",
                peaks if kind == "oscillator" else record["endpoint"],
            )
print(
    "total",
    totalframes,
    "refinement",
    min(ratios),
    max(ratios),
    "all residuals",
    dict(allbal),
)
