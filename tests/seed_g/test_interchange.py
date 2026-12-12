"""Independent, synthetic controls over the pinned schema and examples."""

from copy import deepcopy
from itertools import product
import json
from pathlib import Path
import tempfile
import unittest

from jsonschema import Draft202012Validator

from adapters.seed_g import bind, derive, export_graph, import_graph, read, serialize
from adapters.seed_g.upstream.src.seed_g import graph as native

APP = Path(__file__).resolve().parents[2] / "adapters/seed_g"
NATIVE = APP / "upstream"
SCHEMA = json.loads((NATIVE / "schemas/graph.schema.json").read_bytes())
VALIDATOR = Draft202012Validator(SCHEMA)


def example(name):
    return read(APP / "examples" / (name + ".json"))


def graph(name):
    return native.load_json(NATIVE / "data/graphs" / (name + ".json"))


class Interchange(unittest.TestCase):
    def setUp(self):
        self.raw = graph("diffusion")
        self.packet = import_graph(self.raw)
        self.question = example("derive")
        self.spring = import_graph(graph("oscillators"))

    def check_roundtrip(self, doc):
        packet = import_graph(doc)
        result = export_graph(json.loads(serialize(packet)))
        self.assertEqual(result, doc)
        self.assertEqual(native.validate(result), [])
        VALIDATOR.validate(result)
        self.assertEqual(packet["loss_report"]["discarded_fields"], [])
        return packet

    def test_pins(self):
        Draft202012Validator.check_schema(SCHEMA)
        for name in ("diffusion", "oscillators"):
            doc = graph(name)
            packet = self.check_roundtrip(doc)
            self.assertEqual(
                packet["matched_revision"], "c0584e7f0e127f667127c2bdbb1712d8582d86e6"
            )
            for before, after in zip(
                doc["relations"], packet["relations"], strict=True
            ):
                self.assertEqual(
                    after["require_all"],
                    {"inputs": before["inputs"], "conditions": before["conditions"]},
                )
                self.assertEqual(after["declared_check"], before["verification"])
                self.assertEqual(after["conclusions"], before["outputs"])
            packet["references"][0]["uri"] = "other"
            self.assertNotEqual(doc["sources"][0]["uri"], "other")

    def test_every_premise_subset(self):
        accepted = []
        for mask in product((False, True), repeat=5):
            facts = [
                k
                for k, selected in zip(self.question["given"], mask, strict=True)
                if selected
            ]
            q = self.question | dict(given=facts)
            if all(mask):
                accepted.append(derive(self.packet, q))
                self.assertEqual(accepted[-1]["outputs"], ["law.diffusion"])
                self.assertEqual(
                    derive(self.packet, q | dict(given=facts[::-1])), accepted[-1]
                )
            else:
                with self.assertRaises(ValueError):
                    derive(self.packet, q)
        self.assertEqual(len(accepted), 1)

    def test_incomplete_or_wrong_premises(self):
        known = self.question["given"]
        for patch in [
            dict(given=known + ["law.fick"]),
            dict(given=known + ["law.diffusion"]),
            dict(context="context.mechanics"),
            dict(graph="fixture.oscillators"),
            dict(relation="relation.balance_inputs"),
            dict(relation="missing"),
            dict(command="run"),
        ]:
            with self.assertRaises(ValueError):
                derive(self.packet, self.question | patch)

    def test_one_missing_condition_can_still_be_structurally_valid(self):
        for key in ["inputs", "conditions"]:
            for drop in range(len(self.raw["relations"][-1][key])):
                doc = deepcopy(self.raw)
                missing = doc["relations"][-1][key].pop(drop)
                packet = self.check_roundtrip(doc)
                weaker = [k for k in self.question["given"] if k != missing]
                self.assertEqual(packet["matched_revision"], "unreviewed")
                with self.assertRaisesRegex(ValueError, "unreviewed"):
                    derive(packet, self.question | dict(given=weaker))
                with self.assertRaises(ValueError):
                    bind(packet, example("diffusion"))

    def test_all_structural_roles_remain_inert(self):
        doc = deepcopy(self.raw)
        doc["purpose"] = "negative_control"
        observation = deepcopy(doc["nodes"][3])
        observation.update(
            kind="observation",
            id="observation.synthetic",
            expression="untrusted()",
            label="Synthetic placeholder",
            meaning="No measured value",
        )
        doc["nodes"].append(observation)
        for i, role in enumerate(["derived", "observable", "unit_convention"]):
            node = deepcopy(doc["nodes"][0])
            node.update(id=f"quantity.control{i}")
            node["quantity"]["role"] = role
            doc["nodes"].append(node)
        for kind in [
            "equivalence",
            "approximation",
            "limit",
            "analogy",
            "coupling",
            "correlation",
            "hypothesis",
        ]:
            r = deepcopy(doc["relations"][-1])
            r.update(
                kind=kind,
                id="relation." + kind,
                statement="Structural negative control",
                verification=dict(
                    status="unverified", method="Synthetic example", evidence=[]
                ),
            )
            if kind in ["approximation", "limit"]:
                r.update(validity="Synthetic placeholder")
            if kind in ["equivalence", "analogy"]:
                r.update(
                    mapping=[
                        {
                            "from": "law.continuity",
                            "to": "law.diffusion",
                            "rule": "Test only",
                        }
                    ]
                )
            if kind == "correlation":
                r.update(data_basis="Synthetic test distribution")
            doc["relations"].append(r)
        packet = self.check_roundtrip(doc)
        self.assertEqual(len({n["category"] for n in packet["entities"]}), 4)
        self.assertEqual(len({r["relationship"] for r in packet["relations"]}), 9)
        self.assertEqual(
            len(
                {
                    n["role_and_unit"]["role"]
                    for n in packet["entities"]
                    if "role_and_unit" in n
                }
            ),
            5,
        )
        for r in doc["relations"]:
            with self.assertRaises(ValueError):
                derive(
                    packet,
                    self.question
                    | dict(relation=r["id"], given=r["inputs"] + r["conditions"]),
                )

    def test_context_mapping_cannot_supply_a_derivation(self):
        relation = self.spring["relations"][-1]
        self.assertEqual(relation["relationship"], "structural_correspondence")
        self.assertEqual(len(relation["correspondences"]), 3)
        self.assertIn("1/C_cap", relation["correspondences"][-1]["rule"])
        q = self.question | dict(
            graph="fixture.oscillators",
            context="context.correspondence",
            relation=relation["id"],
            given=["law.mechanical", "condition.ideal_spring", "condition.ideal_lc"],
        )
        with self.assertRaisesRegex(ValueError, "not a derivation"):
            derive(self.spring, q)
        doc = graph("oscillators")
        doc["relations"][-1]["kind"] = "derivation"
        forged = self.check_roundtrip(doc)
        with self.assertRaisesRegex(ValueError, "incompatible context"):
            derive(forged, q)
        for ctx in ["context.electrical", "context.correspondence"]:
            with self.assertRaises(ValueError):
                bind(self.spring, example("spring") | dict(context=ctx))

    def test_coupling_cycles_do_not_prove_a_result(self):
        for kind in ["coupling", "derivation"]:
            doc = deepcopy(self.raw)
            doc["relations"].append(
                doc["relations"][-1]
                | dict(
                    id="relation.back",
                    kind=kind,
                    inputs=["law.diffusion"],
                    outputs=["law.fick"],
                )
            )
            packet = self.check_roundtrip(doc)
            with self.assertRaises(ValueError):
                derive(packet, self.question)

    def test_wrong_input_dimension_or_context_content(self):
        for key in ["unit", "role", "description", "expression", "status"]:
            doc = deepcopy(self.raw)
            if key == "unit":
                doc["nodes"][2]["quantity"]["unit"] = "m s^-1"
            elif key == "role":
                doc["nodes"][2]["quantity"]["role"] = "derived"
            elif key == "description":
                doc["contexts"][0]["description"] = "Driven diffusion"
            elif key == "expression":
                doc["nodes"][-1]["expression"] = "exec('forbidden')"
            else:
                doc["relations"][-1]["verification"]["status"] = "empirical"
            packet = self.check_roundtrip(doc)
            with self.assertRaises(ValueError):
                bind(packet, example("diffusion"))
            with self.assertRaises(ValueError):
                derive(packet, self.question)

    def test_strict_graph_validation(self):
        for mutate in [
            lambda d: d["nodes"][1].update(id="law.fick"),
            lambda d: d["contexts"][0].update(id="context.diffusion\n"),
            lambda d: d.update(id="fixture.diffusion\n"),
            lambda d: d["nodes"][0].update(context="missing"),
            lambda d: d["relations"][0]["provenance"][0].update(source="missing"),
            lambda d: d["relations"][-1].update(inputs=["law.absent"]),
            lambda d: d["relations"][-1].update(conditions=["law.fick"]),
            lambda d: d["relations"][-1].update(conditions=[]),
            lambda d: d["relations"][-1]["verification"].update(evidence=[]),
            lambda d: d["relations"][-1].update(inputs=["law.diffusion"]),
            lambda d: d["nodes"][3].update(quantity={"role": "input", "unit": "N"}),
            lambda d: d.update(title="  "),
            lambda d: d.update(unknown="field"),
        ]:
            doc = deepcopy(self.raw)
            mutate(doc)
            with self.assertRaises(ValueError):
                import_graph(doc)

    def test_tampered_packet(self):
        for mutate in [
            lambda p: p.update(format="old"),
            lambda p: p.update(canonical_sha256="0" * 64),
            lambda p: p.update(matched_revision="fake"),
            lambda p: p["relations"][-1]["require_all"]["inputs"].pop(),
            lambda p: p["entities"][0].update(category="untyped"),
            lambda p: p["loss_report"].update(discarded_fields=["unit"]),
            lambda p: p.update(executable="true"),
            lambda p: p["physical_contexts"].clear(),
            lambda p: p["entities"].reverse(),
        ]:
            packet = deepcopy(self.packet)
            mutate(packet)
            with self.assertRaises(ValueError):
                export_graph(packet)
            with self.assertRaises(ValueError):
                bind(packet, example("diffusion"))

    def test_binding_inputs_are_all_explicit(self):
        for name, packet in [("diffusion", self.packet), ("spring", self.spring)]:
            req = example(name)
            for k in list(req):
                bad = deepcopy(req)
                del bad[k]
                with self.assertRaises(ValueError):
                    bind(packet, bad)
            for k in ["assumptions", "given"]:
                for missing in req[k]:
                    bad = deepcopy(req)
                    bad[k].remove(missing)
                    with self.assertRaises(ValueError):
                        bind(packet, bad)
                with self.assertRaises(ValueError):
                    bind(packet, req | {k: req[k] + req[k]})
            for k in req["inputs"]:
                bad = deepcopy(req)
                del bad["inputs"][k]
                with self.assertRaises(ValueError):
                    bind(packet, bad)
                for patch in [
                    dict(unit="wrong"),
                    dict(value="0"),
                    dict(value=False),
                    dict(value=10**14),
                    dict(extra="input"),
                ]:
                    bad = deepcopy(req)
                    bad["inputs"][k].update(patch)
                    with self.assertRaises(ValueError):
                        bind(packet, bad)
            with self.assertRaises(ValueError):
                bind(packet, req | dict(provenance="measured"))
            with self.assertRaises(ValueError):
                bind(packet, req | dict(inputs=req["inputs"] | dict(extra=1)))

    def test_binding_detaches_the_original_request(self):
        question = example("diffusion")
        snapshot = bind(self.packet, question)
        question["inputs"]["rms_nm"]["value"] = 4000
        self.assertEqual(snapshot["request"]["inputs"]["rms_nm"]["value"], 2000)
        self.assertEqual(float(snapshot["actual_ports"][0]["argument"]), 2e-6)

    def test_identifier_cap_before_native_diagnostics(self):
        item = deepcopy(self.raw)
        item["relations"][0]["id"] = "a" * 257
        with self.assertRaisesRegex(ValueError, "identifier limit"):
            import_graph(item)
        item["relations"][0]["id"] = "a" * 256
        self.check_roundtrip(item)

    def test_input_limits(self):
        with tempfile.TemporaryDirectory() as work:
            f = Path(work) / "invalid.json"
            for raw in [
                b"{}",
                b'{"x":1,"x":2}',
                b'{"x":{"a":1,"a":2}}',
                b'"\\ud800"',
                b"NaN",
                b"1e500",
                b"1e-500",
                b"\xff",
                b"[" * 10000 + b"]" * 10000,
                b" " * 524289,
                b"[" * 25 + b"0" + b"]" * 25,
            ]:
                f.write_bytes(raw)
                with self.assertRaises(ValueError):
                    import_graph(read(f))
