"""One reproducible comparison. Output includes any unresolved assignment."""

from collections import Counter
import copy
from hashlib import sha256
import json
from pathlib import Path
import platform
import subprocess
import sys
import tempfile
from time import perf_counter_ns

import mpmath
import numpy
import scipy

import direct
import oracle
from verify import assess, compare_references, require

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FLOW = {"exchange", "transport", "oscillator"}


def digest(raw):
    return sha256(raw).hexdigest()


def pinned():
    manifest = json.loads((HERE / "frozen.json").read_bytes())
    for name, expected in manifest.items():
        path = (ROOT / name).resolve()
        require(path.is_relative_to(ROOT), "nonlocal input pin")
        actual = digest(path.read_bytes().replace(b"\r\n", b"\n"))
        require(actual == expected, f"changed frozen input {name}")
    return manifest


def invoke(exe, args, folder, log):
    started = perf_counter_ns()
    run = subprocess.run([exe, *args], cwd=folder, capture_output=True, timeout=10)
    elapsed = perf_counter_ns() - started
    log.append(
        dict(
            args=args,
            cwd=folder.name,
            exit=run.returncode,
            wall_ns=elapsed,
            bytes=len(run.stdout),
            sha256=digest(run.stdout),
            stderr_sha256=digest(run.stderr),
            diagnostic=run.stderr.decode()[:160],
        )
    )
    require(len(run.stdout) <= 1_048_576, "output budget")
    return run


def controls(name, c, data, refs):
    results = []
    actions = ["unit", "work"]
    actions.append(
        dict(
            exchange="double transfer",
            transport="missing inflow",
            oscillator="reverse velocity",
            circuit="reverse source",
            queue="event order",
        )[c["family"]]
    )
    for action in actions:
        changed = copy.deepcopy(data)
        trace = changed["trace"]
        if action == "unit":
            trace["layout"]["state"][0][1] = "unknown"
        elif action == "work":
            trace["work"]["projections"] += 1
        elif action == "event order":
            trace["changes"][1:3] = reversed(trace["changes"][1:3])
        elif action == "reverse source":
            trace["samples"][0]["readings"]["values"][-1] *= -1
        else:
            state = trace["samples"][1]["state"]["real"]
            if action == "reverse velocity":
                state[1] *= -1
            elif action == "missing inflow":
                state[-1] = 0.0
            else:
                state[2] *= 2.0
        require(changed != data, f"unmodified negative control {action}")
        try:
            assess(name, c, 2, changed, *refs)
        except ValueError as exc:
            results.append({"fault": action, "caught": str(exc)})
        else:
            raise ValueError(f"undetected fault {action}")
    return results


def references(corpus, report):
    refs = {}
    for name, c in corpus.items():
        family = c["family"]
        record = report["cases"][name] = dict(
            family=family, status="reference_pending", levels=[]
        )
        try:
            start = perf_counter_ns()
            high = oracle.SOLVERS[family](c)
            record["oracle_ns"] = perf_counter_ns() - start
            start = perf_counter_ns()
            simple = direct.SOLVERS[family](c)
            record["direct_ns"] = perf_counter_ns() - start
            record["reference_errors"] = compare_references(c, high, simple)
            if name in ("arrive-first", "depart-first"):
                n, _, rejected, _ = high[0][-1]
                expected = (1, 0) if name == "depart-first" else (0, 1)
                require((n, rejected) == expected, "wrong development tie result")
            refs[name] = (high, simple)
            record["status"] = "references_agree"
        except (ValueError, KeyError, TypeError, ArithmeticError, IndexError) as exc:
            record.update(status="reference_failed", reason=str(exc))
    return refs


def refinement(family, levels):
    if family not in FLOW:
        return []
    keys = {"exchange": ["A", "B"], "transport": ["A", "B", "C"], "oscillator": ["x"]}[
        family
    ]
    peaks = [
        max(row["peak_errors"]["oracle"][k]["error"] for k in keys) for row in levels
    ]
    ratios = []
    for before, after in zip(peaks, peaks[1:]):
        if before > 1e-12:
            require(8 * after <= before, "insufficient refinement")
        ratios.append(before / after if after else None)
    return ratios


def evaluate(exe, corpus, refs, report, locations):
    runs = report["calls"]
    for name, c in corpus.items():
        record = report["cases"][name]
        levels = (0, 1, 2) if c["family"] in FLOW else (2,)
        failure = []
        for level in levels:
            try:
                calls = [
                    invoke(exe, [name, str(level)], loc, runs) for loc in locations
                ]
                require(
                    all(run.returncode == 0 and not run.stderr for run in calls),
                    "unsupported case",
                )
                require(
                    calls[0].stdout == calls[1].stdout, "different consumer outputs"
                )
                doc = json.loads(calls[0].stdout)
                metrics = assess(name, c, level, doc, *refs[name])
                record["levels"].append(metrics)
                if level == 2:
                    record["negative_controls"] = controls(name, c, doc, refs[name])
            except (
                ValueError,
                TypeError,
                ArithmeticError,
                IndexError,
                KeyError,
                subprocess.TimeoutExpired,
            ) as exc:
                failure.append({"level": level, "reason": str(exc)})
        if not failure:
            try:
                record["refinement"] = refinement(c["family"], record["levels"])
            except ValueError as exc:
                failure.append({"level": "comparison", "reason": str(exc)})
        record["failures"] = failure
        record["status"] = "failed" if failure else "passed"
    for args in (
        ["missing", "2"],
        ["pair-control", "3"],
        ["depart-first", "1"],
        [],
        ["loop-control", "2", "unexpected"],
    ):
        refusal = invoke(exe, args, locations[0], runs)
        if refusal.returncode != 2 or refusal.stdout or not refusal.stderr:
            report["cli_failures"].append(args)


def run(exe):
    started = perf_counter_ns()
    source = pinned()
    corpus = json.loads((HERE / "corpus.json").read_bytes())
    counts = Counter(c["family"] for c in corpus.values())
    require(
        counts
        == {"exchange": 2, "transport": 2, "oscillator": 2, "circuit": 2, "queue": 3},
        "changed denominator",
    )
    sizes = {
        name: len((ROOT / name).read_bytes().splitlines())
        for name in source
        if name.startswith("research/experiments/R-H1/")
        and name.endswith((".rs", ".py"))
    }
    report = dict(
        format="harmony.h1.audit/1",
        exe_sha256=digest(exe.read_bytes()),
        pins_sha256=digest((HERE / "frozen.json").read_bytes().replace(b"\r\n", b"\n")),
        source_lines=sizes,
        versions=dict(
            python=platform.python_version(),
            scipy=scipy.__version__,
            numpy=numpy.__version__,
            mpmath=mpmath.__version__,
        ),
        cases={},
        cli_failures=[],
        calls=[],
    )
    refs = references(corpus, report)
    if len(refs) == len(corpus):
        with tempfile.TemporaryDirectory() as folder:
            locations = [Path(folder) / name for name in ("alpha", "beta")]
            for loc in locations:
                loc.mkdir()
            evaluate(exe, corpus, refs, report, locations)
            require(
                all(not list(loc.iterdir()) for loc in locations),
                "consumer directory changed",
            )
    require(
        digest(exe.read_bytes()) == report["exe_sha256"],
        "binary changed during comparison",
    )
    report["families"] = {
        family: all(
            v["status"] == "passed"
            for v in report["cases"].values()
            if v["family"] == family
        )
        for family in counts
    }
    report["all_checks"] = (
        all(report["families"].values()) and not report["cli_failures"]
    )
    report["comparison_ns"] = perf_counter_ns() - started
    return report


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("supply the path to the release executable")
    print(
        json.dumps(
            run(Path(sys.argv[1]).resolve(strict=True)), sort_keys=True, allow_nan=False
        )
    )
