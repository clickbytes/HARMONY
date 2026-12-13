"""A local, fixed-cohort OpenMM Reference worker for the Gaussian dimer pilot."""
from hashlib import sha256
from io import BytesIO
import math
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from zipfile import ZipFile

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[1] / "external"))
import adapter as boundary  # noqa: E402

require, encode, digest = boundary.require, boundary.encode, boundary.digest
WHEEL = "291e40e9977e4c02c116d91d6dae586a8668135f3dece50a682c47b129b2cc8c"
SIZE = 13166129
GIT = "b399af4725573963b46d6c1083fdcf7a37615857"
# First seed, initial cube edge in nm, steps per ps
BATCH = {"train": (1, 2, 100), "small": (101, 1, 100),
         "fine": (201, 2, 200), "holdout": (301, 2, 100)}
# Use integer tenths of a ps throughout the clock.
TICKS = (0, 2, 20, 40, 42, 60, 80, 120, 140, 200)
FORMAT = "harmony.gaussian-dimer/1"
LIMIT = 131072


def settings(name):
    require(type(name) is str and name in BATCH, "unassigned cohort")
    first, edge, rate = BATCH[name]
    return dict(format=FORMAT, batch=name, engine="external:OpenMM/Reference",
                wheel_sha256=WHEEL, revision=GIT, integrator="LangevinMiddle",
                bath_k=300, gamma_per_ps=5, bead_da=20, k_kj_mol_nm2=1000,
                initial_bond_nm=0.02, edge_nm=edge, dimers=(4 * edge)**3,
                steps_per_ps=rate, clock_ps=[t/10 for t in TICKS],
                seeds=list(range(first, first+12)), images=False, constraints=False)


def wheel_data():
    name = os.environ.get("HARMONY_OPENMM_WHEEL", "")
    path = Path(name)
    require(path.is_absolute() and len(path.drive) == 2 and path.suffix == ".whl",
            "expected a local wheel")
    with path.open("rb") as stream:
        raw = stream.read(SIZE + 1)
    require(len(raw) == SIZE and digest(raw) == WHEEL, "wheel digest")
    return raw


def modules(raw):
    """Only invoked inside the isolated worker in fresh temporary storage."""
    require(sys.flags.isolated and sys.dont_write_bytecode, "worker interpreter flags")
    require(len(raw) == SIZE and digest(raw) == WHEEL, "wheel digest")
    boundary.interpreter()
    pin = boundary.PIN["numpy"]
    require(boundary.library("numpy") == pin, "NumPy installation")
    import numpy as np
    require(np.__version__ == pin["version"] and Path(np.__file__).resolve() ==
            Path(boundary.distribution("numpy").locate_file("numpy/__init__.py")).resolve(),
            "NumPy import")
    folder = Path.cwd() / "core"
    folder.mkdir()
    plugins = folder / "empty"
    plugins.mkdir()
    os.environ["OPENMM_PLUGIN_DIR"] = str(plugins)
    with ZipFile(BytesIO(raw)) as archive:
        files = [f for f in archive.namelist()
                 if (f.startswith("openmm/") and not f.startswith("openmm/app/")
                     and (f.endswith(".py") or f.startswith("openmm/_openmm.")))
                 or (f.startswith("OpenMM.libs/lib/") and "/plugins/" not in f
                     and f.endswith(".dll"))]
        require(len(files) == 25, "wheel layout")
        for f in files:
            archive.extract(f, folder)
    sys.path.insert(0, str(folder))
    import openmm as mm
    require(mm.__version__ == "8.6.1" and mm.version.git_revision == GIT and
            Path(mm.__file__).resolve() == folder / "openmm/__init__.py" and
            not mm.pluginLoadedLibNames and mm.Platform.getNumPlatforms() == 1 and
            mm.Platform.getPlatform(0).getName() == "Reference", "OpenMM installation")
    return np, mm


def prepare(np, mm, plan, seed):
    n = plan["dimers"]
    # Centers lie on the regular grid. Only neighboring entries in the array
    # are bonded. No interaction with the observation cube or other dimers.
    width = 4 * plan["edge_nm"]
    centers = (np.indices((width,) * 3).reshape(3, -1).T + 0.5) / 4
    x = np.repeat(centers, 2, axis=0)
    x[::2, 0] -= plan["initial_bond_nm"] / 2
    x[1::2, 0] += plan["initial_bond_nm"] / 2
    system = mm.System()
    spring = mm.HarmonicBondForce()
    for i in range(n):
        system.addParticle(plan["bead_da"])
        system.addParticle(plan["bead_da"])
        spring.addBond(2*i, 2*i+1, 0.0, plan["k_kj_mol_nm2"])
    system.addForce(spring)
    dt = 1 / plan["steps_per_ps"]
    method = mm.LangevinMiddleIntegrator(plan["bath_k"], plan["gamma_per_ps"], dt)
    method.setRandomNumberSeed(seed)
    context = mm.Context(system, method, mm.Platform.getPlatformByName("Reference"))
    context.setPositions(x)
    context.setVelocities(np.zeros_like(x))
    return context, method


def sample(np, mm, context, plan, state_hash, steps, tick):
    u = mm.unit
    frame = context.getState(positions=True, velocities=True, forces=True, energy=True,
                             enforcePeriodicBox=False)
    require(frame.getStepCount() == steps, "step count")
    clock_error = abs(frame.getTime().value_in_unit(u.picosecond) - tick / 10)
    x = frame.getPositions(asNumpy=True).value_in_unit(u.nanometer)
    v = frame.getVelocities(asNumpy=True).value_in_unit(u.nanometer/u.picosecond)
    f = frame.getForces(asNumpy=True).value_in_unit(u.kilojoule_per_mole/u.nanometer)
    for a in (x, v, f):
        require(a.shape == (2*plan["dimers"], 3) and np.isfinite(a).all(), "solver state")
    for a in (x, v):
        state_hash.update(a.astype("<f8", copy=False).tobytes())
    dr = x[1::2] - x[::2]
    k = plan["k_kj_mol_nm2"]
    force_error = max(np.max(abs(f[::2] - k*dr)), np.max(abs(f[1::2] + k*dr)))
    potential = frame.getPotentialEnergy().value_in_unit(u.kilojoule_per_mole)/plan["dimers"]
    energy_error = abs(0.5 * k * (dr**2).sum(axis=1).mean() - potential)
    temp = float(plan["bead_da"] * np.mean(v**2) / 0.00831446261815324)
    return (x[1::2]+x[::2])/2, [temp, potential], (clock_error, energy_error, force_error)


def trajectory(np, mm, plan, seed):
    context, method = prepare(np, mm, plan, seed)
    previous = 0
    history = sha256()
    centers, trace, peak = {}, [], np.zeros(3)
    for tick in TICKS:
        steps = tick * plan["steps_per_ps"] // 10
        if steps > previous:
            method.step(steps-previous)
        centers[tick], moments, error = sample(np, mm, context, plan, history, steps, tick)
        trace.append(moments)
        peak = np.maximum(peak, error)
        previous = steps
    row = dict(seed=seed, steps=previous, samples_sha256=history.hexdigest(),
               temperature_k_energy_kj_mol=trace, peak_errors=peak.tolist())
    if plan["batch"] == "holdout":
        row["attenuation"] = [float(np.cos(q * math.pi * (centers[t]-centers[40])).mean())
                              for q, t in ((1, 80), (1, 120), (1, 200), (4, 42))]
    else:
        row["msd_nm2"] = [[float(((centers[a+d]-centers[a])**2).sum(axis=1).mean())
                           for d in (20, 80)] for a in (40, 120)]
    return row


def vector(seq, count, low=0, high=math.inf):
    require(type(seq) is list and len(seq) == count and
            all(type(x) is float and math.isfinite(x) and low <= x <= high for x in seq),
            "numeric record")


def validate(name, record):
    plan = settings(name)
    require(type(record) is dict and set(record) == {"settings", "rows"} and
            encode(record["settings"]) == encode(plan), "settings")
    rows = record["rows"]
    require(type(rows) is list and len(rows) == 12, "seed count")
    hashes = set()
    for seed, row in zip(plan["seeds"], rows, strict=True):
        field = "attenuation" if name == "holdout" else "msd_nm2"
        require(type(row) is dict and set(row) == {
            "seed", "steps", "samples_sha256", "temperature_k_energy_kj_mol", "peak_errors", field
        }, "row fields")
        require(type(row["seed"]) is int and row["seed"] == seed and
                type(row["steps"]) is int and row["steps"] == 20*plan["steps_per_ps"], "clock")
        tag = row["samples_sha256"]
        require(type(tag) is str and len(tag) == 64 and
                all(c in "0123456789abcdef" for c in tag) and tag not in hashes, "sample hash")
        hashes.add(tag)
        vector(row["peak_errors"], 3)
        require(all(x <= y for x, y in zip(row["peak_errors"], (1e-9, 1e-10, 1e-10))),
                "clock, energy or force error")
        trace = row["temperature_k_energy_kj_mol"]
        require(type(trace) is list and len(trace) == len(TICKS), "trace length")
        for point in trace:
            vector(point, 2)
        require(trace[0][0] == 0 and abs(trace[0][1] - 0.2) <= 1e-10, "cold start")
        if field == "attenuation":
            vector(row[field], 4, -1, 1)
        else:
            require(type(row[field]) is list and len(row[field]) == 2, "window count")
            for pair in row[field]:
                vector(pair, 2)
    return record


def execute(name, timeout=60):
    settings(name)
    boundary.interpreter()
    env = {k: os.environ[k] for k in ("SystemRoot", "WINDIR", "TEMP", "TMP") if k in os.environ}
    env.update(PATH=str(Path(os.environ["SystemRoot"]) / "System32"), OPENMM_CPU_THREADS="1",
               OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1")
    raw = wheel_data()
    with tempfile.TemporaryDirectory(prefix="harmony-dimer-") as work:
        result = subprocess.run([sys.executable, "-I", "-B", str(HERE), "_worker", name],
                                cwd=work, env=env, input=raw, capture_output=True, timeout=timeout)
    require(result.returncode == 0 and not result.stderr,
            f"worker failed ({result.returncode}, stderr SHA-256 {digest(result.stderr)})")
    record = boundary.decode(result.stdout, LIMIT)
    require(encode(record) == result.stdout, "noncanonical worker data")
    return validate(name, record)


def worker(name):
    plan = settings(name)
    raw = sys.stdin.buffer.read(SIZE+1)
    np, mm = modules(raw)
    rows = [trajectory(np, mm, plan, seed) for seed in plan["seeds"]]
    return validate(name, dict(settings=plan, rows=rows))


if __name__ == "__main__":
    try:
        if len(sys.argv) == 3 and sys.argv[1] == "_worker":
            result = worker(sys.argv[2])
        else:
            require(len(sys.argv) == 2, "expected one cohort name")
            result = execute(sys.argv[1])
        sys.stdout.buffer.write(encode(result))
    except (ValueError, OSError, subprocess.SubprocessError) as error:
        print(f"Refused: {error}", file=sys.stderr)
        sys.exit(2)
