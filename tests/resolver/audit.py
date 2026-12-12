"""Black-box audit of a trusted G02.05 executable. No commands from JSON."""
import argparse
from decimal import Decimal as D, localcontext
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
LOCK = "registry/models.lock.json"
PIN = "73b0b92090fbd767d6b7c10e107d228e8038a05dd8725f760b8d93f9dab02374"


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def source(name):
    return (ROOT / name).read_bytes().replace(b"\r\n", b"\n")


def invoke(exe, cwd, *args, status=0):
    proc = subprocess.run([exe, *args], cwd=cwd, capture_output=True, timeout=30)
    require(proc.returncode == status, (args, proc.returncode, proc.stderr))
    require(not (proc.stdout if status else proc.stderr), "unexpected second output stream")
    data = proc.stderr if status else proc.stdout
    report = json.loads(data)
    if status:
        require("error" in report and "values" not in report, "partial success")
    return report, sha(data)


def numerical(case, values):
    """Direct analytical references from the frozen protocols, independent of Rust."""
    measured = {item["name"]: D.from_float(item["value"]) for item in values}
    require(len(measured) == len(values), "duplicate quantity")
    if case == "hydrogen":
        me = D("9.1093837139e-31")
        mp = D("1.67262192595e-27")
        alpha = D("7.2973525643e-3")
        c = D("299792458")
        e = D("1.602176634e-19")
        mu = me * mp / (me + mp)
        energy = mu * c ** 2 * alpha ** 2 / 2
        expected = dict(m_e=me, m_p=mp, alpha=alpha, c=c, e=e, mu=mu,
                        level=-energy, level_ev=-energy / e, ionization=energy / e)
        require(expected.keys() == measured.keys(), "incomplete hydrogen calculation")
        error = max(abs(measured[k] / x - 1) for k, x in expected.items())
        require(error <= D("1e-13"), "hydrogen numerical discrepancy")
        return {"max_relative_error": str(error),
                "model_minus_reference_eV": str(measured["ionization"] - D("13.598434599702"))}
    decay = D(-6).exp()
    if case == "exchange":
        b = D("0.75") * (1 - decay)
        expected = {"a": 1 - b, "b": b}
        tolerance = D("1e-14")
    else:
        t1 = D("302.5") + D("7.5") * decay
        t2 = D("302.5") - D("2.5") * decay
        expected = dict(a=2 * (t1 - 300), b=6 * (t2 - 300), temperature_a=t1, temperature_b=t2,
                        rate_a=D("0.15"), rate_b=D("0.05"))
        tolerance = D("1e-12")
    require(expected.keys() == measured.keys(), "incomplete pair calculation")
    errors = {k: abs(measured[k] - v) for k, v in expected.items()}
    errors["balance"] = abs(measured["a"] + measured["b"] - expected["a"] - expected["b"])
    for k, error in errors.items():
        limit = D("1e-15") if k.startswith("rate_") else tolerance
        require(error <= limit, (k, error, limit))
    return {"absolute_errors": {k: str(v) for k, v in errors.items()}}


def audit(exe, scratch):
    raw = source(LOCK)
    require(sha(raw) == PIN, "registry differs from frozen control")
    lock = json.loads(raw)
    checkout = scratch / "clean checkout"
    names = [LOCK, *(entry["path"] for entry in lock["sources"])]
    for name in names:
        destination = checkout / name
        destination.parent.mkdir(exist_ok=True, parents=True)
        destination.write_bytes(source(name).replace(b"\n", b"\r\n"))
    results = {"lock_sha256_lf": PIN, "cases": {}}
    for case in ("thermal", "hydrogen", "exchange"):
        first, digest = invoke(exe, scratch, case, "--root", "clean checkout")
        _, repeated = invoke(exe, ROOT, case)
        require(digest == repeated and first["lock_sha256_lf"] == PIN, "non-deterministic plan")
        require(first["profile"] == "reference" and first["target"] == case, "wrong target")
        files = {f["path"]: f["sha256_lf"] for f in first["sources"]}
        require(all(sha(source(p)) == v for p, v in files.items()), "bad lineage digest")
        results["cases"][case] = {"stdout_sha256": digest, "verified_files": len(files),
                                  **numerical(case, first["values"])}
    for case, constraint, reason in [
        ("exchange", "unit=J", "unit=mol"), ("thermal", "unit=mol", "unit=J"),
        ("hydrogen", "uncertainty=joint", "uncertainty=central"),
        ("hydrogen", "calibration=CODATA-2018", "calibration=CODATA-2022"),
        ("exchange", "temperature=0", "unverified constraint"),
    ]:
        err, _ = invoke(exe, checkout, case, "--require", constraint, status=2)
        require(reason in json.dumps(err), (reason, err))
    results["constraint_refusals"] = 5
    for case, path in [("thermal", "examples/thermal/context.json"),
                       ("exchange", "src/exchange.rs"),
                       ("hydrogen", "knowledge/constants/codata.json"),
                       ("hydrogen", LOCK)]:
        file = checkout / path
        original = file.read_bytes()
        file.write_bytes(original + b" ")
        err, _ = invoke(exe, checkout, case, status=2)
        require("stale source " + path in err["error"], err)
        file.write_bytes(original)
    results["stale_refusals"] = 4
    # Cover the original false positive: both calculations succeeded without
    # the protocol, two independent review records and the run index.
    checks = 0
    for case in ("thermal", "exchange"):
        doc = json.loads(source(f"tests/knowledge/{case}.json"))
        required = [x["path"] for x in doc["source_refs"]] + doc["checks"]["evidence"]
        required.append(doc["implementation"]["path"])
        for name in required:
            require(name in names, f"undeclared prerequisite {name}")
            file = checkout / name
            original = file.read_bytes()
            file.write_bytes(original + b" ")
            err, _ = invoke(exe, checkout, case, status=2)
            require("stale source " + name in err["error"], err)
            file.rename(scratch / "held")
            err, _ = invoke(exe, checkout, case, status=2)
            require("missing source " + name in err["error"], err)
            (scratch / "held").rename(file)
            file.write_bytes(original)
            checks += 2
    results["pair_prerequisite_refusals"] = checks
    (checkout / "docs/spec/thermal.json").rename(checkout / "thermal-held.json")
    err, _ = invoke(exe, checkout, "thermal", status=2)
    require("missing source docs/spec/thermal.json" in err["error"], err)
    _, exchange = invoke(exe, checkout, "exchange")
    require(exchange == results["cases"]["exchange"]["stdout_sha256"], "unselected source read")
    results["missing_selected_refused"] = True
    results["unrelated_source_optional"] = True
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("executable", type=Path)
    exe = parser.parse_args().executable.resolve(strict=True)
    with tempfile.TemporaryDirectory(prefix="Harmony resolution ") as work, localcontext() as ctx:
        ctx.prec = 80
        print(json.dumps(audit(exe, Path(work)), indent=2))
