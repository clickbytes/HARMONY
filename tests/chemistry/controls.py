"""Negative controls for the observable and law checks, separate from CLI refusals."""
from decimal import localcontext
import json
from pathlib import Path
import sys

from audit import compare, ideal, invoke


def negatives(case, data, gas, rt):
    compare(case, data, gas, rt)
    law = data["law"]
    definition = law["definition"]
    rows = data["runs"][0]["samples"]
    sample = rows[4]
    controls = [
        (definition, "stoichiometry", [2*n for n in definition["stoichiometry"]]),
        (definition["species"][-1], "charge", 1),
        (definition["species"][0], "xy_units", [2, 0]),
        (definition, "standard_mol_m3", 1.0),
        (definition, "equilibrium_constant", 2),
        (definition, "forward", 0.1),
        (law["ideal"], "rt_j_mol", 2500.0),
        (law, "standard_enthalpy_j_mol", 0.),
        (law, "standard_gibbs_j_mol", 0.),
        (law, "log_balance_upper", 0.),
        (law, "log_balance_upper", 1.e-11),
        (data["runs"][0], "initial_product_ppm", 1),
        (data["runs"][0], "samples", rows[:-1]),
        (sample, "elapsed_ms", 0),
        (rows[0]["chemical_potentials_j_mol"], -1, {"finite": -1e8}),
        (rows[0], "reaction_gibbs_j_mol", "positive_infinity"),
        (sample["concentration_mol_m3"], -1, sample["concentration_mol_m3"][-1]+1.e-6),
        (sample["rates_mol_m3_s"], "forward", 0.),
        (sample["rates_mol_m3_s"], "reverse", 0.),
        (sample["rates_mol_m3_s"], "net", -sample["rates_mol_m3_s"]["net"]),
        (sample["xy_inventory_mol"], 0, 0.),
        (sample, "mass_g", 5.),
        (sample, "signed_charge_mol", 1.),
        (sample, "extent_mol", -sample["extent_mol"]),
        (sample, "heat_into_bath_j", sample["heat_into_solution_j"]),
        (sample, "heat_into_solution_j", 0.),
        (sample["chemical_potentials_j_mol"][0], "finite", 0.),
        (sample["reaction_gibbs_j_mol"], "finite", 0.),
    ]
    for index, (obj, key, wrong) in enumerate(controls):
        initial = obj[key]
        if initial == wrong:
            raise RuntimeError(("ineffective control", case, index))
        obj[key] = wrong
        try:
            compare(case, data, gas, rt)
        except ValueError:
            pass
        else:
            raise RuntimeError(("missed alteration", case, index))
        finally:
            obj[key] = initial
    compare(case, data, gas, rt)
    return len(controls)


if __name__ == "__main__":
    with localcontext() as ctx:
        ctx.prec = 90
        suite = json.loads(invoke(Path(sys.argv[1]).resolve(), ["suite"])[0])
        gas, rt = ideal()
        print(json.dumps({case: negatives(case, suite[case], gas, rt)
                          for case in ("isomer", "association")}, sort_keys=True))
