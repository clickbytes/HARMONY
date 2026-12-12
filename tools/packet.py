"""Manual, offline HARMONY research packets. No writes, remote calls or shell dispatch."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys
import unicodedata

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
REVISION = "7f6012027b748c06568d17a9579ecfc512327c45"
LIMIT = 65536
FIXTURES = "research/handoffs/example/HARMONY/"
PINS = {
    "registry/capabilities.json": "ad1d2e2a5d3ea1215f4f6b4f0666323f1ddfb78e9f7a98d9c79f1ba8c68eb7ec",
    "registry/sources.lock.json": "fe4758e594638af29b3c1613f294d3533ef5f7f0dfa6de1d9358087ec7a6964f",
    "docs/spec/feedback/capabilities.json": "aea472d0435237fa899d39a927e090d53a96f82e4c7fbc2e763d3215b8944473",
    "docs/spec/feedback/capabilities-v1.schema.json": "4f58168d72c61ad1f350331274ee55482877171ff27cf86764950dd8125b71b9",
    "docs/spec/feedback/gap-v1.schema.json": "3f5770423c2a7f6bc3f0b1cbcea3bf274d2c0dca07661c99bbb97e52a3be42cc",
    "research/handoffs/example/HARMONY/derivation.json": "22d2e36ce1a3e13aac3d9d81ff84825800b9d8783d522638dca3d334ca7ce11e",
    "research/handoffs/example/HARMONY/protocol.md": "a3f549a12d21df295de46cde7ef324cbbab0a73bc67f552eec015d6692ecd3d3",
    "research/handoffs/example/HARMONY/questions.json": "3fc532171bb8641daa1c971e8563e85856647612f1d16c9246a5824377cc3f11",
}
PREFIX = "example:HARMONY/"
QUALIFIED = {PREFIX + f"GAP-{i:04d}" for i in range(100, 105)}
RULES = {
    "external_writes": [],
    "transmit": False,
    "execute": False,
    "registry_updates": False,
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(data):
    return sha256(data).hexdigest()


def encode(obj):
    return json.dumps(
        obj, sort_keys=True, ensure_ascii=True, separators=(",", ":"), allow_nan=False
    ).encode()


def unique(pairs):
    values = dict(pairs)
    require(len(pairs) == len(values), "duplicate key")
    return values


def parse(raw):
    """External wire data must already have one unambiguous canonical representation."""
    require(type(raw) is bytes and 0 < len(raw) <= LIMIT, "invalid input size")
    raw = (
        raw.removesuffix(b"\r\n") if raw.endswith(b"\r\n") else raw.removesuffix(b"\n")
    )
    try:
        doc = json.loads(raw.decode("utf-8"), object_pairs_hook=unique)
        require(type(doc) is dict and encode(doc) == raw, "noncanonical JSON object")
        return doc
    except (ValueError, RecursionError, OverflowError) as exc:
        raise ValueError("invalid or noncanonical JSON") from exc


def _load():
    """Only these installed files are readable. The inventory never chooses a path."""
    inputs = {}
    for key, expected in PINS.items():
        path = ROOT / key
        require(path.resolve() == path and path.is_file(), "invalid local input")
        with path.open("rb") as stream:
            raw = stream.read(LIMIT + 1)
        require(len(raw) <= LIMIT, "oversize local input")
        raw = raw.replace(b"\r\n", b"\n")
        require(digest(raw) == expected, "changed local input")
        inputs[key] = (
            json.loads(raw, object_pairs_hook=unique)
            if key.endswith(".json")
            else raw.decode()
        )
    return inputs


def _profile(inputs, qualified):
    require(
        type(qualified) is str and qualified in QUALIFIED,
        "unknown or non-example identity",
    )
    book = inputs[FIXTURES + "questions.json"]
    records = {PREFIX + row["id"]: row for row in book["records"]}
    require(
        len(records) == len(book["records"]) and records.keys() == QUALIFIED,
        "invalid example inventory",
    )
    entry = records[qualified]
    template = book["templates"][entry["template"]].copy()
    default = template.pop("capability")
    need = entry.get("requires", default)
    requested = template.pop("artifact")
    duplicate = entry.get("duplicate_of")
    if duplicate is not None:
        require(duplicate in records and duplicate != qualified, "bad duplicate link")
        prior = records[duplicate]
        require(
            "duplicate_of" not in prior
            and prior["template"] == entry["template"]
            and need == prior.get("requires", default),
            "duplicate scope mismatch",
        )
    return (
        entry,
        need,
        requested,
        duplicate,
        {**book["common"], **template, "id": entry["id"]},
    )


def _validate(doc, schema):
    require(Draft202012Validator(schema).is_valid(doc), "invalid local record")


def _match(inputs, need, category, advisers):
    inventory = inputs["registry/capabilities.json"]
    sources = inputs["registry/sources.lock.json"]["candidates"]
    directory = inputs["docs/spec/feedback/capabilities.json"]
    _validate(directory, inputs["docs/spec/feedback/capabilities-v1.schema.json"])
    require(
        inventory["command_policy"] == "documentation_only", "invalid inventory policy"
    )
    matches = [c for c in inventory["entries"] if c["id"] == need]
    require(len(matches) <= 1, "ambiguous capability")
    if not matches:
        require(not advisers, "unmatched question with advisers")
        return None, []
    capability = matches[0]
    primary = capability["source"]
    participants = [primary, *advisers]
    require(len(set(participants)) == len(participants), "duplicate participant")
    selected = []
    for owner in participants:
        require(owner.casefold() != "gerg", "historical source only")
        roles = [row for row in directory["projects"] if row["id"] == owner]
        pins = [row for row in sources if row["id"] == owner]
        require(len(roles) == len(pins) == 1, "unknown or ambiguous source")
        role, source = roles[0], pins[0]
        require(
            not source["archived"] and source["visibility"] == "public",
            "unavailable source",
        )
        if owner == primary:
            require(
                category in role["categories"]
                and source["path"] == capability["evidence"],
                "capability or category mismatch",
            )
        selected.append(
            {
                k: source[k]
                for k in (
                    "id",
                    "repository",
                    "revision",
                    "path",
                    "blob",
                    "native_rules_blob",
                    "reading",
                    "license_probe",
                    "execution",
                )
            }
        )
    return {
        k: capability[k] for k in ("id", "status", "limit", "description")
    }, selected


def _decision(inputs, qualified):
    entry, need, artifact, duplicate, snapshot = _profile(inputs, qualified)
    capability, participants = _match(
        inputs, need, snapshot["category"], entry["advisers"]
    )
    primary = participants[0]["id"] if participants else None
    status = "review_package"
    if duplicate is not None:
        status = "duplicate"
    elif primary is None:
        status = "unmatched"
    elif entry["permission"] != "review_package":
        status = "denied"
    if status == "review_package":
        require(
            qualified in {PREFIX + "GAP-0100", PREFIX + "GAP-0101"}, "unreviewed export"
        )
    return (
        dict(
            identity=qualified,
            status=status,
            required_capability=need,
            primary=primary,
            advisers=entry["advisers"],
            reason=entry["reason"],
            duplicate_of=duplicate,
            transmit=False,
        ),
        snapshot,
        capability,
        participants,
        artifact,
    )


def route(qualified):
    return _decision(_load(), qualified)[0]


def _member(name, content):
    data = content.encode() if isinstance(content, str) else encode(content)
    return dict(name=name, sha256=digest(data), bytes=len(data), content=content)


def _seal(body):
    return {"body": body, "sha256": digest(encode(body))}


def _request(qualified):
    inputs = _load()
    route, snapshot, capability, participants, artifact = _decision(inputs, qualified)
    require(route["status"] == "review_package", "stays local: " + route["status"])
    disclosure = dict(
        mode="review_package",
        limits=(
            "Synthetic example. Offline local review only. No transmission, writing or execution. "
            "No partner response, sensor calibration or licence to reuse partner code is supplied."
        ),
    )
    snapshot["routing"] = {k: route[k] for k in ("primary", "advisers", "reason")}
    snapshot["disclosure"] = disclosure
    snapshot["prior_work"] = dict(
        checked=["docs/SCOPE.md", "docs/GAP_EXAMPLE.md"],
        outcome="related",
        related=["docs/SCOPE.md#the-same-system-can-need-two-levels-of-detail"],
        note="Same form of hidden split. This example uses different rates and an explicit half-life protocol.",
    )
    _validate(snapshot, inputs["docs/spec/feedback/gap-v1.schema.json"])
    protocol = inputs[FIXTURES + "protocol.md"]
    require(
        digest(protocol.encode()) == snapshot["protocol"]["sha256"], "protocol mismatch"
    )
    members = [
        _member("snapshot.json", snapshot),
        _member("protocol.md", protocol),
        _member("derivation.json", inputs[FIXTURES + "derivation.json"]),
        _member("disclosure.json", disclosure),
    ]
    return _seal(
        dict(
            format="harmony.handoff/1",
            task="G04.02",
            identity=qualified,
            source={"repository": "clickbytes/HARMONY", "revision": REVISION},
            requested_artifact=artifact,
            capability=capability,
            candidates=participants,
            permissions={**RULES, "external_writes": []},
            budget={"wall_seconds": 120, "rss_bytes": 2**31},
            stop="Answer the bounded question or report missing information or exhausted budget.",
            members=members,
        )
    )


def export(qualified):
    """Produce canonical bytes, containing only the selected question's four members."""
    raw = encode(_request(qualified))
    require(len(raw) < LIMIT, "packet size exceeded")
    return raw


def verify(qualified, raw):
    """The local pinned reconstruction is authoritative even for a rehashed forgery."""
    supplied = parse(raw)
    expected = _request(qualified)
    require(encode(supplied) == encode(expected), "request does not match local origin")
    return dict(
        identity=qualified,
        request_sha256=expected["sha256"],
        status="verified_local_copy",
        transmit=False,
    )


def _response_header(request):
    body = request["body"]
    snap = body["members"][0]["content"]
    return dict(
        format="harmony.handoff-response/1",
        identity=body["identity"],
        request_sha256=request["sha256"],
        source=body["source"],
        author="HARMONY local example",
        response_id=body["identity"] + "/reply-1",
        protocol=snap["protocol"],
        comparison=snap["comparison"],
        inputs=snap["fixture"],
        requested_artifact=body["requested_artifact"],
        role="unverified_synthetic_reply",
    )


def _text(value):
    return (
        type(value) is str
        and 0 < len(value) <= 1024
        and value.strip()
        and all(
            unicodedata.category(c)[0] != "C" and c not in "\u2028\u2029" for c in value
        )
    )


def receive(qualified, raw):
    """Issue a review receipt. Free text is inert, untrusted and never a disposition."""
    reply = parse(raw)
    request = _request(qualified)
    require(
        reply.keys() == {"body", "sha256"} and type(reply["body"]) is dict,
        "invalid response form",
    )
    body = reply["body"]
    require(reply["sha256"] == digest(encode(body)), "response digest mismatch")
    header = _response_header(request)
    require(
        body.keys() == header.keys() | {"proposal"}
        and encode({k: body[k] for k in header}) == encode(header),
        "changed response context",
    )
    proposal = body["proposal"]
    fields = {"status", "statement", "uncertainty", "limitations", "falsifier"}
    require(
        type(proposal) is dict
        and proposal.keys() == fields
        and all(_text(v) for v in proposal.values())
        and proposal["status"] in ("proposed", "declined", "needs_input"),
        "invalid response fields",
    )
    pending = {
        "proposed": "pending_independent_replay",
        "declined": "declined_local_fixture",
        "needs_input": "unresolved_local_fixture",
    }
    return dict(
        format="harmony.handoff-receipt/1",
        identity=qualified,
        source_revision=REVISION,
        request_sha256=request["sha256"],
        response_sha256=reply["sha256"],
        status=pending[proposal["status"]],
        response_id=body["response_id"],
        transmit=False,
        scientific_disposition=None,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("action", choices=("route", "export", "verify", "import"))
    parser.add_argument("identity", help="full example:HARMONY/GAP-NNNN identity")
    args = parser.parse_args()
    try:
        if args.action == "route":
            out = encode(route(args.identity))
        elif args.action == "export":
            out = export(args.identity)
        else:
            func = verify if args.action == "verify" else receive
            out = encode(func(args.identity, sys.stdin.buffer.read(LIMIT + 1)))
        sys.stdout.buffer.write(out + b"\n")
    except (ValueError, OSError, RuntimeError) as exc:
        print(f"Refused: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
