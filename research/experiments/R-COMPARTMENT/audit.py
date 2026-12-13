"""Independent G08.01 check. Use unoptimized Python, mpmath and a trusted local binary."""
from copy import deepcopy
from functools import lru_cache
import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile

from mpmath import mp

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
PIN = "12c8243390436e55c6937bb137602bdc63d73ae78e67d5c2513976f7b9a3bd99"
TIMES = [0, 10, 15, 20, 30, 60]
GRIDS = [(1, 50), (8, 20), (16, 20), (32, 20), (32, 40)]
LABELS = ["initial_label", "entering_label"]


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def lf(path):
    return sha((ROOT / path).read_bytes().replace(b"\r\n", b"\n"))


def close(x, expected, limit):
    assert type(x) in (float, int) and math.isfinite(x), x
    error = abs(mp.mpf(x) - expected)
    assert error <= limit, (x, expected, error, limit)
    return float(error)


@lru_cache(maxsize=10)
@mp.workdps(60)
def matrix_oracle(n, frequency, swapped=False):
    """Power the discrete inventory map. No face loop, subprocess or Rust state."""
    # Columns are independent labels. Rows hold finite-volume means, cumulative
    # discharge and inflow (amol), then a dimensionless source switch.
    adv = mp.mpf(n) / (10 * frequency)
    dif = mp.mpf(n*n) / (1000 * frequency)
    op = mp.eye(n + 3)
    for i in range(n):
        op[i, i] = 1 - adv - (int(i > 0) + int(i < n-1))*dif
        if i:
            op[i, i-1] = adv + dif
        if i < n-1:
            op[i, i+1] = dif
    op[0, n+2] = adv
    op[n, n-1] = op[n+1, n+2] = mp.mpf(1) / (10 * frequency)
    state = mp.matrix(n + 3, 2)
    for i in range(n):
        state[i, int(swapped)] = 1
    state[n+2, int(not swapped)] = 1
    block = op ** (5 * frequency)
    rows = []
    for seconds in range(0, 61, 5):
        if seconds in TIMES:
            rows.append(state.copy())
        if seconds == 10:
            state[n+2, int(not swapped)] = 0
        state = block * state
    return rows


def chamber(case, n, frequency):
    assert (case["cells"], case["steps_per_s"]) == (n, frequency)
    truth = matrix_oracle(n, frequency)
    assert len(case["total_amol"]) == len(TIMES)
    max_cell = max_receipt = max_residual = 0.
    for j, name in enumerate(LABELS):
        output = case[name]
        assert 0 <= output["max_imbalance_amol"] <= 1e-8
        max_residual = max(max_residual, output["max_imbalance_amol"])
        for t, obs, independent in zip(TIMES, output["samples"], truth, strict=True):
            cells = obs["cells_umol_l"]
            assert obs["seconds"] == t and len(cells) == n and min(cells) >= 0
            mean = sum(independent[i, j] for i in range(n)) / n
            max_cell = max(max_cell, close(obs["mean_umol_l"], mean, 1e-11),
                           *(close(v, independent[i, j], 1e-11) for i, v in enumerate(cells)))
            max_receipt = max(max_receipt,
                              close(obs["inlet_amol"], independent[n+1, j], 1e-11),
                              close(obs["outlet_amol"], independent[n, j], 1e-11),
                              close(obs["stock_amol"], mean, 1e-11))
            available = (1-j) + obs["inlet_amol"]
            close(obs["stock_amol"] + obs["outlet_amol"], available,
                  1e-8*available if available else 1e-12)
    # Reassign the initial field and feed to the opposite identity channels.
    swapped = matrix_oracle(n, frequency, True)
    for i, total in enumerate(case["total_amol"]):
        alt = [sum(swapped[i][k, j] for k in range(n))/n for j in (0, 1)]
        close(total, sum(alt), 1e-11)
        for label, amount in zip(reversed(LABELS), alt, strict=True):
            close(case[label]["samples"][i]["stock_amol"], amount, 1e-11)
    assert abs(swapped[0][0, 0] - truth[0][0, 0]) == 1
    residue = case["entering_label"]["samples"][2]["stock_amol"]
    assert residue > 1e-6
    return dict(cells=n, steps_per_s=frequency, max_cell_error_umol_l=max_cell,
                max_receipt_error_amol=max_receipt, max_step_balance_amol=max_residual,
                entering_label_at_15_s_amol=residue,
                history=[dict(seconds=t, total_amol=case["total_amol"][i],
                              **{k: {p: v for p, v in case[k]["samples"][i].items()
                                     if p.endswith("_amol")} for k in LABELS}) for i, t in enumerate(TIMES)])


def resolution(cases):
    stirred = cases[0]
    errors = []
    for t, old, fresh in zip(TIMES, *(stirred[k]["samples"] for k in LABELS), strict=True):
        decay = mp.exp(-mp.mpf(t)/10)
        values = (decay, 1-decay if t <= 10 else mp.expm1(1)*decay)
        errors.extend(close(r["mean_umol_l"], v, .001) for r, v in zip((old, fresh), values, strict=True))
    mesh, time = [], []
    for label in LABELS:
        for x, y, z in zip(*(row[label]["samples"] for row in cases[2:]), strict=True):
            a, b, c = (r["cells_umol_l"] for r in (x, y, z))
            mesh.extend(abs(v - (b[2*i] + b[2*i+1])/2) for i, v in enumerate(a))
            time.extend(abs(u-v) for u, v in zip(b, c, strict=True))
    results = {}
    for key, actual, rounded, tolerance in (
        ("stirred_vs_analytical", max(errors), .0003682, .00000005),
        ("grid_32_to_16", max(mesh), .06422, .000005),
        ("half_step_32", max(time), .00708, .000005),
    ):
        results[key] = dict(max_delta_umol_l=actual, reference_umol_l=rounded,
                            matches_rounding=abs(actual-rounded) <= tolerance)
    return results


def closed(cases):
    assert len(cases) == 2
    total = mp.mpf("1e-18")
    tolerance = mp.mpf("2e-31")
    max_stock = max_rate = max_concentration = 0.
    for j, case in enumerate(cases):
        assert case["initial_nmol_l"] == [[1000, 0], [0, 500]][j]
        assert case["package"] == "knowledge:HARMONY/passive-interface/0.1.0"
        assert case["law_sha256_lf"] == lf("knowledge/packages/transport/src/law.rs")
        assert case["exchange_sha256_lf"] == lf("src/exchange.rs")
        assert case["parameters_sha256_lf"] == lf("knowledge/packages/transport/compartment.json")
        for t, row in zip(TIMES, case["readings"], strict=True):
            assert row["seconds"] == t
            initial = total * (1-j)
            a = total/3 + (initial-total/3) * mp.exp(-mp.mpf("0.015")*t)
            b = total - a
            moved = initial - a
            for key, expected in (("amounts_mol", [a, b]), ("receipts_mol", [-moved, moved]),
                                  ("marker_mol", [total, 0])):
                for v, target in zip(row[key], expected, strict=True):
                    max_stock = max(max_stock, close(v, target, tolerance))
            for key, target in (("pooled_mol", total), ("left_mol", a), ("transfer_mol", moved)):
                max_stock = max(max_stock, close(row[key], target, tolerance))
            for value, target in zip(row["concentrations_mol_m3"], [a*10**15, b*10**15/2], strict=True):
                max_concentration = max(max_concentration, close(value, target, 1e-16))
            max_rate = max(max_rate, close(row["rate_mol_s"], a/100 - b/200, 1e-33))
    rows = []
    for x, y in zip(*(c["readings"] for c in cases), strict=True):
        close(x["pooled_mol"], y["pooled_mol"], tolerance)
        rows.append(dict(seconds=x["seconds"], pooled_mol=[x["pooled_mol"], y["pooled_mol"]],
                         left_mol=[x["left_mol"], y["left_mol"]],
                         transfer_mol=[x["transfer_mol"], y["transfer_mol"]]))
    a, b = rows[-1]["left_mol"]
    assert abs(a-b) > 1e-19
    return dict(max_stock_error_mol=max_stock, max_concentration_error_mol_m3=max_concentration,
                max_rate_error_mol_s=max_rate, left_gap_at_60_s_mol=abs(a-b), history=rows)


@mp.workdps(60)
def check(doc):
    assert doc["format"] == "harmony.compartment/1" and doc["source_sha256_lf"] == PIN
    assert (doc["provenance"], doc["validity"], doc["calibration"]) == ("synthetic", "reference_only", "none")
    assert doc["times_s"] == TIMES
    runs = [chamber(x, *grid) for x, grid in zip(doc["open_chamber"], GRIDS, strict=True)]
    depth = []
    for sign, value in zip([1,-1], doc["depth_mean_products"], strict=True):
        profile = [.9*math.cos(2*math.pi*(i+.5)/128) for i in range(128)]
        close(math.fsum(1+sign*z for z in profile)/128, 1, 1e-13)
        mean = math.fsum((1+z)*(1+sign*z) for z in profile)/128
        close(value, mean, 1e-13)
        depth.append(value)
    sensitivity = resolution(doc["open_chamber"])
    assert all(c["matches_rounding"] for c in sensitivity.values()), sensitivity
    return dict(open_chamber=runs, resolution=sensitivity,
                closed_barrier=closed(doc["closed_barrier"]), depth_mean_products=depth)


def audit(binary):
    assert lf(HERE / "source.json") == PIN
    with tempfile.TemporaryDirectory() as work:
        def execute():
            r = subprocess.run([binary], cwd=work, capture_output=True, timeout=10, check=True)
            assert not r.stderr and not list(Path(work).iterdir())
            return r.stdout
        raw = execute()
        assert raw == execute()
    doc = json.loads(raw)
    result = check(doc)
    rejected = []
    for name in ("clock", "source", "outlet", "pooled", "cell", "calibration", "alignment"):
        altered = deepcopy(doc)
        row = altered["open_chamber"][1]["entering_label"]["samples"][2]
        if name == "clock":
            row["seconds"] += 1
        elif name == "source":
            altered["source_sha256_lf"] = "0"*64
        elif name == "outlet":
            row["outlet_amol"] *= 2
        elif name == "pooled":
            altered["closed_barrier"][1]["readings"][3]["pooled_mol"] += 1e-21
        elif name == "cell":
            row["cells_umol_l"][0] += .001
            row["cells_umol_l"][1] -= .001
        elif name == "alignment":
            altered["depth_mean_products"] = [1., 1.]
        else:
            altered["calibration"] = "measured"
        try:
            check(altered)
        except AssertionError:
            rejected.append(name)
        else:
            raise AssertionError(f"false acceptance of {name}")
    return dict(source_sha256_lf=PIN, stdout_sha256=sha(raw), rejected=rejected, **result)


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 2:
        raise SystemExit("Supply the local harmony-compartment binary to unoptimized Python")
    mp.dps = 60
    print(json.dumps(audit(Path(sys.argv[1]).resolve(strict=True)), indent=2))
