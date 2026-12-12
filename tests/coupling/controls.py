"""Check the G05.02 evidence reader against single-field alterations in memory."""
from copy import deepcopy
import json
from pathlib import Path
import sys

from audit import all_references, inspect, invoke, key, require


def main(exe):
    raw, _ = invoke(exe, ["suite"], 0)
    rows = {key(r): r for r in json.loads(raw)["reports"]}
    tables, _ = all_references()
    results = {}

    def reject(label, path, value, case="switch", method="implicit"):
        original = rows[case, method, 1, (2, 4)]
        inspect(original, tables)
        changed = deepcopy(original)
        target = changed
        for field in path[:-1]:
            target = target[field]
        require(target[path[-1]] != value, "unchanged control")
        target[path[-1]] = value
        try:
            inspect(changed, tables)
        except (ValueError, KeyError) as error:
            results[label] = str(error)
        else:
            raise ValueError(f"{label} accepted")

    reject("lost trial", ["committed", "work", "trials"], 0)
    reject("wrong subclock", ["committed", "work", "right_steps"], 1)
    reject("missed split window", ["committed", "windows"], 15)
    reject("clock moved", ["samples", 4, "tick"], 4095)
    reject("rate switched early", ["samples", 7, "switched"], True)
    reject("event missing", ["before_switch"], None)
    reject("instantaneous mass jump", ["before_switch", "stocks_mol", 0], 1)
    reject("transfer counted twice", ["samples", 3, "ab_mol"], 0)
    reject("right flux omitted", ["samples", 2, "bc_mol"], 0, "ramp")
    reject("inlet omitted", ["samples", 1, "feed_mol"], 0, "ramp")
    reject("excessive residual", ["committed", "peaks", "committed_residual_mol"], 3e-15)
    reject("invented fixed point", ["committed", "peaks", "committed_residual_mol"], 0,
           method="explicit")
    reject("rollback modified state", ["committed", "frame", "stocks_mol", 0], 0, "stiff")
    reject("ignored failure", ["failure", "error"], "success", "stiff")
    print(json.dumps(results, sort_keys=True))


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())
