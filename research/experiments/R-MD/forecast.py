"""Freeze and verify the Rust first-mode forecast independently of the test set."""
from math import exp, pi
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fit  # noqa: E402

ROOT, encode, require = fit.ROOT, fit.encode, fit.require
BINARY = ROOT / "knowledge/closures/target/release/harmony-dimer-closure.exe"


def forecasts():
    record = (ROOT / "knowledge/closures/dimer.json").read_bytes()
    fitted = fit.calibrate()["closure"]
    require(encode(fit.boundary.decode(record, 2048)) == encode(fitted), "training artifact")
    result = subprocess.run([str(BINARY), "suite"], capture_output=True, timeout=15, check=True)
    require(not result.stderr, "unexpected solver diagnostics")
    data = fit.boundary.decode(result.stdout, 4096)
    require(data["closure_sha256_lf"] == fit.digest(record.replace(b"\r\n", b"\n")),
            "compiled closure")
    errors = []
    lo, hi = fitted["sampling_95_m2_s"]
    for row, t in zip(data["forecasts"], [4, 8, 16], strict=True):
        require(row["time_ps"] == t and abs(row["persistence"] - 1) <= 1e-12, "control")
        low, high = row["sampling_95"]
        for y, d in zip([low, row["attenuation"], high],
                        [hi, fitted["diffusion_m2_s"], lo], strict=True):
            errors.append(abs(y - exp(-pi**2 * d * 1e6 * t)))
    require(max(errors) <= 1.5e-4, "projection error")
    excluded = exp(-(4*pi)**2 * fitted["diffusion_m2_s"] * 1e6 * 0.2)
    return dict(column=data, peak_projection_error=max(errors), short_probe_excluded=excluded,
                stdout_sha256=fit.digest(result.stdout))


if __name__ == "__main__":
    sys.stdout.buffer.write(encode(forecasts()))
