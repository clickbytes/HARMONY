import unittest

from replay_baseline import EVIDENCE, trajectory


class BaselineTests(unittest.TestCase):
    def setUp(self):
        self.rows = (EVIDENCE / "exchange.csv").read_text(encoding="ascii").splitlines()[1:]

    def test_reference(self):
        self.assertEqual(trajectory(self.rows)[2], 0)

    def test_wrong_components_even_if_total_is_conserved(self):
        self.rows[1] = "1,0.5,0.5"
        with self.assertRaisesRegex(ValueError, "component"):
            trajectory(self.rows)

    def test_invalid_stock(self):
        for value in ("NaN", "Infinity", "-1"):
            with self.subTest(value=value), self.assertRaisesRegex(ValueError, "invalid"):
                trajectory(["0,1," + value, *self.rows[1:]])

    def test_clock_and_truncation(self):
        for rows in (self.rows[:-1], [self.rows[1], *self.rows[1:]]):
            with self.assertRaises(ValueError):
                trajectory(rows)
