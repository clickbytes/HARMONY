"""Guards for the proposed DAG and the first technical routing review."""

import copy
import json
import unittest

import engine_plan as plan
import handoff_trial as trial
from graph_plan import load_json, validate_graph


class EngineProjection(unittest.TestCase):
    def setUp(self):
        self.base = load_json(plan.BASE)
        self.delta = load_json(plan.DELTA)

    def test_graph_is_additive(self):
        merged = plan.combine(self.base, self.delta)
        tasks, _ = validate_graph(merged)
        self.assertEqual(len(tasks), 92)
        self.assertEqual(sum(len(t["depends_on"]) for t in tasks.values()), 187)
        self.assertEqual(merged["tasks"][:84], self.base["tasks"])
        for task in merged["tasks"][84:]:
            self.assertEqual((task["status"], task["owner"], task["scope"]),
                             ("planned", "HARMONY", "extension"))
            self.assertFalse(task["external_authorization_required"])

    def test_one_bounded_proposal_without_write_rights(self):
        result = plan.view()
        self.assertEqual(result["prerequisites_accepted"], ["G15.01"])
        first = plan.view("G15.01")
        for view, cap in ((result, 512), (first, 2048)):
            self.assertTrue(view["proposal_only"])
            self.assertIs(view["permission_granted"], False)
            self.assertLessEqual(len(json.dumps(view, separators=(",", ":")).encode()) + 1, cap)
        self.assertEqual(first["missing_acceptance"], [])
        self.assertEqual(set(first["inputs"]), set(first["input_sha256_lf"]))
        self.assertIn("G15.02", plan.view("G15.06")["missing_acceptance"])
        with self.assertRaises(ValueError):
            plan.view("G13.01")

    def test_reject_graph_drift_and_scope_overrides(self):
        for change in ({"id": "G15.02"}, {"id": "G01.03"}, {"depends_on": ["G15.08"]},
                       {"depends_on": ["G99.01"]}, {"depends_on": []}, {"owner": "GERG"},
                       {"inputs": ["../secret"]}, {"outputs": ["related/source/"]},
                       {"inputs": ["missing-input.md"]}, {"acceptance": ""}):
            delta = copy.deepcopy(self.delta)
            delta["tasks"][0].update(change)
            with self.subTest(change=change), self.assertRaises(ValueError):
                plan.combine(self.base, delta)
        self.delta["base_sha256_lf"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "stale"):
            plan.combine(self.base, self.delta)


class HandoffTrial(unittest.TestCase):
    def setUp(self):
        self.data = load_json(trial.TRIAL)

    def test_exact_paired_inputs(self):
        rows = self.data["rows"]
        records, table = [json.loads(trial.prompt(self.data, label).split("\n", 1)[1])
                          for label in trial.LAYOUTS]
        self.assertEqual(table[1:], rows)
        self.assertEqual(records, [dict(zip(table[0], row, strict=True)) for row in rows])
        for a, b in self.data["pairs"]:
            self.assertLessEqual(sum(x != y for x, y in zip(rows[a], rows[b])), 1)

    def test_both_first_replies(self):
        result = trial.replay()
        self.assertIsNone(result["client_usage"])
        for layout in trial.LAYOUTS:
            arm = result[layout]
            self.assertTrue(arm["schema"])
            self.assertEqual((arm["correct"], arm["pairs"], arm["false_review"]), (16, 11, 0))
        self.assertEqual(result["reduction_percent"], {"o200k_base": 26.59, "cl100k_base": 26.94})

    def test_bad_reply_never_earns_partial_credit_for_invalid_shape(self):
        for reply in ("[]", "not JSON", '["REVIEW"]', '{"approved":true}'):
            result = trial.score(self.data, reply)
            self.assertFalse(result["schema"])
            self.assertEqual(result["correct"], 0)
        changed = list(self.data["expected"])
        changed[2] = "REVIEW"
        result = trial.score(self.data, json.dumps(changed))
        self.assertEqual((result["correct"], result["false_review"]), (15, 1))
        self.assertLess(result["pairs"], 11)
