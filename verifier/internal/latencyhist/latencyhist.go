package latencyhist

import (
	"fmt"
	"math"
	"sort"

	"github.com/Aneesh495/rare-signal/verifier/internal/bundle"
)

// QuantileSummary captures latency percentiles and the maximum over ranked responses.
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
	sum.SampleCount = n
	sum.P50Ms = percentile(vals, 0.50)
	sum.P95Ms = percentile(vals, 0.95)
	sum.MaxMs = vals[n-1]

	if sum.P95Ms > maxAllowedP95Ms {
		return sum, "LATENCY_P95_SLA_EXCEEDED", fmt.Errorf(
			"recomputed p95 latency=%.2fms exceeded limit %.2fms", sum.P95Ms, maxAllowedP95Ms)
	}
	return sum, "", nil
}

// percentile uses the same linear interpolation as the Python benchmark.
func percentile(sorted []float64, fraction float64) float64 {
	position := fraction * float64(len(sorted)-1)
	lower, upper := int(position), int(math.Ceil(position))
	return sorted[lower] + (position-float64(lower))*(sorted[upper]-sorted[lower])
}
