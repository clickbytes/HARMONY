"""Positive and adversarial interchange tests for the pinned profile."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from adapters import matter
from audit import audit, closure


class Context(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = matter.packet()
        cls.native = matter.restore(cls.raw)

    def test_exact_oracles(self):
        report = audit()
        self.assertEqual(report["native_vm_executions"], 0)
        self.assertEqual(report["packet_bytes"], len(self.raw))
        self.assertLess(len(self.raw), matter.LIMIT)

    def test_equal_magnitudes_different_roles(self):
        cases = self.native["Q-0006"]
        absolute = cases["add absolute + difference"]["a"]
        delta = cases["add difference + difference"]["b"]
        self.assertEqual(absolute, {"v": 2, "d": "TABS", "u": "U", "f": "F1"})
        self.assertEqual(delta, {**absolute, "d": "TDIF"})
        for value, role, wrong in ((absolute, "reference", "excess/capacity"),
                                   (delta, "excess/capacity", "reference")):
            self.assertFalse(matter.temperature_role(value, role)["bound"])
            for port in (wrong, "excess", "capacity", "", None):
                with self.assertRaises(ValueError):
                    matter.temperature_role(value, port)
            with self.assertRaisesRegex(ValueError, "unit mismatch"):
                matter.temperature_role({**value, "u": "K"}, role)

    def test_units_and_frame(self):
        replay = matter.replay(self.raw)
        outcomes = replay["outcomes"]
        self.assertEqual(outcomes["add other frames"], {"refused": "FRAME"})
        self.assertEqual(outcomes["add frame missing in both"], {"refused": "MISSING_FRAME"})
        self.assertEqual(outcomes["eq length = time"], {"refused": "DIM"})
        self.assertEqual(outcomes["div 6 ft / 2 time"]["ratio"], [6, 2])
        self.assertEqual(replay["conversion"]["factor"], 3)
        self.assertCountEqual(replay["conversion"]["applied_to"], [
            "add 2 yd + 3 ft", "add 3 ft + 2 yd", "eq 2 yd = 6 ft",
            "eq 6 ft = 2 yd", "eq 2 yd = 5 ft"])

    def test_distinct_knowledge_states(self):
        snapshots = json.loads(self.raw)["Q-0005"]["snapshots"]
        self.assertEqual([s["worlds"] for s in snapshots], [18, 6, 3, 1, 0])
        for s in snapshots:
            charge, pressure, missing = (s["facts"][i] for i in (2, 4, 5))
            self.assertEqual((pressure["state"], pressure["candidates"]), ("inapplicable", []))
            self.assertEqual((missing["state"], missing["candidates"]), ("absent", []))
            expected = [("unknown", ["-1", "0", "1"])] * 3 + [
                ("exact", ["0"]), ("contradictory", [])]
            self.assertEqual((charge["state"], charge["candidates"]), expected[len(s["observations"])])

    def test_lineage(self):
        graph = {"a": {}, "b": {"d2": "a"}, "c": {"d1": "b"}, "d": {"d0": "a"}, "e": {}}
        parents = matter.ancestry(graph)
        self.assertEqual(parents["c"] & parents["d"], {"a"})
        self.assertFalse(parents["c"] & parents["e"])
        for a in graph:
            for b in graph:
                self.assertEqual(sorted(parents[a] & parents[b]), closure(graph)[f"shared_{a}_{b}"])
        for bad in [{}, {"a": {"d0": "a"}}, {"a": {"d1": "b"}, "b": {"d2": "a"}},
                    {"a": {"d3": "a"}}, {"a": {"d1": None}}, {"a": {"d0": "b"}},
                    {"x\n": {}}, {"a": []}, {str(i): {} for i in range(33)}]:
            with self.assertRaises(ValueError):
                matter.ancestry(bad)

    def test_mutated_packet(self):
        # Apply mutations to the actual serialized document, including valid tags from other cases.
        case = ("Q-0006", "add absolute + difference", "inputs", 0)
        fact = ("Q-0005", "snapshots", 2, "facts", 2)
        changes = [
            (case, "quantity_kind", "temperature_interval"), (case, "unit", "K"),
            (case, "frame", "F2"), (case, "magnitude", 2.0), (case, "magnitude", True),
            (case, "new_flag", 1), (fact, "state", "exact"), (fact, "candidates", ["0"]),
            (("source",), "revision", "0"*40), (("T50", "D", 1), "source", "X"),
            ((), "validation", "empirical"), ((), "command", "none"),
        ]
        for path, key, value in changes:
            root = target = json.loads(self.raw)
            for component in path:
                target = target[component]
            target[key] = value
            with self.subTest(path=path, key=key), self.assertRaises(ValueError):
                matter.replay(json.dumps(root).encode())

    def test_source_pin_and_parser(self):
        with tempfile.TemporaryDirectory() as name, patch.object(matter, "SOURCE", Path(name)):
            first = Path(name) / matter.CASE5
            first.parent.mkdir(parents=True)
            first.write_bytes(b"{}")
            with self.assertRaisesRegex(ValueError, "source changed"):
                matter.restore(self.raw)
        for bad in (b"", b"\xff", b"[]", b"null", self.raw+b" "*matter.LIMIT,
                    b"["*3000+b"]"*3000, self.raw.replace(b'"owner":', b'"owner":0,"owner":', 1),
                    self.raw.replace(b'"worlds":1}', b'"worlds":true}', 1),
                    b'{"a":NaN}', b'{"a":1e4}'):
            self.assertNotEqual(bad, self.raw, "negative control left the packet unchanged")
            with self.assertRaises(ValueError):
                matter.restore(bad)
        self.assertEqual(matter.restore(json.dumps(json.loads(self.raw), indent=1).encode()), self.native)

    def test_command_round_trip(self):
        def run(action, data):
            return subprocess.run([sys.executable, "-B", "-m", "adapters.matter", action],
                                  input=data, capture_output=True, timeout=10)
        issued = run("packet", b"")
        self.assertEqual(issued.returncode, 0)
        self.assertEqual(issued.stdout.strip(), self.raw)
        restored = run("restore", issued.stdout)
        self.assertEqual(restored.returncode, 0)
        self.assertEqual(json.loads(restored.stdout), self.native)
        for bad in (b"{}", self.raw + b" "*matter.LIMIT):
            refused = run("restore", bad)
            self.assertEqual(refused.returncode, 2)
            self.assertEqual(refused.stdout, b"")


if __name__ == "__main__":
    unittest.main()
