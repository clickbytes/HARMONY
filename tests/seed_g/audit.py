"""Drive the public interchange interface and the two compiled library entry points."""

from copy import deepcopy
from decimal import Decimal as D, getcontext
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from time import perf_counter_ns

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[2]
APP = ROOT / "adapters/seed_g"
UP = APP / "upstream"
EX = APP / "examples"
getcontext().prec = 80


def checksum(raw):
    return sha256(raw).hexdigest()


def encode(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode()


def main(probe, family, work):
    calls = []

    def invoke(what, *args, ok=True):
        before = perf_counter_ns()
        p = subprocess.run(args, cwd=ROOT, timeout=10, capture_output=True)
        ns = perf_counter_ns() - before
        assert (
            p.returncode == (0 if ok else 2)
            and bool(p.stdout) == ok
            and bool(p.stderr) != ok
        ), (what, p.returncode, p.stderr)
        assert b"Traceback" not in p.stderr
        calls.append(
            dict(
                case=what,
                exit=p.returncode,
                wall_ns=ns,
                out_sha256=checksum(p.stdout),
                err_sha256=checksum(p.stderr),
            )
        )
        return p.stdout

    def cli(action, *args, ok=True):
        return invoke(
            action, sys.executable, "-B", "-m", "adapters.seed_g", action, *args, ok=ok
        )

    schema = json.loads((UP / "schemas/graph.schema.json").read_bytes())
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema)
    records = {}
    cases = {}
    for name in ["diffusion", "oscillators"]:
        infile = UP / "data/graphs" / (name + ".json")
        raw = infile.read_bytes()
        doc = json.loads(raw)
        validator.validate(doc)
        result = cli("import", infile)
        dest = work / (name + ".packet")
        dest.write_bytes(result)
        cases[name] = dest
        packet = json.loads(result)
        assert packet["canonical_sha256"] == checksum(encode(doc))
        assert not packet["loss_report"]["discarded_fields"]
        reconstructed = cli("export", dest)
        assert json.loads(reconstructed) == doc
        validator.validate(json.loads(reconstructed))
        repeat = work / (name + ".roundtrip")
        repeat.write_bytes(reconstructed)
        assert cli("import", repeat) == result
        records[name] = dict(
            source_sha256_lf=checksum(raw.replace(b"\r\n", b"\n")),
            packet_sha256=checksum(result),
            restored_sha256=checksum(reconstructed),
            node_count=len(doc["nodes"]),
            relation_count=len(doc["relations"]),
            loss_report=packet["loss_report"],
        )
    consequence = json.loads(cli("derive", cases["diffusion"], EX / "derive.json"))
    assert consequence["outputs"] == ["law.diffusion"]
    assert consequence["status"] == "conditional_equation_only"
    scratch = work / "request.json"
    question = json.loads((EX / "derive.json").read_bytes())
    decisions = []
    for mask in range(32):
        given = [k for i, k in enumerate(question["given"]) if mask & (1 << i)]
        scratch.write_bytes(encode(question | dict(given=given)))
        reply = cli("derive", cases["diffusion"], scratch, ok=mask == 31)
        if reply:
            assert json.loads(reply) == consequence
        decisions.append(dict(mask=mask, given=given, exit=calls[-1]["exit"]))
    cli("derive", cases["oscillators"], EX / "derive.json", ok=False)
    for raw in [
        b"{}",
        b'{"id":"a","id":"a"}',
        b"\xff",
        b"[" * 5000 + b"]" * 5000,
        b"0" * 524289,
    ]:
        scratch.write_bytes(raw)
        cli("import", scratch, ok=False)

    def bind(name, request):
        scratch.write_bytes(encode(request))
        return json.loads(cli("bind", cases[name], scratch))

    def test(name, ledger):
        ports = ledger["actual_ports"]
        args = [p["argument"] for p in ports]
        actual = json.loads(invoke("probe " + name, probe, name, *args))
        assert set(actual["ports"]) == {p["name"] for p in ports}
        assert len(ports) == len(actual["ports"])
        assert all(actual["ports"][p["name"]] == float(p["argument"]) for p in ports)
        assert ledger["numerical_values_supplied_by_graph"] == 0
        return actual

    ledgers = {}
    comparisons = []
    for name, graph, changes in [
        (
            "diffusion",
            "diffusion",
            [
                (None, None),
                ("rms_nm", 4000),
                ("diffusivity_um2_per_s", 2000),
                ("rms_nm", 0),
            ],
        ),
        (
            "spring",
            "oscillators",
            [
                (None, None),
                ("mass_g", 3000),
                ("stiffness_n_per_m", 7),
                ("displacement_mm", 150),
                ("velocity_mm_per_s", 10),
                ("duration_s", 16),
                ("steps_per_s", 128),
            ],
        ),
    ]:
        base = json.loads((EX / (name + ".json")).read_bytes())
        source = json.loads((UP / "data/graphs" / (graph + ".json")).read_bytes())
        expected_inputs = [
            n["id"]
            for n in source["nodes"]
            if n["context"] == base["context"]
            and n.get("quantity", {}).get("role") == "input"
        ]
        assert set(base["inputs"]) == {f for f, v in changes if f}
        for field, value in changes:
            request = deepcopy(base)
            if field:
                request["inputs"][field]["value"] = value
            ledger = bind(graph, request)
            assert (
                ledger["request"] == request
                and ledger["declared_input_quantities"] == expected_inputs
            )
            actual = test(name, ledger)
            key = field or "baseline"
            supplied = {k: x["value"] for k, x in request["inputs"].items()}
            if field is None:
                ledgers[name] = ledger
                reference = actual
            else:
                assert (
                    sum(actual["ports"][k] != v for k, v in reference["ports"].items())
                    == 1
                )
                assert {k: v for k, v in actual.items() if k != "ports"} != {
                    k: v for k, v in reference.items() if k != "ports"
                }
            report = dict(model=name, changed=key, actual=actual)
            if name == "diffusion":
                assert ledger["unlinked_ports"] == ["rms_m"]
                length = D(supplied["rms_nm"]) * D("1e-9")
                coefficient = D(supplied["diffusivity_um2_per_s"]) * D("1e-12")
                assert actual["ports"] == dict(
                    rms_m=float(length), d_m2_s=float(coefficient)
                )
                target = length**2 / (2 * coefficient)
                err = abs(D.from_float(actual["seconds"]) - target)
                if field is None:
                    assert err <= D("1e-14")
                else:
                    assert err <= abs(target) * D("5e-15")
                report.update(exact_s=str(target), absolute_error_s=float(err))
            else:
                assert ledger["unlinked_ports"] == [
                    "velocity_mm_per_s",
                    "duration_s",
                    "steps_per_s",
                ]
                assert actual["ports"] == supplied
                model = json.loads(
                    (ROOT / "knowledge/models/mechanics/displaced.json").read_bytes()
                )
                if field is None:
                    assert model["parameters"] == supplied
                model["parameters"] = supplied
                scratch.write_bytes(encode(model))
                trace = json.loads(invoke("family", family, "run", scratch))["result"]
                end = trace["samples"][-1]
                for k, v in end.items():
                    assert actual[k] == v, (k, actual[k], v)
                assert actual["step"] + 1 == len(trace["samples"])
                report["endpoint_fields_checked"] = sorted(end)
            comparisons.append(report)
    for s in ["-1e-500", "1e-500", "-1", "1e-320", "nan", "inf", "1e500"]:
        invoke("probe out of domain", probe, "diffusion", s, "1e-9", ok=False)
    assert {p.name for p in work.iterdir()} == {
        "diffusion.packet",
        "diffusion.roundtrip",
        "oscillators.packet",
        "oscillators.roundtrip",
        "request.json",
    }
    return dict(
        binary_sha256={p.name: checksum(p.read_bytes()) for p in (probe, family)},
        records=records,
        consequence=consequence,
        premise_controls=decisions,
        ledgers=ledgers,
        comparisons=comparisons,
        calls=calls,
    )


if __name__ == "__main__":
    if len(sys.argv) != 3 or not __debug__:
        raise SystemExit(
            "use Python without -O and supply the graph probe and family runner"
        )
    with tempfile.TemporaryDirectory() as work:
        print(
            json.dumps(
                main(
                    Path(sys.argv[1]).resolve(strict=True),
                    Path(sys.argv[2]).resolve(strict=True),
                    Path(work),
                ),
                indent=2,
            )
        )
