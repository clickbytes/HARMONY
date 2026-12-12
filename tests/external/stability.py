"""Diagnostic only. Examine the worker response before the guard refuses it."""
from pathlib import Path
import json
import sys
import os

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/"adapters/external"))
sys.path.insert(0, str(ROOT/"tests/external"))
import adapter  # noqa: E402
from audit import analytical, mp, packed, sha  # noqa: E402


def measure():
    case = json.loads((adapter.SOURCE.parent / "coupled.json").read_bytes())
    summary = []
    for profile in ("static", "exchange", "diffusion", "coupled"):
        for n in (4, 8, 16, 32, 64):
            req = dict(case, profile=profile, cells=n)
            raw = adapter.solve(req)
            error = local = global_error = mp.mpf(0)
            for pair, target in zip(raw["samples_mol_m3"], analytical(profile, n), strict=True):
                for actual, exact in zip(pair, target, strict=True):
                    for a, b in zip(actual, exact, strict=True):
                        error = max(error, abs(mp.mpf(a)-b))
                totals = [mp.mpf(p)+mp.mpf(q) for p, q in zip(*pair, strict=True)]
                local = max(local, max(abs(t-1) for t in totals))
                global_error = max(global_error, abs(mp.fsum(totals)/n-1))
            try:
                adapter.validate_result(req, raw)
                refusal = None
            except adapter.Refused as exc:
                refusal = str(exc)
            passed = (error <= mp.mpf("1e-10") and max(local, global_error) <= mp.mpf("1e-11")
                      and refusal is None)
            summary.append(dict(profile=profile, cells=n, peak_mol_m3=str(error),
                                cell_mol_m3=str(local), inventory_mol=str(global_error),
                                evaluations=raw["evaluations"], worker_sha256=sha(packed(raw)),
                                refusal=refusal, passed=bool(passed)))
    return dict(adapter_lf=adapter.code_hash(), diagnostic_only=True, cases=summary)


if __name__ == "__main__":
    with mp.workdps(90):
        print(json.dumps(measure(), sort_keys=True, allow_nan=False))
