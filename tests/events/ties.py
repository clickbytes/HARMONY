"""Independent exact millisecond ties, discovered after the original controls."""

from pathlib import Path
import tempfile
import json
import subprocess
import sys

if len(sys.argv) != 2 or not __debug__:
    raise SystemExit("use Python without -O and supply harmony-events")
template = json.loads(
    (
        Path(__file__).resolve().parents[2] / "knowledge/models/queue/tie.json"
    ).read_bytes()
)


def rates(value):
    return {"forward_per_ks": 0, "reverse_per_ks": 0, "meter_mmol_per_s": value}


def event(t, value):
    return {"priority": 0, "at_ms": t, "action": rates(value)}


# All quantities are integer micromoles at a millisecond boundary.
def case(start, rate, t, changes):
    amount = start * 1000
    prev = 0
    current = rate
    for ms, new in changes + [(t, -1)]:
        amount -= current * (ms - prev)
        assert 0 < amount < 1_000_000
        current = new
        prev = ms
    assert amount % 1000 == 0
    return template | {
        "horizon_ms": 6000,
        "sample_every_ms": 1000,
        "initial": {
            "stock_mmol": [start, 1000 - start],
            "rates": rates(rate),
            "cutoff_a_mmol": amount // 1000,
        },
        "events": [event(ms, v) for ms, v in changes + [(t, -1)]],
    }


with tempfile.TemporaryDirectory() as work:
    path = Path(work) / "tie.json"
    failures = []
    controls = [
        (1000, 11, 5000, []),
        (1000, 13, 5000, []),
        (10, 1, 1000, []),
        (1000, 100, 1000, []),
        (1000, 100, 3000, []),
        (1000, 11, 5000, [(1000, 13), (2500, 15)]),
        (900, -5, 3000, [(1000, 25)]),
        (1000, 120, 4000, [(500, 80), (1500, 60)]),
    ]
    controls.extend(
        (1000, r, t * 1000, []) for r in range(1, 151, 3) for t in (1, 3, 5)
    )
    for a, r, t, changes in controls:
        scenario = case(a, r, t, changes)
        path.write_text(json.dumps(scenario), encoding="utf-8")
        run = subprocess.run(
            [sys.argv[1], "run", path], capture_output=True, timeout=10
        )
        if run.returncode != 0:
            failures.append([a, r, t, "refusal"])
            continue
        result = json.loads(run.stdout)["run"]
        if not (
            result["termination"] == "cutoff"
            and result["final"]["seconds"] == t / 1000
            and abs(
                result["final"]["stock_mol"][0]
                - scenario["initial"]["cutoff_a_mmol"] / 1000
            )
            <= 2e-12
            and [e["kind"] for e in result["events"]]
            == ["rates"] * len(changes) + ["cutoff"]
            and [s["at_ms"] for s in result["samples"]] == list(range(0, t + 1, 1000))
        ):
            failures.append(
                [
                    a,
                    r,
                    t,
                    result["termination"],
                    result["final"]["seconds"],
                    result["samples"][-1]["at_ms"],
                ]
            )
    print(
        json.dumps(
            {"cases": len(controls), "failures": len(failures), "first": failures[:10]}
        )
    )
    assert not failures
