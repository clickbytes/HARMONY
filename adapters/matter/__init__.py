"""Lossless selected MATTER records. No runtime model registration or inference from text."""

from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import re

REVISION = "4c7fbd0b5ddc7f50d860aff07a456f9bc0b302e7"
PINS = {
    "analysis/q0005/manifest.json": "8ea2b695631d1553f2ee950ea2d4b2cd232e1a091a93932e6cb378fae04cd19b",
    "analysis/q0006/manifest.json": "30ce011f7ad5914a0e17bbf48d33e14b2cd157b9bef4bf662d698990242c58b9",
    "analysis/results/q0005.json": "2624385c5175fa9d2bf14f72b62dda2666a7ac08d3dbcbfcf450d7d887c7824a",
    "analysis/results/q0006.json": "a580ff586a76008e7eda22aed2553ba60212fcdf33879518c455025a3f3ab4b6",
    "playground/lang/tasks/T50.json": "435b94ec1adc6d7e4f75cefe92f0989ec0db7415037fc3cca57c26dc96f5187e",
    "analysis/q0006/predict.py": "77ecb9ec260014f8b14c597aa5b9452b2997ded66b301a4f94fa27b939ccec11",
    "LICENSE": "a2010f343487d3f7618affe54f789f5487602331c0a8d03f49e9a7c547cf0499",
    "REUSE.toml": "f38d16b2b29a7be8d66a7ccd046ede461295fab9d4582797604f8b6a7e63c7ca",
}
SOURCE = Path(__file__).parent / "upstream"
CASE5, CASE6, RESULT5, RESULT6, TASK50 = tuple(PINS)[:5]
LIMIT = 65536
# The symbol U carries no SI scale. The quantity kind is part of the context.
KINDS = {"LEN": "length", "TIME": "duration", "TABS": "temperature", "TDIF": "temperature_interval"}
UNITS = {"LEN": ("FT", "YD"), "TIME": ("U",), "TABS": ("U",), "TDIF": ("U",)}
FIELDS = {"m": "kg", "v": "m/s", "q": "e", "E": "J", "p": None, "r": None}
STATES = {
    "EXACT": "exact",
    "UNKNOWN": "unknown",
    "INAPPLICABLE": "inapplicable",
    "ABSENT": "absent",
    "CONTRADICTION": "contradictory",
}


def _check(condition, reason):
    if not condition:
        raise ValueError(reason)


def _unique(items):
    result = dict(items)
    _check(len(items) == len(result), "duplicate key")
    return result


def _integer_only(_):
    raise ValueError("use integers or exact rational strings")


def _parse(data):
    _check(type(data) is bytes and 0 < len(data) <= LIMIT, "expected 1..65536 UTF-8 bytes")
    try:
        return json.loads(data.decode("utf-8"), object_pairs_hook=_unique,
                          parse_constant=_integer_only, parse_float=_integer_only)
    except RecursionError as exc:
        raise ValueError("excess nesting") from exc


def _canonical(obj):
    try:
        return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    except RecursionError as exc:
        raise ValueError("excess nesting") from exc


def _sources():
    result = {}
    for path, digest in PINS.items():
        data = (SOURCE / path).read_bytes().replace(b"\r\n", b"\n")
        _check(sha256(data).hexdigest() == digest, f"source changed: {path}")
        if path.endswith(".json"):
            result[path] = _parse(data)
    return result


def _quantity(q):
    _check(type(q) is dict and q.keys() == {"v", "d", "u", "f"}, "quantity fields")
    _check(type(q["v"]) is int and 0 <= q["v"] <= 6, "outside operand range")
    _check(type(q["d"]) is str and q["d"] in KINDS, "unknown kind")
    _check(q["u"] in UNITS[q["d"]], "unit mismatch")
    _check(q["f"] in ("F1", "F2", None), "unsupported frame")
    return {"magnitude": q["v"], "quantity_kind": KINDS[q["d"]],
            "unit": q["u"], "frame": q["f"], "origin": "assumed"}


def _operand(q):
    dimension = next(tag for tag, kind in KINDS.items() if q["quantity_kind"] == kind)
    return {"v": q["magnitude"], "d": dimension, "u": q["unit"], "f": q["frame"]}


def _fact(field, native):
    status, _, values = native.partition(":")
    candidates = [str(Fraction(x)) for x in values.split(",")] if values else []
    return {"field": field, "unit": FIELDS[field], "state": STATES[status],
            "candidates": candidates, "origin": "archived_classification"}


def _label(fact):
    status = next(tag for tag, state in STATES.items() if state == fact["state"])
    return status + (":" + ",".join(fact["candidates"]) if fact["candidates"] else "")


def _edges(nodes):
    return {key: [{"slot": slot, "source": ancestor} for slot, ancestor in sorted(row.items())]
            for key, row in nodes.items()}


def _nodes(lineage):
    return {key: {edge["slot"]: edge["source"] for edge in edges}
            for key, edges in lineage.items()}


def ancestry(nodes):
    """Reflexive ancestry for a finite provenance DAG, retaining its original identities."""
    _check(type(nodes) is dict and 1 <= len(nodes) <= 32, "node count")
    for node, row in nodes.items():
        _check(type(node) is str and re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{0,31}", node),
               "invalid identity")
        _check(type(row) is dict and row.keys() <= {"d0", "d1", "d2"}, "unknown slot")
        _check(all(type(parent) is str and parent in nodes for parent in row.values()),
               "unresolved parent")
    closed = {}
    while len(closed) < len(nodes):
        before = len(closed)
        for node, row in nodes.items():
            if node not in closed and all(parent in closed for parent in row.values()):
                closed[node] = frozenset([node]).union(*(closed[p] for p in row.values()))
        _check(before < len(closed), "circular provenance")
    return closed


def _packet(sources):
    checks = {r["check"]: r["observed"] for r in sources[RESULT5]["checks"]}
    observations = sources[CASE5]["observations"]["order"]
    snapshots = []
    for i in range(len(observations) + 1):
        prefix = f"prefix {i}: "
        snapshots.append({
            "observations": observations[:i],
            "worlds": checks[prefix + "worlds"],
            "facts": [_fact(k, checks[prefix + k]) for k in FIELDS],
        })
    cases = {name: {"operation": c["op"], "inputs": [_quantity(c["a"]), _quantity(c["b"])]}
             for name, c in sources[CASE6]["cases"].items()}
    return {
        "profile": "harmony.matter/1", "owner": "HARMONY", "validation": "engineering_only",
        "source": {"owner": "MATTER", "revision": REVISION, "sha256_lf": PINS.copy()},
        "Q-0005": {"frame": sources[CASE5]["world"]["frame"], "snapshots": snapshots},
        "Q-0006": cases,
        "T50": _edges(sources[TASK50]["nodes"]),
    }


def packet():
    """Export a context packet as JSON bytes for the pinned selection."""
    return _canonical(_packet(_sources()))


def restore(data):
    """Reconstruct selected native records only after checking all roles and source bindings."""
    body = _parse(data)
    expected = packet()
    _check(_canonical(body) == expected, "source or context mismatch")
    observations = {}
    for i, snapshot in enumerate(body["Q-0005"]["snapshots"]):
        prefix = f"prefix {i}: "
        observations[prefix + "worlds"] = snapshot["worlds"]
        observations.update({prefix + f["field"]: _label(f) for f in snapshot["facts"]})
    operands = {}
    for name, case in body["Q-0006"].items():
        a, b = case["inputs"]
        operands[name] = {"op": case["operation"], "a": _operand(a), "b": _operand(b)}
    return {"Q-0005": observations, "Q-0006": operands, "T50": _nodes(body["T50"])}


def temperature_role(operand, port):
    """Check kind for the HARMONY temperature decoder. Never infer its required SI units."""
    kind = _quantity(operand)["quantity_kind"]
    required = {"reference": "temperature", "excess/capacity": "temperature_interval"}
    _check(type(port) is str and required.get(port) == kind, "temperature role mismatch")
    return {"port": port, "kind": kind, "unit": operand["u"], "bound": False,
            "reason": "no kelvin scale or reference convention for U"}


def replay(data):
    """Run the pinned host quantity reference and declared lineage check after export."""
    native = restore(data)
    from .upstream.analysis.q0006.predict import reference

    outcomes = {}
    converted = []
    for name, case in native["Q-0006"].items():
        result = reference(**case)
        outcomes[name] = result
        if "refused" not in result and case["op"] != "div" and case["a"]["u"] != case["b"]["u"]:
            converted.append(name)
    parents = ancestry(native["T50"])
    witnesses = {f"shared_{a}_{b}": sorted(parents[a] & parents[b])
                 for a in parents for b in parents}
    return {
        "host": "HARMONY Python calling the MATTER Q-0006 host reference, no VM or solver",
        "revision": REVISION,
        "classifications": native["Q-0005"], "outcomes": outcomes,
        "conversion": {"from": "YD", "to": "FT", "factor": 3, "applied_to": converted},
        "common_sources": witnesses,
    }
