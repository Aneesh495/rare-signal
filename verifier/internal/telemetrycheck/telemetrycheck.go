package telemetrycheck

import (
	"fmt"

	"github.com/Aneesh495/rare-signal/verifier/internal/bundle"
)

// VerifyTimingBudgets audits per-prompt ranking latency bounds and cache invariant sanity.
func VerifyTimingBudgets(b *bundle.Bundle) (string, error) {
	for _, smp := range b.Ranked.Samples {
		if smp.Response.ElapsedMs < 0 {
			return "NEGATIVE_ELAPSED_LATENCY", fmt.Errorf(
				"prompt %s recorded negative elapsed_ms=%.4f", smp.PromptID, smp.Response.ElapsedMs)
		}
		if smp.Response.ElapsedMs > 25000.0 {
			return "TIMER_BUDGET_BLOWUP", fmt.Errorf(
				"prompt %s elapsed_ms=%.2f exceeded 25s hard Krillion round ceiling",
				smp.PromptID, smp.Response.ElapsedMs)
		}
	}
	for _, m := range b.RarityEval.ModelSummaries {
		if m.AcceptanceECE < 0 || m.AcceptanceECE > 1.0 {
			return "INVALID_ECE_RANGE", fmt.Errorf(
				"model %s reported out-of-range ECE=%.4f", m.ModelName, m.AcceptanceECE)
		}
		if m.ValidityPrecision < 0 || m.ValidityPrecision > 1.0 {
			return "INVALID_PRECISION_RANGE", fmt.Errorf(
				"model %s reported out-of-range precision=%.4f", m.ModelName, m.ValidityPrecision)
		}
	}
	return "", nil
}
