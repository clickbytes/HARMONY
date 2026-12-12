"""Negative controls. Alter a local copy of each result and challenge the audit."""
from copy import deepcopy
from decimal import localcontext
import json
from pathlib import Path
import subprocess
import sys

from audit import allocations, chemistry, require, thermal


def main(executable):
    proc = subprocess.run([executable], check=True, timeout=30, capture_output=True)
    data = json.loads(proc.stdout)
    outcomes = {}

    def reject(label, obj, key, value, check):
        damaged = deepcopy(obj)
        target = damaged
        for step in key[:-1]:
            target = target[step]
        require(target[key[-1]] != value, "control unchanged")
        target[key[-1]] = value
        try:
            check(damaged)
        except (ValueError, KeyError) as error:
            outcomes[label] = str(error)
        else:
            raise ValueError(f"{label} accepted")

    # First require every unaltered positive control to pass.
    alloc = data["allocations"]
    samples = data["thermal"]
    allocations(alloc)
    thermal(samples)
    for regime in ("equal", "unequal"):
        chemistry(data, regime)
    reject("duplicate allocation", alloc, ["chemical_umol", 1, 2, 1], [0, 0, 0, 1], allocations)
    reject("energy missing", alloc, ["thermal_mj", 20, 1, 20], [19, 0], allocations)
    reject("impossible bound", alloc, ["conditional_mj", 0, 2], 1, allocations)
    reject("lost sample", samples, [0, 1], 1, thermal)
    reject("energy drift", samples, [0, 3], 19.9, thermal)
    reject("simple average", samples, [-31, 6], 305, thermal)
    reject("loosened tolerance", samples, [-1, 7], 1e-9, thermal)

    def verify(changed):
        chemistry(changed, "unequal")

    reject("invented point", data, ["unequal", "pooled", "point"],
           {"a_fmol": 208833254769653}, verify)
    reject("dropped endpoint", data, ["unequal", "conditional", 0, 2, "range_fmol"],
           [0, 0], verify)
    reject("hidden label", data, ["unequal", "pooled", "size"], 1, verify)
    reject("overstated precision", data, ["unequal", "conditional", 8, 2, "point", "bound_fmol"],
           0, verify)
    reject("altered balance", data, ["unequal", "fine", 0, 2, 1], 0.001, verify)
    reject("wrong evolution", data, ["pooled_average_rate_mol", 0], 0.21, verify)
    print(json.dumps({"rejected": outcomes}, sort_keys=True))


if __name__ == "__main__":
    with localcontext() as ctx:
        ctx.prec = 90
        main(Path(sys.argv[1]).resolve())
