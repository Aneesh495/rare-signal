# Rare Signal Empirical Study: Coverage, Rarity Priors, Editorial Uncertainty, and Transfer

## 1. Corpus Coverage and Split Isolation
- Total verified canonical entities: 2823
- Total independently annotated prompt instances: 1278
- Distinct categories covered: 13 (Architecture & Landmarks, Astronomy & Space, Biology & Nature, Computing & Mathematics, Food & Culinary, Geography, History & Antiquity, History & Government, Language & Linguistics, Literature & Mythology, Music & Arts, Science & Chemistry, Sports & Games)
- Split distribution (grouped by paraphrase family): {'untouched_holdout': 129, 'train': 748, 'val': 194, 'test': 207}
- Cross-split paraphrase family leaks: 0
- Zero-valid-answer (unknown challenge) prompts: 14
- Multilingual challenge prompts: 46
- Ambiguous multi-type challenge prompts: 106

## 2. Category Rarity Priors
| Category | Entities | Mean Familiarity | Mean Zipf | Mean Editorial Memorability |
|---|---:|---:|---:|---:|
| Architecture & Landmarks | 50 | 0.537 | 3.560 | 0.660 |
| Astronomy & Space | 149 | 0.448 | 3.413 | 0.744 |
| Biology & Medicine | 142 | 0.358 | 3.026 | 0.813 |
| Biology & Nature | 162 | 0.393 | 3.211 | 0.809 |
| Computing & Mathematics | 125 | 0.461 | 3.335 | 0.776 |
| Culinary & Everyday | 67 | 0.376 | 3.088 | 0.797 |
| Food & Culinary | 54 | 0.445 | 3.280 | 0.762 |
| Geography | 896 | 0.514 | 3.519 | 0.677 |
| History & Antiquity | 56 | 0.567 | 3.677 | 0.670 |
| History & Politics | 472 | 0.432 | 3.163 | 0.800 |
| Language & Linguistics | 194 | 0.424 | 3.182 | 0.752 |
| Linguistics & Wordplay | 75 | 0.719 | 3.571 | 0.599 |
| Literature & Mythology | 265 | 0.502 | 3.412 | 0.727 |
| Mathematics & Computing | 40 | 0.439 | 3.219 | 0.819 |
| Music & Arts | 258 | 0.438 | 3.236 | 0.785 |
| Science | 128 | 0.344 | 2.991 | 0.857 |
| Science & Chemistry | 414 | 0.426 | 3.293 | 0.755 |
| Sports & Games | 70 | 0.470 | 3.318 | 0.770 |

## 3. Retrieval Benchmark Summary
- Prompts benchmarked: 140
- Recall@5: 0.9921
- Recall@20: 0.9938
- Mean Reciprocal Rank (MRR): 0.9917
- Uncached latency p50 / p95: 3.20 ms / 5.31 ms
- Cached latency p50 / p95: 0.004 ms / 0.007 ms (speedup 795.08x)
- Tight-budget (1 ms) anytime Recall@20: 0.9838

## 4. Inter-Annotator Agreement and Editorial Uncertainty
- Evaluated prompt-candidate pairs: 10780
- Acceptance exact agreement: 0.9422
- Acceptance Fleiss' kappa: 0.0614
- Tier within-1 agreement: 0.9609
- Tier ordinal Krippendorff's alpha: 0.9112
- Mean tier judgment entropy: 0.4081 bits

## 5. Model Comparison on Untouched Holdout and Test Splits
| Model | Mean Realized Pts | Mean Expected Pts | Validity Precision | Top Recall@1 | Top Recall@3 | Top Recall@5 | Acceptance ECE | Brier | Ordinal RPS | 90% CI Cov | Unknown Acc |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| raw_frequency | 92.70 | 53.33 | 0.976 | 0.747 | 0.919 | 0.937 | 0.2308 | 0.0833 | 0.1383 | 0.000 | 0.988 |
| popularity | 83.73 | 57.09 | 0.885 | 0.696 | 0.868 | 0.885 | 0.2557 | 0.0923 | 0.0928 | 0.000 | 0.902 |
| valid_first | 41.19 | 52.36 | 0.985 | 0.238 | 0.506 | 0.648 | 0.0526 | 0.0141 | 0.2570 | 0.000 | 1.000 |
| curated_heuristics | 94.28 | 64.96 | 0.985 | 0.819 | 0.961 | 0.988 | 0.0443 | 0.0143 | 0.0983 | 0.000 | 1.000 |
| eb_hierarchical | 89.95 | 68.19 | 0.994 | 0.702 | 0.913 | 0.958 | 0.0799 | 0.0203 | 0.1021 | 0.000 | 1.000 |
| ordinal_hierarchical | 93.52 | 75.17 | 0.976 | 0.816 | 0.970 | 0.988 | 0.0122 | 0.0124 | 0.0702 | 0.000 | 1.000 |
| calibrated_joint | 93.67 | 76.32 | 0.976 | 0.822 | 0.976 | 0.994 | 0.0118 | 0.0124 | 0.0715 | 0.000 | 1.000 |

## 6. Three-Seed Stability (Seeds 101, 202, 303)
| Learned Model | Realized Score (Mean +/- SD) | Top Recall@3 (Mean +/- SD) | Mean ECE | Mean Ordinal RPS |
|---|---|---|---|---|
| eb_hierarchical | 89.93 +/- 0.217 | 0.9157 +/- 0.0024 | 0.0799 | 0.1021 |
| ordinal_hierarchical | 93.52 +/- 0.000 | 0.9699 +/- 0.0000 | 0.0122 | 0.0702 |
| calibrated_joint | 93.47 +/- 0.141 | 0.9759 +/- 0.0000 | 0.0118 | 0.0716 |

## 7. Zero-Shot Topic Holdout Transfer (Astronomy & Space, Food & Culinary)
| Model | Holdout Realized Pts | Holdout Validity Precision | Holdout Top Recall@3 | Holdout ECE |
|---|---:|---:|---:|---:|
| popularity | 98.75 | 1.000 | 0.975 | 0.2849 |
| curated_heuristics | 98.75 | 1.000 | 0.975 | 0.0571 |
| calibrated_joint | 98.75 | 1.000 | 1.000 | 0.0066 |

## 8. Miss Cases Where Lower Estimated Popularity Did Not Yield Top Tier
Naive inverse-frequency and inverse-popularity heuristics systematically misrank obscure low-memorability items above clever, curated Tier 5 answers:

- **Nommer un pays qui se termine par ia** (Geography): Popularity picked `Micronesia` (familiarity=0.27, memorability=0.80, Tier 4) instead of top editorial `Mauritania` (familiarity=0.29, memorability=0.74).
- **Name a chemical element starting with B** (Science & Chemistry): Popularity picked `Bohrium` (familiarity=0.11, memorability=0.92, Tier 4) instead of top editorial `Berkelium` (familiarity=0.18, memorability=0.88).
- **Which element starts with the letter B?** (Science & Chemistry): Popularity picked `Bohrium` (familiarity=0.11, memorability=0.92, Tier 4) instead of top editorial `Berkelium` (familiarity=0.18, memorability=0.88).
- **Name a chemical element starting with B after 1800** (Science & Chemistry): Popularity picked `Bohrium` (familiarity=0.11, memorability=0.92, Tier 4) instead of top editorial `Berkelium` (familiarity=0.18, memorability=0.88).
- **Give an element beginning with C** (Science & Chemistry): Popularity picked `Copernicium` (familiarity=0.14, memorability=0.91, Tier 4) instead of top editorial `Californium` (familiarity=0.24, memorability=0.87).
- **Name a chemical element starting with C after 1800** (Science & Chemistry): Popularity picked `Copernicium` (familiarity=0.14, memorability=0.91, Tier 4) instead of top editorial `Curium` (familiarity=0.23, memorability=0.86).
- **Name a chemical element with 9 letters** (Science & Chemistry): Popularity picked `Flerovium` (familiarity=0.12, memorability=0.93, Tier 4) instead of top editorial `Oganesson` (familiarity=0.23, memorability=0.95).
- **Give an element of exactly 9 letters** (Science & Chemistry): Popularity picked `Flerovium` (familiarity=0.12, memorability=0.93, Tier 4) instead of top editorial `Oganesson` (familiarity=0.23, memorability=0.95).

## 9. Scope Boundary: Local Game vs External Observations
- All scores above reflect the Rare Signal offline research benchmark and local rule family.
- Official external `krillion.io` accuracy remains explicitly `unverified` whenever no representative external ground-truth sample is supplied.
