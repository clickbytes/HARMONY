"""Run two offline consumers or audit a retained G01.04 pair without executing it."""

import argparse
import csv
from decimal import Decimal as D, localcontext
import hashlib
import io
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

from graph_plan import load_json, parse_json

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "research/runs"
LEGACY = ROOT / "research/evidence/G00.01/exchange.csv"
CASES = {"exchange": "mol", "thermal": "J"}
PINS = {
    "exchange": ("05fca20f1ecfd6aa184d367cdb30d451be01d6bd9c3b55e6d62ae7ec70d5727d",
                 "3d8b747ab81fe2af1d4a745aa5cb6016de93e1c84a0a4ae304a65a49a89f908b"),
    "thermal": ("301b19f7a0b17a4f6b36c3cc2fc49ec6446e47746eab62a919c289960f842e75",
                "11ad2380889b35b126ab5a20ee38619b93cfb86e3ef4e7d348cba8157c3a47bf"),
}
FILES = ("context.json", "scenario.json", "trace.csv", "run.json")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def source(path):
    return path.read_bytes().replace(b"\r\n", b"\n")


def inputs(name):
    pair = (source(ROOT / f"docs/spec/{name}.json"),
            source(ROOT / f"examples/{name}/context.json"))
    require(tuple(map(sha, pair)) == PINS[name], f"unreviewed {name} source change")
    return pair


def mapping(name, case, context):
    """Match the two fixed physical interpretations before comparing numbers."""
    require(case["id"] == context["id"] == name and case["unit"] == CASES[name],
            "incorrect identity or unit")
    require(context["provenance"] == case["provenance"] == "synthetic", "unsupported provenance")
    if name == "thermal":
        c1, c2 = map(D, context["heat_capacity_J_per_K"])
        g = D(str(context["conductance_W_per_K"]))
        t1, t2 = map(D, context["initial_K"])
        ref = D(context["reference_K"])
        require(ref == 300 and c1 > 0 and c2 > 0 and min(t1, t2) >= ref, "invalid reference")
        stocks = [c1 * (t1 - ref), c2 * (t2 - ref)]
        rates = [g / c1, g / c2]
    else:
        stocks = context["initial_mol"]
        rates = [D(str(context[k])) for k in ("forward_per_s", "reverse_per_s")]
    require(stocks == [case["initial"][k] for k in ("a", "b")], "initial stock mismatch")
    require(rates == [D(str(case["rates_per_s"][k])) for k in ("a_to_b", "b_to_a")],
            "rate mapping mismatch")


def read_trace(data, unit, legacy=False):
    rows = list(csv.reader(io.StringIO(data.decode("ascii")), strict=True))
    require(len(rows) == 32 and rows[0] == ["seconds", f"a_{unit}", f"b_{unit}"],
            "trace size, unit or header mismatch")
    result = []
    for second, row in enumerate(rows[1:]):
        require(len(row) == 3 and D(row[0]) == second, "invalid sample time")
        values = tuple(D(x) if legacy else D.from_float(float(x)) for x in row[1:])
        require(all(v.is_finite() and v >= 0 for v in values), "invalid stock")
        result.append(values)
    return result


def compare(amounts, energies, context):
    with localcontext() as precision:
        precision.prec = 80
        return _compare(amounts, energies, context)


def _compare(amounts, energies, context):
    old = source(LEGACY)
    require(sha(old) == "80da7583a31fd6a7a50695f0424309c9e067856102e0fee34a77e152b06114fe",
            "legacy reference changed")
    legacy = read_trace(old, "mol", legacy=True)
    c1, c2 = map(D, context["heat_capacity_J_per_K"])
    t1, t2 = map(D, context["initial_K"])
    ref = D(context["reference_K"])
    mean = (c1 * t1 + c2 * t2) / (c1 + c2)
    decay = D(str(context["conductance_W_per_K"])) * (1 / c1 + 1 / c2)
    peaks = {}

    def check(key, error, limit):
        require(abs(error) <= D(limit), f"{key} exceeds {limit} at {second} s")
        peaks[key] = max(peaks.get(key, D(0)), abs(error))

    require(len(amounts) == len(energies) == 31, "incomplete pair")
    for second, ((a, b), (u, v)) in enumerate(zip(amounts, energies)):
        expected = D("0.25") + D("0.75") * (-D("0.20") * second).exp()
        check("a_mol", a - expected, "1e-14")
        check("b_mol", b - (1 - expected), "1e-14")
        check("balance_mol", a + b - 1, "1e-14")
        for value, rounded in zip((a, b), legacy[second]):
            check("legacy_mol", value - rounded, "5.0001e-10")
        difference = (t1 - t2) * (-decay * second).exp()
        hot = mean + c2 * difference / (c1 + c2)
        cold = mean - c1 * difference / (c1 + c2)
        check("t1_K", ref + u / c1 - hot, "1e-12")
        check("t2_K", ref + v / c2 - cold, "1e-12")
        check("a_J", u - c1 * (hot - ref), "1e-12")
        check("b_J", v - c2 * (cold - ref), "1e-12")
        check("balance_J", u + v - 20, "1e-12")
        check("scale_J", u - 20 * a, "1e-12")
        check("scale_J", v - 20 * b, "1e-12")
    return {key: format(value, ".12E") for key, value in peaks.items()}


def audit(root):
    records, traces, contexts = {}, {}, {}
    for name, unit in CASES.items():
        path = root / name
        case, context, manifest = (load_json(path / file)
                                   for file in ("scenario.json", "context.json", "run.json"))
        mapping(name, case, context)
        contexts[name] = context
        files = {f: (path / f).read_bytes() for f in FILES}
        require((files["scenario.json"], files["context.json"]) == inputs(name),
                f"{name} source mismatch")
        hashes = {f: sha(data) for f, data in files.items()}
        for key, expected in {
            "format": "harmony.run/1-draft", "scenario_id": name, "unit": unit,
            "model": "closed_pair/1", "solver": "closed_pair/exact-f64-v1",
            "scenario_format": "harmony.scenario/1-draft", "randomness": "none",
            "status": "completed", "rows": 31, "last_valid_s": 30, "balance_unit": unit,
            "input_sha256": hashes["scenario.json"], "trace_sha256": hashes["trace.csv"],
        }.items():
            require(manifest[key] == expected, f"{name} invalid {key}")
        traces[name] = read_trace(files["trace.csv"], unit)
        residual = max(abs(float(a) + float(b) - (1 if name == "exchange" else 20))
                       for a, b in traces[name])
        require(residual == manifest["max_abs_balance_residual"], "incorrect balance summary")
        records[name] = {"run_id": manifest["run_id"], "binary_sha256": manifest["executable_sha256"],
                         "sha256": hashes, "bytes": sum(map(len, files.values()))}
    require(records["exchange"]["binary_sha256"] == records["thermal"]["binary_sha256"],
            "expected one build")
    require(records["exchange"]["run_id"] != records["thermal"]["run_id"], "duplicate run")
    peaks = compare(traces["exchange"], traces["thermal"], contexts["thermal"])
    return {"format": "harmony.consumer-pair/1", "task": "G01.04",
            "family": "closed_pair/1", "provenance": "synthetic", "runs": records,
            "rows_per_run": 31, "max_absolute_errors": peaks}


def check_archive(root):
    result = audit(root)
    require(result == load_json(root / "manifest-index.json"), "archive index mismatch")
    return result


def run(binary, destination):
    binary = binary.resolve(strict=True)
    expected_binary = sha(binary.read_bytes())
    with tempfile.TemporaryDirectory(prefix="harmony consumers ") as scratch:
        root = Path(scratch)
        for name in CASES:
            cwd = root / f"{name} consumer"
            cwd.mkdir()
            scenario, context = inputs(name)
            (cwd / "scenario.json").write_bytes(scenario)
            (cwd / "context.json").write_bytes(context)
            for args, status in [
                (["validate", "scenario.json"], "valid"),
                (["run", "scenario.json", "--out", "run"], "completed"),
                (["verify", "run", "--input", "scenario.json"], "verified"),
            ]:
                result = subprocess.run(["harmony", *args, "--json"], cwd=cwd,
                                        executable=str(binary), capture_output=True, timeout=30)
                require(result.returncode == 0, (args, result.stderr, result.stdout))
                require(parse_json(result.stdout)["status"] == status, "unexpected process status")
            require((cwd / "scenario.json").read_bytes() == scenario, "source modified")
            shutil.copyfile(cwd / "context.json", cwd / "run/context.json")
            (cwd / "run").rename(root / name)
        result = audit(root)
        require(result["runs"]["exchange"]["binary_sha256"] == expected_binary, "build drift")
        if destination:
            destination.mkdir(parents=True, exist_ok=False)
            for name in CASES:
                shutil.copytree(root / name, destination / name)
            with (destination / "manifest-index.json").open("x", encoding="utf-8", newline="\n") as out:
                json.dump(result, out, indent=2)
                out.write("\n")
            check_archive(destination)
        return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--binary", type=Path, help="trusted local CLI for two new runs")
    mode.add_argument("--archive", type=Path, default=ARCHIVE, help="offline arithmetic audit")
    parser.add_argument("--out", type=Path, help="new directory for --binary results")
    options = parser.parse_args()
    if options.out and not options.binary:
        parser.error("--out requires --binary")
    result = run(options.binary, options.out) if options.binary else check_archive(options.archive)
    print(json.dumps(result, indent=2))
