/** Prompt Lab & Ranked Suggestion View separating objectives, risk constraints, and evidence. */

import { renderCohortSimSvg } from "../charts/cohortSimSvg";
import { renderConformalBandSvg } from "../charts/conformalBandSvg";
import { renderConstraintMatrixPanel } from "../charts/constraintMatrixSvg";
import { renderDslAstCard } from "../charts/dslAstSvg";
import { renderTierLadderSvg } from "../charts/tierLadderSvg";
import { renderCandidateCard } from "../components/candidateCard";
import { renderDslConflictBanner } from "../components/dslConflictBanner";
import { renderObjectiveComparatorPanel } from "../components/objectiveComparatorPanel";
import { renderPromptDslBuilder } from "../components/promptDslBuilder";
import { renderProofCertificatePanel } from "../components/proofCertificateModal";
import { renderRetrievalStageInspector } from "../components/retrievalStageInspector";
import { renderTasteBreakdownPanel } from "../components/tasteBreakdownPanel";
import type { AppState } from "../state/store";
import { escapeHtml } from "../utils/format";

export function renderPromptLabView(state: AppState): string {
  const models = state.overview?.models_available ?? [
    "calibrated_joint",
    "ordinal_hierarchical",
    "eb_hierarchical",
    "curated_heuristics",
    "valid_first",
    "popularity",
    "raw_frequency",
  ];
  const modelOpts = models
    .map(
      (m) =>
        `<option value="${escapeHtml(m)}" ${state.labModel === m ? "selected" : ""}>${escapeHtml(m)}</option>`,
    )
    .join("");

  const resp = state.labResponse;
  let resultsHtml = `<p style="color:var(--text-muted);">Submit a prompt to inspect DSL parsing, calibrated probabilities, credible intervals, and eligibility evidence.</p>`;
  if (resp) {
    const astCard = renderDslAstCard(resp.dsl_spec);
    const cacheBadge = resp.cache_hit
      ? `<span class="rs-badge rs-badge-ok">Anytime Cache Hit (${resp.elapsed_ms.toFixed(2)} ms)</span>`
      : `<span class="rs-badge">Fresh Retrieval (${resp.elapsed_ms.toFixed(2)} ms)</span>`;

    const unknownBanner = resp.unknown_prediction
      ? `<div class="rs-panel" style="border-color:var(--accent-coral);background:rgba(251,113,133,0.08);margin-top:12px;">
           <strong>Abstained (Unknown / No Valid Candidate)</strong>
           <p style="margin:4px 0 0;font-size:12.5px;">${escapeHtml(resp.unknown_reason ?? "No candidate cleared threshold")}</p>
         </div>`
      : "";

    const cardsHtml = resp.candidates
      .slice(0, 12)
      .map((c, idx) =>
        renderCandidateCard(
          c,
          idx + 1,
          resp.recommended_answer?.canonical_id === c.canonical_id,
        ),
      )
      .join("");

    resultsHtml = `
      <div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:8px;margin-bottom:10px;">
        <div>
          <span class="rs-badge mono">Model: ${escapeHtml(resp.model_name)}</span>
          <span class="rs-badge mono" style="margin-left:6px;">Objective: ${escapeHtml(resp.objective)}</span>
        </div>
        ${cacheBadge}
      </div>
      ${astCard}
      ${renderProofCertificatePanel(resp)}
      ${renderRetrievalStageInspector(resp)}
      ${renderTasteBreakdownPanel(resp.recommended_answer)}
      ${renderTierLadderSvg(resp.recommended_answer)}
      <div class="rs-charts-grid-two">
        ${renderCohortSimSvg(resp.candidates)}
        ${renderConformalBandSvg(resp.candidates)}
      </div>
      ${unknownBanner}
      <div style="margin-top:12px;">
        ${cardsHtml || `<p style="color:var(--text-muted);">No candidates returned.</p>`}
      </div>
    `;
  }

  return `
    <section aria-label="Prompt Lab and Ranked Suggestions">
      <div class="rs-panel">
        <div class="rs-panel-header">
          <div>
            <h2 class="rs-panel-title">Ranked Suggestion &amp; Policy Workbench</h2>
            <p class="rs-panel-subtitle">Separates Top Editorial Tier, Expected Points, and Cohort Rarity objectives with risk bounds.</p>
          </div>
          <div style="display:flex;gap:6px;flex-wrap:wrap;">
            <button type="button" class="rs-btn" data-sample-prompt="Name a landlocked country in Africa ending in i">Sample: Africa -i</button>
            <button type="button" class="rs-btn" data-sample-prompt="Name a noble gas starting with X">Sample: Noble Gas X</button>
            <button type="button" class="rs-btn" data-sample-prompt="Name a landlocked country in Oceania">Sample: Impossible</button>
            <button type="button" class="rs-btn" data-sample-prompt="Nommer un pays qui se termine par ia">Sample: French</button>
          </div>
        </div>

        ${renderPromptDslBuilder(state.labPrompt)}

        <form id="lab-form">
          <div class="rs-field">
            <label class="rs-label" for="lab-prompt-input">Trivia Prompt or Typed DSL Expression</label>
            <input id="lab-prompt-input" class="rs-input" type="text" value="${escapeHtml(state.labPrompt)}" placeholder="e.g. Name a chemical element discovered before 1800" />
          </div>
          ${renderDslConflictBanner(state.labPrompt)}

          <div class="rs-form-row">
            <div class="rs-field">
              <label class="rs-label" for="lab-objective">Objective Mode</label>
              <select id="lab-objective" class="rs-select">
                <option value="top_tier" ${state.labObjective === "top_tier" ? "selected" : ""}>Top Editorial Tier</option>
                <option value="expected_points" ${state.labObjective === "expected_points" ? "selected" : ""}>Expected Points</option>
                <option value="cohort_rarity" ${state.labObjective === "cohort_rarity" ? "selected" : ""}>Cohort Rarity</option>
              </select>
            </div>
            <div class="rs-field">
              <label class="rs-label" for="lab-model">Ranker Model</label>
              <select id="lab-model" class="rs-select">${modelOpts}</select>
            </div>
            <div class="rs-field">
              <label class="rs-label" for="lab-risk">Risk Aversion (${state.labRiskAversion.toFixed(2)})</label>
              <input id="lab-risk" type="range" min="0" max="2" step="0.05" value="${state.labRiskAversion}" />
            </div>
            <div class="rs-field">
              <label class="rs-label" for="lab-minp">Min P(accepted) (${state.labMinPAccepted.toFixed(2)})</label>
              <input id="lab-minp" type="range" min="0.1" max="0.9" step="0.05" value="${state.labMinPAccepted}" />
            </div>
            <div class="rs-field">
              <label class="rs-label" for="lab-budget">Time Budget (ms)</label>
              <input id="lab-budget" class="rs-input" type="number" min="1" max="2000" value="${state.labTimeBudgetMs}" />
            </div>
          </div>

          <div style="display:flex;gap:10px;align-items:center;flex-wrap:wrap;">
            <button id="btn-run-recommend" type="submit" class="rs-btn rs-btn-primary" ${state.labLoading ? "disabled" : ""}>
              ${state.labLoading ? "Ranking..." : "Rank Candidates"}
            </button>
            <button id="btn-compare-objectives" type="button" class="rs-btn">Compare 3 Objectives</button>
            <button id="btn-run-matrix" type="button" class="rs-btn">Constraint Matrix</button>
            <button id="btn-cancel-recommend" type="button" class="rs-btn" ${state.labLoading ? "" : "disabled"}>
              Cancel Request
            </button>
            <label style="display:flex;align-items:center;gap:6px;font-size:12.5px;color:var(--text-secondary);">
              <input id="lab-use-cache" type="checkbox" ${state.labUseCache ? "checked" : ""} />
              Use bounded anytime cache
            </label>
          </div>
        </form>
      </div>

      <div class="rs-panel">
        ${resultsHtml}
      </div>

      <div class="rs-panel">
        <div class="rs-panel-header">
          <div>
            <h3 class="rs-panel-title">Objective Separation Matrix (Top Editorial vs Expected Points vs Cohort Rarity)</h3>
          </div>
        </div>
        ${renderObjectiveComparatorPanel(state.labCompareData)}
      </div>

      <div class="rs-panel">
        <div class="rs-panel-header">
          <div>
            <h3 class="rs-panel-title">Deterministic Eligibility Constraint Matrix</h3>
          </div>
        </div>
        ${renderConstraintMatrixPanel(state.labMatrixRows)}
      </div>
    </section>
  `;
}
