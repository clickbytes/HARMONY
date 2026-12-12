"""Independent fixed-grid reference. Pass only a trusted local Rust executable."""
from decimal import Decimal as D, localcontext
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from constants import lookup
from graph_plan import file_digest


def audit(binary):
    if file_digest(ROOT / "crates/harmony-knowledge/src/lib.rs") != (
            "717c6a1ad0046bf4f750e7d573e8d9ead55f54b7b84306d83938317540f076c0"):
        raise ValueError("unreviewed thermal source")
    # Central values only. These quantities are not independent calibrations.
    me = lookup("CODATA-2022", "m_e").magnitude
    alpha = lookup("CODATA-2022", "alpha").magnitude
    c = lookup("SI-2019", "c").magnitude
    e = lookup("SI-2019", "e").magnitude
    mp, ionization = D("1.67262192595e-27"), D("13.598434599702")
    length, diffusion = D("2e-6"), D("1e-9")
    args = [me, mp, c, alpha, e, length, diffusion, 20, 2, 300]
    proc = subprocess.run([str(binary.resolve(strict=True)), *map(str, args)],
                          capture_output=True, check=True, timeout=30)
    rows = proc.stdout.decode("ascii").splitlines()
    actual = {name: D.from_float(float(value)) for name, value in (x.split() for x in rows)}
    mass = 1 / (1 / me + 1 / mp)
    expected = {"mass_kg": mass, "temperature_K": D(310),
                "diffusion_s": length ** 2 / (2 * diffusion)}
    for n in range(1, 4):
        level = -(mass * c ** 2 * alpha ** 2) / (2 * n ** 2)
        expected.update({f"level_{n}_J": level, f"level_{n}_eV": level / e,
                         f"roundtrip_{n}_J": level})
    if len(rows) != len(expected) or actual.keys() != expected.keys():
        raise ValueError("missing, duplicate or unrecognized output")
    errors = {}
    for key, value in expected.items():
        delta = abs(actual[key] - value)
        relative = delta / abs(value)
        if not actual[key].is_finite() or relative > D("1e-13") or (
                key == "temperature_K" and delta > D("1e-12")):
            raise ValueError(f"{key} exceeded numerical tolerance")
        errors[key] = str(relative.normalize())
    model = -actual["level_1_eV"]
    return {"protocol": "G02.04", "inputs": list(map(str, args)),
            "binary64": {k: str(v) for k, v in actual.items()},
            "relative_errors": errors, "ionization_reference_eV": str(ionization),
            "model_minus_reference_eV": str(model - ionization),
            "joint_uncertainty": "unknown", "empirical_validation": False}


if __name__ == "__main__":
    with localcontext() as ctx:
        ctx.prec = 80
        print(json.dumps(audit(Path(sys.argv[1])), indent=2))
