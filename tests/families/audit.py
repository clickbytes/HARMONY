"""Independent analytical and exact rational controls, separate from the native runner."""

from copy import deepcopy
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time

from jsonschema import Draft202012Validator
from mpmath import mp

ROOT = Path(__file__).resolve().parents[2]
MODELS = ROOT / "knowledge/models"
mp.dps = 75
N = (8, 16, 32, 64, 128, 256)


def source(name):
    return json.loads((MODELS / name).read_bytes())


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def strict_number(x):
    assert isinstance(x, (int, float)) and not isinstance(x, bool)
    return mp.mpf(x)


def spring(data, run):
    p = data["parameters"]
    m = mp.mpf(p["mass_g"]) / 1000
    k = mp.mpf(p["stiffness_n_per_m"])
    omega = mp.sqrt(k / m)
    x0 = mp.mpf(p["displacement_mm"]) / 1000
    v0 = mp.mpf(p["velocity_mm_per_s"]) / 1000
    e0 = (k * x0 * x0 + m * v0 * v0) / 2
    n = p["steps_per_s"]
    steps = p["duration_s"] * n
    assert run["kind"] == "ode" and run["method"] == "velocity_verlet"
    assert run["steps_per_s"] == n and run["force_evaluations"] == steps + 1
    assert abs(strict_number(run["omega_rad_per_s"]) - omega) < mp.mpf("1e-14")
    assert len(run["samples"]) == steps + 1
    prior = initial = mp.atan2(-v0 / omega, x0)
    turns = 0
    worst = [mp.mpf(0)] * 4
    diag = mp.mpf(0)
    plot = []
    for i, sample in enumerate(run["samples"]):
        assert sample["step"] == i
        theta = omega * i / n
        co, si = mp.cos(theta), mp.sin(theta)
        x = x0 * co + v0 * si / omega
        v = v0 * co - x0 * omega * si
        actual_x, actual_v = map(strict_number, [sample["x_m"], sample["v_m_per_s"]])
        e = (k * actual_x**2 + m * actual_v**2) / 2
        # Unwrap with a separate absolute-angle branch count.
        raw = mp.atan2(-actual_v / omega, actual_x)
        if raw - prior < -mp.pi:
            turns += 1
        phase = raw + 2 * mp.pi * turns - initial
        prior = raw
        diag = max(
            diag,
            abs(strict_number(sample["phase_advance_rad"]) - phase),
            abs(strict_number(sample["energy_j"]) - e),
        )
        errors = (
            abs(x - actual_x),
            abs(v - actual_v),
            abs(theta - phase),
            abs(e - e0) / e0,
        )
        worst = list(map(max, worst, errors))
        if i % (n // 4) == 0:
            plot.append(
                [float(actual_x), float(x), float(phase - theta), float((e - e0) / e0)]
            )
        if i == n:
            # At 1 s the displaced spring has nonzero velocity. A sign reversal
            # preserves energy and spoils the velocity prediction.
            assert (k * actual_x**2 + m * (-actual_v) ** 2) / 2 == e
            assert abs(v + actual_v) > mp.mpf(".05")
    for field, target in [
        ("peak_relative_energy_error", worst[3]),
        ("endpoint_energy_change_j", e - e0),
        ("peak_phase_error_rad", worst[2]),
    ]:
        diag = max(diag, abs(strict_number(run[field]) - target))
    assert diag <= mp.mpf("1e-11")
    if n == N[-1]:
        assert all(
            error <= mp.mpf(tol)
            for error, tol in zip(
                worst, ("3e-5", "6e-5", "2.5e-4", "2e-5"), strict=True
            )
        )
    return dict(
        steps_per_s=n,
        force_evaluations=steps + 1,
        peak_x_m=float(worst[0]),
        peak_v_m_per_s=float(worst[1]),
        peak_phase_rad=float(worst[2]),
        peak_relative_energy=float(worst[3]),
        signed_endpoint_energy_j=float(e - e0),
        max_diagnostic_mismatch=float(diag),
        samples_4hz=plot,
    )


def wrong_clock():
    # Keep the norm exact up to reference precision while the clock runs 1% fast.
    errors = []
    for i in range(129):
        angle = mp.mpf(i) / 2
        wrong = angle * mp.mpf("1.01")
        x = mp.cos(wrong) / 8
        v = -mp.sin(wrong) / 4
        errors.append((abs(4 * x * x + v * v - mp.mpf(1) / 16), abs(wrong - angle)))
    assert max(a for a, b in errors) < mp.mpf("1e-65")
    assert max(b for a, b in errors) > mp.mpf(".63")
    return dict(
        max_energy_error_j=float(max(a for a, b in errors)),
        peak_phase_rad=float(max(b for a, b in errors)),
    )


def dc(data, report):
    p = data["parameters"]
    voltage = F(p["source_mv"], 1000)
    a, b = p["resistance_ohm"]
    current = voltage / (a + b)
    expected = dict(
        current_a=current,
        junction_v=current * b,
        drops_v=[current * a, current * b],
        resistor_absorption_w=[current**2 * a, current**2 * b],
        source_absorption_w=-current * voltage,
    )
    assert (
        report["kind"] == "algebraic"
        and report["method"] == "nodal_conductance"
        and report["linear_solves"] == 1
    )
    assert not report["checked_candidate"] and report["candidate_sha256"] is None
    state = report["state"]
    assert set(state) == set(expected)

    def check(value, target):
        assert not isinstance(value, bool)
        d = abs(F(value) - target)
        tol = F(2, 10**12) * (1 + abs(target))
        assert d <= tol, (value, target)
        return float(d / tol)

    errors = []
    for key, ref in expected.items():
        if isinstance(ref, list):
            errors.extend(check(x, y) for x, y in zip(state[key], ref, strict=True))
        else:
            errors.append(check(state[key], ref))
    for value in report["residuals"].values():
        errors.append(check(value, F(0)))
    return dict(input=p, state=state, max_fraction_of_tolerance=max(errors))


def main(exe, work):
    src = work / "input.json"
    saved = work / "trace.json"
    candidate = work / "candidate.json"
    successes = refusals = 0
    manuals = {}
    for filename in ["mechanics/spring.schema.json", "electrical/series.schema.json"]:
        schema = source(filename)
        Draft202012Validator.check_schema(schema)
        manuals[schema["properties"]["model"]["const"]] = Draft202012Validator(schema)

    def cli(*args, valid=True):
        nonlocal successes, refusals
        result = subprocess.run([exe, *args], capture_output=True, timeout=10, cwd=work)
        if valid:
            assert result.returncode == 0 and not result.stderr, (args, result.stderr)
            successes += 1
        else:
            assert result.returncode == 2 and result.stderr and not result.stdout, args
            refusals += 1
        return result.stdout

    def execute(data):
        manuals[data["model"]].validate(data)
        raw = json.dumps(data, sort_keys=True).encode()
        src.write_bytes(raw)
        t0 = time.perf_counter()
        output = cli("run", src)
        elapsed = time.perf_counter() - t0
        saved.write_bytes(output)
        assert json.loads(cli("replay", src, saved)) == {"matching_replay": True}
        saved.write_bytes(output[:-1])
        cli("replay", src, saved, valid=False)
        doc = json.loads(output)
        assert doc["input_sha256"] == sha(raw) and doc["provenance"] == "synthetic"
        assert doc["engine"] == "native_rust" and doc["model"] == data["model"]
        assert doc["format"] == "harmony.family-result/1" and src.read_bytes() == raw
        return doc["result"], dict(
            input_sha256=sha(raw),
            output_sha256=sha(output),
            bytes=len(output),
            wall_s=round(elapsed, 6),
        )

    cases = {}
    for name in ("displaced", "moving"):
        data = source("mechanics/" + name + ".json")
        records = []
        for n in N:
            data["parameters"]["steps_per_s"] = n
            result, meta = execute(data)
            row = meta | spring(data, result)
            if records:
                for key in ["peak_phase_rad", "peak_relative_energy"]:
                    assert records[-1][key] >= 3 * row[key], (name, n, key)
            records.append(row)
        cases[name] = records
    still = source("mechanics/displaced.json")
    still["parameters"].update(displacement_mm=0, steps_per_s=8, duration_s=1)
    rest, _ = execute(still)
    assert (
        rest["peak_relative_energy_error"] is None
        and rest["peak_phase_error_rad"] is None
    )
    for sample in rest["samples"]:
        assert (
            sample["phase_advance_rad"] is None
            and sample["energy_j"] == sample["x_m"] == sample["v_m_per_s"] == 0
        )
    candidate.write_bytes(b"{}")
    cli("check", src, candidate, valid=False)
    dc_runs = []
    for voltage, r1, r2 in [
        (12000, 2, 4),
        (-12000, 2, 4),
        (0, 2, 4),
        (12000, 4, 2),
        (5000, 47, 68),
        (24000, 1, 10000),
        (-24000, 10000, 1),
        (1, 10000, 10000),
        (24000, 1, 1),
    ]:
        data = source("electrical/divider.json")
        data["parameters"].update(source_mv=voltage, resistance_ohm=[r1, r2])
        result, meta = execute(data)
        dc_runs.append(meta | dc(data, result))
        state = result["state"]
        candidate.write_bytes(json.dumps(state).encode())
        checked = json.loads(cli("check", src, candidate))["result"]
        assert (
            checked["checked_candidate"]
            and checked["state"] == state
            and checked["candidate_sha256"] == sha(candidate.read_bytes())
        )
        if voltage and r1 != r2:
            for field in (
                "current_a",
                "junction_v",
                "drops_v",
                "resistor_absorption_w",
                "source_absorption_w",
            ):
                wrong = deepcopy(state)
                if isinstance(wrong[field], list):
                    wrong[field].reverse()
                else:
                    wrong[field] *= -1
                candidate.write_bytes(json.dumps(wrong).encode())
                cli("check", src, candidate, valid=False)
            wrong = deepcopy(state)
            wrong["drops_v"][1] *= -1
            candidate.write_bytes(json.dumps(wrong).encode())
            cli("check", src, candidate, valid=False)
    for obj, patches in [
        (
            source("mechanics/moving.json"),
            [
                {"mass_g": 0},
                {"stiffness_n_per_m": -1},
                {"duration_s": 33},
                {"steps_per_s": 0},
                {"steps_per_s": 3},
                {"source_mv": 0},
            ],
        ),
        (
            source("electrical/divider.json"),
            [
                {"resistance_ohm": [-1, 2]},
                {"resistance_ohm": [1, 0]},
                {"resistance_ohm": [1, 2, 3]},
                {"source_mv": 24001},
                {"steps_per_s": 32},
                {"current_a": 0},
            ],
        ),
    ]:
        for change in patches + [{"units": "unknown"}]:
            bad = obj | {"parameters": obj["parameters"] | change}
            assert not manuals[obj["model"]].is_valid(bad)
            src.write_bytes(json.dumps(bad).encode())
            cli("run", src, valid=False)
        for invalid in [
            obj | {"provenance": "measured"},
            obj | {"frame": "unknown"},
            obj | {"model": "untrusted"},
            obj | {"format": "v2"},
            obj | {"command": "evaluate"},
        ]:
            src.write_bytes(json.dumps(invalid).encode())
            cli("run", src, valid=False)
        raw = json.dumps(obj).encode()
        for bad in [
            raw + b"{}",
            b'{"frame":"other",' + raw[1:],
            b" " * 65537,
            b"\xff",
            b"[]",
        ]:
            src.write_bytes(bad)
            cli("run", src, valid=False)
    assert set(work.iterdir()) == {src, candidate, saved}
    return dict(
        mechanics=cases,
        electrical=dc_runs,
        wrong_clock=wrong_clock(),
        rest="zero and phase undefined",
        cli_successes=successes,
        cli_refusals=refusals,
    )


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 2:
        raise SystemExit("use Python without -O and supply harmony-families")
    with tempfile.TemporaryDirectory() as work:
        print(
            json.dumps(
                main(Path(sys.argv[1]).resolve(strict=True), Path(work)), indent=2
            )
        )
