package rrfaudit

import (
	"fmt"
	"math"

	"github.com/Aneesh495/rare-signal/verifier/internal/bundle"
)

type RetrievalAuditSummary struct {
	SamplesChecked     int
	UniqueCandidates   int
	RecommendedMatched int
}

// VerifyCandidateUniquenessAndOrder enforces per-prompt canonical deduplication
// and verifies finite expected points and recommended candidate membership.
func VerifyCandidateUniquenessAndOrder(b *bundle.Bundle) (RetrievalAuditSummary, string, error) {
	summary := RetrievalAuditSummary{}
	for _, s := range b.Ranked.Samples {
		summary.SamplesChecked++
		seen := make(map[string]struct{}, len(s.Response.Candidates))
		for _, c := range s.Response.Candidates {
			if _, dup := seen[c.CanonicalID]; dup {
				return summary, "DUPLICATE_CANDIDATE_ID", fmt.Errorf(
					"sample %s contains duplicate canonical_id %s in candidates",
					s.PromptID, c.CanonicalID,
				)
			}
			seen[c.CanonicalID] = struct{}{}
			summary.UniqueCandidates++

			if math.IsNaN(c.ExpectedPoints) || math.IsInf(c.ExpectedPoints, 0) || c.ExpectedPoints < -100.0 {
				return summary, "NON_FINITE_UTILITY", fmt.Errorf(
					"sample %s candidate %s has invalid expected_points=%v",
					s.PromptID, c.CanonicalID, c.ExpectedPoints,
				)
			}
			if c.ExpectedDepthMetres < 0 {
				return summary, "NEGATIVE_EXPECTED_DEPTH", fmt.Errorf(
					"sample %s candidate %s has negative expected_depth_metres=%d",
					s.PromptID, c.CanonicalID, c.ExpectedDepthMetres,
				)
			}
		}
		if s.Response.RecommendedAnswer != nil && len(seen) > 0 {
			recID := s.Response.RecommendedAnswer.CanonicalID
			if _, ok := seen[recID]; !ok {
				return summary, "RECOMMENDED_NOT_IN_CANDIDATES", fmt.Errorf(
					"sample %s recommended_answer %s absent from candidate list",
					s.PromptID, recID,
				)
			}
			summary.RecommendedMatched++
		}
	}
	return summary, "", nil
}
