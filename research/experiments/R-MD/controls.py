"""Falsification checks for the local MD boundary and the archived evidence."""
from copy import deepcopy
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit  # noqa: E402
import dimer  # noqa: E402
import fit  # noqa: E402
import forecast  # noqa: E402


def refused(action):
    try:
        action()
    except dimer.boundary.Refused:
        return
    raise AssertionError("invalid input accepted")


def changed(name, value, pin):
    dimer.validate(name, value)
    dimer.require(dimer.digest(dimer.encode(value)) == pin, "changed cohort")


def alterations():
    total = 0
    for name, pin in {**fit.PINS, "holdout": audit.TEST}.items():
        rows = fit.cohort(name, pin)
        data = {"rows": rows, "settings": dimer.settings(name)}
        changed(name, data, pin)
        for key in data["settings"]:
            case = deepcopy(data)
            del case["settings"][key]
            refused(lambda: dimer.validate(name, case))
            total += 1
        for i in range(len(rows)):
            for key, bad in [
                ("samples_sha256", rows[(i+1) % 12]["samples_sha256"]),
                ("seed", float(rows[i]["seed"])), ("steps", rows[i]["steps"]-1),
                ("temperature_k_energy_kj_mol", [[300.0, 3.74]]*10),
                ("peak_errors", [1e-8, 0.0, 0.0]),
                ("peak_errors", [0.0, float("nan"), 0.0]),
                ("peak_errors", [0.0, 0.0, 1e-9]),
            ]:
                case = deepcopy(data)
                case["rows"][i][key] = bad
                refused(lambda: dimer.validate(name, case))
                total += 1
            # Structurally valid compensating changes preserving a mean or slope.
            case = deepcopy(data)
            if name == "holdout":
                case["rows"][i]["attenuation"][0] += 0.001
                case["rows"][(i+1) % 12]["attenuation"][0] -= 0.001
            else:
                pair = case["rows"][i]["msd_nm2"][0]
                pair[0] += 0.001
                pair[1] += 0.001
            dimer.validate(name, case)
            refused(lambda: changed(name, case, pin))
            total += 1
    return total


def cli():
    for arg in ("", "TRAIN", "holdout ", "sweep", "0", "gpu", "--help"):
        p = subprocess.run([sys.executable, "-I", "-B", str(dimer.HERE), arg],
                           capture_output=True, timeout=5)
        dimer.require(p.returncode == 2 and not p.stdout, "batch accepted")
        p = subprocess.run([str(forecast.BINARY), arg], capture_output=True, timeout=5)
        dimer.require(p.returncode == 2 and not p.stdout, "forecast accepted")


def unavailable():
    raw = dimer.wheel_data()
    with tempfile.TemporaryDirectory() as folder:
        fake = Path(folder) / "changed.whl"
        with patch.dict(os.environ, HARMONY_OPENMM_WHEEL=str(fake)):
            for body in (raw[:-1], raw+b"x", b"x"+raw[1:]):
                fake.write_bytes(body)
                refused(dimer.wheel_data)
    try:
        dimer.execute("train", timeout=0.001)
    except subprocess.TimeoutExpired:
        return
    raise AssertionError("expected timeout")


if __name__ == "__main__":
    n = alterations()
    cli()
    unavailable()
    print(f"{n} cohort alterations, 14 invalid commands, three wrong wheels and one timeout refused")
