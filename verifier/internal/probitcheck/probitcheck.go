package probitcheck

import (
	"fmt"
	"math"

	"github.com/Aneesh495/rare-signal/verifier/internal/bundle"
)

type SimplexAuditSummary struct {
	CandidatesAudited int
	MaxSimplexDrift   float64
	MaxIntervalGap    float64
}

// VerifyProbabilitySimplexAndIntervals checks that conditional tier distributions
// form proper probability simplex vectors, all scalar probabilities lie in [0, 1],
// and empty candidate lists align with abstention flags.
func VerifyProbabilitySimplexAndIntervals(b *bundle.Bundle) (SimplexAuditSummary, string, error) {
	summary := SimplexAuditSummary{}
	for _, s := range b.Ranked.Samples {
		if s.HasZeroValidAnswers && !s.Response.UnknownPrediction && len(s.Response.Candidates) == 0 {
			return summary, "ABSTENTION_FLAG_MISSING", fmt.Errorf(
				"sample %s has zero valid answers and zero candidates without unknown_prediction=true",
				s.PromptID,
			)
		}
		for _, c := range s.Response.Candidates {
			summary.CandidatesAudited++
			if math.IsNaN(c.PAccepted) || c.PAccepted < -1e-9 || c.PAccepted > 1.0+1e-9 {
				return summary, "PROBABILITY_OUT_OF_RANGE", fmt.Errorf(
					"sample %s candidate %s has out-of-range p_accepted=%v",
					s.PromptID, c.CanonicalID, c.PAccepted,
				)
			}
			if math.IsNaN(c.PTopGivenAccepted) || c.PTopGivenAccepted < -1e-9 || c.PTopGivenAccepted > 1.0+1e-9 {
				return summary, "PROBABILITY_OUT_OF_RANGE", fmt.Errorf(
					"sample %s candidate %s has out-of-range p_top_given_accepted=%v",
					s.PromptID, c.CanonicalID, c.PTopGivenAccepted,
				)
			}
			if len(c.PTierGivenAccepted) > 0 {
				if b.Ranked.ScoringRules.TierCount > 0 && len(c.PTierGivenAccepted) != b.Ranked.ScoringRules.TierCount {
					return summary, "PROBABILITY_SIMPLEX_VIOLATION", fmt.Errorf(
						"sample %s candidate %s tier probability length %d != %d",
						s.PromptID, c.CanonicalID, len(c.PTierGivenAccepted), b.Ranked.ScoringRules.TierCount,
					)
				}
				sum := 0.0
				for idx, p := range c.PTierGivenAccepted {
					if math.IsNaN(p) || p < -1e-6 || p > 1.0+1e-6 {
						return summary, "PROBABILITY_SIMPLEX_VIOLATION", fmt.Errorf(
							"sample %s candidate %s tier %d probability %v out of [0,1]",
							s.PromptID, c.CanonicalID, idx+1, p,
						)
					}
					sum += p
				}
				drift := math.Abs(sum - 1.0)
				if drift > summary.MaxSimplexDrift {
					summary.MaxSimplexDrift = drift
				}
				if drift > 2e-2 {
					return summary, "PROBABILITY_SIMPLEX_VIOLATION", fmt.Errorf(
						"sample %s candidate %s tier distribution sums to %.5f (expected 1.0)",
						s.PromptID, c.CanonicalID, sum,
					)
				}
			}
			if c.CVarPoints > c.ExpectedPoints+1e-2 {
				gap := c.CVarPoints - c.ExpectedPoints
				if gap > summary.MaxIntervalGap {
					summary.MaxIntervalGap = gap
				}
			}
		}
	}
	return summary, "", nil
}
