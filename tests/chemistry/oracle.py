"""Independent analytical solution and full-species numerical checks for two fixtures."""
from decimal import Decimal as D
from functools import lru_cache
import os
from pathlib import Path
import sys

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
sys.path.insert(0, str(Path(__file__).resolve().parents[2]/"tools"))

from constants import independent_inputs  # noqa: E402
from scipy.integrate import solve_ivp  # noqa: E402

CLOCK = (0, 1, 100, 500, 1000, 2000, 5000, 10000, 20000, 30000, 60000)
INPUTS = tuple(range(0, 1000001, 10000))+(1, 999999)
SUBSET = (0, 250000, 500000, 750000, 1000000)
EQUILIBRIUM = {"association": 500000, "isomer": 750000}


def require(ok, label):
    if not ok:
        raise ValueError(label)


def ideal():
    k, n = independent_inputs([("SI-2019", "k_B"), ("SI-2019", "N_A")])
    require((k.unit, n.unit) == ("J K^-1", "mol^-1"), "constant units")
    gas = k.magnitude*n.magnitude
    return gas, gas*D("298.15")


@lru_cache(maxsize=32)
def decay(case, ms):
    t = D(ms)/1000
    return (-t*(D(3)/8 if case == "association" else D(1)/5)).exp()


def concentrations(case, ppm, ms):
    p = D(ppm)/10**6
    factor = decay(case, ms)
    if case == "isomer":
        q = D("0.75")+(p-D("0.75"))*factor
        return [1-q, q]
    # The free concentration x has roots 1/2 and -1. Their ratio
    # (x-1/2)/(x+1) decays exponentially. Preserve the exact t=0 endpoints.
    if not ms:
        return [1-p, 1-p, p]
    ratio = (D("0.5")-p)/(2-p)*factor
    x = (D("0.5")+ratio)/(1-ratio)
    return [x, x, 1-x]


def rates(case, values):
    if case == "isomer":
        a, b = values
        return 3*a/20, b/20
    x, y, z = values
    return x*y/4, z/8


def ode(case):
    # Integrate each species independently of the scalar law used by Rust.
    # No reduction to a product fraction or enforcement of conserved totals.
    worst = D(0)
    evaluations = 0
    for ppm in SUBSET:
        initial = list(map(float, concentrations(case, ppm, 0)))

        def rhs(_, state):
            f, r = rates(case, state)
            return [r-f, r-f, f-r] if case == "association" else [r-f, f-r]

        solution = solve_ivp(rhs, (0, 60), initial, t_eval=[ms/1000 for ms in CLOCK],
                             method="DOP853", rtol=1e-12, atol=1e-14)
        require(solution.success and solution.y.shape == (len(initial), len(CLOCK)), "ODE solve")
        evaluations += solution.nfev
        for ms, actual in zip(CLOCK, solution.y.T, strict=True):
            reference = concentrations(case, ppm, ms)
            worst = max(worst, *(abs(D(float(value))-target)
                                for value, target in zip(actual, reference, strict=True)))
    require(worst <= D("1e-10"), ("ODE", case, worst))
    return dict(preparations=len(SUBSET), samples=len(SUBSET)*len(CLOCK),
                evaluations=evaluations, peak_mol_m3=str(worst))
