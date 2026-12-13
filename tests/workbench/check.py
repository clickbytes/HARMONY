"""Independent byte, stock, preservation and refusal checks for the closed-pair session."""
from dataclasses import replace
from decimal import Decimal as D, localcontext
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "apps/workbench"))
from session import FIXTURE, Refused, Session, digest, parameters, source


def offline(event, args):
    if event.startswith("socket."):
        raise AssertionError(f"Network operation in local workbench: {event}")


def snapshot(folder):
    return {f.relative_to(folder): digest(f.read_bytes()) for f in folder.rglob("*") if f.is_file()}


def reference(run, rate):
    with localcontext() as ctx:
        ctx.prec = 70
        k = D(rate) + D("0.05")
        errors, residuals = [], []
        for i, (t, a, b) in enumerate(run.rows):
            # For A0=1 mol and B0=0 mol, B' = k_forward - k B.
            expected_b = D(rate) / k * (1 - (-k*i).exp())
            assert t == i
            errors.extend([abs(D(a) - (1 - expected_b)), abs(D(b) - expected_b)])
            residuals.append(abs(D(a) + D(b) - 1))
        assert len(errors) == 62 and max(errors + residuals) <= D("1e-13")
        return {"rows": len(run.rows), "input_sha256": digest(run.raw), "trace_sha256": digest(run.trace),
                "input_sha256_lf": digest(run.raw.replace(b"\r\n", b"\n")),
                "final_mol": run.rows[-1][1:], "max_stock_error_mol": float(max(errors)),
                "max_balance_error_mol": float(max(residuals))}


def check(binary, work):
    refused = []

    def reject(name, fn, exc=Refused):
        try:
            fn()
        except exc:
            refused.append(name)
        else:
            raise AssertionError(name)

    fixture = FIXTURE.read_bytes()
    assert source() == fixture
    fields = {"a": "1", "b": "0", "a_to_b": "0.15", "b_to_a": "0.05", "unit": "mol"}
    assert fields == parameters(fixture)
    session = Session(binary, work / "two cases")
    baseline = session.submit(fields)
    original = snapshot(baseline.folder)
    edited = session.submit(fields | {"a_to_b": "0.20"})
    assert baseline.raw == fixture and edited.raw == fixture.replace(b"0.15", b"0.20")
    assert baseline.raw != edited.raw and baseline.trace != edited.trace
    assert baseline.info["run_id"] != edited.info["run_id"]
    for run in (baseline, edited):
        # Bypass the application to verify raw input and every saved trace byte.
        assert (run.folder / "input.json").read_bytes() == run.raw
        assert (run.folder / "result/scenario.json").read_bytes() == run.raw
        direct = subprocess.run([binary, "verify", run.folder / "result", "--input",
                                 run.folder / "input.json", "--json"], check=True,
                                capture_output=True, timeout=10)
        assert not direct.stderr and json.loads(direct.stdout)["run_id"] == run.info["run_id"]
        assert session.replay(run) == run

    saved = snapshot(edited.folder)
    for reason, changes in (("unit", {"unit": "kg"}), ("wrong_profile", {"unit": "J"}),
                            ("extra", {"period": "2"}), ("malformed", {"a": "1,5"}),
                            ("negative", {"b": "-1"}), ("underflow", {"a_to_b": "1e-400"}),
                            ("overflow", {"a": "1e400"})):
        reject(reason, lambda: session.submit(fields | changes))
    reject("occupied_session", lambda: Session(binary, session.folder), FileExistsError)
    occupied = subprocess.run([binary, "run", edited.folder / "input.json", "--out",
                               edited.folder / "result", "--json"], capture_output=True, timeout=10)
    assert occupied.returncode != 0 and json.loads(occupied.stdout)["status"] != "completed"
    refused.append("occupied_result")

    # Mutate disposable copies only. Never repair records after an integrity error.
    for index, name in enumerate(("input.json", "result/scenario.json", "result/trace.csv", "result/run.json")):
        folder = work / f"changed-{index}"
        shutil.copytree(edited.folder, folder)
        path = folder / name
        raw = path.read_bytes()
        if name == "result/trace.csv":
            changed = raw.replace(b"0.0,1.0,0.0", b"0.0,0.9,0.1")
        elif name == "result/run.json":
            changed = raw.replace(b'"exchange"', b'"altered"')
        else:
            changed = raw.replace(b"0.20", b"0.19")
        assert changed != raw
        path.write_bytes(changed)
        before = snapshot(folder)
        reject(name, lambda: session.replay(replace(edited, folder=folder)))
        assert snapshot(folder) == before

    assert session.history == [baseline, edited]
    assert snapshot(baseline.folder) == original and snapshot(edited.folder) == saved
    assert FIXTURE.read_bytes() == fixture
    return {"baseline": reference(baseline, "0.15"), "edit": reference(edited, "0.20"),
            "identity": "exact within case, distinct across cases", "refused": refused,
            "originals_preserved": True, "python_socket_operations": 0}


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 2:
        raise SystemExit("Use unoptimized Python and supply the trusted local harmony binary.")
    sys.addaudithook(offline)
    with tempfile.TemporaryDirectory() as work:
        print(json.dumps(check(Path(sys.argv[1]).resolve(strict=True), Path(work)), indent=2))
