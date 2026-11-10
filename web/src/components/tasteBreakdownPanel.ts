/** Candidate Signal Balance & Risk Margin Breakdown Card inside Prompt Lab. */

import type { CandidateEstimateDTO } from "../types/domain";
import { escapeHtml, pct } from "../utils/format";

export function renderTasteBreakdownPanel(candidate: CandidateEstimateDTO | null): string {
  if (!candidate) {
    return "";
  }
  const evFor = candidate.evidence_for.length;
  const evAgainst = candidate.evidence_against.length;
  const tailRiskRatio =
    candidate.expected_points > 0 ? candidate.cvar_points / candidate.expected_points : 0;
  const depthMeters = candidate.expected_depth_metres;
  const intervalWidth = (candidate.p_accepted_ci[1] - candidate.p_accepted_ci[0]) * 100;

  return `
    <div class="rs-analytics-panel">
      <div class="rs-chart-header">
        <span class="rs-chart-title">Decision Risk &amp; Evidence Profile: ${escapeHtml(candidate.exact_answer_string)}</span>
        <span class="rs-badge mono">${escapeHtml(candidate.epistemic_status)}</span>
      </div>
      <div class="rs-metric-strip">
        <div class="rs-mini-kpi">
          <span class="rs-mini-label">Expected Depth</span>
          <span class="rs-mini-val mono">${depthMeters}m</span>
        </div>
        <div class="rs-mini-kpi">
          <span class="rs-mini-label">CVaR Stability Ratio</span>
          <span class="rs-mini-val mono">${pct(tailRiskRatio)}</span>
        </div>
        <div class="rs-mini-kpi">
          <span class="rs-mini-label">90% CI Width</span>
          <span class="rs-mini-val mono">${intervalWidth.toFixed(1)} pp</span>
        </div>
        <div class="rs-mini-kpi">
          <span class="rs-mini-label">Proof Rules (+ / -)</span>
          <span class="rs-mini-val mono">${evFor} / ${evAgainst}</span>
        </div>
      </div>
    </div>
  `;
}
