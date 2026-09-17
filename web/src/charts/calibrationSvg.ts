/** SVG charts for 5-tier ordinal distributions and model comparison metrics. */

import type { ModelSummaryDTO } from "../types/api";
import { escapeHtml, tierColor } from "../utils/format";

export function renderTierDistributionBar(probs: number[]): string {
  const safe = probs.length === 5 ? probs : [0.2, 0.2, 0.2, 0.2, 0.2];
  const segments = safe
    .map((p, idx) => {
      const widthPct = Math.max(0, Math.min(100, p * 100));
      const color = tierColor(idx + 1);
      return `<div title="Tier ${idx + 1}: ${widthPct.toFixed(1)}%" style="width:${widthPct.toFixed(2)}%;background:${color};height:10px;"></div>`;
    })
    .join("");
  return `
    <div style="display:flex;width:100%;border-radius:999px;overflow:hidden;border:1px solid var(--border-subtle);background:#081726;">
      ${segments}
    </div>
  `;
}

export function renderModelScoreComparisonSvg(summaries: Record<string, ModelSummaryDTO>): string {
  const entries = Object.values(summaries);
  if (entries.length === 0) return "";
  const w = 560;
  const rowH = 30;
  const padL = 155;
  const padR = 55;
  const padT = 16;
  const h = padT + entries.length * rowH + 20;
  const barMaxW = w - padL - padR;

  const bars = entries
    .map((m, idx) => {
      const y = padT + idx * rowH;
      const bw = Math.max(2, (Math.min(100, m.mean_realized_score) / 100) * barMaxW);
      const isLearned = m.model_name === "calibrated_joint" || m.model_name === "ordinal_hierarchical" || m.model_name === "eb_hierarchical";
      const fill = m.model_name === "calibrated_joint" ? "#2dd4bf" : isLearned ? "#38bdf8" : "#64748b";
      return `
        <text x="${padL - 8}" y="${y + 15}" text-anchor="end" fill="#a8c4de" font-size="11" font-family="monospace">
          ${escapeHtml(m.model_name)}
        </text>
        <rect x="${padL}" y="${y + 3}" width="${bw.toFixed(1)}" height="16" rx="4" fill="${fill}" />
        <text x="${(padL + bw + 6).toFixed(1)}" y="${y + 15}" fill="#edf5fc" font-size="11" font-family="monospace">
          ${m.mean_realized_score.toFixed(1)} pts
        </text>
      `;
    })
    .join("");

  return `
    <svg viewBox="0 0 ${w} ${h}" width="100%" role="img" aria-label="Model realized score comparison">
      ${bars}
    </svg>
  `;
}
