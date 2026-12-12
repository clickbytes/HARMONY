"""Independent log-ratio calculations for the reviewer's examples."""
from decimal import Decimal as D, localcontext
import hashlib
import json
from pathlib import Path
import subprocess
import sys


def evaluate(exe):
    run = subprocess.run([exe], capture_output=True, check=True, timeout=10)
    data = json.loads(run.stdout)
    data["binary_sha256"] = hashlib.sha256(exe.read_bytes()).hexdigest()
    data["source_sha256_lf"] = hashlib.sha256(Path("knowledge/thermo/src/lib.rs")
                                              .read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    accepted = []
    breaches = []
    for row in data["checks"]:
        factor = 1000 if row["order"] == "association" else 1
        exact = abs((D(row["forward"])*factor/D(row["reverse"])).ln()+D(row["delta_g"])/D(data["rt"]))
        row["reference"] = str(exact)
        accepted.append(row["returned"] is not None)
        if accepted[-1] and not exact <= D(row["returned"]) <= D("1e-12"):
            breaches.append(len(accepted))
    data["passed"] = (accepted == [False, False, True, True] and not breaches and
                      data["tiny_error"] == "Numerical" and data["tiny_log_k"] is None)
    data["uncertified_results"] = breaches
    return data


if __name__ == "__main__":
    with localcontext() as ctx:
        ctx.prec = 90
        report = evaluate(Path(sys.argv[1]).resolve())
        print(json.dumps(report, sort_keys=True, allow_nan=False))
        if not report["passed"] and sys.argv[2:] != ["--diagnose"]:
            raise SystemExit(1)
