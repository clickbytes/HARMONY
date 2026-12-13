"""Independent finite-step extent calculation and coordinated corruption controls."""
from copy import deepcopy
import json
from pathlib import Path
import sys
import mpmath as mp
from oracle import ACTIVE, FIELD, cells, decay, require


def check_extents(key, run):
    name, n, hz = key
    if name not in ACTIVE:
        # Exact zeros are already enforced in the field and balance checks.
        return FIELD(0)
    a = mp.exp(-decay(name)/hz)
    d = 0 if name == "exchange" else FIELD("0.01")
    z = 4*d*n*n*mp.sin(mp.pi/(2*n))**2/hz
    s = 1-z+z*z/2
    mode = [p-FIELD("0.5") for p, _ in cells(name, n, FIELD(0))]
    peak = FIELD(0)
    for row in run["frames"]:
        j = row["step"]
        mean = (1-a**j)/4
        conversion = s*(1-a)*(1-(a*s)**j)/(1-a*s)
        for x, b in zip(row["extent_mol"], mode, strict=True):
            residual = abs(FIELD(x)-(mean+b*conversion)/n)
            require(residual <= FIELD("1e-11"), ("cell extent", key, j, residual))
            peak = max(peak, residual)
    return peak


def audit(exe):
    from audit import classify, compare, fields_and_balances, invoke
    from external import sha
    raw = invoke(exe, ["suite"])[0]
    runs = classify(json.loads(raw))
    peak = max(check_extents(key, run) for key, run in runs.items())
    key = "coupled", 16, 100
    compare(key, runs[key])
    controls = []
    for delta in [1.e-5, -1.e-5]:
        run = deepcopy(runs[key])
        row = run["frames"][-1]
        row["extent_mol"][0] += delta
        row["extent_mol"][1] -= delta
        row["through_faces_mol"][1][0] -= delta
        row["through_faces_mol"][1][1] += delta
        original = fields_and_balances(key, run)
        try:
            compare(key, run)
        except ValueError as exc:
            require(exc.args[0][0] == "cell extent", "wrong reason")
            controls.append(dict(alteration_mol=delta, fields_and_balances_pass=True,
                                 original_net_error_mol=str(original["extent_mol"]),
                                 complete_verifier_refused=True, cell_error_mol=str(exc.args[0][-1])))
        else:
            raise RuntimeError("missed coupled transfer and conversion change")
    return dict(suite_sha256=sha(raw), peak_cell_extent_mol=str(peak), controls=controls,
                reacting_cell_checks=sum(n*len(r["frames"]) for (p, n, _), r in runs.items()
                                         if p in ACTIVE))


if __name__ == "__main__":
    with mp.workdps(90):
        print(json.dumps(audit(Path(sys.argv[1]).resolve()), sort_keys=True))
