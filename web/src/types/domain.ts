/** Core domain types shared across the Rare Signal TypeScript web client. */

export type ObjectiveMode = "top_tier" | "expected_points" | "cohort_rarity";

export type AdjudicationRole = "curator" | "reviewer" | "auditor";

export type AdjudicationAction = "accept" | "reject" | "override_tier" | "revert";

export type ActiveTab =
  | "challenge"
  | "prompt_lab"
  | "dataset"
  | "adjudication"
  | "study";

export interface EvidenceItemDTO {
  rule_id: string;
  direction: "for" | "against";
  summary: string;
  source_ref: string;
  weight: number;
  epistemic_status: string;
}

export interface ConstraintSpecDTO {
  field: string;
  operator: string;
  value: string | number | boolean;
  negated: boolean;
  confidence: number;
}

export interface QueryDSLSpecDTO {
  raw_prompt: string;
  language: string;
  type_constraints: string[];
  qualifiers: ConstraintSpecDTO[];
  timeframe_start: number | null;
  timeframe_end: number | null;
  set_inclusions: string[];
  set_exclusions: string[];
  answer_format: string;
  parse_confidence: number;
  grammar_rule_id: string;
  ambiguity_notes: string[];
}

export interface CandidateEstimateDTO {
  canonical_id: string;
  exact_answer_string: string;
  matched_surface: string;
  aliases: string[];
  p_accepted: number;
  p_accepted_ci: [number, number];
  p_tier_given_accepted: number[];
  p_top_given_accepted: number;
  p_top_ci: [number, number];
  expected_points: number;
  expected_depth_metres: number;
  cvar_points: number;
  cohort_rarity_score: number;
  policy_utility: number;
  retrieval_score: number;
  retrieval_stages: string[];
  evidence_for: EvidenceItemDTO[];
  evidence_against: EvidenceItemDTO[];
  decision_timestamp_utc: string;
  revision_id: string;
  epistemic_status: string;
}

export interface PolicyResponseDTO {
  request_id: string;
  prompt_text: string;
  dsl_spec: QueryDSLSpecDTO;
  objective: ObjectiveMode;
  model_name: string;
  decision_timestamp_utc: string;
  elapsed_ms: number;
  cache_hit: boolean;
  unknown_prediction: boolean;
  unknown_reason: string | null;
  candidates: CandidateEstimateDTO[];
  recommended_answer: CandidateEstimateDTO | null;
  revision_id: string;
  stage_timings_ms: Record<string, number>;
}
