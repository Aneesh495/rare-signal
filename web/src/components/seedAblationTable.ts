/** Multi-seed stability & baseline lift comparison table across all evaluated models. */

import type { EvalSummaryResponseDTO } from "../types/api";
import { escapeHtml, fmtNum, pct } from "../utils/format";

export function renderSeedAblationTable(ev: EvalSummaryResponseDTO["evaluation"]): string {
  const summaries = ev.model_summaries ?? {};
  const multi = ev.multi_seed_aggregates ?? {};
  const baseSummary = summaries["raw_frequency"] ?? Object.values(summaries)[0];
  if (!baseSummary) {
    return "";
  }

  const orderedNames = Object.keys(summaries).sort((a, b) => {
    const scoreA = summaries[a]?.mean_realized_score ?? 0;
    const scoreB = summaries[b]?.mean_realized_score ?? 0;
    return scoreB - scoreA;
  });

  const rows = orderedNames
    .map((name) => {
      const m = summaries[name];
      const seedStat = multi[name];
      const scoreLift = m.mean_realized_score - baseSummary.mean_realized_score;
      const eceDelta = m.acceptance_ece - baseSummary.acceptance_ece;
      const rpsDelta = m.ordinal_rps - baseSummary.ordinal_rps;
      const liftClass = scoreLift >= 0 ? "rs-delta-pos" : "rs-delta-neg";
      const eceClass = eceDelta <= 0 ? "rs-delta-pos" : "rs-delta-neg";
      const rpsClass = rpsDelta <= 0 ? "rs-delta-pos" : "rs-delta-neg";

      return `
        <tr>
          <td class="mono"><strong>${escapeHtml(name)}</strong></td>
          <td class="mono">${fmtNum(seedStat?.realized_score_mean ?? m.mean_realized_score, 2)}</td>
          <td class="mono">${fmtNum(seedStat?.realized_score_std ?? 0, 2)}</td>
          <td class="mono ${liftClass}">${scoreLift >= 0 ? "+" : ""}${fmtNum(scoreLift, 2)}</td>
          <td class="mono">${pct(seedStat?.top_recall_at_3_mean ?? m.top_recall_at_3, 1)}</td>
          <td class="mono ${eceClass}">${eceDelta >= 0 ? "+" : ""}${fmtNum(eceDelta, 4)}</td>
          <td class="mono ${rpsClass}">${rpsDelta >= 0 ? "+" : ""}${fmtNum(rpsDelta, 4)}</td>
        </tr>
      `;
    })
    .join("");

  return `
    <div class="rs-panel">
      <div class="rs-panel-header">
        <div>
          <h3 class="rs-panel-title">Paired Model Lift vs Raw Frequency Baseline (${ev.seeds.length} Seeds)</h3>
          <p class="rs-panel-subtitle">Positive realized score lift and negative ECE/RPS deltas indicate better calibration and editorial alignment.</p>
        </div>
      </div>
      <div class="rs-table-wrap">
        <table class="rs-table">
          <thead>
            <tr>
              <th>Model</th>
              <th>Seed Mean Score</th>
              <th>Seed Std Dev</th>
              <th>Score Lift vs Raw</th>
              <th>Seed Top@3 Recall</th>
              <th>Delta ECE</th>
              <th>Delta Ordinal RPS</th>
            </tr>
          </thead>
          <tbody>${rows}</tbody>
        </table>
      </div>
    </div>
  `;
}
