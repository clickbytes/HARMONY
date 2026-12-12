"""Independent consumer gate. Never invoke commands from the retained archive."""

import json
from pathlib import Path
import shutil
import tempfile
import unittest

from compare_consumers import ARCHIVE, check_archive, compare, mapping, read_trace
from graph_plan import load_json


class ConsumerTests(unittest.TestCase):
    def setUp(self):
        self.thermal = load_json(ARCHIVE / "thermal/scenario.json")
        self.context = load_json(ARCHIVE / "thermal/context.json")

    def test_retained_pair(self):
        record = check_archive(ARCHIVE)
        self.assertEqual(len(record["max_absolute_errors"]), 10)
        self.assertEqual(record["family"], "closed_pair/1")

    def test_report_contains_both_traces(self):
        page = (ARCHIVE / "report.html").read_text(encoding="utf-8")
        data = page.split('<script type="application/json" id="samples">')[1].split('</script>')[0]
        amount = read_trace((ARCHIVE / "exchange/trace.csv").read_bytes(), "mol")
        energy = read_trace((ARCHIVE / "thermal/trace.csv").read_bytes(), "J")
        expected = [[i, *map(float, a), *map(float, u)]
                    for i, (a, u) in enumerate(zip(amount, energy))]
        self.assertEqual(json.loads(data), expected)

    def test_wrong_physical_mapping(self):
        for key, value in [("reference_K", 299), ("heat_capacity_J_per_K", [6, 2]),
                           ("conductance_W_per_K", 0.31), ("initial_K", [309, 300])]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                mapping("thermal", self.thermal, dict(self.context, **{key: value}))
        for key, value in [("unit", "mol"), ("id", "exchange"), ("provenance", "measured")]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                mapping("thermal", dict(self.thermal, **{key: value}), self.context)

    def test_balanced_but_incorrect(self):
        amounts = read_trace((ARCHIVE / "exchange/trace.csv").read_bytes(), "mol")
        energies = read_trace((ARCHIVE / "thermal/trace.csv").read_bytes(), "J")
        for seq, unit in [(energies, "J"), (amounts, "mol")]:
            original = seq[5]
            seq[5] = tuple(reversed(original))
            with self.subTest(unit=unit), self.assertRaisesRegex(ValueError, "at 5 s"):
                compare(amounts, energies, self.context)
            seq[5] = original

    def test_clock_and_units(self):
        data = (ARCHIVE / "thermal/trace.csv").read_bytes()
        for bad in [data.replace(b"a_J", b"a_mol"), data.replace(b"\n5.0,", b"\n6.0,"),
                    data + b"\n", data.replace(b"20.0,", b"inf,", 1)]:
            with self.assertRaises(ValueError):
                read_trace(bad, "J")

    def test_index_and_manifest_drift(self):
        with tempfile.TemporaryDirectory() as work:
            folder = Path(work) / "copy"
            shutil.copytree(ARCHIVE, folder)
            index = folder / "manifest-index.json"
            original = index.read_bytes()
            data = json.loads(original)
            data["runs"]["thermal"]["bytes"] = 0
            index.write_text(json.dumps(data), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "index mismatch"):
                check_archive(folder)
            index.write_bytes(original)
            record = folder / "thermal/run.json"
            data = load_json(record)
            for key, value in [("randomness", "pseudo_random"), ("scenario_format", "changed")]:
                record.write_text(json.dumps(dict(data, **{key: value})), encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "invalid " + key):
                    check_archive(folder)
            data["max_abs_balance_residual"] = 1
            record.write_text(json.dumps(data), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "balance summary"):
                check_archive(folder)
