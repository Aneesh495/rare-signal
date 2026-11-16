/** Zero-Shot Topic Holdout & Annotator Agreement Summary Panel inside Study View. */

import type { EvalSummaryResponseDTO } from "../types/api";
import { escapeHtml, fmtNum, pct } from "../utils/format";

export function renderSliceAuditTable(ev: EvalSummaryResponseDTO["evaluation"]): string {
  const holdoutRows = Object.values(ev.topic_holdout_summaries)
    .map(
      (m) => `
      <tr>
        <td class="mono">${escapeHtml(m.model_name)}</td>
        <td class="mono">${fmtNum(m.mean_realized_score, 1)}</td>
        <td class="mono">${pct(m.validity_precision)}</td>
        <td class="mono">${pct(m.top_recall_at_3)}</td>
        <td class="mono">${fmtNum(m.acceptance_ece, 4)}</td>
      </tr>
    `,
    )
    .join("");

  const agree = ev.annotator_agreement;
  return `
    <div class="rs-panel">
      <div class="rs-panel-header">
        <div>
          <h3 class="rs-panel-title">Zero-Shot Topic Holdouts &amp; Inter-Annotator Agreement</h3>
          <p class="rs-panel-subtitle">Held-out domains (${escapeHtml(ev.topic_holdout_categories.join(", ") || "none")}) + Krippendorff / Fleiss agreement diagnostics.</p>
        </div>
      </div>
      <div class="rs-metric-strip" style="margin-bottom:12px;">
        <div class="rs-mini-kpi">
          <span class="rs-mini-label">Items Evaluated</span>
          <span class="rs-mini-val mono">${agree.items_evaluated}</span>
        </div>
        <div class="rs-mini-kpi">
          <span class="rs-mini-label">Fleiss Kappa (Accept)</span>
          <span class="rs-mini-val mono">${agree.acceptance_fleiss_kappa.toFixed(3)}</span>
        </div>
        <div class="rs-mini-kpi">
          <span class="rs-mini-label">Krippendorff Alpha (Ordinal)</span>
          <span class="rs-mini-val mono">${agree.tier_krippendorff_alpha_ordinal.toFixed(3)}</span>
        </div>
        <div class="rs-mini-kpi">
          <span class="rs-mini-label">Tier Within-1 Match</span>
          <span class="rs-mini-val mono">${pct(agree.tier_within_one_agreement)}</span>
        </div>
      </div>
      <div class="rs-table-wrap">
        <table class="rs-table">
          <thead>
            <tr>
              <th>Model (Unseen Categories)</th>
              <th>Realized Pts</th>
              <th>Validity</th>
              <th>Top Recall@3</th>
              <th>ECE</th>
            </tr>
          </thead>
          <tbody>
            ${holdoutRows || `<tr><td colspan="5" style="color:var(--text-muted);">No holdout slice rows recorded.</td></tr>`}
          </tbody>
        </table>
      </div>
    </div>
  `;
}
