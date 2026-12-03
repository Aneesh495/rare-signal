package rrfaudit

import (
	"testing"

	"github.com/Aneesh495/rare-signal/verifier/internal/bundle"
)

func TestVerifyCandidateUniquenessDetectsDuplicates(t *testing.T) {
	b := &bundle.Bundle{}
	b.Ranked.Samples = []bundle.RankedSample{
		{
			PromptID: "p1",
			Response: bundle.PolicyResponse{
				Candidates: []bundle.CandidateEstimate{
					{CanonicalID: "c1", ExpectedPoints: 50.0, ExpectedDepthMetres: 1000},
					{CanonicalID: "c1", ExpectedPoints: 40.0, ExpectedDepthMetres: 800},
				},
			},
		},
	}
	_, code, err := VerifyCandidateUniquenessAndOrder(b)
	if err == nil || code != "DUPLICATE_CANDIDATE_ID" {
		t.Fatalf("expected DUPLICATE_CANDIDATE_ID, got code=%s err=%v", code, err)
	}
}

func TestVerifyCandidateUniquenessAcceptsDistinct(t *testing.T) {
	rec := bundle.CandidateEstimate{CanonicalID: "c1", ExpectedPoints: 72.5, ExpectedDepthMetres: 1450}
	b := &bundle.Bundle{}
	b.Ranked.Samples = []bundle.RankedSample{
		{
			PromptID: "p1",
			Response: bundle.PolicyResponse{
				Candidates:        []bundle.CandidateEstimate{rec, {CanonicalID: "c2", ExpectedPoints: 40.0}},
				RecommendedAnswer: &rec,
			},
		},
	}
	res, code, err := VerifyCandidateUniquenessAndOrder(b)
	if err != nil {
		t.Fatalf("unexpected error (%s): %v", code, err)
	}
	if res.RecommendedMatched != 1 || res.UniqueCandidates != 2 {
		t.Fatalf("unexpected summary: %+v", res)
	}
}
