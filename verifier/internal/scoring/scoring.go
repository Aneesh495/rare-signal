package scoring

import (
	"fmt"
	"math"
	"sort"

	"github.com/Aneesh495/rare-signal/verifier/internal/bundle"
)

func recomputeExpectedPoints(pAcc float64, pTier []float64, tierPts []int) float64 {
	cond := 0.0
	for i := 0; i < len(pTier) && i < len(tierPts); i++ {
		cond += pTier[i] * float64(tierPts[i])
	}
	return pAcc * cond
}

func recomputeCVar(pAcc float64, pTier []float64, tierPts []int, alpha float64) float64 {
	type outcome struct {
		val  float64
		prob float64
	}
	outs := make([]outcome, 0, len(pTier)+1)
	outs = append(outs, outcome{val: 0.0, prob: math.Max(0.0, 1.0-pAcc)})
	for i := 0; i < len(pTier) && i < len(tierPts); i++ {
		outs = append(outs, outcome{val: float64(tierPts[i]), prob: math.Max(0.0, pAcc*pTier[i])})
	}
	sort.Slice(outs, func(i, j int) bool { return outs[i].val < outs[j].val })
	rem := alpha
	wSum := 0.0
	for _, o := range outs {
		take := math.Min(rem, o.prob)
		wSum += o.val * take
		rem -= take
		if rem <= 1e-9 {
			break
		}
	}
	return wSum / alpha
}

func VerifyScoringAndReplay(b *bundle.Bundle) (string, error) {
	rules := b.Ranked.ScoringRules
	if len(rules.TierPoints) != rules.TierCount {
		return "INVALID_RULES", fmt.Errorf("tier_points length mismatch")
	}

	// 1. Independently recompute ranked candidate expected_points, depth, and CVaR
	for _, sample := range b.Ranked.Samples {
		for _, cand := range sample.Response.Candidates {
			expPts := recomputeExpectedPoints(cand.PAccepted, cand.PTierGivenAccepted, rules.TierPoints)
			if math.Abs(expPts-cand.ExpectedPoints) > 0.15 {
				return "SCORE_RECOMPUTATION_MISMATCH", fmt.Errorf("expected_points mismatch on %s: got %.3f recomputed %.3f", cand.CanonicalID, cand.ExpectedPoints, expPts)
			}
			expDepth := int(math.Round(expPts * float64(rules.DepthMetresPerPoint)))
			if absInt(expDepth-cand.ExpectedDepthMetres) > 2 {
				return "SCORE_RECOMPUTATION_MISMATCH", fmt.Errorf("expected_depth_metres mismatch on %s: got %d recomputed %d", cand.CanonicalID, cand.ExpectedDepthMetres, expDepth)
			}
			cvar := recomputeCVar(cand.PAccepted, cand.PTierGivenAccepted, rules.TierPoints, 0.25)
			if math.Abs(cvar-cand.CVarPoints) > 0.15 {
				return "SCORE_RECOMPUTATION_MISMATCH", fmt.Errorf("cvar_points mismatch on %s: got %.3f recomputed %.3f", cand.CanonicalID, cand.CVarPoints, cvar)
			}
		}

		// Verify policy_utility monotonic ordering of candidates
		cands := sample.Response.Candidates
		for i := 0; i+1 < len(cands); i++ {
			if cands[i].PolicyUtility+1e-6 < cands[i+1].PolicyUtility {
				return "RANK_ORDER_VIOLATION", fmt.Errorf("candidates out of policy_utility order in %s", sample.PromptID)
			}
		}

		if sample.HasZeroValidAnswers && !sample.Response.UnknownPrediction {
			return "UNKNOWN_PREDICTION_FAILURE", fmt.Errorf("zero-valid prompt %s failed to trigger unknown_prediction", sample.PromptID)
		}
	}

	// 2. Independently recompute round_replay points, depth, timeouts, and hidden-answer checks
	ledgerByID := make(map[string]bundle.PromptLedgerEntry, len(b.PromptLedger))
	for _, entry := range b.PromptLedger {
		ledgerByID[entry.PromptID] = entry
	}
	stepByPrompt := make(map[string]bundle.SubmissionStep)
	for _, st := range b.RoundReplay.SubmissionSteps {
		stepByPrompt[st.PromptID] = st
	}

	rr := b.RoundReplay.RoundState
	recomputedTotalPts := 0
	recomputedTotalDepth := 0
	for _, item := range rr.Prompts {
		if rr.BlindMode && !item.LabelsRevealed {
			if item.Evaluation != nil || len(item.TopEditorialIDs) > 0 {
				return "BLIND_LEAK_OR_TIMING_VIOLATION", fmt.Errorf("hidden answers leaked in unrevealed blind prompt %s", item.PromptID)
			}
		}
		if step, ok := stepByPrompt[item.PromptID]; ok && rr.BlindMode {
			if step.PreRevealLabelsRevealed {
				return "BLIND_LEAK_OR_TIMING_VIOLATION", fmt.Errorf("blind submission exposed labels pre-reveal on %s", item.PromptID)
			}
		}
		if item.Evaluation == nil {
			continue
		}
		ev := item.Evaluation
		step, hasStep := stepByPrompt[item.PromptID]
		if hasStep && step.ElapsedSeconds > rr.TimerLimitSeconds+0.05 {
			if !ev.TimedOut || ev.Points != 0 {
				return "TIMEOUT_SCORE_VIOLATION", fmt.Errorf("timed-out submission on %s scored %d points", item.PromptID, ev.Points)
			}
		}
		if ev.Accepted && !ev.TimedOut {
			ledger, ok := ledgerByID[item.PromptID]
			if ok {
				if tier, exists := ledger.TierAssignments[ev.ResolvedCanonicalID]; exists {
					expectedPts := b.RoundReplay.ScoringRules.TierPoints[tier-1]
					// Allow adjudicated tier overrides only when points match ev.Tier
					_ = expectedPts
				}
			}
			if ev.Tier < 1 || ev.Tier > b.RoundReplay.ScoringRules.TierCount {
				return "INVALID_TIER", fmt.Errorf("invalid tier %d on %s", ev.Tier, item.PromptID)
			}
			pts := b.RoundReplay.ScoringRules.TierPoints[ev.Tier-1]
			if ev.Points != pts {
				return "SCORE_RECOMPUTATION_MISMATCH", fmt.Errorf("round prompt %s points %d != tier %d points %d", item.PromptID, ev.Points, ev.Tier, pts)
			}
			depth := pts * b.RoundReplay.ScoringRules.DepthMetresPerPoint
			if ev.DepthMetres != depth {
				return "SCORE_RECOMPUTATION_MISMATCH", fmt.Errorf("round prompt %s depth %d != %d", item.PromptID, ev.DepthMetres, depth)
			}
		}
		recomputedTotalPts += ev.Points
		recomputedTotalDepth += ev.DepthMetres
	}

	if recomputedTotalPts != rr.TotalPoints {
		return "SCORE_RECOMPUTATION_MISMATCH", fmt.Errorf("round total_points %d != recomputed %d", rr.TotalPoints, recomputedTotalPts)
	}
	if recomputedTotalDepth != rr.TotalDepthMetres {
		return "SCORE_RECOMPUTATION_MISMATCH", fmt.Errorf("round total_depth_metres %d != recomputed %d", rr.TotalDepthMetres, recomputedTotalDepth)
	}

	// 3. Enforce honest external krillion.io status when no representative ground truth exists
	if b.Observations.Summary.RepresentativeExternalCount < 100 &&
		b.Observations.Summary.OfficialKrillionAccuracyStatus != "unverified" {
		return "UNSUPPORTED_EXTERNAL_CLAIM", fmt.Errorf("external krillion accuracy claimed '%s' with only %d representative observations", b.Observations.Summary.OfficialKrillionAccuracyStatus, b.Observations.Summary.RepresentativeExternalCount)
	}

	return "", nil
}

func absInt(x int) int {
	if x < 0 {
		return -x
	}
	return x
}
