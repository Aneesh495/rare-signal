import itertools
from types import SimpleNamespace
import unittest

from rare_signal.eval.metrics import editorial_cutoff_ties


class CutoffTieTests(unittest.TestCase):
    def candidate(self,i,utility=1.,accepted=.7):
        return SimpleNamespace(canonical_id=str(i),policy_utility=utility,p_accepted=accepted)

    def test_exhaustive_boundary_hit_oracle(self):
        prefix=[self.candidate("prefix",2.)]
        block=[self.candidate(i) for i in range(5)]
        relevant={"1","3"}
        for slots in (1,2,3,4,5):
            result=editorial_cutoff_ties(prefix+block,relevant,1+slots)
            hits=[int(bool(relevant & {x.canonical_id for x in choice}))
                  for choice in itertools.combinations(block,slots)]
            self.assertEqual(result["minimum"],min(hits))
            self.assertEqual(result["maximum"],max(hits))
            self.assertAlmostEqual(result["uniform_expected"],sum(hits)/len(hits))
        self.assertEqual(editorial_cutoff_ties(prefix+block,{"prefix"},2)["minimum"],1)

    def test_secondary_acceptance_breaks_utility_tie(self):
        ranked=[self.candidate(1,1.,.8),self.candidate(2,1.,.7)]
        self.assertEqual(editorial_cutoff_ties(ranked,{"2"},1),
                         dict(minimum=0,maximum=0,uniform_expected=0.0))
        self.assertEqual(editorial_cutoff_ties([],{"2"},1),
                         dict(minimum=0,maximum=0,uniform_expected=0.0))
