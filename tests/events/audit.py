"""Independent virtual-time scheduler, Decimal transfer oracle and numerical events."""

from decimal import Decimal as D, getcontext
from itertools import product, permutations
from hashlib import sha256
import json
import os
from pathlib import Path
import sched
import subprocess
import sys
import tempfile

from jsonschema import Draft202012Validator

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
from scipy.integrate import solve_ivp

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "knowledge/models/queue"
getcontext().prec = 80


def digest(b):
    return sha256(b).hexdigest()


def fixture(name):
    return json.loads((DATA / (name + ".json")).read_bytes())


def queue_reference(data):
    clock = 0
    occupancy = 0
    arrivals = rejected = departures = 0
    events = []
    samples = []

    def advance(dt):
        nonlocal clock
        clock += dt

    def state():
        return dict(
            occupancy=occupancy,
            arrivals=arrivals,
            rejected=rejected,
            departures=departures,
        )

    def visit(event):
        nonlocal arrivals, rejected, departures, occupancy
        assert clock == event["at_ms"]
        before = state()
        if event["action"] == "depart":
            if not occupancy:
                raise ValueError("empty")
            occupancy -= 1
            departures += 1
            outcome = "departed"
        else:
            arrivals += 1
            if occupancy == 1:
                rejected += 1
                outcome = "rejected"
            else:
                occupancy += 1
                outcome = "admitted"
        events.append(event | dict(before=before, after=state(), outcome=outcome))

    def observe():
        samples.append(dict(at_ms=clock, state=state()))

    engine = sched.scheduler(lambda: clock, advance)
    for t in range(0, data["horizon_ms"] + 1, data["sample_every_ms"]):
        engine.enterabs(t, 65536, observe)
    for e in data["events"]:
        engine.enterabs(e["at_ms"], e["priority"], visit, (e,))
    engine.run()
    return dict(events=events, samples=samples, final=state(), termination="horizon")


def analytical(t, reverse=False):
    first, second = (D(".75"), D(".25")) if reverse else (D(".25"), D(".75"))
    change = D("7.5")
    a = first + (1 - first) * (-min(change, t) / 5).exp()
    if t > change:
        a = second + (a - second) * (-(t - change) / 5).exp()
    return a, 1 - a


def numerical():
    def segment(start, end, stocks, forward, backward, guard=False):
        def rhs(_, x):
            j = forward * x[0] - backward * x[1]
            return (-j, j)

        def event(_, x):
            return x[0] - 0.5

        event.terminal = True
        event.direction = -1
        sol = solve_ivp(
            rhs,
            (start, end),
            stocks,
            method="DOP853",
            rtol=1e-13,
            atol=1e-15,
            dense_output=True,
            events=event if guard else None,
        )
        assert sol.success
        return sol

    first = segment(0, 7.5, [1.0, 0.0], 0.15, 0.05)
    second = segment(7.5, 15, first.y[:, -1], 0.05, 0.15)
    stopped = segment(0, 7.5, [1.0, 0.0], 0.15, 0.05, True)
    assert stopped.status == 1 and len(stopped.t_events[0]) == 1
    errors = []
    for i in range(31):
        t = D(i) / 2
        approx = (first if t <= D("7.5") else second).sol(float(t))
        errors.extend(
            abs(D(float(x)) - y) for x, y in zip(approx, analytical(t), strict=True)
        )
    cutoff_error = abs(D(float(stopped.t_events[0][0])) - 5 * D(3).ln())
    assert max(errors) <= D("2e-11") and cutoff_error <= D("2e-10")
    return dict(
        max_stock_error_mol=float(max(errors)),
        cutoff_error_s=float(cutoff_error),
        evaluations=[sol.nfev for sol in (first, second, stopped)],
    )


def main(exe, work):
    src = work / "event.json"
    out = work / "trace.json"
    good = bad = 0
    schema = {}
    for name in ("capacity-one", "scheduled-pair"):
        spec = fixture(name + ".schema")
        Draft202012Validator.check_schema(spec)
        schema[spec["properties"]["model"]["const"]] = Draft202012Validator(spec)

    def call(args, ok=True):
        nonlocal good, bad
        run = subprocess.run([exe, *args], capture_output=True, timeout=10, cwd=work)
        if ok:
            assert run.returncode == 0 and not run.stderr, (args, run.stderr)
            good += 1
        else:
            assert run.returncode == 2 and not run.stdout and run.stderr, args
            bad += 1
        return run.stdout

    def run(data, accept=True):
        if not isinstance(data, bytes):
            if accept:
                schema[data["model"]].validate(data)
            data = json.dumps(data, sort_keys=True).encode()
        src.write_bytes(data)
        raw = call(["run", src], accept)
        assert src.read_bytes() == data
        if accept:
            val = json.loads(raw)
            assert val["source_sha256"] == digest(data)
            assert val["format"] == "harmony.event-trace/1"
            return val["run"]

    fixtures = {}
    for name in ("arrival-first", "departure-first", "switch", "crossing", "tie"):
        data = fixture(name)
        schema[data["model"]].validate(data)
        raw = (DATA / (name + ".json")).read_bytes().replace(b"\r\n", b"\n")
        result = run(raw)
        output = call(["run", src])
        assert json.loads(output)["run"] == result
        out.write_bytes(output)
        assert json.loads(call(["replay", src, out])) == {"matching_replay": True}
        out.write_bytes(output.replace(b'"synthetic"', b'"altered"'))
        call(["replay", src, out], False)
        out.write_bytes(output)
        src.write_bytes(raw + b" ")
        call(["replay", src, out], False)
        fixtures[name] = {
            "source_sha256_lf": digest(raw),
            "output_sha256": digest(output),
            "result": result,
        }

    for name, count, refused in [("arrival-first", 0, 1), ("departure-first", 1, 0)]:
        queue = fixture(name)
        expected = queue_reference(queue)
        assert (
            expected["final"]["occupancy"] == count
            and expected["final"]["rejected"] == refused
        )
        for perm in permutations(queue["events"]):
            assert run(queue | {"events": list(perm)}) == expected

    allowed = invalid = 0
    for length in range(6):
        for word in product(["arrive", "depart"], repeat=length):
            actions = [
                dict(at_ms=(i // 2) * 500, priority=i % 2, action=x)
                for i, x in enumerate(word)
            ]
            test = queue | {"events": actions[::-1]}
            try:
                expected = queue_reference(test)
            except ValueError:
                invalid += 1
                run(test, False)
            else:
                allowed += 1
                assert run(test) == expected
    assert allowed + invalid == 63
    size = queue | {
        "horizon_ms": 30000,
        "sample_every_ms": 100,
        "events": [
            dict(at_ms=0, priority=65535 - i, action="arrive") for i in range(64)
        ],
    }
    assert run(size) == queue_reference(size)
    run(size | {"events": size["events"] * 2}, False)
    run(queue | {"events": queue["events"] * 2}, False)
    for patch in (
        {"playback": 1},
        {"sample_every_ms": 0},
        {"sample_every_ms": 3},
        {"horizon_ms": 100},
        {"initial": {"capacity": 2, "occupancy": 0}},
        {"model": "unknown"},
        {"provenance": "measured"},
        {"events": {}},
    ):
        run(queue | patch, False)

    stock_errors = []
    balance = []
    time_errors = []
    for name, reverse, guard, cut in [
        ("switch", False, None, None),
        ("crossing", False, 500, 5 * D(3).ln()),
        (
            "after-switch",
            True,
            500,
            D("7.5") + 5 * ((analytical(D("7.5"), True)[0] - D(".25")) / D(".25")).ln(),
        ),
        ("unreachable", False, 200, None),
    ]:
        data = fixture("switch")
        data["initial"]["cutoff_a_mmol"] = guard
        if reverse:
            data["initial"]["rates"], data["events"][0]["action"] = (
                data["events"][0]["action"],
                data["initial"]["rates"],
            )
        coarse = run(data)
        dense = run(data | {"sample_every_ms": 500})
        for key in ["final", "events", "termination"]:
            assert coarse[key] == dense[key]
        for result, step in [(coarse, 5000), (dense, 500)]:
            if name == "switch" and step == 5000:
                assert all(row["stock_mol"][0] > 0.5 for row in result["samples"])
            end = cut if cut is not None else D(15)
            assert result["termination"] == ("cutoff" if cut is not None else "horizon")
            assert [x["at_ms"] for x in result["samples"]] == list(
                range(0, int(end * 1000) + 1, step)
            )
            assert [x["kind"] for x in result["events"]] == (
                ["rates"] if end > D("7.5") else []
            ) + (["cutoff"] if cut is not None else [])
            time_errors.append(abs(D(result["final"]["seconds"]) - end))
            targets = [(end, result["final"]["stock_mol"])]
            for event in result["events"]:
                assert event["before_mol"] == event["after_mol"]
                t = end if event["kind"] == "cutoff" else D("7.5")
                time_errors.append(abs(D(event["seconds"]) - t))
                targets.append((t, event["after_mol"]))
            targets.extend(
                (D(row["at_ms"]) / 1000, row["stock_mol"]) for row in result["samples"]
            )
            for t, stocks in targets:
                stock_errors.extend(
                    abs(D(x) - y)
                    for x, y in zip(stocks, analytical(t, reverse), strict=True)
                )
                balance.append(abs(sum(map(D, stocks)) - 1))
    assert (
        max(stock_errors) <= D("2e-12")
        and max(balance) <= D("2e-12")
        and max(time_errors) <= D("2e-10")
    )
    tie = fixture("tie")
    for step in (500, 1000, 3000):
        result = run(tie | {"sample_every_ms": step})
        assert result["final"] == {"seconds": 3.0, "stock_mol": [0.625, 0.375]}
        assert result["termination"] == "cutoff"
        assert [x["kind"] for x in result["events"]] == ["cutoff"]
        assert [x["at_ms"] for x in result["samples"]] == list(range(0, 3001, step))
    tie["initial"]["cutoff_a_mmol"] = 1000
    tie["events"][0]["at_ms"] = 0
    assert run(tie)["final"]["seconds"] == 0
    tie["events"][0]["action"]["forward_per_ks"] = 251
    run(tie, False)
    for raw in [
        b"",
        b"[]",
        b"\xff",
        b" " * 65537,
        json.dumps(queue).encode() + b"{}",
        b'{"model":"invalid",' + json.dumps(queue).encode()[1:],
    ]:
        run(raw, False)
    call([], False)
    call(["run", work], False)
    call(["run", src, "extra"], False)
    assert set(work.iterdir()) == {src, out}
    return dict(
        cases=fixtures,
        words_admitted=allowed,
        words_invalid=invalid,
        max_stock_error_mol=float(max(stock_errors)),
        max_balance_mol=float(max(balance)),
        max_time_error_s=float(max(time_errors)),
        numerical=numerical(),
        cli_successes=good,
        cli_refusals=bad,
    )


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 2:
        raise SystemExit("use Python without -O and supply harmony-events")
    with tempfile.TemporaryDirectory() as folder:
        print(
            json.dumps(
                main(Path(sys.argv[1]).resolve(strict=True), Path(folder)), indent=2
            )
        )
