"""Permanent numerical tie controls for ordinal concordance."""
import unittest
import numpy as np
from rare_signal.probabilistic.ordinal_calibration_diagnostics import compute_ordinal_diagnostics


class OrdinalConcordanceTests(unittest.TestCase):
    def test_near_ties_are_half_concordant_in_either_direction(self):
        probs = np.array([[.5,.5,0,0,0],[.5-5e-10,.5+5e-10,0,0,0]])
        for labels in ([1,2],[2,1]):
            with self.subTest(labels=labels):
                self.assertEqual(compute_ordinal_diagnostics(probs,np.array(labels)).ordered_concordance_c_index,.5)
                self.assertEqual(compute_ordinal_diagnostics(probs[::-1],np.array(labels[::-1])).ordered_concordance_c_index,.5)

    def test_separated_orders_and_exact_ties(self):
        probs = np.array([[1.,0,0,0,0],[0,1.,0,0,0]])
        self.assertEqual(compute_ordinal_diagnostics(probs,np.array([1,2])).ordered_concordance_c_index,1.)
        self.assertEqual(compute_ordinal_diagnostics(probs,np.array([2,1])).ordered_concordance_c_index,0.)
        self.assertEqual(compute_ordinal_diagnostics(np.repeat(probs[:1],2,axis=0),np.array([1,2])).ordered_concordance_c_index,.5)
        self.assertEqual(compute_ordinal_diagnostics(probs,np.array([1,1])).ordered_concordance_c_index,.5)
