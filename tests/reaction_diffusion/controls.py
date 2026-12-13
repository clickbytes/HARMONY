"""Verify the comparison rejects false successes and corrupted conservation records."""
from copy import deepcopy
import json
from pathlib import Path
import sys
import mpmath as mp
from audit import classify, compare, invoke, require


def controls(exe):
    suite = json.loads(invoke(exe, ["suite"])[0])
    runs = classify(suite)
    refused = []

    def fail(label, function, *args):
        try:
            function(*args)
        except ValueError:
            refused.append(label)
        else:
            raise RuntimeError(("missed control", label))

    fail("missing stability refusal", classify, dict(suite, refusals=suite["refusals"][:-1]))
    fail("extra run", classify, dict(suite, runs=suite["runs"]+[suite["runs"][0]]))
    fail("missing run", classify, dict(suite, runs=suite["runs"][1:]))
    for profile in ("coupled", "stiff", "boundary", "impulse"):
        key = profile, 16, 100
        run = deepcopy(runs[key])
        compare(key, run)
        end = run["frames"][-1]
        changes = [
            ("clock", end, "elapsed_s", 3.),
            ("missing frame", run, "frames", run["frames"][:-1]),
            ("cost", run, "face_evaluations", 0),
            ("negative concentration", end["concentration_mol_m3"][0], 0, -1.e-16),
            ("invented stock", end["species_mol"], 0, end["species_mol"][0]+0.002),
            ("incorrect mass", end, "solute_mass_g", 5.),
            ("wrong local extent", end["extent_mol"], 0, end["extent_mol"][0]-1.e-4),
            ("invented face", end["through_faces_mol"][5], 0, 0.1),
            ("wrong coefficient", run["plan"], "diffusion_m2_s", 0.02),
            ("reported residual", run, "peak_local_balance_mol", 0.001),
        ]
        if profile == "boundary":
            for face in (0, 3, 16):
                ledger = end["through_faces_mol"][face]
                for label, multiplier in [("reverse", -1), ("omit", 0), ("duplicate", 2)]:
                    changes.append((f"{label} face {face}", ledger, 0, multiplier*ledger[0]))
        for description, obj, k, incorrect in changes:
            previous = obj[k]
            require(previous != incorrect, "ineffective control")
            obj[k] = incorrect
            fail(profile+" "+description, compare, key, run)
            obj[k] = previous
        compare(key, run)

    # Move P between cells and alter the intervening ledger to match.
    # Local balances and total mass cannot detect this profile error.
    key = "coupled", 16, 100
    run = deepcopy(runs[key])
    frame = run["frames"][-1]
    frame["concentration_mol_m3"][0][0] -= 0.001
    frame["concentration_mol_m3"][1][0] += 0.001
    frame["through_faces_mol"][1][0] += 0.001/16
    try:
        compare(key, run)
    except ValueError as exc:
        require(exc.args[0][0] == "discrete", "profile caught by wrong check")
        refused.append("balanced spatial error")
    else:
        raise RuntimeError("missed balanced spatial error")
    return refused


if __name__ == "__main__":
    with mp.workdps(90):
        print(json.dumps(controls(Path(sys.argv[1]).resolve())))
