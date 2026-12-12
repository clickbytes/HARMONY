"""Independent references. No candidate API, output or shared solver calls."""

from fractions import Fraction
import sched
from mpmath import mp

mp.dps = 80


def scaled(values):
    return [mp.mpf(x) / 1000 for x in values]


def exchange(c):
    a, b = scaled(c["initial_mmol"])
    f, r = scaled(c["rates_milli_per_s"])
    rows = []
    for t in range(31):
        moved = -(a * f - b * r) * mp.expm1(-(f + r) * t) / (f + r)
        rows.append([a - moved, b + moved, moved, a + b])
    return rows, []


def transport(c):
    a, b, d = scaled(c["initial_mmol"])
    f, r, g, s = scaled(c["rates_milli_per_s"])
    u = mp.mpf(c["feed_umol_per_s"]) / 10**6
    slope = mp.mpf(c["slope_umol_per_s2"]) / 10**6
    # Augmented state (A,B,C,physical time,one). Each application advances one second.
    propagate = mp.expm(
        mp.matrix(
            [
                [-f, r, 0, slope, u],
                [f, -r - g, s, 0, 0],
                [0, g, -s, 0, 0],
                [0, 0, 0, 0, 1],
                [0, 0, 0, 0, 0],
            ]
        )
    )
    x = mp.matrix([a, b, d, 0, 1])
    rows = []
    for t in range(31):
        amount = u * t + slope * t**2 / 2
        rows.append(
            [x[0], x[1], x[2], a + amount - x[0], x[2] - d, amount, a + b + d + amount]
        )
        x = propagate * x
    return rows, []


def oscillator(c):
    x, v, m = scaled([c["position_mm"], c["speed_mm_per_s"], c["mass_g"]])
    k = c["stiffness_n_per_m"]
    omega = mp.sqrt(k / m)
    e = (k * x**2 + m * v**2) / 2
    rows = []
    for j in range(257):
        cosine, sine = mp.cos_sin(omega * j / 8)
        rows.append([x * cosine + v / omega * sine, v * cosine - omega * x * sine, e])
    return rows, []


def circuit(c):
    v = Fraction(c["source_mv"], 1000)
    y1, y2 = (Fraction(1, r) for r in c["resistance_ohm"])
    junction = y1 * v / (y1 + y2)
    a, b = v - junction, junction
    values = [b * y2, a, b, a**2 * y1, b**2 * y2, -v * a * y1]
    return [[mp.mpf(x.numerator) / x.denominator for x in values]], []


def queue(c):
    now = 0

    def advance(delta):
        nonlocal now
        now += delta

    calendar = sched.scheduler(lambda: now, advance)
    occupied = []
    accepted, refused, finished, changes, rows = [], [], [], [], []

    def counts():
        return [
            len(occupied),
            len(accepted) + len(refused),
            len(refused),
            len(finished),
        ]

    def act(priority, code):
        before = counts()
        if code == -1:
            finished.append(occupied.pop())
        elif code == 1 and occupied:
            refused.append(now)
        elif code == 1:
            occupied.append(now)
            accepted.append(now)
        else:
            raise ValueError("unrecognized action")
        changes.append([now, priority, code, before, counts()])

    for tick, priority, code in c["actions"]:
        calendar.enterabs(tick, priority, act, (priority, code))
    after = max(item[1] for item in c["actions"]) + 1
    for tick in range(0, c["end_ms"] + 1, 500):
        calendar.enterabs(tick, after, lambda: rows.append(counts()))
    calendar.run()
    return rows, changes


SOLVERS = {
    "exchange": exchange,
    "transport": transport,
    "oscillator": oscillator,
    "circuit": circuit,
    "queue": queue,
}
