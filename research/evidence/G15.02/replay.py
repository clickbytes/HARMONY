"""Cross-check the pinned CLI cases against the G03.01 executable and Decimal audit."""
import copy
from decimal import localcontext
import json
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "crates/harmony-composer/tests"))
from audit import digest, run, verify


def invoke(cli, case, checkout, cwd, valid=True):
    result = subprocess.run([cli, "compose", case, "--root", checkout],
                            cwd=cwd, capture_output=True, timeout=10)
    if valid:
        assert result.returncode == 0 and not result.stderr, result.stderr
    else:
        assert result.returncode == 2 and result.stderr and not result.stdout
    return result.stdout


def check_ledger(report):
    for row in report["samples"]:
        entries = row["postings"]
        if len({item["law"] for item in entries}) != len(entries):
            raise ValueError("duplicate flux")
        for side in (0, 1):
            delta = sum(item["changes"][side] for item in entries)
            assert abs(report["initial"][side] + delta - row["stocks"][side]) <= 2e-12
        assert min(row["stocks"]) >= 0
        assert abs(row["residual"]) <= 2e-12


def compare(case, actual, reference):
    # The standalone consumer also runs registry endpoint calculations.
    # Require exact parity everywhere except the three declared interface fields.
    expected = dict(reference, format="harmony.composition/1", registry_endpoint_comparison=False,
                    scalar_comparison=case != "metered")
    check_ledger(actual)
    assert json.dumps(actual, sort_keys=True) == json.dumps(expected, sort_keys=True), case


def duplicate_control(report, reference):
    changed = copy.deepcopy(report)
    endpoint = changed["samples"][-1]
    postings = endpoint["postings"]
    assert postings[1]["law"] == "harmony.meter/1"
    assert abs(postings[1]["changes"][1] - 0.3) <= 2e-12
    postings.append(postings[1].copy())
    assert sum(sum(row["changes"]) for row in postings) == 0
    assert endpoint["residual"] == 0 and endpoint["total"] == 1
    try:
        compare("metered", changed, reference)
    except ValueError as exc:
        assert str(exc) == "duplicate flux"
        return True
    raise AssertionError("balanced duplicate passed")


def source_controls(cli, case, raw, cwd):
    # Every name must belong to the checked-in, digest-pinned lock.
    lock = "registry/models.lock.json"
    data = json.loads(raw)
    text = (ROOT / lock).read_bytes().replace(b"\r\n", b"\n")
    assert digest(text) == data["registry_lock_sha256_lf"]
    allowed = json.loads(text)["sources"]
    assert all(src in allowed for src in data["sources"])
    with tempfile.TemporaryDirectory() as temp:
        scratch = Path(temp)
        paths = []
        for name in [lock, *(src["path"] for src in data["sources"])]:
            path = scratch / name
            assert not Path(name).anchor and ".." not in Path(name).parts
            assert path.resolve().is_relative_to(scratch.resolve())
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes((ROOT / name).read_bytes())
            paths.append(path)
        assert invoke(cli, case, scratch, cwd) == raw
        for path in paths:
            original = path.read_bytes()
            path.unlink()
            invoke(cli, case, scratch, cwd, False)
            path.write_bytes(original + b" ")
            invoke(cli, case, scratch, cwd, False)
            path.write_bytes(original)
        return 2 * len(paths)


def replay(cli, original):
    results = {}
    with tempfile.TemporaryDirectory() as cwd, localcontext() as ctx:
        ctx.prec = 80
        for case in ("exchange", "metered", "thermal"):
            raw = invoke(cli, case, ROOT, cwd)
            assert raw == invoke(cli, case, ROOT, cwd)
            baseline = run(original, case, ROOT, cwd)
            # Verify the original output without changing its metadata or flags.
            checked = verify(case, baseline)
            report, reference = json.loads(raw), json.loads(baseline)
            compare(case, report, reference)
            checked["reference_stdout_sha256"] = checked.pop("stdout_sha256")
            checked["cli_stdout_sha256"] = digest(raw)
            checked["missing_or_changed_refusals"] = source_controls(cli, case, raw, cwd)
            if case == "metered":
                checked["balanced_duplicate_rejected"] = duplicate_control(report, reference)
            results[case] = checked
        assert not list(Path(cwd).iterdir())
    return dict(cli_sha256=digest(cli.read_bytes()), reference_sha256=digest(original.read_bytes()),
                cases=results)


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 3:
        raise SystemExit("Use unoptimized Python with harmony and the G03.01 compose executable")
    binaries = (Path(arg).resolve(strict=True) for arg in sys.argv[1:])
    print(json.dumps(replay(*binaries), indent=2, allow_nan=False))
