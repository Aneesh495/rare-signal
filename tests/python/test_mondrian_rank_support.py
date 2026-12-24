"""Exact category rank and scarce-category abstention controls."""
import unittest
import numpy as np
from rare_signal.probabilistic.mondrian_conformal import MondrianConformalTierPredictor

class MondrianRankTests(unittest.TestCase):
    def test_unsupported_rank_and_unseen_category_keep_all_tiers(self):
        predictor=MondrianConformalTierPredictor(alpha=.05,min_category_samples=1)
        stats=predictor.fit(np.array([[.9,.025,.025,.025,.025]]*4),
                            np.ones(4,dtype=int),["small"]*4)
        self.assertEqual(stats["small"].score_quantile,1.)
        self.assertEqual(predictor.predict_set("x","small",[1.,0.,0.,0.,0.]).allowed_tiers,(1,2,3,4,5))
        self.assertEqual(predictor.predict_set("x","unknown",[1.,0.,0.,0.,0.]).allowed_tiers,(1,2,3,4,5))
        self.assertEqual(stats["small"].calibration_mode,"full-set-rank-unsupported")

    def test_exact_supported_order_statistic_and_scarce_stratum(self):
        threshold=MondrianConformalTierPredictor._finite_sample_quantile(np.arange(1,10)/10,.2)
        self.assertAlmostEqual(threshold,.8)
        predictor=MondrianConformalTierPredictor(alpha=.2,min_category_samples=12)
        stats=predictor.fit(np.array([[.9,.025,.025,.025,.025]]*9),
                            np.ones(9,dtype=int),["small"]*9)
        self.assertEqual(stats["small"].calibration_mode,"full-set-scarce")
        self.assertEqual(stats["small"].score_quantile,1.)

    def test_empty_refit_cannot_reuse_old_calibration(self):
        predictor=MondrianConformalTierPredictor(alpha=.2,min_category_samples=1)
        predictor.fit(np.array([[.9,.025,.025,.025,.025]]*9),np.ones(9,dtype=int),["known"]*9)
        predictor.fit(np.empty((0,5)),np.empty(0,dtype=int),[])
        self.assertFalse(predictor.category_stats)
        self.assertEqual(predictor.predict_set("x","known",[1.,0.,0.,0.,0.]).allowed_tiers,(1,2,3,4,5))
