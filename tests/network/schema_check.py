"""Paired schema and CLI checks for the G03.02 identifier and structure."""

from pathlib import Path
import tempfile
import json
import subprocess
import sys

from jsonschema import Draft202012Validator

models = Path(__file__).resolve().parents[2] / "knowledge/models/networks"
validator = Draft202012Validator(
    json.loads((models / "network.schema.json").read_bytes())
)
source = json.loads((models / "ramp.json").read_bytes())
if not __debug__ or len(sys.argv) != 2:
    raise SystemExit("use Python without -O and supply harmony-network")

with tempfile.TemporaryDirectory() as work:
    path = Path(work) / "scenario.json"
    cases = [({"id": key}, True) for key in ("a", "a" * 48, "ramp-3_test")]
    cases.extend(
        ({"id": key}, False)
        for key in (
            "",
            "a" * 49,
            "a\n",
            "a\r\n",
            "a\u2028",
            "a\u0000",
            "A",
            "1a",
            "a.b",
            "a/b",
            None,
        )
    )
    cases.extend(
        (change, False)
        for change in (
            {"sampling": [1, 30]},
            {"inflow_a": [0, 0]},
            {"initial": [0, 0, 1, 1]},
            {"model": "linear_transport_3/2"},
            {"rates_per_s": [0, 0, 0, 0]},
            {"unknown": 1},
        )
    )
    for patch, accepted in cases:
        scenario = source | patch
        path.write_text(json.dumps(scenario), encoding="utf-8")
        run = subprocess.run([sys.argv[1], path, "32"], capture_output=True, timeout=10)
        assert validator.is_valid(scenario) == accepted, patch
        assert run.returncode == (0 if accepted else 2), patch
        assert bool(run.stdout) == accepted and bool(run.stderr) != accepted, patch
    print(len(cases), "paired schema and CLI controls passed")
