from fractions import Fraction
import unittest

from rare_signal.eval.metrics import category_composition


class CategoryCompositionTests(unittest.TestCase):
    def test_fixed_reference_reverses_misleading_raw_ranking(self):
        a={"difficult":[.6]*90,"easy":[.9]*10}
        b={"difficult":[.5]*10,"easy":[.8]*90}
        x,y=category_composition(a),category_composition(b)
        self.assertAlmostEqual(x["prompt_weighted_score"],.63)
        self.assertAlmostEqual(y["prompt_weighted_score"],.77)
        self.assertAlmostEqual(x["category_equal_score"],.75)
        self.assertAlmostEqual(y["category_equal_score"],.65)
        self.assertEqual(x["categories"]["difficult"]["support"],90)
        self.assertLess(x["prompt_weighted_score"],y["prompt_weighted_score"])
        self.assertGreater(x["category_equal_score"],y["category_equal_score"])

    def test_missing_and_single_category_are_distinct(self):
        self.assertIsNone(category_composition({})["category_equal_score"])
        result=category_composition({"a":[0,1,2],"unsupported":[]})
        self.assertEqual(result["category_equal_score"],1.)
        self.assertEqual(result["categories"]["unsupported"],{"support":0,"mean":None})
        self.assertEqual(result["prompt_weighted_score"],1.)
