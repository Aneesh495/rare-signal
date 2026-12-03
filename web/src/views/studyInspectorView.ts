/** Model & Empirical Study Inspector comparing baselines, 3-seed stability, topic holdouts, and miss cases. */

import { renderAblationLiftSvg } from "../charts/ablationLiftSvg";
import { renderBrierDecompSvg } from "../charts/brierDecompSvg";
import { renderModelScoreComparisonSvg } from "../charts/calibrationSvg";
import { renderCategoryHeatmapSvg } from "../charts/categoryHeatmapSvg";
import { renderCategoryPriorBubbleSvg } from "../charts/categoryPriorBubbleSvg";
import { renderCalibrationSummarySvg } from "../charts/reliabilitySvg";
import { renderRiskCoverageSvg } from "../charts/riskCoverageSvg";
import { renderSeedConcordanceSvg } from "../charts/seedConcordanceSvg";
import { renderSeedStabilitySvg } from "../charts/seedStabilitySvg";
import { renderSlicePerformanceSvg } from "../charts/slicePerformanceSvg";
import { renderMissCaseExplorerPanel } from "../components/missCaseExplorerPanel";
import { renderModelDeltaSummaryPanel } from "../components/modelDeltaSummaryPanel";
import { renderSeedAblationTable } from "../components/seedAblationTable";
import { renderSliceAuditTable } from "../components/sliceAuditTable";
import { renderTelemetryPanel } from "../components/telemetryPanel";
import { renderTournamentPanel } from "../components/tournamentPanel";
import type { AppState } from "../state/store";
import { escapeHtml, fmtNum, pct } from "../utils/format";

export function renderStudyInspectorView(state: AppState): string {
  const ev = state.evalSummary?.evaluation;
  const priors = state.evalSummary?.category_priors;

  if (!ev) {
    return `
      <section aria-label="Model and Study Inspector">
        <div class="rs-panel">
          <div class="rs-panel-header">
            <div>
              <h2 class="rs-panel-title">Model Evaluation &amp; Calibration Study</h2>
              <p class="rs-panel-subtitle">Runs 3-seed fitting, untouched holdout scoring, zero-shot topic holdouts, and miss-case extraction.</p>
            </div>
            <button id="btn-load-eval" type="button" class="rs-btn rs-btn-primary" ${state.evalLoading ? "disabled" : ""}>
              ${state.evalLoading ? "Running 3-Seed Evaluation..." : "Run & Load Evaluation Study"}
            </button>
          </div>
          <p style="color:var(--text-muted);">Click above to run or inspect the full multi-seed comparison across all 7 rankers.</p>
        </div>
      </section>
    `;
  }

  const modelRows = Object.values(ev.model_summaries)
    .map(
      (m) => `
      <tr>
        <td class="mono"><strong>${escapeHtml(m.model_name)}</strong></td>
        <td class="mono">${fmtNum(m.mean_realized_score, 2)}</td>
        <td class="mono">${fmtNum(m.mean_expected_score, 2)}</td>
        <td class="mono">${pct(m.validity_precision, 1)}</td>
        <td class="mono">${pct(m.top_recall_at_1, 1)} / ${pct(m.top_recall_at_3, 1)}</td>
        <td class="mono">${fmtNum(m.acceptance_ece, 4)}</td>
        <td class="mono">${fmtNum(m.acceptance_brier, 4)}</td>
        <td class="mono">${fmtNum(m.ordinal_rps, 4)}</td>
        <td class="mono">${pct(m.interval_coverage_90, 1)}</td>
        <td class="mono">${pct(m.unknown_prediction_accuracy, 1)}</td>
      </tr>
    `,
    )
    .join("");

  const seedRows = Object.values(ev.multi_seed_aggregates)
    .map(
      (a) => `
      <tr>
        <td class="mono">${escapeHtml(a.model_name)}</td>
        <td class="mono">${a.realized_score_mean.toFixed(2)} +/- ${a.realized_score_std.toFixed(3)}</td>
        <td class="mono">${pct(a.top_recall_at_3_mean, 1)} +/- ${pct(a.top_recall_at_3_std, 2)}</td>
        <td class="mono">${a.acceptance_ece_mean.toFixed(4)}</td>
        <td class="mono">${a.ordinal_rps_mean.toFixed(4)}</td>
      </tr>
    `,
    )
    .join("");

  const missRows = ev.miss_cases
    .slice(0, 10)
    .map(
      (mc) => `
      <tr>
        <td>${escapeHtml(mc.prompt_text)}</td>
        <td>${escapeHtml(mc.category)}</td>
        <td>${escapeHtml(mc.popularity_pick_name)} (fam=${mc.popularity_pick_familiarity.toFixed(2)}, Tier ${mc.popularity_pick_realized_tier})</td>
        <td><strong>${escapeHtml(mc.top_editorial_name)}</strong> (fam=${mc.top_editorial_familiarity.toFixed(2)}, mem=${mc.top_editorial_memorability.toFixed(2)})</td>
      </tr>
    `,
    )
    .join("");

  const priorRows = priors
    ? Object.entries(priors)
        .map(
          ([cat, st]) => `
        <tr>
          <td>${escapeHtml(cat)}</td>
          <td class="mono">${st.count}</td>
          <td class="mono">${st.mean_familiarity.toFixed(3)}</td>
          <td class="mono">${st.mean_zipf.toFixed(3)}</td>
          <td class="mono">${st.mean_memorability.toFixed(3)}</td>
        </tr>
      `,
        )
        .join("")
    : "";

  return `
    <section aria-label="Model and Study Inspector">
      <div class="rs-kpi-row">
        <div class="rs-kpi">
          <div class="rs-kpi-label">Prespecified Gate</div>
          <div class="rs-kpi-val" style="color:${ev.prespecified_gate_passed ? "var(--accent-emerald)" : "var(--accent-coral)"};">
            ${ev.prespecified_gate_passed ? "PASSED" : "FAILED"}
          </div>
        </div>
        <div class="rs-kpi">
          <div class="rs-kpi-label">Annotator Fleiss Kappa</div>
          <div class="rs-kpi-val">${ev.annotator_agreement.acceptance_fleiss_kappa.toFixed(3)}</div>
        </div>
        <div class="rs-kpi">
          <div class="rs-kpi-label">Ordinal Krippendorff Alpha</div>
          <div class="rs-kpi-val">${ev.annotator_agreement.tier_krippendorff_alpha_ordinal.toFixed(3)}</div>
        </div>
        <div class="rs-kpi">
          <div class="rs-kpi-label">Miss Cases Found</div>
          <div class="rs-kpi-val">${ev.miss_cases.length}</div>
        </div>
      </div>

      <div class="rs-grid-equal">
        <div class="rs-panel">
          <div class="rs-panel-header">
            <h2 class="rs-panel-title">Realized Score Comparison</h2>
            <button id="btn-load-eval" type="button" class="rs-btn" ${state.evalLoading ? "disabled" : ""}>Recompute</button>
          </div>
          ${renderModelScoreComparisonSvg(ev.model_summaries)}
          ${renderModelDeltaSummaryPanel(ev)}
          <p style="font-size:12px;color:var(--text-secondary);margin-bottom:0;">
            ${escapeHtml(ev.gate_notes.join(" "))}
          </p>
        </div>

        <div class="rs-panel">
          <div class="rs-panel-header">
            <h2 class="rs-panel-title">3-Seed Stability (${escapeHtml(ev.seeds.join(", "))})</h2>
          </div>
          ${renderSeedStabilitySvg(ev.multi_seed_aggregates)}
          ${renderSeedConcordanceSvg(ev.multi_seed_aggregates)}
          <div class="rs-table-wrap">
            <table class="rs-table">
              <thead>
                <tr>
                  <th>Model</th>
                  <th>Realized Pts</th>
                  <th>Top Recall@3</th>
                  <th>Mean ECE</th>
                  <th>Mean RPS</th>
                </tr>
              </thead>
              <tbody>${seedRows}</tbody>
            </table>
          </div>
        </div>
      </div>

      <div class="rs-panel">
        <div class="rs-panel-header">
          <h3 class="rs-panel-title">Full Model Benchmark (Untouched Holdout &amp; Test)</h3>
        </div>
        <div class="rs-table-wrap">
          <table class="rs-table">
            <thead>
              <tr>
                <th>Model</th>
                <th>Realized</th>
                <th>Expected</th>
                <th>Validity</th>
                <th>Top@1 / @3</th>
                <th>ECE</th>
                <th>Brier</th>
                <th>RPS</th>
                <th>90% CI Cov</th>
                <th>Unknown Acc</th>
              </tr>
            </thead>
            <tbody>${modelRows}</tbody>
          </table>
        </div>
      </div>

      <div class="rs-panel">
        <div class="rs-panel-header">
          <div>
            <h3 class="rs-panel-title">Miss Cases: Lower Estimated Popularity Failed Top Editorial Tier</h3>
            <p class="rs-panel-subtitle">Demonstrates why general frequency alone cannot predict curator top-tier picks.</p>
          </div>
        </div>
        <div class="rs-table-wrap">
          <table class="rs-table">
            <thead>
              <tr>
                <th>Prompt</th>
                <th>Category</th>
                <th>Popularity Pick</th>
                <th>Top Editorial Pick</th>
              </tr>
            </thead>
            <tbody>${missRows}</tbody>
          </table>
        </div>
        ${renderMissCaseExplorerPanel(ev.miss_cases)}
      </div>

      ${renderSliceAuditTable(ev)}
      ${renderSeedAblationTable(ev)}

      <div class="rs-panel">
        <div class="rs-panel-header">
          <h3 class="rs-panel-title">Calibration Error &amp; Ordinal RPS Diagnostics</h3>
        </div>
        ${renderCalibrationSummarySvg(ev.model_summaries)}
        ${renderAblationLiftSvg(ev.model_summaries)}
        ${renderSlicePerformanceSvg(ev.model_summaries["calibrated_joint"], ev.model_summaries["popularity"], ev.model_summaries["raw_frequency"])}
        <div class="rs-charts-grid-two">
          ${renderBrierDecompSvg(ev)}
          ${renderRiskCoverageSvg(ev)}
        </div>
      </div>

      <div class="rs-panel">
        <div class="rs-panel-header">
          <div>
            <h3 class="rs-panel-title">Head-to-Head Strategy Tournament (Timed 7-Prompt Rounds)</h3>
            <p class="rs-panel-subtitle">Compare policies under simulated 25s timer and risk bounds.</p>
          </div>
          <button id="btn-run-tournament" type="button" class="rs-btn rs-btn-primary" ${state.tournamentLoading ? "disabled" : ""}>
            ${state.tournamentLoading ? "Running..." : "Run Strategy Tournament"}
          </button>
        </div>
        ${renderTournamentPanel(state.tournamentStandings)}
      </div>

      <div class="rs-panel">
        <div class="rs-panel-header">
          <h3 class="rs-panel-title">Per-Category Realized Score Breakdown (12 Domains)</h3>
        </div>
        ${renderCategoryHeatmapSvg(ev.model_summaries["calibrated_joint"], ev.model_summaries["popularity"])}
        ${priors ? renderCategoryPriorBubbleSvg(priors) : ""}
      </div>

      ${renderTelemetryPanel(
        state.telemetryRoutes,
        state.overview?.cache.entries ?? 0,
        state.overview?.cache.hits ?? 0,
        state.overview?.cache.misses ?? 0,
      )}

      <div class="rs-panel">
        <div class="rs-panel-header">
          <h3 class="rs-panel-title">Category Rarity Priors (12 Domains)</h3>
        </div>
        <div class="rs-table-wrap">
          <table class="rs-table">
            <thead>
              <tr>
                <th>Category</th>
                <th>Entities</th>
                <th>Mean Familiarity</th>
                <th>Mean Zipf</th>
                <th>Mean Memorability</th>
              </tr>
            </thead>
            <tbody>${priorRows}</tbody>
          </table>
        </div>
      </div>
    </section>
  `;
}
