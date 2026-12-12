"""Reversible graph normalization. Input text, evidence labels and links are inert."""

from hashlib import sha256
import json
from pathlib import Path
import re

from .upstream.src.seed_g import graph as native

PIN = "c0584e7f0e127f667127c2bdbb1712d8582d86e6"
SCHEMA_SHA = "df7740c6543089ae4d5f7ef17775bb9157115771663519a228053d58c16c7eef"
FIXTURES = {
    "fixture.diffusion": "f8bb22892b1b3a2087ee7d6712fa592dfcd0d392b51d17d29a0defdec3907f13",
    "fixture.oscillators": "bcee41d34aa0ee24548c9bfc14f78f0cbb7e0871fbe339f29f0b0c38ddb6a484",
}
NODES = {
    "law": "model_statement",
    "quantity": "physical_quantity",
    "condition": "applicability_condition",
    "observation": "reported_observation",
}
RELATIONS = {
    "equivalence": "conditional_equivalence",
    "derivation": "joint_derivation",
    "approximation": "bounded_approximation",
    "limit": "limiting_relation",
    "analogy": "structural_correspondence",
    "uses": "variable_incidence",
    "coupling": "dynamic_coupling",
    "correlation": "statistical_association",
    "hypothesis": "open_hypothesis",
}
CAP = 512 * 1024
IDENTIFIER = re.compile(r"[a-z][a-z0-9_.-]*")


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def _members(pairs):
    obj = {}
    for k, v in pairs:
        require(k not in obj, "duplicate key")
        obj[k] = v
    return obj


def _invalid(_):
    raise ValueError("use integer tokens for scaled inputs")


def _tree(value, depth=0):
    require(depth <= 24, "excessive nesting")
    if type(value) is str:
        value.encode("utf-8")
    elif type(value) is list:
        require(len(value) <= 2048, "array limit")
        for item in value:
            _tree(item, depth + 1)
    elif type(value) is dict:
        require(len(value) <= 2048, "object limit")
        for key, item in value.items():
            require(type(key) is str, "non-string key")
            key.encode("utf-8")
            # Native validation can repeat an identifier in every diagnostic
            # for a relation. Bound it before the native pass builds errors.
            if key == "id" and type(item) is str:
                require(len(item) <= 256, "identifier limit")
            _tree(item, depth + 1)
    else:
        require(type(value) is int and abs(value) <= 2**63 - 1, "unsupported scalar")


def canonical(value):
    _tree(value)
    raw = json.dumps(
        value, ensure_ascii=True, sort_keys=True, separators=(",", ":")
    ).encode()
    require(len(raw) < CAP, "canonical size limit")
    return raw


def serialize(value):
    return canonical(value) + b"\n"


def read(path):
    path = Path(path)
    require(path.is_file(), "ordinary file required")
    with path.open("rb") as stream:
        raw = stream.read(CAP + 1)
    require(len(raw) <= CAP, "file size limit")
    try:
        value = json.loads(
            raw.decode("utf-8"),
            object_pairs_hook=_members,
            parse_float=_invalid,
            parse_constant=_invalid,
        )
    except RecursionError as err:
        raise ValueError("excessive nesting") from err
    canonical(value)
    return value


def _native(doc):
    payload = canonical(doc)
    schema = native.SCHEMA_PATH.read_bytes().replace(b"\r\n", b"\n")
    require(sha256(schema).hexdigest() == SCHEMA_SHA, "unexpected native schema")
    problems = native.validate(doc)
    require(not problems, "native graph validation failed")
    # Python's regex $ accepts an additional final newline. The written ID
    # grammar does not. References must resolve to these exact identifiers.
    for entry in [
        doc,
        *doc["sources"],
        *doc["contexts"],
        *doc["nodes"],
        *doc["relations"],
    ]:
        require(IDENTIFIER.fullmatch(entry["id"]) is not None, "invalid identifier")
    return sha256(payload).hexdigest()


def _rename(obj, fields):
    return {fields.get(k, k): v for k, v in obj.items()}


def _inverse(fields):
    return {v: k for k, v in fields.items()}


NODE_FIELDS = {
    "kind": "category",
    "context": "context_id",
    "expression": "inert_text",
    "quantity": "role_and_unit",
}
EDGE_FIELDS = {
    "kind": "relationship",
    "context": "context_id",
    "verification": "declared_check",
    "outputs": "conclusions",
    "mapping": "correspondences",
}


def _entity(node):
    out = _rename(node, NODE_FIELDS)
    out["category"] = NODES[node["kind"]]
    return out


def _relation(edge):
    out = _rename(edge, EDGE_FIELDS)
    out["relationship"] = RELATIONS[edge["kind"]]
    out["require_all"] = {
        "inputs": out.pop("inputs"),
        "conditions": out.pop("conditions"),
    }
    return out


def _entity_back(entry):
    node = _rename(entry, _inverse(NODE_FIELDS))
    node["kind"] = _inverse(NODES)[entry["category"]]
    return node


def _relation_back(entry):
    edge = _rename(entry, _inverse(EDGE_FIELDS))
    edge["kind"] = _inverse(RELATIONS)[entry["relationship"]]
    joint = edge.pop("require_all")
    edge["inputs"] = joint["inputs"]
    edge["conditions"] = joint["conditions"]
    return edge


def import_graph(doc):
    """Preserve list order and authored fields. Record recognition by content only."""
    identity = _native(doc)
    known = identity == FIXTURES.get(doc["id"])
    header = {
        k: v
        for k, v in doc.items()
        if k not in ("nodes", "relations", "sources", "contexts")
    }
    packet = {
        "format": "harmony.seed-g/1",
        "canonical_sha256": identity,
        "matched_revision": PIN if known else "unreviewed",
        "document": header,
        "references": doc["sources"],
        "physical_contexts": doc["contexts"],
        "entities": [_entity(n) for n in doc["nodes"]],
        "relations": [_relation(r) for r in doc["relations"]],
        "loss_report": {
            "discarded_fields": [],
            "lexical": ["whitespace", "object key order", "string escape spelling"],
            "unresolved_input_values": [
                n["id"]
                for n in doc["nodes"]
                if n.get("quantity", {}).get("role") == "input"
            ],
            "inert": [
                "expression text",
                "URI",
                "mapping rule",
                "evidence locator",
                "authored verification status",
            ],
            "unsupported": [
                "general proof",
                "equivalence of physical quantities",
                "empirical admission",
                "dynamic execution",
            ],
        },
    }
    # Detach nested lists from the caller and ensure this packet can be re-read.
    return json.loads(canonical(packet))


def export_graph(packet):
    """Reconstruct from the mapped fields, then verify the entire normalized form."""
    received = canonical(packet)
    try:
        graph = dict(
            packet["document"],
            sources=packet["references"],
            contexts=packet["physical_contexts"],
            nodes=[_entity_back(n) for n in packet["entities"]],
            relations=[_relation_back(r) for r in packet["relations"]],
        )
        require(
            canonical(import_graph(graph)) == received,
            "inconsistent interchange record",
        )
    except (AttributeError, KeyError, TypeError) as err:
        raise ValueError("invalid interchange record") from err
    return json.loads(canonical(graph))
