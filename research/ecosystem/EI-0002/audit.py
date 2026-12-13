"""Cross-domain audit and byte replay of the two published profiles."""
from decimal import Decimal, InvalidOperation
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
import reference as ref  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
PACKAGE = ROOT / "knowledge/packages/transport"
PIN = "339330d3105a7a67cdb451dfdb8611a00af07ca200cec79eb5befe7f428f20c9"
ION_SUITE = "bae401c71dcf98cd74d1ca6d535b1d827700872129e19f5726f195170c1d4331"
Q = ref.Q


def require(ok, label):
    if not ok:
        raise ValueError(label)


def number(x):
    require(type(x) in (float, int) and ref.mp.isfinite(x), "nonfinite or missing number")
    return Q(x)


def lf(path):
    return sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def sources():
    path = PACKAGE / "package.json"
    require(lf(path) == PIN, "changed package")
    pkg = json.loads(path.read_bytes())
    for name, pin in pkg["dependencies_sha256_lf"].items():
        require(lf(ROOT / name) == pin, "changed dependency "+name)
    return pkg


def strict(raw):
    def unique(items):
        data = dict(items)
        require(len(items) == len(data), "duplicate fields")
        return data
    def precise(token):
        # A nonzero flow must not become an allowed zero by underflow.
        value = float(token)
        try:
            require(ref.mp.isfinite(value) and Decimal(token) == Decimal(repr(value)),
                    "noncanonical decimal precision")
        except InvalidOperation as exc:
            raise ValueError("invalid exponent") from exc
        return value

    data = json.loads(raw, object_pairs_hook=unique, parse_float=precise)
    json.dumps(data, allow_nan=False)
    return data


def execute(exe, *args, refuse=False):
    p = subprocess.run([str(exe), *map(str, args)], capture_output=True, timeout=15)
    require(p.returncode == (2 if refuse else 0), "exit status")
    require(not (p.stdout if refuse else p.stderr), "unexpected output")
    return p.stdout


def same_metadata(actual, expected):
    # JSON booleans are distinct from numbers even when Python equality says
    # otherwise. Preserve numeric values across equivalent decimal spellings.
    if type(expected) is dict:
        return (type(actual) is dict and set(actual) == set(expected)
                and all(same_metadata(actual[k], v) for k, v in expected.items()))
    if type(expected) is list:
        return (type(actual) is list and len(actual) == len(expected)
                and all(same_metadata(x, y) for x, y in zip(actual, expected, strict=True)))
    if type(expected) in (float, int):
        return type(actual) in (float, int) and actual == expected
    return type(actual) is type(expected) and actual == expected


def check_reply(raw, expected):
    # Compare JSON token types as well as values. For example, False == 0
    # and 0.0 == 0 in Python, but neither is a valid integer timestamp.
    actual = strict(raw)
    require(json.dumps(actual, sort_keys=True) == json.dumps(expected, sort_keys=True),
            "individual replay")


def check_run(pkg, row, case, maxima):
    name, a, b, marker = case
    p = json.loads((PACKAGE/(name+".json")).read_bytes())
    pins = pkg["dependencies_sha256_lf"]
    wanted = dict(package=pkg["id"],
                  law_sha256_lf=pins["knowledge/packages/transport/src/law.rs"],
                  exchange_sha256_lf=pins["src/exchange.rs"],
                  parameters_sha256_lf=pins["knowledge/packages/transport/"+name+".json"],
                  request=dict(parameters=p, left=a, right=b, marker=marker))
    require(set(row) == {*wanted, "law", "samples"} and
            all(same_metadata(row[k], v) for k, v in wanted.items()), "profile or implementation")
    law = row["law"]
    specs = [ref.spec(case, i) for i in range(2)]
    require(set(law) == {"volumes_m3", "conductances_m3_s", "initial_mol_m3", "charges",
                         "rt_j_mol", "faraday_c_mol"}, "operator fields")
    for field in ("volumes_m3", "conductances_m3_s", "initial_mol_m3", "charges"):
        require(len(law[field]) == 2, field)
    for i, (vols, initial, g, charge) in enumerate(specs):
        require(type(law["charges"][i]) is int and law["charges"][i] == charge and len(law["initial_mol_m3"][i]) == 2,
                "charge or endpoints")
        for actual, expected in [(law["rt_j_mol"], ref.RT), (law["faraday_c_mol"], ref.F),
                                 (law["conductances_m3_s"][i], g),
                                 *zip(law["volumes_m3"], vols, strict=True),
                                 *zip(law["initial_mol_m3"][i], initial, strict=True)]:
            require(abs(number(actual)-expected) <= abs(expected)*Q("1e-14"), "compiled data")

    limits = ref.LIMITS[name]

    def compare(observed, expected, key, report_as=None):
        error = abs(number(observed)-expected)
        tag = report_as or key
        maxima[tag] = max(error, maxima.get(tag, Q(0)))
        require(error <= limits[key], f"{case} {tag} error {error}")

    require(len(row["samples"]) == 6, "clock length")
    before = [Q(0), Q(0)]
    previous_loss = Q(0)
    for frame, t in zip(row["samples"], ref.CLOCK[name], strict=True):
        require(set(frame) == {"elapsed_s", "channels", "charge_c", "current_a", "loss_j"}
                and type(frame["elapsed_s"]) is int and frame["elapsed_s"] == t and len(frame["channels"]) == 2, "sample fields")
        require(number(frame["current_a"]) == 0 and number(frame["charge_c"]) == 0, "net charge")
        loss = Q(0)
        for i, (channel, (v, c, g, z)) in enumerate(zip(frame["channels"], specs, strict=True)):
            require(set(channel) == {"amounts_mol", "concentrations_mol_m3", "rate_mol_s",
                                     "transfer_mol", "receipts_mol", "charge_c", "loss_j"}, "channel")
            n, levels, rate, moved, work = ref.endpoint(name, v, c, g, t)
            integral = ref.dissipation(v, c, g, t)
            require(abs(integral-work) <= limits["w"]*Q("1e-10"), "reference disagreement")
            compare(channel["rate_mol_s"], rate, "f")
            compare(channel["transfer_mol"], moved, "n")
            compare(channel["charge_c"], z*ref.F*moved, "q")
            compare(channel["loss_j"], work, "w")
            compare(channel["loss_j"], integral, "w", "quadrature_j")
            now = number(channel["loss_j"])
            require(now >= 0 and now+limits["w"] >= before[i], "negative energy")
            before[i] = now
            loss += work
            for key in ("amounts_mol", "concentrations_mol_m3", "receipts_mol"):
                require(len(channel[key]) == 2, "port count")
            for j in range(2):
                amount = channel["amounts_mol"][j]
                level = channel["concentrations_mol_m3"][j]
                receipt = channel["receipts_mol"][j]
                require(number(amount) >= 0 and number(level) >= 0, "negative stock")
                compare(amount, n[j], "n")
                compare(level, levels[j], "c")
                compare(receipt, moved if j else -moved, "n")
                compare(amount, v[j]*c[j]+number(receipt), "n", "port_mol")
                compare(amount, v[j]*number(level), "n", "volume_mol")
            total_error = abs(sum(map(number, channel["amounts_mol"])) - sum(n))
            require(total_error <= limits["n"], "inventory")
            maxima["inventory_mol"] = max(total_error, maxima.get("inventory_mol", Q(0)))
            require(channel["receipts_mol"] ==
                    [-channel["transfer_mol"], channel["transfer_mol"]], "uncoupled ports")
            if not t:
                require(channel["transfer_mol"] == channel["charge_c"] == now == 0, "origin")
            if not g or c[0] == c[1]:
                require(channel["transfer_mol"] == channel["rate_mol_s"] == now == 0 and
                        channel == row["samples"][0]["channels"][i], "drifting stationary state")
            elif t:
                require(number(channel["transfer_mol"])*(c[0]-c[1]) > 0 and now > 0, "direction")
        compare(frame["loss_j"], loss, "w")
        current_loss = number(frame["loss_j"])
        require(current_loss >= 0 and current_loss+limits["w"] >= previous_loss,
                "negative or decreasing total loss")
        require(frame["loss_j"] == sum(ch["loss_j"] for ch in frame["channels"]),
                "inconsistent total loss")
        previous_loss = current_loss
        if name == "slab":
            left, right = frame["channels"]
            require(left["charge_c"] == -right["charge_c"] and
                    all(left[k] == right[k] for k in left if k != "charge_c"), "salt mismatch")
        else:
            require(all(ch["charge_c"] == 0 for ch in frame["channels"]), "neutral charge")


def controls(exe):
    invalid = [(), ("suite", "extra"), ("slab", 250, 500), ("slab", 0, 500, "absent"),
               ("slab", 250, 500, "left"), ("compartment", 250, 500, "absent"),
               ("slab", 250, 500, "clamp"), ("compartment", 250, 500, "flow"),
               ("dimer", 250, 500, "left"), ("SLAB", 250, 500, "absent")]
    for token in ("-1", "00125", " 250", "+250", "5e2", "250.0", "65536", "1", ""):
        invalid.extend([("slab", token, 500, "absent"), ("compartment", 250, token, "right")])
    for args in invalid:
        execute(exe, *args, refuse=True)
    return len(invalid)


def run(exe, ion):
    pkg = sources()
    start = time.perf_counter_ns()
    body = execute(exe, "suite")
    mid = time.perf_counter_ns()
    require(execute(exe, "suite") == body, "suite repeat")
    stop = time.perf_counter_ns()
    rows = strict(body)
    prior = execute(ion, "suite")
    require(sha256(prior).hexdigest() == ION_SUITE, "reference suite")
    maintained = {}
    for reference in strict(prior):
        p = reference["request"]
        if p["regime"] == "binary" and p["left_mv"] == 0:
            maintained[p["left"], p["right"], p["drive"]] = reference
    peak = {name: {} for name in ref.CLOCK}
    clamped, open_errors, examples = [], [], []
    for case, row in zip(ref.cases(), rows, strict=True):
        name, a, b, marker = case
        check_run(pkg, row, case, peak[name])
        check_reply(execute(exe, *case), row)
        if name == "slab":
            open_state = maintained[a, b, "open"]
            for i, flow in enumerate(open_state["species"]):
                expected = Q(flow["net_mol_m2_s"])*Q("1e-4")
                actual = row["samples"][0]["channels"][i]["rate_mol_s"]
                err = abs(number(actual)-expected)
                require(err <= ref.LIMITS[name]["f"], "maintained flux")
                open_errors.append(err)
            if a != b:
                clamp = maintained[a, b, "zero"]
                rates = [x["net_mol_m2_s"] for x in clamp["species"]]
                current = clamp["current_a"]
                require(abs(current) > 1e-10 and rates[0] != rates[1], "clamp control")
                clamped.append(dict(left=a, right=b, current_a=current, rates_mol_m2_s=rates))
        examples.append(dict(case=case, frames=[
            [frame["elapsed_s"], frame["loss_j"],
             *[[*c["concentrations_mol_m3"], c["rate_mol_s"], c["transfer_mol"], c["charge_c"]]
               for c in frame["channels"]]] for frame in row["samples"]]))
    return dict(package_sha256_lf=PIN, suite_sha256=sha256(body).hexdigest(), bytes=len(body),
                binary_sha256=sha256(exe.read_bytes()).hexdigest(), ion_suite_sha256=ION_SUITE,
                ion_binary_sha256=sha256(ion.read_bytes()).hexdigest(), times_ns=[mid-start, stop-mid],
                dps=ref.mp.dps, cases=len(rows), samples=sum(len(r["samples"]) for r in rows),
                refused=controls(exe), open_ion_comparisons=len(open_errors),
                peak_open_rate_mol_s=str(max(open_errors)), excluded_voltage_clamp=clamped,
                maxima={k: {name: str(x) for name, x in data.items()} for k, data in peak.items()},
                examples=examples)


if __name__ == "__main__":
    require(len(sys.argv) == 3, "supply the shared transport and G06.03 reference binaries")
    print(json.dumps(run(*(Path(x).resolve() for x in sys.argv[1:])), allow_nan=False))
