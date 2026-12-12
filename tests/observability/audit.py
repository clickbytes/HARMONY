"""Independent, standard-library checks of both public histories and the reviewer view."""

from decimal import Decimal as D, getcontext, ROUND_HALF_EVEN
from pathlib import Path
import hashlib
import json
import subprocess
import sys

getcontext().prec = 80
ROOT = Path(__file__).resolve().parents[2]
FIXTURE = json.loads((ROOT / "knowledge/models/networks/pair.json").read_bytes())
STARTS = {"left": D(1), "right": D(0), "mixed": D("0.5")}
TOL = D("1e-14")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def exact(initial, seconds):
    survival = (-D(seconds) / 5).exp()
    a = D("0.25") + (initial - D("0.25")) * survival
    return (a, 1 - a, D(0))


def history(initial, policy, clock):
    rows = []
    for t in range(0, 31, 5):
        if clock < t + 2:
            continue
        row = {"sampled_s": t, "available_s": t + 2, "total_umol": 1_000_000}
        if t and policy == "with-a":
            row["a_umol"] = int(
                (exact(initial, t)[0] * 10**6).to_integral_value(
                    rounding=ROUND_HALF_EVEN
                )
            )
        rows.append(row)
    return {
        "format": "harmony.observation/1",
        "policy": policy.replace("-", "_"),
        "decision_s": clock,
        "readings": rows,
    }


def invoke(exe, args, data=None, accept=True):
    run = subprocess.run(
        [exe, *args], input=data, cwd=ROOT, capture_output=True, timeout=10
    )
    if accept:
        assert run.returncode == 0 and not run.stderr, (args, run.stderr)
    else:
        assert (
            run.returncode == 2
            and not run.stdout
            and run.stderr.strip() == b"observation unavailable"
        ), args
    return run.stdout


def unique(pairs):
    out = dict(pairs)
    assert len(out) == len(pairs)
    return out


def public(exe):
    outputs = {}
    digest = hashlib.sha256()
    for name, initial in STARTS.items():
        doc = FIXTURE | {
            "id": "private-" + name,
            "initial": [float(initial), float(1 - initial), 0],
        }
        raw = json.dumps(doc).encode()
        for policy in ("total", "with-a"):
            for clock in range(33):
                message = invoke(exe, [policy, str(clock)], raw)
                expected = history(initial, policy, clock)
                visible = json.loads(message, object_pairs_hook=unique)
                assert visible == expected, (name, policy, clock)
                assert all(
                    isinstance(value, int) and not isinstance(value, bool)
                    for row in visible["readings"]
                    for value in row.values()
                )
                outputs[name, policy, clock] = message
                digest.update(message)
    for clock in range(33):
        for policy in ("total", "with-a"):
            groups = {outputs[name, policy, clock] for name in STARTS}
            assert len(groups) == (3 if clock >= 7 and policy == "with-a" else 1)
    # Private naming, JSON whitespace and key order cannot change a released message.
    for policy in ("total", "with-a"):
        assert (
            invoke(
                exe,
                [policy, "32"],
                json.dumps(FIXTURE, sort_keys=True, indent=2).encode(),
            )
            == outputs["left", policy, 32]
        )
    valid = json.dumps(FIXTURE).encode()
    rejected = [
        [],
        ["total"],
        ["with-a", "33"],
        ["with-a", "-1"],
        ["total", "09"],
        ["total", "+7"],
        ["total", "5.0"],
        ["total", "1", "extra"],
        ["full", "32"],
        ["with_a", "7"],
        ["total", "2\n"],
    ]
    for args in rejected:
        invoke(exe, args, valid, False)
    invalid = [
        b"",
        b"\xff",
        b"[]",
        b"{}",
        valid + b"{}",
        b" " * 65537,
        valid.replace(b'"mol"', b'"J"'),
        b'{"id":"private",' + valid[1:],
        json.dumps(FIXTURE | {"policy": "with-a"}).encode(),
        json.dumps(FIXTURE | {"initial": [1, -1, 0]}).encode(),
    ]
    for raw in invalid:
        invoke(exe, ["total", "32"], raw, False)
    return {
        "histories": len(outputs),
        "invariant_rewrites": 2,
        "refusals": len(rejected) + len(invalid),
        "histories_sha256": digest.hexdigest(),
        "at_6s": json.loads(outputs["left", "with-a", 6]),
        "at_7s_umol": {
            n: json.loads(outputs[n, "with-a", 7])["readings"][-1]["a_umol"]
            for n in STARTS
        },
        "reviewer_traces": {
            n: json.loads(outputs[n, "with-a", 32])["readings"] for n in STARTS
        },
    }


def covariance(report):
    assert report["standard_inputs_mol"] == [0.003, 0.004]
    sx, sy = D(".003"), D(".004")
    alpha = exact(D(1), 5)[0]
    beta = exact(D(0), 5)[0]
    for x, y in zip(report["a_weights_at_5s"], [alpha, beta], strict=True):
        assert abs(D(x) - y) <= TOL
    table = report["covariance"]
    assert [entry["rho"] for entry in table] == [-1, -0.5, 0, 0.5, 1, None]
    errors = []
    for entry in table:
        for field, (u, v) in [("total", (1, 1)), ("a_at_5s", (alpha, beta))]:
            result = entry[field]
            if entry["rho"] is None:
                assert result == {"status": "missing_correlation"}
                continue
            assert (
                set(result) == {"status", "standard_mol"}
                and result["status"] == "known"
            )
            expected = (
                (u * sx) ** 2 + (v * sy) ** 2 + 2 * u * v * D(entry["rho"]) * sx * sy
            ).sqrt()
            errors.append(abs(expected - D(result["standard_mol"])))
    assert max(errors) <= TOL
    return {
        "max_covariance_propagation_error_mol": float(max(errors)),
        "covariance": table,
    }


def assess(exe):
    data = invoke(exe, [])
    report = json.loads(data, object_pairs_hook=unique)
    assert (
        report["audience"] == "reviewer_only"
        and report["format"] == "harmony.observation-review/1"
    )
    assert report["lock_sha256_lf"] == sha(
        (ROOT / "registry/models.lock.json").read_bytes().replace(b"\r\n", b"\n")
    )
    assert [item["case"] for item in report["cases"]] == list(STARTS)
    peak = balance = D(0)
    for item in report["cases"]:
        initial = STARTS[item["case"]]
        assert len(item["states_mol"]) == 31
        for t, values in enumerate(item["states_mol"]):
            observed = list(map(D, values))
            peak = max(
                peak,
                *(abs(x - y) for x, y in zip(observed, exact(initial, t), strict=True)),
            )
            balance = max(balance, abs(sum(observed) - 1))
        for kind, cut in [("linear", D(0)), ("nonlinear", D(".6"))]:
            assert abs(D(item[kind]["pool_first_mol"]) - (1 - cut)) <= TOL
            individual = sum(max(D(0), x - cut) for x in exact(initial, 0))
            assert abs(D(item[kind]["threshold_first_mol"]) - individual) <= TOL
    assert (
        peak <= D("5e-10")
        and balance <= D("2e-12")
        and D(report["max_balance_mol"]) <= D("2e-12")
    )
    for item, pair in zip(report["comparisons"], [[0, 1], [0, 2], [1, 2]], strict=True):
        assert item == {
            "pair": pair,
            "total": {"result": "indistinguishable"},
            "with_a": {"result": "distinct", "first_available_s": 7},
        }
    locked = list(map(D, report["resolver_endpoint_mol"]))
    endpoint = report["cases"][0]["states_mol"][-1][:2]
    analytic_error = max(
        abs(x - y) for x, y in zip(locked, exact(D(1), 30)[:2], strict=True)
    )
    network_error = max(abs(x - D(y)) for x, y in zip(locked, endpoint, strict=True))
    assert analytic_error <= TOL and network_error <= D("5e-10")
    breakdown = report["decomposition"]
    assert set(breakdown) == {
        "numerical",
        "parameter",
        "measurement",
        "model_form",
        "boundary",
    }
    assert (
        abs(D(breakdown["numerical"]["max_sampled_stock_difference_mol"]) - peak) <= TOL
    )
    assert (
        breakdown["model_form"] == "unassessed"
        and breakdown["boundary"] == "fixed_zero_inflow_by_assumption"
    )
    assert breakdown["parameter"] == {"status": "missing_correlation"}
    assert breakdown["measurement"] == {
        "ideal_rounding_half_width_mol": 5e-7,
        "noise": "none_simulated",
    }
    return {
        "assessor_sha256": sha(data),
        "stock_error_mol": float(peak),
        "balance_error_mol": float(balance),
        "analytic_vs_locked_mol": float(analytic_error),
        "network_vs_locked_mol": float(network_error),
        "decomposition": breakdown,
        **covariance(report),
    }


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 3:
        raise SystemExit(
            "use Python without -O and supply harmony-observe and the assess example"
        )
    print(
        json.dumps(
            {
                "audience": "reviewer_only",
                **public(Path(sys.argv[1]).resolve(strict=True)),
                **assess(Path(sys.argv[2]).resolve(strict=True)),
            },
            indent=2,
        )
    )
