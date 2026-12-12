"""Independent solution of the sealed discrete chain and CLI byte replay."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from time import perf_counter_ns

import mpmath as mp

ROOT = Path(__file__).resolve().parents[2]
ADAPTER = ROOT / "adapters/external/adapter.py"
CLOCK_MS = (0, 100, 250, 500, 1000, 2000)
METHOD = "external:scipy.integrate.solve_ivp"


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def sha(raw):
    return sha256(raw).hexdigest()


def packed(value):
    return (json.dumps(value, separators=(",", ":"), sort_keys=True, allow_nan=False)
            + "\n").encode("ascii")


def invoke(argv, raw):
    start = perf_counter_ns()
    run = subprocess.run(argv, cwd=ROOT, input=raw, capture_output=True, timeout=25)
    elapsed = perf_counter_ns() - start
    require(run.returncode == 0 and not run.stderr and run.stdout,
            (argv, run.returncode, run.stderr))
    return run.stdout, elapsed


def native(executable):
    rows = []
    hashes = []
    total = 0
    for ms in CLOCK_MS:
        out, wall = invoke([executable, "isomer", "500000", str(ms)], b"")
        total += wall
        data = json.loads(out)
        require(data["sample"]["elapsed_ms"] == ms and data["initial_product_ppm"] == 500000,
                "native clock")
        hashes.append(sha(out))
        rows.append(data["sample"]["concentration_mol_m3"])
    return rows, hashes, total


def analytical(profile, n):
    # The reflected discrete Laplacian has eigenvector cos((i+1/2) pi/n).
    # All values are independently computed, without time stepping.
    a = mp.pi / (2*n)
    diffusion = mp.mpf("0.01") if profile in ("diffusion", "coupled") else 0
    mode = mp.sin(a)/a/4 if profile != "exchange" else 0
    reaction = mp.mpf("0.2") if profile in ("exchange", "coupled") else 0
    lam = reaction + 4*diffusion*n*n*mp.sin(a)**2
    shape = [mode*mp.cos((2*i+1)*a) for i in range(n)]
    for ms in CLOCK_MS:
        t = mp.mpf(ms)/1000
        mean = (1 + mp.exp(-reaction*t))/4
        amplitude = mp.exp(-lam*t)
        p = [mean + v*amplitude for v in shape]
        yield p, [1-v for v in p]


def compare(request, artifact, native_pair):
    n, profile = request["cells"], request["profile"]
    require(artifact["request"] == request, "request")
    provenance = artifact["sha256"]
    for key in ("request", "settings", "environment", "result"):
        require(sha(packed(artifact[key])) == provenance[key], ("sha", key))
    require(provenance["adapter_lf"] == sha(ADAPTER.read_bytes().replace(b"\r\n", b"\n")), "code")
    cfg = artifact["settings"]
    require(cfg["engine"] == METHOD and cfg["method"] == "DOP853" and
            cfg["rtol"] == 1e-12 and cfg["atol_mol_m3"] == 1e-14 and
            cfg["clock_s"] == [x/1000 for x in CLOCK_MS] and cfg["boundary"] == "sealed" and
            cfg["length_m"] == cfg["section_m2"] == 1.0, "solver configuration")
    expected = (0.01 if profile in ("coupled", "diffusion") else 0.0,
                0.15 if profile in ("coupled", "exchange") else 0.0,
                0.05 if profile in ("coupled", "exchange") else 0.0,
                0.0 if profile == "exchange" else 0.25)
    require((cfg["diffusion_m2_s"], cfg["forward_per_s"], cfg["reverse_per_s"],
             cfg["amplitude_mol_m3"]) == expected, "model coefficients")
    decay = 4*expected[0]*n*n + expected[1] + expected[2]
    require(cfg["max_step_s"] == 1/max(0.5, decay), "step cap")
    rows = artifact["result"]["samples_mol_m3"]
    concentration = cell = inventory = native_error = mp.mpf(0)
    for k, (reported, independent) in enumerate(zip(rows, analytical(profile, n), strict=True)):
        for j, (field, exact) in enumerate(zip(reported, independent, strict=True)):
            for actual, ref in zip(field, exact, strict=True):
                require(type(actual) is float and 0 <= actual <= 1, "domain")
                concentration = max(concentration, abs(mp.mpf(actual)-ref))
                if profile == "exchange":
                    native_error = max(native_error, abs(mp.mpf(actual)-native_pair[k][j]))
        totals = [mp.mpf(p)+mp.mpf(q) for p, q in zip(*reported, strict=True)]
        cell = max(cell, max(abs(t-1) for t in totals))
        inventory = max(inventory, abs(mp.fsum(totals)/n-1))
    require(max(concentration, native_error) <= mp.mpf("1e-10"), ("trajectory", profile, n))
    require(max(cell, inventory) <= mp.mpf("1e-11"), ("balance", profile, n))
    return dict(peak_mol_m3=str(concentration), cell_error_mol_m3=str(cell),
                inventory_error_mol=str(inventory),
                native_error_mol_m3=str(native_error) if profile == "exchange" else None)


def audit(exe):
    start = perf_counter_ns()
    pair, hashes, native_ns = native(exe)
    runs = []
    sample = environment = None
    cli = [sys.executable, "-I", "-B", ADAPTER]
    for profile in ("static", "exchange", "diffusion", "coupled"):
        for n in (4, 8, 16, 32, 64):
            request = dict(format="harmony.external.column/1", profile=profile, cells=n,
                           units={"length": "m", "time": "s", "concentration": "mol/m3"})
            out, run_ns = invoke([*cli, "run"], packed(request))
            obj = json.loads(out)
            require(packed(obj) == out, "canonical JSON")
            replay, replay_ns = invoke([*cli, "replay"], out)
            require(replay == out, "replay")
            if environment is None:
                environment = obj["environment"]
            require(environment == obj["environment"], "changed environment")
            errors = compare(request, obj, pair)
            if (profile, n) == ("coupled", 16):
                sample = obj
                require(request == json.loads((ADAPTER.parent/"coupled.json").read_bytes()),
                        "published input")
            runs.append(dict(profile=profile, cells=n, errors=errors,
                             evaluations=obj["result"]["evaluations"], bytes=len(out),
                             run_ns=run_ns, replay_ns=replay_ns, sha256=sha(out),
                             request_sha256=obj["sha256"]["request"],
                             result_sha256=obj["sha256"]["result"]))
    return dict(cases=runs, total_ns=perf_counter_ns()-start,
                native=dict(exe_sha256=sha(exe.read_bytes()), samples=pair,
                            hashes=hashes, wall_ns=native_ns),
                mpmath=mp.__version__, decimal_digits=mp.mp.dps, sample=sample)


if __name__ == "__main__":
    with mp.workdps(90):
        print(json.dumps(audit(Path(sys.argv[1]).resolve()), sort_keys=True, allow_nan=False))
