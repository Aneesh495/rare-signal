package timetrial

import (
	"os"
	"path/filepath"
	"testing"
)

func TestVerifyRetrievalBenchmarks(t *testing.T) {
	dir := t.TempDir()
	okJSON := `{
		"prompts_benchmarked": 45,
		"recall_at_5": 0.72,
		"recall_at_20": 0.91,
		"mean_reciprocal_rank": 0.64,
		"uncached_p50_ms": 8.4,
		"uncached_p95_ms": 22.1,
		"cached_p50_ms": 0.4,
		"cached_p95_ms": 1.2,
		"cache_speedup_ratio": 21.0,
		"tight_budget_recall_at_20": 0.81,
		"cache_entries_after": 45,
		"cache_bytes_after": 102400
	}`
	if err := os.WriteFile(filepath.Join(dir, "retrieval_bench.json"), []byte(okJSON), 0644); err != nil {
		t.Fatal(err)
	}
	if code, err := VerifyRetrievalBenchmarks(dir); err != nil {
		t.Fatalf("expected pass, got %s: %v", code, err)
	}

	badJSON := `{
		"prompts_benchmarked": 45,
		"recall_at_5": 0.92,
		"recall_at_20": 0.71,
		"uncached_p50_ms": 8.4,
		"cached_p50_ms": 0.4,
		"cache_bytes_after": 102400
	}`
	if err := os.WriteFile(filepath.Join(dir, "retrieval_bench.json"), []byte(badJSON), 0644); err != nil {
		t.Fatal(err)
	}
	if code, err := VerifyRetrievalBenchmarks(dir); err == nil || code != "RECALL_MONOTONICITY_VIOLATION" {
		t.Fatalf("expected RECALL_MONOTONICITY_VIOLATION, got %s: %v", code, err)
	}
}
