package latencyhist

import (
	"fmt"
	"sort"

	"github.com/Aneesh495/rare-signal/verifier/internal/bundle"
)

// QuantileSummary captures empirical latency order statistics over ranked responses.
type QuantileSummary struct {
	SampleCount int
	P50Ms       float64
	P95Ms       float64
	MaxMs       float64
}

// ComputeAndVerifyLatencyQuantiles calculates sorted sample quantiles and rejects
// severe SLA outliers exceeding maxAllowedP95Ms.
func ComputeAndVerifyLatencyQuantiles(b *bundle.Bundle, maxAllowedP95Ms float64) (QuantileSummary, string, error) {
	sum := QuantileSummary{}
	n := len(b.Ranked.Samples)
	if n == 0 {
		return sum, "", nil
	}
	vals := make([]float64, n)
	for i, s := range b.Ranked.Samples {
		vals[i] = s.Response.ElapsedMs
	}
	sort.Float64s(vals)
	idx50 := (n - 1) / 2
	idx95 := int(0.95 * float64(n-1))
	sum.SampleCount = n
	sum.P50Ms = vals[idx50]
	sum.P95Ms = vals[idx95]
	sum.MaxMs = vals[n-1]

	if sum.P95Ms > maxAllowedP95Ms {
		return sum, "LATENCY_P95_SLA_EXCEEDED", fmt.Errorf(
			"recomputed p95 latency=%.2fms exceeded limit %.2fms", sum.P95Ms, maxAllowedP95Ms)
	}
	return sum, "", nil
}
