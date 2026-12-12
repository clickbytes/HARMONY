"""Offline consistency of the initial inventory. No imported commands are run."""
import hashlib
from pathlib import Path
import unittest

from graph_plan import load_json, validate_graph

ROOT = Path(__file__).resolve().parents[1]


class InventoryTests(unittest.TestCase):
    def setUp(self):
        self.lock = load_json(ROOT / "registry/sources.lock.json")
        self.caps = load_json(ROOT / "registry/capabilities.json")

    def test_snapshot_coverage(self):
        self.assertEqual(self.caps["source_inventory"], "registry/sources.lock.json")
        self.assertCountEqual(
            [x["path"] for x in self.lock["local"]["artifacts"]],
            ["docs/spec/exchange.json", "docs/spec/thermal.json", "docs/PROJECTS.md",
             "src/exchange.rs", "src/scenario.rs", "docs/MODEL.md", "tools/check_exchange.py",
             "docs/spec/scenario-v1.schema.json", "docs/spec/run-v1.schema.json",
             "docs/spec/status-v1.schema.json", "Cargo.lock"])
        self.assertCountEqual([(x["kind"], x["task"]) for x in self.caps["gaps"]],
                              [("missing_input", "G01.04"), ("missing_interface", "G02.01"),
                               ("missing_evidence", "G13.02")])
        self.assertEqual({x["id"]: x["status"] for x in self.caps["entries"]
                          if x["source"] == "HARMONY"},
                         {"closed_pair": "numerically_checked", "external_replay": "candidate",
                          "synthetic_scenarios": "engineering_checked",
                          "thermal_mapping": "reference_only"})
        references = (ROOT / "REFERENCES.md").read_text(encoding="utf-8")
        names = ["SEED-G", "MATTER", "FRACTALS", "PRISM", "origins-of-organization", "AMPERES"]
        self.assertCountEqual([x["id"] for x in self.lock["candidates"]], names)
        self.assertCountEqual([x["source"] for x in self.caps["entries"]
                               if x["source"] != "HARMONY"], names)
        for x in self.lock["candidates"]:
            self.assertIn(f"https://github.com/{x['repository']}/blob/{x['revision']}/",
                          references)
            self.assertEqual(x["reading"], "source_inspected" if x["path"].endswith(".py")
                             else "document_inspected")

    def test_local_snapshot(self):
        local = self.lock["local"]
        self.assertRegex(local["base_revision"], r"^[a-f0-9]{40}$")
        names = set()
        for artifact in local["artifacts"]:
            path = artifact["path"]
            self.assertNotIn(path, names)
            names.add(path)
            resolved = (ROOT / path).resolve()
            self.assertTrue(resolved.is_relative_to(ROOT))
            data = resolved.read_bytes().replace(b"\r\n", b"\n")
            self.assertEqual(hashlib.sha256(data).hexdigest(),
                             artifact["sha256_lf"], f"review snapshot drift: {path}")

    def test_no_promoted_external_capability(self):
        sources = {self.lock["local"]["id"]: self.lock["local"]}
        for item in self.lock["candidates"]:
            self.assertNotIn(item["id"], sources)
            self.assertNotEqual(item["id"].casefold(), "gerg")
            self.assertEqual(item["repository"], "clickbytes/" + item["id"])
            self.assertEqual(item["visibility"], "public")
            self.assertEqual(item["execution"], "not_run")
            self.assertIsNone(item["measured_cost"])
            for field in ("revision", "blob", "native_rules_blob"):
                self.assertRegex(item[field], r"^[a-f0-9]{40}$")
            license_record = item["license_probe"]
            if license_record["result"] == "unknown":
                self.assertEqual(license_record["http_status"], 404)
            else:
                self.assertRegex(license_record["blob"], r"^[a-f0-9]{40}$")
            sources[item["id"]] = item

        self.assertEqual(self.caps["command_policy"], "documentation_only")
        ids = set()
        for entry in self.caps["entries"]:
            self.assertNotIn(entry["id"], ids)
            ids.add(entry["id"])
            self.assertIn(entry["source"], sources)
            self.assertTrue(entry["limit"])
            if entry["source"] == "HARMONY":
                path = (ROOT / entry["evidence"]).resolve()
                self.assertTrue(path.is_relative_to(ROOT) and path.is_file())
            else:
                self.assertEqual(entry["status"], "candidate")
                self.assertEqual(entry["evidence"], sources[entry["source"]]["path"])
        self.assertTrue({"closed_pair", "thermal_mapping", "synthetic_scenarios",
                         "external_replay"} <= ids)

    def test_typed_gaps_link_to_tasks(self):
        tasks, _ = validate_graph(load_json(ROOT / "research/graph-plan.json"))
        for gap in self.caps["gaps"]:
            self.assertIn(gap["task"], tasks)
            self.assertIn(gap["kind"], {"missing_interface","missing_input","missing_evidence"})
            self.assertTrue(gap["disposition"])
