"""Generate one explicitly selected partition. No data downloads or fitting."""

from hashlib import sha256
from importlib.metadata import version
from itertools import product
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "R-CELL"
ROOT = HERE.parents[2]


def read(file, expected):
    data = file.read_bytes().replace(b"\r\n", b"\n")
    if sha256(data).hexdigest() != expected:
        raise ValueError(f"source mismatch {file.name}")
    return data


def prepare():
    if sys.version_info[:3] != (3, 12, 10) or not sys.flags.isolated:
        raise ValueError("use isolated Python 3.12.10")
    for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
        os.environ[key] = "1"
    os.environ["PYBAMM_DISABLE_TELEMETRY"] = "true"
    read(OLD/"external.py", "5cd4259be8533f419dfd23c4c0a31f76fac990fd094a9d78dcf1f1cd75bafdda")
    previous = runpy.run_path(str(OLD/"external.py"))
    for name in ("environment.txt", "pybamm-files.json"):
        read(OLD/name, previous["PINS"][name])
    for line in (OLD/"environment.txt").read_text().splitlines():
        package, pinned = line.split("==")
        if version(package) != pinned:
            raise ValueError(f"version mismatch {package}")
    sources = json.loads((OLD/"pybamm-files.json").read_bytes())
    sources.update(json.loads(read(HERE/"spme-files.json",
                                   "e1c84dcaf0b08095e9853fdafcf9a0516459b4849ffae791ba68b2895ec81acf")))
    import pybamm
    import numpy as np
    for name, pin in sources.items():
        read(Path(pybamm.__file__).resolve().parent/name, pin)
    return pybamm, np


def solve(pb, np, mw, mv, family, cells):
    constructor = {"SPM": pb.lithium_ion.SPM, "SPMe": pb.lithium_ion.SPMe}[family]
    model = constructor(options={"thermal": "lumped", "operating mode": "power",
                                 "particle": "Fickian diffusion",
                                 "calculate discharge energy": "true"})
    model.events.append(pb.Event("service capacity", 5-model.variables["Discharge capacity [A.h]"]))
    p = pb.ParameterValues("Chen2020")
    p.update({"Power function [W]": mw/1000, "Lower voltage cut-off [V]": mv/1000},
             check_already_exists=False)
    grid = model.default_var_pts.copy()
    grid.update(r_n=cells, r_p=cells, x_n=cells, x_p=cells, x_s=cells)
    sim = pb.Simulation(model, parameter_values=p, var_pts=grid,
                        solver=pb.IDAKLUSolver(rtol=1e-10, atol=1e-10))
    sol = sim.solve([0, 40000], t_interp=np.arange(0, 40001, 300))
    columns = [sol.t]+[sol[key].entries for key in (
        "Voltage [V]", "Current [A]", "Volume-averaged cell temperature [K]",
        "Discharge capacity [A.h]", "Discharge energy [W.h]")]
    return dict(mw=mw, mv=mv, family=family, cells=cells, event=sol.termination,
                samples=np.column_stack(columns).tolist())


def batch(part):
    read(HERE/"protocol.md", "cde17af73a054efef9e0f6846149156139042bb7a01442cea20ce71cc5d124b4")
    spec = json.loads(read(ROOT/"applications/amperes/design/envelope.json",
                           "94fd49adf103bb892dfd714b4c103770e8453f67e1555399a08a522000aac16c"))
    if part == "holdout":
        # The prediction must already have been made, reviewed and bound to the code.
        lock = json.loads((HERE/"forecast-lock.json").read_bytes())
        if set(lock) != {"research/evidence/G07.02/forecast.json",
                         "research/evidence/G07.02/development.json",
                         "applications/amperes/design/src/lib.rs",
                         "applications/amperes/design/src/bin/forecast.rs",
                         "research/experiments/R-CELL-SEARCH/live.py",
                         "research/experiments/R-CELL-SEARCH/protocol.md"}:
            raise ValueError("incomplete prediction lock")
        for file, pin in lock.items():
            read(ROOT/file, pin)
    pb, np = prepare()
    runs = [solve(pb, np, *case) for case in product(
        spec[part+"_mw"], spec["cutoff_mv"], spec["models"], spec["meshes"])]
    print(json.dumps(dict(partition=part, study=spec["id"], runs=runs), allow_nan=False))


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3) or sys.argv[1] not in ("development", "holdout"):
        raise SystemExit("use live.py development|holdout")
    if sys.argv[2:] == ["--isolated"]:
        batch(sys.argv[1])
    elif len(sys.argv) == 2:
        exe = Path(os.environ["HARMONY_PYBAMM_PYTHON"])
        if not exe.is_absolute() or not exe.is_file():
            raise ValueError("provide a trusted absolute Python interpreter path")
        raise SystemExit(subprocess.call([str(exe), "-I", "-B", __file__, sys.argv[1], "--isolated"]))
    else:
        raise SystemExit("unsupported arguments")
