"""Reproduce the two matched-observable cases with all pipeline stages timed."""

from decimal import Decimal as D, getcontext
from hashlib import sha256
import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
from time import perf_counter_ns as tick

ROOT = Path(__file__).resolve().parents[2]
FIX = ROOT / "research/benchmarks"
MODELS = ROOT / "knowledge/models"
ROW = struct.Struct("<Idd")
getcontext().prec = 80
LIMIT = D("2e-12")
TOL = {"pair": D("5e-10"), "switch": LIMIT}
PINS = {
    "pair.json": "51fb2ce1501c9306bdb35aee7a8c65275da8a6cda296d55b8f0bff1e89262055",
    "switch.json": "5894eb6ed4cc5907a4acd1603856e8fd7288533c6a76b7c7eab6a1e33fddc033",
    "networks/pair.json": "9a8132236f50a55137f8048c3e1ead71329cc4c2f775b07355f28da04d3e4e11",
    "queue/switch.json": "10d31e663ec13dda5863ec0a4d677fed09269070543c50ec70f4468772fbefba",
}


def fixture(name):
    raw = ((MODELS if "/" in name else FIX) / name).read_bytes()
    assert sha256(raw.replace(b"\r\n", b"\n")).hexdigest() == PINS[name]
    return raw


def invoke(*args, expected=0):
    start = tick()
    proc = subprocess.run(args, capture_output=True, timeout=20)
    cost = tick() - start
    assert proc.returncode == expected and not proc.stderr, (
        args,
        proc.returncode,
        proc.stdout,
        proc.stderr,
    )
    return json.loads(proc.stdout), cost


def exact(case, at_ms):
    first = D(min(at_ms, 7500) if case == "switch" else at_ms)
    a = D(".25") + D(".75") * (-first / 5000).exp()
    if case == "switch" and at_ms > 7500:
        a = D(".75") + (a - D(".75")) * (-D(at_ms - 7500) / 5000).exp()
    return a, 1 - a


def error(case, at_ms, stocks):
    actual = [D.from_float(x) for x in stocks]
    expected = exact(case, at_ms)
    stock = max(abs(a - b) for a, b in zip(actual, expected, strict=True))
    return stock, abs(sum(actual) - 1)


def reference(case, network, events, work):
    start = tick()
    path = work / "baseline.json"
    if case == "pair":
        raw = fixture("networks/pair.json")
        path.write_bytes(raw)
        out, elapsed = invoke(network, path, "32")
        assert out["input_sha256"] == sha256(raw).hexdigest()
        result = out["trajectory"]
        rows = result["samples"]
        assert len(rows) == 31 and all(
            row["seconds"] == i and row["stock_mol"][2] == 0 and row["inflow_mol"] == 0
            for i, row in enumerate(rows)
        )
        stocks = [row["stock_mol"][:2] for row in rows]
        counts = {"rk4_stages": result["evaluations"]}
    else:
        doc = json.loads(fixture("queue/switch.json"))
        doc["sample_every_ms"] = 1000
        raw = json.dumps(doc, sort_keys=True).encode()
        path.write_bytes(raw)
        out, elapsed = invoke(events, "run", path)
        assert out["source_sha256"] == sha256(raw).hexdigest()
        result = out["run"]
        assert (
            result["events"][0]["seconds"] == 7.5 and result["termination"] == "horizon"
        )
        rows = result["samples"]
        assert len(rows) == 16 and all(
            row["at_ms"] == i * 1000 for i, row in enumerate(rows)
        )
        stocks = [row["stock_mol"] for row in rows]
        counts = {"interval_solves": result["interval_solves"]}
    errors = [error(case, 1000 * i, s) for i, s in enumerate(stocks)]
    peak = max(e[0] for e in errors)
    balance = max(e[1] for e in errors)
    assert peak <= TOL[case] and balance <= LIMIT
    return stocks, dict(
        input_sha256=sha256(raw).hexdigest(),
        peak_mol=float(peak),
        balance_mol=float(balance),
        cli_ns=elapsed,
        **counts,
        total_ns=tick() - start,
    )


def trace_rows(raw, trace):
    assert trace[:8] == b"HARM035\n"
    assert sha256(sha256(raw).digest() + trace[:-32]).digest() == trace[-32:]
    return ROW.iter_unpack(trace[8:-32])


def trial(repeat, case, method, exe, work, baseline, ms=1000):
    begin = tick()
    request = work / "request.json"
    raw = fixture(case + ".json")
    job = json.loads(raw)
    job.update(method=method, sample_ms=ms)
    end = 30000 if case == "pair" else 15000
    count = end // ms + 1
    steps = count - 1 + int(case == "switch" and 7500 % ms != 0)
    calls = steps * (1 if method == "anchored" else 2)
    size = 40 + ROW.size * count
    if ms != 1000:
        job["limits"].update(steps=steps, evaluations=calls, output_bytes=size)
    if ms != 1000 or method != "anchored":
        raw = json.dumps(job, sort_keys=True).encode()
    request.write_bytes(raw)
    out = work / f"{case}-{method}-{ms}-{repeat}"
    prep = tick() - begin
    start = tick()
    plan, selection = invoke(exe, "plan", request)
    assert plan["status"] == "planned" and plan["plan"]["job"] == job
    assert plan["plan"]["steps"] == steps and plan["plan"]["evaluations"] == calls
    assert plan["plan"]["output_bytes"] == size and plan["plan"]["rows"] == count
    assert plan["plan"]["state_bytes"] == 16 and plan["plan"]["interactions"] == 1
    planning = tick() - start
    prod, run = invoke(exe, "run", request, out)
    check, verify = invoke(exe, "verify", request, out)
    start = tick()
    assert prod["status"] == "completed" and check["status"] == "verified"
    assert (
        prod["usage"] == check["usage"]
        and check["plan"] == prod["plan"] == plan["plan"]
    )
    for result in [plan, prod, check]:
        assert result["request_sha256"] == sha256(raw).hexdigest()
    assert {p.name for p in out.iterdir()} == {"complete", "trace.bin"}
    assert (out / "complete").read_bytes() == b""
    trace = (out / "trace.bin").read_bytes()
    assert len(trace) == size
    peak = balance = delta = D(0)
    n = 0
    for at, a, b in trace_rows(raw, trace):
        assert at == n * ms and min(a, b) >= 0
        n += 1
        e, r = error(case, at, (a, b))
        peak, balance = max(peak, e), max(balance, r)
        if at % 1000 == 0:
            delta = max(
                delta,
                *(
                    abs(D.from_float(u) - D.from_float(v))
                    for u, v in zip([a, b], baseline[at // 1000], strict=True)
                ),
            )
    assert n == count and at == end
    assert prod["usage"] == dict(
        steps=steps,
        evaluations=calls,
        rows=count,
        trace_bytes=size,
        last_valid=dict(at_ms=at, stock_mol=[a, b]),
    )
    if ms == 1000:
        assert peak <= LIMIT and balance <= LIMIT and delta <= TOL[case], (
            peak,
            balance,
            delta,
        )
    metrics = dict(
        repeat=repeat,
        case=case,
        method=method,
        sample_ms=ms,
        request_sha256=sha256(raw).hexdigest(),
        trace_sha256=sha256(trace).hexdigest(),
        peak_stock_mol=float(peak),
        peak_balance_mol=float(balance),
        peak_reference_delta_mol=float(delta),
        workspace_bytes=plan["plan"]["workspace_bytes"],
        usage=prod["usage"],
        ns=dict(
            preparation=prep,
            planning=planning,
            plan_process=selection,
            run_process=run,
            verify_process=verify,
            run_internal=prod["elapsed_ns"],
            verify_internal=check["elapsed_ns"],
            read_and_compare=tick() - start,
        ),
    )
    metrics["ns"]["total"] = tick() - begin
    return metrics


def main(exe, network, events, work):
    start = tick()
    identity = {
        p.name: sha256(p.read_bytes()).hexdigest() for p in [exe, network, events]
    }
    baselines = {}
    controls = {}
    for case in ["pair", "switch"]:
        baselines[case], controls[case] = reference(case, network, events, work)
    attempts = []
    for repeat in range(3):
        methods = ["anchored", "split"]
        if repeat % 2:
            methods.reverse()
        for case in baselines:
            for method in methods:
                attempts.append(trial(repeat, case, method, exe, work, baselines[case]))
    for case in baselines:
        for method in ["anchored", "split"]:
            assert (
                len(
                    {
                        t["trace_sha256"]
                        for t in attempts
                        if t["case"] == case and t["method"] == method
                    }
                )
                == 1
            )
    diagnostics = []
    for case, ms in [("switch", 500), ("pair", 1), ("switch", 1)]:
        for method in ["anchored", "split"]:
            diagnostics.append(trial(0, case, method, exe, work, baselines[case], ms))
    return dict(
        binary_sha256=identity,
        reference=controls,
        matched=attempts,
        diagnostics=diagnostics,
        wall_ns=tick() - start,
    )


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 4:
        raise SystemExit(
            "use Python without -O and supply harmony-budget, harmony-network and harmony-events"
        )
    with tempfile.TemporaryDirectory() as work:
        print(
            json.dumps(
                main(*(Path(a).resolve(strict=True) for a in sys.argv[1:]), Path(work)),
                indent=2,
            )
        )
