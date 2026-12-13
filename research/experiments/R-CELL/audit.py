"""Independent identities, uniform-profile agreement and out-of-model transfer."""

from copy import deepcopy
from hashlib import sha256
import json
from math import asinh, cosh, exp, fsum, isfinite, log, sqrt, tanh
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]
PARAMS = "applications/amperes/reference/parameters.json"
TRACE = "research/evidence/G07.01/pybamm.json"
PINS = {
    "research/evidence/G07.01/pybamm.json": "e1983d969b4588e5158b9252891bc46b5000e7177ed6b226da207ffd0846d0ae",
    "research/experiments/R-CELL/protocol.md": "8b8bdc161e670494e347d6b78653e2e3f6d19cfc4113317edfdadb28de2acdf9",
    "research/experiments/R-CELL/external.py": "5cd4259be8533f419dfd23c4c0a31f76fac990fd094a9d78dcf1f1cd75bafdda",
    "research/experiments/R-CELL/work-check.md": "6a08317235d90497f397ddde82337257d4bd1d5d43d8abd29cb1548e6d30fd9b"
}
NAMES = ("s", "v", "a", "k", "ah", "wh")
FIELDS = set(NAMES) | set("""negative_mol positive_mol liquid_mol ocv_v negative_drop_v
    positive_drop_v heat_w cooling_w charge_c terminal_j reversible_j loss_j
    removed_j stored_j""".split())
TOL = (0.1, 2e-5, 2e-5, 2e-4, 1e-5, 1e-4)
LOADS = {"rest": ("a", 0), "slow": ("a", 0.5), "fast": ("a", 5),
         "service": ("w", 2.16), "reserve": ("w", 2.16), "power": ("w", 10)}
EVENTS = {"final time": "time", "event: service capacity": "capacity",
          "event: Minimum voltage [V]": "voltage"}
F = 96485.33212331002
R = 8.31446261815324


def checked_inputs():
    def check(file, pin):
        raw = (ROOT / file).read_bytes().replace(b"\r\n", b"\n")
        assert sha256(raw).hexdigest() == pin, file
        return raw

    for file, pin in PINS.items():
        check(file, pin)
    pins = {}
    for line in (Path(__file__).parent / "protocol.md").read_text(encoding="utf-8").splitlines():
        if len(line) > 66 and line[64:66] == "  " and not line[66:].startswith("AMPERES/"):
            pins[line[66:]] = line[:64]
    assert len(pins) == 27
    for path, digest in pins.items():
        check(path, digest)
    data = json.loads(check(TRACE, PINS[TRACE]))
    runs = {(r["case"], r["radial_cells"]): r for r in data["runs"]}
    assert len(runs) == 21
    return json.loads(check(PARAMS, pins[PARAMS])), pins[PARAMS], runs


def electrode(e, x, reg):
    a, b = e["exp_v"]
    u = e["offset_v"] + x*e["slope_v"] + a*exp(b*x) + reg*(1/x - 1/(1-x))
    integral = e["offset_v"]*x + x*x*e["slope_v"]/2 + reg*log(x*(1-x))
    if b:
        integral += a*exp(b*x)/b
    for v, m, d in e["steps"]:
        u += v*tanh(m*(x-d))
        integral += v*log(cosh(m*(x-d)))/m
    return u, integral


def audit(row, name, dt, p, digest, reference):
    assert set(row) == {"model", "case", "step_s", "thermal_j_k", "samples",
                        "stop", "parameters_sha256_lf"}
    assert row["model"] == p["id"] and row["parameters_sha256_lf"] == digest
    assert row["case"] == name and type(row["step_s"]) is int and row["step_s"] == dt
    assert row["stop"] == EVENTS[reference["event"]]
    area = p["area_sides_m"][0]*p["area_sides_m"][1]
    layers = p["thickness_m"]
    liquid = area*1000*fsum(t*r for t, r in zip(layers, p["porosity"]))
    heat_capacity = p["cell_volume_m3"]*fsum(
        t*d*c for t, d, c in zip(layers, p["density_kg_m3"], p["heat_j_kg_k"])
    )/fsum(layers)
    assert type(row["thermal_j_k"]) is float and abs(row["thermal_j_k"]-heat_capacity) < 1e-10
    mode, load = LOADS[name]
    cap = 2.5 if name == "reserve" else 5
    readings = row["samples"]
    assert len(readings) == len(reference["samples"])
    errors = [0.]*6
    peak = {}

    def check(unit, value, limit):
        peak[unit] = max(abs(value), peak.get(unit, 0.))
        assert abs(value) <= limit, (name, dt, unit, value)

    for i, (r, oracle) in enumerate(zip(readings, reference["samples"], strict=True)):
        assert set(r) == FIELDS and all(type(x) in (float, int) and isfinite(x) for x in r.values())
        s, v, a, k, ah, wh = (r[key] for key in NAMES)
        if i < len(readings)-1:
            assert s == oracle[0] == 300*i and v > 3 and ah < cap
        else:
            assert 300*(i-1) < s <= min(300*i, 40000)
        for j, field in enumerate(NAMES):
            errors[j] = max(errors[j], abs(oracle[j]-r[field]))
        assert 0 <= a <= 5 and 298.15 <= k and 3-1e-8 <= v <= 4.2
        assert -1e-12 <= ah <= cap+1e-8 and wh >= 0
        for key in ("charge_c", "terminal_j", "reversible_j", "loss_j", "removed_j"):
            if not i or not load:
                assert r[key] == 0
            else:
                assert r[key] >= readings[i-1][key]-1e-8
        if not load:
            assert r == {**readings[0], "s": s}
        charge = r["charge_c"]
        check("C", charge-3600*ah, 1e-7)
        check("J", r["terminal_j"]-3600*wh, 1e-6)
        if mode == "a":
            check("A", a-load, 1e-10)
            check("C", charge-s*load, 1e-7)
        else:
            check("W", a*v-load, 1e-9)
            check("J", r["terminal_j"]-s*load, 1e-6)
        check("mol", r["liquid_mol"]-liquid, 1e-12)
        initial = liquid
        ocv, drop, work = 0., 0., 0.
        for side, index, sign in (("negative", 1, -1), ("positive", 3, 1)):
            e = p[side]
            volume = area*layers[index]*e["active"]
            initial += volume*e["initial_mol_m3"]
            stock = r[side+"_mol"]
            check("mol", stock-volume*e["initial_mol_m3"]-sign*charge/F, 1e-12)
            c = stock/volume
            x = c/e["max_mol_m3"]
            assert 1e-6 < x < 1-1e-6
            x0 = e["initial_mol_m3"]/e["max_mol_m3"]
            u, g = electrode(e, x, p["regularization_v"])
            ocv += sign*u
            work += F*volume*e["max_mol_m3"]*(g-electrode(e, x0, p["regularization_v"])[1])
            j0 = e["prefactor"]*sqrt(1000*c*(e["max_mol_m3"]-c))
            j0 *= exp(e["activation_j_mol"]*(k-298.15)/(R*k*298.15))
            eta = 2*R*k/F*asinh(a*e["radius_m"]/(6*volume*j0))
            check("V", r[side+"_drop_v"]-eta, 1e-10)
            drop += eta
        check("mol", r["negative_mol"]+r["positive_mol"]+r["liquid_mol"]-initial, 1e-12)
        check("V", r["ocv_v"]-ocv, 1e-10)
        check("V", ocv-drop-v, 1e-10)
        check("W", r["heat_w"]-drop*a, 1e-9)
        check("W", (ocv-v)*a-r["heat_w"], 1e-9)
        check("W", r["cooling_w"]-p["h_w_m2_k"]*p["cooling_area_m2"]*(k-298.15), 1e-9)
        check("J", heat_capacity*(k-298.15)-r["stored_j"], 1e-6)
        check("J", r["loss_j"]-r["removed_j"]-r["stored_j"], 1e-6)
        check("J", r["reversible_j"]-r["terminal_j"]-r["loss_j"], 1e-6)
        check("primitive_J", r["reversible_j"]-work, 0.01 if dt == 3 else float("inf"))
    if row["stop"] == "capacity":
        assert abs(ah-cap) <= 1e-8 and v > 3
    elif row["stop"] == "voltage":
        assert abs(v-3) <= 1e-8 and ah < cap
    else:
        assert name == "rest" and s == 600
    ok = all(x <= t for x, t in zip(errors, TOL))
    assert dt != 3 or ok, (name, dt, errors)
    return dict(case=name, step_s=dt, stop=row["stop"], count=len(readings),
                last=readings[-1], errors=dict(zip(NAMES, errors)), peak=peak, passes=ok)


def compare(left, right, mesh=False):
    pairs = list(zip(left["samples"][:-1], right["samples"][:-1]))
    assert pairs and all(a[0] == b[0] for a, b in pairs)
    peak, where = max((abs(a[1]-b[1]), a[0]) for a, b in pairs)
    wh = right["samples"][-1][5]
    relative = abs(left["samples"][-1][5]-wh)/wh
    same = left["event"] == right["event"]
    tol = 0.001 if mesh else 0.01
    return dict(common=len(pairs), peak_v=peak, peak_s=where, reference_wh=wh,
                relative_wh=relative, same_stop=same,
                passes=(same and peak <= tol and relative <= tol))


def controls(record, args):
    def reject(obj):
        try:
            audit(obj, *args)
        except AssertionError:
            return 1
        raise AssertionError("corruption accepted")

    count = 0
    for field in sorted(FIELDS):
        for value in (True, None, float("nan"), 1e5):
            item = deepcopy(record)
            item["samples"][1][field] = value
            count += reject(item)
    for field, value in (("model", "other"), ("case", "other"), ("step_s", True),
                         ("stop", "other"), ("thermal_j_k", 0), ("parameters_sha256_lf", "")):
        count += reject({**record, field: value})
    count += reject({**record, "samples": record["samples"][:-1]})
    item = deepcopy(record)
    for sample in item["samples"][1:]:
        for key in ("reversible_j", "loss_j", "removed_j"):
            sample[key] += 1.
    try:
        audit(item, *args)
    except AssertionError as error:
        # Rest also rejects any nonzero cumulative work at the earlier stationarity check.
        if args[0] != "rest":
            assert error.args and error.args[0][2] == "primitive_J", error
    else:
        raise AssertionError("balanced work change passed")
    return count+1


def main(binary):
    p, digest, refs = checked_inputs()
    result = {"matched": [], "transfer": {}, "refinement": {}, "rejected": 0}
    for name in LOADS:
        ref = refs[name, 0]
        for dt in (60, 15, 3):
            command = [binary, name, str(dt)]
            raw = subprocess.check_output(command, timeout=15)
            assert raw == subprocess.check_output(command, timeout=15)
            row = json.loads(raw)
            args = (name, dt, p, digest, ref)
            audit_result = audit(row, *args)
            audit_result["stdout_sha256"] = sha256(raw).hexdigest()
            result["matched"].append(audit_result)
        result["rejected"] += controls(row, args)
        if name != "rest":
            uniform = {"event": ref["event"],
                       "samples": [[r[k] for k in NAMES] for r in row["samples"]]}
            result["transfer"][name] = compare(uniform, refs[name, 80])
            result["refinement"][name] = [
                compare(refs[name, cells], refs[name, 2*cells], True) for cells in (20, 40)]
    for bad in ([], ["fast"], ["fast", "03"], ["rest", "0"], ["power", "NaN"],
                ["charge", "60"], ["slow", "3", "extra"]):
        response = subprocess.run([binary, *bad], capture_output=True, timeout=10)
        assert response.returncode == 2 and not response.stdout
        result["rejected"] += 1
    print(json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 2:
        raise SystemExit("use audit.py PATH_TO_HARMONY_CELL without -O")
    main(Path(sys.argv[1]).resolve(strict=True))
