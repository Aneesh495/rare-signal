/** 3-Seed Mean +/- Std Error-Bar Whisker Plot across all evaluated models. */

import type { EvalSummaryResponseDTO } from "../types/api";
import { escapeHtml } from "../utils/format";

export function renderSeedConcordanceSvg(
  agg: EvalSummaryResponseDTO["evaluation"]["multi_seed_aggregates"],
): string {
  const rows = Object.values(agg).sort((a, b) => b.realized_score_mean - a.realized_score_mean);
  if (rows.length === 0) {
    return "";
  }
  const width = 560;
  const rowH = 26;
  const height = 38 + rows.length * rowH;
  const leftX = 175;
  const barW = 240;

  const glyphs = rows
    .map((r, idx) => {
      const y = 20 + idx * rowH;
      const lo = Math.max(0, r.realized_score_mean - r.realized_score_std);
      const hi = Math.min(100, r.realized_score_mean + r.realized_score_std);
      const xLo = leftX + (lo / 100) * barW;
      const xHi = leftX + (hi / 100) * barW;
      const xMean = leftX + (r.realized_score_mean / 100) * barW;
      const color = r.model_name === "calibrated_joint" ? "#fbbf24" : "#38bdf8";
      return `
        <g>
          <text x="8" y="${y + 14}" fill="#cbd5e1" font-size="10.8" font-family="var(--font-mono)">${escapeHtml(r.model_name)}</text>
          <line x1="${leftX}" y1="${y + 11}" x2="${leftX + barW}" y2="${y + 11}" stroke="#1e293b" stroke-width="1.5" />
          <line x1="${xLo.toFixed(1)}" y1="${y + 11}" x2="${xHi.toFixed(1)}" y2="${y + 11}" stroke="${color}" stroke-width="3" />
          <circle cx="${xMean.toFixed(1)}" cy="${y + 11}" r="4.5" fill="#f8fafc" stroke="${color}" stroke-width="2" />
          <text x="${leftX + barW + 10}" y="${y + 14}" fill="#e2e8f0" font-size="10.2" font-family="var(--font-mono)">
            ${r.realized_score_mean.toFixed(1)} +/- ${r.realized_score_std.toFixed(2)}
          </text>
        </g>
      `;
    })
    .join("");

  return `
    <div class="rs-chart-card">
      <div class="rs-chart-header">
        <span class="rs-chart-title">3-Seed Realized Points Mean +/- Std Whisker</span>
        <span class="rs-badge mono">Seeds 101 / 202 / 303</span>
      </div>
      <svg viewBox="0 0 ${width} ${height}" width="100%" height="${height}" role="img" aria-label="3 seed realized points error bar plot">
        <rect x="0" y="0" width="${width}" height="${height}" rx="8" fill="#09111e" />
        ${glyphs}
      </svg>
    </div>
  `;
}
