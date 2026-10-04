/** SVG 3-seed stability chart showing mean +/- SD across learned rankers. */

import type { EvalSummaryResponseDTO } from "../types/api";
import { escapeHtml } from "../utils/format";

export function renderSeedStabilitySvg(
  aggregates: EvalSummaryResponseDTO["evaluation"]["multi_seed_aggregates"],
): string {
  const entries = Object.values(aggregates);
  if (entries.length === 0) return "";
  const w = 520;
  const h = 40 + entries.length * 38;
  const padL = 155;
  const plotW = 280;

  const rows = entries
    .map((agg, idx) => {
      const y = 24 + idx * 38;
      const meanX = padL + (Math.min(100, agg.realized_score_mean) / 100) * plotW;
      const sdPx = Math.max(2, (agg.realized_score_std / 100) * plotW);
      return `
        <text x="${padL - 8}" y="${y + 5}" text-anchor="end" fill="#a8c4de" font-size="11" font-family="monospace">
          ${escapeHtml(agg.model_name)}
        </text>
        <line x1="${padL}" y1="${y}" x2="${padL + plotW}" y2="${y}" stroke="rgba(120,153,184,0.18)" />
        <line x1="${(meanX - sdPx).toFixed(1)}" y1="${y}" x2="${(meanX + sdPx).toFixed(1)}" y2="${y}" stroke="#38bdf8" stroke-width="3" />
        <circle cx="${meanX.toFixed(1)}" cy="${y}" r="5" fill="#2dd4bf" stroke="#07131f" stroke-width="1.5" />
        <text x="${padL + plotW + 10}" y="${y + 4}" fill="#edf5fc" font-size="11" font-family="monospace">
          ${agg.realized_score_mean.toFixed(1)} +/- ${agg.realized_score_std.toFixed(2)}
        </text>
      `;
    })
    .join("");

  return `
    <svg viewBox="0 0 ${w} ${h}" width="100%" role="img" aria-label="Three-seed score stability">
      ${rows}
    </svg>
  `;
}
