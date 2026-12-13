"""Common driver utilities for the frozen selection workload."""
from decimal import Decimal as D, getcontext
from hashlib import sha256
import json
from pathlib import Path
import platform
import subprocess
import sys
import time

getcontext().prec = 110
ROOT = Path(__file__).resolve().parents[3]
EVIDENCE = ROOT / "research/evidence/G05.03"
METHODS = ["Invariant", "Grouped", "Enclosure", "Resolved"]
RATES = ["1_and_1_per_s", "1_and_3_per_s"]
TARGETS = ["Total", "RemainingA"]
COVERAGE = [False, False, True, True]
RETENTION = {k: D(-k).exp() for k in (1, 3)}
FMOL = 10**15
TOL = {"Tight": 1000, "Loose": 10**13}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def encode(x):
    return json.dumps(x, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def digest(raw):
    return sha256(raw).hexdigest()


def strict(raw):
    def unique(pairs):
        obj = dict(pairs)
        require(len(obj) == len(pairs), "duplicate key")
        return obj
    data = json.loads(raw, object_pairs_hook=unique)
    encode(data)
    return data


def reference(unequal, total, ppm):
    if total:
        return D(1)
    if not unequal:
        return RETENTION[1]
    return (ppm * RETENTION[1] + (10**6-ppm)*RETENTION[3])/10**6


def refinement():
    history = []
    for steps in (8, 32, 128):
        errors = []
        for k in (1, 3):
            step = D(1)
            for i in range(6, 0, -1):
                step = 1 - D(k)*step/(steps*i)
            errors.append(abs(step**steps - RETENTION[k]))
        history.append(dict(steps=steps, endpoint_errors_mol=list(map(str, errors))))
    worst = [max(map(D, row["endpoint_errors_mol"])) for row in history]
    require(worst[0] > worst[1] > worst[2] and worst[2] < D("1e-12"), "refinement")
    return history


def executable():
    require(len(sys.argv) == 2, "supply the built reference executable")
    path = Path(sys.argv[1]).resolve(strict=True)
    require(path.is_file(), "missing binary")
    return path


def invoke(path, operation, prices=()):
    args = [str(path), operation, *map(str, prices)]
    start = time.perf_counter_ns()
    run = subprocess.run(args, timeout=3, capture_output=True, check=True)
    require(not run.stderr, "solver diagnostics")
    data = strict(run.stdout)
    record = dict(stdout_sha256=digest(run.stdout), stdout_bytes=len(run.stdout),
                  child_and_decode_ns=time.perf_counter_ns()-start)
    return data, record


def check_calibration(c):
    require(set(c) == {"calls_per_pass", "warmup_ns", "passes_ns", "prices", "covered",
                       "fixed", "fixed_tied_mask"}, "calibration format")
    require(c["calls_per_pass"] == [8704, 8704, 17408, 17408], "work counts")
    require(len(c["passes_ns"]) == 9 and c["covered"] == COVERAGE, "coverage")
    for row in [c["warmup_ns"], *c["passes_ns"]]:
        require(len(row) == 4 and all(type(x) is int and x > 0 for x in row), "clock")
    expected = []
    for i, calls in enumerate(c["calls_per_pass"]):
        ns = sorted(row[i] for row in c["passes_ns"])[4]
        expected.append((ns*1000 + calls-1)//calls)
    require(encode(c["prices"]) == encode(expected), "price computation")
    winners = [i for i in (2, 3) if expected[i] == min(expected[2:])]
    require(c["fixed"] == METHODS[winners[0]] and
            c["fixed_tied_mask"] == sum(1 << i for i in winners), "fixed choice")
    return expected


def environment(path):
    return dict(binary_sha256=digest(path.read_bytes()), python=platform.python_version(),
                platform=platform.platform(), processor=platform.processor(),
                clock_resolution_s=time.get_clock_info("perf_counter").resolution)


def capture(path):
    env = environment(path)
    checks = refinement()
    start = time.perf_counter_ns()
    cal, cost = invoke(path, "calibrate")
    check_calibration(cal)
    return dict(calibration=cal, cost=cost, calibration_ns=time.perf_counter_ns()-start,
                environment=env, refinement=checks)


if __name__ == "__main__":
    sys.stdout.buffer.write(encode(capture(executable())) + b"\n")
