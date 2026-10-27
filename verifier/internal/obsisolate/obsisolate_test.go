package obsisolate

import (
	"testing"

	"github.com/Aneesh495/rare-signal/verifier/internal/bundle"
)

func TestVerifyExternalObservationSeparation(t *testing.T) {
	b := &bundle.Bundle{}
	b.Observations.Summary.LocalGameRounds = 12
	b.Observations.Summary.RepresentativeExternalCount = 0
	b.Observations.Summary.OfficialKrillionAccuracyStatus = "unverified"

	if code, err := VerifyExternalObservationSeparation(b); err != nil {
		t.Fatalf("expected pass, got %s: %v", code, err)
	}

	b.Observations.Summary.OfficialKrillionAccuracyStatus = "verified"
	if code, err := VerifyExternalObservationSeparation(b); err == nil || code != "UNVERIFIED_KRILLION_CLAIM" {
		t.Fatalf("expected UNVERIFIED_KRILLION_CLAIM, got %s: %v", code, err)
	}
}
