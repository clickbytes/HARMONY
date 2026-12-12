"""Reproduce the higher-frequency counterexample from independent review."""

import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from mpmath import mp

if not __debug__ or len(sys.argv) != 2:
    raise SystemExit("use Python without -O and supply harmony-families")
mp.dps = 75
root = Path(__file__).resolve().parents[2]
doc = json.loads((root / "knowledge/models/mechanics/displaced.json").read_bytes())
doc["parameters"] = dict(
    mass_g=1000,
    stiffness_n_per_m=16,
    displacement_mm=-1000,
    velocity_mm_per_s=999,
    duration_s=32,
    steps_per_s=256,
)
raw = json.dumps(doc, sort_keys=True).encode()
with tempfile.TemporaryDirectory() as work:
    src = Path(work) / "stress.json"
    src.write_bytes(raw)
    trace = subprocess.check_output([sys.argv[1], "run", src], timeout=10)
run = json.loads(trace)["result"]
assert len(run["samples"]) == 8193
omega = 4
v0 = mp.mpf("0.999")
e0 = (omega**2 + v0**2) / 2
initial = mp.atan2(-v0 / omega, -1)
peak_phase = peak_drift = 0
for i, row in enumerate(run["samples"]):
    x, v = mp.mpf(row["x_m"]), mp.mpf(row["v_m_per_s"])
    e = (v**2 + (omega * x) ** 2) / 2
    expected = initial + mp.mpf(omega * i) / 256
    angle = mp.atan2(-v / omega, x)
    # Choose the nearest turn to the analytic phase. Check the native count too.
    angle += 2 * mp.pi * mp.nint((expected - angle) / (2 * mp.pi))
    assert abs(angle - initial - row["phase_advance_rad"]) < mp.mpf("1e-11")
    peak_phase = max(peak_phase, abs(angle - expected))
    peak_drift = max(peak_drift, abs(e / e0 - 1))
assert peak_phase > mp.mpf("2.5e-4") and peak_drift > mp.mpf("2e-5")
print(
    json.dumps(
        dict(
            parameters=doc["parameters"],
            input_sha256=hashlib.sha256(raw).hexdigest(),
            output_sha256=hashlib.sha256(trace).hexdigest(),
            peak_phase_rad=float(peak_phase),
            peak_relative_energy=float(peak_drift),
            scope="outside the two accuracy fixtures",
        )
    )
)
