"""Independent coverage contract controls."""
import unittest
import numpy as np
from rare_signal.probabilistic.uncertainty import empirical_interval_coverage


class IntervalCoverageContract(unittest.TestCase):
    def test_cardinality_and_shape_are_not_silently_truncated(self):
        for intervals, observed in (
            ([(0., 1.)], [0., 1.]), ([(0., 1.), (0., 1.)], [0.]),
            ([], [0.]), ([(0., 1.)], []), ([(0., 1.)], [[0.]]),
        ):
            with self.subTest(intervals=intervals, observed=observed), self.assertRaises(ValueError):
                empirical_interval_coverage(intervals, np.asarray(observed))
        self.assertEqual(empirical_interval_coverage([], np.array([])), 0.0)

    def test_bounds_and_targets_are_finite_ordered_probabilities(self):
        for interval, target in (((1., 0.), .5), ((-1., 1.), .5),
                                 ((0., np.inf), .5), ((0., 1.), np.nan),
                                 ((0., 1.), 1.1)):
            with self.subTest(interval=interval, target=target), self.assertRaises(ValueError):
                empirical_interval_coverage([interval], np.array([target]))
        self.assertEqual(empirical_interval_coverage(
            [(0., .2), (.2, .7), (.8, 1.)], np.array([.2, .1, 1.])), .6667)
