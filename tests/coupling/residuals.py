"""Recompute committed implicit residuals independently with exact Python fractions."""
from fractions import Fraction as F
import hashlib
from itertools import product
import json
from pathlib import Path
import subprocess
import sys

LIMIT = F(2, 10**15)


def check(ok, label):
    if not ok:
        raise ValueError(label)


def audit(exe):
    proc = subprocess.run([exe], capture_output=True, timeout=30, check=True)
    expected = set(product(("pair", "ramp", "switch"), [2**n for n in range(8)],
                           ((1, 1), (2, 4), (4, 2), (8, 8))))
    expected.add(("stiff", 128, (2, 4)))
    clock = stop = 0
    peak = F()
    count = 0
    breaches = []
    mismatch = 0
    for line in proc.stdout.splitlines():
        obj = json.loads(line)
        if isinstance(obj, dict):
            check(clock == stop, "lost windows")
            case, hz = obj["case"], obj["windows_per_second"]
            expected.remove((case, hz, tuple(obj["local"])))
            check(obj["scheme"] == "implicit", "scheme")
            plan = obj
            clock, a, b = 0, F(1), F(0)
            stop = (15 if case == "switch" else 30)*1024
            continue
        tick, left, right, amount, recorded = obj
        target = (clock//(1024//hz)+1)*(1024//hz)
        if case == "switch" and clock < 7680:
            target = min(target, 7680)
        check(tick == target and tick <= stop, "window grid")
        x, y = F(left), F(right)
        forward, reverse = F(3, 20), F(1, 20)
        if case == "switch" and clock >= 7680:
            forward, reverse = reverse, forward
        if case == "stiff":
            forward, reverse = F(15), F(5)
        residual = abs(F(tick-clock, 2048)*(forward*(a+x)-reverse*(b+y))-F(amount))
        peak = max(peak, residual)
        mismatch += abs(float(residual)-recorded) > 1e-30
        if residual > LIMIT:
            breaches.append(dict(plan=plan, tick=tick, begin=[float(a), float(b)], end=[left, right],
                                 signed_mol=amount, reported_mol=recorded,
                                 exact_fraction=str(residual), exact_mol=float(residual)))
        a, b, clock = x, y, tick
        count += 1
    check(clock == stop and not expected, "missing case")
    return dict(binary_sha256=hashlib.sha256(exe.read_bytes()).hexdigest(),
                output_sha256=hashlib.sha256(proc.stdout).hexdigest(),
                output_bytes=len(proc.stdout), implicit_windows=count, peak_mol=float(peak),
                breaches=breaches, reported_differences_above_1e_30_mol=mismatch)


if __name__ == "__main__":
    report = audit(Path(sys.argv[1]).resolve())
    print(json.dumps(report, sort_keys=True))
    if sys.argv[2:] != ["--diagnose"]:
        check(len(sys.argv) == 2 and not report["breaches"] and
              not report["reported_differences_above_1e_30_mol"], "residual or reporting mismatch")
