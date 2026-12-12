"""Local external reference for one sealed synthetic column. No plugin loading."""
from decimal import Decimal, InvalidOperation
from hashlib import sha256
from importlib.metadata import distribution
import json
import math
import os
from pathlib import Path
import platform
import subprocess
import sys

PIN = {
    "python": "3.14.7",
    "machine": "AMD64",
    "executable": "4942b86a6597e5aee0128daa00050ed79bc21f6e709a78eb19cbfeb0c2f39ac9",
    "runtime": "0f9857ffdfe010fe6b99328d58c2e3c7472ce75f336bf9c2ad9bd5bca3bce700",
    "numpy": {
        "version": "2.5.4",
        "files": 428,
        "sources": "2d6c30ec00282446f1bcdd9772fd90b932dec9ccc2978c22e1b2c2c585c8ea36",
        "license": "a804dff0ead9fadc5293456410bcbfc32bf024be9c4513459663fb7b442d2341"
    },
    "scipy": {
        "version": "1.18.1",
        "files": 1095,
        "sources": "90d9f87e7ba4a5de9decb44c2fe9648c3917b203b11f9e9cf3820bc5f9576c88",
        "license": "f0f5c56b298ec9795df1199edc328a987242716d14a1bde6813112e22dc15f99"
    }
}
RELEASE = "harmony.external.column/1"
SOURCE = Path(__file__).resolve()
CELLS = (4, 8, 16, 32, 64)
CLOCK = [0.0, 0.1, 0.25, 0.5, 1.0, 2.0]
CASES = {
    # D, forward, reverse, relative amplitude of the initial cosine
    "static": (0.0, 0.0, 0.0, 0.25),
    "exchange": (0.0, 0.15, 0.05, 0.0),
    "diffusion": (0.01, 0.0, 0.0, 0.25),
    "coupled": (0.01, 0.15, 0.05, 0.25),
}
UNITS = {"length": "m", "time": "s", "concentration": "mol/m3"}
LIMIT = 65536
TIMEOUT = 15.0


class Refused(ValueError):
    """No usable result was obtained."""


def require(condition, reason):
    if not condition:
        raise Refused(reason)


def digest(data):
    return sha256(data).hexdigest()


def encode(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)
            + "\n").encode("ascii")


def _unique(items):
    result = {}
    for key, value in items:
        require(key not in result, "duplicate key")
        result[key] = value
    return result


def _number(token):
    # Compare decimal values, allowing only equivalent spellings of the
    # shortest round-trip decimal. Check before canonicalization and hashing.
    value = float(token)
    require(math.isfinite(value), "nonfinite number")
    try:
        require(Decimal(token) == Decimal(repr(value)), "decimal precision loss")
    except InvalidOperation as exc:
        raise Refused("invalid decimal exponent") from exc
    return value


def decode(raw, limit):
    require(type(raw) is bytes and 0 < len(raw) <= limit, "document length")
    try:
        value = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique, parse_float=_number)
        require(type(value) is dict, "root object")
        encode(value)  # Reject nonfinite JSON extensions and overflow.
        return value
    except Refused:
        raise
    except (ValueError, RecursionError, OverflowError) as exc:
        raise Refused("malformed document") from exc


def validate(request):
    require(type(request) is dict and set(request) == {"format", "profile", "cells", "units"},
            "request fields")
    require(request["format"] == RELEASE and request["units"] == UNITS, "format or units")
    require(type(request["cells"]) is int and request["cells"] in CELLS, "grid")
    require(type(request["profile"]) is str and request["profile"] in CASES, "profile")
    return request


def stamp(path):
    return digest(path.read_bytes())


def library(name):
    package = distribution(name)
    entries = []
    for f in package.files:
        path = f.as_posix()
        if path.startswith((name + "/", name + ".libs/")) and f.suffix in (".dll", ".pyd", ".py"):
            entries.append(path + " " + stamp(Path(f.locate())))
    licenses = sorted((f for f in package.files
                       if ".dist-info/" in str(f) and f.name.lower().startswith("license")),
                      key=lambda f: len(str(f)))
    require(licenses, "missing license")
    return dict(version=package.version, files=len(entries),
                sources=digest(("\n".join(sorted(entries)) + "\n").encode("utf-8")),
                license=stamp(Path(licenses[0].locate())))


def interpreter():
    require(sys.implementation.name == "cpython" and os.name == "nt" and sys.executable,
            "unsupported interpreter")
    info = dict(python=platform.python_version(), machine=platform.machine(),
                executable=stamp(Path(sys.executable)),
                runtime=stamp(Path(sys.base_prefix) / "python314.dll"))
    require(all(v == PIN[k] for k, v in info.items()), "interpreter mismatch")
    return info


def check_environment():
    actual = dict(interpreter(), numpy=library("numpy"), scipy=library("scipy"))
    require(actual == PIN, "solver installation mismatch")


def settings(request):
    d, forward, reverse, amplitude = CASES[request["profile"]]
    # Resolve fast grid modes even if the input excites only a slow cosine.
    decay_bound = 4*d*request["cells"]**2 + forward + reverse
    return dict(engine="external:scipy.integrate.solve_ivp", method="DOP853",
                max_step_s=1.0/max(0.5, decay_bound),
                clock_s=CLOCK, rtol=1e-12, atol_mol_m3=1e-14,
                length_m=1.0, section_m2=1.0, boundary="sealed",
                amplitude_mol_m3=amplitude, mean_p_mol_m3=0.5,
                total_mol_m3=1.0, diffusion_m2_s=d,
                forward_per_s=forward, reverse_per_s=reverse)


def solve(request):
    """Worker only. Two independently advanced species and conservative faces."""
    validate(request)
    require(sys.flags.isolated and sys.dont_write_bytecode, "worker interpreter flags")
    check_environment()
    import numpy as np
    import scipy
    from scipy.integrate import solve_ivp
    for name, module in (("numpy", np), ("scipy", scipy)):
        package = distribution(name)
        expected = Path(package.locate_file(name + "/__init__.py")).resolve()
        require(module.__version__ == PIN[name]["version"] and
                Path(module.__file__).resolve() == expected, "import mismatch")

    cfg = settings(request)
    n = request["cells"]
    dx = cfg["length_m"] / n
    # Integrate the starting cosine over faces to get cell averages.
    faces = np.linspace(0.0, math.pi, n + 1)
    p = cfg["mean_p_mol_m3"] + cfg["amplitude_mol_m3"] * np.diff(np.sin(faces)) / (math.pi / n)
    initial = np.stack((p, cfg["total_mol_m3"] - p))

    def rhs(_, state):
        values = state.reshape(2, n)
        flux = -cfg["diffusion_m2_s"] * np.diff(values, axis=1) / dx
        change = np.zeros_like(values)
        change[:, :-1] -= flux / dx
        change[:, 1:] += flux / dx
        net = cfg["forward_per_s"] * values[0] - cfg["reverse_per_s"] * values[1]
        change[0] -= net
        change[1] += net
        return change.ravel()

    trajectory = solve_ivp(rhs, (CLOCK[0], CLOCK[-1]), initial.ravel(),
                           method=cfg["method"], t_eval=CLOCK, max_step=cfg["max_step_s"],
                           atol=cfg["atol_mol_m3"], rtol=cfg["rtol"])
    require(trajectory.success and trajectory.status == 0 and
            np.array_equal(trajectory.t, CLOCK) and trajectory.y.shape == (2 * n, len(CLOCK)),
            "incomplete integration")
    return dict(evaluations=int(trajectory.nfev),
                samples_mol_m3=trajectory.y.T.reshape(len(CLOCK), 2, n).tolist())


def validate_result(request, result):
    require(set(result) == {"evaluations", "samples_mol_m3"}, "result fields")
    work = result["evaluations"]
    require(type(work) is int and work > 0, "work count")
    rows = result["samples_mol_m3"]
    n = request["cells"]
    require(type(rows) is list and len(rows) == len(CLOCK), "output clock")
    for pair in rows:
        require(type(pair) is list and len(pair) == 2, "species count")
        for species in pair:
            require(type(species) is list and len(species) == n, "cell count")
            require(all(type(x) is float and 0 <= x <= 1 for x in species), "concentration")
        require(all(abs(p + q - 1) <= 1e-11 for p, q in zip(*pair, strict=True)), "cell total")
        require(abs(math.fsum(pair[0] + pair[1]) / n - 1) <= 1e-11, "inventory")
    return result


def code_hash():
    return digest(SOURCE.read_bytes().replace(b"\r\n", b"\n"))


def _invoke(request, seconds=TIMEOUT):
    validate(request)
    require(0 < seconds <= TIMEOUT, "invalid deadline")
    interpreter()
    env = {k: os.environ[k] for k in ("SystemRoot", "WINDIR", "TEMP", "TMP") if k in os.environ}
    env.update(OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1")
    try:
        job = subprocess.run([sys.executable, "-I", "-B", str(SOURCE), "--worker"],
                             input=encode(request), cwd=SOURCE.parent, env=env,
                             capture_output=True, timeout=seconds, check=False, shell=False)
    except subprocess.TimeoutExpired as exc:
        raise Refused("external worker timed out") from exc
    if job.returncode == 2 and job.stderr == b"installation mismatch\n":
        raise Refused("solver installation mismatch")
    require(job.returncode == 0 and not job.stderr, "external worker failed")
    result = validate_result(request, decode(job.stdout, LIMIT))
    require(job.stdout == encode(result), "noncanonical worker output")
    return result


def envelope(request, result, source):
    cfg = settings(request)
    return dict(format="harmony.external.result/1", request=request,
                environment=PIN, settings=cfg, result=result,
                sha256=dict(request=digest(encode(request)), settings=digest(encode(cfg)),
                            environment=digest(encode(PIN)), adapter_lf=source,
                            result=digest(encode(result))))


def run(raw):
    """Return one deterministic JSON record, including the complete request."""
    request = validate(decode(raw, 1024))
    source = code_hash()
    result = _invoke(request)
    require(source == code_hash(), "adapter changed during solve")
    return encode(envelope(request, result, source))


def replay(raw):
    """Recompute and compare the entire canonical record, including work."""
    previous = decode(raw, LIMIT)
    request = validate(previous.get("request"))
    result = previous.get("result")
    require(type(result) is dict, "missing result")
    validate_result(request, result)
    canonical = encode(previous)
    require(canonical == encode(envelope(request, result, code_hash())), "artifact mismatch")
    current = run(encode(request))
    require(canonical == current, "different replay")
    return current


def main(args):
    require(len(args) == 1 and args[0] in ("run", "replay", "--worker"), "expected run or replay")
    limit = LIMIT if args[0] == "replay" else 1024
    raw = sys.stdin.buffer.read(limit + 1)
    if args[0] == "--worker":
        request = validate(decode(raw, limit))
        return encode(validate_result(request, solve(request)))
    return replay(raw) if args[0] == "replay" else run(raw)


if __name__ == "__main__":
    try:
        data = main(sys.argv[1:])
    except (Refused, OSError, ImportError) as exc:
        if sys.argv[1:] == ["--worker"]:
            message = "installation mismatch" if str(exc) == "solver installation mismatch" else "worker refused"
        else:
            message = str(exc) if isinstance(exc, Refused) else "unavailable local installation"
        sys.stderr.buffer.write((message + "\n").encode("ascii"))
        raise SystemExit(2)
    sys.stdout.buffer.write(data)
