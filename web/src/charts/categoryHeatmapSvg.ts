/** SVG heatmap comparing per-category realized scores and familiarity across 12 domains. */

import type { ModelSummaryDTO } from "../types/api";
import { escapeHtml } from "../utils/format";

export function renderCategoryHeatmapSvg(
  joint: ModelSummaryDTO | undefined,
  popularity: ModelSummaryDTO | undefined,
): string {
  if (!joint) return "";
  const cats = Object.keys(joint.per_category_realized_score).sort();
  if (cats.length === 0) return "";

  const w = 560;
  const rowH = 26;
  const padL = 175;
  const padT = 26;
  const h = padT + cats.length * rowH + 14;

  const rows = cats
    .map((cat, idx) => {
      const y = padT + idx * rowH;
      const jScore = joint.per_category_realized_score[cat] ?? 0;
      const pScore = popularity?.per_category_realized_score[cat] ?? 0;
      const jW = Math.max(2, (Math.min(100, jScore) / 100) * 165);
      const pW = Math.max(2, (Math.min(100, pScore) / 100) * 165);
      const delta = jScore - pScore;
      const deltaColor = delta >= 0 ? "#34d399" : "#fb7185";
      return `
        <text x="${padL - 8}" y="${y + 14}" text-anchor="end" fill="#a8c4de" font-size="11">
          ${escapeHtml(cat)}
        </text>
        <rect x="${padL}" y="${y + 3}" width="${jW.toFixed(1)}" height="8" rx="3" fill="#2dd4bf" />
        <rect x="${padL}" y="${y + 13}" width="${pW.toFixed(1)}" height="6" rx="2" fill="#64748b" />
        <text x="${padL + 178}" y="${y + 14}" fill="#edf5fc" font-size="10.5" font-family="monospace">
          ${jScore.toFixed(1)} vs ${pScore.toFixed(1)}
        </text>
        <text x="${w - 10}" y="${y + 14}" text-anchor="end" fill="${deltaColor}" font-size="10.5" font-family="monospace">
          ${delta >= 0 ? "+" : ""}${delta.toFixed(1)}
        </text>
      `;
    })
    .join("");

  return `
    <svg viewBox="0 0 ${w} ${h}" width="100%" role="img" aria-label="Per-category realized score comparison">
      <text x="${padL}" y="14" fill="#2dd4bf" font-size="10.5">Teal: calibrated_joint</text>
      <text x="${padL + 135}" y="14" fill="#94a3b8" font-size="10.5">Slate: popularity</text>
      <text x="${w - 10}" y="14" text-anchor="end" fill="#7899b8" font-size="10.5">Delta</text>
      ${rows}
    </svg>
  `;
}
