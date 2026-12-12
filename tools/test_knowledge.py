from copy import deepcopy
from pathlib import Path
import unittest
from unittest.mock import patch

from graph_plan import load_json

try:
    from check_knowledge import bind, check, structural, validate_batch
except ModuleNotFoundError as e:
    if e.name != "jsonschema":
        raise
    check = None


CASES = Path(__file__).resolve().parents[1] / "tests/knowledge"


@unittest.skipIf(check is None, "knowledge intake requires jsonschema")
class KnowledgeTests(unittest.TestCase):
    def setUp(self):
        self.records = [load_json(CASES / name) for name in ("exchange.json", "thermal.json")]

    def test_batch_and_boundaries(self):
        self.assertEqual(len(validate_batch(self.records)), 2)
        for record, initial in zip(self.records, (1, 20)):
            for t in (0, 5, 30):
                self.assertEqual(bind(record, t), (initial, 0, .15, .05, t))
            for bad in (-1, 31, .5, False):
                with self.assertRaisesRegex(ValueError, "index"):
                    bind(record, bad)
        with self.assertRaisesRegex(ValueError, "duplicate knowledge"):
            validate_batch(self.records + self.records)

    def test_fixed_negative_cases(self):
        for record in self.records:
            for case in load_json(CASES / "invalid.json"):
                candidate = deepcopy(record)
                parent = candidate
                for field in case["field"][:-1]:
                    parent = parent[field]
                parent[case["field"][-1]] = case["value"]
                with self.subTest(field=case["field"]), self.assertRaisesRegex(ValueError, case["error"]):
                    check(candidate)

    def test_every_argument_is_required(self):
        for record in self.records:
            for index in range(5):
                candidate = deepcopy(record)
                del candidate["inputs"][index]
                with self.assertRaisesRegex(ValueError, "input signature"):
                    check(candidate)

    def test_unavailable_values_are_not_numbers(self):
        for kind in ["unknown", "absent", "contradictory", "inapplicable"]:
            candidate = deepcopy(self.records[0])
            port = candidate["inputs"][1]  # The legitimate zero in stock B.
            port["information"] = kind
            del port["binding"]
            structural(candidate)
            with self.assertRaisesRegex(ValueError, "input signature"):
                check(candidate)
            port["binding"] = "0"
            with self.assertRaisesRegex(ValueError, "schema"):
                check(candidate)

    def test_newline_is_not_an_identity_suffix(self):
        for key in ("id", "version"):
            record = deepcopy(self.records[0])
            record[key] += "\n"
            with self.assertRaisesRegex(ValueError, "schema"):
                structural(record)

    def test_invalidate_on_drift(self):
        with patch("check_knowledge.file_digest", return_value="0" * 64):
            with self.assertRaisesRegex(ValueError, "pinned file"):
                check(self.records[0])
        for record in self.records:
            for field in ("dependencies", "supersedes"):
                ref = {"id": record["id"], "version": record["version"]}
                candidate = dict(record, **{field: [ref] if field == "dependencies" else ref})
                with self.assertRaisesRegex(ValueError, "supersession"):
                    check(candidate)
