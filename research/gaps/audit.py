"""Independent format, source and command checks. Write only to temporary storage."""

from decimal import Decimal as D, localcontext
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[2]
TUTORIAL = Path("docs/spec/feedback")
GAPS = Path("research/gaps")
CASES = GAPS / "research/HARMONY"
PROOFS = {
    "network-iteration": Path("research/iterations/2026-12-12-G03.02.md"),
    "network-review": Path("research/reviews/G03.02.md"),
    "network-checks": Path("research/evidence/G03.02/checks.jsonl"),
}
DIAGNOSES = {"GAP-0002": "numerical", "GAP-0003": "implementation_defect"}


def lf(path):
    return (ROOT / path).read_bytes().replace(b"\r\n", b"\n")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def validator(path):
    schema = json.loads(lf(path))
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema)


def high_rate(work, network):
    """Replay the G04.01 independent reviewer’s analytical control for GAP-0002."""
    template = json.loads(lf("knowledge/models/networks/ramp.json"))
    scenario = template | {
        "id": "upper",
        "initial": [32, 0, 32],
        "rates_per_s": {name: 0.25 for name in template["rates_per_s"]},
        "inflow_a": {"start_mol_per_s": 0.1, "slope_mol_per_s2": 0},
    }
    raw = json.dumps(scenario, sort_keys=True).encode()
    path = work / "upper.json"
    path.write_bytes(raw)
    curve = []
    with localcontext() as ctx:
        ctx.prec = 80
        for steps in (1, 2, 4, 8, 16, 32):
            run = subprocess.run(
                [network, path, str(steps)], capture_output=True, timeout=10
            )
            assert run.returncode == 0 and not run.stderr
            data = json.loads(run.stdout)
            assert data["input_sha256"] == sha(raw)
            trajectory = data["trajectory"]
            assert (
                trajectory["steps_per_second"] == steps
                and len(trajectory["samples"]) == 31
            )
            errors = []
            worst = D(0)
            for t, row in enumerate(trajectory["samples"]):
                assert row["seconds"] == t
                # T=A+B+C, U=A-C, V=A-2B+C. With all four rates equal,
                # T'=1/10, U'=1/10-U/4, V'=1/10-3V/4. Use the exact decimal input.
                total = 64 + D(t) / 10
                u = D(".4") * (1 - (-D(t) / 4).exp())
                limit = D(2) / 15
                v = limit + (64 - limit) * (-D(3) * t / 4).exp()
                expected = [
                    (2 * total + v + 3 * u) / 6,
                    (total - v) / 3,
                    (2 * total + v - 3 * u) / 6,
                ]
                a, b, c = map(D, row["stock_mol"])
                p, q = map(D, row["transfer_mol"])
                feed = D(row["inflow_mol"])
                residuals = (
                    a + b + c - total,
                    a + p - feed - 32,
                    b - p + q,
                    c - q - 32,
                    feed - D(t) / 10,
                    D(row["residual_mol"]),
                    D(row["total_mol"]) - total,
                )
                worst = max(worst, *map(abs, residuals))
                errors.extend(
                    (abs(x - y), t, ch)
                    for x, y, ch in zip((a, b, c), expected, "ABC", strict=True)
                )
            err, when, stock = max(errors)
            assert worst <= D("2e-12")
            curve.append(
                {
                    "steps_per_second": steps,
                    "error_mol": float(err),
                    "seconds": when,
                    "stock": stock,
                    "balance_mol": float(worst),
                    "output_sha256": sha(run.stdout),
                }
            )
        assert err > D("5e-10"), (
            "Revisit the original counterexample if accuracy improves"
        )
    return {"input_sha256": sha(raw), "criterion_mol": 5e-10, "curve": curve}


def check_identifier(work, network):
    models = Path("knowledge/models/networks")
    current = lf(models / "network.schema.json")
    original = current.replace(rb"(?![\\s\\S])", b"$")
    assert (
        sha(original)
        == "7e83b6a4c4870e968612a2b75d94bfbfab292c43fe7edb23ac15ac5bf51846fa"
    )
    scenario = json.loads(lf(models / "ramp.json")) | {"id": "a\n"}
    assert Draft202012Validator(json.loads(original)).is_valid(scenario)
    assert not Draft202012Validator(json.loads(current)).is_valid(scenario)
    case = work / "bad-id.json"
    case.write_text(json.dumps(scenario), encoding="utf-8")
    run = subprocess.run([network, case, "32"], capture_output=True, timeout=10)
    assert run.returncode == 2 and not run.stdout and run.stderr
    return {
        "original_schema_sha256_lf": sha(original),
        "original_admits": True,
        "corrected_admits": False,
        "network_exit": run.returncode,
    }


def main(work, exe, network):
    accepted, refused = [], []

    def command(name, *args, refuse=False):
        result = subprocess.run([exe, *args], capture_output=True, timeout=10)
        if refuse:
            assert result.returncode == 2 and result.stderr and not result.stdout, name
            assert (
                b"private" not in result.stderr
                and str(work).encode() not in result.stderr
            )
            refused.append(name)
            return
        assert not result.stderr and result.returncode == 0, (name, result.stderr)
        accepted.append(name)
        return json.loads(result.stdout)

    for name, schema in [("gap-0001", "gap-v1"), ("capabilities", "capabilities-v1")]:
        validator(TUTORIAL / f"{schema}.schema.json").validate(
            json.loads(lf(TUTORIAL / f"{name}.json"))
        )
    result = command("example", "tutorial", ROOT)
    with localcontext() as ctx:
        ctx.prec = 70
        lower = (D(-1).exp() - D(-3).exp()) / 2
        error = abs(D(result["bound_mol"]) - lower)
        assert lower > D(".01") and error < D("1e-14")
    assert result == {
        "gap_id": "example:HARMONY/GAP-0001",
        "status": "triaged",
        "disclosure": "local_only",
        "bound_mol": result["bound_mol"],
        "limit_mol": 0.01,
        "excludes_common_point": True,
        "transmission_authorized": False,
        "live_count": 0,
    }

    def copy(rel):
        target = work / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(lf(rel).replace(b"\n", b"\r\n"))
        return target

    for file in ("capabilities.json", "gap-0001.json"):
        copy(TUTORIAL / file)
    assert result == command("CRLF example", "tutorial", work)
    for file in ("capabilities.json", "gap-0001.json"):
        copy(TUTORIAL / file).write_bytes(lf(TUTORIAL / file) + b" ")
        command("tampered " + file, "tutorial", work, refuse=True)
        copy(TUTORIAL / file)

    schema = validator("schemas/gap/event-v1.schema.json")
    catalog = json.loads(lf(GAPS / "catalog.json"))
    assert len(catalog) == 4
    for path in PROOFS.values():
        copy(path)
    for gap in DIAGNOSES:
        copy(CASES / gap / "protocol.md")
    seen = set()
    summaries = []
    for gap, diagnosis in DIAGNOSES.items():
        rel = CASES / gap
        src = ROOT / rel / "events.jsonl"
        events = lf(src).split(b"\n")
        assert len(events) == 3 and events.pop() == b""
        prev = ""
        for index, line in enumerate(events):
            event = json.loads(line)
            schema.validate(event)
            assert (
                event["previous_sha256"] == prev
                and event["gap_id"] == "research:HARMONY/" + gap
            )
            assert event["action"]["kind"] == ("open", "triage")[index]
            assert event["actor"] == "codex" and event["event_id"] not in seen
            seen.add(event["event_id"])
            prev = sha(line)
            evidence = PROOFS[event["evidence_id"]]
            protocol = rel / "protocol.md"
            assert sha(lf(evidence)) == event["evidence_sha256_lf"]
            assert sha(lf(protocol)) == event["protocol_sha256_lf"]
            grant = {
                k: event[k]
                for k in (
                    "actor",
                    "gap_id",
                    "protocol_sha256_lf",
                    "evidence_id",
                    "evidence_sha256_lf",
                )
            }
            grant.update(stage=event["action"]["kind"], event_sha256=prev)
            assert {
                "grant": grant,
                "evidence_path": evidence.as_posix(),
                "protocol_path": protocol.as_posix(),
            } in catalog
        assert event["action"]["diagnosis"] == diagnosis
        assert (
            event["action"]["route"] == "local"
            and event["action"]["disclosure"] == "local_only"
        )
        summary = command(gap + " replay", "replay", ROOT, src)
        assert summary == {
            "gap_id": "research:HARMONY/" + gap,
            "status": "triaged",
            "events": 2,
            "last_sha256": prev,
            "protocol_sha256_lf": sha(lf(protocol)),
            "diagnosis": diagnosis,
            "severity": "limiting",
            "disposition": None,
            "decisions": [],
        }
        summaries.append(summary)
        command(gap + " preview", "preview", ROOT, src, refuse=True)
        output = work / "private-output"
        command(gap + " export", "export", ROOT, src, output, refuse=True)
        assert not output.exists()
        dst = work / (gap + ".jsonl")
        entry = work / "entry.json"

        def attempt(label, raw, refuse=True):
            before = dst.read_bytes() if dst.exists() else None
            entry.write_bytes(raw + b"\r\n")
            value = command(
                gap + " " + label, "append", work, dst, entry, refuse=refuse
            )
            after = dst.read_bytes() if dst.exists() else None
            assert after == (before if refuse else (before or b"") + raw + b"\n")
            return value

        attempt("triage first", events[1])
        assert attempt("open", events[0], False)["status"] == "open"
        attempt("duplicate", events[0])
        for field, value in [
            ("route", "GERG"),
            ("route", "PRISM"),
            ("route", "unknown"),
            ("path", "C:/private/note"),
            ("diagnosis", "speculation"),
        ]:
            altered = event | {"action": event["action"] | {field: value}}
            assert not schema.is_valid(altered)
            attempt(f"{field} {value.split('/')[0]}", json.dumps(altered).encode())
        for field, value in [
            ("actor", "other"),
            ("reason", "New interpretation"),
            ("evidence_sha256_lf", sha(b"fake")),
        ]:
            altered = event | {field: value}
            schema.validate(altered)
            attempt("unapproved " + field, json.dumps(altered).encode())
        attempt("extra record", events[1] + b"\n" + events[1])
        assert attempt("triage", events[1], False) == summary
        attempt("duplicate triage", events[1])
        dst.write_bytes(lf(src).replace(b"\n", b"\r\n"))
        assert command(gap + " CRLF", "replay", work, dst) == summary
        for label, bad in [
            ("torn", lf(src)[:-1]),
            ("empty", b""),
            ("excess", b" " * 1048577),
            ("invalid UTF-8", b"\xff\n"),
            ("changed event", lf(src).replace(b"codex", b"other")),
        ]:
            dst.write_bytes(bad)
            command(gap + " " + label, "replay", work, dst, refuse=True)
        dst.write_bytes(lf(src)[:-1])
        attempt("append to torn file", events[1])
        for path in (protocol, evidence):
            target = copy(path)
            target.write_bytes(lf(path) + b" ")
            command(gap + " changed " + path.name, "replay", work, src, refuse=True)
            target.unlink()
            command(gap + " absent " + path.name, "replay", work, src, refuse=True)
            copy(path)
    return {
        "tutorial": result,
        "bound_error_mol": str(error),
        "live": summaries,
        "high_rate": high_rate(work, network),
        "schema_disagreement": check_identifier(work, network),
        "accepted": accepted,
        "refused": refused,
    }


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 3:
        raise SystemExit(
            "use Python without -O and supply harmony-gaps and harmony-network"
        )
    with tempfile.TemporaryDirectory() as folder:
        print(
            json.dumps(
                main(
                    Path(folder), *(Path(x).resolve(strict=True) for x in sys.argv[1:])
                ),
                indent=2,
            )
        )
