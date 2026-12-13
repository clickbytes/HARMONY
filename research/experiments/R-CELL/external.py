"""Run an explicitly supplied, separately installed PyBaMM reference in isolation."""

import hashlib
from importlib.metadata import version
import json
import os
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
CASES = {
    "rest": ("current", 0.0, 5.0),
    "service": ("power", 2.16, 5.0),
    "reserve": ("power", 2.16, 2.5),
    "slow": ("current", 0.5, 5.0),
    "fast": ("current", 5.0, 5.0),
    "power": ("power", 10.0, 5.0),
}
PINS = {
    "environment.txt": "0db89924d93cba1c2f05462155b49603445712f6fa4ef9d775d6d8ba08154a67",
    "pybamm-files.json": "2ecfc54076dca6f5e1c873d21400eacfc31c2e45fedf9328f2615d17a71c8256",
}


def checked(path, expected):
    content = path.read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(content).hexdigest() != expected:
        raise ValueError(f"source mismatch {path.name}")
    return content.decode("utf-8")


def solve(pybamm, np, name, mesh):
    control, demand, limit = CASES[name]
    horizon = 600 if name == "rest" else 40000
    model = pybamm.lithium_ion.SPM(options={
        "particle": "Fickian diffusion" if mesh else "uniform profile",
        "thermal": "lumped",
        "operating mode": control,
        "calculate discharge energy": "true",
    })
    model.events.append(pybamm.Event(
        "service capacity", limit - model.variables["Discharge capacity [A.h]"]
    ))
    params = pybamm.ParameterValues("Chen2020")
    drive = "Power function [W]" if control == "power" else "Current function [A]"
    params.update({drive: demand, "Lower voltage cut-off [V]": 3.0},
                  check_already_exists=False)
    grid = model.default_var_pts.copy()
    if mesh:
        grid.update(r_n=mesh, r_p=mesh)
    sim = pybamm.Simulation(
        model, parameter_values=params, var_pts=grid,
        solver=pybamm.IDAKLUSolver(rtol=1e-10, atol=1e-10),
    )
    solution = sim.solve([0, horizon], t_interp=np.arange(0, horizon + 1, 300))
    columns = [solution.t] + [solution[key].entries for key in (
        "Voltage [V]", "Current [A]", "Volume-averaged cell temperature [K]",
        "Discharge capacity [A.h]", "Discharge energy [W.h]",
    )]
    return {"case": name, "radial_cells": mesh, "event": solution.termination,
            "samples": np.column_stack(columns).tolist()}


def run():
    if sys.version_info[:3] != (3, 12, 10) or not sys.flags.isolated:
        raise ValueError("use isolated Python 3.12.10")
    for line in checked(HERE / "environment.txt", PINS["environment.txt"]).splitlines():
        package, pinned = line.split("==")
        if version(package) != pinned:
            raise ValueError(f"version mismatch {package}")
    for key in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
        os.environ[key] = "1"
    os.environ["PYBAMM_DISABLE_TELEMETRY"] = "true"
    import pybamm
    import numpy as np
    package = Path(pybamm.__file__).resolve().parent
    modules = json.loads(checked(HERE / "pybamm-files.json", PINS["pybamm-files.json"]))
    for path, digest in modules.items():
        checked(package / path, digest)
    runs = [solve(pybamm, np, name, mesh)
            for mesh in (0, 20, 40, 80) for name in CASES if not mesh or name != "rest"]
    print(json.dumps({"solver": pybamm.__version__, "columns": [
        "s", "V", "A", "K", "Ah", "Wh"], "runs": runs}, allow_nan=False))


if __name__ == "__main__":
    if sys.argv[1:] == ["--isolated"]:
        run()
    elif len(sys.argv) == 1:
        python = Path(os.environ["HARMONY_PYBAMM_PYTHON"])
        if not python.is_absolute() or not python.is_file():
            raise ValueError("supply the absolute path to the comparison interpreter")
        raise SystemExit(subprocess.call([str(python), "-I", "-B", __file__, "--isolated"]))
    else:
        raise SystemExit("use external.py with HARMONY_PYBAMM_PYTHON set")
