package timetrial

import (
	"encoding/json"
	"fmt"
	"os"
	"path/filepath"
)

type RetrievalBench struct {
	PromptsBenchmarked   int     `json:"prompts_benchmarked"`
	RecallAt5            float64 `json:"recall_at_5"`
	RecallAt20           float64 `json:"recall_at_20"`
	MeanReciprocalRank   float64 `json:"mean_reciprocal_rank"`
	UncachedP50Ms        float64 `json:"uncached_p50_ms"`
	UncachedP95Ms        float64 `json:"uncached_p95_ms"`
	CachedP50Ms          float64 `json:"cached_p50_ms"`
	CachedP95Ms          float64 `json:"cached_p95_ms"`
	CacheSpeedupRatio    float64 `json:"cache_speedup_ratio"`
	TightBudgetRecall20  float64 `json:"tight_budget_recall_at_20"`
	CacheEntriesAfter    int     `json:"cache_entries_after"`
	CacheBytesAfter      int     `json:"cache_bytes_after"`
}

func VerifyRetrievalBenchmarks(bundleDir string) (string, error) {
	raw, err := os.ReadFile(filepath.Join(bundleDir, "retrieval_bench.json"))
	if err != nil {
		return "CORRUPT_RETRIEVAL_BENCH", err
	}
	var rb RetrievalBench
	if err := json.Unmarshal(raw, &rb); err != nil {
		return "CORRUPT_RETRIEVAL_BENCH", err
	}
	if rb.PromptsBenchmarked < 20 {
		return "INSUFFICIENT_RETRIEVAL_BENCH", fmt.Errorf("only %d prompts benchmarked", rb.PromptsBenchmarked)
	}
	if rb.RecallAt20+1e-6 < rb.RecallAt5 {
		return "RECALL_MONOTONICITY_VIOLATION", fmt.Errorf("recall@20 (%.4f) < recall@5 (%.4f)", rb.RecallAt20, rb.RecallAt5)
	}
	if rb.CachedP50Ms > rb.UncachedP50Ms+0.5 {
		return "CACHE_SPEEDUP_VIOLATION", fmt.Errorf("cached_p50 (%.3f ms) slower than uncached_p50 (%.3f ms)", rb.CachedP50Ms, rb.UncachedP50Ms)
	}
	if rb.CacheBytesAfter > 32*1024*1024 {
		return "CACHE_BOUND_EXCEEDED", fmt.Errorf("cache footprint %d exceeds 32 MiB", rb.CacheBytesAfter)
	}
	return "", nil
}
