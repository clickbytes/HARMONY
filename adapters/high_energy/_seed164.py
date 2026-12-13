# SPDX-License-Identifier: CC0-1.0
# clickbytes/SEED d52415943c928275dd2272ad2275470bfbcd32da
# experiments/2026-12-07-iter164/short_distance.py, lines 19-27 and 31-57.
# Only math and NumPy are required. No upstream module imports or experiments.
import math

import numpy as np

MZ = 91.1876
C = (0.4244, 0.8345, 2.375, 8.49)  # Marquard et al. 2015, eq. 14 (coefficients of alpha_s^(6)(m_t))
Z3 = 1.2020569031595942
NF = 5
B0 = (11 - 2 * NF / 3) / 4
B1 = (102 - 38 * NF / 3) / 16
B2 = (2857 / 2 - 5033 * NF / 18 + 325 * NF ** 2 / 54) / 64
B3 = (149753 / 6 + 3564 * Z3 - (1078361 / 162 + 6508 * Z3 / 27) * NF + (50065 / 162 + 6472 * Z3 / 81) * NF ** 2
      + 1093 * NF ** 3 / 729) / 256


def alpha6(mu, as_mz, steps=200):
    """alpha_s at scale mu from alpha_s^(5)(M_Z): four-loop running with n_f = 5, continuous at mu (plan, section 3)."""
    a = np.asarray(as_mz, dtype=float) / math.pi
    mu = np.asarray(mu, dtype=float)
    h = (2 * np.log(mu) - 2 * math.log(MZ)) / steps  # in ln mu^2

    def f(x):
        return -(B0 * x ** 2 + B1 * x ** 3 + B2 * x ** 4 + B3 * x ** 5)

    for _ in range(steps):
        k1 = f(a); k2 = f(a + h / 2 * k1); k3 = f(a + h / 2 * k2); k4 = f(a + h * k3)
        a = a + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
    return a * math.pi


def series(a, n):
    return sum(C[k] * a ** (k + 1) for k in range(n))


def to_msbar(M, as_mz, n, a_fixed=None):
    """Solve M = m (1 + sum_{k<=n} c_k a(m)^k) for m = m_t(m_t)."""
    M = np.asarray(M, dtype=float)
    m = M / 1.06
    for _ in range(40):
        a = a_fixed if a_fixed is not None else alpha6(m, as_mz)
        m = M / (1 + series(a, n))
    return m
