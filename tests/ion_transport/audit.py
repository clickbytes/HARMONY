"""Independent steady ion-transport checks, including energy and charge at each port."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from time import perf_counter_ns

import mpmath as mp
from oracle import ROOT, M, KEYS, Reference, require, si

LIMITS = dict(concentration_mol_m3="1e-13", potential_v="1e-13", potential_j_mol="1e-8",
              flux_mol_m2_s="1e-18", amount_mol="1e-21", charge_c="1e-15", current_a="1e-16",
              energy_j="1e-14", entropy_j_k="1e-16", integral_j="1e-14")


def invoke(exe, args, expected=0):
    start = perf_counter_ns()
    run = subprocess.run([exe, *args], cwd=ROOT, timeout=30, capture_output=True)
    wall_ns = perf_counter_ns()-start
    require(run.returncode == expected and bool(run.stdout) == (expected == 0) and
            bool(run.stderr) == (expected != 0), (args, run.returncode, run.stderr))
    return run.stdout, wall_ns


class Check:
    def __init__(self):
        self.peak = dict.fromkeys(LIMITS, M(0))
        self.rt, self.f = si()
        self.quadratures = 0

    def track(self, field, difference):
        error = abs(difference)
        require(mp.isfinite(error) and error <= M(LIMITS[field]), (field, error))
        self.peak[field] = max(error, self.peak[field])

    def check(self, key, run, integrate=True):
        system, left, right, drive, gauge = key
        ref = Reference(key, self.rt, self.f)
        req = dict(regime=system, left=left, right=right, drive=drive, left_mv=gauge,
                   concentration_unit="millimole_per_cubic_metre", charges=[1, -1],
                   closure="electroneutral", activity="ideal", kelvin=298.15,
                   standard_mol_m3=1000., diffusivities_m2_s=list(map(float, ref.d)))
        require(run["request"] == req, "request")
        require([run["length_m"], run["area_m2"], run["duration_s"]] == [0.001, 0.0001, 10.],
                "geometry and duration")
        require(abs(M(run["rt_j_mol"])-self.rt) <= M("1e-12") and
                abs(M(run["faraday_c_mol"])-self.f) <= M("5e-11"), "SI")
        track = self.track
        track("potential_v", M(run["voltage_right_minus_left_v"])-ref.voltage)
        track("potential_v", M(run["scaled_drop_right_minus_left"])*self.rt/self.f-ref.voltage)
        require(len(run["positions"]) == 9 and len(run["species"]) == 2, "shape")
        position = run["positions"]
        track("potential_v", M(position[-1]["phi_v"])-position[0]["phi_v"]-ref.voltage)
        for k, point in enumerate(position):
            x = ref.length*k/8
            require(abs(M(point["x_m"])-x) <= M("1e-17"), "position")
            track("concentration_mol_m3", M(point["concentration_mol_m3"])-ref.c(x))
            track("potential_v", M(point["phi_v"])-ref.phi(x))
            track("potential_v", (M(point["electric_field_v_m"])+mp.diff(ref.phi, x))*ref.length)
            require(len(point["chemical_j_mol"]) == len(point["electrochemical_j_mol"]) == 2,
                    "potentials")
            for i, z in enumerate((1, -1)):
                mu = point["chemical_j_mol"][i]
                potential = point["electrochemical_j_mol"][i]
                if not ref.d[i]:
                    require(mu is None and potential is None, "fixed background")
                    continue
                track("potential_j_mol", M(mu)-ref.chemical(x))
                track("potential_j_mol", M(potential)-ref.potential(x, z))
                for label, exact in zip(("diffusion", "migration", "net"), ref.rates(x, i), strict=True):
                    track("flux_mol_m2_s", M(run["species"][i][label+"_mol_m2_s"])-exact)
        expected_charge = chemical = electric = dissipation = M(0)
        all_stopped = True
        for i, z in enumerate((1, -1)):
            data = run["species"][i]
            fixed = not ref.d[i]
            require(data["role"] == ("fixed_countercharge" if fixed else "mobile"), "carrier role")
            diffusion, migration, net = [M(data[k+"_mol_m2_s"]) for k in ("diffusion", "migration", "net")]
            track("flux_mol_m2_s", diffusion+migration-net)
            if fixed:
                require(diffusion == migration == net == 0 and data["current_a"] == 0 and
                        data["dissipation_j"] == 0, "fixed transport")
            is_stopped = drive == ("stop_positive", "stop_negative")[i]
            stationary = fixed or is_stopped or (left == right and drive not in ("up", "down"))
            require((net == 0) == stationary, "stationary carrier")
            all_stopped &= stationary
            if is_stopped:
                track("potential_j_mol", M(position[-1]["electrochemical_j_mol"][i]) -
                      position[0]["electrochemical_j_mol"][i])
                if left != right:
                    require(diffusion*migration < 0, "opposing terms")
            flux = ref.rates(ref.length/2, i)[2] if not fixed else M(0)
            amount = flux*ref.area*ref.duration
            charge = z*self.f*amount
            expected_charge += charge
            track("current_a", M(data["current_a"])-charge/ref.duration)
            ports = data["ports"]
            require(len(ports) == 2, "port count")
            track("amount_mol", sum(M(p["into_channel_mol"]) for p in ports))
            track("charge_c", sum(M(p["charge_c"]) for p in ports))
            for sign, x, port in zip((1, -1), (M(0), ref.length), ports, strict=True):
                track("amount_mol", M(port["into_channel_mol"])-sign*amount)
                track("charge_c", M(port["charge_c"])-sign*charge)
                work = sign*charge*ref.phi(x)
                resource = sign*amount*ref.chemical(x)
                track("energy_j", M(port["electrical_j"])-work)
                track("energy_j", M(port["chemical_j"])-resource)
                electric += work
                chemical += resource
            diss = amount*(ref.potential(0, z)-ref.potential(ref.length, z))
            track("energy_j", M(data["dissipation_j"])-diss)
            require(data["dissipation_j"] >= 0, "passivity")
            dissipation += diss
            if integrate and gauge == 0 and not fixed:
                track("integral_j", M(data["dissipation_j"])-ref.integral(i, flux))
                self.quadratures += 1
        require(run["equilibrium"] is all_stopped, "equilibrium")
        track("charge_c", M(run["charge_c"])-expected_charge)
        track("current_a", M(run["current_a"])-expected_charge/ref.duration)
        track("energy_j", M(run["chemical_j"])-chemical)
        track("energy_j", M(run["electrical_j"])-electric)
        track("energy_j", M(run["dissipation_j"])-dissipation)
        track("energy_j", M(run["chemical_j"])+run["electrical_j"]-run["dissipation_j"])
        track("entropy_j_k", M(run["entropy_j_k"])-dissipation/M("298.15"))
        require(run["dissipation_j"] >= 0, "net passivity")
        if drive == "open":
            track("current_a", M(run["current_a"]))
            ambipolar = -2*ref.d[0]*ref.d[1]/sum(ref.d)*(ref.b-ref.a)/ref.length
            for row in run["species"]:
                track("flux_mol_m2_s", M(row["net_mol_m2_s"])-ambipolar)
            track("amount_mol", M(run["species"][0]["ports"][0]["into_channel_mol"]) -
                  run["species"][1]["ports"][0]["into_channel_mol"])
            if left != right:
                require(not all_stopped and run["dissipation_j"] > 0, "salt transport")

    def symmetry(self, records):
        for (regime, left, right, drive, gauge), row in records.items():
            reverse = {"up": "down", "down": "up"}.get(drive, drive)
            swap = records[regime, right, left, reverse, gauge]
            shift = records[regime, left, right, drive, 125-gauge]
            for i, flow in enumerate(row["species"]):
                flux = M(flow["net_mol_m2_s"])
                self.track("flux_mol_m2_s", flux+swap["species"][i]["net_mol_m2_s"])
                self.track("flux_mol_m2_s", flux-shift["species"][i]["net_mol_m2_s"])
            for label in ("electrical_j", "chemical_j", "dissipation_j"):
                self.track("energy_j", M(row[label])-shift[label])
                self.track("energy_j", M(row[label])-swap[label])
            self.track("current_a", M(row["current_a"])+swap["current_a"])
            self.track("current_a", M(row["current_a"])-shift["current_a"])


def audit(exe):
    check = Check()
    raw, wall = invoke(exe, ["suite"])
    replay, second = invoke(exe, ["suite"])
    require(raw == replay, "repeatability")
    records = dict(zip(KEYS, json.loads(raw), strict=True))
    require(len(records) == 448, "coverage")
    for key, row in records.items():
        check.check(key, row)
    check.symmetry(records)
    selected = []
    for key, row in records.items():
        if key[1:3] in ((250, 1000), (500, 500)):
            out, _ = invoke(exe, list(map(str, key)))
            require(json.loads(out) == row, ("single", key))
            selected.append(row)
    invalid = [[], ["suite", "extra"], ["positive", "250"], ["binary", "250", "500", "open"],
               ["poisson", "250", "500", "up", "0"], ["binary", "250", "500", "invalid", "0"],
               ["positive", "250", "500", "stop_negative", "0"],
               ["negative", "250", "500", "stop_positive", "0"],
               ["positive", "250", "500", "open", "0"],
               ["negative", "250", "500", "open", "0"]]
    for malformed in ("01", "+0", "-1", "", " 250", "500.", "1e2", "NaN", "65536", "1", "126"):
        for j in (1, 2, 4):
            candidate = ["binary", "250", "1000", "open", "0"]
            candidate[j] = malformed
            invalid.append(candidate)
    for args in invalid:
        invoke(exe, args, 2)
    return dict(binary_sha256=sha256(exe.read_bytes()).hexdigest(),
                suite_sha256=sha256(raw).hexdigest(), bytes=len(raw), suite_wall_ns=[wall, second],
                cases=len(records), positions=9*len(records), refused_cli=len(invalid),
                equilibria=sum(row["equilibrium"] for row in records.values()),
                open_salt_flow=sum(key[1] != key[2] and key[3] == "open" for key in records),
                binary_one_stopped=sum(key[0] == "binary" and key[1] != key[2] and
                                       key[3].startswith("stop_") for key in records),
                rt_j_mol=str(check.rt), faraday_c_mol=str(check.f),
                mpmath=mp.__version__, decimal_digits=mp.mp.dps, quadratures=check.quadratures,
                errors={k: str(v) for k, v in check.peak.items()}, examples=selected)


if __name__ == "__main__":
    with mp.workdps(90):
        print(json.dumps(audit(Path(sys.argv[1]).resolve()), sort_keys=True, allow_nan=False))
