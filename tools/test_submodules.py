"""Local checks for the optional research checkouts. No network or upstream code."""

import copy
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import check_submodules as sources
from graph_plan import load_json


class ResearchSources(unittest.TestCase):
    def setUp(self):
        self.catalog = load_json(sources.ROOT / sources.CATALOG)
        self.entries = sources.validate_sources(sources.ROOT, self.catalog)

    @unittest.skipUnless((sources.ROOT / ".git").exists(), "Git index requires a checkout")
    def test_index(self):
        sources.check_index(sources.ROOT, self.entries)

    def test_links_match_existing_scientific_records(self):
        root = sources.ROOT
        seeds = load_json(root / "research/seed-audit/sources.json")["repositories"]
        for name, revision in seeds.items():
            self.assertEqual(self.entries[name]["commit"], revision)
        for row in load_json(root / "registry/sources.lock.json")["candidates"]:
            if row["id"] != "AMPERES":
                self.assertEqual(self.entries[row["id"]]["commit"], row["revision"])

    def test_reject_invalid_records(self):
        for key, value in (("commit", "0" * 40), ("blob", "HEAD"), ("record", "../file"),
                           ("file", "/file"), ("file", "dir/../name"), ("project", "GERG"),
                           ("project", "AMPERES"), ("use", "validated")):
            with self.subTest(key=key, value=value):
                changed = copy.deepcopy(self.catalog)
                changed["sources"][0][key] = value
                with self.assertRaises(ValueError):
                    sources.validate_sources(sources.ROOT, changed)
        for key, value in (("use", "method"), ("file", self.entries["SEED"]["file"][:-1])):
            changed = copy.deepcopy(self.catalog)
            next(item for item in changed["sources"] if item["project"] == "SEED")[key] = value
            with self.assertRaisesRegex(ValueError, "guide citation"):
                sources.validate_sources(sources.ROOT, changed)
        self.catalog["sources"].append(self.catalog["sources"][0])
        with self.assertRaises(ValueError):
            sources.validate_sources(sources.ROOT, self.catalog)

    def test_index_drift(self):
        modules = (sources.ROOT / ".gitmodules").read_bytes().replace(b"\r\n", b"\n")
        rows = [f"160000 {e['commit']} 0\trelated/{n}".encode() for n, e in self.entries.items()]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            config = root / ".gitmodules"
            config.write_bytes(modules.replace(b"clickbytes/", b"another/", 1))
            with self.assertRaisesRegex(ValueError, "URL"):
                sources.check_index(root, self.entries)
            config.write_bytes(modules)
            for bad in (rows[1:], rows + [rows[0]],
                        [b"160000 " + b"0" * 40 + rows[0][47:]] + rows[1:]):
                with patch.object(sources, "git", side_effect=[modules, b"\0".join(bad)]):
                    with self.assertRaisesRegex(ValueError, "index"):
                        sources.check_index(root, self.entries)

    def test_optional_checkout_and_content_drift(self):
        entry = self.entries["SEED-G"]
        commit, blob = entry["commit"].encode(), entry["blob"].encode()
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            self.assertFalse(sources.check_checkout(root, entry, False))
            with self.assertRaisesRegex(ValueError, "missing checkout"):
                sources.check_checkout(root, entry, True)
            checkout = root / "related/SEED-G"
            file = checkout / entry["file"]
            file.parent.mkdir(parents=True)
            file.write_bytes(b"fixture\r\n")
            with self.assertRaisesRegex(ValueError, "missing checkout"):
                sources.check_checkout(root, entry, False)
            (checkout / ".git").touch()
            with patch.object(sources, "git", side_effect=[commit, blob, b"fixture\n"]):
                self.assertTrue(sources.check_checkout(root, entry, True))
            for values, reason in (([b"0" * 40], "revision"),
                                   ([commit, b"0" * 40], "blob"),
                                   ([commit, blob, b"altered"], "changes")):
                with patch.object(sources, "git", side_effect=values):
                    with self.assertRaisesRegex(ValueError, reason):
                        sources.check_checkout(root, entry, False)


if __name__ == "__main__":
    unittest.main()
