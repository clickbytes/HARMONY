"""Independent spectral, Bloch-vector and modified-frequency checks of G10.01."""

import copy
import hashlib
import itertools
import json
import math
from pathlib import Path
import subprocess
import sys

from mpmath import mp
import numpy as np

if not __debug__:
    raise SystemExit("use Python with checks enabled")
mp.dps = 70
drives = [
    [0, 0, (2 * mp.pi)],
    [(2 * mp.pi), 0, 0],
    [0, (2 * mp.pi), 0],
    [2, 3, 6],
    [0, 0, 0],
]
rates = [16, 64, 256, 1024, 4096]
r = 1 / mp.sqrt(2)
states = [[1, 0], [0, 1], [r, r], [r, -r], [r, r * 1j], [r, -r * 1j], [1j * r, 1j * r]]
bloch = np.array(
    [[0, 0, 1], [0, 0, -1], [1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [1, 0, 0]]
)
hbar = mp.mpf("6.62607015e-34") / (2 * mp.pi)
tol = 2e-11
target = 1e-6


def spectral(d):
    x, y, z = drives[d]
    w = mp.sqrt(x * x + y * y + z * z)
    ident = mp.eye(2)
    if w:
        plus = (ident + mp.matrix([[z, x - 1j * y], [x + 1j * y, -z]]) / w) / 2
    else:
        plus = ident
    exact, psi = [], []
    for tick in range(33):
        a = mp.exp(-1j * w * tick / 32)
        u = plus * a + (ident - plus) * a.conjugate()
        exact.append(u.tolist())
        psi.append((u * mp.matrix(states).T).tolist())
    return np.array(exact, complex), np.array(psi, complex)


def rotate(d, s, t):
    """Classical Rodrigues rotation evaluated for the initial Bloch vector."""
    v = bloch[s]
    w = np.array(drives[d], float)
    mag = np.linalg.norm(w)
    n = w / mag if mag else w
    x = t[:, None] * mag
    b = v * np.cos(x) + np.cross(n, v) * np.sin(x) + n * (n @ v) * (1 - np.cos(x))
    return np.stack([(1 + b) / 2, (1 - b) / 2], axis=2)


def reject_duplicates(pairs):
    assert len(pairs) == len(dict(pairs))
    return dict(pairs)


def numbers(a, shape):
    assert all(type(v) in (float, int) for v in np.asarray(a, dtype=object).flat)
    arr = np.asarray(a)
    assert arr.shape == shape and arr.dtype.kind in "if" and np.isfinite(arr).all()
    return arr


def complex_array(a, shape):
    arr = numbers(a, (*shape, 2))
    return arr[..., 0] + 1j * arr[..., 1]


def peak(a):
    return float(np.max(np.abs(a)))


def verify(row, d, rate, s, solution):
    drive, steps, initial, frames = row
    assert np.array_equal(numbers(drive, (3,)), np.array(drives[d], float))
    assert type(steps) is int and steps == rate
    assert np.array_equal(complex_array(initial, (2,)), np.array(states[s], complex))
    assert len(frames) == 33
    for j, f in enumerate(frames):
        assert set(f) == {"tick", "u", "psi", "probabilities", "energy_j"}
        assert type(f["tick"]) is int and f["tick"] == j
    u = complex_array([f["u"] for f in frames], (33, 2, 2))
    psi = complex_array([f["psi"] for f in frames], (33, 2))
    p = numbers([f["probabilities"] for f in frames], (33, 3, 2))
    energy = numbers([f["energy_j"] for f in frames], (33,))
    exact, spinors = solution
    t = np.arange(33) / 16
    w = np.array(drives[d], float)
    energy_ref = (w @ bloch[s]) / 2
    defects = dict(
        norm=peak(np.sum(abs(psi) ** 2, axis=1) - 1),
        unitary=peak(u.conj().transpose(0, 2, 1) @ u - np.eye(2)),
        determinant=peak(np.linalg.det(u) - 1),
        sum=peak(p.sum(axis=2) - 1),
        range=max(0.0, float(-p.min()), float(p.max() - 1)),
        energy=peak(energy / float(hbar) - energy_ref),
    )
    assert max(defects.values()) <= tol, defects
    # Cayley advances the angle by 4 atan(w dt/4) per step.
    mag = np.linalg.norm(w)
    if mag:
        a = 2 * rate * math.atan(mag / (4 * rate)) * t[:, None, None]
        x, y, z = w
        n = np.array([[z, x - 1j * y], [x + 1j * y, -z]]) / mag
        discrete = np.cos(a) * np.eye(2) - 1j * np.sin(a) * n
    else:
        discrete = np.broadcast_to(np.eye(2), u.shape)
        assert np.array_equal(u, discrete)
    assert peak(u - discrete) <= tol
    assert peak(psi - discrete @ np.array(states[s], complex)) <= tol
    angles = t * (4 * rate * math.atan(mag / (4 * rate)) / mag if mag else 1)
    assert peak(p - rotate(d, s, angles)) <= tol
    errors = dict(
        U=peak(u - exact),
        state=peak(psi - spinors[:, :, s]),
        probability=peak(p - rotate(d, s, t)),
    )
    if rate == rates[-1]:
        assert max(errors.values()) <= target, errors
        if d == 0:
            assert peak(psi[16] + psi[0]) <= target and peak(psi[32] - psi[0]) <= target
            if s == 2:
                assert peak(p[:, 0, 0] - np.cos(np.pi * t) ** 2) <= target
    return errors, defects, p


def merge(target, values):
    for k, v in values.items():
        target[k] = max(target.get(k, 0.0), v)


def audit(binary):
    def run():
        return subprocess.check_output([str(Path(binary).resolve())], timeout=45)

    for args in [["--steps", "0"], ["--steps", "4096"], ["unexpected"]]:
        invalid = subprocess.run(
            [str(Path(binary).resolve()), *args], capture_output=True, timeout=5
        )
        assert (
            invalid.returncode == 2
            and not invalid.stdout
            and b"no arguments" in invalid.stderr
        )
    raw = run()
    assert raw == run()
    rows = [
        json.loads(
            line,
            object_pairs_hook=reject_duplicates,
            parse_constant=lambda value: sys.exit("invalid " + value),
        )
        for line in raw.splitlines()
    ]
    assert len(rows) == 175
    solutions = list(map(spectral, range(5)))
    peaks = {rate: {} for rate in rates}
    violations = {rate: 0 for rate in rates}
    defects, examples, errors_by_drive = {}, [], np.zeros((4, 5))
    for (d, rate, s), row in zip(
        itertools.product(range(5), rates, range(7)), rows, strict=True
    ):
        errors, bounds, p = verify(row, d, rate, s, solutions[d])
        merge(peaks[rate], errors)
        merge(defects, bounds)
        violations[rate] += int(errors["probability"] > target)
        if d < 4:
            errors_by_drive[d, rates.index(rate)] = errors["U"]
        if s == 2:
            xp = p
        if s == 6:
            assert peak(p - xp) <= tol
        if s == 3 and d == 0:
            assert peak(xp[:, 2] - p[:, 2]) <= tol
            if rate == 4096:
                assert xp[0, 0, 0] - p[0, 0, 0] >= 0.99999
                assert xp[4, 1, 0] - p[4, 1, 0] >= 0.99999
            examples.append(
                dict(rate=rate, plus=xp[:, :, 0].tolist(), minus=p[:, :, 0].tolist())
            )
    ratios = errors_by_drive[:, :-1] / errors_by_drive[:, 1:]
    assert (ratios >= 14).all() and (ratios <= 18).all() and violations[16] > 0
    controls = []
    for mode in ["sign", "readout", "missing", "energy"]:
        row = copy.deepcopy(rows[2])
        frame = row[3][4]
        if mode == "sign":
            frame["u"][0][0][1] *= -1
        elif mode == "readout":
            frame["probabilities"][1].reverse()
        elif mode == "missing":
            row[3].pop(4)
        else:
            frame["energy_j"] += 1e-40
        try:
            verify(row, 0, 16, 2, solutions[0])
        except AssertionError:
            controls.append(mode)
        else:
            raise AssertionError(mode)
    return dict(
        rows=len(rows),
        frames=len(rows) * 33,
        stream_sha256=hashlib.sha256(raw).hexdigest(),
        peaks=peaks,
        defects=defects,
        probability_misses=violations,
        ratios=ratios.tolist(),
        rejected=controls,
        examples=examples,
    )


if __name__ == "__main__":
    print(json.dumps(audit(sys.argv[1]), allow_nan=False))
