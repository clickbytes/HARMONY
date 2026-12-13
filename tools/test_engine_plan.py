"""Guards for the proposed DAG and the first technical routing review."""

import copy
import json
import os
import subprocess
import sys
import unittest
from unittest.mock import patch

import engine_plan as plan
import handoff_trial as trial
import preflight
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

    def test_adopted_tasks_without_write_rights(self):
        result = plan.view()
        self.assertEqual(list(result["adopted"]), ["G15.01", "G15.02", "G15.03", "G15.05", "G15.04", "G15.06", "G15.07"])
        self.assertEqual(result["proposed"], 8 - len(plan.OUTPUTS))
        first = plan.view("G15.01")
        second = plan.view("G15.02")
        self.assertFalse(first["proposal_only"])
        self.assertFalse(second["proposal_only"])
        self.assertFalse(plan.view("G15.03")["proposal_only"])
        self.assertEqual(first["recorded_state"], result["adopted"]["G15.01"])
        self.assertFalse(plan.view("G15.06")["proposal_only"])
        self.assertEqual(result["prerequisites_accepted"],
                         ["G15.08"] if result["adopted"]["G15.07"] == "accepted" else [])
        for view, cap in ((result, 512), (first, 2048), (second, 2048)):
            self.assertIs(view["permission_granted"], False)
            self.assertLessEqual(len(json.dumps(view, separators=(",", ":")).encode()) + 1, cap)
        self.assertEqual(first["missing_acceptance"], [])
        self.assertEqual(set(first["inputs"]), set(first["input_sha256_lf"]))
        self.assertEqual(second["missing_acceptance"], [])
        self.assertEqual(plan.view("G15.06")["missing_acceptance"], [])
        with self.assertRaises(ValueError):
            plan.view("G13.01")

    def test_active_projection_and_scope(self):
        graph = plan.view(active=True)
        tasks, _ = validate_graph(graph)
        self.assertEqual(graph["tasks"][:84], self.base["tasks"])
        self.assertEqual(len(tasks), 91)
        self.assertEqual(sum(len(t["depends_on"]) for t in tasks.values()), 184)
        paths = ["src/bin/harmony.rs", "tests/cli_network.rs", "docs/NETWORK_CLI.md"]
        self.assertEqual(tasks["G15.01"]["outputs"], paths)
        with patch.object(preflight, "ready", return_value=["G15.01"]):
            self.assertFalse(preflight.inspect("G15.01", paths=paths)["permission_granted"])
            for name in ("Cargo.toml", "Cargo.lock", "docs/CLI.md", "src/lib.rs"):
                with self.assertRaisesRegex(ValueError, "outside"):
                    preflight.inspect("G15.01", paths=[name])
        with patch.object(preflight, "ready", return_value=["G15.02"]):
            paths = ["src/runner/composition.rs", "tests/cli_composition.rs",
                     "src/bin/harmony.rs", "docs/COMPOSITION_CLI.md"]
            self.assertEqual(preflight.inspect("G15.02", paths=paths)["outputs"], paths)
            for name in ("src/runner/mod.rs", "docs/COMPOSITION.md", "Cargo.toml"):
                with self.assertRaisesRegex(ValueError, "outside"):
                    preflight.inspect("G15.02", paths=[name])
        with patch.object(preflight, "ready", return_value=["G15.04"]):
            paths = ["apps/workbench/session.py", "apps/workbench/desktop.py", "apps/workbench/README.md",
                     "tests/workbench/check.py", "tests/workbench/desktop.py"]
            self.assertEqual(preflight.inspect("G15.04", paths=paths)["outputs"], paths)
            for name in ("apps/workbench/../cockpit/index.html", "apps/workbench/server.py", "src/bin/harmony.rs"):
                with self.assertRaises(ValueError):
                    preflight.inspect("G15.04", paths=[name])
        with self.assertRaises(KeyError):
            preflight.inspect("G15.08")

    def test_scientific_inputs_are_pinned_separately_from_baseline(self):
        packet = plan.view("G15.03")
        self.assertIn("registry/generator-candidates.json", packet["inputs"])
        self.assertIn("src/bin/harmony.rs", packet["baseline_only_sha256_lf"])
        self.assertEqual(len(packet["input_sha256_lf"]) + len(packet["baseline_only_sha256_lf"]), 35)
        original = plan.file_digest
        target = plan.ROOT / "registry/generator-candidates.json"
        with patch.object(plan, "file_digest", side_effect=lambda p: "0" * 64 if p == target else original(p)):
            with self.assertRaisesRegex(ValueError, "changed G15.03 input"):
                preflight.summary()

    def test_graph_exports_on_legacy_console(self):
        for flag, size in (("--active", 91), ("--export", 92)):
            data = subprocess.check_output(
                [sys.executable, "-B", plan.__file__, flag],
                env={**os.environ, "PYTHONIOENCODING": "cp1252"})
            self.assertEqual(len(json.loads(data)["tasks"]), size)

    def test_refuse_unreviewed_adoption_and_history(self):
        def altered(path):
            data = load_json(path)
            if path.name == "adoption.json":
                data["local_output_paths"]["G15.01"].append("Cargo.toml")
            return data

        with patch.object(plan, "load_json", side_effect=altered), self.assertRaises(ValueError):
            plan.active_queue()
        with self.assertRaisesRegex(ValueError, "scope"):
            plan.journal(plan.BASE.parent, plan.OUTPUTS)

    def test_preserve_network_history_and_reject_migration_drift(self):
        directory = plan.DELTA.parent
        migration = load_json(directory / "adoption-v2.json")
        self.assertEqual(migration["previous_events_sha256_lf"], plan.file_digest(directory / "task-events.jsonl"))
        original = plan.file_digest
        with patch.object(plan, "file_digest", side_effect=lambda p: "0" * 64
                          if p == directory / "task-events.jsonl" else original(p)), self.assertRaises(ValueError):
            plan.active_queue()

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
