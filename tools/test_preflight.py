from pathlib import Path
import tempfile
import unittest

from graph_plan import load_json, validate_graph
from preflight import ROOT, inspect, path_in_scope


class LocalScopeTests(unittest.TestCase):
    def test_scopes_match_declared_outputs(self):
        scope = load_json(ROOT / "research/authority.json")
        tasks, _ = validate_graph(load_json(ROOT / "research/graph-plan.json"))
        for task, outputs in scope["local_output_paths"].items():
            self.assertEqual(tasks[task]["outputs"], outputs)

    def test_no_external_scope(self):
        for repo in ["GERG", " gerg ", "SEED", "Other/HARMONY", "../HARMONY"]:
            with self.subTest(repo=repo), self.assertRaises(ValueError):
                inspect("G00.01", repo)

    def test_exact_or_directory_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            outputs = ["docs/spec/", "test.rs"]
            for path in ["test.rs", "docs/spec/protocol.json"]:
                self.assertTrue(path_in_scope(path, outputs, root))
            for path in ["test.rs.old", "docs/specs/x", "docs/spec/../x",
                         "docs/spec//x", "docs/spec/", "/test.rs",
                         "C:/test.rs", "docs/spec/file:stream", "docs/spec/a\\b"]:
                self.assertFalse(path_in_scope(path, outputs, root))
