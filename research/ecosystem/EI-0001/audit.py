"""Independent EI-0001 reference, oracle and negative controls. Run from the HARMONY root."""
from decimal import Decimal as D, localcontext
from fractions import Fraction
from hashlib import sha256
import json
from math import factorial
from pathlib import Path
import subprocess
import sys

import numpy as np
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[3]
DOCS = ROOT / "docs/spec/feedback"
EXAMPLE = "example:HARMONY/GAP-0001"
FMOL, PPM = 10**15, 10**6
LIMIT, ROUNDING = D("0.01"), D("3e-15")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(data):
    return sha256(data).hexdigest()


def read_source():
    hashes = {
        "gap-0001.json": "f2027bea3bcf93fdd55fc9568590dd5553d354b1979c8c379d96c2ed14ac9a49",
        "gap-v1.schema.json": "3f5770423c2a7f6bc3f0b1cbcea3bf274d2c0dca07661c99bbb97e52a3be42cc",
        "capabilities.json": "aea472d0435237fa899d39a927e090d53a96f82e4c7fbc2e763d3215b8944473",
    }
    for file, pin in hashes.items():
        raw = (DOCS / file).read_bytes().replace(b"\r\n", b"\n")
        require(digest(raw) == pin, "unexpected input " + file)
    snap = json.loads((DOCS / "gap-0001.json").read_bytes())
    Draft202012Validator(json.loads((DOCS / "gap-v1.schema.json").read_bytes())).validate(snap)
    require(snap["fixture"] == {
        "initial_a_mol": 1, "initial_b_mol": 0, "time_s": 1,
        "slow_per_s": 1, "fast_per_s": 3, "slow_fractions": [0, 0.5, 1],
    } and snap["protocol"]["revision"] == "tutorial-1", "fixture")
    return snap, hashes


def invoke(*args, expected=0):
    proc = subprocess.run(args, cwd=ROOT, timeout=30, capture_output=True)
    require(proc.returncode == expected, (args, proc.stderr))
    if expected:
        require(not proc.stdout and proc.stderr, "expected explicit refusal without data")
    return proc.stdout


def reference(k):
    value = D(-k).exp()
    # Direct rational sums independent of the Rust recurrence and long division.
    sums = [sum(Fraction((-k)**i, factorial(i)) for i in range(n+1)) for n in (31, 32)]
    require(sums[0] < Fraction(value) < sums[1], "Taylor remainder")
    low, high = map(lambda q: q*FMOL, sums)
    return value, [low.__floor__(), high.__ceil__()]


def check_assessment(case, first, second, reading=None):
    if reading is None:
        lower, upper = 0, PPM
        info = "pooled"
    else:
        center, radius = reading
        lower, upper = max(center-radius, 0), min(center+radius, PPM)
        info = {"additional": {"center_ppm": center, "radius_ppm": radius}}
    require(case["information"] == info and case["slow_fraction_ppm"] == [lower, upper], "input")
    require(case["rates"] == ("1_and_1_per_s" if first == second else "1_and_3_per_s"), "rates")
    require(case["limit_fmol"] == LIMIT*FMOL, "prediction limit")
    low, high = [second + (first-second)*p/PPM for p in (lower, upper)]
    a, b = [D(x)/FMOL for x in case["remaining_a_fmol"]]
    require(0 <= low-a <= ROUNDING and 0 <= b-high <= ROUNDING, "containment")
    error = (high-low)/2
    ell, u = [D(x)/FMOL for x in case["minimax_error_fmol"]]
    require(0 <= ell <= error <= u and u-ell <= 2*ROUNDING, "error enclosure")
    point = case["supported_point_fmol"]
    if error > LIMIT:
        require(case["decision"] == "point_excluded" and point is None and ell > LIMIT,
                "unsupported point")
    else:
        require(case["decision"] == "point_within_limit" and u <= LIMIT, "lost feasible point")
        require(max(abs(D(point)/FMOL-y) for y in (low, high)) <= u, "point outside bound")
    return max(low-a, b-high)


def fine(rows, first, second):
    require(len(rows) == 1001, "grid size")
    peak = dict.fromkeys(["A_mol", "B_mol", "cell_balance_mol", "total_balance_mol",
                          "reported_balance_mol"], D(0))
    for j, row in enumerate(rows):
        require(row["slow_ppm"] == 1000*j, "preparation")
        f = D(j)/1000
        targets = [(f, first*f), (1-f, second*(1-f)), (1, second+(first-second)*f)]
        for idx, (name, (initial, a)) in enumerate(zip(
            ("first_mol", "second_mol", "pooled_mol"), targets, strict=True
        )):
            left, right = map(D, row[name])
            require(min(left, right) >= 0, "negative amount")
            for key, err in [("A_mol", left-a), ("B_mol", right-(initial-a)),
                             ("total_balance_mol" if idx == 2 else "cell_balance_mol",
                              left+right-initial),
                             ("reported_balance_mol", D(row["residuals_mol"][idx]))]:
                peak[key] = max(peak[key], abs(err))
    require(max(peak.values()) <= D("1e-12"), "exchange check")
    return {name: str(value) for name, value in peak.items()}


def information(first, second):
    witness = (1, -1)
    total = [1, 1]
    require(sum(witness) == 0 and first*witness[0] + second*witness[1] > 0, "kernel")
    matrices = {"total": [total], "equal_target": [total, [first, first]],
                "unequal_target": [total, [first, second]], "additional": [total, [1, 0]]}
    ranks = {}
    for name, matrix in matrices.items():
        s = np.linalg.svd(np.array(matrix, dtype=float), compute_uv=False)
        ranks[name] = int(np.sum(s > 1e-12*s[0]))
    require(ranks == dict(total=1, equal_target=1, unequal_target=2, additional=2), "rank")
    return dict(relative_cutoff=1e-12, ranks=ranks, target_change_mol=str(first-second))


def audit(exe):
    snap, pins = read_source()
    first, a = reference(1)
    second, b = reference(3)
    spread = first-second
    bound = spread/2
    critical = LIMIT*PPM/spread
    last = int(critical)
    require(abs(bound-D(snap["comparison"]["value"])) < D("1e-12"), "archived bound")
    require(second+LIMIT < first-LIMIT and bound > LIMIT, "disjoint bands")
    midpoint = (first+second)/2
    # Finer sampling cannot disambiguate the endpoints. Midpoint-only testing hides this.
    for n in (1, 2, 10, 100, 1000):
        errors = [abs(second+spread*j/n-midpoint) for j in range(n+1)]
        require(abs(max(errors)-bound) < D("1e-80"), "minimax")
        if n % 2 == 0:
            require(errors[n//2] <= LIMIT < min(errors[0], errors[-1]), "midpoint misuse")

    data = invoke(exe, "replay")
    run = json.loads(data)
    for result in [run["before"], run["after"]]:
        require(result["gap_id"] == EXAMPLE and result["status"] == "triaged" and
                result["disclosure"] == "local_only" and result["transmission_authorized"] is False
                and result["live_count"] == 0 and result["excludes_common_point"] is True and
                D(str(result["limit_mol"])) == LIMIT and
                abs(D(result["bound_mol"])-bound) < D("1e-12"), "tutorial")
    require(run["matched_replay"] is True and run["before"] == run["after"], "original replay")
    peaks, excess, pooled = {}, [], {}
    for regime, rate, endpoints in [("unequal", second, [b[0], a[1]]), ("equal", first, a)]:
        row = run[regime]
        case = pooled[regime] = row["assessment"]
        require(case["remaining_a_fmol"] == endpoints, "integer series")
        excess.append(check_assessment(case, first, rate))
        peaks[regime] = fine(row["evaluation_grid"], first, rate)
    require(json.loads(invoke(exe, "pooled")) == pooled["unequal"], "pooled inputs")
    sweep = run["sweep"]
    # Rust checks every adjacent decision for monotonicity and returns run boundaries.
    # An independently calculated count and both boundary records then check the full sequence.
    require([sweep[k] for k in ("center_ppm", "within", "unresolved", "excluded")] ==
            [PPM//2, last+1, 0, PPM-last], "sweep")
    attempts = [(PPM//2, p) for p in (0, 30000, last, last+1, 40000, PPM)] + [
        (center, radius) for center in (0, 123, 123457, 999877, PPM)
        for radius in (0, 30000, 40000, 2*last, 2*last+1, PPM)]
    readings = []
    for center, error in attempts:
        case = json.loads(invoke(exe, "reading-ppm", str(center), str(error)))
        excess.append(check_assessment(case, first, second, (center, error)))
        readings.append(case)
    require(sweep["transitions"] == [readings[0], readings[3]], "transition records")
    bad = [[], ["pooled", "500000"], ["reading-ppm"], ["reading-ppm", "100"],
           ["reading-percent", "50", "3"], ["reading-mol", "0", "0"],
           ["reading-ppm", "0", "0", "mol"]]
    for token in ("-1", "1.5", "+7", "1000001", "01", "NaN", "1e6", ""):
        bad.extend([["reading-ppm", token, "0"], ["reading-ppm", "0", token]])
    for args in bad:
        invoke(exe, *args, expected=2)
    for action in ("route", "export"):
        invoke(sys.executable, "-B", ROOT / "tools/packet.py", action, EXAMPLE, expected=2)
    require(data == invoke(exe, "replay") and read_source() == (snap, pins), "final rerun")
    return dict(sources=pins, binary_sha256=digest(exe.read_bytes()),
                replay_stdout_sha256=digest(data), replay_bytes=len(data),
                slow_mol=str(first), fast_mol=str(second), midpoint_mol=str(midpoint),
                pooled_minimax_mol=str(bound), critical_error_ppm=str(critical),
                peaks=peaks, grid_per_regime=1001, operator=information(first, second),
                max_outward_excess_mol=str(max(excess)), pooled=pooled,
                sweep=sweep, checked_readings=len(readings), central_readings=readings[:6],
                cli_refusals=len(bad), refused_example_actions=["route", "export"],
                original_and_final_equal=True, python=sys.version.split()[0], numpy=np.__version__)


if __name__ == "__main__":
    with localcontext() as ctx:
        ctx.prec = 90
        print(json.dumps(audit(Path(sys.argv[1]).resolve()), sort_keys=True, allow_nan=False))
