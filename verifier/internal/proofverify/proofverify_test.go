package proofverify

import (
	"testing"

	"github.com/Aneesh495/rare-signal/verifier/internal/bundle"
)

func TestVerifyEvidenceEpistemicTags(t *testing.T) {
	b := &bundle.Bundle{
		Ranked: bundle.RankedRecommendationsFile{
			Samples: []bundle.RankedSample{
				{
					PromptID: "p1",
					Response: bundle.PolicyResponse{
						Candidates: []bundle.CandidateEstimate{
							{
								CanonicalID:     "country:nauru",
								EpistemicStatus: "CONDITIONAL_ESTIMATE",
								EvidenceFor: []bundle.EvidenceItem{
									{
										RuleID:          "type_match",
										Direction:       "for",
										Summary:         "Entity matches required country type",
										EpistemicStatus: "EXACT_PROOF",
									},
								},
							},
						},
					},
				},
			},
		},
	}
	checked, code, err := VerifyEvidenceEpistemicTags(b)
	if err != nil {
		t.Fatalf("expected pass, got %s: %v", code, err)
	}
	if checked != 1 {
		t.Fatalf("expected 1 evidence item checked, got %d", checked)
	}
}
