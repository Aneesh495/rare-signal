"""Exact tie-block diagnostic leaves deterministic RRF order unchanged."""
import itertools
import unittest
from fractions import Fraction

from rare_signal.retrieval.reciprocal_rank_tuning import (
    RRFTuningExample, RRFConfig, evaluate_rrf_config, score_rrf_ranking,
    tie_expected_rr,
)


class RRFTies(unittest.TestCase):
    def test_exact_tie_expectation_and_cutoff(self):
        items = [(str(i), .5) for i in range(6)]
        relevant = frozenset({'0', '1'})
        for cutoff in (1, 3, 6):
            values = []
            for permutation in itertools.permutations(items):
                first = next((i for i, (cid, _) in enumerate(permutation[:cutoff], 1) if cid in relevant), None)
                values.append(Fraction(1, first) if first else Fraction(0))
            self.assertAlmostEqual(tie_expected_rr(items, relevant, cutoff), float(sum(values)/len(values)))

    def test_report_keeps_ranked_metric_and_exposes_tie_dependence(self):
        ex = RRFTuningExample('ties', {'stage'+str(i): [(str(i), .5)] for i in range(6)}, frozenset({'0','1'}))
        config = RRFConfig(10, (), 0, 0)
        self.assertEqual(score_rrf_ranking(ex, config), list('012345'))
        report = evaluate_rrf_config([ex], config)
        self.assertEqual(report.mrr, 1.0)
        self.assertEqual(report.tied_query_count, 1)
        self.assertAlmostEqual(report.tie_expected_mrr_at_20, .58)

    def test_no_tie_or_no_relevant_score(self):
        items = [('a',3),('b',2),('c',1)]
        self.assertEqual(tie_expected_rr(items, {'b'}, 20), .5)
        self.assertEqual(tie_expected_rr(items, {'c'}, 2), 0)
        self.assertEqual(tie_expected_rr(items, {'missing'}, 20), 0)
