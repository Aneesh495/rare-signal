/** Headline gain matrix comparing Calibrated Joint against naive frequency & popularity baselines. */

import type { EvalSummaryResponseDTO } from "../types/api";
import { fmtNum, pct } from "../utils/format";

export function renderModelDeltaSummaryPanel(ev: EvalSummaryResponseDTO["evaluation"]): string {
  const joint = ev.model_summaries["calibrated_joint"];
  const pop = ev.model_summaries["popularity"];
  const raw = ev.model_summaries["raw_frequency"];
  if (!joint || !pop || !raw) {
    return "";
  }
  const deltaPopPts = joint.mean_realized_score - pop.mean_realized_score;
  const deltaRawPts = joint.mean_realized_score - raw.mean_realized_score;
  const deltaTop3 = joint.top_recall_at_3 - pop.top_recall_at_3;
  const deltaEce = pop.acceptance_ece - joint.acceptance_ece;

  return `
    <div class="rs-wb-card">
      <div class="rs-chart-header">
        <span class="rs-chart-title">Empirical Lift: Calibrated Joint vs Baselines</span>
        <span class="rs-badge rs-badge-ok mono">Holdout Benchmarks</span>
      </div>
      <div class="rs-metric-strip">
        <div class="rs-mini-kpi">
          <span class="rs-mini-label">Pts vs Popularity</span>
          <span class="rs-mini-val mono" style="color:${deltaPopPts >= 0 ? "#2dd4bf" : "#f87171"};">${deltaPopPts >= 0 ? "+" : ""}${fmtNum(deltaPopPts, 2)} pts</span>
        </div>
        <div class="rs-mini-kpi">
          <span class="rs-mini-label">Pts vs Raw Freq</span>
          <span class="rs-mini-val mono" style="color:${deltaRawPts >= 0 ? "#2dd4bf" : "#f87171"};">${deltaRawPts >= 0 ? "+" : ""}${fmtNum(deltaRawPts, 2)} pts</span>
        </div>
        <div class="rs-mini-kpi">
          <span class="rs-mini-label">Top-3 Recall Gain</span>
          <span class="rs-mini-val mono">${deltaTop3 >= 0 ? "+" : ""}${pct(deltaTop3)}</span>
        </div>
        <div class="rs-mini-kpi">
          <span class="rs-mini-label">ECE Reduction</span>
          <span class="rs-mini-val mono">${deltaEce >= 0 ? "-" : "+"}${fmtNum(Math.abs(deltaEce), 4)}</span>
        </div>
      </div>
    </div>
  `;
}
