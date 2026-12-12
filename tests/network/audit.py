"""Compare a trusted local Rust executable with the G03.02 reference trajectories."""

import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
from time import perf_counter

from reference import MODELS, PINS, digest, reference
from jsonschema import Draft202012Validator

STEPS = (1, 2, 4, 8, 16, 32)
MATRIX = [[-1, 0], [1, -1], [0, 1]]
LIMIT = 2e-12


def check_run(doc, case, steps, exact, scipy, source):
    assert doc["format"] == "harmony.network-comparison/1"
    assert doc["method"] == "classical-rk4/1"
    assert doc["unit"] == "mol" and doc["frame"] == "laboratory"
    assert doc["provenance"] == "synthetic"
    assert doc["internal_incidence"] == MATRIX and doc["input_sha256"] == digest(source)
    run = doc["trajectory"]
    assert run["id"] == case and run["model"] == "linear_transport_3/1"
    assert run["steps_per_second"] == steps
    assert run["evaluations"] == 4 * steps * 30 and len(run["samples"]) == 31
    maxima = {}
    points = []

    def update(key, error):
        assert math.isfinite(error)
        maxima[key] = max(maxima.get(key, 0.0), abs(error))

    for t, row in enumerate(run["samples"]):
        assert row["seconds"] == t
        a, b, c = row["stock_mol"]
        ab, bc = row["transfer_mol"]
        feed = row["inflow_mol"]
        expected_feed = 0.01 * t + 0.0005 * t * t if case == "ramp" else 0.0
        assert min(a, b, c, feed) >= 0.0
        update("inflow", feed - expected_feed)
        update("total", math.fsum([a, b, c, -1, -expected_feed]))
        update("reported_total", row["total_mol"] - 1 - expected_feed)
        update("reported_residual", row["residual_mol"])
        for error in (a - 1 - feed + ab, b - ab + bc, c - bc):
            update("component_balance", error)
        for label, rows in (("matrix", exact), ("scipy", scipy)):
            for idx, value in enumerate((a, b, c, ab, bc, feed)):
                field = "stock" if idx < 3 else ("transfer" if idx < 5 else "input")
                update(label + "_" + field, value - rows[t][idx])
        if case == "pair":
            expected_a = 0.25 + 0.75 * math.exp(-0.2 * t)
            for error in (a - expected_a, b - (1 - expected_a), c):
                update("pair_formula", error)
        points.append([a, b, c, ab, bc, feed])
    for key in (
        "inflow",
        "total",
        "reported_total",
        "reported_residual",
        "component_balance",
        "matrix_input",
        "scipy_input",
    ):
        assert maxima[key] <= LIMIT, (case, steps, key, maxima)
    if steps == STEPS[-1]:
        assert max(maxima.values()) <= 5e-10, (case, steps, maxima)
    return {
        "steps_per_s": steps,
        "evaluations": run["evaluations"],
        "max_error_mol": maxima,
        "points": points,
    }


def audit_case(binary, case, validator, cwd):
    ref, exact, scipy = reference(case)
    path = MODELS / (case + ".json")
    source = path.read_bytes()
    validator.validate(json.loads(source))
    runs = []
    previous = None
    for steps in STEPS:
        start = perf_counter()
        p = subprocess.run(
            [binary, path, str(steps)], timeout=15, capture_output=True, cwd=cwd
        )
        elapsed = perf_counter() - start
        if p.returncode or p.stderr:
            raise RuntimeError((case, steps, p.stderr))
        repeat = subprocess.run(
            [binary, path, str(steps)],
            timeout=15,
            capture_output=True,
            check=True,
            cwd=cwd,
        )
        assert not repeat.stderr and repeat.stdout == p.stdout
        run = check_run(json.loads(p.stdout), case, steps, exact, scipy, source)
        error = run["max_error_mol"]["matrix_stock"]
        if previous is not None and previous > 1e-12:
            assert error <= previous / 8, (case, steps, previous, error)
        previous = error
        run.update(stdout_sha256=digest(p.stdout), process_seconds=elapsed)
        runs.append(run)
    return {"reference": ref, "matrix_points": exact, "runs": runs}


def negative(binary, cwd):
    raw = (MODELS / "ramp.json").read_text(encoding="utf-8")
    path = Path(cwd) / "bad.json"
    cases = [
        (raw.replace("0.15", token, 1), "8")
        for token in ("1e-500", '0.15, "a_to_b": 0.2', "-0.1", "1e500")
    ]
    cases.extend(
        [
            (raw.replace('"mol"', '"J"'), "8"),
            (raw, "0"),
            (raw, "3"),
            (raw, "64"),
            (raw.replace("0.001", "-0.001"), "16"),
            (" " * 65537, "8"),
        ]
    )
    for text, step in cases:
        path.write_text(text, encoding="utf-8")
        p = subprocess.run(
            [binary, path, step], timeout=10, capture_output=True, cwd=cwd
        )
        if p.returncode != 2 or not p.stderr or p.stdout:
            raise AssertionError((step, p.returncode, p.stdout[:150]))
    return len(cases)


def main():
    if not __debug__ or len(sys.argv) != 2:
        raise SystemExit(
            "use Python without -O and supply the harmony-network executable"
        )
    binary = Path(sys.argv[1]).resolve(strict=True)
    schema = json.loads((MODELS / "network.schema.json").read_bytes())
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema)
    with tempfile.TemporaryDirectory() as work:
        cases = {case: audit_case(binary, case, validator, work) for case in PINS}
        rejected = negative(binary, work)
    print(
        json.dumps(
            {
                "format": "harmony.network-audit/1",
                "binary_sha256": digest(binary.read_bytes()),
                "negative_cli_controls": rejected,
                "columns": ["A", "B", "C", "AB", "BC", "inflow"],
                "cases": cases,
            },
            separators=(",", ":"),
            allow_nan=False,
        )
    )


if __name__ == "__main__":
    main()
