from decimal import Decimal
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from constants import ROOT, independent_inputs, lookup, read_registry
from graph_plan import load_json


class ConstantTests(unittest.TestCase):
    def test_published_digits(self):
        reference = load_json(ROOT / "tests/constants/reference.json")
        records = read_registry()
        self.assertEqual(len(records), 7)
        for edition, values in reference.items():
            for name, triple in values.items():
                item = lookup(edition, name)
                self.assertEqual([item.value, item.unit, item.standard_uncertainty], triple)
                self.assertEqual(item.origin == "definition", edition == "SI-2019")
                self.assertEqual(item.magnitude, Decimal(triple[0]))
        self.assertEqual(lookup("SI-2019", "N_A").magnitude, 602214076000000000000000)

    def test_no_fallback(self):
        for edition, name in [("latest", "m_e"), ("CODATA-2018", "alpha"),
                              ("CODATA-2022", "c"), ("SI-2019", "C")]:
            with self.assertRaises(ValueError):
                lookup(edition, name)

    def test_shared_calibration(self):
        m = ("CODATA-2022", "m_e")
        a = ("CODATA-2022", "alpha")
        c = ("SI-2019", "c")
        self.assertEqual(len(independent_inputs([c, m])), 2)
        for inputs in [[m, a], [a, c, m], [m, m], [c, c]]:
            with self.assertRaises(ValueError):
                independent_inputs(inputs)

    def test_pin_change_stops_lookup(self):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            for path in ["registry/source-index.json", "knowledge/constants/si.json",
                         "knowledge/constants/codata.json"]:
                local = root / path
                local.parent.mkdir(exist_ok=True, parents=True)
                original = (ROOT / path).read_bytes()
                local.write_bytes(original + b" ")
                with self.assertRaisesRegex(ValueError, "source revision"):
                    read_registry(root)
                local.write_bytes(original)
            self.assertEqual(read_registry(root), read_registry())

    def test_invalid_source_even_after_repin(self):
        def read(path, digest):
            data = load_json(path)
            if path.name == "si.json":
                mutate(data)
            return data

        for mutate in [lambda d: d.update(edition="SI-2099"),
                       lambda d: d["values"].append(d["values"][0]),
                       lambda d: d["values"][0].update(dependencies=["c"]),
                       lambda d: d["values"][0].update(standard_uncertainty="1")]:
            with patch("constants.pinned", side_effect=read), self.assertRaises(ValueError):
                read_registry()
