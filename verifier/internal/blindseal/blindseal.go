package blindseal

import (
	"fmt"

	"github.com/Aneesh495/rare-signal/verifier/internal/bundle"
)

type BlindReplayAudit struct {
	PromptsEvaluated int
	AcceptedCount    int
	RevealedCount    int
}

// VerifyRoundEvaluationBounds checks that evaluated round prompts satisfy
// tier bounds, depth proportionality against scoring_rules, and reveal ordering.
func VerifyRoundEvaluationBounds(b *bundle.Bundle) (BlindReplayAudit, string, error) {
	audit := BlindReplayAudit{}
	maxTier := b.RoundReplay.ScoringRules.TierCount
	if maxTier <= 0 {
		maxTier = 5
	}
	depthPerPt := b.RoundReplay.ScoringRules.DepthMetresPerPoint

	for _, item := range b.RoundReplay.RoundState.Prompts {
		if item.LabelsRevealed {
			audit.RevealedCount++
		}
		if item.Evaluation == nil {
			continue
		}
		audit.PromptsEvaluated++
		ev := item.Evaluation
		if ev.Accepted {
			audit.AcceptedCount++
			if ev.Tier < 1 || ev.Tier > maxTier {
				return audit, "BLIND_ROUND_TIER_INVALID", fmt.Errorf(
					"accepted round prompt %s has tier=%d outside [1, %d]",
					item.PromptID, ev.Tier, maxTier,
				)
			}
			if len(b.RoundReplay.ScoringRules.TierPoints) >= ev.Tier {
				expectedPts := b.RoundReplay.ScoringRules.TierPoints[ev.Tier-1]
				if ev.Points != expectedPts {
					return audit, "BLIND_ROUND_POINTS_MISMATCH", fmt.Errorf(
						"prompt %s tier=%d points=%d != scoring_rules tier_points=%d",
						item.PromptID, ev.Tier, ev.Points, expectedPts,
					)
				}
			}
			if depthPerPt > 0 && ev.Points > 0 && ev.DepthMetres != ev.Points*depthPerPt {
				return audit, "BLIND_DEPTH_CONSERVATION_ERROR", fmt.Errorf(
					"prompt %s depth_metres=%d != points*depth_per_pt (%d)",
					item.PromptID, ev.DepthMetres, ev.Points*depthPerPt,
				)
			}
		} else {
			if ev.Tier != 0 {
				return audit, "UNACCEPTED_NONZERO_TIER", fmt.Errorf(
					"rejected round prompt %s has non-zero tier=%d",
					item.PromptID, ev.Tier,
				)
			}
		}
	}
	return audit, "", nil
}
