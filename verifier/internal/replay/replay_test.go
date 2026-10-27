package replay

import (
	"testing"

	"github.com/Aneesh495/rare-signal/verifier/internal/bundle"
)

func TestAuditRoundReplayConsistency(t *testing.T) {
	b := &bundle.Bundle{
		RoundReplay: bundle.RoundReplayFile{
			ScoringRules: bundle.ScoringRules{
				TierCount:           5,
				TierPoints:          []int{10, 25, 50, 75, 100},
				DepthMetresPerPoint: 10,
				PromptsPerRound:     7,
				InvalidAnswerPoints: 0,
				TimeoutPoints:       0,
			},
			RoundState: bundle.RoundState{
				RoundID:           "r1",
				TimerLimitSeconds: 25.0,
				TotalPoints:       175,
				TotalDepthMetres:  1750,
				Prompts: []bundle.RoundPromptItem{
					{
						PromptID:             "p1",
						DecisionTimestampUTC: "2026-12-05T10:00:05Z",
						Evaluation: &bundle.EvaluationDetail{
							Accepted:    true,
							Tier:        5,
							Points:      100,
							DepthMetres: 1000,
						},
					},
					{
						PromptID:             "p2",
						DecisionTimestampUTC: "2026-12-05T10:00:25Z",
						Evaluation: &bundle.EvaluationDetail{
							Accepted:    true,
							Tier:        4,
							Points:      75,
							DepthMetres: 750,
						},
					},
					{
						PromptID:             "p3",
						DecisionTimestampUTC: "2026-12-05T10:00:50Z",
						Evaluation: &bundle.EvaluationDetail{
							TimedOut:    true,
							Accepted:    false,
							Tier:        0,
							Points:      0,
							DepthMetres: 0,
						},
					},
				},
			},
		},
	}
	metrics, code, err := AuditRoundReplayConsistency(b)
	if err != nil {
		t.Fatalf("expected clean pass, got %s: %v", code, err)
	}
	if metrics.TotalDepth != 1750 || metrics.TimedOutCount != 1 {
		t.Fatalf("unexpected metrics: %+v", metrics)
	}

	b.RoundReplay.RoundState.Prompts[2].Evaluation.Points = 50
	_, code, err = AuditRoundReplayConsistency(b)
	if err == nil || code != "TIMEOUT_SCORE_VIOLATION" {
		t.Fatalf("expected TIMEOUT_SCORE_VIOLATION, got %s: %v", code, err)
	}
}
