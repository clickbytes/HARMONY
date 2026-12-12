"""R-H1 comparison instrument. The references run before the first candidate call."""

import json
import math
from mpmath import mp


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def field_list(names, unit):
    return [[name, unit] for name in names.split()]


def definition(c, level):
    family = c["family"]
    if family in ("exchange", "transport"):
        hz = 8 << level
        chain = family == "transport"
        names = "A B C AB BC in" if chain else "A B AB"
        checks = (
            "balance_A balance_B balance_C boundary open"
            if chain
            else "balance_A balance_B closed"
        )
        state, readings = field_list(names, "mol"), [["total", "mol"]]
        relation = "in -> A <-> B <-> C" if chain else "A <-> B"
        residuals = [[f, 2e-12] for f in field_list(checks, "mol")]
        end, stride = 30 * hz, hz
    elif family == "oscillator":
        hz = 32 << level
        end, stride = 32 * hz, hz // 8
        relation = "mass <-> spring"
        state, readings = [["x", "m"], ["v", "m/s"]], [["energy", "J"]]
        residuals = [[["relative_energy_drift", "1"], 5e-6]]
    elif family == "circuit":
        hz, end, stride = 1, 0, 1
        relation = "source -> R1 -> R2 -> return"
        state = [["current", "A"]]
        readings = field_list("drop_1 drop_2", "V") + field_list(
            "power_1 power_2 source", "W"
        )
        residuals = [[["loop", "V"], 2e-12], [["signed_power", "W"], 2e-12]]
    elif family == "queue":
        hz, end, stride = 1000, c["end_ms"], 500
        relation = "arrival -> single slot -> departure"
        state, readings = (
            field_list("occupancy arrivals rejected departures", "count"),
            [],
        )
        residuals = [[["accounted", "count"], 0.0]]
    else:
        raise ValueError("unassigned family")
    layout = dict(
        relation=relation, state=state, observations=readings, checks=residuals
    )
    clock = dict(hz=hz, end=end, stride=stride)
    work = dict(
        derivative_calls=0 if family == "queue" else 4 * end,
        scalar_solves=int(family == "circuit"),
        transitions=len(c.get("actions", [])),
        projections=end // stride + 1,
    )
    return layout, clock, work


def balances(c, row, t):
    kind = c["family"]
    if kind == "exchange":
        x, y = [v / 1000 for v in c["initial_mmol"]]
        a, b, transfer, total = row
        require(min(a, b) >= 0 and abs(total - a - b) <= 2e-12, "invalid pair total")
        return [a + transfer - x, b - transfer - y, a + b - x - y]
    if kind == "transport":
        x, y, z = [v / 1000 for v in c["initial_mmol"]]
        a, b, d, ab, bc, added, total = row
        require(
            min(a, b, d) >= 0 and abs(total - a - b - d) <= 2e-12, "invalid chain total"
        )
        exact = (c["feed_umol_per_s"] * t + c["slope_umol_per_s2"] * t**2 / 2) / 1e6
        return [
            a - x - added + ab,
            b - y + bc - ab,
            d - z - bc,
            added - exact,
            a + b + d - x - y - z - exact,
        ]
    if kind == "oscillator":
        x, v, e = row
        m, k = c["mass_g"] / 1000, c["stiffness_n_per_m"]
        e0 = (k * c["position_mm"] ** 2 + m * c["speed_mm_per_s"] ** 2) / 2e6
        actual = (k * x**2 + m * v**2) / 2
        require(abs(e - actual) <= 2e-12, "inconsistent energy")
        return [actual / e0 - 1]
    if kind == "circuit":
        i, a, b, p, q, source = row
        require(p >= 0 and q >= 0 and source <= 0, "power sign")
        return [a + b - c["source_mv"] / 1000, p + q + source]
    n, arrivals, rejected, departed = row
    require(n in (0, 1) and min(row) >= 0, "queue capacity")
    return [arrivals - rejected - departed - n]


def phases(c, rows):
    omega = math.sqrt(c["stiffness_n_per_m"] * 1000 / c["mass_g"])
    angles = [math.atan2(-float(v) / omega, float(x)) for x, v, _ in rows]
    result = [0.0]
    for before, after in zip(angles, angles[1:]):
        result.append(result[-1] + math.remainder(after - before, math.tau))
    return result


def peaks(c, rows, expected, times):
    layout, _, _ = definition(c, 2)
    fields = layout["state"] + layout["observations"]
    if c["family"] == "oscillator":
        fields = fields + [["phase", "rad"]]
        rows = [r + [p] for r, p in zip(rows, phases(c, rows), strict=True)]
        expected = [r + [p] for r, p in zip(expected, phases(c, expected), strict=True)]
    result = {}
    for j, (name, unit) in enumerate(fields):
        errors = [abs(mp.mpf(a[j]) - b[j]) for a, b in zip(rows, expected, strict=True)]
        index = max(range(len(errors)), key=errors.__getitem__)
        result[name] = dict(error=float(errors[index]), unit=unit, at_s=times[index])
    return result


def schedule(c):
    _, clock, _ = definition(c, 2)
    return [tick / clock["hz"] for tick in range(0, clock["end"] + 1, clock["stride"])]


def compare_references(c, high, simple):
    times = schedule(c)
    require(len(high[0]) == len(simple[0]) == len(times), "reference schedule")
    require(high[1] == simple[1], "reference ordering")
    kind = c["family"]
    peak = peaks(c, simple[0], high[0], times)
    tolerance = {
        "exchange": 1e-11,
        "transport": 1e-11,
        "oscillator": 1e-10,
        "circuit": 2e-12,
        "queue": 0.0,
    }[kind]
    require(
        all(v["error"] <= tolerance for v in peak.values()), "reference disagreement"
    )
    if kind == "oscillator":
        omega = mp.sqrt(mp.mpf(c["stiffness_n_per_m"]) * 1000 / c["mass_g"])
        for path in (high, simple):
            require(
                all(
                    abs(angle - omega * t) <= tolerance
                    for angle, t in zip(phases(c, path[0]), times, strict=True)
                ),
                "phase oracle",
            )
    return peak


def exact(a, b):
    return json.dumps(a, sort_keys=True, allow_nan=False) == json.dumps(
        b, sort_keys=True, allow_nan=False
    )


def assess(name, c, level, doc, high, simple):
    layout, clock, work = definition(c, level)
    trace = doc["trace"]
    require(
        exact(
            doc,
            dict(
                id=name,
                format="harmony.h1/1",
                level=level,
                trace=trace,
                provenance="synthetic",
                clock_unit="s",
                frame="laboratory",
            ),
        ),
        "envelope",
    )
    require(exact(trace["layout"], layout), "semantic layout")
    require(exact(trace["clock"], clock), "clock")
    require(exact(trace["work"], work), "work")
    changes = [
        dict(event=dict(tick=t, priority=p, code=code), before=b, after=a)
        for t, p, code, b, a in high[1]
    ]
    require(exact(trace["changes"], changes), "event order or transition")
    kind = c["family"]
    is_count = kind == "queue"
    tag = "count" if is_count else "real"
    frames = trace["samples"]
    require(len(frames) == work["projections"], "missing observations")
    times = schedule(c)
    rows = []
    maxima = {}
    for j, sample in enumerate(frames):
        require(exact(sample["tick"], j * clock["stride"]), "time grid")
        require(set(sample["state"]) == {tag}, "storage type")
        state = sample["state"][tag]
        obs = sample["readings"]["values"]
        residuals = sample["readings"]["residuals"]
        require(
            len(state) == len(layout["state"])
            and len(obs) == len(layout["observations"]),
            "state or observation size",
        )
        row = state + obs
        require(
            all(
                type(x) is (int if is_count else float) and math.isfinite(x)
                for x in row
            ),
            "state type or finiteness",
        )
        require(
            all(type(x) is float and math.isfinite(x) for x in residuals),
            "residual type",
        )
        calculated = balances(c, row, times[j])
        for ((key, unit), limit), r, v in zip(
            layout["checks"], residuals, calculated, strict=True
        ):
            require(abs(r - v) <= 2e-12 and max(abs(r), abs(v)) <= limit, key)
            if key not in maxima or abs(v) > maxima[key]["absolute"]:
                maxima[key] = dict(absolute=abs(v), signed=v, unit=unit, at_s=times[j])
        rows.append(row)
    errors = {
        label: peaks(c, rows, target[0], times)
        for label, target in [("oracle", high), ("direct", simple)]
    }
    if level == 2:
        if kind == "oscillator":
            require(
                maxima["relative_energy_drift"]["absolute"] <= 4e-9,
                "finest energy drift",
            )
        for group in errors.values():
            for field, info in group.items():
                limit = {
                    "exchange": 5e-10,
                    "transport": 5e-10,
                    "queue": 0,
                    "circuit": 2e-12,
                    "oscillator": {
                        "x": 2e-8,
                        "v": 3e-8,
                        "energy": 1e-9,
                        "phase": 1e-7,
                    }.get(field),
                }[kind]
                require(info["error"] <= limit, f"accuracy of {field}")
    return dict(
        level=level,
        clock=clock,
        work=work,
        peak_errors=errors,
        balances=maxima,
        changes=changes,
        endpoint=rows[-1],
    )
