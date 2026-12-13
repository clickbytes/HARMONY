"""Verify every issued trajectory, ledger and refusal from the Rust column."""
import json
from pathlib import Path
import subprocess
import sys
from time import perf_counter_ns

import mpmath as mp
from external import ROOT, external, sha
from oracle import (N, F, PROFILES, ACTIVE, EXTERNAL, CLOCK, FIELD, cells, bins, allowed_error,
                    discrepancy, permitted, mean_p, require)


def check_plan(key, run):
    name, n, hz = key
    speed = 10000 if name == "stiff" else int(name in ACTIVE)
    cfg = dict(profile=name, cells=n, steps_per_s=hz,
               diffusion_m2_s=0.0 if name in ("static", "exchange") else 0.01,
               forward_per_s=speed*0.15, reverse_per_s=speed*0.05,
               boundary_flux_mol_m2_s=([[0.002, 0.], [0.001, 0.]] if name == "boundary" else
                                       [[0., 0.], [0., 0.]]))
    require(run["plan"] == cfg, ("definition", key))
    require(run["steps"] == 2*hz and run["face_evaluations"] == 4*hz*(n+1)
            and run["pair_evaluations"] == 2*hz*n*int(name in ACTIVE), ("cost", key))
    for k in ("peak_local_balance_mol", "peak_species_balance_mol"):
        require(0 <= run[k] <= 1e-11, ("internal balance", key))


def compare(key, run, live=None):
    from extent import check_extents
    errors = fields_and_balances(key, run, live)
    errors["cell_extent_mol"] = check_extents(key, run)
    return errors


def fields_and_balances(key, run, live=None):
    check_plan(key, run)
    name, n, hz = key
    maximum = dict.fromkeys(("local_mol", "species_mol", "extent_mol", "port_mol",
                             "mass_g", "discrete", "common_discrete"), FIELD(0))
    initial = cells(name, n, FIELD(0))
    stocks = [mp.fsum(s[j] for s in initial)/n for j in (0, 1)]
    assigned = [0, 1, hz//10, hz//4, hz//2, hz, 2*hz]

    def track(k, v):
        require(mp.isfinite(v), ("nonfinite", k))
        maximum[k] = max(maximum.get(k, FIELD(0)), abs(v))

    for index, (step, row) in enumerate(zip(assigned, run["frames"], strict=True)):
        t = FIELD(step)/hz
        require(step == row["step"] and float(t) == row["elapsed_s"], "clock")
        values = [tuple(map(FIELD, pair)) for pair in row["concentration_mol_m3"]]
        faces = [tuple(map(FIELD, pair)) for pair in row["through_faces_mol"]]
        extent = list(map(FIELD, row["extent_mol"]))
        require(len(faces) == n+1 and len(values) == len(extent) == n and
                all(len(v) == 2 for v in [*values, *faces]), "dimensions")
        require(all(0 <= a <= 1 for pair in values for a in pair), "domain")
        if step == 0:
            require(not any(extent) and not any(x for pair in faces for x in pair), "initial ledger")
        if name not in ACTIVE:
            require(not any(extent), "spurious reaction")
        if name in ("exchange", "static"):
            require(not any(x for pair in faces for x in pair), "spurious transfer")
        target_extent = FIELD("0.5")-mean_p(name, t) if name in ACTIVE else FIELD(0)
        track("extent_mol", mp.fsum(extent)-target_extent)
        amounts = []
        for j, sign in ((0, -1), (1, 1)):
            for i, pair in enumerate(values):
                change = (pair[j]-initial[i][j])/n
                track("local_mol", change-faces[i][j]+faces[i+1][j]-sign*extent[i])
            for i in (range(n+1) if name == "boundary" else (0, n)):
                port = (2-FIELD(i)/n)*t/1000 if name == "boundary" and j == 0 else FIELD(0)
                track("port_mol", faces[i][j]-port)
            total = mp.fsum(pair[j] for pair in values)/n
            amounts.append(total)
            net = t/1000 if name == "boundary" and j == 0 else FIELD(0)
            track("species_mol", total-stocks[j]-net-sign*target_extent)
            track("species_mol", total-FIELD(row["species_mol"][j]))
            track("species_mol", total-stocks[j]-faces[0][j]+faces[-1][j]-sign*mp.fsum(extent))
        mass = 10*(sum(stocks)+(t/1000 if name == "boundary" else 0))
        track("mass_g", FIELD(row["solute_mass_g"])-mass)
        track("mass_g", 10*sum(amounts)-mass)
        peak = discrepancy(values, cells(name, n, t))
        track("discrete", peak)
        if step == 1:
            continue
        track("common_discrete", peak)
        clock_index = index-int(index > 1)
        require(t == FIELD(CLOCK[clock_index])/1000, "common time")
        if name in EXTERNAL and live is not None:
            reported = live[name, n][clock_index]
            track("external", discrepancy(values, list(zip(*reported, strict=True))))
        if name in ("coupled", "diffusion", "stiff"):
            truth = cells(name, n, t, True)
            track("continuous", discrepancy(values, truth))
            track("bins", discrepancy(bins(values), cells(name, 4, t, True)))
            if step == 2*hz:
                track("final", discrepancy(values, truth))
    limit = allowed_error(name, hz)
    if limit is not None:
        require(maximum["discrete"] <= limit, ("discrete", key, maximum["discrete"]))
    if name in EXTERNAL and live is not None:
        require(maximum["external"] <= limit, ("external", key, maximum["external"]))
    for field in ("local_mol", "species_mol", "extent_mol", "port_mol", "mass_g"):
        cap = {"mass_g": "1e-10", "port_mol": "1e-12"}.get(field, "1e-11")
        require(maximum[field] <= FIELD(cap), (field, key, maximum[field]))
    return maximum


def refinement(errors):
    result = {}
    for name in ("diffusion", "coupled"):
        time = []
        for n in N:
            for hz in F[1:-1]:
                a, b = [errors[name, n, k]["common_discrete"] for k in (hz, 2*hz)]
                require(b > 0 and FIELD("3.5") <= a/b <= FIELD("4.5"),
                        ("time refinement", name, n, hz, a, b))
                time.append(float(a/b))
        grid = []
        for n in N[:-1]:
            a, b = [errors[name, k, 800]["final"] for k in (n, 2*n)]
            require(b > 0 and FIELD("3.3") <= a/b <= FIELD("4.5"),
                    ("grid refinement", name, n, a, b))
            grid.append(float(a/b))
        accepted = {}
        for field in ("continuous", "bins"):
            passing = [n for n in N if errors[name, n, 800][field] <= FIELD("1e-5")]
            require(64 in passing and len(passing) < len(N), ("matching tolerance", name, field))
            accepted[field] = passing
        result[name] = dict(time_ratios=time, grid_ratios=grid, accepted_grids=accepted)
    return result


def invoke(exe, args, expected=0):
    start = perf_counter_ns()
    run = subprocess.run([exe, *args], cwd=ROOT, timeout=30, capture_output=True)
    wall_ns = perf_counter_ns()-start
    require(run.returncode == expected and bool(run.stdout) == (expected == 0) and
            bool(run.stderr) == (expected != 0), (args, run.returncode, run.stderr))
    return run.stdout, wall_ns


def classify(suite):
    yes = {(name, n, hz) for name in PROFILES for n in N for hz in F if permitted(name, n, hz)}
    no = [dict(profile=name, cells=n, steps_per_s=hz, reason="step_restriction")
          for name in PROFILES for n in N for hz in F if not permitted(name, n, hz)]
    require(suite["refusals"] == no and len(no) == 10, "refusals")
    runs = {}
    for run in suite["runs"]:
        plan = run["plan"]
        key = (plan["profile"], plan["cells"], plan["steps_per_s"])
        require(key in yes and key not in runs, ("coverage", key))
        runs[key] = run
    require(set(runs) == yes and len(yes) == 165, "coverage")
    return runs


def audit(exe):
    raw, wall = invoke(exe, ["suite"])
    replay, second = invoke(exe, ["suite"])
    require(raw == replay, "repeatability")
    suite = json.loads(raw)
    runs = classify(suite)
    bad = [[], ["suite", "extra"], ["other", "16", "100"], ["coupled", "16"],
           ["exchange", "16", "100", "s"], ["static", "4", "10"], ["exchange", "128", "100"]]
    for malformed in ("04", "-1", "+4", "4.", "100.0", "nan", "", "64 ", "4294967296"):
        bad.extend([["static", malformed, "100"], ["diffusion", "16", malformed]])
    for r in suite["refusals"]:
        bad.append([r["profile"], str(r["cells"]), str(r["steps_per_s"])])
    for args in bad:
        invoke(exe, args, 2)
    for name in PROFILES:
        single, _ = invoke(exe, [name, "16", "100"])
        require(json.loads(single) == runs[name, 16, 100], "standalone")
    explicit = [-4.5, 5.5]
    rate = (1500-500)*0.5
    require([0.5-0.01*rate, 0.5+0.01*rate] == explicit and sum(explicit) == 1, "Euler")
    live, diagnostic = external()
    errors = {key: compare(key, run, live) for key, run in runs.items()}
    trends = refinement(errors)
    peaks = {k: str(max(record[k] for record in errors.values() if k in record))
             for k in sorted(set().union(*errors.values()))}
    costs = {k: sum(row[k] for row in runs.values()) for k in
             ("steps", "face_evaluations", "pair_evaluations")}
    cases = [dict(profile=p, cells=n, steps_per_s=hz, errors={k: float(v) for k, v in data.items()})
             for (p, n, hz), data in errors.items()]
    return dict(binary_sha256=sha(exe.read_bytes()), suite_sha256=sha(raw), bytes=len(raw),
                suite_wall_ns=[wall, second], mpmath=mp.__version__, decimal_digits=mp.mp.dps,
                cases=cases, refusals=suite["refusals"], refused_cli=len(bad), single_cases=len(PROFILES),
                work=costs, explicit_stiff_counterexample=explicit, external=diagnostic,
                peaks=peaks, refinement=trends, frames=sum(len(r["frames"]) for r in runs.values()),
                cell_samples=sum(len(r["frames"])*key[1] for key, r in runs.items()),
                examples=[runs[p, 16, 100] for p in PROFILES])


if __name__ == "__main__":
    with mp.workdps(90):
        print(json.dumps(audit(Path(sys.argv[1]).resolve()), sort_keys=True, allow_nan=False))
