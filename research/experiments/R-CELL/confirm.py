"""Separate exact reproduction of the published Windows traces from tolerance tests."""

import hashlib
import json
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent


def read_pin(path, digest):
    data = path.read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"pin mismatch {path.name}")
    return data


def main(binary):
    source = HERE / "audit.py"
    read_pin(source, "943d8c1ecee6c23802c6603dc2a0be11ed69373dac1c182d75efb7635d55ad5c")
    checks = runpy.run_path(str(source))
    p, digest, refs = checks["checked_inputs"]()
    audit = checks["audit"]
    report = json.loads(read_pin(HERE.parents[1] / "evidence/G07.01/audit.json",
                                  "4e20f94579b20de16a0df0948f70b8b87497ca05ee93e38e987a0a8f679833b7"))
    rows = report["matched"]
    assert len(rows) == 18
    cases = []
    for record in rows:
        name, dt = record["case"], record["step_s"]
        raw = subprocess.check_output([binary, name, str(dt)], timeout=15)
        assert hashlib.sha256(raw).hexdigest() == record["stdout_sha256"], (name, dt)
        row = json.loads(raw)
        args = (name, dt, p, digest, refs[name, 0])
        assert audit(row, *args) == {k: v for k, v in record.items() if k != "stdout_sha256"}
        if dt == 3 and name != "rest":
            # Preserve the numerical reviewer's counterexample, including its scope.
            for sample in row["samples"][1:]:
                sample["terminal_j"] += 0.25
                sample["wh"] += 0.25/3600
                sample["loss_j"] -= 0.25
                sample["removed_j"] -= 0.25
            try:
                audit(row, *args)
            except AssertionError:
                assert name in ("service", "power", "reserve")
            else:
                cases.append(name)
            for original, altered in zip(json.loads(raw)["samples"][1:], row["samples"][1:], strict=True):
                assert original["terminal_j"] != altered["terminal_j"]
    assert sorted(cases) == ["fast", "slow"]
    print(json.dumps({"exact_runs": len(rows), "alteration_j": 0.25, "within_tolerance": cases,
                      "outside_tolerance": ["service", "power", "reserve"]}))


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 2:
        raise SystemExit("use confirm.py PATH_TO_HARMONY_CELL without -O")
    main(Path(sys.argv[1]).resolve(strict=True))
