/** Typed HTTP API client with bounded request timeouts, cancellation, and error surfacing. */

import type {
  AdjudicationAction,
  AdjudicationRole,
  ObjectiveMode,
  PolicyResponseDTO,
} from "../types/domain";
import type { ConstraintMatrixRowDTO } from "../charts/constraintMatrixSvg";
import type { EntityRecordDTO } from "../components/entityInspectorModal";
import type { ObjectiveCompareResponseDTO } from "../components/objectiveComparatorPanel";
import type { TournamentStandingDTO } from "../components/tournamentPanel";
import type { DisambiguationResponseDTO } from "../components/aliasCollisionPanel";
import type { RouteTelemetryRowDTO } from "../charts/telemetryLatencySvg";
import type {
  AdjudicationEventDTO,
  AutocompleteItemDTO,
  DatasetCheckResponseDTO,
  DatasetPromptRowDTO,
  EvalSummaryResponseDTO,
  ExternalObservationDTO,
  GameRoundDTO,
  OverviewResponseDTO,
} from "../types/api";

export class ApiError extends Error {
  constructor(
    public readonly status: number,
    message: string,
  ) {
    super(message);
    this.name = "ApiError";
  }
}

export class RareSignalApiClient {
  private activeControllers = new Map<string, AbortController>();

  cancelChannel(channel: string): void {
    const prev = this.activeControllers.get(channel);
    if (prev) {
      prev.abort();
      this.activeControllers.delete(channel);
    }
  }

  private async request<T>(
    method: "GET" | "POST",
    url: string,
    body?: unknown,
    options?: { channel?: string; timeoutMs?: number },
  ): Promise<T> {
    const channel = options?.channel;
    if (channel) {
      this.cancelChannel(channel);
    }
    const ctrl = new AbortController();
    if (channel) {
      this.activeControllers.set(channel, ctrl);
    }
    const timeoutMs = options?.timeoutMs ?? 12000;
    const timer = window.setTimeout(() => ctrl.abort(), timeoutMs);

    try {
      const resp = await fetch(url, {
        method,
        headers: body !== undefined ? { "Content-Type": "application/json" } : undefined,
        body: body !== undefined ? JSON.stringify(body) : undefined,
        signal: ctrl.signal,
      });
      const text = await resp.text();
      const parsed = text ? JSON.parse(text) : {};
      if (!resp.ok) {
        const msg = typeof parsed.error === "string" ? parsed.error : `HTTP ${resp.status}`;
        throw new ApiError(resp.status, msg);
      }
      return parsed as T;
    } catch (err) {
      if (err instanceof DOMException && err.name === "AbortError") {
        throw new ApiError(499, "Request cancelled or timed out");
      }
      throw err;
    } finally {
      window.clearTimeout(timer);
      if (channel && this.activeControllers.get(channel) === ctrl) {
        this.activeControllers.delete(channel);
      }
    }
  }

  getOverview(): Promise<OverviewResponseDTO> {
    return this.request("GET", "/api/state/overview");
  }

  recommend(params: {
    prompt_text: string;
    objective: ObjectiveMode;
    risk_aversion: number;
    min_p_accepted: number;
    time_budget_ms: number;
    model_name: string;
    cohort_name: string;
    use_cache: boolean;
  }): Promise<PolicyResponseDTO> {
    return this.request("POST", "/api/recommend", params, { channel: "recommend" });
  }

  autocomplete(q: string): Promise<{ query: string; suggestions: AutocompleteItemDTO[] }> {
    return this.request("GET", `/api/autocomplete?q=${encodeURIComponent(q)}`, undefined, {
      channel: "autocomplete",
      timeoutMs: 4000,
    });
  }

  startGame(params: {
    num_prompts: number;
    category?: string;
    blind_mode: boolean;
    seed?: number;
  }): Promise<GameRoundDTO> {
    return this.request("POST", "/api/game/start", params);
  }

  submitAnswer(params: {
    round_id: string;
    prompt_id: string;
    answer_text: string;
    elapsed_seconds: number;
  }): Promise<{
    round_id: string;
    prompt_id: string;
    blind_mode: boolean;
    labels_revealed: boolean;
    decision_timestamp_utc: string;
    sealed_commitment_hash: string;
  }> {
    return this.request("POST", "/api/game/submit", params);
  }

  revealGame(round_id: string): Promise<GameRoundDTO> {
    return this.request("POST", "/api/game/reveal", { round_id });
  }

  adjudicate(params: {
    round_id?: string | null;
    prompt_id: string;
    canonical_id: string;
    actor_role: AdjudicationRole;
    actor_id: string;
    action: AdjudicationAction;
    rationale: string;
    new_tier?: number | null;
    target_revert_event_id?: string | null;
  }): Promise<{ event: AdjudicationEventDTO; total_events: number }> {
    return this.request("POST", "/api/adjudicate", params);
  }

  listAdjudicationEvents(): Promise<{ events: AdjudicationEventDTO[] }> {
    return this.request("GET", "/api/adjudicate/events");
  }

  listDatasetPrompts(params: {
    category?: string;
    split?: string;
    q?: string;
    limit?: number;
  }): Promise<{ prompts: DatasetPromptRowDTO[]; total_corpus: number }> {
    const sp = new URLSearchParams();
    if (params.category) sp.set("category", params.category);
    if (params.split) sp.set("split", params.split);
    if (params.q) sp.set("q", params.q);
    if (params.limit) sp.set("limit", String(params.limit));
    return this.request("GET", `/api/dataset/prompts?${sp.toString()}`);
  }

  checkDataset(params: {
    prompt_text: string;
    candidate_text: string;
  }): Promise<DatasetCheckResponseDTO> {
    return this.request("POST", "/api/dataset/check", params);
  }

  importPrompt(params: {
    prompt_text: string;
    category: string;
  }): Promise<{ imported_prompt_id: string; eligible_count: number; category: string }> {
    return this.request("POST", "/api/dataset/import", params);
  }

  listObservations(): Promise<{
    summary: OverviewResponseDTO["observations"];
    external_observations: ExternalObservationDTO[];
  }> {
    return this.request("GET", "/api/observations");
  }

  addObservation(params: {
    prompt_text: string;
    submitted_answer: string;
    observed_tier?: number | null;
    observed_points?: number | null;
    provenance_note: string;
  }): Promise<{
    observation: ExternalObservationDTO;
    summary: OverviewResponseDTO["observations"];
  }> {
    return this.request("POST", "/api/observations", params);
  }

  getEvalSummary(): Promise<EvalSummaryResponseDTO> {
    return this.request("GET", "/api/eval/summary", undefined, { timeoutMs: 120000 });
  }

  compareObjectives(params: {
    prompt_text: string;
    model_name: string;
    cohort_name: string;
  }): Promise<ObjectiveCompareResponseDTO> {
    return this.request("POST", "/api/compare-objectives", params);
  }

  getConstraintMatrix(params: {
    prompt_text: string;
  }): Promise<{ prompt_text: string; dsl_valid: boolean; matrix: ConstraintMatrixRowDTO[] }> {
    return this.request("POST", "/api/matrix", params);
  }

  getEntity(canonical_id: string): Promise<{ entity: EntityRecordDTO }> {
    return this.request("GET", `/api/entity?canonical_id=${encodeURIComponent(canonical_id)}`);
  }

  runTournament(): Promise<{ standings: TournamentStandingDTO[] }> {
    return this.request("GET", "/api/tournament", undefined, { timeoutMs: 90000 });
  }

  disambiguateSurface(surface: string): Promise<DisambiguationResponseDTO> {
    return this.request(
      "GET",
      `/api/retrieval/disambiguate?surface=${encodeURIComponent(surface)}`,
    );
  }

  getTelemetry(): Promise<{ routes: RouteTelemetryRowDTO[] }> {
    return this.request("GET", "/api/diagnostics/telemetry");
  }
}
