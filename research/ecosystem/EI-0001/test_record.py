"""Check the first replay record and candidate. Read only paths known to this test."""
import json
from pathlib import Path
import unittest

from jsonschema import Draft202012Validator

from audit import EXAMPLE, ROOT, digest

HERE = Path(__file__).resolve().parent
LAB = "research/ecosystem/EI-0001/"
LIB = "knowledge/scale/reduction-pair/"
EV = "research/evidence/G04.04/"
DOC = "docs/spec/feedback/"


def data(path):
    return json.loads((ROOT/path).read_bytes())


def pin(path):
    return digest((ROOT/path).read_bytes().replace(b"\r\n", b"\n"))


class RecordTests(unittest.TestCase):
    def setUp(self):
        index = data("research/replay-index.json")
        self.assertEqual(index["format"], "harmony.replay-index/1")
        self.record, = [e for e in index["entries"] if (e["id"], e["version"]) ==
                        ("research:HARMONY/EI-0001", 1)]
        self.audit = data(EV+"audit.json")

    def test_hashes(self):
        files = ["docs/GAP_EXAMPLE.md", DOC+"gap-0001.json", DOC+"gap-v1.schema.json",
                 DOC+"capabilities.json", "registry/capabilities.json", "registry/sources.lock.json",
                 "src/exchange.rs", "crates/harmony-research/src/tutorial.rs", "tools/packet.py",
                 "schemas/knowledge/artifact-v1.schema.json", LAB+"protocol.md", LAB+"routing.json",
                 LAB+"audit.py", LIB+"interval.json", LIB+"src/lib.rs", LIB+"src/main.rs",
                 LIB+"Cargo.toml", LIB+"Cargo.lock"]
        self.assertEqual(self.record["inputs_sha256_lf"], {p: pin(p) for p in files})
        self.assertEqual(self.record["output_sha256_lf"],
                         {p: pin(p) for p in (EV+"audit.json", EV+"split.html")})

    def test_candidate(self):
        obj = data(LIB+"interval.json")
        Draft202012Validator(data("schemas/knowledge/artifact-v1.schema.json")).validate(obj)
        for key in ("id", "version", "status"):
            self.assertEqual(obj[key], self.record["artifact"][key])
        self.assertEqual(obj["inputs"][-1], dict(id="slow_initial_a", unit="mol", information="unknown"))
        self.assertEqual(obj["context"]["scenario"], "EI-0001/I")
        self.assertEqual(obj["kind"], "closure")
        for item in [*obj["source_refs"], obj["implementation"]]:
            self.assertEqual(item["sha256_lf"], self.record["inputs_sha256_lf"][item["path"]])
        self.assertEqual(obj["error"], dict(metric="absolute_per_stock", max="3e-15", unit="mol"))

    def test_disposition(self):
        self.assertEqual(self.record["source"], dict(id=EXAMPLE, status="triaged",
                         revision="tutorial-1", live=False))
        self.assertIs(self.record["original_supported"], False)
        self.assertIs(self.record["original_replayed"], True)
        self.assertIs(self.audit["original_and_final_equal"], True)
        self.assertIsNone(self.record["external_response"])
        p, i, m, control = self.record["studies"]
        self.assertEqual([x["outcome"] for x in (p, i, m, control)],
                         ["excluded", "enclosed", "conditional", "within_limit"])
        output = self.audit["pooled"]["unequal"]
        self.assertEqual(p["minimax_fmol"], output["minimax_error_fmol"])
        self.assertEqual(i["interval_fmol"], output["remaining_a_fmol"])
        self.assertEqual(m["last_supported_radius_ppm"]+1, self.audit["sweep"]["within"])
        self.assertEqual(m["first_excluded_radius_ppm"], self.audit["sweep"]["within"])
        self.assertIs(m["reading_observed"], False)
        for case in (p, m, control):
            self.assertEqual(case["limit_mol"], "0.01")

    def test_local_routes(self):
        routes = data(LAB+"routing.json")
        self.assertEqual(routes["source_revision"], self.record["baseline"])
        self.assertEqual(routes["protocol_sha256_lf"], pin(LAB+"protocol.md"))
        self.assertEqual(routes["disclosure"], "local_only")
        self.assertEqual(routes["authorized_upstream_paths"], [])
        self.assertIs(routes["transmitted"], False)
        self.assertIsNone(routes["partner_response"])
        inventory = data("registry/capabilities.json")["entries"]
        candidates = {(x["source"], x["id"]) for x in inventory if x["status"] == "candidate"}
        targets = [(x["suggested_owner"], x["capability"]) for x in routes["local_questions"]]
        self.assertEqual(targets, [("FRACTALS", "scale_loss"), ("PRISM", "identifiability")])
        self.assertTrue(set(targets) <= candidates)
        self.assertTrue(all((x["source"], x["capability"]) in candidates
                            for x in routes["context_advisers"]))


if __name__ == "__main__":
    unittest.main()
