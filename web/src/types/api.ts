/** API payload contracts matching engine/rare_signal/api/routes.py. */

import type {
  AdjudicationAction,
  AdjudicationRole,
  EvidenceItemDTO,
  QueryDSLSpecDTO,
} from "./domain";

export interface OverviewResponseDTO {
  corpus: {
    passed: boolean;
    entity_count: number;
    prompt_count: number;
    category_count: number;
    categories: string[];
    split_counts: Record<string, number>;
    cross_split_family_leaks: number;
    zero_valid_prompt_count: number;
    multilingual_prompt_count: number;
    ambiguous_prompt_count: number;
  };
  cache: {
    entries: number;
    total_bytes: number;
    max_entries: number;
    max_bytes: number;
    hits: number;
    misses: number;
  };
  observations: {
    local_game_rounds: number;
    local_game_mean_points: number;
    authorized_external_count: number;
    representative_external_count: number;
    official_krillion_accuracy_status: string;
    status_explanation: string;
  };
  scoring_rules: {
    tier_count: number;
    tier_points: number[];
    tier_labels: string[];
    depth_metres_per_point: number;
    prompts_per_round: number;
    max_round_depth_metres: number;
  };
  models_available: string[];
}

export interface AutocompleteItemDTO {
  canonical_id: string;
  surface: string;
  score: number;
}

export interface GameAnswerEvaluationDTO {
  submitted_raw: string;
  resolved_canonical_id: string | null;
  resolved_display_name: string | null;
  accepted: boolean;
  timed_out: boolean;
  tier: number;
  points: number;
  depth_metres: number;
  is_top_editorial: boolean;
  reason: string;
}

export interface GamePromptItemDTO {
  prompt_id: string;
  category: string;
  prompt_text: string;
  language: string;
  blind_mode: boolean;
  labels_revealed: boolean;
  sealed_commitment_hash: string;
  decision_timestamp_utc: string | null;
  reveal_timestamp_utc: string | null;
  evaluation?: GameAnswerEvaluationDTO;
  explanation?: {
    top_editorial_examples: string[];
    eligible_pool_size: number;
    depth_contribution_metres: number;
    explanation_prose: string;
  };
}

export interface GameRoundDTO {
  round_id: string;
  blind_mode: boolean;
  timer_limit_seconds: number;
  created_at_utc: string;
  completed: boolean;
  total_points: number;
  total_depth_metres: number;
  prompts: GamePromptItemDTO[];
}

export interface AdjudicationEventDTO {
  event_id: string;
  prompt_id: string;
  canonical_id: string;
  actor_role: AdjudicationRole;
  actor_id: string;
  action: AdjudicationAction;
  prev_accepted: boolean;
  new_accepted: boolean;
  prev_tier: number;
  new_tier: number;
  rationale: string;
  reverted_event_id: string | null;
  timestamp_utc: string;
}

export interface DatasetPromptRowDTO {
  prompt_id: string;
  family_id: string;
  category: string;
  prompt_text: string;
  language: string;
  split: string;
  eligible_count: number;
  top_editorial_names: string[];
  has_zero_valid_answers: boolean;
  is_ambiguous: boolean;
}

export interface DatasetCheckResponseDTO {
  dsl_valid: boolean;
  dsl_spec: QueryDSLSpecDTO;
  contradictions: string[];
  normalization: {
    folded: string;
    has_confusable_homoglyphs: boolean;
    obsolete_matched: boolean;
    obsolete_caveat: string | null;
    alias_collision: boolean;
    collision_ids: string[];
  };
  entity_checks: Array<{
    canonical_id: string;
    display_name: string;
    entity_type: string;
    is_eligible: boolean;
    deterministic_score: number;
    evidence_for: EvidenceItemDTO[];
    evidence_against: EvidenceItemDTO[];
  }>;
}

export interface ExternalObservationDTO {
  obs_id: string;
  source: string;
  prompt_text: string;
  submitted_answer: string;
  observed_tier: number | null;
  observed_points: number | null;
  is_representative_ground_truth: boolean;
  provenance_note: string;
  observed_at_utc: string;
}

export interface ModelSummaryDTO {
  model_name: string;
  prompts_evaluated: number;
  mean_expected_score: number;
  mean_realized_score: number;
  validity_precision: number;
  top_recall_at_1: number;
  top_recall_at_3: number;
  top_recall_at_5: number;
  acceptance_ece: number;
  acceptance_brier: number;
  ordinal_rps: number;
  interval_coverage_90: number;
  unknown_prediction_accuracy: number;
  per_category_realized_score: Record<string, number>;
}

export interface MissCaseDTO {
  prompt_id: string;
  prompt_text: string;
  category: string;
  popularity_pick_name: string;
  popularity_pick_familiarity: number;
  popularity_pick_memorability: number;
  popularity_pick_realized_tier: number;
  top_editorial_name: string;
  top_editorial_familiarity: number;
  top_editorial_memorability: number;
  explanation: string;
}

export interface EvalSummaryResponseDTO {
  evaluation: {
    profile: string;
    seeds: number[];
    prespecified_gate_passed: boolean;
    gate_notes: string[];
    annotator_agreement: {
      items_evaluated: number;
      acceptance_exact_agreement: number;
      acceptance_fleiss_kappa: number;
      tier_within_one_agreement: number;
      tier_krippendorff_alpha_ordinal: number;
      mean_tier_entropy: number;
    };
    model_summaries: Record<string, ModelSummaryDTO>;
    multi_seed_aggregates: Record<
      string,
      {
        model_name: string;
        realized_score_mean: number;
        realized_score_std: number;
        top_recall_at_3_mean: number;
        top_recall_at_3_std: number;
        acceptance_ece_mean: number;
        ordinal_rps_mean: number;
      }
    >;
    topic_holdout_categories: string[];
    topic_holdout_summaries: Record<string, ModelSummaryDTO>;
    miss_cases: MissCaseDTO[];
  };
  category_priors: Record<
    string,
    {
      count: number;
      mean_familiarity: number;
      mean_zipf: number;
      mean_memorability: number;
    }
  >;
}
