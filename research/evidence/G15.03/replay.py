"""Cross-check trace outputs with the original inventory, bindings and Decimal controls."""
import hashlib
import json
from decimal import Decimal as D, localcontext
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "research/seed-audit"))
from account import trace


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def load(name):
    return json.loads((ROOT / name).read_bytes())


def invoke(cli, case, root, *args, valid=True):
    run = subprocess.run([cli, "trace", case, "--root", root, *args], capture_output=True, timeout=10)
    if not valid:
        assert run.returncode == 2 and run.stderr and not run.stdout
        return None
    assert run.returncode == 0 and not run.stderr
    return run.stdout


def tamper(cli, case, raw, files):
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        for name, pin in files.items():
            dest = root / name
            assert dest.resolve().is_relative_to(root.resolve()) and not Path(name).anchor
            data = (ROOT / name).read_bytes().replace(b"\r\n", b"\n")
            assert digest(data) == pin
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
        assert invoke(cli, case, root) == raw
        for name in files:
            dest = root / name
            original = dest.read_bytes()
            dest.unlink()
            invoke(cli, case, root, valid=False)
            dest.write_bytes(original + b" ")
            invoke(cli, case, root, valid=False)
            dest.write_bytes(original)
    return 2 * len(files)


def replay(cli):
    registry = load("registry/generator-candidates.json")
    assert registry["admitted_providers"] == []
    diffusion = load("adapters/seed_g/examples/diffusion.json")
    constants = {v["id"]: D(v["value"]) for source in ("si", "codata")
                 for v in load("knowledge/constants/" + source + ".json")["values"]}
    expected = {
        "hartree": ["alpha", "c", "m_e"],
        "diffusion": sorted(diffusion["inputs"]) + diffusion["given"] + diffusion["assumptions"],
    }
    out = {}
    for case, goal in (("hartree", "E_h"), ("diffusion", "time"),
                       ("alpha-pair", "alpha_pair"), ("alpha-copy", "alpha_copy")):
        raw = invoke(cli, case, ROOT)
        assert raw == invoke(cli, case, ROOT, "--json")
        report = json.loads(raw)
        assert report["path"] == trace(registry["nodes"], goal)
        assert report["nodes"] == {i: registry["nodes"][i] for i in report["path"]["nodes"]}
        assert report["independent_prediction"] is False
        result = dict(stdout_sha256=digest(raw), status=report["status"],
                      source_refusals=tamper(cli, case, raw, report["files_sha256_lf"]))
        if case in expected:
            assert report["required"] == report["provided"] == expected[case]
            assert report["status"] == "derived" and report["missing"] == []
            value = D(report["result"]["value"])
            if case == "hartree":
                ref = constants["alpha"]**2 * constants["m_e"] * constants["c"]**2
                archived = load("research/evidence/G10.02/audit.json")["atomic"]["E_h"]
                assert ref == D(archived["value"])
                error = abs(value / ref - 1)
                discrepancy = abs(value / D(archived["reference"]) - 1)
                assert error <= D("2e-15") and discrepancy < D("5e-10")
                result.update(relative_error=str(error), printed_relative_difference=str(discrepancy))
            else:
                x = diffusion["inputs"]
                ref = D(x["rms_nm"]["value"])**2 / (2 * x["diffusivity_um2_per_s"]["value"] * 10**6)
                archived = load("research/evidence/G02.06/audit.json")["comparisons"]
                baseline, = [r for r in archived if r["model"] == "diffusion" and r["changed"] == "baseline"]
                assert ref == D("0.002") and abs(value - ref) <= D("1e-16")
                assert value == D(baseline["actual"]["seconds"])
                result.update(error_s=str(abs(value - ref)), graph_numbers=report["binding"]["graph_numerical_inputs"])
            for name in expected[case]:
                changed = json.loads(invoke(cli, case, ROOT, "--without", name))
                assert changed["missing"] == [name] and changed["status"] == "unresolved"
                assert changed["result"] is None and name not in changed["provided"]
                assert name not in changed["nodes"]
            result.update(omissions=expected[case], result=report["result"])
        else:
            assert report["status"] == "isolated" and report["result"] is None
            assert report["target_leakage"] and "alpha" in report["path"]["selection"]
            assert report["path"]["online"] == []
            result.update(selection=report["path"]["selection"], leakage=True)
        out[case] = result
    return {"cli_sha256": digest(cli.read_bytes()), "cases": out}


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 2:
        raise SystemExit("Use unoptimized Python with the harmony executable")
    with localcontext() as ctx:
        ctx.prec = 80
        print(json.dumps(replay(Path(sys.argv[1]).resolve(strict=True)), indent=2, allow_nan=False))
