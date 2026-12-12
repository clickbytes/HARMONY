"""Independent per-sample chemistry verification. Run from the HARMONY root."""
from decimal import Decimal as D, localcontext
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from time import perf_counter_ns

from oracle import CLOCK, EQUILIBRIUM, INPUTS, concentrations, ideal, ode, rates, require
import scipy

ROOT = Path(__file__).resolve().parents[2]
TOL = D("1e-12")
LIMITS = dict(concentration_mol_m3=TOL, rates_mol_m3_s=TOL, inventory_mol=TOL,
              mass_g=D("1e-10"), charge_mol=TOL, extent_mol=TOL, heat_j=D("1e-8"),
              potential_j_mol=D("1e-6"), reaction_gibbs_j_mol=D("1e-6"))


def sha(raw):
    return sha256(raw).hexdigest()


def check_law(case, law, gas, rt):
    spec = law["definition"]
    association = case == "association"
    k = D(2000 if association else 3)
    h = rt*(-2 if association else 1)
    g = -rt*k.ln()
    labels = [("X+", [1, 0], 1, 10), ("Y-", [0, 1], -1, 20), ("XY", [1, 1], 0, 30)] if association else [
        ("P", [1, 0], 0, 10), ("Q", [1, 0], 0, 10)]
    require([(r["label"], r["xy_units"], r["charge"], r["molar_mass_g_mol"])
             for r in spec["species"]] == labels, "species declarations")
    require(spec["stoichiometry"] == ([-1, -1, 1] if association else [-1, 1]), "stoichiometry")
    require(spec["case"] == case and spec["equilibrium_constant"] == k, "profile")
    require(spec["forward_order"] == ("association" if association else "first"), "kinetic order")
    require(spec["enthalpy_over_rt"] == (-2 if association else 1), "enthalpy model")
    require([spec["forward"], spec["reverse_per_s"]] ==
            ([0.25, 0.125] if association else [0.15, 0.05]), "kinetic coefficients")
    kin = D(spec["forward"])/D(spec["reverse_per_s"])*(1000 if association else 1)
    stored = abs(kin.ln()+D(law["standard_gibbs_j_mol"])/D(law["ideal"]["rt_j_mol"]))
    require(abs((kin/k).ln()) <= TOL and stored <= D(law["log_balance_upper"]) <= TOL, "K")
    for record in (law["ideal"], spec):
        require(record["kelvin"] == 298.15 and record["standard_mol_m3"] == 1000, "standard state")
    require(abs(D(law["ideal"]["gas_constant_j_mol_k"])-gas) <= D("2e-15") and
            abs(D(law["ideal"]["rt_j_mol"])-rt) <= TOL, "gas constant")
    require(abs(D(law["standard_gibbs_j_mol"])-g) <= D("1e-8") and
            abs(D(law["standard_enthalpy_j_mol"])-h) <= D("1e-8"), "standard energies")
    return k, h, g


def compare(case, dataset, gas, rt):
    k, h, g = check_law(case, dataset["law"], gas, rt)
    paired = case == "association"
    peaks = dict.fromkeys(LIMITS, D(0))
    worst_power = D("-Infinity")
    equilibrium = EQUILIBRIUM[case]
    limits = 0

    def track(name, error):
        require(error.is_finite(), "nonfinite "+name)
        peaks[name] = max(peaks[name], abs(error))

    for ppm, run in zip(INPUTS, dataset["runs"], strict=True):
        require(ppm == run["initial_product_ppm"], "input coverage")
        last = D(1)
        for ms, row in zip(CLOCK, run["samples"], strict=True):
            require(row["elapsed_ms"] == ms, "time")
            target = concentrations(case, ppm, ms)
            actual = list(map(D, row["concentration_mol_m3"]))
            for value, reference in zip(actual, target, strict=True):
                require(0 <= value <= 1, "concentration bounds")
                track("concentration_mol_m3", value-reference)
            distance = abs(actual[-1]-D(equilibrium)/10**6)
            require(distance <= last+TOL, "relaxation")
            last = distance
            forward, reverse = rates(case, target)
            recorded = row["rates_mol_m3_s"]
            for field, expected in (("forward", forward), ("reverse", reverse), ("net", forward-reverse)):
                track("rates_mol_m3_s", D(recorded[field])-expected)
            current = D(recorded["net"])
            inv = [actual[0]+actual[-1], actual[1]+actual[-1] if paired else D(0)]
            for reported, calc, ref in zip(row["xy_inventory_mol"], inv, (1, int(paired)), strict=True):
                track("inventory_mol", D(reported)-ref)
                track("inventory_mol", calc-ref)
            charge = actual[0]-actual[1] if paired else D(0)
            for value in (charge, D(row["signed_charge_mol"])):
                track("charge_mol", value)
            mass = sum(a*m for a, m in zip(actual, [10, 20, 30] if paired else [10, 10], strict=True))
            for value in (mass, D(row["mass_g"])):
                track("mass_g", value-(30 if paired else 10))
            extent = target[-1]-D(ppm)/10**6
            track("extent_mol", D(row["extent_mol"])-extent)
            q, bath = D(row["heat_into_solution_j"]), D(row["heat_into_bath_j"])
            for residual in (q-extent*h, bath+extent*h, q+bath):
                track("heat_j", residual)
            for i, (mu, c) in enumerate(zip(row["chemical_potentials_j_mol"], target, strict=True)):
                if not c:
                    require(mu == "negative_infinity", "zero activity")
                    limits += 1
                else:
                    expected = rt*(c/1000).ln() + (g if i == len(target)-1 else 0)
                    track("potential_j_mol", D(mu["finite"])-expected)
            delta = row["reaction_gibbs_j_mol"]
            if not target[-1] or not target[0]:
                require(delta == ("negative_infinity" if not target[-1] else "positive_infinity"),
                        "limit direction")
                continue
            # Compute directly from Q/K without subtracting reported potentials.
            quotient = (target[-1]/1000) / ((target[0]/1000)**(2 if paired else 1))
            delta_g = D(delta["finite"])
            track("reaction_gibbs_j_mol", delta_g-rt*(quotient/k).ln())
            worst_power = max(worst_power, current*delta_g)
            if ppm == equilibrium:
                require(distance <= TOL and abs(delta_g) <= D("1e-8") and
                        abs(current) <= TOL and recorded["forward"] > 0 and recorded["reverse"] > 0,
                        "detailed balance")
    for name, peak in peaks.items():
        require(peak <= LIMITS[name], (case, name, peak))
    require(worst_power <= D("1e-8") and limits == (3 if paired else 2), "dissipation or limits")
    return dict(preparations=len(INPUTS), observations=len(INPUTS)*len(CLOCK),
                errors={k: str(v) for k, v in peaks.items()}, zero_activity_limits=limits,
                largest_net_rate_times_delta_g_j_m3_s=str(worst_power),
                equilibrium_product_ppm=equilibrium, k_standard=str(k), delta_h_j_mol=str(h),
                delta_g_standard_j_mol=str(g))


def invoke(exe, args, expected=0):
    start = perf_counter_ns()
    proc = subprocess.run([exe, *args], cwd=ROOT, timeout=30, capture_output=True)
    elapsed = perf_counter_ns()-start
    require(proc.returncode == expected, (args, proc.returncode, proc.stderr))
    require((bool(proc.stdout), bool(proc.stderr)) == (expected == 0, expected != 0), "diagnostic")
    return proc.stdout, elapsed


def audit(exe):
    gas, rt = ideal()
    raw, elapsed = invoke(exe, ["suite"])
    replay, second = invoke(exe, ["suite"])
    require(raw == replay, "repeatability")
    suite = json.loads(raw)
    results = {}
    for case in ("isomer", "association"):
        result = compare(case, suite[case], gas, rt)
        result["independent_integration"] = ode(case)
        examples = []
        for ppm in (0, EQUILIBRIUM[case], 1000000):
            record = next(r for r in suite[case]["runs"] if r["initial_product_ppm"] == ppm)
            for ms in (0, 1000, 60000):
                out, _ = invoke(exe, [case, str(ppm), str(ms)])
                row = json.loads(out)
                require(row["sample"] == record["samples"][CLOCK.index(ms)] and
                        row["law"] == suite[case]["law"] and row["initial_product_ppm"] == ppm,
                        "single-case mismatch")
            examples.append(record)
        result["examples"] = examples
        results[case] = result
    bad = [[], ["suite", "extra"], ["other", "0", "0"], ["isomer", "0"], ["association", "0", "60001"],
           ["association", "1000001", "0"], ["isomer", "0", "1", "K"]]
    for malformed in ("-1", "+0", "00", "100.0", "NaN", "1e2", "", " 1", "4294967296"):
        bad.extend([["isomer", malformed, "0"], ["association", "0", malformed]])
    for args in bad:
        invoke(exe, args, 2)
    return dict(binary_sha256=sha(exe.read_bytes()), replay_sha256=sha(raw), bytes=len(raw),
                suite_wall_ns=[elapsed, second], gas_constant_j_mol_k=str(gas), rt_j_mol=str(rt),
                python=sys.version.split()[0], scipy=scipy.__version__, profiles=results,
                refused_cli=len(bad), single_case_checks=18)


if __name__ == "__main__":
    with localcontext() as ctx:
        ctx.prec = 90
        print(json.dumps(audit(Path(sys.argv[1]).resolve()), sort_keys=True, allow_nan=False))
