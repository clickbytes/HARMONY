"""Independent deterministic initial-state sets and analytical trajectory checks."""
import csv
from decimal import Decimal as D, localcontext
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
FMOL = 10**15
PPM = 10**6
TOL = D("1e-12")


def require(ok, label):
    if not ok:
        raise ValueError(label)


def digest(data):
    return sha256(data).hexdigest()


def sources():
    protocol = Path(__file__).with_name("protocol.md").read_text(encoding="utf-8")
    pins = dict(line.split("  ", 1)[::-1] for line in protocol.splitlines()
                if len(line) > 66 and line[64:66] == "  ")
    paths = [
        "knowledge/scale/reduction-pair/" + name for name in
        (".gitignore", "Cargo.toml", "Cargo.lock", "README.md", "interval.json",
         "src/lib.rs", "src/main.rs", "tests/reduction.rs")
    ] + ["crates/harmony-knowledge/src/lib.rs", "examples/thermal/context.json",
         "docs/spec/thermal.json", "src/exchange.rs", "research/runs/thermal/trace.csv",
         "research/evidence/G04.04/audit.json"]
    for path in paths:
        require(digest((ROOT/path).read_bytes().replace(b"\r\n", b"\n")) == pins[path], path)
    return {path: pins[path] for path in paths}


def allocations(data):
    counts = {}
    choices = list(product(range(11), repeat=2))
    rows = data["chemical_umol"]
    require(len(rows) == len(choices), "chemical coverage")
    for (a, b), (ka, kb, values) in zip(choices, rows, strict=True):
        require((ka, kb) == (a, b), "total stocks")
        require(values == [[x, a-x, y, b-y] for x, y in product(range(a+1), range(b+1))],
                "chemical coverage or ordering")
    counts["chemical"] = sum(len(row[-1]) for row in rows)
    rows = data["thermal_mj"]
    require(rows == [[n, [[j, n-j] for j in range(n+1)]] for n in range(21)], "energy sets")
    counts["thermal"] = sum(len(row[-1]) for row in rows)
    rows = data["conditional_mj"]
    cases = [(n, lo, hi) for n in range(21) for lo in range(n+1) for hi in range(lo, n+1)]
    for key, (n, lo, hi, values) in zip(cases, rows, strict=True):
        require((n, lo, hi) == key and values == [[j, n-j] for j in range(lo, hi+1)],
                "bounded energy sets")
    counts["conditional_sets"] = len(cases)
    counts["conditional_members"] = sum(len(row[-1]) for row in rows)
    return counts


def decision(row, left, right, span):
    require(row["size"] == span[1]-span[0]+1 and row["support_umol"] == span, "ensemble")
    require(row["total_umol"] == PPM and row["tolerance_fmol"] == 3, "contract")
    y = [right+(left-right)*p/PPM for p in span]
    a, b = [D(i)/FMOL for i in row["range_fmol"]]
    require(0 <= y[0]-a <= D("3e-15") and 0 <= b-y[1] <= D("3e-15"), "outward range")
    radius = (y[1]-y[0])*FMOL/2
    point = row["point"]
    if radius > 10**13:
        lo, hi = point["excluded_fmol"]
        require(10**13 < lo <= radius <= hi and hi-lo <= 6 and len(point) == 1, "exclusion")
    else:
        bound = point["bound_fmol"]
        require(point["limit_fmol"] == 10**13 and 0 <= bound <= 10**13, "point error contract")
        require(max(abs(v*FMOL-point["a_fmol"]) for v in y) <= bound, "worst error")
    return max(y[0]-a, b-y[1])


def chemistry(data, regime):
    fast = 1 if regime == "equal" else 3
    # The row [1,1] and [1,1] times the generator are proportional iff det = 0.
    determinant = -fast+1
    require((determinant == 0) == (regime == "equal"), "linear closure")
    first, second = D(-1).exp(), D(-fast).exp()
    row = data[regime]
    pinned = json.loads((ROOT/"research/evidence/G04.04/audit.json").read_bytes())["pooled"][regime]
    require(row["pooled"]["range_fmol"] == pinned["remaining_a_fmol"], "prior interval")
    require(row["pooled"]["point"].get("a_fmol") == pinned["supported_point_fmol"], "prior decision")
    excess = max(decision(row["initial"], D(1), D(1), [0, PPM]),
                 decision(row["pooled"], first, second, [0, PPM]))
    cases = list(product((0, 500000, PPM), (0, 30000, 31437, 31438, 40000, 62874, 62875)))
    for (center, radius), (g, r, result) in zip(cases, row["conditional"], strict=True):
        require((g, r) == (center, radius), "conditional input")
        span = [max(0, g-r), min(PPM, g+r)]
        excess = max(excess, decision(result, first, second, span))
    rate = 1 if fast == 1 else 2
    coarse = list(map(D, data["pooled_equal_mol" if fast == 1 else "pooled_average_rate_mol"]))
    require(max(abs(coarse[0]-D(-rate).exp()), abs(coarse[1]-(1-D(-rate).exp()))) <= TOL,
            "coarse evolution")
    stock = balance = mismatch = D(0)
    for j, (ppm, values, residuals) in zip(range(1001), row["fine"], strict=True):
        require(ppm == j*1000, "preparation")
        a, b = map(D, values)
        exact = (j*first+(1000-j)*second)/1000
        stock = max(stock, abs(a-exact), abs(b-(1-exact)))
        balance = max(balance, abs(a+b-1), *(abs(D(x)) for x in residuals))
        mismatch = max(mismatch, abs(a-coarse[0]))
    require(max(stock, balance) <= TOL, "chemical numerical check")
    require(mismatch <= TOL if fast == 1 else mismatch > D("0.01"), "closure control")
    return dict(preparations=1001, conditional_sets=len(cases), row_determinant_per_s=determinant,
                peak_stock_mol=str(stock), peak_balance_mol=str(balance),
                endpoint_excess_mol=str(excess), pooled_rate_per_s=rate,
                largest_coarse_discrepancy_mol=str(mismatch),
                point_supported="a_fmol" in row["pooled"]["point"])


def thermal(rows):
    context = json.loads((ROOT/"examples/thermal/context.json").read_bytes(), parse_float=D)
    require(context["heat_capacity_J_per_K"] == [2, 6] and context["reference_K"] == 300 and
            context["initial_K"] == [310, 300] and context["conductance_W_per_K"] == D("0.30"),
            "thermal assumptions")
    with (ROOT/"research/runs/thermal/trace.csv").open(newline="", encoding="utf-8") as file:
        archive = [(D(r["seconds"]), D(r["a_J"]), D(r["b_J"])) for r in csv.DictReader(file)]
    require(len(archive) == 31, "archived grid")
    mean = D(300)+D(20)/8
    stock = energy = temperature = weighted = archived = wrong = D(0)
    held = []
    for (j, t), row in zip(product(range(21), range(31)), rows, strict=True):
        mj, seconds, u, v, t1, t2, shared, limit = map(D, row)
        require(mj == 1000*j and seconds == t and limit == D(float(TOL)), "thermal input")
        # Conservation and d(T1-T2)/dt = -0.2 (T1-T2) give an independent reference.
        difference = (D(j)/2-D(20-j)/6)*(-D(t)/5).exp()
        exact1 = mean + 3*difference/4
        exact2 = mean - difference/4
        exact_u, exact_v = (exact1-300)*2, (exact2-300)*6
        stock = max(stock, abs(u-exact_u), abs(v-exact_v))
        energy = max(energy, abs(u+v-20))
        temperature = max(temperature, abs(t1-exact1), abs(t2-exact2))
        weighted = max(weighted, abs(shared-mean), abs(shared-(2*t1+6*t2)/8))
        if j == 20:
            stamp, a, b = archive[t]
            require(stamp == t, "archived time")
            archived = max(archived, abs(u-a), abs(v-b), abs(a-exact_u), abs(b-exact_v))
            if t == 0:
                wrong = abs((t1+t2)/2-shared)
                require(wrong == D("2.5"), "missing negative control")
        if t in (0, 1, 5, 10, 30) and j in (0, 5, 20):
            held.append(dict(first_initial_j=j, elapsed_s=t, cell_k=[float(t1), float(t2)],
                             capacity_weighted_k=float(shared)))
    require(max(stock, energy, temperature, weighted, archived) <= TOL, "thermal criteria")
    return dict(preparations=21, samples=len(rows), archived_samples=len(archive),
                peak_stock_j=str(stock), peak_balance_j=str(energy), peak_temperature_k=str(temperature),
                peak_weighted_k=str(weighted), archive_discrepancy_j=str(archived),
                unweighted_initial_error_k=str(wrong), samples_for_inspection=held)


def evaluate(exe):
    pins = sources()

    def run():
        return subprocess.run([exe], cwd=ROOT, timeout=30, check=True, capture_output=True).stdout

    raw = run()
    require(raw == run(), "nonrepeatable output")
    data = json.loads(raw)  # D(float) below checks the exact recovered binary64 values.
    return dict(inputs_sha256_lf=pins, binary_sha256=digest(exe.read_bytes()),
                replay_bytes=len(raw), replay_stdout_sha256=digest(raw),
                allocations=allocations(data["allocations"]), equal=chemistry(data, "equal"),
                unequal=chemistry(data, "unequal"), thermal=thermal(data["thermal"]))


if __name__ == "__main__":
    with localcontext() as ctx:
        ctx.prec = 90
        print(json.dumps(evaluate(Path(sys.argv[1]).resolve()), sort_keys=True, allow_nan=False))
