"""Audit the sealed forecasts against disjoint trajectories and inertia."""
from datetime import datetime
import math
from pathlib import Path
from statistics import mean, stdev
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import fit  # noqa: E402
import forecast  # noqa: E402

encode, require, digest = fit.encode, fit.require, fit.digest
LOCK = "5ed0b2f2eac25a662c2374ba1a53e8f769ba38d70cdf38b1a10fefdd71ae2010"
TEST = "a37a73335248dfb334401345b098d19bd3decad5dc2987bf6849a2dd41cec928"


def lf(data):
    return digest(data.replace(b"\r\n", b"\n"))


def sealed():
    raw = (HERE / "forecast-lock.json").read_bytes()
    require(lf(raw) == LOCK, "forecast lock changed")
    lock = fit.boundary.decode(raw, 16384)
    for name, pin in lock["sha256_lf"].items():
        require(lf((fit.ROOT / name).read_bytes()) == pin, "changed input " + name)
    # This establishes local order, without claiming external timestamp attestation.
    when = datetime.fromisoformat(lock["as_of"].replace(" UTC", "+00:00"))
    logs = [fit.boundary.decode(line, 8192) for line in
            (fit.EVIDENCE / "checks.jsonl").read_bytes().splitlines()]
    for stamp, name, pin in lock["generated_utc_file_stdout_sha256"]:
        require(datetime.fromisoformat(stamp) < when and
                any(r["utc"] == stamp and r.get("observation") == name and
                    r["stdout_sha256"] == pin and r["exit"] == 0 for r in logs), "seal order")
    for name, pin in {**fit.PINS, "holdout": TEST}.items():
        runs = [r for r in logs if r["argv"] ==
                ["python", "-I", "-B", "adapters/md/dimer.py", name]]
        require(len(runs) >= 2 and
                all(r["exit"] == 0 and r["stdout_sha256"] == pin for r in runs),
                "recorded repeat")
        if name == "holdout":
            require(all(datetime.fromisoformat(r["utc"]) > when for r in runs), "early test")
    return lock


def characteristic(q, t):
    """Continuous and discrete equilibrium COM displacement references."""
    h = t + math.expm1(-5*t)/5
    inertial = math.exp(-q*q*fit.REFERENCE*h)
    # For a force-free COM the middle update trapezoidally sums velocities.
    # Their lag-j covariance is (RT/M) alpha**j. Accumulate off-diagonals
    # once via a recurrence, with half weights at the two ends.
    dt = 0.01
    n = round(t/dt)
    a = math.exp(-5*dt)
    total = prior = 0.0
    for j in range(n+1):
        weight = 0.5 if j in (0, n) else 1.0
        total += weight**2 + 2*weight*prior
        prior = a * (weight + prior)
    discrete = math.exp(-0.5*q*q*(fit.RT/40)*dt**2*total)
    return inertial, discrete


def compare(targets, moments):
    predictions = targets["column"]["forecasts"]
    results = []
    for i, t in enumerate((4, 8, 16, 0.2)):
        short = i == 3
        mode = 4 if short else 1
        exact, discrete = characteristic(mode*math.pi, t)
        ys = [row["attenuation"][i] for row in moments]
        y = mean(ys)
        pred = targets["short_probe_excluded"] if short else predictions[i]["attenuation"]
        error = abs(pred-y)
        require(abs(y-exact) <= 0.03, "held-out inertial check")
        point = dict(time_ps=t, harmonic=mode, seed_mean=y, se=stdev(ys)/math.sqrt(len(ys)),
                     inertial=exact, discrete=discrete, inertial_error=abs(y-exact),
                     integrator_shift=discrete-exact, diffusion=pred, error=error,
                     within_scope=not short)
        if short:
            require(error > 0.10, "missing breakdown at short wavelength")
        else:
            baseline_error = abs(predictions[i]["persistence"] - y)
            require(error <= 0.04 and error < baseline_error, "transfer failure")
            low, high = predictions[i]["sampling_95"]
            point.update(persistence_error=baseline_error,
                         inside_coefficient_only_band=low <= y <= high)
        results.append(point)
    return results


def audit(live=False):
    lock = sealed()
    observed = fit.calibrate(live)
    prediction = forecast.forecasts()
    for name, value in (("calibration", observed), ("forecast", prediction)):
        saved = fit.boundary.decode((fit.EVIDENCE / (name+".json")).read_bytes(), 65536)
        require(encode(value) == encode(saved), "frozen output mismatch")
    rows = fit.cohort("holdout", TEST, live)
    training = [r for name, pin in fit.PINS.items() for r in fit.cohort(name, pin)]
    require(len({x["samples_sha256"] for x in training+rows}) == 48, "duplicate trace")
    return dict(sealed_files=len(lock["sha256_lf"]), sealed_sha256_lf=LOCK,
                holdout_sha256=TEST, holdout_moments=fit.thermal(rows),
                trajectories=len(training+rows), steps=sum(r["steps"] for r in training+rows),
                comparison=compare(prediction, rows))


if __name__ == "__main__":
    require(sys.argv[1:] in ([], ["--live"]), "usage: audit.py [--live]")
    sys.stdout.buffer.write(encode(audit("--live" in sys.argv)))
