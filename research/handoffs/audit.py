"""Independent offline, mathematical and byte-level checks on the two example packages."""

from decimal import Decimal, localcontext
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from time import perf_counter_ns

from jsonschema import Draft202012Validator

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SCRIPT = ROOT / "tools/packet.py"
PREFIX = "example:HARMONY/GAP-010"
SOURCE = "7f6012027b748c06568d17a9579ecfc512327c45"


def require(ok, reason):
    if not ok:
        raise AssertionError(reason)


def wire(obj):
    return json.dumps(
        obj, sort_keys=True, separators=(",", ":"), allow_nan=False
    ).encode()


def sha(data):
    return sha256(data).hexdigest()


def read(n, part):
    return (HERE / f"packages/010{n}-{part}.json").read_bytes().replace(b"\r\n", b"\n")


def reference():
    with localcontext() as ctx:
        ctx.prec = 85
        first = (-Decimal(2).ln()).exp()
        second = (-2 * Decimal(2).ln()).exp()
        peak = Decimal(0)
        for i in range(17):
            f = Fraction(i, 16)
            a1, a2 = f / 2, (1 - f) / 4
            require(a1 + (f - a1) == f and a2 + (1 - f - a2) == 1 - f, "cell balance")
            require(f / 2 + (1 - f) / 2 == Fraction(1, 2), "equal-rate control")
            actual = (first * i + second * (16 - i)) / 16
            target = a1 + a2
            peak = max(
                peak, abs(actual - Decimal(target.numerator) / target.denominator)
            )
        require(peak <= Decimal("1e-60"), "exponential precision")
        half_gap = (Fraction(1, 2) - Fraction(1, 4)) / 2
        limit = Fraction(1, 16)
        # Affine in the signed reading error, so the two extreme errors are sufficient.
        bound = max(abs(delta / 4) for delta in [Fraction(-1, 4), Fraction(1, 4)])
        require(half_gap > limit == bound and Fraction(1, 2) / 4 > limit, "comparison")
        return {
            "pooled_mol": str(half_gap),
            "additional_mol": str(bound),
            "limit_mol": str(limit),
            "checks": 17,
            "peak_error_mol": str(peak),
        }


def invoke(folder, log, action, identity, raw=b"", expected=0):
    start = perf_counter_ns()
    run = subprocess.run(
        [sys.executable, "-B", SCRIPT, action, identity],
        input=raw,
        cwd=folder,
        capture_output=True,
        timeout=10,
    )
    elapsed = perf_counter_ns() - start
    require(
        run.returncode == expected, (action, identity, run.returncode, run.stderr[:200])
    )
    out = run.stdout.replace(b"\r\n", b"\n")
    log.append(
        dict(
            action=action,
            identity=identity,
            exit=run.returncode,
            wall_ns=elapsed,
            stdin_sha256=sha(raw),
            stdout_sha256_lf=sha(out),
            stderr_sha256=sha(run.stderr),
        )
    )
    require(
        (bool(run.stderr), bool(run.stdout)) == (expected != 0, expected == 0),
        "unexpected output",
    )
    return out


def check_package(n, raw, owner, answer):
    request = json.loads(raw)
    require(
        wire(request) + b"\n" == raw
        and sha(wire(request["body"])) == request["sha256"],
        "request digest",
    )
    body = request["body"]
    require(
        body["source"] == {"repository": "clickbytes/HARMONY", "revision": SOURCE},
        "source",
    )
    require(
        body["identity"] == PREFIX + str(n) and body["requested_artifact"] == answer,
        "routing target",
    )
    require(
        body["permissions"]
        == {
            "execute": False,
            "registry_updates": False,
            "transmit": False,
            "external_writes": [],
        },
        "authority",
    )
    directory = json.loads((ROOT / "registry/sources.lock.json").read_bytes())[
        "candidates"
    ]
    require(body["candidates"][0]["id"] == owner, "primary")
    for record in body["candidates"]:
        source = next(entry for entry in directory if entry["id"] == record["id"])
        require(all(record[key] == source[key] for key in record), "partner pin")
    members = body["members"]
    require(
        [m["name"] for m in members]
        == ["snapshot.json", "protocol.md", "derivation.json", "disclosure.json"],
        "members",
    )
    for member in members:
        content = member["content"]
        payload = content.encode() if type(content) is str else wire(content)
        require(
            len(payload) == member["bytes"] and sha(payload) == member["sha256"],
            "member digest",
        )
    question = members[0]["content"]
    schema = json.loads((ROOT / "docs/spec/feedback/gap-v1.schema.json").read_bytes())
    Draft202012Validator(schema).validate(question)
    require(question["protocol"]["sha256"] == members[1]["sha256"], "protocol")
    require(question["fixture"]["split_observed"] is bool(n), "hidden information")
    metric = question["comparison"]
    require(
        metric["operator"] == "<="
        and metric["unit"] == "mol"
        and Fraction(metric["limit"]) == Fraction(1, 16)
        and Fraction(metric["value"]) == Fraction(1, 16 if n else 8),
        "acceptance metric",
    )
    for other in range(5):
        if n != other:
            require(f"GAP-010{other}".encode() not in raw, "unselected snapshot")

    def check_fields(node):
        if isinstance(node, dict):
            require(
                not (node.keys() & {"command", "script", "url", "shell"}),
                "unexpected action",
            )
            for value in node.values():
                check_fields(value)
        elif isinstance(node, list):
            for value in node:
                check_fields(value)

    check_fields(request)
    require(b"local_only" not in raw, "nonpublic member")
    return request["sha256"]


def main():
    report = {"reference": reference(), "local_examples": {}, "calls": []}
    expected = [
        ("review_package", "FRACTALS"),
        ("review_package", "PRISM"),
        ("denied", "FRACTALS"),
        ("unmatched", None),
        ("duplicate", "FRACTALS"),
    ]
    with tempfile.TemporaryDirectory() as name:
        folder = Path(name)
        log = report["calls"]
        for n, (status, owner) in enumerate(expected):
            identity = PREFIX + str(n)
            route = json.loads(invoke(folder, log, "route", identity))
            require(
                route["status"] == status
                and route["primary"] == owner
                and route["transmit"] is False,
                "route",
            )
            require(
                route["duplicate_of"] == (PREFIX + "0" if n == 4 else None), "duplicate"
            )
            report["local_examples"][identity] = dict(route=route)
            if n > 1:
                invoke(folder, log, "export", identity, expected=2)
                invoke(folder, log, "import", identity, read(0, "reply"), 2)
                continue
            raw = invoke(folder, log, "export", identity)
            require(raw == read(n, "request"), "export reproduction")
            tag = check_package(
                n, raw, owner, ["endpoint_bound", "conditional_bound"][n]
            )
            verified = json.loads(invoke(folder, log, "verify", identity, raw))
            require(
                verified["request_sha256"] == tag and verified["transmit"] is False,
                "verify",
            )
            reply = read(n, "reply")
            receipt = invoke(folder, log, "import", identity, reply)
            require(receipt == read(n, "receipt"), "receipt reproduction")
            data = json.loads(receipt)
            require(
                data["scientific_disposition"] is None
                and data["request_sha256"] == tag
                and data["response_sha256"] == sha(wire(json.loads(reply)["body"]))
                and data["status"] == "pending_independent_replay",
                "invalid disposition",
            )
            report["local_examples"][identity].update(sha256=tag, receipt=data)
            invoke(folder, log, "verify", identity, read(1 - n, "request"), 2)
            invoke(folder, log, "import", identity, read(1 - n, "reply"), 2)
        for label in [
            "example:HARMONY/GAP-0001",
            "research:HARMONY/GAP-0002",
            "research:HARMONY/GAP-0003",
            "GAP-0100",
            "example:GERG/GAP-0100",
            "../GAP-0100",
        ]:
            invoke(folder, log, "export", label, expected=2)
        require(not list(folder.iterdir()), "unexpected working directory writes")
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
