"""Verify the reviewer page against the stored audit and a finer run of the same model."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
from decimal import Decimal as D, getcontext

getcontext().prec = 80
ROOT = Path(__file__).resolve().parents[2]
evidence = ROOT / "research/evidence/G03.03"
if not __debug__ or len(sys.argv) != 2:
    raise SystemExit("use Python without -O and supply harmony-events")

archive = json.loads((evidence / "audit.json").read_bytes())["cases"]
payload = {"cases": {k: x["result"] for k, x in archive.items()}}
with tempfile.TemporaryDirectory() as work:
    src = Path(work) / "dense.json"
    worst = D(0)
    for name in ("switch", "crossing"):
        model = json.loads(
            (ROOT / "knowledge/models/queue" / (name + ".json")).read_bytes()
        )
        src.write_text(json.dumps(model | {"sample_every_ms": 100}), encoding="utf-8")
        run = subprocess.run([sys.argv[1], "run", src], capture_output=True, timeout=10)
        assert not run.returncode and not run.stderr
        trace = json.loads(run.stdout)["run"]
        assert trace["events"] == archive[name]["result"]["events"]
        assert trace["final"] == archive[name]["result"]["final"]
        expected_count = 151 if name == "switch" else 55
        assert len(trace["samples"]) == expected_count
        amounts = []
        for i, row in enumerate(trace["samples"]):
            assert row["at_ms"] == 100 * i
            t = D(i) / 10
            a = D(".25") + D(".75") * (-min(t, D("7.5")) / 5).exp()
            if t > D("7.5"):
                a = D(".75") + (a - D(".75")) * (-(t - D("7.5")) / 5).exp()
            worst = max(worst, abs(D(row["stock_mol"][0]) - a))
            amounts.append(row["stock_mol"][0])
        assert worst <= D("2e-12")
        payload[name] = amounts
payload["max_error_mol"] = float(worst)
html = (evidence / "events.html").read_text(encoding="utf-8")
embedded = html.split('<script type="application/json" id="data">', 1)[1].split(
    "</script>", 1
)[0]
assert json.loads(embedded) == payload
print(
    "206 regular values, both terminations and five primary cases matched. Peak error in mol",
    float(worst),
)
