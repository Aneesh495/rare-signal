package replay

import (
	"fmt"
	"time"

	"github.com/Aneesh495/rare-signal/verifier/internal/bundle"
)

// ReplayAuditMetrics records deterministic replay counters checked independently of Python.
type ReplayAuditMetrics struct {
	PromptsAudited int
	AcceptedCount  int
	TimedOutCount  int
	TotalPoints    int
	TotalDepth     int
}

// AuditRoundReplayConsistency independently recomputes Krillion point totals, depth bounds,
// tier-to-point lookup fidelity, timeout enforcement, and monotonic prompt commit order.
func AuditRoundReplayConsistency(b *bundle.Bundle) (ReplayAuditMetrics, string, error) {
	rules := b.RoundReplay.ScoringRules
	st := b.RoundReplay.RoundState
	m := ReplayAuditMetrics{}

	if st.TimerLimitSeconds <= 0 {
		return m, "INVALID_TIMER_LIMIT", fmt.Errorf("timer limit must be positive, got %.2f", st.TimerLimitSeconds)
	}
	if len(st.Prompts) > rules.PromptsPerRound && rules.PromptsPerRound > 0 {
		return m, "ROUND_PROMPT_CAP_EXCEEDED", fmt.Errorf("round has %d prompts, cap=%d", len(st.Prompts), rules.PromptsPerRound)
	}

	var prevDecision time.Time
	sumPts := 0
	for idx, item := range st.Prompts {
		m.PromptsAudited++
		if item.DecisionTimestampUTC != "" {
			ts, err := time.Parse(time.RFC3339, item.DecisionTimestampUTC)
			if err == nil {
				if !prevDecision.IsZero() && ts.Before(prevDecision) {
					return m, "NON_MONOTONIC_DECISION_ORDER", fmt.Errorf(
						"prompt[%d] decision %s precedes previous %s",
						idx, ts.Format(time.RFC3339), prevDecision.Format(time.RFC3339))
				}
				prevDecision = ts
			}
		}

		if item.Evaluation == nil {
			continue
		}
		ev := item.Evaluation
		if ev.TimedOut {
			m.TimedOutCount++
			if ev.Points != rules.TimeoutPoints || ev.DepthMetres != 0 {
				return m, "TIMEOUT_SCORE_VIOLATION", fmt.Errorf(
					"prompt %s timed out yet received points=%d depth=%d",
					item.PromptID, ev.Points, ev.DepthMetres)
			}
			continue
		}
		if !ev.Accepted {
			if ev.Points != rules.InvalidAnswerPoints || ev.DepthMetres != 0 {
				return m, "INVALID_ANSWER_NONZERO_SCORE", fmt.Errorf(
					"prompt %s rejected yet received points=%d depth=%d",
					item.PromptID, ev.Points, ev.DepthMetres)
			}
			continue
		}
		m.AcceptedCount++
		if ev.Tier < 1 || ev.Tier > len(rules.TierPoints) {
			return m, "OUT_OF_RANGE_TIER", fmt.Errorf(
				"prompt %s accepted with out-of-range tier %d", item.PromptID, ev.Tier)
		}
		expectedPts := rules.TierPoints[ev.Tier-1]
		if ev.Points != expectedPts {
			return m, "TIER_POINT_MISMATCH", fmt.Errorf(
				"prompt %s tier=%d got points=%d expected=%d",
				item.PromptID, ev.Tier, ev.Points, expectedPts)
		}
		expectedDepth := expectedPts * rules.DepthMetresPerPoint
		if ev.DepthMetres != expectedDepth {
			return m, "PROMPT_DEPTH_MISMATCH", fmt.Errorf(
				"prompt %s depth=%d expected=%d", item.PromptID, ev.DepthMetres, expectedDepth)
		}
		sumPts += expectedPts
	}

	if sumPts != st.TotalPoints {
		return m, "ROUND_POINTS_CONSERVATION", fmt.Errorf(
			"recomputed total points=%d != reported total=%d", sumPts, st.TotalPoints)
	}
	expectedRoundDepth := sumPts * rules.DepthMetresPerPoint
	if expectedRoundDepth > 7000 {
		expectedRoundDepth = 7000
	}
	if st.TotalDepthMetres != expectedRoundDepth {
		return m, "ROUND_DEPTH_CONSERVATION", fmt.Errorf(
			"recomputed round depth=%d != reported=%d", expectedRoundDepth, st.TotalDepthMetres)
	}
	m.TotalPoints = sumPts
	m.TotalDepth = expectedRoundDepth
	return m, "", nil
}
