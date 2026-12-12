"""Independent exact controls on selected MATTER data and archive labels."""

from collections import Counter
from fractions import Fraction
from hashlib import sha256
from itertools import permutations, product
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from adapters import matter  # noqa: E402

ARCHIVE = ROOT / "adapters/matter/upstream"


def read(path):
    return json.loads((ARCHIVE / path).read_bytes())


def same(actual, expected):
    if json.dumps(actual, sort_keys=True) != json.dumps(expected, sort_keys=True):
        raise AssertionError((actual, expected))


def classify(worlds):
    result = {"worlds": len(worlds), "p": "INAPPLICABLE", "r": "ABSENT"}
    for field in ("m", "v", "q", "E"):
        possible = sorted({row[field] for row in worlds})
        text = ",".join(map(str, possible))
        if not possible:
            result[field] = "CONTRADICTION"
        elif len(possible) == 1:
            result[field] = "EXACT:" + text
        else:
            result[field] = "UNKNOWN:" + text
    return result


def allowed(row, observation):
    key, value = observation.split("=")
    return row[key] == int(value)


def particle(observed):
    specification = read("analysis/q0005/manifest.json")
    archive = read("analysis/results/q0005.json")
    same(archive["core_revision"], specification["core"]["revision"])
    archive_checks = {c["check"]: c["observed"] for c in archive["checks"]}
    observations = specification["observations"]["order"]
    domain = specification["world"]["fields"]
    worlds = [dict(m=m, v=v, q=q, E=Fraction(m * v**2, 2))
              for m, v, q in product(domain["m"], domain["v"], domain["q"])]
    same(len(worlds), 18)
    by_subset = {}
    for mask in product("01", repeat=4):
        active = [o for o, bit in zip(observations, mask, strict=True) if bit == "1"]
        by_subset["".join(mask)] = classify([w for w in worlds if all(allowed(w, o) for o in active)])
    counts = {bits: state["worlds"] for bits, state in by_subset.items()}
    same(counts, archive_checks["subsets: remaining worlds of all 16"])
    same(counts, specification["expected"]["subsets_world_count"]["counts"])
    prefixes = [by_subset["1" * i + "0" * (4 - i)] for i in range(5)]
    same(prefixes, specification["expected"]["canonical_prefixes"])
    labels = {f"prefix {i}: {key}": value for i, row in enumerate(prefixes)
              for key, value in row.items()}
    same(labels, observed)
    same(labels, {key: archive_checks[key] for key in labels})
    checks = 0
    for order in permutations(observations):
        current = worlds
        for n in range(5):
            if n:
                current = [w for w in current if allowed(w, order[n-1])]
            mask = "".join("1" if o in order[:n] else "0" for o in observations)
            same(classify(current), by_subset[mask])
            checks += 1
    same(checks, 120)
    return {"worlds": len(worlds), "subsets": by_subset, "permutation_prefixes": checks,
            "canonical": prefixes, "label_errors": 0}


def closure(nodes):
    # Warshall transitive closure, independent of the adapter's topological pass.
    reach = {(a, b): a == b or b in nodes[a].values() for a in nodes for b in nodes}
    for via, start, end in product(nodes, repeat=3):
        reach[start, end] |= reach[start, via] and reach[via, end]
    return {f"shared_{a}_{b}": sorted(p for p in nodes if reach[a, p] and reach[b, p])
            for a in nodes for b in nodes}


def audit():
    data = matter.packet()
    native = matter.restore(data)
    run = matter.replay(data)
    same(native["Q-0005"], run["classifications"])
    particle_report = particle(run["classifications"])
    spec = read("analysis/q0006/manifest.json")
    archive = read("analysis/results/q0006.json")
    same(archive["core_revision"], spec["core"]["revision"])
    cases = spec["cases"]
    same(len(cases), 21)
    same(native["Q-0006"], {k: {t: c[t] for t in ("op", "a", "b")} for k, c in cases.items()})
    same(run["outcomes"], archive["outcomes"])
    same(run["outcomes"], {k: c["expected"] for k, c in cases.items()})
    refusals = Counter(row["refused"] for row in run["outcomes"].values() if "refused" in row)
    same(dict(refusals), {"DIM": 4, "KIND": 1, "FRAME": 1, "MISSING_FRAME": 3, "ZERO": 1})
    source = read("playground/lang/tasks/T50.json")
    same(native["T50"], source["nodes"])
    same(run["common_sources"], closure(source["nodes"]))
    same(len(source["expected"]), 6)
    flags = {key: bool(run["common_sources"][key]) for key in source["expected"]}
    same(flags, source["expected"])
    roles = [matter.temperature_role(native["Q-0006"][name][side], port)
             for name, side, port in [
                 ("add absolute + difference", "a", "reference"),
                 ("add difference + difference", "b", "excess/capacity")]]
    same([r["bound"] for r in roles], [False, False])
    return {"packet_bytes": len(data), "packet_sha256": sha256(data).hexdigest(),
            "archive_core": archive["core_revision"], "native_vm_executions": 0,
            "host_work": {"Q-0005": "exact enumeration and classification",
                          "Q-0006": "21 reference calls", "T50": "two transitive closures"},
            "Q-0005": particle_report, "Q-0006": {"operands": 42, "refusals": refusals,
            "roles": roles, "outcome_errors": 0}, "T50": {"flags": flags, "pair_errors": 0},
            "replay": run}


if __name__ == "__main__":
    print(json.dumps(audit(), sort_keys=True))
