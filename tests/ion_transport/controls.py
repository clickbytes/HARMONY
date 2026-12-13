"""Independent output mutations for terms that can cancel in a whole-device total."""
from copy import deepcopy
import json
from pathlib import Path
import sys
import mpmath as mp
from audit import Check, invoke
from oracle import KEYS, require


def controls(exe):
    records = dict(zip(KEYS, json.loads(invoke(exe, ["suite"])[0]), strict=True))
    check = Check()
    refused = []

    def fail(key, row, name):
        try:
            check.check(key, row, integrate=False)
        except ValueError:
            refused.append(name)
        else:
            raise RuntimeError(("missed mutation", key, name))

    for system, drive in [("binary", "open"), ("positive", "stop_positive"),
                          ("negative", "up"), ("binary", "stop_positive")]:
        key = (system, 250, 1000, drive, 125)
        row = deepcopy(records[key])
        check.check(key, row)
        request = row["request"]
        i = int(system == "negative")
        carrier = row["species"][i]
        inside = row["positions"][4]
        label = system+"/"+drive+"/"
        changes = [
            (request, "closure", "poisson"), (request, "concentration_unit", "mol/L"),
            (request, "activity", "missing"), (request, "right", None),
            (request, "charges", [-1, 1]), (request, "kelvin", 300),
            (request, "diffusivities_m2_s", [0., 0.]),
            (row, "area_m2", 0.1), (row, "duration_s", 20),
            (row, "faraday_c_mol", 96500.), (row, "rt_j_mol", 2500.),
            (row, "voltage_right_minus_left_v", -row["voltage_right_minus_left_v"]),
            (row, "scaled_drop_right_minus_left", 0.), (row, "equilibrium", not row["equilibrium"]),
            (row, "positions", row["positions"][:-1]), (row, "species", row["species"][:1]),
            (inside, "phi_v", 0.), (inside, "electric_field_v_m", 0.),
            (inside, "concentration_mol_m3", 0.),
            (inside["electrochemical_j_mol"], i, 1.),
            (inside["chemical_j_mol"], i, 1.),
            (carrier, "role", "fixed_countercharge"), (carrier, "dissipation_j", -1.),
            (carrier, "ports", carrier["ports"][:1]),
        ]
        for k in ("current_a", "charge_c", "electrical_j", "chemical_j", "dissipation_j", "entropy_j_k"):
            changes.append((row, k, row[k]+1.e-7))
        for k in ("diffusion_mol_m2_s", "migration_mol_m2_s", "net_mol_m2_s", "current_a"):
            changes.append((carrier, k, carrier[k]+1.e-8))
        for port in carrier["ports"]:
            for k in ("into_channel_mol", "charge_c", "chemical_j", "electrical_j"):
                changes.append((port, k, port[k]+1.e-9))
        if system != "binary":
            changes.extend([(inside["chemical_j_mol"], 1-i, 0.),
                            (row["species"][1-i], "role", "mobile"),
                            (row["species"][1-i], "net_mol_m2_s", 1.e-20)])
        for index, (obj, field, alternate) in enumerate(changes):
            previous = obj[field]
            require(previous != alternate, ("no change", index, field))
            obj[field] = alternate
            fail(key, row, label+str(index))
            obj[field] = previous
        check.check(key, row)
        for k in ("electrical_j", "chemical_j", "charge_c", "into_channel_mol"):
            # Preserve the sum exactly in real arithmetic.
            left, right = carrier["ports"]
            a, b = left[k], right[k]
            left[k] += 1.e-8
            right[k] -= 1.e-8
            fail(key, row, label+"port swap "+k)
            left[k], right[k] = a, b
        carrier["diffusion_mol_m2_s"] += 1.e-8
        carrier["migration_mol_m2_s"] -= 1.e-8
        fail(key, row, label+"balanced forces")
    print(len(refused), "alterations refused")


if __name__ == "__main__":
    with mp.workdps(90):
        controls(Path(sys.argv[1]).resolve())
