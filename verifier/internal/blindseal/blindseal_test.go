package blindseal

import (
	"testing"

	"github.com/Aneesh495/rare-signal/verifier/internal/bundle"
)

func TestVerifyRoundEvaluationBoundsAcceptsValidRound(t *testing.T) {
	b := &bundle.Bundle{}
	b.RoundReplay.ScoringRules = bundle.ScoringRules{
		TierCount:           5,
		TierPoints:          []int{10, 25, 50, 75, 100},
		DepthMetresPerPoint: 20,
	}
	b.RoundReplay.RoundState.Prompts = []bundle.RoundPromptItem{
		{
			PromptID:       "p1",
			LabelsRevealed: true,
			Evaluation: &bundle.EvaluationDetail{
				Accepted:    true,
				Tier:        4,
				Points:      75,
				DepthMetres: 1500,
			},
		},
	}
	res, code, err := VerifyRoundEvaluationBounds(b)
	if err != nil {
		t.Fatalf("unexpected error (%s): %v", code, err)
	}
	if res.AcceptedCount != 1 || res.RevealedCount != 1 {
		t.Fatalf("unexpected audit counts: %+v", res)
	}
}

func TestVerifyRoundEvaluationBoundsRejectsInvalidTier(t *testing.T) {
	b := &bundle.Bundle{}
	b.RoundReplay.ScoringRules.TierCount = 5
	b.RoundReplay.RoundState.Prompts = []bundle.RoundPromptItem{
		{
			PromptID: "p1",
			Evaluation: &bundle.EvaluationDetail{
				Accepted: true,
				Tier:     9,
			},
		},
	}
	_, code, err := VerifyRoundEvaluationBounds(b)
	if err == nil || code != "BLIND_ROUND_TIER_INVALID" {
		t.Fatalf("expected BLIND_ROUND_TIER_INVALID, got code=%s err=%v", code, err)
	}
}
