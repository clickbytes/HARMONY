"""Five direct, single-purpose baselines. No candidate code or candidate traces."""

import math
from scipy.integrate import solve_ivp


def exchange(c):
    a, b = [v / 1000 for v in c["initial_mmol"]]
    f, r = [v / 1000 for v in c["rates_milli_per_s"]]
    eq = (a + b) * r / (f + r)
    rows = []
    for t in range(31):
        x = eq + (a - eq) * math.exp(-(f + r) * t)
        rows.append([x, a + b - x, a - x, a + b])
    return rows, []


def transport(c):
    a, b, d = [v / 1000 for v in c["initial_mmol"]]
    f, r, g, s = [v / 1000 for v in c["rates_milli_per_s"]]

    def rates(t, x):
        ab = f * x[0] - r * x[1]
        bc = g * x[1] - s * x[2]
        feed = (c["feed_umol_per_s"] + t * c["slope_umol_per_s2"]) / 1e6
        return [feed - ab, ab - bc, bc, ab, bc, feed]

    path = solve_ivp(
        rates,
        (0, 30),
        [a, b, d, 0, 0, 0],
        t_eval=list(range(31)),
        method="DOP853",
        rtol=1e-12,
        atol=1e-14,
    )
    if not path.success:
        raise ArithmeticError(path.message)
    return [x + [sum(x[:3])] for x in path.y.T.tolist()], []


def oscillator(c):
    m, k = c["mass_g"] / 1000, c["stiffness_n_per_m"]
    initial = [c["position_mm"] / 1000, c["speed_mm_per_s"] / 1000]
    path = solve_ivp(
        lambda t, z: (z[1], -(k / m) * z[0]),
        (0, 32),
        initial,
        method="DOP853",
        t_eval=[j / 8 for j in range(257)],
        rtol=1e-12,
        atol=1e-14,
    )
    if not path.success:
        raise ArithmeticError(path.message)
    return [[x, v, (k * x**2 + m * v**2) / 2] for x, v in path.y.T.tolist()], []


def circuit(c):
    volts = c["source_mv"] / 1000
    a, b = c["resistance_ohm"]
    i = volts / (a + b)
    return [[i, i * a, i * b, i**2 * a, i**2 * b, -volts * i]], []


def queue(c):
    pending = sorted(c["actions"], reverse=True)
    n = arrived = rejected = departed = 0
    rows, changes = [], []
    for t in range(0, c["end_ms"] + 1, 500):
        while pending and pending[-1][0] <= t:
            tick, priority, code = pending.pop()
            before = [n, arrived, rejected, departed]
            if code == 1:
                arrived += 1
                rejected += n
                n = 1
            elif code == -1 and n == 1:
                departed += 1
                n = 0
            else:
                raise ValueError("invalid action or empty departure")
            changes.append(
                [tick, priority, code, before, [n, arrived, rejected, departed]]
            )
        rows.append([n, arrived, rejected, departed])
    return rows, changes


SOLVERS = {
    "exchange": exchange,
    "transport": transport,
    "oscillator": oscillator,
    "circuit": circuit,
    "queue": queue,
}
