package proofverify

import (
	"fmt"
	"strings"

	"github.com/Aneesh495/rare-signal/verifier/internal/bundle"
)

var allowedEpistemic = map[string]bool{
	"exact_proof":            true,
	"measured_outcome":       true,
	"conditional_estimate":   true,
	"unknown":                true,
	"empirical_frequency":    true,
	"calibrated_interval":    true,
	"probabilistic_estimate": true,
	"heuristic_prior":        true,
	"unknown_abstain":        true,
}

// VerifyEvidenceEpistemicTags ensures every candidate's evidence item carries an allowed
// epistemic provenance tag and non-empty rule summary.
func VerifyEvidenceEpistemicTags(b *bundle.Bundle) (int, string, error) {
	checked := 0
	for _, smp := range b.Ranked.Samples {
		for _, cand := range smp.Response.Candidates {
			if !allowedEpistemic[strings.ToLower(strings.TrimSpace(cand.EpistemicStatus))] {
				return checked, "INVALID_CANDIDATE_EPISTEMIC_TAG", fmt.Errorf(
					"candidate %s has unknown epistemic_status %q", cand.CanonicalID, cand.EpistemicStatus)
			}
			for _, ev := range append(cand.EvidenceFor, cand.EvidenceAgainst...) {
				checked++
				if !allowedEpistemic[strings.ToLower(strings.TrimSpace(ev.EpistemicStatus))] {
					return checked, "INVALID_EVIDENCE_EPISTEMIC_TAG", fmt.Errorf(
						"candidate %s rule %s has invalid epistemic_status %q",
						cand.CanonicalID, ev.RuleID, ev.EpistemicStatus)
				}
				if strings.TrimSpace(ev.RuleID) == "" || strings.TrimSpace(ev.Summary) == "" {
					return checked, "BLANK_EVIDENCE_ENTRY", fmt.Errorf(
						"candidate %s contains empty evidence rule_id or summary", cand.CanonicalID)
				}
			}
		}
	}
	return checked, "", nil
}
