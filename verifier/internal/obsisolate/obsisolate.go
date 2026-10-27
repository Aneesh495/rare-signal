package obsisolate

import (
	"fmt"

	"github.com/Aneesh495/rare-signal/verifier/internal/bundle"
)

// VerifyExternalObservationSeparation enforces the scientific provenance contract:
// local offline game rounds are never conflated with authorized krillion.io observations,
// and official_krillion_accuracy_status must remain "unverified" unless >=30 representative
// external samples exist.
func VerifyExternalObservationSeparation(b *bundle.Bundle) (string, error) {
	sum := b.Observations.Summary
	if sum.RepresentativeExternalCount < 30 && sum.OfficialKrillionAccuracyStatus != "unverified" {
		return "UNVERIFIED_KRILLION_CLAIM", fmt.Errorf(
			"representative_external_count=%d (< 30) requires official_krillion_accuracy_status='unverified', got %q",
			sum.RepresentativeExternalCount, sum.OfficialKrillionAccuracyStatus)
	}
	if sum.LocalGameRounds < 0 || sum.RepresentativeExternalCount < 0 {
		return "INVALID_OBSERVATION_COUNT", fmt.Errorf("negative observation counters detected")
	}
	return "", nil
}
