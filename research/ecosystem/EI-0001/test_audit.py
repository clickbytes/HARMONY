"""Adversarial controls for the independent assessment checker."""
from copy import deepcopy
from decimal import localcontext
import unittest

from audit import PPM, check_assessment, reference


class AssessmentTests(unittest.TestCase):
    def setUp(self):
        scope = localcontext()
        scope.__enter__().prec = 90
        self.addCleanup(scope.__exit__, None, None, None)
        self.slow, slow = reference(1)
        self.fast, fast = reference(3)
        self.candidate = dict(
            rates="1_and_3_per_s", information="pooled", slow_fraction_ppm=[0, PPM],
            remaining_a_fmol=[fast[0], slow[1]], limit_fmol=10**13,
            minimax_error_fmol=[(slow[0]-fast[1])//2, (slow[1]-fast[0]+1)//2],
            decision="point_excluded", supported_point_fmol=None)
        check_assessment(self.candidate, self.slow, self.fast)

    def rejected(self, **edits):
        case = deepcopy(self.candidate)
        case.update(edits)
        with self.assertRaises((ValueError, KeyError)):
            check_assessment(case, self.slow, self.fast)

    def test_outward_order(self):
        lo, hi = self.candidate["remaining_a_fmol"]
        for endpoints in ([hi, lo], [lo+1, hi], [lo, hi-1], [lo-4, hi], [lo, hi+4]):
            self.rejected(remaining_a_fmol=endpoints)

    def test_guessed_split(self):
        self.rejected(slow_fraction_ppm=[500000, 500000])
        self.rejected(information={"additional": {"center_ppm": 500000, "radius_ppm": 0}})
        self.rejected(supported_point_fmol=sum(self.candidate["remaining_a_fmol"])//2)
        self.rejected(decision="point_within_limit")
        self.rejected(minimax_error_fmol=[0, 0])

    def test_different_question(self):
        self.rejected(rates="1_and_1_per_s")
        self.rejected(limit_fmol=10**15)
        self.rejected(remaining_a_fmol=[0.049787, 0.367879])


if __name__ == "__main__":
    unittest.main()
