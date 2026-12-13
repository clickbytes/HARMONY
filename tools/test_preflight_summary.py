"""Read-only scope summary. Exercise the real ledger and synthetic refusal cases."""

import contextlib
import io
import json
import sys
import unittest
from unittest.mock import patch

import preflight


class QueueSummary(unittest.TestCase):
    def test_partitions_reviewed_queue_once(self):
        with patch.object(preflight, "reviewed_state", wraps=preflight.reviewed_state) as replay:
            result = preflight.summary()
            replay.assert_called_once()
        tasks, eligible, scope = preflight.load_queue(preflight.ROOT, "HARMONY")
        self.assertIs(result["permission_granted"], False)
        self.assertEqual(result["graph_revision"], scope["graph_revision"])
        combined = result["scope_matches"] + result["scope_review"] + result["external"]
        self.assertCountEqual(combined, eligible)
        for task_id in eligible:
            task = tasks[task_id]
            if task["owner"] != "HARMONY" or task["external_authorization_required"]:
                self.assertIn(task_id, result["external"])
            elif task["outputs"] and task["outputs"] == scope["local_output_paths"].get(task_id):
                self.assertIn(task_id, result["scope_matches"])
            else:
                self.assertIn(task_id, result["scope_review"])

    def test_external_and_mismatched_paths(self):
        task = {"id": "test", "owner": "HARMONY", "external_authorization_required": False,
                "outputs": ["one"]}
        scope = {"local_output_paths": {"test": ["one"]}}
        self.assertEqual(preflight.scope_group(task, scope), "scope_matches")
        for change in ({"owner": "Other"}, {"external_authorization_required": True}):
            self.assertEqual(preflight.scope_group({**task, **change}, scope), "external")
        for paths in ({}, {"test": ["one", "two"]}, {"test": []}):
            self.assertEqual(preflight.scope_group(task, {"local_output_paths": paths}), "scope_review")

    def test_summary_cannot_mask_a_path_or_repository_check(self):
        for args in ([], ["--summary", "G13.01"], ["--summary", "--path", "../x"],
                     ["--summary", "--repo", "GERG"], ["--summary", "--repo", "HARMONY"]):
            with self.subTest(args=args), patch.object(sys, "argv", ["preflight", *args]), \
                    contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as exc:
                preflight.main()
            self.assertEqual(exc.exception.code, 2)

    def test_empty_queue_and_corrupt_ledger(self):
        with patch.object(sys, "argv", ["preflight", "--summary"]):
            with patch.object(preflight, "ready", return_value=[]), \
                    contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(preflight.main(), 0)
                data = json.loads(out.getvalue())
                self.assertEqual([data[k] for k in ("scope_matches", "scope_review", "external")],
                                 [[], [], []])
                self.assertIs(data["permission_granted"], False)
            with patch.object(preflight, "reviewed_state", side_effect=ValueError("drift")), \
                    contextlib.redirect_stdout(io.StringIO()) as out, \
                    contextlib.redirect_stderr(io.StringIO()) as err:
                self.assertEqual(preflight.main(), 2)
                self.assertEqual(out.getvalue(), "")
                self.assertIn("drift", err.getvalue())
