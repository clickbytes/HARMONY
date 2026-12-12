"""Independent references for the fixed clock study, using the earlier network oracle."""
from decimal import Decimal as D, localcontext
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/"tests/network"))
from reference import reference, mp  # noqa: E402

SECOND = 1024
EVENT = 7680
NAMES = ("a", "b", "c", "ab", "bc", "feed")


def require(ok, label):
    if not ok:
        raise ValueError(label)


def switch():
    fixture = json.loads((ROOT/"knowledge/models/queue/switch.json").read_bytes())
    require(fixture["initial"]["stock_mmol"] == [1000, 0] and fixture["horizon_ms"] == 15000,
            "initial switch state")
    event, = fixture["events"]
    require(event["at_ms"] == 7500 and event["action"]["forward_per_ks"] == 50 and
            event["action"]["reverse_per_ks"] == 150 and event["action"]["meter_mmol_per_s"] == 0,
            "switch coefficients")
    rows = {}
    with localcontext() as ctx:
        ctx.prec = 90
        a1 = D("0.25")+D("0.75")*D("-1.5").exp()
        for tick in sorted([t*SECOND for t in range(16)] + [EVENT]):
            t = D(tick)/SECOND
            a = (D("0.25")+D("0.75")*(-t/5).exp() if tick <= EVENT else
                 D("0.75")+(a1-D("0.75"))*(-(t-D("7.5"))/5).exp())
            rows[tick] = [float(a), float(1-a), 0., float(1-a), 0., 0.]
    return rows


def stiff():
    # Augment the state [A,B,C] with t and 1. Compute flows from balance.
    with mp.workdps(80):
        matrix = mp.matrix([[mp.mpf(s) for s in row] for row in [
            ("-15", "5", "0", "0.001", "0.01"),
            ("15", "-5.12", "0.03", "0", "0"),
            ("0", "0.12", "-0.03", "0", "0"),
            ("0", "0", "0", "0", "1"),
            ("0", "0", "0", "0", "0"),
        ]])
        state = mp.matrix([1, 0, 0, 0, 1])
        step = mp.expm(matrix)
        rows = {}
        for t in range(31):
            a, b, c, clock, one = state
            feed = mp.mpf("0.01")*t + mp.mpf("0.0005")*t*t
            require(max(abs(a+b+c-1-feed), abs(clock-t), abs(one-1)) < mp.mpf("1e-65"),
                    "stress reference")
            rows[t*SECOND] = list(map(float, (a, b, c, 1+feed-a, c, feed)))
            state = step*state
        rates = sorted(float(abs(value)) for value in mp.eig(matrix[:3,:3], left=False, right=False))
        require(rates[0] < 1e-65 and rates[1] > 0, "relaxation modes")
        return rows, dict(nonzero_decay_per_s=rates[1:], ratio=rates[2]/rates[1])


def all_references():
    tables, checks = {}, {}
    for case in ("pair", "ramp"):
        summary, numerical, _ = reference(case)
        tables[case] = {i*SECOND: row for i, row in enumerate(numerical)}
        checks[case] = summary
    tables["switch"] = switch()
    tables["stiff"], checks["stiff"] = stiff()
    return tables, checks


def local(probe):
    # C' = 0.12*(0.15*t) - 0.15*C in a right cell forced by a constant inlet.
    with localcontext() as ctx:
        ctx.prec = 90
        rate = D("0.15")
        exact = D("0.12")*(1-(1-(-rate).exp())/rate)
        errors = []
        for n, (count, (b, c)) in zip((1, 2, 4, 8), probe, strict=True):
            require(n == count and abs(b+c-0.15) <= 2e-12, "local conservation")
            error = abs(D(c)-exact)
            if errors:
                require(error < D("0.4")*errors[-1], "local convergence")
            errors.append(error)
        return {"exact_c_mol": str(exact), "peak_c_error_mol": list(map(float, errors))}
