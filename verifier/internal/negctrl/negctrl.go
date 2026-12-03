package negctrl

import (
	"bytes"
	"encoding/json"
	"fmt"
	"io"
	"os"
	"path/filepath"

	"github.com/Aneesh495/rare-signal/verifier/internal/manifest"
	"github.com/Aneesh495/rare-signal/verifier/internal/report"
)

type NegativeControlOutcome struct {
	Name               string `json:"name"`
	ExpectedCode       string `json:"expected_code"`
	ObservedCode       string `json:"observed_code"`
	RejectedAsExpected bool   `json:"rejected_as_expected"`
	Detail             string `json:"detail"`
}

type NegativeControlsSummary struct {
	AllPassed bool                     `json:"all_passed"`
	Total     int                      `json:"total"`
	Controls  []NegativeControlOutcome `json:"controls"`
}

func copyDir(src, dst string) error {
	return filepath.Walk(src, func(path string, info os.FileInfo, err error) error {
		if err != nil {
			return err
		}
		rel, err := filepath.Rel(src, path)
		if err != nil {
			return err
		}
		target := filepath.Join(dst, rel)
		if info.IsDir() {
			return os.MkdirAll(target, 0755)
		}
		in, err := os.Open(path)
		if err != nil {
			return err
		}
		defer in.Close()
		out, err := os.Create(target)
		if err != nil {
			return err
		}
		defer out.Close()
		_, err = io.Copy(out, in)
		return err
	})
}

func mutateJSONFile(path string, mutator func(any) any) error {
	raw, err := os.ReadFile(path)
	if err != nil {
		return err
	}
	var obj any
	if err := json.Unmarshal(raw, &obj); err != nil {
		return err
	}
	updated := mutator(obj)
	out, err := json.MarshalIndent(updated, "", "  ")
	if err != nil {
		return err
	}
	return os.WriteFile(path, append(out, '\n'), 0644)
}

func RunNegativeControls(validBundleDir string) (NegativeControlsSummary, error) {
	type controlSpec struct {
		name         string
		expectedCode string
		rehash       bool
		mutate       func(dir string) error
	}

	specs := []controlSpec{
		{
			name:         "nc1_leaked_split_family",
			expectedCode: "SPLIT_LEAKAGE",
			rehash:       true,
			mutate: func(dir string) error {
				return mutateJSONFile(filepath.Join(dir, "prompt_ledger.json"), func(v any) any {
					arr := v.([]any)
					// Mutate a train entry to share family_id with a test entry
					var testFam string
					for _, item := range arr {
						m := item.(map[string]any)
						if m["split"] == "test" {
							testFam = m["family_id"].(string)
							break
						}
					}
					for _, item := range arr {
						m := item.(map[string]any)
						if m["split"] == "train" {
							m["family_id"] = testFam
							break
						}
					}
					return arr
				})
			},
		},
		{
			name:         "nc2_alias_double_count",
			expectedCode: "ALIAS_DOUBLE_COUNT",
			rehash:       true,
			mutate: func(dir string) error {
				return mutateJSONFile(filepath.Join(dir, "ranked_recommendations.json"), func(v any) any {
					root := v.(map[string]any)
					samples := root["samples"].([]any)
					for _, s := range samples {
						sm := s.(map[string]any)
						resp := sm["response"].(map[string]any)
						cands := resp["candidates"].([]any)
						if len(cands) >= 2 {
							c0 := cands[0].(map[string]any)
							c1 := cands[1].(map[string]any)
							c1["canonical_id"] = c0["canonical_id"]
							break
						}
					}
					return root
				})
			},
		},
		{
			name:         "nc3_score_tampering",
			expectedCode: "SCORE_RECOMPUTATION_MISMATCH",
			rehash:       true,
			mutate: func(dir string) error {
				return mutateJSONFile(filepath.Join(dir, "round_replay.json"), func(v any) any {
					root := v.(map[string]any)
					rs := root["round_state"].(map[string]any)
					rs["total_points"] = 9999
					return root
				})
			},
		},
		{
			name:         "nc4_blind_hidden_answer_leak",
			expectedCode: "BLIND_LEAK_OR_TIMING_VIOLATION",
			rehash:       true,
			mutate: func(dir string) error {
				return mutateJSONFile(filepath.Join(dir, "round_replay.json"), func(v any) any {
					root := v.(map[string]any)
					rs := root["round_state"].(map[string]any)
					rs["blind_mode"] = true
					prompts := rs["prompts"].([]any)
					p0 := prompts[0].(map[string]any)
					// Mark labels unrevealed while keeping evaluation & top_editorial_ids exposed
					p0["labels_revealed"] = false
					return root
				})
			},
		},
		{
			name:         "nc5_unsupported_confidence",
			expectedCode: "UNSUPPORTED_CONFIDENCE",
			rehash:       true,
			mutate: func(dir string) error {
				return mutateJSONFile(filepath.Join(dir, "ranked_recommendations.json"), func(v any) any {
					root := v.(map[string]any)
					samples := root["samples"].([]any)
					for _, s := range samples {
						sm := s.(map[string]any)
						resp := sm["response"].(map[string]any)
						cands := resp["candidates"].([]any)
						for _, c := range cands {
							cm := c.(map[string]any)
							evAg := cm["evidence_against"].([]any)
							if len(evAg) > 0 {
								cm["p_accepted"] = 0.99
								return root
							}
						}
						if len(cands) > 0 {
							cm := cands[0].(map[string]any)
							cm["evidence_against"] = []any{
								map[string]any{
									"rule_id":          "injected:conflict",
									"direction":        "against",
									"summary":          "Conflicting evidence injected",
									"epistemic_status": "exact_proof",
								},
							}
							cm["p_accepted"] = 0.99
							return root
						}
					}
					return root
				})
			},
		},
		{
			name:         "nc6_corrupt_manifest_hash",
			expectedCode: "MANIFEST_HASH_MISMATCH",
			rehash:       false,
			mutate: func(dir string) error {
				p := filepath.Join(dir, "corpus_report.json")
				raw, err := os.ReadFile(p)
				if err != nil {
					return err
				}
				// Replace one digit in-place so byte size stays identical and SHA-256 catches tamper
				tampered := bytes.Replace(raw, []byte(`"passed": true`), []byte(`"passed":true `), 1)
				if bytes.Equal(raw, tampered) {
					tampered = bytes.Replace(raw, []byte("652"), []byte("653"), 1)
				}
				return os.WriteFile(p, tampered, 0644)
			},
		},
		{
			name:         "nc7_missing_manifested_entry",
			expectedCode: "MISSING_FILE",
			rehash:       false,
			mutate: func(dir string) error {
				return os.Remove(filepath.Join(dir, "retrieval_bench.json"))
			},
		},
		{
			name:         "nc8_adjudication_role_escalation",
			expectedCode: "ADJUDICATION_ROLE_VIOLATION",
			rehash:       true,
			mutate: func(dir string) error {
				return mutateJSONFile(filepath.Join(dir, "round_replay.json"), func(v any) any {
					root := v.(map[string]any)
					evs := root["adjudication_events"].([]any)
					if len(evs) > 0 {
						e0 := evs[0].(map[string]any)
						e0["actor_role"] = "auditor"
						e0["action"] = "override_tier"
					}
					return root
				})
			},
		},
		{
			name:         "nc9_timeout_zero_score_tamper",
			expectedCode: "TIMEOUT_SCORE_VIOLATION",
			rehash:       true,
			mutate: func(dir string) error {
				return mutateJSONFile(filepath.Join(dir, "round_replay.json"), func(v any) any {
					root := v.(map[string]any)
					rs := root["round_state"].(map[string]any)
					prompts := rs["prompts"].([]any)
					last := prompts[len(prompts)-1].(map[string]any)
					ev := last["evaluation"].(map[string]any)
					ev["timed_out"] = false
					ev["points"] = 50
					ev["depth_metres"] = 500
					rs["total_points"] = int(rs["total_points"].(float64)) + 50
					rs["total_depth_metres"] = int(rs["total_depth_metres"].(float64)) + 500
					return root
				})
			},
		},
		{
			name:         "nc10_unqualified_homonym_surface",
			expectedCode: "UNQUALIFIED_HOMONYM_SURFACE",
			rehash:       true,
			mutate: func(dir string) error {
				return mutateJSONFile(filepath.Join(dir, "ranked_recommendations.json"), func(v any) any {
					root := v.(map[string]any)
					smps := root["samples"].([]any)
					var firstCID string
					mutated := 0
					for _, item := range smps {
						resp := item.(map[string]any)["response"].(map[string]any)
						cands := resp["candidates"].([]any)
						if len(cands) > 0 {
							c0 := cands[0].(map[string]any)
							cid := c0["canonical_id"].(string)
							if firstCID == "" {
								firstCID = cid
								c0["exact_answer_string"] = "Mercury"
								mutated++
							} else if cid != firstCID {
								c0["exact_answer_string"] = "Mercury"
								mutated++
								break
							}
						}
					}
					_ = mutated
					return root
				})
			},
		},
		{
			name:         "nc11_unverified_krillion_claim",
			expectedCode: "UNSUPPORTED_EXTERNAL_CLAIM",
			rehash:       true,
			mutate: func(dir string) error {
				return mutateJSONFile(filepath.Join(dir, "observations_report.json"), func(v any) any {
					root := v.(map[string]any)
					summary := root["summary"].(map[string]any)
					summary["representative_external_count"] = 2
					summary["official_krillion_accuracy_status"] = "verified"
					return root
				})
			},
		},
		{
			name:         "nc12_utility_ranking_inversion",
			expectedCode: "RANK_ORDER_VIOLATION",
			rehash:       true,
			mutate: func(dir string) error {
				return mutateJSONFile(filepath.Join(dir, "ranked_recommendations.json"), func(v any) any {
					root := v.(map[string]any)
					smps := root["samples"].([]any)
					for _, item := range smps {
						resp := item.(map[string]any)["response"].(map[string]any)
						cands := resp["candidates"].([]any)
						if len(cands) >= 2 {
							c0 := cands[0].(map[string]any)
							c1 := cands[1].(map[string]any)
							c1["policy_utility"] = c0["policy_utility"].(float64) + 5.0
							break
						}
					}
					return root
				})
			},
		},
		{
			name:         "nc13_timer_budget_blowup",
			expectedCode: "TIMER_BUDGET_BLOWUP",
			rehash:       true,
			mutate: func(dir string) error {
				return mutateJSONFile(filepath.Join(dir, "ranked_recommendations.json"), func(v any) any {
					root := v.(map[string]any)
					smps := root["samples"].([]any)
					if len(smps) > 0 {
						resp := smps[0].(map[string]any)["response"].(map[string]any)
						resp["elapsed_ms"] = 28500.0
					}
					return root
				})
			},
		},
		{
			name:         "nc14_invalid_epistemic_tag",
			expectedCode: "INVALID_CANDIDATE_EPISTEMIC_TAG",
			rehash:       true,
			mutate: func(dir string) error {
				return mutateJSONFile(filepath.Join(dir, "ranked_recommendations.json"), func(v any) any {
					root := v.(map[string]any)
					smps := root["samples"].([]any)
					for _, item := range smps {
						resp := item.(map[string]any)["response"].(map[string]any)
						cands := resp["candidates"].([]any)
						if len(cands) > 0 {
							cands[0].(map[string]any)["epistemic_status"] = "fabricated_guarantee"
							break
						}
					}
					return root
				})
			},
		},
		{
			name:         "nc15_cohort_familiarity_inversion",
			expectedCode: "INVALID_MISS_CASE",
			rehash:       true,
			mutate: func(dir string) error {
				return mutateJSONFile(filepath.Join(dir, "rarity_eval.json"), func(v any) any {
					root := v.(map[string]any)
					mcs := root["miss_cases"].([]any)
					if len(mcs) > 0 {
						mcs[0].(map[string]any)["popularity_pick_familiarity"] = 0.99
					}
					return root
				})
			},
		},
		{
			name:         "nc16_manifest_path_traversal",
			expectedCode: "MANIFEST_PATH_TRAVERSAL",
			rehash:       false,
			mutate: func(dir string) error {
				return mutateJSONFile(filepath.Join(dir, "manifest.json"), func(v any) any {
					root := v.(map[string]any)
					files := root["files"].(map[string]any)
					files["../escape.json"] = map[string]any{
						"sha256": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
						"bytes":  42,
					}
					return root
				})
			},
		},
		{
			name:         "nc17_invalid_prompt_timestamp",
			expectedCode: "INVALID_TIMESTAMP_FORMAT",
			rehash:       true,
			mutate: func(dir string) error {
				return mutateJSONFile(filepath.Join(dir, "prompt_ledger.json"), func(v any) any {
					arr := v.([]any)
					if len(arr) > 0 {
						arr[0].(map[string]any)["created_at_utc"] = "not-an-iso-timestamp"
					}
					return arr
				})
			},
		},
		{
			name:         "nc18_orphan_top_editorial",
			expectedCode: "TOP_EDITORIAL_NOT_IN_EXPECTED",
			rehash:       true,
			mutate: func(dir string) error {
				return mutateJSONFile(filepath.Join(dir, "prompt_ledger.json"), func(v any) any {
					arr := v.([]any)
					if len(arr) > 0 {
						p0 := arr[0].(map[string]any)
						p0["top_editorial_ids"] = []any{"ghost:not_in_expected"}
					}
					return arr
				})
			},
		},
		{
			name:         "nc19_recommended_not_in_candidates",
			expectedCode: "RECOMMENDED_NOT_IN_CANDIDATES",
			rehash:       true,
			mutate: func(dir string) error {
				return mutateJSONFile(filepath.Join(dir, "ranked_recommendations.json"), func(v any) any {
					root := v.(map[string]any)
					smps := root["samples"].([]any)
					for _, item := range smps {
						resp := item.(map[string]any)["response"].(map[string]any)
						rec, ok := resp["recommended_answer"].(map[string]any)
						if ok && rec != nil {
							rec["canonical_id"] = "ghost:not_in_candidates"
							break
						}
					}
					return root
				})
			},
		},
		{
			name:         "nc20_empty_prompt_text",
			expectedCode: "EMPTY_PROMPT_TEXT",
			rehash:       true,
			mutate: func(dir string) error {
				return mutateJSONFile(filepath.Join(dir, "prompt_ledger.json"), func(v any) any {
					arr := v.([]any)
					if len(arr) > 0 {
						arr[0].(map[string]any)["prompt_text"] = "   "
					}
					return arr
				})
			},
		},
	}

	results := make([]NegativeControlOutcome, 0, len(specs))
	allOK := true

	for _, sp := range specs {
		tmpDir, err := os.MkdirTemp("", "rs_negctrl_")
		if err != nil {
			return NegativeControlsSummary{}, err
		}
		if err := copyDir(validBundleDir, tmpDir); err != nil {
			os.RemoveAll(tmpDir)
			return NegativeControlsSummary{}, err
		}
		if err := sp.mutate(tmpDir); err != nil {
			os.RemoveAll(tmpDir)
			return NegativeControlsSummary{}, fmt.Errorf("%s mutate: %w", sp.name, err)
		}
		if sp.rehash {
			if err := manifest.RecomputeAndWriteManifest(tmpDir); err != nil {
				os.RemoveAll(tmpDir)
				return NegativeControlsSummary{}, fmt.Errorf("%s rehash: %w", sp.name, err)
			}
		}

		rep := report.VerifyBundleDir(tmpDir)
		os.RemoveAll(tmpDir)

		matched := !rep.Passed && rep.FailureCode == sp.expectedCode
		if !matched {
			allOK = false
		}
		results = append(results, NegativeControlOutcome{
			Name:               sp.name,
			ExpectedCode:       sp.expectedCode,
			ObservedCode:       rep.FailureCode,
			RejectedAsExpected: matched,
			Detail:             rep.FailureReason,
		})
	}

	return NegativeControlsSummary{
		AllPassed: allOK,
		Total:     len(results),
		Controls:  results,
	}, nil
}
