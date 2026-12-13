"""Mutations of independently checked output records, including balanced errors."""
from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit  # noqa: E402


def changes(original):
    def edit(path, value):
        record = deepcopy(original)
        item = record
        for k in path[:-1]:
            item = item[k]
        item[path[-1]] = value
        return record

    yield "boolean", edit(("request", "parameters", "ideal"), 1)
    yield "boolean", edit(("request", "parameters", "flow_m3_s"), False)
    yield "boolean", edit(("samples", 0, "elapsed_s"), False)
    yield "boolean", edit(("law", "charges", 0), bool(original["law"]["charges"][0]))
    yield "elapsed_type", edit(("samples", 0, "elapsed_s"), 0.0)
    yield "negative_frame", edit(("samples", 0, "loss_j"), -1e-32)
    yield "frame_sum", edit(("samples", 0, "loss_j"), 1e-32)
    record = deepcopy(original)
    for i, ch in enumerate(record["samples"][0]["channels"]):
        if record["law"]["conductances_m3_s"][i]:
            ch["transfer_mol"] = 1e-35
            ch["receipts_mol"] = [-1e-35, 1e-35]
            ch["charge_c"] = record["law"]["charges"][i]*record["law"]["faraday_c_mol"]*1e-35
    yield "origin", record
    yield "unit", edit(("request", "parameters", "input_unit"), "mol/L")
    yield "geometry", edit(("request", "parameters", "volumes_m3", 1), 0.1)
    yield "law", edit(("law_sha256_lf",), "0"*64)
    yield "wrong_amount", edit(("samples", 1, "channels", 0, "amounts_mol", 0), 0.1)
    yield "wrong_charge", edit(("samples", 3, "channels", 0, "charge_c"), 0.1)
    yield "wrong_energy", edit(("samples", 4, "loss_j"), 0.1)
    yield "nonfinite", edit(("samples", 3, "channels", 0, "rate_mol_s"), float("nan"))
    record = deepcopy(original)
    del record["samples"][2]["channels"][0]["receipts_mol"]
    yield "missing_port", record
    record = deepcopy(original)
    # Alter both sides and their receipts coherently. Total inventory, per-port
    # accounting, and for salt the equal ion movement still agree.
    for ch in record["samples"][-1]["channels"]:
        delta = (ch["amounts_mol"][0]-ch["amounts_mol"][1])*0.01
        ch["transfer_mol"] += delta
        for j, sign in enumerate([-1, 1]):
            ch["amounts_mol"][j] += sign*delta
            ch["receipts_mol"][j] += sign*delta
            ch["concentrations_mol_m3"][j] = ch["amounts_mol"][j]/record["law"]["volumes_m3"][j]
    yield "balanced_amount", record
    record = deepcopy(original)
    channels = record["samples"][1]["channels"]
    delta = record["law"]["conductances_m3_s"][0]*1e-4
    channels[0]["rate_mol_s"] += delta
    channels[1]["rate_mol_s"] -= delta
    yield "balanced_rate", record


def check(path):
    pkg = audit.sources()
    rejected, bypasses = Counter(), Counter()
    rows = audit.strict(audit.execute(path, "suite"))
    for row, case in zip(rows, audit.ref.cases(), strict=True):
        audit.check_run(pkg, row, case, {})
        audit.check_reply(json.dumps(row), row)
        for label, changed in changes(row):
            if label in ("boolean", "elapsed_type"):
                try:
                    audit.check_reply(json.dumps(changed), row)
                except ValueError:
                    rejected["individual_"+label] += 1
                else:
                    bypasses["individual_"+label] += 1
            try:
                audit.check_run(pkg, changed, case, {})
            except ValueError:
                rejected[label] += 1
            else:
                bypasses[label] += 1
    for token in ("1e-360", "-1e-360", "298.15000000000000000000000000001", "1e9999"):
        try:
            audit.strict('{"number":'+token+'}')
        except ValueError:
            rejected["decimal"] += 1
        else:
            bypasses["decimal"] += 1
    print(dict(rejected=rejected, bypasses=bypasses))
    if bypasses:
        raise SystemExit(1)


if __name__ == "__main__":
    audit.require(len(sys.argv) == 2, "supply the shared transport binary")
    check(sys.argv[1])
