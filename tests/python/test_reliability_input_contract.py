import unittest
import numpy as np
from rare_signal.probabilistic.reliability_diagram import compute_brier_decomposition

class ReliabilityInputContract(unittest.TestCase):
    def test_invalid_probability_label_and_shape_rejected(self):
        for p,y in [([.4,1.1],[0,1]),([np.nan],[1]),([.4],[.5]),([.4],[1,0]),([[.4]],[[1]]),([],[1])]:
            with self.subTest(p=p,y=y), self.assertRaises(ValueError):
                compute_brier_decomposition(np.array(p),np.array(y))
    def test_bin_count_and_valid_endpoints(self):
        for n in (0,-1,1.5,True):
            with self.subTest(n=n), self.assertRaises(ValueError):
                compute_brier_decomposition(np.array([0.,1.]),np.array([0,1]),n_bins=n)
        report=compute_brier_decomposition(np.array([0.,1.]),np.array([0,1]),n_bins=2)
        self.assertEqual(report.brier_score,0)
        self.assertEqual(sum(b.count for b in report.bins),2)
