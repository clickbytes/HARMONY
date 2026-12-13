"""Replay checks for the first four records and refusals for future submissions."""

from copy import deepcopy
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import handoff_trial as routing
import mcl_evidence as registry
import mcl_pilot as pilot
from graph_plan import load_json


class Evidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = registry.read_register()

    def test_local_handoff_bytes(self):
        for arm in self.rows["MCL-0001"]["arms"]:
            sizes = [sum(len(s.encode()) for s in pilot.messages(pilot.fixture(case), arm["layout"]).values())
                     for case in pilot.CASES]
            self.assertEqual(len(sizes), arm["completed"])
            self.assertEqual(sum(sizes), arm["metrics"]["input_bytes"])
            self.assertIsNone(arm["correct"])

    @unittest.skipUnless((registry.ROOT / "related" / pilot.PROJECT / ".git").exists(),
                         "H7 requires optional MCL checkout")
    def test_archive_with_verified_source(self):
        result = pilot.replay_archive()
        self.assertEqual(result["archived_answers"], 20)
        arms = self.rows["MCL-0002"]["arms"]
        for arm in arms:
            key = "dialect" if arm["layout"] == "labels" else arm["layout"]
            self.assertEqual(result["tokens_per_arm"][key], arm["client"])
            self.assertEqual(arm["correct"], result["cases"] * 3)
        self.assertEqual(sum(a["calls"] for a in arms) - result["cases"], 20)

    def test_first_answers_and_counterexample(self):
        study = self.rows["MCL-0003"]
        result = routing.replay()
        log = load_json(routing.ANSWERS)
        self.assertEqual(study["model"], log["model"])
        for arm, call in zip(study["arms"], log["attempts"], strict=True):
            self.assertEqual(arm["layout"], call["layout"])
            self.assertEqual(arm["assigned"], result["assigned_per_arm"])
            for field in ("correct", "false_review"):
                self.assertEqual(arm[field], result[arm["layout"]][field])
            for encoding, counts in call["tokens"].items():
                name = encoding.split("_")[0]
                self.assertEqual([arm["metrics"][name + "_" + suffix]
                                  for suffix in ("input", "output")], counts)
            self.assertIsNone(arm["client"])
        single = self.rows["MCL-0004"]
        self.assertEqual(single["kind"], "analysis")
        self.assertEqual([a["metrics"]["o200k_input"] for a in single["arms"]], [131, 132])
        self.assertEqual([a["metrics"]["cl100k_input"] for a in single["arms"]], [131, 131])

    def test_failure_is_recordable_and_missing_differs_from_zero(self):
        row = deepcopy(self.rows["MCL-0003"])
        row["arms"] = [dict(row["arms"][0], completed=0, correct=0, false_review=None,
                            calls=2, retries=1, metrics={}, client=None)]
        row["limit"] = "No replies returned before timeout."
        row["finding"] = "Inconclusive."
        registry.validate(row, row["id"], set(), registry.ROOT)
        for changes in ({"correct": 1}, {"completed": 17}, {"calls": False}, {"retries": 3},
                        {"metrics": {"raw_prompt": 1}}, {"retries": -1},
                        {"client": {"input": 1, "cached_input": 2, "output": 0}}):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                registry.validate_arm(dict(row["arms"][0], **changes))

    def test_bad_evidence_and_corrections(self):
        study = self.rows["MCL-0003"]
        for change in ({"id": "MCL-0001"}, {"supersedes": "MCL-9999"}, {"evidence": {}},
                       {"evidence": {"research/../secret": "0"*64}}, {"question": ""},
                       {"evidence": {"research/coordination/trial.json": "0"*64}},
                       {"arms": study["arms"] * 2}, {"raw_log": "not permitted"}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                registry.validate(dict(study, **change), "MCL-0003", set(), registry.ROOT)
        correction = dict(study, id="MCL-0005", supersedes="MCL-0003")
        registry.validate(correction, "MCL-0005", self.rows.keys(), registry.ROOT)

    def test_prior_mcl_report_cannot_be_edited_or_deleted(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            report = root / registry.REPORTS / "old.md"
            report.parent.mkdir(parents=True)
            name = b"research/iterations/old.md\0"
            original = "MCL evidence — MCL-0003\n".encode()
            for replacement in (None, "Changed", "MCL evidence — none — No trial"):
                if replacement is not None:
                    report.write_text(replacement, encoding="utf-8")
                with self.subTest(replacement=replacement), \
                        patch.object(registry, "git", side_effect=[name, name, original]), \
                        self.assertRaisesRegex(ValueError, "historical MCL report"):
                    registry.compare_base(root, "1" * 40, {})

    def test_new_reports_and_append_only_register(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            report = root / registry.REPORTS / "new.md"
            report.parent.mkdir(parents=True)
            base = "1" * 40
            records = {"MCL-0001": {}, "MCL-0002": {}}
            old = b"research/mcl/MCL-0001.json\0"
            for value, error in (("", "one MCL"), ("MCL evidence — MCL-9999", "unknown"),
                                 ("MCL evidence — none — ", "reason"), ("MCL evidence — MCL-0001", "missing")):
                report.write_text(value, encoding="utf-8")
                with patch.object(registry, "git", side_effect=[old, b""]), self.assertRaisesRegex(ValueError, error):
                    registry.compare_base(root, base, records)
            report.write_text("MCL evidence — MCL-0002", encoding="utf-8")
            with patch.object(registry, "git", side_effect=[old, b"research/mcl/MCL-0002.json\0"]):
                registry.compare_base(root, base, records)
            with patch.object(registry, "git", side_effect=[old, old]), self.assertRaisesRegex(ValueError, "historical"):
                registry.compare_base(root, base, records)
            self.assertEqual(registry.report_links("MCL evidence — none — CLI only", set()), set())
