"""A small, deterministic, standard-library graph instrument.

Expressions are inert text. No expression is evaluated, rewritten or certified.
The schema interpreter implements only the keywords used in the bundled schema;
this is not an implementation of the complete JSON Schema specification.
"""

from __future__ import annotations

import json
import math
import re
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
SCHEMA_PATH = ROOT / "schemas" / "graph.schema.json"


class GraphError(ValueError):
    """An invalid input document, with a precise diagnostic."""


def _object_pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise GraphError(f"duplicate JSON object key: {key}")
        result[key] = value
    return result


def load_json(path: Path) -> Any:
    """Reject duplicate keys and non-finite numeric literals as well as bad JSON."""
    def reject_constant(value: str) -> None:
        raise GraphError(f"non-finite JSON value: {value}")

    def finite_float(value: str) -> float:
        parsed = float(value)
        if not math.isfinite(parsed):
            raise GraphError(f"non-finite JSON value: {value}")
        return parsed

    try:
        return json.loads(path.read_text(encoding="utf-8"),
                          object_pairs_hook=_object_pairs,
                          parse_constant=reject_constant,
                          parse_float=finite_float)
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        raise GraphError(f"{path}: {error}") from error


def _schema_errors(value: Any, schema: dict[str, Any], root: dict[str, Any],
                   path: str = "$") -> list[str]:
    """Apply exactly the structural keywords in graph.schema.json."""
    errors: list[str] = []
    if "$ref" in schema:
        ref = schema["$ref"]
        if not ref.startswith("#/$defs/"):
            raise GraphError(f"unsupported local schema reference: {ref}")
        return _schema_errors(value, root["$defs"][ref.rsplit("/", 1)[1]], root, path)
    kind = schema.get("type")
    types = {"object": dict, "array": list, "string": str,
             "boolean": bool, "integer": int, "number": (int, float)}
    if kind:
        correct = isinstance(value, types[kind])
        if kind in ("integer", "number") and isinstance(value, bool):
            correct = False
        if not correct:
            return [f"{path}: expected {kind}"]
    if "enum" in schema and value not in schema["enum"]:
        errors.append(f"{path}: value must be one of {schema['enum']}")
    if "const" in schema and value != schema["const"]:
        errors.append(f"{path}: expected {schema['const']!r}")
    if isinstance(value, dict):
        properties = schema.get("properties", {})
        for key in schema.get("required", []):
            if key not in value:
                errors.append(f"{path}: missing required property {key}")
        for key, item in value.items():
            if key in properties:
                errors.extend(_schema_errors(item, properties[key], root, f"{path}.{key}"))
            elif schema.get("additionalProperties") is False:
                errors.append(f"{path}: unexpected property {key}")
    if isinstance(value, list):
        if len(value) < schema.get("minItems", 0):
            errors.append(f"{path}: needs at least {schema['minItems']} item(s)")
        if schema.get("uniqueItems"):
            canonical = [json.dumps(item, sort_keys=True) for item in value]
            if len(set(canonical)) != len(canonical):
                errors.append(f"{path}: duplicate array items")
        if "items" in schema:
            for index, item in enumerate(value):
                errors.extend(_schema_errors(item, schema["items"], root, f"{path}[{index}]"))
    if isinstance(value, str):
        if len(value.strip()) < schema.get("minLength", 0):
            errors.append(f"{path}: non-blank text required")
        if "pattern" in schema and not re.search(schema["pattern"], value):
            errors.append(f"{path}: does not match {schema['pattern']}")
    for rule in schema.get("allOf", []):
        errors.extend(_schema_errors(value, rule, root, path))
    if "if" in schema and not _schema_errors(value, schema["if"], root, path):
        errors.extend(_schema_errors(value, schema.get("then", {}), root, path))
    return errors


def validate(document: Any) -> list[str]:
    """Return structural/provenance errors; success is not a proof of physics."""
    schema = load_json(SCHEMA_PATH)
    errors = _schema_errors(document, schema, schema)
    if errors:
        return errors

    by_id: dict[str, dict[str, Any]] = {}
    for group in ("sources", "contexts", "nodes", "relations"):
        for entry in document[group]:
            ident = entry["id"]
            if ident in by_id:
                errors.append(f"{group}: duplicate identifier {ident}")
            by_id[ident] = entry
    sources = {item["id"] for item in document["sources"]}
    contexts = {item["id"] for item in document["contexts"]}
    nodes = {item["id"]: item for item in document["nodes"]}

    for entry in document["nodes"] + document["relations"]:
        ident = entry["id"]
        if entry["context"] not in contexts:
            errors.append(f"{ident}: unknown context {entry['context']}")
        for origin in entry["provenance"]:
            if origin["source"] not in sources:
                errors.append(f"{ident}: unknown source {origin['source']}")

    for node in document["nodes"]:
        if node["kind"] != "quantity" and "quantity" in node:
            errors.append(f"{node['id']}: only a quantity node may have quantity metadata")

    for edge in document["relations"]:
        ident, kind = edge["id"], edge["kind"]
        referenced = edge["inputs"] + edge["outputs"] + edge["conditions"]
        missing = [item for item in referenced if item not in nodes]
        for item in missing:
            errors.append(f"{ident}: unknown node {item}")
        for item in edge["conditions"]:
            if item in nodes and nodes[item]["kind"] != "condition":
                errors.append(f"{ident}: condition reference {item} is not a condition node")
        if kind in {"derivation", "equivalence", "approximation", "limit"}:
            if not edge["conditions"]:
                errors.append(f"{ident}: {kind} requires explicit condition nodes")
            if set(edge["inputs"] + edge["conditions"]) & set(edge["outputs"]):
                errors.append(f"{ident}: an output cannot be its own premise")
        if kind == "equivalence":
            if edge["verification"]["status"] in {"numerical_checked", "empirical"}:
                errors.append(f"{ident}: a numerical/empirical check cannot certify exact equivalence")
            if not edge.get("mapping"):
                errors.append(f"{ident}: equivalence requires an explicit mapping and its domain")
        if kind in {"equivalence", "analogy"} and not edge.get("mapping"):
            if kind != "equivalence":
                errors.append(f"{ident}: analogy requires an explicit mapping")
        for mapping in edge.get("mapping", []):
            for side in ("from", "to"):
                if mapping[side] not in nodes:
                    errors.append(f"{ident}: mapping has unknown node {mapping[side]}")
        if kind in {"approximation", "limit"} and not edge.get("validity"):
            errors.append(f"{ident}: {kind} requires a validity/error or limit-path statement")
        verification = edge["verification"]
        if verification["status"] != "unverified" and not verification["evidence"]:
            errors.append(f"{ident}: a checked status requires evidence locators")
        if kind == "correlation" and not edge.get("data_basis"):
            errors.append(f"{ident}: correlation requires a dataset/distribution basis")
        if kind == "hypothesis" and verification["status"] != "unverified":
            errors.append(f"{ident}: a hypothesis edge stays unverified; record a new tested relation")
        if not missing and kind in {"derivation", "equivalence", "approximation", "limit"}:
            node_contexts = {nodes[item]["context"] for item in referenced}
            node_contexts.add(edge["context"])
            if len(node_contexts) > 1 and not edge.get("mapping"):
                errors.append(f"{ident}: cross-context reasoning requires an explicit mapping")
    return sorted(errors)


def summary(document: dict[str, Any]) -> dict[str, Any]:
    """Describe the corpus without interpreting check labels as scientific proof."""
    return {
        "id": document["id"], "purpose": document["purpose"],
        "nodes": len(document["nodes"]), "relations": len(document["relations"]),
        "node_kinds": dict(sorted(Counter(n["kind"] for n in document["nodes"]).items())),
        "relation_kinds": dict(sorted(Counter(e["kind"] for e in document["relations"]).items())),
        "declared_verification": dict(sorted(Counter(e["verification"]["status"]
                                                     for e in document["relations"]).items())),
        "interpretation": "Structural inventory only; verification labels are author-supplied metadata.",
    }


def _label(text: str) -> str:
    """Keep authored labels from becoming Mermaid directives or HTML."""
    text = " ".join(text.split())
    return (text.replace("&", "&amp;").replace('"', "&quot;")
            .replace("<", "&lt;").replace(">", "&gt;"))


def mermaid(documents: list[dict[str, Any]]) -> str:
    """Render each relation through a joint node so AND premises stay visible."""
    lines = ["flowchart TD", "    %% A relation node requires all incoming premises and conditions.",
             "    %% This view does not certify truth or merge physical entities."]
    for index, document in enumerate(sorted(documents, key=lambda x: x["id"])):
        prefix = f"g{index}_"
        lines.append(f'    subgraph {prefix}graph["{_label(document["title"])}"]')
        ids = {node["id"]: f"{prefix}n{i}" for i, node in enumerate(sorted(document["nodes"], key=lambda x: x["id"]))}
        for node in sorted(document["nodes"], key=lambda x: x["id"]):
            lines.append(f'        {ids[node["id"]]}["{_label(node["label"])}"]')
        for edge_index, edge in enumerate(sorted(document["relations"], key=lambda x: x["id"])):
            relation_id = f"{prefix}r{edge_index}"
            label = f"{edge['kind']}: {edge['label']}"
            lines.append(f'        {relation_id}{{"{_label(label)}"}}')
            for item in sorted(edge["inputs"]):
                lines.append(f"        {ids[item]} --> {relation_id}")
            for item in sorted(edge["conditions"]):
                lines.append(f"        {ids[item]} -. condition .-> {relation_id}")
            arrow = "-.->" if edge["kind"] in {"analogy", "hypothesis", "correlation"} else "-->"
            for item in sorted(edge["outputs"]):
                lines.append(f"        {relation_id} {arrow} {ids[item]}")
        lines.append("    end")
    return "\n".join(lines) + "\n"
