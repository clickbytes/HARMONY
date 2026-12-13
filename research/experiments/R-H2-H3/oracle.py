"""Exhaustive H2 audit using independent high precision endpoint arithmetic."""
from collections import Counter
import itertools
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import study as s  # noqa: E402

PRICE_LOCK = "7d7c2c69aaaf58add71ddcf14f85fbfc82eec16396c2387c558a2cb86406bba1"
D, require, encode = s.D, s.require, s.encode
M = s.METHODS


def locked():
    raw = (HERE / "calibration-lock.json").read_bytes()
    require(s.digest(raw.replace(b"\r\n", b"\n")) == PRICE_LOCK, "calibration lock")
    for f, pin in s.strict(raw)["sha256_lf"].items():
        require(s.digest((s.ROOT / f).read_bytes().replace(b"\r\n", b"\n")) == pin, "file " + f)
    meta = s.strict((s.EVIDENCE / "calibration.json").read_bytes())
    require(s.refinement() == meta["refinement"], "refinement mismatch")
    s.check_calibration(meta["calibration"])
    return meta


def information():
    yield None
    for p in [i*15625 for i in range(65)] + [1, 999999]:
        yield [p, 0]
    for r in (1, 30000, 31437, 31438, 40000, 500000):
        yield [500000, r]
    for p in (0, 1000000):
        for r in (1, 60000):
            yield [p, r]


def interval(unequal, reading):
    p, r = reading or [500000, 500000]
    left, right = max(0, p-r), min(10**6, p+r)
    endpoints = [s.reference(unequal, False, j) for j in (left, right)]
    # Independently direct rounding of exact exp values using 110 digits.
    a = s.RETENTION[1] * s.FMOL
    b = s.RETENTION[3 if unequal else 1] * s.FMOL

    def floor(x):
        return int((D(int(a))*x + D(int(b))*(10**6-x)) / 10**6)

    def ceil(x):
        v = (int(a)+1)*x + (int(b)+1)*(10**6-x)
        return -(-v//10**6)
    outer = floor(left), ceil(right)
    lower = max(0, floor(right)-ceil(left))//2
    upper = (outer[1]-outer[0]+1)//2
    best = (endpoints[1]-endpoints[0])*s.FMOL/2
    require(lower <= best <= upper, "minimax bound")
    for pair in ((left, endpoints[0]), (right, endpoints[1])):
        x, y = pair
        require(floor(x) <= y*s.FMOL <= ceil(x) and ceil(x)-floor(x) <= 3,
                "endpoint certificate")
    return endpoints, [lower, upper], (outer[0]+outer[1])//2


def availability(unequal, total, exact, bounds, tol):
    allowed = "Eligible"
    enclosure = allowed
    if not total and bounds[1] > tol:
        enclosure = "PointExcluded" if bounds[0] > tol else "Unresolved"
    return [allowed if total else "WrongObservable", "UnequalRates" if unequal else allowed,
            enclosure, allowed if exact else "NeedsExactSplit"]


def optimal(gates, prices, budget):
    # Sort all feasible (price, method index) pairs independently of the Rust scan.
    eligible = [(q, i) for i, q in enumerate(prices) if gates[i] == "Eligible"]
    ranked = sorted(pair for pair in eligible if pair[0] <= budget)
    if ranked:
        cost, i = ranked[0]
        tied = sum(1 << j for c, j in ranked if c == cost)
        return "Selected", M[i], cost, tied
    return "OverBudget" if eligible else "NoSupportedPoint", None, None, 0


def audit_row(row, expected, tables, totals, peak):
    reading, rate, target, tolerance = expected
    unequal, total = rate == s.RATES[1], target == "Total"
    exact = reading is not None and reading[1] == 0
    ends, bounds, midpoint = interval(unequal, reading)
    tol = s.TOL[tolerance]
    gates = availability(unequal, total, exact, bounds, tol)
    query = dict(rates=rate, target=target, tolerance=tolerance, reading_ppm=reading)
    require(set(row) == {"query", "eligibility", "answers", "selections"} and
            encode(row["query"]) == encode(query), "query identity")
    require(encode(row["eligibility"]) ==
            encode(dict(gates=gates, error_fmol=None if total else bounds)), "gates")
    for i, (gate, answer) in enumerate(zip(gates, row["answers"], strict=True)):
        totals["kernel_"+gate] += 1
        if gate != "Eligible":
            require(answer is None, "answer despite failed gate")
            continue
        require(set(answer) == {"amount_mol", "max_balance_mol"} and
                all(type(x) is float for x in answer.values()), "answer format")
        y = D.from_float(answer["amount_mol"])
        require(0 <= y <= 1+D("1e-12"), "amount")
        balance = D.from_float(answer["max_balance_mol"])
        require(0 <= balance <= D("1e-12"), "balance")
        error = max(abs(y-x) for x in ([D(1)] if total else ends))
        if i == 2 and not total:
            require(answer["amount_mol"] == float(D(midpoint)/s.FMOL), "changed midpoint")
        point = total or exact or not unequal
        require(error <= min(D(tol)/s.FMOL, D("1e-12") if point else D(1)), "point error")
        key = "exact_mol" if point else "bounded_mol"
        peak[key] = max(peak[key], error)
        peak["balance_mol"] = max(peak["balance_mol"], balance)
    scenarios = ((p, b) for p in tables for b in (0, *p))
    for (p, b), want in zip(scenarios, row["selections"], strict=True):
        outcome, method, cost, mask = optimal(gates, p, b)
        proof = not total and bounds[0] > tol
        require(encode(want) == encode(dict(outcome=outcome, method=method, quote=cost,
                                           tied_mask=mask, information_excludes_point=proof)),
                "choice, tie or proof")
        totals[outcome] += 1
        totals["exclusion_proofs"] += int(proof)
        totals["tied_choices"] += int(mask.bit_count() > 1)
        if method:
            totals[method] += 1
        totals["overpriced_candidates"] += sum(
            g == "Eligible" and c > b for g, c in zip(gates, p, strict=True))
        totals["ineligible_candidates"] += len(gates) - gates.count("Eligible")


def audit(data, prices):
    tables = [prices, [1]*4, [4, 3, 2, 1], [4, 1, 2, 3]]
    require(set(data) == {"prices", "rows"} and encode(data["prices"]) == encode(tables),
            "price tables")
    peak = dict(exact_mol=D(0), bounded_mol=D(0), balance_mol=D(0))
    totals = Counter()
    examples = []
    cases = itertools.product(information(), s.RATES, s.TARGETS, s.TOL)
    for row, expected in zip(data["rows"], cases, strict=True):
        audit_row(row, expected, tables, totals, peak)
        if expected[0] in (None, [500000, 0], [500000, 30000], [500000, 31437],
                           [500000, 31438], [0, 0], [1000000, 0]):
            examples.append({k: row[k] for k in ("query", "eligibility", "answers")})
    return dict(counts=dict(totals), h2_cases=len(data["rows"]),
                maxima={k: str(v) for k, v in peak.items()}, examples=examples)


if __name__ == "__main__":
    path = s.executable()
    calibration = locked()
    prices = calibration["calibration"]["prices"]
    data, cost = s.invoke(path, "matrix", prices)
    report = audit(data, prices)
    report.update(cost=cost, prices=prices, binary_sha256=s.digest(path.read_bytes()),
                  lock_sha256_lf=PRICE_LOCK)
    sys.stdout.buffer.write(encode(report)+b"\n")
