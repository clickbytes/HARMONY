"""Independent Kepler inversion, rotating triangles and BABE-driven DOP853."""

from hashlib import sha256
import importlib.util
import json
from math import isfinite, log, sin, tau
from pathlib import Path
import subprocess
import sys
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

ROOT = Path(__file__).resolve().parents[2]
PINS = {
    "research/benchmarks/gravity/protocol.md": "078f7d15dd8c0192d66eb334b167892b37b0decfd56cdeacb9ca9b76e38552c3",
    "knowledge/constants/si.json": "86b45aa14f0362d6dc1b872d59fc8b2dd212b3526b816de5a57c34aab068da19",
    "knowledge/models/gravity/Cargo.toml": "87b06c852bb148015d7308796dff505f0b52f0be9af9b22d1b87112613ca8ad3",
    "knowledge/models/gravity/Cargo.lock": "99ebde7cfff2f287937d6397a6d23dc8925900541081b883468bc4b680e05b27",
    "knowledge/models/gravity/src/lib.rs": "2da182552ad3046ddcdc766d52446f9256acc003c444a691101da83fe99c431e",
    "knowledge/models/gravity/src/main.rs": "203a23aff9834e94345e41aa14e60f112d5424663873d5d0527cba35033d8a68",
    "tests/orbits/_babe.py": "a60452578b6e1599ca97dcdc5c0c2080cb5742bcfa9fc58cedd17d6f16e600df",
}
T = np.linspace(0, 2 * tau, 257)
PERIOD = 50000 * tau
RATES = (512, 2048, 8192, 32768, 131072)


def partner():
    for key, pin in PINS.items():
        raw = (ROOT / key).read_bytes().replace(b"\r\n", b"\n")
        assert sha256(raw).hexdigest() == pin, key
    src = ROOT / "tests/orbits/_babe.py"
    raw = src.read_bytes().replace(b"\r\n", b"\n")
    assert (
        sha256(raw[raw.index(b"def contribute(") :]).hexdigest()
        == "c2455eb0cd895da21b1ed72ed1d679b860dc11eba70565b601619e1444e5af40"
    )
    spec = importlib.util.spec_from_file_location("babe", src)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.contribute


class View:
    def __init__(self, x, w):
        self.x = x.tolist()
        self.mass = w.tolist()
        self.support = [0.0] * len(w)

    def position(self, i):
        return (*self.x[i], 0.0)

    def __len__(self):
        return len(self.mass)


def force(fn, x, w):
    out = fn(View(x, w), dict(G=1, softening=0))
    assert out.work == len(w) * (len(w) - 1) and out.visits == 0
    return np.array(out.acceleration[:2]).T, out.potential_energy


def geometry(case):
    if case < 6:
        w = np.array([0.5, 0.5] if case < 3 else [0.875, 0.125])
        e = (0, 0.5, 0.75)[case % 3]
        angle = np.array(
            [brentq(lambda z: z - e * sin(z) - t, t - 1, t + 1, xtol=1e-14) for t in T]
        )
        c, s = np.cos(angle), np.sin(angle)
        b = np.sqrt(1 - e * e)
        rel = np.stack((c - e, b * s), axis=1)
        vel = np.stack((-s, b * c), axis=1) / (1 - e * c[:, None])
        factor = np.array([-w[1], w[0]])[None, :, None]
        return w, rel[:, None, :] * factor, vel[:, None, :] * factor
    w = np.array([1 / 3] * 3 if case == 6 else [0.5, 1 / 3, 1 / 6])
    # Complex multiplication rotates the entire figure.
    z = np.array([0, 1, np.exp(1j * tau / 6)])
    r = np.exp(1j * T[:, None]) * (z - w @ z)
    return w, np.stack((r.real, r.imag), axis=-1), np.stack((-r.imag, r.real), axis=-1)


def peak(q):
    return float(np.max(np.abs(q)))


def oracle(fn, w, x, v):
    def rhs(t, state):
        p, u = state.reshape(2, -1, 2)
        return np.stack((u, force(fn, p, w)[0])).ravel()

    sol = solve_ivp(
        rhs,
        (0, T[-1]),
        np.stack((x[0], v[0])).ravel(),
        method="DOP853",
        t_eval=T,
        max_step=0.04,
        rtol=2e-13,
        atol=2e-15,
    )
    assert sol.success and np.array_equal(sol.t, T)
    ax, av = sol.y.T.reshape(len(T), 2, len(w), 2).transpose(1, 0, 2, 3)
    err = max(peak(ax - x), peak(av - v))
    assert err < 2e-8, err
    return dict(rhs=sol.nfev, peak=err)


def finite(v):
    assert type(v) is float and isfinite(v)
    return v


def integer(i, k):
    assert type(i) is int and i == k


def vectors(obj, n):
    assert type(obj) is list and len(obj) == n
    for v in obj:
        assert type(v) is list and len(v) == 2
        for x in v:
            finite(x)
    return np.asarray(obj)


def header(row, case, n, w):
    assert type(row) is dict and set(row) == set(
        "case steps weight frames period_s peak_energy peak_angular peak_momentum peak_center pairs".split()
    )
    integer(row["case"], case)
    integer(row["steps"], n)
    integer(row["pairs"], (2 * n + 1) * len(w) * (len(w) - 1) // 2)
    assert type(row["frames"]) is list and len(row["frames"]) == 257
    assert row["weight"] == w.tolist()
    for val in row["weight"]:
        finite(val)
    assert 0.5 * PERIOD < finite(row["period_s"]) < 1.5 * PERIOD
    for key in ["energy", "angular", "momentum", "center"]:
        assert 0 <= finite(row["peak_" + key]) <= (1 if key == "energy" else 2e-9)


def sample(fn, frame, index, n, w):
    assert type(frame) is dict and set(frame) == set(
        "step x v acceleration potential energy angular".split()
    )
    integer(frame["step"], n * index // 128)
    x, v, a = [vectors(frame[k], len(w)) for k in ("x", "v", "acceleration")]
    force_ref, potential = force(fn, x, w)
    error = max(peak(force_ref - a), abs(potential - finite(frame["potential"])))
    assert error <= 2e-12
    e = potential + 0.5 * w @ (v**2).sum(axis=1)
    angular = w @ (x[:, 0] * v[:, 1] - x[:, 1] * v[:, 0])
    assert abs(e - finite(frame["energy"])) <= 2e-12
    assert abs(angular - finite(frame["angular"])) <= 2e-12
    return x, v, error


def analyze(fn, row, case, n, w, x, v):
    header(row, case, n, w)
    points = [sample(fn, f, i, n, w) for i, f in enumerate(row["frames"])]
    p, u, force_errors = map(np.asarray, zip(*points))
    assert max(peak(p[0] - x[0]), peak(u[0] - v[0])) < 1e-14
    assert (
        peak(w @ p) <= row["peak_center"] + 2e-13
        and peak(w @ u) <= row["peak_momentum"] + 2e-13
    )
    for field in ("energy", "angular"):
        values = np.array([s[field] for s in row["frames"]])
        assert peak(values / values[0] - 1) <= row["peak_" + field] + 2e-13
    dx = peak(p - x)
    dv = peak(u - v)
    dt = abs(row["period_s"] / PERIOD - 1)
    de = row["peak_energy"]
    tests = [dx <= 2e-5, dv <= 1e-4, dt <= 1e-5, de <= 1e-6]
    return dict(
        case=case,
        steps=n,
        pairs=row["pairs"],
        force=peak(force_errors),
        position=dx,
        velocity=dv,
        period_error=dt,
        period_s=row["period_s"],
        energy=de,
        angular=row["peak_angular"],
        momentum=row["peak_momentum"],
        center=row["peak_center"],
        passes=tests,
        qualified=all(tests),
    )


def controls(fn, row, case, n, w):
    refused = 0

    def reject(f, *args):
        nonlocal refused
        try:
            f(*args)
        except AssertionError:
            refused += 1
        else:
            raise ValueError("unrejected mutation")

    for k, value in [
        ("case", True),
        ("steps", n * 2),
        ("frames", row["frames"][:-1]),
        ("pairs", row["pairs"] + 1),
        ("peak_energy", float("nan")),
        ("period_s", 0.0),
        ("peak_angular", -0.1),
        ("unknown", None),
    ]:
        reject(header, dict(row, **{k: value}), case, n, w)
    for i in [0, 73, 256]:
        frame = row["frames"][i]
        for field in ["x", "v", "acceleration"]:
            copy = np.array(frame[field])
            copy[0, 0] += 0.01
            # At a special phase a velocity change could preserve one invariant.
            reject(sample, fn, dict(frame, **{field: copy.tolist()}), i, n, w)
        for k in ["energy", "angular", "potential", "step"]:
            reject(sample, fn, dict(frame, **{k: frame[k] + 1}), i, n, w)
    return refused


def unique(pairs):
    assert len(dict(pairs)) == len(pairs)
    return dict(pairs)


def main():
    if len(sys.argv) != 2 or not __debug__:
        raise SystemExit("use Python without -O and supply trusted executable")
    fn = partner()
    exe = Path(sys.argv[1]).resolve(strict=True)
    for extra in [[], ["--extra"], ["--grid", "--grid"], ["--grid", "-1"]]:
        invalid = subprocess.run([exe, *extra], capture_output=True, timeout=10)
        assert invalid.returncode == 2 and not invalid.stdout
    raw = subprocess.check_output([exe, "--grid"], timeout=30)
    assert raw == subprocess.check_output([exe, "--grid"], timeout=30)
    runs = json.loads(raw, object_pairs_hook=unique)
    assert type(runs) is list and len(runs) == 40
    result = []
    reference = []
    orders = []
    rejected = 0
    for case in range(8):
        w, x, v = geometry(case)
        reference.append(oracle(fn, w, x, v))
        for index, n in enumerate(RATES):
            row = runs[5 * case + index]
            result.append(analyze(fn, row, case, n, w, x, v))
            rejected += controls(fn, row, case, n, w)
        orders.append(log(result[-2]["position"] / result[-1]["position"], 4))
    out = dict(
        sha256=sha256(raw).hexdigest(),
        bytes=len(raw),
        reference=reference,
        orders=orders,
        convergence=all(1.8 <= o <= 2.2 for o in orders),
        finest=sum(r["qualified"] for r in result if r["steps"] == RATES[-1]),
        qualified=sum(r["qualified"] for r in result),
        frames=257 * len(runs),
        pairs=sum(r["pairs"] for r in result),
        mutations=rejected,
        cli_refusals=4,
        rows=result,
    )
    print(json.dumps(out, allow_nan=False))


if __name__ == "__main__":
    main()
