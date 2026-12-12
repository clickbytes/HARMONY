"""Stress limits found in independent review. No alteration to the primary gates."""

from decimal import Decimal as D, getcontext
import json
from pathlib import Path
import tempfile
import subprocess
import sys

getcontext().prec = 85
if not __debug__ or len(sys.argv) != 2:
    raise SystemExit("use Python without -O and supply harmony-events")
base = json.loads(
    (
        Path(__file__).resolve().parents[2] / "knowledge/models/queue/tie.json"
    ).read_bytes()
)


def rates(f, r, m):
    return {"forward_per_ks": f, "reverse_per_ks": r, "meter_mmol_per_s": m}


def fixture(a, law, cut, events):
    return base | {
        "horizon_ms": 30000,
        "sample_every_ms": 30000,
        "events": events,
        "initial": {"stock_mmol": [a, 1000 - a], "rates": law, "cutoff_a_mmol": cut},
    }


with tempfile.TemporaryDirectory() as work:
    src = Path(work) / "case.json"

    def call(data):
        src.write_text(json.dumps(data), encoding="utf-8")
        return subprocess.run(
            [sys.argv[1], "run", src], capture_output=True, timeout=10
        )

    single = fixture(984, rates(209, 242, 219), 51, [])
    result = call(single)
    assert not result.returncode
    t = D(1000) / 451 * (D(451 * 984 - 23000) / D(451 * 51 - 23000)).ln()
    error = abs(D(json.loads(result.stdout)["run"]["final"]["seconds"]) - t)
    assert error <= D("2e-10")
    stationary = fixture(920, rates(232, 68, -208), 919, [])
    for dt in (100, 1000, 5000, 10000, 30000):
        result = call(stationary | {"sample_every_ms": dt})
        assert not result.returncode
        trace = json.loads(result.stdout)["run"]
        assert (
            trace["interval_solves"] == 0
            and trace["stationary_evaluations"] == 30000 // dt
        )
        assert all(row["stock_mol"] == [0.92, 0.08] for row in trace["samples"])
    updates = [
        {"at_ms": i, "priority": 0, "action": rates(0, 0, 1)} for i in range(1, 9)
    ]
    updates.append({"at_ms": 1000, "priority": 0, "action": rates(250, 3, -229)})
    slow = fixture(918, rates(1, 0, 0), 917, updates)
    origin = D(".918") * D("-.000001").exp() - D(".000999")
    t_slow = 1 + D(1000) / 253 * ((253 * origin - 232) / (253 * D(".917") - 232)).ln()
    result = call(slow)
    observed = (
        json.loads(result.stdout)["run"]["final"]["seconds"] if result.stdout else None
    )
    print(
        json.dumps(
            {
                "single_error_s": float(error),
                "slow_reference_s": str(t_slow),
                "slow_observed_s": observed,
                "exit": result.returncode,
                "slow_error_s": None
                if observed is None
                else float(abs(D(observed) - t_slow)),
            }
        )
    )
    assert (
        result.returncode == 2
        and not result.stdout
        and b"conditioning" in result.stderr
    )
