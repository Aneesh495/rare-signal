# Domain Model and System Architecture Specification

## Core Domain Entities
- `CanonicalEntity`: Immutable identity (`canonical_id`), primary surface (`display_name`), NFKD folded key (`normalized_name`), `entity_type`, `categories`, alias records (`AliasRecord`), structured attributes, `corpus_frequency_pmw`, `contextual_familiarity`, `editorial_memorability`, and provenance metadata.
- `QueryDSLSpec`: Compiled deterministic specification parsed from raw prompt text (`type_constraints`, `qualifiers`, `timeframe_start`, `timeframe_end`, `set_inclusions`, `set_exclusions`, `answer_format`).
- `PromptInstance`: Paraphrase-grouped evaluation unit (`prompt_id`, `family_id`, `split`) tracking expected IDs, curator `top_editorial_ids`, multi-annotator tier judgments (1..5), representative cohort response counts, and biased volunteered counts.
- `PolicyResponse`: Complete inference packet returned to UI and exporter containing per-candidate calibrated probabilities (`p_accepted`, `p_tier_given_accepted`, `p_top_given_accepted`), credible bounds, expected points/depth, CVaR utility, abstention flags, and provenance timestamps.

## Architectural Diagrams
- System Overview: [01_system_architecture.svg](../diagrams/01_system_architecture.svg)
- Query DSL AST & Contradictions: [02_query_dsl_ast_pipeline.svg](../diagrams/02_query_dsl_ast_pipeline.svg)
- Retrieval Funnel & RRF Fusion: [03_multistage_retrieval_funnel.svg](../diagrams/03_multistage_retrieval_funnel.svg)
- Anytime Scheduler & Bounded Cache: [04_anytime_cache_scheduling.svg](../diagrams/04_anytime_cache_scheduling.svg)
- Calibration & Conformal Pipeline: [05_calibration_ordinal_pipeline.svg](../diagrams/05_calibration_ordinal_pipeline.svg)
- Decision Policy Separation: [06_policy_objective_separation.svg](../diagrams/06_policy_objective_separation.svg)
- Blind Commit-Reveal FSM: [07_blind_commit_reveal_fsm.svg](../diagrams/07_blind_commit_reveal_fsm.svg)
- Reversible Adjudication Ledger: [08_adjudication_rbac_ledger.svg](../diagrams/08_adjudication_rbac_ledger.svg)
- Split Leakage Isolation: [09_leakage_isolation_splits.svg](../diagrams/09_leakage_isolation_splits.svg)
- External Observation Gate: [10_external_observation_isolation.svg](../diagrams/10_external_observation_isolation.svg)
- Go Independent Verifier: [11_go_independent_verifier.svg](../diagrams/11_go_independent_verifier.svg)
- Web Workbench State Flow: [12_web_workbench_state_flow.svg](../diagrams/12_web_workbench_state_flow.svg)
