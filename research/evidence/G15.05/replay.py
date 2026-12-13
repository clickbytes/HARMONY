"""Replay the reviewed controls using trusted local builds and unoptimized Python."""
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
from oracle import HERE, ROOT, lf, sha, verify

TABLE = HERE / "reference.json"
GAP = "research/gaps/research/HARMONY/GAP-0002/events.jsonl"


def analytical(t):
    # Diagonal modes of the equal-rate chain with a constant feed (G04.01).
    total = 64 + t / 10
    difference = -0.4 * math.expm1(-t / 4)
    middle = (total - 2/15 - (64 - 2/15) * math.exp(-3*t/4)) / 3
    return ((total - middle + difference) / 2, middle, (total - middle - difference) / 2)


def replay(cli, network, work):
    def call(*args, expected=0):
        proc = subprocess.run([cli, *args], cwd=work, capture_output=True, timeout=10)
        assert proc.returncode == expected, (args, proc)
        if expected:
            assert proc.stderr and not proc.stdout
        else:
            assert not proc.stderr
        return proc.stdout

    def diagnose(path, *args):
        return json.loads(call("diagnose", path, *args, "--json"))

    gap = sha(lf(GAP))
    assert gap == "31973b4d3b4c8fda0ccff50574fdd772259557c7652fdfe266c2e19a9491850b"
    reference = verify(network)
    matrices = json.loads(lf("research/evidence/G03.02/comparison.json"))["cases"]
    original = json.loads(lf("research/evidence/G04.01/audit.json"))["high_rate"]["curve"][-1]
    result = {"gap_events_sha256_lf": gap, "cases": {}}
    paths = {name: ROOT / f"knowledge/models/networks/{name}.json" for name in ("pair", "ramp")}
    paths["upper"] = HERE / "upper.json"
    for case, path in paths.items():
        key = sha(lf(path))
        targets = reference["cases"][key]["stock_mol"]
        samples = json.loads(call("run", path, "--steps-per-second", "32", "--json"))["trajectory"]["samples"]
        args = ("diagnose", path, "--reference", TABLE)
        raw = call(*args)
        assert raw == call(*args, "--json")
        report = json.loads(raw)
        assert report["input_sha256_lf"] == key and report["reference_sha256_lf"] == sha(lf(TABLE))
        assert report["evaluations"] == 3840 and len(samples) == report["observations"] == 31
        differences, checks = [], []
        for t, (sample, row) in enumerate(zip(samples, targets, strict=True)):
            assert sample["seconds"] == t
            basis = analytical(t) if case == "upper" else matrices[case]["matrix_points"][t][:3]
            for i, (actual, target, external) in enumerate(zip(sample["stock_mol"], row, basis, strict=True)):
                checks.append(abs(target - external))
                differences.append((abs(actual - target), t, "ABC"[i]))
        err, when, stock = max(differences)
        accuracy, balance = report["stock_accuracy"], report["balance"]
        assert max(checks) <= 1e-13 and abs(err - accuracy["max_error_mol"]) <= 1e-13
        assert balance["status"] == "pass" and balance["max_error_mol"] <= 2e-12
        if case == "upper":
            assert (when, stock) == (accuracy["seconds"], accuracy["stock"]) == (1, "B")
            assert accuracy["status"] == "fail" and err > 5e-10
            assert abs(original["error_mol"] - err) <= 1e-13
            assert report["gap_id"] == "research:HARMONY/GAP-0002"
        else:
            assert accuracy["status"] == "pass" and err <= 5e-10 and report["gap_id"] is None
        result["cases"][case] = {"stdout_sha256": sha(raw), "max_reference_delta_mol": max(checks),
                                 "stock_accuracy": accuracy, "balance": balance}

    scratch = work / "test.json"
    ramp = paths["ramp"]
    for args, reason in [((), "not_supplied"), (("--reference", scratch), "file_missing")]:
        d = diagnose(ramp, *args)
        assert d["reference_sha256_lf"] is None and d["balance"]["status"] == "pass"
        assert d["stock_accuracy"] == dict(status="unknown", reason=reason, max_error_mol=None, limit_mol=5e-10)
    scratch.write_bytes(lf(ramp).replace(b"0.15", b"0.14"))
    d = diagnose(scratch, "--reference", TABLE)
    assert d["id"] == "ramp" and d["balance"]["status"] == "pass"
    assert d["stock_accuracy"] == dict(status="unknown", reason="no_matching_input",
                                       max_error_mol=None, limit_mol=5e-10)
    table = lf(TABLE)
    for data in (b"", table.replace(b"1.0", b"1.1", 1), table + table, b" " * 65537):
        scratch.write_bytes(data)
        call("diagnose", ramp, "--reference", scratch, expected=2)
        assert scratch.read_bytes() == data
    scratch.write_bytes(table.replace(b"\n", b"\r\n"))
    other = work / "crlf.json"
    other.write_bytes(lf(ramp).replace(b"\n", b"\r\n"))
    assert diagnose(other, "--reference", scratch) == diagnose(ramp, "--reference", TABLE)
    assert sha(lf(GAP)) == gap
    result.update(unknown=["omitted", "missing", "same_id_changed_coefficient"],
                  rejected=["empty", "altered", "duplicate", "oversize"], crlf_equivalent=True)
    return result


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 3:
        raise SystemExit("Supply harmony and harmony-network executables using unoptimized Python")
    with tempfile.TemporaryDirectory() as work:
        print(json.dumps(replay(*(Path(p).resolve(strict=True) for p in sys.argv[1:]), Path(work)), indent=2))
