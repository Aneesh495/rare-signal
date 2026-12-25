import unittest
from types import SimpleNamespace
from rare_signal.config import ScoringRules
from rare_signal.eval.metrics import score_policy_responses


class EvaluationCardinalityTests(unittest.TestCase):
    def test_mismatched_prompt_and_response_counts_fail_before_scoring(self):
        prompt = SimpleNamespace(has_zero_valid_answers=True)
        response = SimpleNamespace(unknown_prediction=True)
        for prompts, responses in [([prompt], []), ([], [response]),
                                   ([prompt, prompt], [response])]:
            with self.subTest(prompts=len(prompts), responses=len(responses)):
                with self.assertRaisesRegex(ValueError, "counts must match"):
                    score_policy_responses("test", prompts, responses, ScoringRules())

    def test_matched_unknown_prediction_preserves_count(self):
        result = score_policy_responses("test", [SimpleNamespace(has_zero_valid_answers=True)],
                                        [SimpleNamespace(unknown_prediction=True)], ScoringRules())
        self.assertEqual(result.prompts_evaluated, 1)
        self.assertEqual(result.unknown_prediction_accuracy, 1.0)
