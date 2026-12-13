"""Prospective G15.07 comparison. No fitting or case selection."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from mpmath import mp

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
PINS = {
    "protocol.md": "b57bab6d6e08e888143a118d92ec63f5077f0f754b8e78031ef44c0fcb7319e3",
    "cases.json": "37781c2f0dcb66e1c2c710b6c9d3fca4bf988a294c8e6f45aedea816a0e5530a",
}


def digest(raw):
    return sha256(raw).hexdigest()


def checked(name, raw):
    data = raw.replace(b"\r\n", b"\n")
    if digest(data) != PINS[name]:
        raise ValueError(f"unreviewed {name}")
    return data


def pinned():
    data = {n: checked(n, (HERE / n).read_bytes()) for n in PINS}
    try:
        checked("cases.json", data["cases.json"].replace(b"0.15", b"0.10"))
    except ValueError:
        pass
    else:
        raise AssertionError("altered assignment accepted")
    return json.loads(data["cases.json"])


def pooled(total, q, t):
    # The forecast receives no preparation, state readouts, run ID or feedback.
    return total * (-mp.expm1(-2*q*t/3))


def exact(a, b, q, initial, t):
    total = sum(initial)
    if not q:
        eq = total*b/(a+b)
        left = eq + (initial[0]-eq)*mp.exp(-(a+b)*t)
        return left, total-left, mp.mpf(0)
    s = a+b+q
    gap = mp.sqrt(s*s-4*a*q)
    r, v = (-s+gap)/2, (-s-gap)/2
    weight = (-q*initial[1] - v*total)/gap
    first = weight*mp.exp(r*t)
    second = (total-weight)*mp.exp(v*t)
    remaining = first+second
    right = -(r*first + v*second)/q
    return remaining-right, right, total-remaining


@mp.workdps(60)
def independent(a, b, q, initial):
    # Matrix exponential of one second for all three stocks, then successive powers.
    transition = mp.expm(mp.matrix([[-a,b,0], [a,-b-q,0], [0,q,0]]))
    column = mp.matrix(initial)
    trace = []
    for _ in range(31):
        trace.append(tuple(column))
        column = transition * column
    return trace


def scenario(plan, case):
    doc = json.loads((ROOT / "knowledge/models/networks/pair.json").read_bytes())
    doc.update(id=case["id"], initial=case["initial_mol"],
               rates_per_s={"a_to_b": plan["forward_per_s"], "b_to_a": plan["reverse_per_s"],
                            "b_to_c": case["outlet_per_s"], "c_to_b": plan["return_per_s"]},
               inflow_a={"start_mol_per_s": plan["feed_mol_s"], "slope_mol_per_s2": 0},
               sampling={"period_s": plan["period_s"], "intervals": plan["horizon_s"]})
    return (json.dumps(doc, sort_keys=True, separators=(",", ":"))+"\n").encode()


def assess(samples, oracle, initial):
    errors, balances = [], []
    for t, (sample, reference) in enumerate(zip(samples, oracle, strict=True)):
        assert sample["seconds"] == t
        stocks = list(map(mp.mpf, sample["stock_mol"]))
        assert all(mp.isfinite(v) and v >= 0 for v in stocks)
        left, right, collector = stocks
        ab, bc = map(mp.mpf, sample["transfer_mol"])
        assert sample["inflow_mol"] == 0
        balances.extend(abs(x) for x in (
            sum(stocks)-sum(initial), left+ab-initial[0], right-ab+bc-initial[1],
            collector-bc, mp.mpf(sample["total_mol"])-sum(initial), mp.mpf(sample["residual_mol"])))
        errors.extend((abs(v-r), t, stock) for v, r, stock in zip(stocks, reference, "ABC", strict=True))
    error, t, stock = max(errors)
    worst = max(balances)
    return dict(max_stock_error_mol=float(error), at_s=t, stock=stock,
                max_balance_error_mol=float(worst), collector_at_30_s_mol=samples[-1]["stock_mol"][2],
                within_limit=max(worst,error) <= mp.mpf("2e-31"))


def compare(binary, plan, work):
    controls = json.loads((ROOT / "research/experiments/R-COMPARTMENT/comparison.json").read_bytes())
    a, b, total = [mp.mpf(str(plan[k])) for k in ("forward_per_s", "reverse_per_s", "total_mol")]
    # Freeze all baseline predictions without access to the labels or either oracle.
    predictions = {q: pooled(total, mp.mpf(str(q)), 30)
                   for q in {c["outlet_per_s"] for c in plan["assignments"]} if q <= .25}
    rows, pairs = [], {}
    for case in plan["assignments"]:
        raw = scenario(plan, case)
        path = work / (case["id"]+".json")
        with path.open("xb") as f:
            f.write(raw)
        score = dict(id=case["id"], group=case["group"], input_sha256=digest(raw), attempts=[])
        rows.append(score)
        valid = case["group"] != "invalid"
        q = mp.mpf(str(case["outlet_per_s"]))
        if valid:
            initial = [mp.mpf(str(v)) for v in case["initial_mol"]]
            assert sum(initial) == total
            truth = [exact(a,b,q,initial,t) for t in range(31)]
            other = independent(a,b,q,initial)
            delta = max(abs(x-y) for one, two in zip(truth, other, strict=True)
                        for x,y in zip(one, two, strict=True))
            assert delta < mp.mpf("1e-50")
            baseline = predictions[case["outlet_per_s"]]
            target = truth[-1][2]
            error = abs(target-baseline)
            pairs.setdefault(q, []).append(target)
            score.update(pooled_mol=float(baseline), reference_mol=float(target),
                         pooled_error_mol=float(error), pooled_pass=error <= mp.mpf("1e-20"),
                         max_reference_delta_mol=float(delta))
            if not q:
                j = 0 if initial[0] else 1
                score["reference_vs_closed_mol"] = max(
                    float(abs(truth[r["seconds"]][0] - r["left_mol"][j]))
                    for r in controls["closed_barrier"]["history"] if r["seconds"] <= 30)
                assert score["reference_vs_closed_mol"] <= 2e-31 and target == 0
        for steps in plan["steps_per_s"]:
            p = subprocess.run([binary, "run", path, "--steps-per-second", str(steps), "--json"],
                               cwd=work, capture_output=True, timeout=10)
            assert path.read_bytes() == raw
            data = json.loads(p.stdout)
            attempt = dict(steps_per_s=steps, exit=p.returncode, stdout_sha256=digest(p.stdout),
                           stderr_sha256=digest(p.stderr))
            score["attempts"].append(attempt)
            # A refusal before simulation is neither a zero error nor a pass.
            # Preserve the actual first failing constraint even on the invalid controls.
            if p.returncode == 2:
                assert p.stderr and data["status"] == "invalid_input" and "trajectory" not in data
                assert data["error_code"] == "invalid_network"
                assert "unsupported numerical magnitude" in data["message"]
                attempt.update(refusal=data["error_code"], reason=data["message"],
                               within_limit=None, trajectory_available=False)
                continue
            assert valid, "out-of-domain request reached execution"
            assert p.returncode == 0 and not p.stderr and data["input_sha256"] == digest(raw)
            trace = data["trajectory"]
            assert trace["id"] == case["id"] and trace["steps_per_second"] == steps
            assert trace["evaluations"] == 120*steps and data["unit"] == "mol"
            samples = trace["samples"]
            attempt.update(assess(samples, truth, initial))
            if q == 0 and steps == 32:
                j = 0 if initial[0] else 1
                for old in controls["closed_barrier"]["history"]:
                    if old["seconds"] <= 30:
                        stocks = samples[old["seconds"]]["stock_mol"]
                        assert abs(stocks[0]-old["left_mol"][j]) <= 2e-31 and stocks[2] == 0
                assert attempt["within_limit"]
        if valid:
            score["numerical_pass"] = score["attempts"][-1]["within_limit"]
        else:
            score["rate_control"] = "confounded_by_input_magnitude"
    contrasts = []
    for q, (left,right) in pairs.items():
        gap = right-left
        assert (gap == 0 and not q) or (q > 0 and gap > 0 and left-right == -gap)
        contrasts.append(dict(outlet_per_s=float(q), right_minus_left_mol=float(gap),
                              minimum_worst_error_mol=float(abs(gap)/2),
                              single_prediction_impossible=abs(gap) > mp.mpf("2e-20")))
    held = [c for c in rows if c["group"] == "held_out"]
    assert len(held) == 4 and len(rows) == 8
    return dict(provenance="synthetic", calibration="none", pins=PINS, altered_assignment_refused=True,
                pooled_transfer="pass" if all(c["pooled_pass"] for c in held) else "bounded_failure",
                numerical_failures=[c["id"] for c in held if c["numerical_pass"] is False],
                numerical_unavailable=[c["id"] for c in rows if c.get("numerical_pass", False) is None],
                numerical_transfer="inconclusive" if any(c["numerical_pass"] is None for c in held)
                else "pass" if all(c["numerical_pass"] for c in held) else "bounded_failure",
                comparisons=contrasts, scores=rows)


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 2:
        raise SystemExit("Supply a trusted harmony binary and unoptimized Python.")
    mp.dps = 80
    with tempfile.TemporaryDirectory() as work:
        print(json.dumps(compare(Path(sys.argv[1]).resolve(strict=True), pinned(), Path(work)), indent=2))
