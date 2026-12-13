"""Reconstruct the diffusion closure from three pinned calibration cohorts only."""
import math
from pathlib import Path
from statistics import mean, stdev
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "adapters/md"))
from dimer import boundary, digest, encode, require, validate, LIMIT  # noqa: E402

EVIDENCE = ROOT / "research/evidence/G06.04"
PINS = {
    "train": "ebfc72249a643696d232f0612e163d281e7389d0107c98c4248178fc2d33a7f1",
    "small": "c63f1400d8ed228642f37aef112a5d5208c95eb0a48363cc67f9dbecb7b94c3a",
    "fine": "8f0a47f0cb6b89d444129e1b5ac9cee8d0fb0b351d0e5326755f758831506107",
}
RT = 1.380649e-23 * 6.02214076e23 * 300 / 1000  # kJ/mol
REFERENCE = RT / (40 * 5)  # nm²/ps


def cohort(name, pin, replay=False):
    data = boundary.decode((EVIDENCE / (name + ".json")).read_bytes(), LIMIT)
    require(digest(encode(validate(name, data))) == pin, "archived run changed")
    if replay:
        from dimer import execute
        require(encode(execute(name)) == encode(data), "live replay mismatch")
    return data["rows"]


def thermal(rows):
    # First four snapshots include the cold start and end of equilibration.
    pairs = [row["temperature_k_energy_kj_mol"] for row in rows]
    trace = [[mean(x) for x in zip(*frame)] for frame in zip(*pairs)]
    equilibrated = [mean(x) for x in zip(*trace[3:])]
    for observed, allowed in ((trace[3], 0.10), (equilibrated, 0.05)):
        for value, reference in zip(observed, (300, 1.5 * RT), strict=True):
            require(abs(value / reference - 1) <= allowed, "thermal moments")
    return dict(trace=trace, production=equilibrated,
                peak_errors=[max(x) for x in zip(*(row["peak_errors"] for row in rows))])


def estimate(rows):
    windows = [[(b - a) / 36 for a, b in row["msd_nm2"]] for row in rows]
    seeds = [mean(w) for w in windows]
    center = mean(seeds)
    se = stdev(seeds) / math.sqrt(len(seeds))
    width = 2.201 * se
    return dict(windows_nm2_ps=windows, seed_means_nm2_ps=seeds,
                window_means_nm2_ps=[mean(w) for w in zip(*windows)],
                mean_nm2_ps=center, standard_error_nm2_ps=se,
                interval_nm2_ps=[center-width, center+width],
                relative_half_width=width/center)


def calibrate(replay=False):
    results = {}
    seen = set()
    for name, pin in PINS.items():
        rows = cohort(name, pin, replay)
        seen.update(r["samples_sha256"] for r in rows)
        result = estimate(rows)
        result["moments"] = thermal(rows)
        rel = result["mean_nm2_ps"] / REFERENCE - 1
        require(abs(rel) <= {"train": 0.04, "small": 0.12, "fine": 0.05}[name],
                f"{name} coefficient error")
        result["relative_error"] = rel
        results[name] = result
    require(len(seen) == 36, "repeated trajectory")
    train = results["train"]
    require(all(abs(w/REFERENCE-1) <= 0.05 for w in train["window_means_nm2_ps"]),
            "window sensitivity")
    lower, upper = train["interval_nm2_ps"]
    require(lower > 0 and train["relative_half_width"] <= 0.05, "sampling error")
    center = train["mean_nm2_ps"]
    closure = dict(id="closure:HARMONY/gaussian-dimer/1", owner="HARMONY",
                   kind="diffusion_coefficient", evidence="synthetic_md",
                   training_sha256=PINS["train"], bath_k=300, friction_per_ps=5,
                   particle_da=20, particles_per_dimer=2, spring_kj_mol_nm2=1000,
                   rest_nm=0, interactions="intramolecular_only", composition="pure",
                   observable="center_of_mass_first_mode_attenuation", period_nm=2,
                   times_ps=[4, 8, 16], diffusion_m2_s=center * 1e-6,
                   sampling_95_m2_s=[lower*1e-6, upper*1e-6],
                   uncertainty="approximate_student_11df_across_12_seed_means")
    return dict(closure=closure, analytical_nm2_ps=REFERENCE, covers=lower <= REFERENCE <= upper,
                sensitivity_nm2_ps={k: v["mean_nm2_ps"] - center
                                     for k, v in results.items() if k != "train"},
                results=results)


if __name__ == "__main__":
    require(sys.argv[1:] in ([], ["--live"]), "usage: fit.py [--live]")
    sys.stdout.buffer.write(encode(calibrate("--live" in sys.argv)))
