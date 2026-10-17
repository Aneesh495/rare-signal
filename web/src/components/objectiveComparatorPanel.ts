/** Live 3-Objective Policy Comparator widget comparing Top Editorial, Expected Points, and Cohort Rarity. */

import type { CandidateEstimateDTO } from "../types/domain";
import { escapeHtml, fmtMetres, fmtNum, pct } from "../utils/format";

export interface ObjectiveCompareResponseDTO {
  prompt_text: string;
  cohort_name: string;
  objectives: Record<
    string,
    {
      recommended: CandidateEstimateDTO | null;
      unknown_prediction: boolean;
      top_3: CandidateEstimateDTO[];
    }
  >;
}

export function renderObjectiveComparatorPanel(data: ObjectiveCompareResponseDTO | null): string {
  if (!data) {
    return `<p style="font-size:12px;color:var(--text-muted);">Click "Compare 3 Objectives" to observe how Top Editorial Tier, Expected Points, and Cohort Rarity select distinct candidates.</p>`;
  }

  const order = [
    { key: "top_tier", title: "Top Editorial Tier" },
    { key: "expected_points", title: "Expected Points (Risk-Adjusted)" },
    { key: "cohort_rarity", title: "Cohort Rarity" },
  ];

  const cards = order
    .map(({ key, title }) => {
      const slot = data.objectives[key];
      const rec = slot?.recommended;
      if (!slot || !rec) {
        return `
          <div class="rs-cand-card">
            <strong>${escapeHtml(title)}</strong>
            <p style="font-size:12px;color:var(--text-muted);margin:6px 0 0;">Abstained (unknown or below threshold)</p>
          </div>
        `;
      }
      return `
        <div class="rs-cand-card is-recommended">
          <div class="rs-cand-head">
            <strong>${escapeHtml(title)}</strong>
            <span class="rs-badge rs-badge-ok mono">${escapeHtml(rec.exact_answer_string)}</span>
          </div>
          <div class="rs-metrics-grid">
            <div class="rs-metric-box">
              <small>P(acc)</small>
              <strong>${pct(rec.p_accepted)}</strong>
            </div>
            <div class="rs-metric-box">
              <small>P(top|acc)</small>
              <strong>${pct(rec.p_top_given_accepted)}</strong>
            </div>
            <div class="rs-metric-box">
              <small>E[Points]</small>
              <strong>${fmtNum(rec.expected_points, 1)} (${fmtMetres(rec.expected_depth_metres)})</strong>
            </div>
          </div>
          <div style="font-size:11.5px;color:var(--text-muted);">
            Top-3: ${slot.top_3.map((c) => escapeHtml(c.exact_answer_string)).join(" | ")}
          </div>
        </div>
      `;
    })
    .join("");

  return `<div class="rs-form-row">${cards}</div>`;
}
