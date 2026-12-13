"""Nominal isolation and refusal controls only. Never draws challenge coordinates."""

import json
from pathlib import Path
import subprocess
import sys


def require(ok, context):
    if not ok:
        raise ValueError(context)


def run(binary):
    exe = str(Path(binary).resolve())
    m = 9.1093837139e-31
    a = 7.2973525643e-3
    r = 10973731.568157
    p = 2.79284734463
    ports = {
        "direct": dict(mass_kg=m, alpha=a),
        "spectral": dict(mass_kg=m, rydberg_per_m=r),
        "moment": dict(mass_kg=m, proton_ratio=p),
        "pair": dict(mass_kg=m),
        "lookup": dict(mass_kg=m),
        "compensated": dict(rydberg_per_m=r),
    }
    refused = 0

    def invoke(args, data, ok=False):
        nonlocal refused
        payload = data if isinstance(data, bytes) else json.dumps(data).encode()
        q = subprocess.run([exe, *args], input=payload, capture_output=True, timeout=4)
        if ok:
            require(q.returncode == 0 and q.stdout and not q.stderr, args)
            return q.stdout
        require(q.returncode == 2 and q.stderr and not q.stdout, (args, payload[:110]))
        refused += 1

    control = [{"direct": ports["direct"]}]
    normal = invoke([], control, True)
    for mode, spec in ports.items():
        args = [] if mode == "direct" else ["--experiment", mode]
        packet = {mode: spec}
        (reading,) = json.loads(invoke(args, [packet], True))
        require(
            reading["request"] == packet
            and reading["experimental"] == (mode != "direct"),
            mode,
        )
        for other, fields in ports.items():
            if other != mode:
                invoke(args, [packet, {other: fields}])
        for k in spec:
            invoke(args, [{mode: {t: v for t, v in spec.items() if t != k}}])
            for bad in [None, True, 0, -1, "1", 1e-200, 1e200]:
                invoke(args, [{mode: {**spec, k: bad}}])
        for field in ("energies_j", "bohr_m", "profile", "mass_MeV", "seed", "fit"):
            invoke(args, [{mode: {**spec, field: 0}}])
        invoke(args, [{mode: list(spec.values())}])
        invoke(args, [packet] * 66)
        invoke(args, [])
        require(invoke([], control, True) == normal, "default changed")
    for args in [
        ["direct"],
        ["--experiment"],
        ["--experiment", "direct"],
        ["--experiment", "unknown"],
        ["--experiment", "pair", "extra"],
        ["--override", "alpha"],
    ]:
        invoke(args, control)
    for value in [
        b"",
        b" " * 16385,
        b"{}[]",
        b"null",
        b"\xff",
        b'[{"direct":{"mass_kg":9e-31,"alpha":0.0072,"alpha":0.0073}}]',
        b'[{"direct":{"mass_kg":9e-31,"alpha":1e-400}}]',
    ]:
        invoke([], value)
    print("Bad requests refused", refused, "six valid profiles and six default replays")


if __name__ == "__main__":
    require(len(sys.argv) == 2, "provide executable")
    run(sys.argv[1])
