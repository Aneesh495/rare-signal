package timing

import (
	"fmt"
	"time"

	"github.com/Aneesh495/rare-signal/verifier/internal/bundle"
)

func VerifyBlindTimingAndLatencies(b *bundle.Bundle) (string, error) {
	for _, item := range b.RoundReplay.RoundState.Prompts {
		if item.DecisionTimestampUTC == "" {
			return "MISSING_DECISION_TIMESTAMP", fmt.Errorf("prompt %s missing decision_timestamp_utc", item.PromptID)
		}
		decTS, err := time.Parse(time.RFC3339, item.DecisionTimestampUTC)
		if err != nil {
			return "INVALID_TIMESTAMP", fmt.Errorf("invalid decision_timestamp_utc on %s: %w", item.PromptID, err)
		}
		if item.LabelsRevealed && item.RevealTimestampUTC != "" {
			revTS, err := time.Parse(time.RFC3339, item.RevealTimestampUTC)
			if err != nil {
				return "INVALID_TIMESTAMP", fmt.Errorf("invalid reveal_timestamp_utc on %s: %w", item.PromptID, err)
			}
			if revTS.Before(decTS) {
				return "BLIND_LEAK_OR_TIMING_VIOLATION", fmt.Errorf("reveal_timestamp_utc (%s) precedes decision_timestamp_utc (%s) on %s", item.RevealTimestampUTC, item.DecisionTimestampUTC, item.PromptID)
			}
		}
	}

	for _, sample := range b.Ranked.Samples {
		if sample.Response.ElapsedMs < 0 {
			return "NEGATIVE_LATENCY", fmt.Errorf("negative elapsed_ms on %s", sample.PromptID)
		}
	}
	return "", nil
}
