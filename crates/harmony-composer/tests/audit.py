"""Audit the fixed examples from the checkout root with a local compose executable."""
import csv
from decimal import Decimal as D, localcontext
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[3]
LIMIT = D("2e-12")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def run(binary, name, checkout, cwd, valid=True):
    p = subprocess.run([binary, name, checkout], cwd=cwd, capture_output=True, timeout=10)
    if valid:
        if p.returncode != 0 or p.stderr:
            raise ValueError((p.returncode, p.stderr))
    elif p.returncode != 2 or p.stdout or not p.stderr:
        raise ValueError("invalid input produced a result")
    return p.stdout


def verify(case, raw):
    report = json.loads(raw)
    thermal = case == "thermal"
    metered = case == "metered"
    target = "thermal" if thermal else "exchange"
    unit = "J" if thermal else "mol"
    assert report["case"] == case and report["unit"] == unit
    assert report["registry_input"] == target
    assert report["format"] == "harmony.composition-check/1"
    assert report["provenance"] == "synthetic" and report["frame"] == "laboratory"
    assert report["registry_endpoint_comparison"] is (not metered)
    lock = (ROOT / "registry/models.lock.json").read_bytes().replace(b"\r\n", b"\n")
    assert report["registry_lock_sha256_lf"] == digest(lock)
    assert report["prescribed_mol_per_s"] == (0.01 if metered else None)
    data = json.loads((ROOT / f"docs/spec/{target}.json").read_bytes())
    assert report["initial"] == [data["initial"][side] for side in ("a", "b")]
    assert report["rates_per_s"] == [data["rates_per_s"][key] for key in ("a_to_b", "b_to_a")]
    a, b = map(D, report["initial"])
    k, r = map(D, report["rates_per_s"])
    p = D(0.01) if metered else D(0)
    s = k + r
    with (ROOT / f"research/runs/{target}/trace.csv").open(newline="", encoding="utf-8") as src:
        archive = list(csv.reader(src))
    assert archive.pop(0) == ["seconds", "a_" + unit, "b_" + unit]
    assert len(archive) == len(report["samples"]) == 31
    maxima = {}

    def check(key, actual, reference):
        error = abs(D(actual) - reference)
        if not error.is_finite() or error > LIMIT:
            raise ArithmeticError((case, t, key, error))
        maxima[key] = max(maxima.get(key, D(0)), error)

    for t, row in enumerate(report["samples"]):
        assert row["seconds"] == t and len(row["stocks"]) == 2
        # Independently solve for B relative to the shifted equilibrium.
        if s:
            equilibrium = (k * (a + b) + p) / s
            final_b = equilibrium + (b - equilibrium) * (-s * t).exp()
        else:
            final_b = b + p * t
        expected = [a + b - final_b, final_b]
        x, y = row["stocks"]
        for actual, ref in zip(row["stocks"], expected):
            check(f"stock_{unit}", actual, ref)
        check(f"balance_{unit}", D(x) + D(y), a + b)
        check(f"reported_total_{unit}", row["total"], a + b)
        assert row["total"] == x + y
        check(f"reported_residual_{unit}", row["residual"], D(0))
        ledger = row["postings"]
        amounts = [("harmony.exchange/1", final_b - b - p * t)]
        if metered:
            amounts.append(("harmony.meter/1", p * t))
        assert len(ledger) == len(amounts)
        for entry, (law, amount) in zip(ledger, amounts):
            assert entry["law"] == law
            left, right = entry["changes"]
            assert left == -right
            check(f"{law.split('.')[1].split('/')[0]}_{unit}", right, amount)
        if not metered:
            assert D(archive[t][0]) == t
            for actual, ref in zip(row["stocks"], archive[t][1:]):
                check(f"archive_{unit}", actual, D(ref))
        if thermal:
            assert len(row["kelvin"]) == 2
            for value, u, capacity in zip(row["kelvin"], expected, [2, 6]):
                check("temperature_K", value, 300 + u / capacity)
        else:
            assert row["kelvin"] is None
    return {"samples": len(archive), "stdout_sha256": digest(raw),
            "max_absolute_errors": {key: f"{v:.12E}" if v else "0" for key, v in maxima.items()},
            "endpoint": report["samples"][-1]}


def main():
    if not __debug__ or len(sys.argv) != 2:
        raise SystemExit("use Python without -O and supply the local compose executable")
    binary = Path(sys.argv[1]).resolve(strict=True)
    results = {}
    with tempfile.TemporaryDirectory() as temp, localcontext() as ctx:
        ctx.prec = 80
        for case in ("exchange", "thermal", "metered"):
            raw = run(binary, case, ROOT, temp)
            assert raw == run(binary, case, ROOT, temp)
            results[case] = verify(case, raw)
        run(binary, "unknown", ROOT, temp, False)
        # Copy only the locally pinned registry paths, never commands from any artifact.
        lock = Path("registry/models.lock.json")
        sources = json.loads((ROOT / lock).read_bytes())["sources"]
        scratch = Path(temp)
        for path in [lock, *(Path(src["path"]) for src in sources)]:
            if path.anchor or ".." in path.parts or not (ROOT / path).resolve().is_relative_to(ROOT):
                raise ValueError("invalid source path")
            (scratch / path).parent.mkdir(parents=True, exist_ok=True)
            (scratch / path).write_bytes((ROOT / path).read_bytes())
        assert run(binary, "metered", scratch, temp) == raw
        changed = scratch / "docs/spec/exchange.json"
        changed.write_bytes(changed.read_bytes() + b" ")
        run(binary, "exchange", scratch, temp, False)
        run(binary, "metered", scratch, temp, False)
        assert digest(run(binary, "thermal", scratch, temp)) == results["thermal"]["stdout_sha256"]
        (scratch / lock).unlink()
        run(binary, "thermal", scratch, temp, False)
    print(json.dumps(results, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
