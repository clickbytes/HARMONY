"""Replay a published provider forecast with an independent high-precision oracle."""

import argparse
import copy
from decimal import Decimal as D, localcontext
import hashlib
import json
import math
from pathlib import Path
import subprocess
import time

from mpmath import mp
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
CHECKPOINT = "3fc0929af2ad6d3c504a448cf48f877b1188b5d5"
FORECAST = "2f6a29db9f6eeebbddd0be96a73012a39efcc94d9b9a0ea686302bb19255beb4"
MODES = ["direct", "spectral", "moment", "pair", "lookup", "compensated"]
FIELDS = {"m": "mass_kg", "α": "alpha", "p": "proton_ratio", "R": "rydberg_per_m"}
PORTS = ["mα", "mR", "mp", "m", "m", "R"]
N = [1, 2, 4, 8]
TOL = D("2e-14")
GOAL = D("1e-8")
H = D("6.62607015e-34")
C = D(299792458)
A0 = D("7.2973525643e-3")
M0 = D("9.1093837139e-31")
P0 = D("2.79284734463")


def require(ok, where):
    if not ok:
        raise ValueError(where)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def content(path):
    return path.read_bytes().replace(b"\r\n", b"\n")


def trusted(data, expected):
    require(digest(data) == expected, "changed source")
    return data


def load():
    raw = content(HERE / "forecast.json")
    spec = json.loads(trusted(raw, FORECAST))
    sizes = {}
    for name, pin in spec["pins_lf"].items():
        sizes[name] = len(trusted(content(ROOT / name), pin))
    for path in [HERE / "forecast.json", HERE / "audit.py"]:
        sizes[path.relative_to(ROOT).as_posix()] = len(content(path))
    require(
        list(spec["routes"]) == MODES
        and spec["case_count"] == 65
        and spec["levels"] == N,
        "forecast",
    )
    locked = json.loads(content(ROOT / "registry/generator-candidates.json"))
    require(locked["admitted_providers"] == [], "no admission")
    for key, value in zip(
        ["m_e", "alpha", "tab_p", "c", "h"], [M0, A0, P0, C, H], strict=True
    ):
        require(D(locked["nodes"][key]["value"]) == value, key)
    require(D(spec["literal"]) == A0, "lookup")
    return spec, sizes


def inputs(i):
    m, a, p = M0, A0, P0
    kind = "nominal"
    ppm = 0
    if i >= 0:
        data = hashlib.sha256(
            f"HARMONY/G10.03/{CHECKPOINT}/{i}".encode("ascii")
        ).digest()
        j = [0, 1, 2, 0][i % 4]
        u = int.from_bytes(data[2 * j : 2 * j + 2], "big")
        ppm = (-1 if u % 2 else 1) * (100 + (u // 2) % 901)
        k = 1 + D(ppm) / 10**6
        kind = ["alpha", "moment", "mass", "null"][i % 4]
        if kind in ["alpha", "null"]:
            a *= k
        if kind == "null":
            m /= k * k
        if kind == "moment":
            p *= k
        if kind == "mass":
            m *= k
    return kind, ppm, {"m": m, "α": a, "p": p, "R": m * a * a * C / (2 * H)}


def route(name, fields):
    # The forecast text is never interpreted as executable code.
    if name == "direct":
        return fields["m"], fields["α"]
    if name == "spectral":
        return fields["m"], (2 * H * fields["R"] / (fields["m"] * C)).sqrt()
    if name == "lookup":
        return fields["m"], A0
    a = (6 + D(6) ** (D(1).exp() / 4**5)) ** 2
    if name == "moment":
        return fields["m"], 1 / (a * fields["p"])
    b = 8 - D(2) ** ((D(2) / 9) ** 7) / 5
    alpha = 1 / (b.sqrt() * a)
    if name == "pair":
        return fields["m"], alpha
    require(name == "compensated", "mode")
    return 2 * H * fields["R"] / (C * alpha**2), alpha


def truth(m, a):
    # Form the Rydberg scale first, then use E_n = -hcR/n^2.
    r = m * a * a * C / (2 * H)
    return [-H * C * r / n**2 for n in N] + [a / (4 * D(str(mp.pi)) * r)]


def cost(name, row):
    words = (row["m"] + " " + row["alpha"]).split()
    pending = 2
    for word in words:
        require(pending > 0, "extra token")
        if word in ["mul", "div", "add", "sub", "pow"]:
            pending += 1
        elif word != "sqrt":
            require(
                word in {*FIELDS, "c", "h", "Euler", "literal", *list("123456789")},
                "alphabet",
            )
            pending -= 1
    require(
        pending == 0 and set(words) & set(FIELDS) == set(PORTS[MODES.index(name)]),
        "program arity",
    )
    slots = len(PORTS[MODES.index(name)])
    program = 3 + 5 * len(words) + 64 * words.count("literal")
    selection = 64 * len(row["selection"])
    return dict(
        tokens=len(words),
        description_bits=program,
        history_root_bits=selection,
        case_bits=64 * slots,
        partial_total_bits=program + selection + 64 * slots * 65,
    )


def raw_request(name, case):
    return {name: {FIELDS[k]: float(case[k]) for k in PORTS[MODES.index(name)]}}


def run(binary, name, requests):
    cmd = [str(binary)]
    if name != "direct":
        cmd += ["--experiment", name]
    payload = json.dumps(requests, allow_nan=False).encode("ascii")
    start = time.perf_counter_ns()
    proc = subprocess.run(cmd, input=payload, capture_output=True, timeout=10)
    duration = time.perf_counter_ns() - start
    require(proc.returncode == 0 and not proc.stderr, name)
    return proc.stdout, duration


def unique(items):
    require(len(items) == len(dict(items)), "duplicates")
    return dict(items)


def parse(stream):
    data = json.loads(stream, object_pairs_hook=unique)
    require(type(data) is list and len(data) == 65, "row count")
    return data


def num(x):
    require(type(x) is float and math.isfinite(x) and x != 0, "invalid scalar")
    return D.from_float(x)


def check(row, name, forecast, case):
    kind, ppm, values = case
    require(
        type(row) is dict
        and set(row)
        == {
            "request",
            "experimental",
            "energy_encoded",
            "selection_inputs",
            "mass_kg",
            "alpha",
            "levels",
            "energies_j",
            "bohr_m",
        },
        "shape",
    )
    require(
        row["experimental"] is (name != "direct")
        and row["energy_encoded"] is (name in ["spectral", "compensated"])
        and row["energy_encoded"] is forecast["energy_encoded"],
        "profile",
    )
    selection = (
        []
        if name in MODES[:2]
        else (["alpha"] if name == "lookup" else ["alpha", "tab_p"])
    )
    require(row["selection_inputs"] == selection == forecast["selection"], "hidden fit")
    require(
        row["request"] == raw_request(name, values)
        and all(type(v) is float for v in row["request"][name].values()),
        "wrong input",
    )
    require(row["levels"] == N and all(type(n) is int for n in row["levels"]), "levels")
    require(
        type(row["energies_j"]) is list and len(row["energies_j"]) == len(N), "output"
    )
    observed = [num(x) for x in row["energies_j"]] + [num(row["bohr_m"])]
    m, a = route(name, {k: values[k] for k in PORTS[MODES.index(name)]})
    check_values = [num(row["mass_kg"]), num(row["alpha"])] + observed
    expected = [m, a] + truth(m, a)
    numeric = max(abs(x / y - 1) for x, y in zip(check_values, expected, strict=True))
    require(numeric <= TOL, "provider arithmetic")
    exact = truth(values["m"], values["α"])
    errs = [abs(x / y - 1) for x, y in zip(observed, exact, strict=True)]
    return dict(
        kind=kind,
        ppm=ppm,
        numeric=float(numeric),
        energy=float(max(errs[:-1])),
        radius=float(errs[-1]),
        levels_ok=max(errs[:-1]) <= GOAL,
        joint_ok=max(errs) <= GOAL,
    )


def ranks(rows):
    results = []
    for matrix, expected in [
        ([[1.0, 2.0]] * 4, 1),
        ([[1.0, 2.0]] * 4 + [[-1.0, -1.0]], 2),
    ]:
        u, s, vt = np.linalg.svd(matrix, full_matrices=True)
        measured = [int(np.sum(s > tol * s[0])) for tol in (1e-12, 1e-9, 1e-6)]
        require(measured == [expected] * 3, "rank")
        if expected == 1:
            require(
                abs(vt[-1] @ np.array([-2.0, 1.0]) / math.sqrt(5)) >= 1 - 1e-14, "null"
            )
        results.append(
            dict(
                singular_values=s.tolist(), ranks=measured, orthogonal_axes=vt.tolist()
            )
        )
    residuals = []
    for i, reading in enumerate(rows):
        kind, ppm, _ = inputs(i - 1)
        if kind == "null":
            k = 1 + ppm / 1e6
            residuals.extend(
                abs(v / w - 1)
                for v, w in zip(
                    reading["energies_j"], rows[0]["energies_j"], strict=True
                )
            )
            residuals.append(abs(reading["bohr_m"] / rows[0]["bohr_m"] - k))
    require(len(residuals) == 80 and max(residuals) <= float(TOL), "scaling")
    return dict(svd=results, scaling_residual=max(residuals))


def reject(fn, *args):
    try:
        fn(*args)
    except ValueError:
        return 1
    raise ValueError("control accepted")


def controls(rows, name, forecast, case):
    rejected = reject(parse, json.dumps(rows[:-1]))
    for field in rows[0]:
        bad = copy.deepcopy(rows[0])
        del bad[field]
        rejected += reject(check, bad, name, forecast, case)
    changes = [
        ("experimental", name == "direct"),
        ("energy_encoded", not forecast["energy_encoded"]),
        ("selection_inputs", ["hidden"]),
        ("levels", [True, 2, 4, 8]),
        ("mass_kg", False),
        ("bohr_m", rows[0]["bohr_m"] * 1.0000001),
        ("alpha", 0.0),
        ("request", {}),
        ("energies_j", [abs(v) for v in rows[0]["energies_j"]]),
    ]
    for k, value in changes:
        rejected += reject(check, {**rows[0], k: value}, name, forecast, case)
    return rejected


def evaluate(exe, timed):
    spec, sizes = load()
    modes = {}
    times = {}
    cases = [inputs(i) for i in range(-1, 64)]
    result = {
        "checkpoint": CHECKPOINT,
        "forecast_sha256": FORECAST,
        "bytes_lf": sizes,
        "modes": modes,
    }
    for name in MODES:
        f = spec["routes"][name]
        req = [raw_request(name, r[2]) for r in cases]
        stream, t1 = run(exe, name, req)
        replay, t2 = run(exe, name, req)
        require(replay == stream, "same build replay")
        times[name] = [t1, t2]
        rows = parse(stream)
        scores = [
            check(row, name, f, case) for row, case in zip(rows, cases, strict=True)
        ]
        if name == "direct":
            result["rank_test"] = ranks(rows)
            direct = stream, req
        else:
            require(run(exe, "direct", direct[1])[0] == direct[0], "default changed")
        passed = sum(x["joint_ok"] for x in scores)
        nrg = sum(x["levels_ok"] for x in scores)
        modes[name] = dict(
            cost=cost(name, f),
            stream_sha256=digest(stream),
            bytes=len(stream),
            peak={
                k: max(v[k] for v in scores) for k in ("numeric", "energy", "radius")
            },
            energy=nrg,
            joint=passed,
            forecast_matched=[nrg, passed] == [f["energy_passes"], f["joint_passes"]],
            rejections=controls(rows, name, f, cases[0]),
            scores=scores,
        )
    raw = content(HERE / "forecast.json")
    result["pin_controls"] = reject(
        trusted, raw.replace(b'"alpha"', b'"private"', 1), FORECAST
    )
    lock = content(ROOT / "registry/generator-candidates.json")
    result["pin_controls"] += reject(
        trusted,
        lock.replace(b'"alpha"', b'"hidden"', 1),
        spec["pins_lf"]["registry/generator-candidates.json"],
    )
    if timed:
        result["subprocess_ns"] = times
    return result


if __name__ == "__main__":
    cli = argparse.ArgumentParser(allow_abbrev=False)
    cli.add_argument("executable", type=Path)
    cli.add_argument("--timed", action="store_true")
    args = cli.parse_args()
    with localcontext() as ctx, mp.workdps(90):
        ctx.prec = 80
        print(
            json.dumps(
                evaluate(args.executable.resolve(strict=True), args.timed),
                allow_nan=False,
            )
        )
