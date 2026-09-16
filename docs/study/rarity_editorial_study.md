# Rare Signal Empirical Study: Coverage, Rarity Priors, Editorial Uncertainty, and Transfer

## 1. Corpus Coverage and Split Isolation
- Total verified canonical entities: 652
- Total independently annotated prompt instances: 1013
- Distinct categories covered: 12 (Architecture & Landmarks, Astronomy & Space, Biology & Nature, Computing & Mathematics, Food & Culinary, Geography, History & Antiquity, Language & Linguistics, Literature & Mythology, Music & Arts, Science & Chemistry, Sports & Games)
- Split distribution (grouped by paraphrase family): {'train': 620, 'val': 154, 'test': 145, 'untouched_holdout': 94}
- Cross-split paraphrase family leaks: 0
- Zero-valid-answer (unknown challenge) prompts: 14
- Multilingual challenge prompts: 45
- Ambiguous multi-type challenge prompts: 83

## 2. Category Rarity Priors
| Category | Entities | Mean Familiarity | Mean Zipf | Mean Editorial Memorability |
|---|---:|---:|---:|---:|
| Architecture & Landmarks | 14 | 0.496 | 3.506 | 0.694 |
| Astronomy & Space | 59 | 0.531 | 3.712 | 0.640 |
| Biology & Nature | 48 | 0.476 | 3.443 | 0.728 |
| Computing & Mathematics | 16 | 0.537 | 3.679 | 0.693 |
| Food & Culinary | 12 | 0.516 | 3.493 | 0.667 |
| Geography | 250 | 0.608 | 3.956 | 0.542 |
| History & Antiquity | 30 | 0.612 | 3.789 | 0.638 |
| Language & Linguistics | 15 | 0.488 | 3.506 | 0.731 |
| Literature & Mythology | 35 | 0.613 | 3.803 | 0.583 |
| Music & Arts | 28 | 0.578 | 3.716 | 0.637 |
| Science & Chemistry | 132 | 0.468 | 3.565 | 0.675 |
| Sports & Games | 13 | 0.518 | 3.598 | 0.702 |

## 3. Retrieval Benchmark Summary
- Prompts benchmarked: 60
- Recall@5: 0.9667
- Recall@20: 0.9667
- Mean Reciprocal Rank (MRR): 0.9917
- Uncached latency p50 / p95: 2.70 ms / 3.75 ms
- Cached latency p50 / p95: 0.004 ms / 0.007 ms (speedup 712.68x)
- Tight-budget (1 ms) anytime Recall@20: 0.9431

## 4. Inter-Annotator Agreement and Editorial Uncertainty
- Evaluated prompt-candidate pairs: 6956
- Acceptance exact agreement: 0.9553
- Acceptance Fleiss' kappa: 0.0620
- Tier within-1 agreement: 0.9621
- Tier ordinal Krippendorff's alpha: 0.9171
- Mean tier judgment entropy: 0.4046 bits

## 5. Model Comparison on Untouched Holdout and Test Splits
| Model | Mean Realized Pts | Mean Expected Pts | Validity Precision | Top Recall@1 | Top Recall@3 | Top Recall@5 | Acceptance ECE | Brier | Ordinal RPS | 90% CI Cov | Unknown Acc |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| raw_frequency | 93.91 | 49.03 | 0.974 | 0.833 | 0.974 | 1.000 | 0.2533 | 0.0883 | 0.1572 | 0.000 | 1.000 |
| popularity | 75.96 | 48.10 | 0.795 | 0.590 | 0.744 | 0.744 | 0.2723 | 0.0942 | 0.0996 | 0.000 | 0.825 |
| valid_first | 56.73 | 51.09 | 1.000 | 0.487 | 0.628 | 0.679 | 0.0574 | 0.0135 | 0.2424 | 0.000 | 1.000 |
| curated_heuristics | 95.19 | 57.30 | 0.974 | 0.885 | 1.000 | 1.000 | 0.0484 | 0.0118 | 0.1258 | 0.000 | 1.000 |
| eb_hierarchical | 90.06 | 63.04 | 0.974 | 0.756 | 0.962 | 0.987 | 0.0731 | 0.0163 | 0.1172 | 0.000 | 1.000 |
| ordinal_hierarchical | 94.23 | 69.44 | 0.974 | 0.846 | 1.000 | 1.000 | 0.0109 | 0.0095 | 0.0982 | 0.000 | 1.000 |
| calibrated_joint | 96.15 | 72.35 | 0.974 | 0.923 | 1.000 | 1.000 | 0.0113 | 0.0095 | 0.0879 | 0.000 | 1.000 |

## 6. Three-Seed Stability (Seeds 101, 202, 303)
| Learned Model | Realized Score (Mean +/- SD) | Top Recall@3 (Mean +/- SD) | Mean ECE | Mean Ordinal RPS |
|---|---|---|---|---|
| eb_hierarchical | 90.17 +/- 0.404 | 0.9572 +/- 0.0060 | 0.0732 | 0.1172 |
| ordinal_hierarchical | 94.23 +/- 0.000 | 1.0000 +/- 0.0000 | 0.0109 | 0.0983 |
| calibrated_joint | 96.15 +/- 0.000 | 1.0000 +/- 0.0000 | 0.0113 | 0.0879 |

## 7. Zero-Shot Topic Holdout Transfer (Astronomy & Space, Food & Culinary)
| Model | Holdout Realized Pts | Holdout Validity Precision | Holdout Top Recall@3 | Holdout ECE |
|---|---:|---:|---:|---:|
| popularity | 86.25 | 0.875 | 0.850 | 0.3005 |
| curated_heuristics | 94.25 | 1.000 | 0.975 | 0.0576 |
| calibrated_joint | 94.25 | 1.000 | 0.975 | 0.0069 |

## 8. Miss Cases Where Lower Estimated Popularity Did Not Yield Top Tier
Naive inverse-frequency and inverse-popularity heuristics systematically misrank obscure low-memorability items above clever, curated Tier 5 answers:

- **Nommer un pays qui se termine par ea** (Geography): Popularity picked `Equatorial Guinea` (familiarity=0.28, memorability=0.74, Tier 4) instead of top editorial `Eritrea` (familiarity=0.34, memorability=0.73).
- **Which country begins with the letter M?** (Geography): Popularity picked `Micronesia` (familiarity=0.27, memorability=0.80, Tier 4) instead of top editorial `Marshall Islands` (familiarity=0.28, memorability=0.82).
- **Name a country starting with T** (Geography): Popularity picked `Timor-Leste` (familiarity=0.22, memorability=0.89, Tier 4) instead of top editorial `Tuvalu` (familiarity=0.25, memorability=0.90).
- **Which country begins with the letter T?** (Geography): Popularity picked `Timor-Leste` (familiarity=0.22, memorability=0.89, Tier 4) instead of top editorial `Tuvalu` (familiarity=0.25, memorability=0.90).
- **Name a currency in Asia** (Geography): Popularity picked `Ngultrum` (familiarity=0.10, memorability=0.95, Tier 4) instead of top editorial `Tugrik` (familiarity=0.14, memorability=0.94).
- **Give an obscure currency from Asia** (Geography): Popularity picked `Ngultrum` (familiarity=0.10, memorability=0.95, Tier 4) instead of top editorial `Tugrik` (familiarity=0.14, memorability=0.94).
- **Identify a currency in Asia** (Geography): Popularity picked `Ngultrum` (familiarity=0.10, memorability=0.95, Tier 4) instead of top editorial `Tugrik` (familiarity=0.14, memorability=0.94).
- **Name a currency or city in Asia** (Geography): Popularity picked `Ngultrum` (familiarity=0.10, memorability=0.95, Tier 4) instead of top editorial `Tugrik` (familiarity=0.14, memorability=0.94).

## 9. Scope Boundary: Local Game vs External Observations
- All scores above reflect the Rare Signal offline research benchmark and local rule family.
- Official external `krillion.io` accuracy remains explicitly `unverified` whenever no representative external ground-truth sample is supplied.
