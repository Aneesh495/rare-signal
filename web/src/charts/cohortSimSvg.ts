/** Interactive SVG plotting Cohort Popularity Trap vs Expected Rarity Utility across candidates. */

import type { CandidateEstimateDTO } from "../types/domain";
import { escapeHtml, pct } from "../utils/format";

export function renderCohortSimSvg(candidates: CandidateEstimateDTO[]): string {
  const top = candidates.slice(0, 8);
  if (top.length === 0) {
    return "";
  }
  const width = 560;
  const height = 225;
  const padL = 56;
  const padR = 24;
  const padT = 24;
  const padB = 38;
  const plotW = width - padL - padR;
  const plotH = height - padT - padB;

  const circles = top
    .map((c, idx) => {
      const rarity = Math.max(0, Math.min(1, c.cohort_rarity_score));
      const utilNorm = Math.max(0, Math.min(1, c.expected_points / 100.0));
      const x = padL + rarity * plotW;
      const y = padT + (1.0 - utilNorm) * plotH;
      const fill = idx === 0 ? "#fbbf24" : c.p_top_given_accepted >= 0.35 ? "#38bdf8" : "#94a3b8";
      return `
        <g>
          <circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${idx === 0 ? 7 : 5}" fill="${fill}" stroke="#09111e" stroke-width="1.4" />
          <text x="${(x + 7).toFixed(1)}" y="${(y + 4).toFixed(1)}" fill="${fill}" font-size="10.2" font-family="var(--font-mono)">
            ${escapeHtml(c.exact_answer_string.slice(0, 16))} (${c.expected_points.toFixed(0)}p)
          </text>
        </g>
      `;
    })
    .join("");

  return `
    <div class="rs-chart-card">
      <div class="rs-chart-header">
        <span class="rs-chart-title">Cohort Uniqueness vs Expected Points Map (Top 8 Candidates)</span>
        <span class="rs-badge mono">Gold = Top Recommended | Top-Right = High Rarity + High E[Pts]</span>
      </div>
      <svg viewBox="0 0 ${width} ${height}" width="100%" height="${height}" role="img" aria-label="Cohort uniqueness versus expected points chart">
        <rect x="0" y="0" width="${width}" height="${height}" rx="8" fill="#09111e" />
        <line x1="${padL}" y1="${padT}" x2="${padL}" y2="${padT + plotH}" stroke="#334155" stroke-width="1.2" />
        <line x1="${padL}" y1="${padT + plotH}" x2="${padL + plotW}" y2="${padT + plotH}" stroke="#334155" stroke-width="1.2" />
        <text x="${padL + plotW / 2}" y="${height - 10}" text-anchor="middle" fill="#94a3b8" font-size="10.5" font-family="var(--font-sans)">
          Cohort Rarity Score (0 = Common Chalk, 1 = Scarce Pick) | Top Acceptance: ${pct(top[0].p_accepted)}
        </text>
        <text x="16" y="${padT + plotH / 2}" transform="rotate(-90 16 ${padT + plotH / 2})" text-anchor="middle" fill="#94a3b8" font-size="10.5" font-family="var(--font-sans)">
          Expected Points (0..100)
        </text>
        ${circles}
      </svg>
    </div>
  `;
}
