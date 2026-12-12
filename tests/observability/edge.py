"""Preserve an off-fixture quantization counterexample separately from the fixed gates."""

import json
from pathlib import Path
import subprocess
import sys
from decimal import Decimal as D

if len(sys.argv) != 2 or not __debug__:
    raise SystemExit("use Python without -O and supply harmony-observe")
model = json.loads(
    (
        Path(__file__).resolve().parents[2] / "knowledge/models/networks/pair.json"
    ).read_bytes()
)


def replay(a, b):
    doc = model | {"initial": [a, b, 0]}
    run = subprocess.run(
        [sys.argv[1], "total", "32"],
        input=json.dumps(doc).encode(),
        capture_output=True,
        timeout=10,
    )
    assert not run.returncode and not run.stderr
    return [r["total_umol"] for r in json.loads(run.stdout)["readings"]]


exact_left = replay(5 / 128, 0)
exact_right = replay(0, 5 / 128)
left = replay(1.0000005, 0)
split = replay(0.50000025, 0.50000025)
decimal = "0.0001255"
tie = replay(float(decimal), 0)
print(
    json.dumps(
        {
            "exact_left": exact_left,
            "exact_right": exact_right,
            "concentrated": left,
            "split": split,
            "binary64": tie,
            "scaled_binary64": float(decimal) * 10**6,
            "decimal_tie": round(D(decimal) * 10**6),
        }
    )
)
assert exact_left == exact_right == [39062] * 7
assert len(left) == 7 and left == split == [round(1.0000005 * 10**6)] * 7
assert tie == [round(float(decimal) * 10**6)] * 7 and tie[0] != round(
    D(decimal) * 10**6
)
