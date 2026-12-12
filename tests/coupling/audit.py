"""Clock, balance, convergence and output checks for G05.02."""
from hashlib import sha256
from itertools import product
import json
from math import isfinite, log2
from pathlib import Path
import subprocess
import sys
from time import perf_counter_ns

from oracle import EVENT, NAMES, ROOT, SECOND, all_references, local, require

METHODS = ("explicit", "implicit")
LIMIT = {"explicit": 1e-3, "implicit": 1e-6}
LOCAL = ((1, 1), (2, 4), (4, 2), (8, 8))
HZ = tuple(2**i for i in range(8))
HERE = Path(__file__).resolve().parent


def digest(data):
    return sha256(data).hexdigest()


def source_checks():
    text = (HERE/"protocol.md").read_text(encoding="utf-8")
    pins = dict(line.split("  ", 1)[::-1] for line in text.splitlines()
                if len(line) > 66 and line[64:66] == "  ")
    paths = ["knowledge/models/networks/pair.json", "knowledge/models/networks/ramp.json",
             "knowledge/models/queue/switch.json", "tests/network/reference.py",
             "crates/harmony-core/src/lib.rs", "research/benchmarks/switch.json"]
    for path in paths:
        require(digest((ROOT/path).read_bytes().replace(b"\r\n", b"\n")) == pins[path], path)
    return {path: pins[path] for path in paths}


def key(report):
    p = report["start"]["plan"]
    return p["case"], p["scheme"], p["windows_per_second"], tuple(p["local"])


def output(row):
    return [*row["stocks_mol"], row["ab_mol"], row["bc_mol"], row["feed_mol"]]


def inspect(report, tables):
    case, scheme, hz, (left, right) = key(report)
    start, committed = report["start"], report["committed"]
    require(start["plan"] == committed["plan"] and start["windows"] == 0, "plan or start")
    require(not any(start["work"].values()), "work at zero")
    samples = report["samples"]
    require(samples[0] == start["frame"] and committed["frame"] == samples[-1], "checkpoint")
    if case == "stiff" and hz == 1:
        failure = report["failure"]
        require(failure["error"] == "invalid_stock" and failure["end_tick"] == SECOND and
                failure["work"]["left_steps"] > 0 and start == committed and
                len(samples) == 1 and output(samples[0]) == [1, 0, 0, 0, 0, 0], "stress rollback")
        return {"error": failure["error"], "rejected_work": failure["work"]}
    require(report["failure"] is None, (case, scheme, hz, report["failure"]))
    expected = tables[case]
    require([row["tick"] for row in samples] == list(expected), "observation grid")
    peaks = committed["peaks"]
    require(0 <= peaks["balance_mol"] <= 2e-12, "internal balance")
    switched = case == "switch"
    windows = (15 if switched else 30)*hz + int(switched and hz == 1)
    require(committed["windows"] == windows, "window boundaries")
    work = committed["work"]
    trials = work["trials"]
    require(work["left_steps"] == trials*left and work["right_steps"] == trials*right and
            work["bc_evaluations"] == 2*trials*right and work["reconciliations"] == trials,
            "step and reconciliation counts")
    if scheme == "implicit":
        require(0 <= peaks["committed_residual_mol"] <= 2e-15 and
                windows < trials <= 24*windows and work["ab_evaluations"] == windows+trials
                and 1 < peaks["trial_count"] <= 24, "implicit work or residual")
    else:
        require(peaks["committed_residual_mol"] is None and trials == windows and
                work["ab_evaluations"] == windows and peaks["trial_count"] == 1, "explicit work")
    before = report["before_switch"]
    if switched:
        at = samples[list(expected).index(EVENT)]
        require(before == {**at, "switched": False} and at["switched"] and
                at["ab_mol"] > samples[-1]["ab_mol"], "event or signed reversal")
    else:
        require(before is None, "unexpected event")
    errors = [0.]*6
    balance = 0.
    for sample in samples:
        tick = sample["tick"]
        require(sample["switched"] == (switched and tick >= EVENT), "rate segment")
        values = output(sample)
        a, b, c, ab, bc, feed = values
        require(all(map(isfinite, values)) and min(a, b, c, feed) >= 0, "stocks")
        balance = max(balance, abs(a+b+c-1-feed), abs(a-1+ab-feed), abs(b-ab+bc), abs(c-bc))
        for i, (actual, ref) in enumerate(zip(values, expected[tick], strict=True)):
            errors[i] = max(errors[i], abs(actual-ref))
    require(balance <= 2e-12 and errors[-1] <= 2e-12, "postings or inlet")
    return dict(max_mol=max(errors), by_column_mol=dict(zip(NAMES, errors, strict=True)),
                windows=windows, rejected_trials=trials-windows, work=work, peaks=peaks,
                samples=len(samples), final_mol=output(samples[-1]))


def invoke(exe, args, code):
    start = perf_counter_ns()
    run = subprocess.run([exe, *args], cwd=ROOT, timeout=30, capture_output=True)
    elapsed = perf_counter_ns()-start
    require(run.returncode == code, (args, run.returncode, run.stderr))
    if code == 2:
        require(run.stderr and not run.stdout, "expected refusal with no data")
    else:
        require(run.stdout and not run.stderr, "missing record")
    return run.stdout, elapsed


def audit(exe):
    pins = source_checks()
    tables, oracle = all_references()
    raw, elapsed = invoke(exe, ["suite"], 0)
    repeated, repeat_elapsed = invoke(exe, ["suite"], 0)
    require(raw == repeated, "suite replay")
    data = json.loads(raw)
    trial = local(data["right_domain"])
    original = list(product(("pair", "ramp", "switch"), METHODS, HZ, LOCAL))
    stress = list(product(("stiff",), METHODS, (1, 128), ((2, 4),)))
    rows = {key(report): report for report in data["reports"]}
    require(len(rows) == len(data["reports"]) and set(rows) == set(original+stress), "trial coverage")
    results = {k: inspect(report, tables) for k, report in rows.items()}
    trends = []
    for case, scheme, counts in product(("pair", "ramp", "switch"), METHODS, LOCAL):
        group = [results[(case, scheme, hz, counts)] for hz in HZ]
        errors = [item["max_mol"] for item in group]
        factor = 0.7 if scheme == "explicit" else 0.4
        require(errors[-1] <= LIMIT[scheme] and errors[-1] < factor*errors[-2],
                (case, scheme, counts, errors))
        trends.append(dict(case=case, scheme=scheme, local=counts, peak_errors_mol=errors,
                           order_last=log2(errors[-2]/errors[-1]),
                           at_limit=[e <= LIMIT[scheme] for e in errors],
                           trials=[item["work"]["trials"] for item in group]))
    for k in [("switch", "implicit", 1, (2, 4)), ("ramp", "explicit", 128, (4, 2)), *stress]:
        case, scheme, hz, counts = k
        out, _ = invoke(exe, [case, scheme, str(hz), *map(str, counts)],
                        3 if rows[k]["failure"] else 0)
        require(json.loads(out) == rows[k], ("single plan", k))
    invalid = [[], ["suite", "go"], ["ramp", "implicit", "0", "1", "1"],
               ["ramp", "implicit", "128", "0", "1"], ["event", "implicit", "1", "1", "1"],
               ["pair", "default", "1", "1", "1"], ["switch", "explicit", "2", "1", "2"],
               ["pair", "implicit", "001", "1", "1"], ["ramp", "explicit", "1", "1"]]
    for args in invalid:
        invoke(exe, args, 2)
    counted = [results[k] for k in original]
    totals = {name: sum(item["work"][name] for item in counted) for name in counted[0]["work"]}
    summary = dict(assigned=len(original), observations=sum(r["samples"] for r in counted),
                   windows=sum(r["windows"] for r in counted), work=totals,
                   maximum_balance_mol=max(r["peaks"]["balance_mol"] for r in counted),
                   maximum_implicit_residual_mol=max(r["peaks"]["committed_residual_mol"] or 0
                                                      for r in counted),
                   maximum_trial_count=max(r["peaks"]["trial_count"] for r in counted))
    return dict(binary_sha256=digest(exe.read_bytes()), pins=pins,
                suite_stdout_sha256=digest(raw), output_bytes=len(raw),
                suite_wall_ns=[elapsed, repeat_elapsed], malformed_cli=len(invalid),
                right_domain=trial, references=oracle, primary=summary,
                exchange_frequencies_hz=HZ, trends=trends,
                details=[dict(plan=rows[k]["start"]["plan"], **results[k]) for k in original+stress])


if __name__ == "__main__":
    print(json.dumps(audit(Path(sys.argv[1]).resolve()), sort_keys=True, allow_nan=False))
