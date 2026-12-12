"""Independent references for the two frozen G03.02 input files. CPU only."""

import hashlib
import json
import math
import os
from pathlib import Path
from time import perf_counter

# Set these before importing a numerical backend.
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"

import mpmath as mp
import numpy as np
import scipy
from scipy.integrate import solve_ivp

ROOT = Path(__file__).resolve().parents[2]
MODELS = ROOT / "knowledge/models/networks"
PINS = {
    "pair": "9a8132236f50a55137f8048c3e1ead71329cc4c2f775b07355f28da04d3e4e11",
    "ramp": "fa5fd8176d73e7c1bbafaaea9aa4311a64233548c2f8ae4ecf82a2cf06fff634",
}
COLUMNS = ("a", "b", "c", "ab", "bc", "inflow")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def reference(case):
    path = MODELS / (case + ".json")
    if digest(path.read_bytes().replace(b"\r\n", b"\n")) != PINS[case]:
        raise ValueError(f"{case} changed since preregistration")
    ramp = case == "ramp"

    def derivative(t, y):
        a, b, c = y[:3]
        ab = 0.15 * a - 0.05 * b
        bc = 0.12 * b - 0.03 * c if ramp else 0.0
        feed = 0.01 + 0.001 * t if ramp else 0.0
        return [feed - ab, ab - bc, bc, ab, bc, feed]

    start = perf_counter()
    sol = solve_ivp(
        derivative,
        (0, 30),
        [1.0, 0.0, 0.0, 0.0, 0.0, 0.0],
        t_eval=np.arange(31),
        method="DOP853",
        rtol=1e-12,
        atol=1e-14,
    )
    scipy_seconds = perf_counter() - start
    if not sol.success or sol.y.shape != (6, 31) or not np.isfinite(sol.y).all():
        raise ValueError("incomplete ODE comparison")
    start = perf_counter()
    exact = []
    analytical_error = 0.0
    with mp.workdps(70):
        # Independent augmented dynamics of (A, B, C, t, 1). The two cumulative
        # edge transfers are reconstructed from stocks, never from the ODE solver.
        mat = mp.matrix(5)
        mat[0, 0], mat[0, 1] = mp.mpf("-0.15"), mp.mpf("0.05")
        mat[1, 0], mat[1, 1] = mp.mpf("0.15"), mp.mpf("-0.17" if ramp else "-0.05")
        if ramp:
            mat[0, 3], mat[0, 4] = mp.mpf("0.001"), mp.mpf("0.01")
            mat[1, 2] = mp.mpf("0.03")
            mat[2, 1], mat[2, 2] = mp.mpf("0.12"), mp.mpf("-0.03")
        mat[3, 4] = 1
        initial = mp.matrix([1, 0, 0, 0, 1])
        for t in range(31):
            a, b, c, clock, one = mp.expm(mat * t) * initial
            feed = mp.mpf("0.01") * t + mp.mpf("0.0005") * t * t if ramp else mp.mpf(0)
            if max(abs(a + b + c - 1 - feed), abs(clock - t), abs(one - 1)) > mp.mpf(
                "1e-60"
            ):
                raise ArithmeticError("matrix reference failed its internal checks")
            if not ramp:
                target = mp.mpf("0.25") + mp.mpf("0.75") * mp.exp(-mp.mpf("0.2") * t)
                analytical_error = max(
                    analytical_error,
                    float(max(abs(a - target), abs(b - 1 + target), abs(c))),
                )
            exact.append([float(x) for x in (a, b, c, 1 + feed - a, c, feed)])
    exp_seconds = perf_counter() - start
    error = np.max(np.abs(sol.y.T - np.array(exact)), axis=0)
    if (
        not math.isfinite(analytical_error)
        or analytical_error > 1e-11
        or not np.all(error <= 1e-11)
    ):
        raise ArithmeticError("independent references disagree")
    summary = {
        "input_sha256_lf": PINS[case],
        "evaluations": sol.nfev,
        "max_difference_mol": dict(zip(COLUMNS, error.tolist())),
        "pair_formula_error_mol": None if ramp else analytical_error,
        "endpoint_mol": exact[-1],
        "matrix_rows_sha256": digest(json.dumps(exact, separators=(",", ":")).encode()),
        "dop853_seconds": scipy_seconds,
        "matrix_seconds": exp_seconds,
    }
    return summary, exact, sol.y.T.tolist()


if __name__ == "__main__":
    print(
        json.dumps(
            {
                "versions": {
                    "numpy": np.__version__,
                    "scipy": scipy.__version__,
                    "mpmath": mp.__version__,
                },
                "cases": {name: reference(name)[0] for name in PINS},
            },
            indent=2,
        )
    )
