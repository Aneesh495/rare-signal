package scoring

import (
	"math"
	"testing"
)

func TestRecomputeExpectedPointsAndCVar(t *testing.T) {
	tierPts := []int{10, 25, 50, 75, 100}
	pTier := []float64{0.1, 0.2, 0.3, 0.25, 0.15}
	got := recomputeExpectedPoints(0.8, pTier, tierPts)
	// 0.8 * (1 + 5 + 15 + 18.75 + 15) = 0.8 * 54.75 = 43.8
	if math.Abs(got-43.8) > 1e-6 {
		t.Fatalf("expected 43.8, got %f", got)
	}
	cvar := recomputeCVar(0.8, pTier, tierPts, 0.25)
	// Bottom 0.25 mass: 0.20 at 0 pts + 0.05 at 10 pts -> average = 0.5 / 0.25 = 2.0
	if math.Abs(cvar-2.0) > 1e-6 {
		t.Fatalf("expected CVaR 2.0, got %f", cvar)
	}
}
